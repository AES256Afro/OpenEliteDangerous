"""Live alerts: short warnings raised from journal events and Status.json as they happen.

Three severities: info (worth knowing), warn (act soon), danger (act now). Each rule has a
cooldown key so the same situation does not repeat every second. The engine never fires during
the replay of old journal files; only on events that arrive while the game is running.
"""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any

from openelite.journal.state import CommanderState
from openelite.kb.loader import load as kb_load
from openelite.kb.loader import materials_by_symbol

SEVERITY = {"info": 0, "warn": 1, "danger": 2}

# Status.json Flags bits (Journal Manual, Status File).
F_SHIELDS_UP = 1 << 3
F_SUPERCRUISE = 1 << 4
F_DOCKED = 1 << 0
F_LANDED = 1 << 1
F_SCOOPING = 1 << 11
F_LOW_FUEL = 1 << 19
F_OVERHEATING = 1 << 20
F_HAS_LAT_LONG = 1 << 21
F_IN_DANGER = 1 << 22
F_BEING_INTERDICTED = 1 << 23
F_IN_MAIN_SHIP = 1 << 24
F_IN_SRV = 1 << 26
F_ALT_AVERAGE = 1 << 29  # altitude counted from the average radius, not the ground below
# Flags2
F2_ON_FOOT = 1 << 0
# Flags2 per the Journal Manual: 5 is AimDownSight; the suit warnings start at 6.
F2_LOW_OXYGEN = 1 << 6
F2_LOW_HEALTH = 1 << 7
F2_COLD = 1 << 8
F2_HOT = 1 << 9
F2_VERY_COLD = 1 << 10
F2_VERY_HOT = 1 << 11
F2_GLIDE = 1 << 12
F2_SCO = 1 << 20
SCO_LONG_BURST_S = 20.0
G = 9.80665
# Sinking toward the ground: seconds to impact and the slowest descent (m/s) that warns, and the same on a heavy body.
SINK, SINK_HEAVY = (6.0, 60.0), (10.0, 40.0)
SINK_CEILING_M = 5000

NEUTRON = {"N"}
WHITE_DWARF = {"D", "DA", "DAB", "DAO", "DAZ", "DAV", "DB", "DBZ", "DBV", "DO", "DOV", "DQ", "DC", "DCV", "DX"}
BLACK_HOLE = {"H", "SupermassiveBlackHole"}
SCOOPABLE = set("KGBFOAM")
VALUABLE_PLANETS = {"Earthlike body", "Water world", "Ammonia world"}
LEGAL_WORDS = {
    "Wanted": "You are wanted here",
    "WantedEnemy": "Wanted, and the local power is hostile",
    "IllegalCargo": "You carry illegal cargo for this jurisdiction",
    "Speeding": "Speeding inside the no-fire zone",
    "Hostile": "Local security is hostile to you",
    "PassengerWanted": "A passenger on board is wanted here",
    "Warrant": "There is a warrant for you here",
}


@dataclass
class Alert:
    key: str
    severity: str
    title: str
    detail: str = ""
    speak: str = ""
    at: float = field(default_factory=time.time)
    event: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {"key": self.key, "severity": self.severity, "title": self.title, "detail": self.detail,
                "speak": self.speak or self.title, "at": self.at, "event": self.event}


# Every rule the engine can raise, by the part of the alert key before ":", for the on and off switches.
RULES: list[dict[str, str]] = [
    {"key": "interdiction", "group": "Flight and combat", "label": "Interdiction in progress"},
    {"key": "interdicted", "group": "Flight and combat", "label": "Interdiction outcome (submitted or escaped)"},
    {"key": "hyperdiction", "group": "Flight and combat", "label": "Thargoid hyperdiction"},
    {"key": "underattack", "group": "Flight and combat", "label": "Under attack"},
    {"key": "danger", "group": "Flight and combat", "label": "Hostile contact"},
    {"key": "pirate", "group": "Flight and combat", "label": "Pirate comms: nearby, scanning your cargo, attack or interdiction coming, gave up"},
    {"key": "hunter", "group": "Flight and combat", "label": "A bounty hunter, hitman or assassin comes for you"},
    {"key": "wanted", "group": "Flight and combat", "label": "Wanted target in your sights, with its bounty"},
    {"key": "shields", "group": "Flight and combat", "label": "Shields down"},
    {"key": "hull", "group": "Flight and combat", "label": "Hull damage"},
    {"key": "heat", "group": "Flight and combat", "label": "Heat warning"},
    {"key": "overheat", "group": "Flight and combat", "label": "Overheating"},
    {"key": "heatdamage", "group": "Flight and combat", "label": "Taking heat damage"},
    {"key": "shutdown", "group": "Flight and combat", "label": "Thargoid shutdown pulse"},
    {"key": "died", "group": "Flight and combat", "label": "Ship destroyed"},
    {"key": "resurrect", "group": "Flight and combat", "label": "Rebuy paid"},
    {"key": "rebuy", "group": "Flight and combat", "label": "Credits against the rebuy on undocking"},
    {"key": "limpets", "group": "Flight and combat", "label": "Undocking with limpet controllers and no limpets"},
    {"key": "lowfuel", "group": "Travel", "label": "Fuel low (25%, then 20, 15, 10 and 5)"},
    {"key": "routefuel", "group": "Travel", "label": "Plotted route runs dry before a scoopable star"},
    {"key": "nofuel", "group": "Travel", "label": "Out of fuel"},
    {"key": "star", "group": "Travel", "label": "Next star is a neutron, white dwarf, black hole or not scoopable"},
    {"key": "boosted", "group": "Travel", "label": "Boosted jump done"},
    {"key": "sco", "group": "Travel", "label": "Long overcharge on a hull not built for it"},
    {"key": "docking", "group": "Travel", "label": "Docking granted or denied"},
    {"key": "glide", "group": "Travel", "label": "Glide"},
    {"key": "gravity", "group": "Dangers", "label": "Approach and glide on a body of 1 g or more, graded for your ship"},
    {"key": "gravity-system", "group": "Dangers", "label": "Jumping to a system with landable bodies of 1 g or more"},
    {"key": "gravity-scan", "group": "Dangers", "label": "A landable body of 1 g or more scanned that nobody had reported"},
    {"key": "gravity-unknown", "group": "Dangers", "label": "Approaching a body whose gravity the app does not know"},
    {"key": "sink", "group": "Dangers", "label": "Falling too fast toward the ground"},
    {"key": "close-star", "group": "Dangers", "label": "A second star close to where you arrive"},
    {"key": "losses", "group": "Dangers", "label": "Jumping to a system where many ships are lost"},
    {"key": "destination", "group": "Dangers", "label": "Dangers at the end of the route you plot"},
    {"key": "scanned", "group": "Law", "label": "Being scanned, and cargo scans with stolen goods"},
    {"key": "crime", "group": "Law", "label": "Crime recorded"},
    {"key": "wanted-system", "group": "Law", "label": "Wanted in the system you arrive in"},
    {"key": "bounty-here", "group": "Law", "label": "Arriving where a faction has a bounty on this ship"},
    {"key": "stolen-security", "group": "Law", "label": "Stolen cargo on arrival in a high or medium security system"},
    {"key": "anarchy", "group": "Law", "label": "Arriving in an anarchy"},
    {"key": "legal", "group": "Law", "label": "Legal state changes (wanted, illegal cargo, speeding)"},
    {"key": "security", "group": "Law", "label": "Security comms: a cargo scan or an investigation starts"},
    {"key": "thargoid", "group": "Signals", "label": "Arriving where Thargoids are active, with the war state"},
    {"key": "signal", "group": "Signals", "label": "Non-human signals with threat, conflict zones, mission targets"},
    {"key": "oxygen", "group": "On foot", "label": "Suit oxygen low"},
    {"key": "health", "group": "On foot", "label": "Suit health low"},
    {"key": "temp", "group": "On foot", "label": "Suit temperature critical"},
    {"key": "body", "group": "Exploration", "label": "Valuable body scanned"},
    {"key": "notable", "group": "Exploration", "label": "Notable body: landable with rings or air, high g, fast spin, close orbits and binaries, shepherd and nested moons, wide rings, uncommon stars and more"},
    {"key": "premium", "group": "Exploration", "label": "All six premium jump boost materials in this system"},
    {"key": "surface", "group": "Exploration", "label": "All 25 surface materials in this system"},
    {"key": "bio", "group": "Exploration", "label": "Biological signals on a body"},
    {"key": "bio-far", "group": "Exploration", "label": "Far enough from earlier samples for the next one"},
    {"key": "bio-done", "group": "Exploration", "label": "Species analyzed, with its value"},
    {"key": "codex", "group": "Exploration", "label": "New codex entry"},
    {"key": "hge", "group": "Exploration", "label": "High grade emissions"},
    {"key": "unsold", "group": "Exploration", "label": "Much unsold data aboard"},
    {"key": "invite", "group": "Progress", "label": "Engineer invitation"},
    {"key": "promo", "group": "Progress", "label": "Promotion"},
    {"key": "cap", "group": "Progress", "label": "Material store full"},
    {"key": "mat-target", "group": "Progress", "label": "A material reaches what the engineering wishlist needs"},
    {"key": "mission", "group": "Progress", "label": "Mission expiring (1 h, 30 min, 10 min)"},
    {"key": "mission-left", "group": "Progress", "label": "Left a mission's destination with under 30 minutes on it"},
    {"key": "handin", "group": "Progress", "label": "Missions that end at the station you dock at"},
    {"key": "missions-done", "group": "Progress", "label": "Every mission handed in"},
    {"key": "pp-cycle", "group": "Progress", "label": "Powerplay cycle turns within the hour (pledged only)"},
    {"key": "carrier", "group": "Fleet carrier", "label": "Your carrier's jump: countdown, lockdown, cooldown"},
    {"key": "colony-market", "group": "Colonisation", "label": "A market stocks goods a site needs"},
    {"key": "colony-done", "group": "Colonisation", "label": "Construction complete"},
    {"key": "colony-claim", "group": "Colonisation", "label": "Claim made: deploy the beacon"},
    {"key": "tick", "group": "Background simulation", "label": "Daily BGS tick while you play"},
    {"key": "server", "group": "Game", "label": "Frontier's servers report trouble, and when it clears"},
    {"key": "galnet", "group": "Game", "label": "New GalNet articles since your last session"},
]


def rule_of(key: str) -> str:
    return key.split(":", 1)[0]


# Quiet contexts (alerts.quiet_on_foot, alerts.quiet_mining): every alert is still shown, but only danger alerts and
# the rules that belong to the context are spoken.
CONTEXT_RULES: dict[str, set[str]] = {"on_foot": {"oxygen", "health", "temp"}, "mining": {"cap", "mat-target"}}
CONTEXT_WORDS = {"on_foot": "on foot", "mining": "mining"}
MINING_EVENTS = {"ProspectedAsteroid", "MiningRefined", "AsteroidCracked"}
# The journal has no "mining" state; a prospector, refinery or crack event this recent counts as mining, until a
# jump, supercruise or docking ends it.
MINING_WINDOW = 600.0


def spoken_line(a: Alert, lines: dict[str, str]) -> str:
    """What the voice says: the rule's own line from the Alerts page when set, else the app's."""
    own = a.speak or a.title
    custom = (lines.get(rule_of(a.key)) or "").strip()
    return custom.replace("{line}", own).replace("{title}", a.title) if custom else own


def quiet_in(context: str, a: Alert) -> bool:
    return bool(context) and a.severity != "danger" and rule_of(a.key) not in CONTEXT_RULES.get(context, set())


class AlertEngine:
    def __init__(self, keep: int = 200):
        self.recent: list[Alert] = []
        self.keep = keep
        self._last: dict[str, float] = {}
        self._flags = 0
        self._flags2 = 0
        self._legal = ""
        self._fuel_warned = False
        self._fuel_step = 100
        self._system = ""
        # NPC message keys seen, stem to count ("Pirate_OnStartScanCargo"), so the intent table can grow.
        self.npc_keys: dict[str, int] = {}
        self.npc_keys_new = False
        self._bio_far: tuple[str, int, int] | None = None
        self._notable: dict[str, int] = {}
        # Set by the runtime: the wishlist's material needs, {symbol: {count, for}}.
        self.material_targets: Callable[[CommanderState], dict[str, dict[str, Any]]] | None = None
        self._seen_flags = False
        self._sco_since = 0.0
        self._mining_at = 0.0
        # Gravity in g by body name, from system reports, for bodies not scanned this visit.
        self.known_g: dict[str, float] = {}
        self._altitudes: list[tuple[float, float]] = []

    def context(self, now: float | None = None) -> str:
        """'on_foot', 'mining' or '' for the quiet contexts."""
        if self._flags2 & F2_ON_FOOT:
            return "on_foot"
        recent = self._mining_at and (now or time.time()) - self._mining_at < MINING_WINDOW
        if recent and not self._flags & (F_SUPERCRUISE | F_DOCKED):
            return "mining"
        return ""

    # ------------------------------------------------------------------ helpers
    def _emit(self, out: list[Alert], key: str, severity: str, title: str, detail: str = "", speak: str = "",
              cooldown: float = 30.0, event: str = "") -> None:
        now = time.time()
        if now - self._last.get(key, 0) < cooldown:
            return
        self._last[key] = now
        a = Alert(key=key, severity=severity, title=title, detail=detail, speak=speak, event=event)
        out.append(a)
        self.recent.append(a)
        if len(self.recent) > self.keep:
            del self.recent[0]

    # ------------------------------------------------------------------ system dangers
    def on_hazards(self, v: dict[str, Any], ahead: bool = False) -> list[Alert]:
        """A system report (advisor.hazards.view): for the system being entered, or `ahead` for a route's last stop."""
        out: list[Alert] = []
        system = v["system"]
        self.known_g.update(v["gravities"])
        heavy, rec = v["bodies"], v["record"]
        bad_record = rec if rec and rec["level"] != "typical" else None
        if ahead:
            parts = [_heavy_words(heavy)] if heavy and heavy[0]["level"] >= 2 else []
            parts += [_star_words(v["stars"])] if v["stars"] else []
            parts += [_loss_words(bad_record)] if bad_record else []
            if parts:
                sev = "danger" if heavy and heavy[0]["severity"] == "danger" else "warn"
                self._emit(out, f"destination:{system}", sev, f"Dangers at your destination, {system}", " ".join(parts), speak=f"Dangers at your destination, {system}", cooldown=3600, event="NavRoute")
            return out
        if heavy:
            top = heavy[0]
            # One step quieter than on approach for a mild body: here it is only news that such a body exists.
            sev = "info" if top["level"] == 1 else top["severity"]
            ship = f" Graded one step worse for this ship: {'; '.join(v['ship'])}." if top["raised"] else ""
            count = f"{len(heavy)} landable {'body' if len(heavy) == 1 else 'bodies'} of 1 g or more"
            self._emit(out, f"gravity-system:{system}", sev, f"{top['label']} gravity in {system}: {top['g']:.1f} g on {top['body']}",
                       f"{count}. {_heavy_words(heavy)}{ship} {top['advice']}", speak=f"{top['label']} gravity in this system. {top['body']}, {top['g']:.1f} g", cooldown=1800, event="FSDJump")
        if v["stars"]:
            self._emit(out, f"close-star:{system}", "warn", f"Stars close together in {system}", f"{_star_words(v['stars'])} Throttle down on arrival and look for it before you scoop or turn.",
                       speak="Second star close to arrival", cooldown=1800, event="FSDJump")
        if bad_record:
            why = " ".join(v["clues"]) or "Nothing the app knows about the system explains it, so stay alert."
            self._emit(out, f"losses:{system}", "warn", f"Many ships are lost in {system}", f"{_loss_words(bad_record)} {why}", speak="Many ships are lost in this system", cooldown=6 * 3600, event="FSDJump")
        return out

    def _gravity(self, state: CommanderState, name: str) -> float:
        """g at the surface of a body, from this visit's scan or a system report; 0 when unknown."""
        body = next((b for b in state.bodies.values() if b.body_name == name), None)
        return body.surface_gravity / G if body and body.surface_gravity else self.known_g.get(name, 0.0)

    def _sinking(self, out: list[Alert], status: dict[str, Any], state: CommanderState, flying: bool) -> None:
        alt = status.get("Altitude")
        try:
            at = _parse_iso(str(status.get("timestamp") or ""))
        except ValueError:
            return
        if not flying or alt is None or float(alt) > SINK_CEILING_M:
            self._altitudes = []
            return
        # Status.json stamps whole seconds, so the rate is taken over two to five of them.
        self._altitudes = [(t, a) for t, a in self._altitudes if 0 <= at - t <= 5]
        old = next(((t, a) for t, a in self._altitudes if at - t >= 2), None)
        self._altitudes.append((at, float(alt)))
        if old is None:
            return
        rate = (old[1] - float(alt)) / (at - old[0])
        name = str(status.get("BodyName") or state.location.body)
        g = self._gravity(state, name)
        seconds, slowest = SINK_HEAVY if g >= 1.5 else SINK
        if rate >= slowest and float(alt) / rate < seconds:
            self._emit(out, "sink", "danger", f"Pull up: falling {rate:.0f} m/s at {float(alt):,.0f} m",
                       (f"{g:.1f} g on {name}. " if g else "") + "Level the ship and thrust up. It keeps falling for a while after you do.", speak="Pull up", cooldown=8, event="Status")

    # ------------------------------------------------------------------ BGS tick
    def on_tick(self, at: str, state: CommanderState) -> list[Alert]:
        out: list[Alert] = []
        try:
            when = datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(UTC).strftime("%H:%M")
        except ValueError:
            return out
        loc = state.location
        detail = "Influence, states and conflict days have moved."
        if loc.system and loc.factions:
            detail += f" What the app shows for {loc.system} is from before it until you jump out and back, or relog."
        live = [c for c in loc.conflicts if str(c.get("Status", "")).lower() == "active"]
        if live:
            kind = {"civilwar": "civil war"}.get(str(live[0].get("WarType", "")).lower(), str(live[0].get("WarType", "")).lower() or "conflict")
            detail += f" The {kind} here is on its next day; the last day's result shows when you come back in."
        self._emit(out, "tick", "info", f"BGS tick at {when} UTC", detail, speak="Background simulation tick", cooldown=3600, event="tick")
        return out

    # ------------------------------------------------------------------ market (Market.json)
    def on_market(self, state: CommanderState) -> list[Alert]:
        """Docked at a market that stocks what a site you are hauling for still needs."""
        out: list[Alert] = []
        stock = state.market_stock
        if not stock or not state.location.docked or state.market_stock_id != state.location.market_id:
            return out
        for d in state.depots.values():
            if d.complete or d.failed or not d.mine or d.market_id == state.market_stock_id:
                continue
            have = [(n, stock[n.name]) for n in d.needs if n.required > n.provided and n.name in stock]
            if not have:
                continue
            have.sort(key=lambda x: -(x[0].required - x[0].provided))
            parts = [f"{x[1]['label'] or x[0].label or x[0].name} ({x[0].required - x[0].provided:,} t left, {x[1]['stock']:,} in stock)" for x in have[:4]]
            more = f" and {len(have) - 4} more" if len(have) > 4 else ""
            # Imported here: the colonisation advisor pulls in the Spansh source, which alerts do not need otherwise.
            from openelite.advisor.colonisation import station_label

            self._emit(out, f"colony-market:{state.market_stock_id}:{d.market_id}", "info", f"This market sells {len(have)} of the goods {station_label(d.station) or 'your site'} needs",
                       ", ".join(parts) + more + ".", cooldown=1800, event="Market")
        return out

    # ------------------------------------------------------------------ journal events
    def on_event(self, ev: dict[str, Any], state: CommanderState) -> list[Alert]:
        out: list[Alert] = []
        name = ev.get("event", "")
        loc = lambda k: ev.get(f"{k}_Localised") or ev.get(k) or ""  # noqa: E731
        if name in MINING_EVENTS or (name == "LaunchDrone" and ev.get("Type") in ("Prospector", "Collection")):
            self._mining_at = time.time()
        elif name in ("FSDJump", "SupercruiseEntry", "Docked", "Died"):
            self._mining_at = 0.0

        if name == "Interdicted" and ev.get("IsThargoid"):
            self._emit(out, "hyperdiction", "danger", "Hyperdiction", "Thargoids pulled you out. Stay still and drop any Thargoid cargo; they leave unless you shoot.", speak="Hyperdiction", cooldown=30, event=name)
        elif name == "Interdicted":
            who = loc("Interdictor") or ("a Thargoid" if ev.get("IsThargoid") else "an unknown ship")
            if ev.get("Submitted"):
                self._emit(out, "interdicted", "warn", f"Pulled out of supercruise by {who}", "You submitted; the FSD cools down fast. Fight or jump.", event=name)
            else:
                self._emit(out, "interdicted", "info", f"Escaped interdiction by {who}", event=name)
        elif name == "UnderAttack":
            self._emit(out, "underattack", "danger", "Under attack", speak="Under attack", cooldown=20, event=name)
        elif name == "ShipTargeted" and ev.get("TargetLocked") and int(ev.get("ScanStage") or 0) >= 3:
            if ev.get("LegalStatus") == "Wanted" and int(ev.get("Bounty") or 0) > 0:
                pilot = loc("PilotName") or "unknown pilot"
                ship = loc("Ship") or "ship"
                bounty = int(ev.get("Bounty") or 0)
                self._emit(out, f"wanted:{pilot}", "info", f"Wanted target: {pilot} in a {ship}", f"Bounty {bounty:,} Cr, {loc('PilotRank') or 'rank unknown'}.",
                           speak=f"Wanted {ship}, {bounty // 1000} thousand credits", cooldown=120, event=name)
        elif name == "Scanned":
            kind = str(ev.get("ScanType") or "")
            stolen = sum(state.cargo_stolen.values()) if state.cargo_stolen else 0
            if kind == "Cargo" and stolen:
                self._emit(out, "scanned", "danger", "Cargo scan with stolen goods on board", "Break the scan: boost away or drop into supercruise.", speak="Cargo scan, you carry stolen goods", cooldown=20, event=name)
            else:
                self._emit(out, "scanned", "info", f"You are being scanned ({kind.lower() or 'unknown'})", cooldown=20, event=name)
        elif name == "CommitCrime":
            crime = str(ev.get("CrimeType") or "crime").replace("_", " ")
            fine = int(ev.get("Fine") or 0)
            bounty = int(ev.get("Bounty") or 0)
            cost = f"bounty {bounty:,} Cr" if bounty else f"fine {fine:,} Cr" if fine else ""
            self._emit(out, f"crime:{crime}", "warn", f"Crime recorded: {crime}", f"{cost} from {ev.get('Faction') or 'local authority'}.".strip(), speak=f"Crime recorded, {crime}", cooldown=10, event=name)
        elif name in ("FSDJump", "Location") and ev.get("Wanted"):
            self._emit(out, "wanted-system", "warn", f"You are wanted in {ev.get('StarSystem') or 'this system'}", "Security will scan and attack. Pay it off or stay clear of the station.", speak="You are wanted in this system", cooldown=60, event=name)
        elif name == "HullDamage":
            health = float(ev.get("Health") or 1.0)
            if health < 0.5 and ev.get("PlayerPilot", True) and not ev.get("Fighter"):
                sev = "danger" if health < 0.3 else "warn"
                self._emit(out, "hull", sev, f"Hull at {round(health * 100)}%", speak=f"Hull {round(health * 100)} percent", cooldown=15, event=name)
        elif name == "HeatWarning":
            self._emit(out, "heat", "warn", "Heat warning", "Throttle down, deploy a heat sink or stop scooping.", speak="Heat warning", cooldown=20, event=name)
        elif name == "HeatDamage":
            self._emit(out, "heatdamage", "danger", "Taking heat damage", speak="Taking heat damage", cooldown=10, event=name)
        elif name == "ShieldState" and ev.get("ShieldsUp") is False:
            self._emit(out, "shields", "danger", "Shields down", speak="Shields down", cooldown=20, event=name)
        elif name == "StartJump" and ev.get("JumpType") == "Hyperspace":
            cls = str(ev.get("StarClass") or "")
            target = ev.get("StarSystem") or "the next system"
            if cls in NEUTRON:
                self._emit(out, f"star:{target}", "warn", f"Next star is a neutron star ({target})", "Arrive throttled down. Scoop the jet cone only if you mean to; it damages the FSD a little each time.", speak="Neutron star ahead", cooldown=5, event=name)
            elif cls in WHITE_DWARF:
                self._emit(out, f"star:{target}", "warn", f"Next star is a white dwarf ({target})", "Small, hot, and its cone is tighter than a neutron's. Do not fly into it by accident.", speak="White dwarf ahead", cooldown=5, event=name)
            elif cls in BLACK_HOLE:
                self._emit(out, f"star:{target}", "warn", f"Next star is a black hole ({target})", "No light, nothing to scoop, lensing hides it. Throttle down on arrival.", speak="Black hole ahead", cooldown=5, event=name)
            elif cls and cls[0] not in SCOOPABLE and state.fuel_capacity and state.fuel_level / state.fuel_capacity < 0.5:
                self._emit(out, f"star:{target}", "info", f"Next star ({cls}) cannot be scooped", f"Fuel at {round(100 * state.fuel_level / state.fuel_capacity)}%.", cooldown=5, event=name)
        elif name == "EngineerProgress" and ev.get("Progress") == "Invited" and ev.get("Engineer"):
            self._emit(out, f"invite:{ev['Engineer']}", "info", f"Invitation from {ev['Engineer']}", "Open the Engineers page for the unlock hand-in.", speak=f"Invitation from {ev['Engineer']}", cooldown=3600, event=name)
        elif name == "Promotion":
            for k, v in ev.items():
                if k not in ("event", "timestamp"):
                    self._emit(out, f"promo:{k}", "info", f"Promoted: {k} rank {v}", speak=f"{k} rank up", cooldown=60, event=name)
        elif name == "MaterialCollected":
            sym = str(ev.get("Name") or "").lower()
            self._material_target(out, state, sym, int(ev.get("Count") or 1), name)
            info = materials_by_symbol().get(sym)
            if info and info.cap:
                have = 0
                for store in (state.materials.raw, state.materials.manufactured, state.materials.encoded):
                    have = max(have, int(store.get(sym, 0)))
                if have >= info.cap:
                    self._emit(out, f"cap:{sym}", "info", f"{info.name} is full ({info.cap})", "Anything more is lost. Trade some down at a material trader.", speak=f"{info.name} full", cooldown=600, event=name)
        elif name == "SystemsShutdown":
            self._emit(out, "shutdown", "danger", "Systems shut down", "Thargoid pulse. Nothing works for a few seconds; do not panic-boost when it returns.", speak="Systems shut down", cooldown=30, event=name)
        elif name == "Died":
            self._emit(out, "died", "info", "Ship destroyed", "Rebuy at the station screen. Vouchers on board are gone.", cooldown=5, event=name)
        elif name == "ReceiveText" and ev.get("Channel") == "npc":
            self._npc(out, str(ev.get("Message") or ""), loc("Message"), state)
        elif name == "DockingDenied":
            reason = str(ev.get("Reason") or "")
            words = {"NoSpace": "no free pad", "TooLarge": "your ship is too large", "Hostile": "the station is hostile to you", "Offences": "outstanding offences", "Distance": "too far away", "ActiveFighter": "recall your fighter first", "NoReason": "no reason given", "RestrictedAccess": "restricted access"}
            self._emit(out, "docking", "warn", f"Docking denied: {words.get(reason, reason)}", speak="Docking denied", cooldown=10, event=name)
        elif name == "DockingGranted":
            pad = ev.get("LandingPad")
            self._emit(out, "docking", "info", f"Docking granted, pad {pad}", speak=f"Pad {pad}", cooldown=5, event=name)
        elif name == "CodexEntry" and ev.get("IsNewEntry"):
            self._emit(out, f"codex:{ev.get('Name')}", "info", f"New codex entry: {loc('Name')}", str(loc("SubCategory") or ""), speak="New codex entry", cooldown=60, event=name)
        elif name == "Scan":
            cls = str(ev.get("PlanetClass") or "")
            tf = str(ev.get("TerraformState") or "")
            if cls in VALUABLE_PLANETS or tf == "Terraformable":
                fresh = not ev.get("WasDiscovered")
                what = cls if cls in VALUABLE_PLANETS else f"terraformable {cls.lower()}"
                # Imported here so the alert module stays free of the advisor at startup.
                from openelite.advisor.exploration import body_value

                worth = body_value(planet=cls, terraform=tf, mass=float(ev.get("MassEM") or 0), first_discovery=fresh,
                                   mapped=True, first_mapped=not ev.get("WasMapped", True), efficient=True, odyssey=not state.session.game_version.startswith("3."))
                self._emit(out, f"body:{ev.get('BodyName')}", "info", f"{'Undiscovered ' if fresh else ''}{what}: {ev.get('BodyName')}", f"Worth about {worth / 1e6:.1f}M Cr mapped with no more probes than the target.", speak=f"{'Undiscovered ' if fresh else ''}{what}", cooldown=5, event=name)
        elif name == "FSSSignalDiscovered":
            self._signal(out, ev, state)
            if "VeryValuableSalvage" in str(ev.get("USSType") or ""):
                self._emit(out, "hge", "info", "High grade emissions in this system", f"Threat {ev.get('ThreatLevel', '?')}. Grade 5 materials; the faction's allegiance and state decide which.", speak="High grade emissions", cooldown=120, event=name)
        elif name == "SAASignalsFound":
            genuses = ev.get("Genuses") or []
            if genuses:
                detail = ", ".join(g.get("Genus_Localised") or g.get("Genus", "") for g in genuses)
                body = state.bodies.get(int(ev.get("BodyID") or 0))
                if body is not None:
                    # Imported here so the species data loads on the first mapped body, not at startup.
                    from openelite.advisor.exobiology import body_view

                    bv = body_view(state, body)
                    if bv["high"]:
                        worth = f"{bv['low'] / 1e6:.1f}M" if bv["low"] == bv["high"] else f"{bv['low'] / 1e6:.1f}M to {bv['high'] / 1e6:.1f}M"
                        detail += f". Worth {worth} Cr" + (f", up to x{bv['multiplier']} as first footfall" if bv["first_footfall"] else "") + "."
                    from openelite.advisor.exobiology import never_logged

                    new = never_logged(state, bv)
                    if new:
                        names = ", ".join(s["name"] for s in new[:3]) + (f" and {len(new) - 3} more" if len(new) > 3 else "")
                        detail += f" Not analyzed in your journals yet: {names}."
                self._emit(out, f"bio:{ev.get('BodyName')}", "info", f"{len(genuses)} biological {'signal' if len(genuses) == 1 else 'signals'} on {ev.get('BodyName')}", detail, cooldown=5, event=name)

        if name in ("FSDJump", "Location"):
            self._law_on_arrival(out, ev, state, name)
        if name == "Scan" and ev.get("Landable") and float(ev.get("SurfaceGravity") or 0) >= G and ev.get("BodyName") not in self.known_g:
            from openelite.advisor.hazards import landing, ship_factors

            g = float(ev["SurfaceGravity"]) / G
            self.known_g[str(ev.get("BodyName"))] = g
            v = landing(g, ship_factors(state))
            self._emit(out, f"gravity-scan:{ev.get('BodyName')}", "info" if v["level"] == 1 else v["severity"], f"{v['label']} gravity: {g:.1f} g on {ev.get('BodyName')}",
                       f"{v['meaning']} {v['advice']}", speak=f"{v['label']} gravity, {g:.1f} g", cooldown=1800, event=name)
        if name in ("Scan", "FSSBodySignals", "SAASignalsFound") and ev.get("BodyID") is not None:
            self._notable_body(out, state, int(ev["BodyID"]), name)
        elif name == "FSSAllBodiesFound":
            from openelite.advisor.callouts import premium_system, surface_system

            if surface_system(state):
                self._emit(out, f"surface:{ev.get('SystemAddress') or state.location.system}", "info", "All 25 surface materials here",
                           "Every raw material a planet surface can hold is on a body in this system.", speak="Every surface material in this system", cooldown=3600, event=name)
            where = premium_system(state)
            if where:
                self._emit(out, f"premium:{ev.get('SystemAddress') or state.location.system}", "info", "All six premium jump boost materials here",
                           "; ".join(f"{m.capitalize()} on {b}" for m, b in where.items()) + ".", speak="Premium boost materials in this system", cooldown=3600, event=name)
        if name == "ScanOrganic" and ev.get("ScanType") == "Analyse":
            from openelite.advisor.exobiology import species_of

            sp = species_of(str(ev.get("Species") or ""), str(ev.get("Species_Localised") or ""))
            label = (sp or {}).get("name") or ev.get("Species_Localised") or "Species"
            value = (sp or {}).get("value")
            self._emit(out, f"bio-done:{ev.get('Species')}:{ev.get('Body')}", "info", f"Analyzed: {label}",
                       f"{value:,} Cr at Vista Genomics." if value else "Sell it at Vista Genomics.", speak=f"{label} complete", cooldown=60, event=name)
        if name == "FSDJump":
            self._left_mission_space(out, state, self._system)
            self._thargoid(out, ev)
        if name in ("FSDJump", "NavRoute"):
            self._route_fuel(out, state, name)
        if name == "Docked":
            here = str(ev.get("StationName") or "").lower()
            ending = [m for m in state.missions.values() if here and m.destination_station.lower() == here]
            if ending:
                names = "; ".join(_mission_name(m) for m in ending[:3])
                self._emit(out, f"handin:{ev.get('MarketID') or here}", "info", f"{len(ending)} {'mission ends' if len(ending) == 1 else 'missions end'} here",
                           f"{names}. Check the mission board's Missions tab to hand in.", speak=f"{len(ending)} {'mission' if len(ending) == 1 else 'missions'} to hand in here", cooldown=600, event=name)
        elif name == "MissionCompleted" and not state.missions:
            self._emit(out, "missions-done", "info", "Every mission handed in", "Nothing left in the log.", speak="All missions complete", cooldown=60, event=name)
        if name not in ("FSDJump", "CarrierJump", "Location"):
            # Read before a jump lands, so an FSDJump knows the system it left.
            self._system = state.location.system

        # Tips with a trigger of their own (kb/tips.yaml names these keys).
        if name == "FSDJump":
            if ev.get("BoostUsed"):
                self._emit(out, "boosted", "info", "Boosted jump done", "Each boost wears the frame shift drive about 1%. Check its integrity in the modules panel; repair with the AFMU before it nears 80%.", cooldown=60, event=name)
            n_sys = len(state.unsold_exploration_systems)
            n_org = len(state.unsold_organic)
            if n_sys >= 20 or n_org >= 5:
                self._emit(out, "unsold", "info", f"Unsold data aboard: {n_sys} systems, {n_org} organic samples", "It dies with the ship. Sell at the next Universal Cartographics or Vista Genomics.", cooldown=3600, event=name)
        elif name == "Undocked":
            ship = state.current_ship
            ctrls = sorted({_limpet_word(m.item) for m in ship.modules if "dronecontrol" in m.item.lower()}) if ship else []
            if ctrls and not state.cargo.get("drones"):
                self._emit(out, "limpets", "warn", "No limpets aboard", f"This ship has {', '.join(ctrls)} limpet {'controller' if len(ctrls) == 1 else 'controllers'} and the hold has none. Dock again and buy some before the trip.",
                           speak="No limpets aboard", cooldown=1800, event=name)
            if ship and ship.rebuy:
                if state.credits < ship.rebuy:
                    self._emit(out, "rebuy", "danger", "Credits below the rebuy", f"{state.credits:,} Cr against {ship.rebuy:,} Cr. One death and the ship is gone or on loan.", speak="Credits below rebuy", cooldown=1800, event=name)
                elif state.credits < 2 * ship.rebuy:
                    self._emit(out, "rebuy", "info", "Less than two rebuys in the bank", f"{state.credits:,} Cr against a rebuy of {ship.rebuy:,} Cr.", cooldown=1800, event=name)
        elif name == "ColonisationConstructionDepot":
            d = state.depots.get(int(ev.get("MarketID") or 0))
            if d and d.complete and d.completed_at == ev.get("timestamp"):
                from openelite.advisor.colonisation import station_label
                from openelite.advisor.powerplay import cycle_bounds

                turn = cycle_bounds(datetime.now(UTC))[1]
                self._emit(out, f"colony-done:{d.market_id}", "info", f"Construction complete: {station_label(d.station) or d.system}",
                           f"It opens after the weekly server tick, {turn.day} {turn:%b} about {turn:%H:%M} UTC. Do not leave a ship docked at a Colonisation Ship when it finishes.",
                           speak="Construction complete", cooldown=3600, event=name)
        elif name == "ColonisationSystemClaim":
            try:
                by = datetime.fromisoformat(str(ev.get("timestamp", "")).replace("Z", "+00:00")) + timedelta(hours=24)
            except ValueError:
                by = None
            when = f" by {by.day} {by:%b %H:%M} UTC" if by else " within 24 hours"
            self._emit(out, f"colony-claim:{ev.get('SystemAddress')}", "warn", f"Claimed {ev.get('StarSystem', 'the system')}: deploy the beacon{when}",
                       "Fly there and deploy it from the System Colonisation Suite, or the claim lapses and the system opens to others.", speak="Deploy the colonisation beacon within 24 hours", cooldown=3600, event=name)
        elif name == "Resurrect":
            cost = int(ev.get("Cost") or 0)
            self._emit(out, "resurrect", "info", f"Rebuy paid: {cost:,} Cr" if cost else "Back at the station", "Cargo, unsold data and bonds are gone. Courier missions survive if you wore an Odyssey suit.", cooldown=5, event=name)
        elif name == "ApproachBody":
            where = str(ev.get("Body") or "")
            g = self._gravity(state, where)
            if g >= 1.0:
                self._heavy_landing(out, state, where, g, name)
            elif not g and where:
                self._emit(out, f"gravity-unknown:{where}", "warn", f"Gravity unknown on {where}", "Neither this visit's scans nor the system report has it. Read it on the system map before you go lower.",
                           speak="Gravity unknown. Check the system map", cooldown=600, event=name)
        return out

    def _heavy_landing(self, out: list[Alert], state: CommanderState, body: str, g: float, event: str, stage: str = "") -> None:
        # Imported here: alerts load at startup and most sessions never land on a heavy body.
        from openelite.advisor.hazards import landing, ship_factors

        v = landing(g, ship_factors(state))
        detail = [v["meaning"], v["advice"]]
        if v["raised"]:
            detail.append(f"One step worse than the gravity alone: {'; '.join(v['factors'])}.")
        if not v["walk"]:
            detail.append("Too heavy to leave the ship on foot.")
        self._emit(out, f"gravity:{stage}{body}", v["severity"], f"{v['label']} landing: {g:.1f} g on {body}", " ".join(detail),
                   speak=f"{v['label']} landing, {g:.1f} g", cooldown=600, event=event)

    def _npc(self, out: list[Alert], msg: str, text: str, state: CommanderState) -> None:
        got = npc_intent(msg)
        if not got:
            return
        role, intent, stem = got
        if stem not in self.npc_keys:
            self.npc_keys_new = True
        self.npc_keys[stem] = self.npc_keys.get(stem, 0) + 1
        stolen = bool(state.cargo_stolen and sum(state.cargo_stolen.values()))
        if role == "Pirate":
            title, sev, speak = {
                "scan": ("Pirate scanning your cargo", "danger" if stolen else "warn", "Pirate scanning your cargo"),
                "interdiction": ("Pirate interdiction coming", "danger", "Pirate interdiction incoming"),
                "attack": ("Pirate attack coming", "danger", "Pirate attack incoming"),
                "leaving": ("Pirate lost interest", "info", ""),
            }.get(intent, ("Pirate nearby", "warn", "Pirate nearby"))
            detail = text + (" You carry stolen goods." if stolen and intent == "scan" else "")
            self._emit(out, f"pirate:{intent or 'near'}", sev, title, detail, speak=speak, cooldown=45, event="ReceiveText")
        elif role in NPC_HUNTERS and intent in ("attack", "interdiction", "arrival", ""):
            who = NPC_HUNTERS[role]
            sev = "danger" if intent in ("attack", "interdiction") else "warn"
            self._emit(out, f"hunter:{role}", sev, f"{who} coming for you", text, speak=f"{who} coming for you", cooldown=60, event="ReceiveText")
        elif role in NPC_AUTHORITY and intent in ("scan", "arrival"):
            if intent == "scan":
                self._emit(out, "security:scan", "warn" if stolen else "info", "Security scan starting",
                           (text + " Stolen goods aboard: a scan that finds them means a fine and the goods taken.") if stolen else text,
                           speak="Security scan" if stolen else "", cooldown=45, event="ReceiveText")
            else:
                self._emit(out, "security:arrival", "info", "Security investigating", text, cooldown=120, event="ReceiveText")

    def _thargoid(self, out: list[Alert], ev: dict[str, Any]) -> None:
        tw = ev.get("ThargoidWar") or {}
        state = str(tw.get("CurrentState") or "")
        if not state:
            return
        word = state.replace("Thargoid_", "").replace("_", " ").lower()
        sev = "danger" if word in ("controlled", "stronghold", "titan") else "info" if word == "recovery" else "warn"
        bits = []
        if tw.get("WarProgress") is not None:
            bits.append(f"war progress {float(tw['WarProgress']) * 100:.0f}%")
        if tw.get("RemainingPorts"):
            bits.append(f"{tw['RemainingPorts']} ports left to free")
        if tw.get("EstimatedRemainingTime"):
            bits.append(f"{tw['EstimatedRemainingTime']} left")
        advice = "Stations may be damaged or closed; Thargoid ships hunt here. Bring AX weapons or keep moving." if sev != "info" else "The fighting is over here; stations are rebuilding."
        self._emit(out, f"thargoid:{ev.get('SystemAddress') or ev.get('StarSystem')}", sev, f"Thargoid {word}: {ev.get('StarSystem') or 'this system'}",
                   (_sentence(", ".join(bits)) if bits else "") + advice, speak=f"Thargoid {word} system", cooldown=3600, event="FSDJump")

    def _signal(self, out: list[Alert], ev: dict[str, Any], state: CommanderState) -> None:
        from openelite.journal.state import signal_kind

        kind = signal_kind(ev)
        where = ev.get("SystemAddress") or state.location.system
        name = ev.get("SignalName_Localised") or ev.get("SignalName") or ""
        if kind == "non-human":
            threat = ev.get("ThreatLevel")
            self._emit(out, f"signal:nhss:{where}:{threat}", "warn", f"Non-human signal source, threat {threat if threat is not None else '?'}",
                       "Thargoids. Higher threat means more and bigger ships; without AX weapons, leave it alone.", speak="Non-human signal source", cooldown=600, event="FSSSignalDiscovered")
        elif kind in ("conflict zone", "ax conflict zone"):
            self._emit(out, f"signal:cz:{where}", "warn" if kind == "ax conflict zone" else "info", f"{'AX conflict zone' if kind == 'ax conflict zone' else 'Conflict zone'} here",
                       f"{name}. Pick a side in the right-hand panel before you shoot; This system lists every signal.", speak="Conflict zone in this system", cooldown=900, event="FSSSignalDiscovered")
        elif kind == "mission target":
            self._emit(out, f"signal:target:{where}", "info", "Mission target signal here", str(ev.get("USSType_Localised") or name), speak="Mission target found", cooldown=300, event="FSSSignalDiscovered")

    def _law_on_arrival(self, out: list[Alert], ev: dict[str, Any], state: CommanderState, name: str) -> None:
        system = ev.get("StarSystem") or "this system"
        addr = ev.get("SystemAddress") or system
        present = {str(f.get("Name") or "") for f in ev.get("Factions") or []}
        ship = state.current_ship_id or 0
        owed = [b for b in state.bounties if b["ship_id"] == ship and b["faction"] in present]
        # FSDJump.Wanted already raised "You are wanted in"; this covers the other factions present.
        if owed and not ev.get("Wanted"):
            total = sum(b["amount"] for b in owed)
            names = ", ".join(b["faction"] for b in owed[:3])
            self._emit(out, f"bounty-here:{addr}", "warn", f"This ship has a bounty with {names}",
                       f"{total:,} Cr from your journals, not paid yet. Their police and bounty hunters can attack you in their space. "
                       "Pay it at an Interstellar Factors contact (Find a station).", speak="This ship has a bounty with a faction here", cooldown=600, event=name)
        sec = str(ev.get("SystemSecurity") or "").lower()
        stolen = sum(state.cargo_stolen.values()) if state.cargo_stolen else 0
        level = "high" if "_high" in sec else "medium" if "_medium" in sec else ""
        if stolen and level:
            self._emit(out, f"stolen-security:{addr}", "warn", f"Stolen cargo in a {level} security system",
                       f"{stolen} t aboard. Police scan ships near stations and nav beacons, and a scan that finds it means a fine and the goods taken. "
                       "Sell it at a black market (Find a station) and keep moving.", speak=f"Stolen cargo, {level} security", cooldown=600, event=name)
        if name == "FSDJump" and ("anarchy" in sec or "lawless" in sec):
            self._emit(out, f"anarchy:{addr}", "info", f"{system} is an anarchy",
                       "No system authority: nobody answers if you are attacked, and crimes here carry no fine or bounty. Pirates gather in places like this.",
                       cooldown=3600, event=name)

    # ------------------------------------------------------------------ status file
    def on_status(self, status: dict[str, Any], state: CommanderState) -> list[Alert]:
        out: list[Alert] = []
        flags = int(status.get("Flags") or 0)
        flags2 = int(status.get("Flags2") or 0)
        prev, prev2 = self._flags, self._flags2
        self._flags, self._flags2 = flags, flags2
        first = not self._seen_flags
        self._seen_flags = True
        # On foot the first field is often all zero and only Flags2 carries state, so an empty
        # first field alone is not "game not running"; both empty is.
        if first or (not flags and not flags2):
            return out

        rising = flags & ~prev
        falling = prev & ~flags
        in_ship = bool(flags & F_IN_MAIN_SHIP) and not (flags & (F_DOCKED | F_LANDED))

        if rising & F_BEING_INTERDICTED:
            self._emit(out, "interdiction", "danger", "Interdiction in progress", "Submit (throttle to zero) for a quick escape, or fight the escape vector.", speak="Interdiction", cooldown=15)
        if rising & F_OVERHEATING:
            self._emit(out, "overheat", "danger", "Overheating", "Throttle down or deploy a heat sink.", speak="Overheating", cooldown=20)
        if rising & F_LOW_FUEL:
            self._emit(out, "lowfuel", "warn", "Fuel low", "Under 25%. Plot to a scoopable star (K, G, B, F, O, A or M).", speak="Fuel low", cooldown=300)
        if (falling & F_SHIELDS_UP) and in_ship and (flags & F_IN_DANGER):
            self._emit(out, "shields", "danger", "Shields down", speak="Shields down", cooldown=20)
        if rising & F_IN_DANGER and in_ship:
            self._emit(out, "danger", "warn", "Hostile contact", "Something is attacking or about to. Check the radar.", speak="Hostile contact", cooldown=45)
        rising2 = flags2 & ~prev2
        on_course = in_ship and flags & F_HAS_LAT_LONG and not flags & (F_SUPERCRUISE | F_ALT_AVERAGE) and not flags2 & F2_GLIDE
        self._sinking(out, status, state, bool(on_course))
        if rising2 & F2_GLIDE:
            body = str(status.get("BodyName") or state.location.body)
            g = self._gravity(state, body)
            if g >= 1.5:
                self._heavy_landing(out, state, body, g, "Status", stage="glide:")
            self._emit(out, "glide", "info", "In glide", "Keep the descent angle out of the red zone; glide ends at 3 km.", speak="Glide", cooldown=60)
        if flags2 & F2_SCO:
            if not self._sco_since:
                self._sco_since = time.time()
            elif time.time() - self._sco_since > SCO_LONG_BURST_S and not _sco_hull(state):
                self._emit(out, "sco", "warn", "Long overcharge on a hull not built for it", "Heat and fuel climb fast on this hull. Pulse the overcharge in short bursts.", speak="Overcharge running long", cooldown=120)
        else:
            self._sco_since = 0.0
        fuel = status.get("Fuel") or {}
        main = fuel.get("FuelMain") if isinstance(fuel, dict) else None
        # Under 0.3 t the out-of-fuel rule below speaks instead.
        if main is not None and float(main) >= 0.3 and state.fuel_capacity and in_ship and not (flags & F_SCOOPING):
            pct = 100 * float(main) / state.fuel_capacity
            if pct >= 25:
                self._fuel_step = 100
            else:
                step = min((s for s in (20, 15, 10, 5) if pct < s), default=0)
                if step and step < self._fuel_step:
                    self._fuel_step = step
                    self._emit(out, f"lowfuel:{step}", "danger" if step <= 5 else "warn", f"Fuel under {step}%", f"{float(main):.1f} t left. Plot to a scoopable star (K, G, B, F, O, A or M).",
                               speak=f"Fuel under {step} percent", cooldown=600)
        if main is not None and in_ship and float(main) < 0.3 and not (flags & F_SCOOPING) and state.fuel_capacity:
            self._emit(out, "nofuel", "danger", "Out of fuel", "Quit to the main menu to stop the oxygen timer, then call the Fuel Rats at fuelrats.com/i-need-fuel.", speak="Out of fuel. Quit to the menu and call the Fuel Rats.", cooldown=600)
        if flags2 & F2_ON_FOOT:
            if rising2 & F2_LOW_OXYGEN:
                self._emit(out, "oxygen", "danger", "Suit oxygen low", "Get to your ship, a settlement with air, or an SRV.", speak="Oxygen low", cooldown=60)
            if rising2 & F2_LOW_HEALTH:
                self._emit(out, "health", "danger", "Suit health low", speak="Health low", cooldown=30)
            if rising2 & (F2_VERY_HOT | F2_VERY_COLD):
                self._emit(out, "temp", "warn", "Suit temperature critical", speak="Temperature critical", cooldown=120)

        cur = state.organic_current
        if cur and int(cur.get("stage") or 0) in (1, 2):
            self._bio_distance(out, state)

        legal = str(status.get("LegalState") or "")
        if legal != self._legal:
            self._legal = legal
            if legal in LEGAL_WORDS:
                sev = "danger" if legal in ("Wanted", "WantedEnemy", "Hostile") else "warn"
                self._emit(out, f"legal:{legal}", sev, LEGAL_WORDS[legal], speak=LEGAL_WORDS[legal], cooldown=60)

        return out

    def _notable_body(self, out: list[Alert], state: CommanderState, body_id: int, event: str) -> None:
        from openelite.advisor.callouts import body_notes, related

        b = state.bodies.get(body_id)
        if not b or not b.body_name:
            return
        # A moon scanned before its parent, or the first of a binary pair, gains notes when the other is scanned.
        for x in [b, *related(b, state.bodies)]:
            notes = body_notes(x, state.bodies)
            # Said again only when a later scan adds to what was said (life signals come after the first scan).
            if len(notes) > self._notable.get(x.body_name, 0):
                self._notable[x.body_name] = len(notes)
                self._emit(out, f"notable:{x.body_name}:{len(notes)}", "info", f"Notable: {x.body_name}", _sentence("; ".join(notes)).strip(), cooldown=5, event=event)

    def _material_target(self, out: list[Alert], state: CommanderState, sym: str, gained: int, event: str) -> None:
        if not self.material_targets or not sym or gained <= 0:
            return
        try:
            target = self.material_targets(state).get(sym)
        except Exception:
            return
        if not target:
            return
        have = max(int(store.get(sym, 0)) for store in (state.materials.raw, state.materials.manufactured, state.materials.encoded))
        # Once, at the event that brings the count up to the total the wishlist needs.
        need = target["count"]
        if have >= need > have - gained:
            info = materials_by_symbol().get(sym)
            label = info.name if info else sym
            self._emit(out, f"mat-target:{sym}", "info", f"{label}: {have} of {need}, enough for the wishlist", "For " + "; ".join(target["for"][:3]) + ".",
                       speak=f"{label} enough for the wishlist", cooldown=300, event=event)

    def _bio_distance(self, out: list[Alert], state: CommanderState) -> None:
        from openelite.advisor.exobiology import sampling

        smp = sampling(state)
        if not smp or not smp["positioned"]:
            return
        mark = (smp["species"], smp["stage"], len(smp["distances"]))
        if smp["far_enough"] and self._bio_far != mark:
            self._bio_far = mark
            near = min(d for d in smp["distances"] if d is not None)
            self._emit(out, f"bio-far:{smp['species']}:{smp['stage']}", "info", f"Far enough for the next {smp['species']} sample",
                       f"{near:,} m from the nearest earlier sample; this genus needs {smp['colony_m']:,} m.", speak="Far enough for the next sample", cooldown=20)
        elif smp["far_enough"] is False and self._bio_far == mark:
            # Walked back inside the range: say it again when out of it.
            self._bio_far = None

    # ------------------------------------------------------------------ public feeds
    def on_server(self, before: str, now: dict[str, Any]) -> list[Alert]:
        out: list[Alert] = []
        status = now.get("status") or ""
        if status and status != "Good" and status != before:
            self._emit(out, "server:trouble", "warn", f"Frontier servers: {status}", now.get("message") or "Expect disconnects or a failed login until it clears.",
                       speak="Frontier servers report trouble", cooldown=1800)
        elif status == "Good" and before and before != "Good":
            self._emit(out, "server:good", "info", "Frontier servers back to normal", cooldown=600)
        return out

    def on_galnet(self, titles: list[str]) -> list[Alert]:
        out: list[Alert] = []
        if titles:
            n = len(titles)
            self._emit(out, "galnet", "info", f"{n} new GalNet {'article' if n == 1 else 'articles'}", "; ".join(titles[:3]) + (f"; and {n - 3} more" if n > 3 else "") + ". This system lists them.",
                       speak=f"{n} new GalNet {'article' if n == 1 else 'articles'}", cooldown=600)
        return out

    # ------------------------------------------------------------------ clock
    def on_clock(self, state: CommanderState, now: float | None = None) -> list[Alert]:
        """Rules that run on time, not on events: the runtime calls this every few seconds while the game runs."""
        out: list[Alert] = []
        now = time.time() if now is None else now
        for m in state.missions.values():
            left = _left(m.expiry, now)
            if left is not None and 0 < left < 3600:
                step = 10 if left < 600 else 30 if left < 1800 else 60
                mins = int(left // 60)
                self._emit(out, f"mission:{m.mission_id}:{step}", "danger" if step == 10 else "warn", f"Mission expires in {mins} min", _mission_name(m),
                           speak=f"Mission expires in {mins} minutes", cooldown=3600)
        self._carrier_clock(out, state, now)
        if state.powerplay.power:
            from openelite.advisor.powerplay import cycle_bounds

            turn = cycle_bounds(datetime.fromtimestamp(now, UTC))[1]
            left = turn.timestamp() - now
            if 0 < left <= 3600:
                self._emit(out, f"pp-cycle:{turn:%Y%m%d}", "info", f"Powerplay cycle turns in {int(left // 60)} min",
                           "The weekly turn settles control of each system; merits after it count toward the next cycle.", speak="Powerplay cycle turns within the hour", cooldown=7200)
        return out

    def _carrier_clock(self, out: list[Alert], state: CommanderState, now: float) -> None:
        cj = state.carrier_jump
        left = _left(cj.get("departure", ""), now)
        if left is None or left > 600 or left < -1800:
            return
        dest = cj.get("body") or cj.get("system") or "its destination"
        # Timings from the wiki's Fleet Carrier page: no cancelling in the last 10 minutes, lockdown at 3:20,
        # the jump done about 1:10 after departure, then a 5 minute cooldown.
        stages = [
            (600, "info", f"Carrier jumps to {dest} in 10 minutes", "It can no longer be canceled.", "Carrier jump in ten minutes"),
            (300, "info", f"Carrier jumps to {dest} in 5 minutes", "Lockdown starts at 3:20: dock now if you are going with it.", "Carrier jump in five minutes"),
            (200, "warn", "Carrier lockdown", "Pads close and services stop until the jump is done. Ships aboard go with it.", "Carrier lockdown"),
            (60, "info", f"Carrier jump to {dest} in one minute", "", "Carrier jump in one minute"),
            (0, "info", f"Carrier jumping to {dest}", "Pads reopen when it arrives, about a minute from now.", "Carrier jumping"),
            (-370, "info", "Carrier can jump again", "The five minute cooldown after the jump is over (about; the game does not log it).", "Carrier cooldown over"),
        ]
        current = None
        for stage in stages:
            if left <= stage[0]:
                current = stage
        if current:
            t, sev, title, detail, speak = current
            self._emit(out, f"carrier:{cj.get('departure')}:{t}", sev, title, detail, speak=speak, cooldown=3600)

    def _left_mission_space(self, out: list[Alert], state: CommanderState, left_system: str) -> None:
        if not left_system:
            return
        for m in state.missions.values():
            left = _left(m.expiry, time.time())
            if m.destination_system.lower() == left_system.lower() and left is not None and 0 < left < 1800:
                self._emit(out, f"mission-left:{m.mission_id}", "warn", f"Left {left_system} with {int(left // 60)} min on a mission there", _mission_name(m),
                           speak="You left a mission destination with under thirty minutes", cooldown=1800, event="FSDJump")

    def _route_fuel(self, out: list[Alert], state: CommanderState, name: str) -> None:
        route = state.nav_route
        here = state.location.system.lower()
        idx = next((i for i, r in enumerate(route) if str(r.get("StarSystem") or "").lower() == here), None)
        if idx is None or not state.fuel_per_jump:
            return
        rest = route[idx + 1:]
        recent = state.fuel_per_jump[-5:]
        per = sum(recent) / len(recent)
        if not rest or per <= 0:
            return
        can = int(state.fuel_level // per)
        if can >= len(rest):
            return
        first = next((i + 1 for i, r in enumerate(rest) if _scoopable(str(r.get("StarClass") or ""))), None)
        if first is not None and first <= can:
            return
        where = f"the next scoopable star is jump {first}" if first else "no star on the rest of the route can be scooped"
        self._emit(out, f"routefuel:{here}", "warn", f"Fuel for about {can} {'jump' if can == 1 else 'jumps'}; {where}",
                   f"{state.fuel_level:.1f} t aboard at {per:.2f} t a jump (your last {len(recent)}). Replot through a K, G, B, F, O, A or M star, or refuel first.",
                   speak="Not enough fuel to reach a scoopable star on this route", cooldown=600, event=name)


def _heavy_words(heavy: list[dict[str, Any]]) -> str:
    names = ", ".join(f"{b['body']} {b['g']:.1f} g ({b['label'].lower()})" for b in heavy[:4])
    return names + (f" and {len(heavy) - 4} more" if len(heavy) > 4 else "") + "."


def _star_words(stars: list[dict[str, Any]]) -> str:
    return "; ".join(f"{s['star']} ({s['kind']}) is {s['distance_ls']:g} ls from where you arrive" for s in stars[:3]) + "."


def _loss_words(rec: dict[str, Any]) -> str:
    recent = f" {rec['deaths_week']} losses in the last week." if rec["recent"] else ""
    return f"EDSM has {rec['deaths']:,} ships lost for {rec['arrivals']:,} arrivals, {rec['per_100']:g} per 100 (about {rec['typical_per_100']} is usual in busy systems).{recent}"


def _sco_hulls() -> set[str]:
    return {str(r.get("symbol", "")).lower() for r in kb_load("ships").get("ships", []) if r.get("sco")}


def _sco_hull(state: CommanderState) -> bool:
    ship = state.current_ship
    return bool(ship) and (ship.ship_type or "").lower() in _sco_hulls()


NPC_HUNTERS = {"BountyHunter": "Bounty hunter", "Hitman": "Hitman", "Assassin": "Assassin"}
NPC_AUTHORITY = {"Police", "Military", "AXMilitary", "ATR", "Authority"}
# Message keys come from the journal (for example "$Pirate_OnStartScanCargo07;"); the stems below were read
# in other open readers of the journal (edna, ED-AI-Companion, ED-AFK-Monitor) and are facts about the game.
NPC_LEAVING = ("NotEnoughCargo", "OnNoCargoFound", "ThreatTooHigh", "LargeCargoIgnoreThreat")


def npc_intent(msg: str) -> tuple[str, str, str] | None:
    """'$Pirate_OnStartScanCargo07;' -> ('Pirate', 'scan', 'Pirate_OnStartScanCargo')."""
    m = re.match(r"^\$([A-Za-z]+)_([A-Za-z]+)", msg)
    if not m:
        return None
    role, what = m.group(1), m.group(2)
    if what.startswith(NPC_LEAVING):
        intent = "leaving"
    elif "ScanCargo" in what or what.startswith("StartScan"):
        intent = "scan"
    elif "Interdiction" in what:
        intent = "interdiction"
    elif "Attack" in what or what.startswith("Threaten") or "Hostile" in what:
        intent = "attack"
    elif what.startswith("Arriv"):
        intent = "arrival"
    else:
        intent = ""
    return role, intent, f"{role}_{what}"


LIMPET_WORDS = {"collection": "collector", "prospector": "prospector", "fueltransfer": "fuel transfer", "repair": "repair", "resourcesiphon": "hatch breaker",
                "decontamination": "decontamination", "recon": "recon", "unkvesselresearch": "research", "mining": "mining multi", "xeno": "xeno multi",
                "operations": "operations multi", "rescue": "rescue multi", "universal": "universal multi"}


def _limpet_word(item: str) -> str:
    low = item.lower()
    return next((w for k, w in LIMPET_WORDS.items() if f"control_{k}" in low or f"control{k}" in low), "limpet")


def _sentence(s: str) -> str:
    return s[:1].upper() + s[1:] + ". "


def _left(iso: str, now: float) -> float | None:
    if not iso:
        return None
    try:
        return _parse_iso(iso) - now
    except ValueError:
        return None


def _scoopable(cls: str) -> bool:
    """'K', 'M_RedGiant', 'B_BlueWhiteSuperGiant' scoop; 'MS', 'TTS', white dwarfs and the rest do not."""
    return cls.split("_")[0] in SCOOPABLE


def _mission_name(m: Any) -> str:
    return m.name_localised or m.name.replace("Mission_", "").replace("_name", "").replace("_", " ")


def _parse_iso(s: str) -> float:
    from datetime import datetime

    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC).timestamp()
