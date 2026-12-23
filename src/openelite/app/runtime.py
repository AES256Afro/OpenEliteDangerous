"""The live core: replays the journal, tails it, and tells subscribers when state changed."""

from __future__ import annotations

import json
import logging
import queue
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx

from openelite.advisor.alerts import SEVERITY, AlertEngine, quiet_in, rule_of, spoken_line
from openelite.advisor.wishlist import Wishlist, material_targets
from openelite.app.tickwatch import TickWatch
from openelite.app.voice import Speaker
from openelite.config import Store, atomic_write_bytes
from openelite.galaxy import bubble
from openelite.journal.paths import find_journal_dir
from openelite.journal.reader import (
    COMPANION_FILES,
    Tail,
    iter_events,
    list_journal_files,
    read_companion,
)
from openelite.journal.state import CommanderState
from openelite.sources.capi import Capi
from openelite.sources.capi_journals import CapiJournals, replay_files
from openelite.sources.eddn import EddnBuilder, EddnSender
from openelite.sources.edsm_history import EdsmHistory
from openelite.sources.edsm_sync import EdsmUploader
from openelite.sources.http import Cache
from openelite.sources.inara import InaraBuilder, InaraSender
from openelite.sources.tick import last_tick

log = logging.getLogger(__name__)

# Events the page wants to hear about as they happen (toasts, live tips), not only as state.
LIVE_EVENTS = {
    "FSDJump", "Docked", "Undocked", "Location", "SupercruiseExit", "SupercruiseEntry", "Touchdown",
    "Liftoff", "Scan", "SAAScanComplete", "SAASignalsFound", "FSSAllBodiesFound", "ScanOrganic",
    "MaterialCollected", "EngineerCraft", "EngineerProgress", "Bounty", "Interdicted", "HeatWarning",
    "HullDamage", "ShieldState", "FuelScoop", "MissionAccepted", "MissionCompleted", "MissionFailed",
    "Died", "MarketSell", "MarketBuy", "MiningRefined", "ProspectedAsteroid", "LoadGame", "Shutdown",
    "StartJump", "ApproachBody", "Disembark", "Embark", "Promotion", "RedeemVoucher",
    "SellOrganicData", "MultiSellExplorationData", "ShipyardSwap", "Loadout",
}


class Runtime:
    def __init__(self, store: Store | None = None):
        self.store = store or Store()
        self.state = CommanderState()
        self.journal_dir: Path | None = None
        self.tail: Tail | None = None
        self.version = 0
        self.replayed_files = 0
        self.replay_done = False
        self.replay_error = ""
        self.last_poll = 0.0
        self._lock = threading.RLock()
        self._subscribers: list[queue.Queue] = []
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._clock_at = 0.0
        self.server: dict[str, Any] = {"status": "", "message": "", "at": 0.0, "error": ""}
        self._server_due = 0.0
        # Danger reports by lower-case system name, the newest last, and the lookups still running.
        self.hazards: dict[str, dict[str, Any]] = {}
        self._hazards_busy: set[tuple[str, bool]] = set()
        self._galnet_session = ""
        self.galnet_path = self.store.home / "galnet_seen.json"
        self.wishlist = Wishlist(self.store.home / "wishlist.json")
        self.alerts = AlertEngine()
        self.alerts.material_targets = lambda state: material_targets(state, self.wishlist)
        self.speaker = Speaker(self.store.settings.alerts.voice_rate)
        self.eddn = EddnBuilder()
        self.eddn_sender = EddnSender(self.store.home / "eddn_pending.json", enabled=lambda: self.store.settings.eddn.enabled)
        self.http = Cache(self.store.cache_dir / "http")
        self.bubble_path = self.store.home / bubble.FILE
        self.bubble = bubble.Bubble([self.bubble_path, bubble.PACKAGED])
        self.bubble_status: dict[str, Any] = {"state": "idle", "error": "", "at": 0.0}
        self.update: dict[str, Any] = {}
        self._update_due = 0.0
        # How the page is shown: "window" (pywebview), "browser" (the system browser, when the window cannot open)
        # or "server" (openelite serve). The desktop launcher sets it and, in a window, the focus callback.
        self.shell: dict[str, str] = {"mode": "server", "reason": ""}
        self.quit_event = threading.Event()
        self.focus: Callable[[], None] | None = None
        self.edsm = EdsmUploader(
            credentials=lambda: (self.store.settings.edsm.commander_name.strip() or self.state.commander, self.store.secrets.edsm_api_key.strip()),
            cache=self.http,
            enabled=lambda: self.store.settings.edsm.enabled,
        )
        self.edsm_history = EdsmHistory(
            self.store.home / "edsm_history.json",
            credentials=lambda: (self.store.settings.edsm.commander_name.strip() or self.state.commander, self.store.secrets.edsm_api_key.strip()),
        )
        self.inara_builder = InaraBuilder()
        self.inara = InaraSender(
            credentials=lambda: (self.store.settings.inara.commander_name.strip() or self.state.commander, self.store.secrets.inara_api_key.strip(), self.state.fid),
            enabled=lambda: self.store.settings.inara.enabled,
        )
        self.capi = Capi(self.store)
        self.capi_journals = CapiJournals(self.capi, local=lambda: list_journal_files(self.journal_dir) if self.journal_dir else [], on_saved=self.rescan)
        self.ticks = TickWatch(fetch=lambda: last_tick(self.http, ttl=50), on_new=self._on_tick, playing=lambda: self.state.session.running)

    # ------------------------------------------------------------------ lifecycle
    def start(self) -> None:
        self.journal_dir = find_journal_dir(self.store.settings.journal_dir or None)
        self._thread = threading.Thread(target=self._run, name="journal", daemon=True)
        self._thread.start()
        self.eddn_sender.start()
        self.edsm.start()
        self.inara.start()
        self.ticks.start()
        # Once at launch too: whether the game is up matters most before starting it.
        threading.Thread(target=self.check_server, name="server-status", daemon=True).start()
        if self.store.settings.offline_bubble and self.bubble.stale(self.bubble_path):
            threading.Thread(target=self.refresh_bubble, name="bubble", daemon=True).start()
        if self.store.settings.update_check:
            self._update_due = time.monotonic() + 12 * 3600
            threading.Thread(target=self.check_update, name="update-check", daemon=True).start()

    def stop(self) -> None:
        self._stop.set()
        self.eddn_sender.stop()
        self.edsm.stop()
        self.edsm_history.stop()
        self.capi_journals.stop()
        self.inara.stop()
        self.ticks.stop()

    def rescan(self) -> None:
        """Forget everything and replay from the first journal file (after a folder change)."""
        with self._lock:
            self.journal_dir = find_journal_dir(self.store.settings.journal_dir or None)
            self.state = CommanderState()
            self.tail = None
            self.replay_done = False
            self.replayed_files = 0
            self.replay_error = ""
        self._bump("rescan")

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                if not self.replay_done:
                    self._replay()
                self._poll()
                if self.replay_done and time.monotonic() - self._clock_at >= 10:
                    self._clock_at = time.monotonic()
                    self._clock()
            except Exception:
                log.exception("journal loop")
            self._stop.wait(1.0)

    def _replay(self) -> None:
        if self.journal_dir is None:
            self.journal_dir = find_journal_dir(self.store.settings.journal_dir or None)
            if self.journal_dir is None:
                self.replay_done = True
                self.replay_error = "journal folder not found"
                self._bump("replay")
                return
        capi_dir = self.capi_journals.folder
        files = replay_files(list_journal_files(self.journal_dir), capi_dir)
        state = CommanderState()
        t0 = time.monotonic()
        last = ""
        for i, f in enumerate(files):
            from_capi = f.parent == capi_dir
            try:
                for ev in iter_events(f):
                    ts = str(ev.get("timestamp") or "")
                    # Frontier's copy of a day can overlap a local file that ran past midnight.
                    if from_capi and ts and ts <= last:
                        continue
                    last = max(last, ts)
                    state.apply(ev)
            except OSError as e:
                log.warning("skip %s: %s", f.name, e)
            self.replayed_files = i + 1
            if i % 25 == 0:
                with self._lock:
                    self.state = state
                self._bump("replay")
        for name in COMPANION_FILES:
            obj = read_companion(self.journal_dir, name)
            if obj is not None:
                state.apply_companion(name, obj)
        self._capi_station(state)
        tail = Tail(self.journal_dir)
        tail.start_at_end()
        for name in COMPANION_FILES:
            p = self.journal_dir / name
            if p.exists():
                tail.companion_mtimes[name] = p.stat().st_mtime
        with self._lock:
            self.state = state
            self.tail = tail
            self.replay_done = True
        self.eddn.seed(state)
        log.info("replayed %d files in %.1fs", len(files), time.monotonic() - t0)
        self._bump("replay")
        # Opened in the middle of a session: no jump event will come for the system the player is already in.
        if state.session.running and self.store.settings.alerts.hazard_lookup:
            self._hazard_start(state.location.system, state.location.system_address, ahead=False)

    def _poll(self) -> None:
        if self.tail is None:
            return
        events = self.tail.poll()
        companions = self.tail.changed_companions()
        self.last_poll = time.time()
        if not events and not companions:
            return
        raised = []
        outgoing = []
        inara_out = []
        share = self.store.settings.eddn.enabled
        beta = self.tail.path is not None and self.tail.path.name.startswith(("JournalAlpha", "JournalBeta"))
        to_edsm = self.store.settings.edsm.enabled and not beta
        to_inara = self.store.settings.inara.enabled and not beta
        if share and self.tail.path is not None:
            # Alpha and beta journals must go to the test schemas.
            self.eddn.beta = self.tail.path.name.startswith(("JournalAlpha", "JournalBeta"))
        with self._lock:
            for ev in events:
                self.state.apply(ev)
                raised.extend(self.alerts.on_event(ev, self.state))
                if share:
                    outgoing.extend(self.eddn.on_event(ev, self.journal_dir))
                if to_edsm:
                    self.edsm.on_event(ev, self.state)
                if to_inara:
                    inara_out.extend(self.inara_builder.on_event(ev, self.state))
            for name, obj in companions.items():
                self.state.apply_companion(name, obj)
                if name == "Status.json":
                    raised.extend(self.alerts.on_status(obj, self.state))
                    self.eddn.on_status(obj)
                elif name == "Market.json":
                    raised.extend(self.alerts.on_market(self.state))
        if outgoing:
            self.eddn_sender.submit(outgoing)
        if inara_out:
            self.inara.submit(inara_out)
        for ev in events:
            if ev.get("event") in LIVE_EVENTS:
                self._publish({"type": "journal", "event": ev})
        for a in raised:
            self._alert(a)
        self._hazard_triggers(events, "NavRoute.json" in companions)
        if self.alerts.npc_keys_new:
            self._save_npc_keys()
        self._bump("journal")

    def _hazard_triggers(self, events: list[dict[str, Any]], route: bool) -> None:
        """Look a system up as the jump to it starts, so the warning lands before you do."""
        if not self.store.settings.alerts.hazard_lookup:
            return
        for ev in events:
            name = ev.get("event")
            if name in ("FSDJump", "CarrierJump", "Location") or (name == "StartJump" and ev.get("JumpType") == "Hyperspace"):
                self._hazard_start(str(ev.get("StarSystem") or ""), int(ev.get("SystemAddress") or 0), ahead=False)
        stops = self.state.nav_route
        # A one-jump route is announced by the jump itself.
        if route and len(stops) > 2:
            self._hazard_start(str(stops[-1].get("StarSystem") or ""), int(stops[-1].get("SystemAddress") or 0), ahead=True)

    def _hazard_start(self, system: str, id64: int, ahead: bool) -> None:
        key = (system.lower(), ahead)
        with self._lock:
            if not system or key in self._hazards_busy:
                return
            self._hazards_busy.add(key)
        threading.Thread(target=self._hazard_check, args=(system, id64, ahead), name="hazards", daemon=True).start()

    def _hazard_check(self, system: str, id64: int, ahead: bool) -> None:
        from openelite.advisor.hazards import view

        try:
            report = self.hazard_report(system, id64)
            with self._lock:
                raised = self.alerts.on_hazards(view(self.state, report, here=self.is_here(system)), ahead)
            for a in raised:
                self._alert(a)
            self._bump("hazards")
        except Exception:
            log.exception("hazards for a system")
        finally:
            with self._lock:
                self._hazards_busy.discard((system.lower(), ahead))

    def is_here(self, system: str) -> bool:
        return system.lower() == (self.state.location.system or "").lower()

    def hazard_report(self, system: str, id64: int = 0) -> dict[str, Any]:
        """What Spansh and EDSM know, kept for the session; a report with a source missing is asked for again after
        five minutes."""
        from openelite.advisor.hazards import fetch

        got = self.hazards.get(system.lower())
        if got and (not got["errors"] or time.monotonic() - got["at"] < 300):
            return got
        report = {**fetch(self.http, system, id64), "at": time.monotonic()}
        with self._lock:
            self.hazards.pop(system.lower(), None)
            self.hazards[system.lower()] = report
            while len(self.hazards) > 200:
                self.hazards.pop(next(iter(self.hazards)))
        return report

    def _save_npc_keys(self) -> None:
        """NPC message key stems and counts, kept so unknown ones can be added to the intent table."""
        path = self.store.home / "npc_keys.json"
        try:
            old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        except (OSError, ValueError):
            old = {}
        merged = {**old, **{k: max(v, int(old.get(k, 0))) for k, v in self.alerts.npc_keys.items()}}
        try:
            path.write_text(json.dumps(merged, indent=1, sort_keys=True), encoding="utf-8")
            self.alerts.npc_keys_new = False
        except OSError:
            log.debug("could not write %s", path)

    def _clock(self, now: float | None = None) -> None:
        with self._lock:
            if not self.state.session.running:
                return
            raised = self.alerts.on_clock(self.state, now)
            session = self.state.session.started
        for a in raised:
            self._alert(a)
        # Network checks run in short threads so the journal loop never waits on them.
        if time.monotonic() >= self._server_due:
            self._server_due = time.monotonic() + 300
            threading.Thread(target=self.check_server, name="server-status", daemon=True).start()
        if session and session != self._galnet_session:
            self._galnet_session = session
            threading.Thread(target=self.check_galnet, name="galnet", daemon=True).start()
        if self.store.settings.update_check and time.monotonic() >= self._update_due:
            self._update_due = time.monotonic() + 12 * 3600
            threading.Thread(target=self.check_update, name="update-check", daemon=True).start()

    def check_update(self) -> None:
        from openelite.sources.updates import latest

        try:
            self.update = {**latest(self.http), "error": ""}
        except Exception as e:  # network or GitHub rate limit
            self.update = {**self.update, "error": str(e)}

    def refresh_bubble(self) -> None:
        """Fetch the weekly offline copy of the populated bubble from this project's `bubble-data` release."""
        import gzip

        self.bubble_status = {"state": "fetching", "error": "", "at": time.time()}
        try:
            r = self.http._client.get(bubble.RELEASE_URL, timeout=120.0)
            r.raise_for_status()
            data = json.loads(gzip.decompress(r.content))
            if int(data.get("count") or 0) < 1000 or len(data.get("name") or []) != data.get("count"):
                raise ValueError("the file holds too few systems")
            atomic_write_bytes(self.bubble_path, r.content)
            self.bubble_status = {"state": "done", "error": "", "at": time.time()}
        except httpx.HTTPStatusError as e:
            self.bubble_status = {"state": "error", "error": f"GitHub answered {e.response.status_code}", "at": time.time()}
        except Exception as e:
            self.bubble_status = {"state": "error", "error": str(e), "at": time.time()}

    def check_server(self) -> None:
        from openelite.sources.serverstatus import server_status

        before = self.server.get("status") or ""
        try:
            got = server_status(self.http)
        except Exception as e:  # network
            self.server = {**self.server, "error": str(e)}
            return
        self.server = {**got, "error": ""}
        for a in self.alerts.on_server(before, got):
            self._alert(a)

    def galnet_new(self) -> set[str]:
        try:
            return set(json.loads(self.galnet_path.read_text(encoding="utf-8")).get("new") or [])
        except (OSError, ValueError):
            return set()

    def check_galnet(self) -> None:
        """Once a game session: articles not seen at an earlier session start are new. The first run only remembers."""
        from openelite.sources.galnet import galnet

        try:
            items = galnet(self.http)["items"]
        except Exception as e:  # network
            log.debug("galnet: %s", e)
            return
        links = [i["link"] for i in items if i.get("link")]
        first = not self.galnet_path.exists()
        try:
            seen = set(json.loads(self.galnet_path.read_text(encoding="utf-8")).get("seen") or []) if not first else set()
        except (OSError, ValueError):
            seen, first = set(), True
        new = [i for i in items if i.get("link") and i["link"] not in seen] if not first else []
        keep = [*[x for x in seen if x not in links], *links][-300:]
        try:
            self.galnet_path.write_text(json.dumps({"seen": keep, "new": [i["link"] for i in new]}, indent=1), encoding="utf-8")
        except OSError:
            return
        for a in self.alerts.on_galnet([i["title"] for i in new]):
            self._alert(a)
        if new:
            self._bump("galnet")

    def _on_tick(self, at: str) -> None:
        raised = []
        with self._lock:
            if self.store.settings.alerts.bgs_tick and self.state.session.running:
                raised = self.alerts.on_tick(at, self.state)
        for a in raised:
            self._alert(a)
        self._bump("tick")  # open pages refetch: This system shows the new tick and the stale-figures note

    def _alert(self, a) -> None:
        cfg = self.store.settings.alerts
        if not cfg.enabled or rule_of(a.key) in cfg.off:
            return
        if SEVERITY.get(a.severity, 0) >= SEVERITY.get(cfg.min_severity, 0):
            self._publish({"type": "alert", "alert": a.as_dict()})
        ctx = self.alerts.context()
        hushed = bool(ctx) and getattr(cfg, f"quiet_{ctx}", False) and quiet_in(ctx, a)
        if cfg.voice and not hushed and rule_of(a.key) not in cfg.quiet and SEVERITY.get(a.severity, 0) >= SEVERITY.get(cfg.voice_min_severity, 1):
            self.speaker.set_rate(cfg.voice_rate)
            self.speaker.say(spoken_line(a, cfg.lines))

    def test_alert(self) -> dict[str, Any]:
        from openelite.advisor.alerts import Alert

        a = Alert(key="test", severity="warn", title="Alerts are working", detail="This is what a warning looks like.",
                  speak="Alerts are working. This is what a warning sounds like.")
        self._publish({"type": "alert", "alert": a.as_dict()})
        if self.store.settings.alerts.voice:
            self.speaker.set_rate(self.store.settings.alerts.voice_rate)
            self.speaker.say(a.speak)
        return a.as_dict()

    # ------------------------------------------------------------------ pubsub
    def _bump(self, reason: str) -> None:
        self.version += 1
        self._publish({"type": "state", "version": self.version, "reason": reason})

    def _publish(self, msg: dict[str, Any]) -> None:
        for q in list(self._subscribers):
            try:
                q.put_nowait(msg)
            except queue.Full:
                pass

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=500)
        self._subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        try:
            self._subscribers.remove(q)
        except ValueError:
            pass

    def _capi_station(self, state: CommanderState) -> list[str]:
        """The companion API's market and shipyard files, for the station we are docked at."""
        def read(name: str) -> tuple[dict[str, Any] | None, float]:
            p = self.capi.folder / name
            try:
                obj = json.loads(p.read_text(encoding="utf-8"))
                return (obj if isinstance(obj, dict) else None), p.stat().st_mtime
            except (OSError, ValueError):
                return None, 0.0

        market, _ = read("market.json")
        yard, at = read("shipyard.json")
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(at)) if at else ""
        return state.apply_capi_station(market, yard, stamp)

    def capi_station(self) -> list[str]:
        """After a Pull: fold the station data into the live state and tell the pages."""
        with self._lock:
            done = self._capi_station(self.state)
        if done:
            self._bump("capi")
        return done

    # ------------------------------------------------------------------ views
    def snapshot(self) -> CommanderState:
        with self._lock:
            return self.state.model_copy(deep=False)

    def journal_status(self) -> dict[str, Any]:
        d = self.journal_dir
        files = list_journal_files(d) if d else []
        newest = files[-1] if files else None
        return {
            "dir": str(d) if d else "",
            "found": d is not None,
            "files": len(files),
            "newest": newest.name if newest else "",
            "newest_mtime": newest.stat().st_mtime if newest else 0,
            "replay_done": self.replay_done,
            "replayed_files": self.replayed_files,
            "replay_error": self.replay_error,
            "version": self.version,
            "last_poll": self.last_poll,
            "game_running": self.state.session.running,
            "last_event_time": self.state.session.last_event_time,
            "last_event_name": self.state.session.last_event_name,
        }
