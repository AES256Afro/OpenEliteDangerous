"""EDSM flight log: journal events uploaded to the commander's own EDSM account.

Follows EDMC's plugins/edsm.py (read 2026-12-17): events EDSM does not want are dropped (its
`discard` list, refreshed daily, with a vendored copy as the fallback), each event carries the
system, coordinates, station and ship id the journal had at that moment, and the reply's msgnum
decides what happened: 1xx stored, 2xx refused, 5xx kept by EDSM for later. Only live events go,
only from the Live galaxy, never from alpha or beta journals.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from typing import Any

import httpx

from openelite import __version__
from openelite.journal.state import CommanderState
from openelite.kb.loader import kb_dir
from openelite.sources.batch import BatchSender, SendResult
from openelite.sources.http import Cache

BASE = "https://www.edsm.net"
UPLOAD = f"{BASE}/api-journal-v1"
DISCARD = f"{UPLOAD}/discard"
RANKS = f"{BASE}/api-commander-v1/get-ranks"
SOFTWARE = "OpenEliteDangerous"
USER_AGENT = f"EDCD-{SOFTWARE}-{__version__}"

Credentials = Callable[[], tuple[str, str]]  # commander name, api key

MSG = {
    100: "stored", 101: "already stored", 102: "older than the latest stored", 103: "duplicate",
    201: "missing commander name or API key", 202: "invalid API key", 203: "commander not found", 204: "item type not found",
}


def _live_galaxy(state: CommanderState) -> bool:
    v = (state.session.game_version or "4").split(".")[0]
    try:
        return int(v) >= 4
    except ValueError:
        return True


class EdsmUploader(BatchSender):
    name = "edsm"
    interval = 15.0
    max_batch = 100

    def __init__(self, credentials: Credentials, cache: Cache | None = None, enabled: Callable[[], bool] = lambda: True, transport: httpx.BaseTransport | None = None):
        super().__init__(enabled)
        self.credentials = credentials
        self.cache = cache
        self._client = httpx.Client(timeout=httpx.Timeout(30.0), headers={"User-Agent": USER_AGENT}, transport=transport)
        self._discard: set[str] | None = None
        self.game_version = ""
        self.game_build = ""

    # ------------------------------------------------------------------ what EDSM does not want
    def discard_list(self) -> set[str]:
        if self._discard is not None:
            return self._discard
        names: list[str] = []
        if self.cache is not None:
            try:
                data, _age = self.cache.get_json(DISCARD, ttl=86400)
                if isinstance(data, list):
                    names = [str(x) for x in data]
            except Exception:
                names = []
        if not names:
            try:
                names = [str(x) for x in json.loads((kb_dir() / "vendor" / "edsm" / "discard.json").read_text(encoding="utf-8"))]
            except (OSError, ValueError):
                names = []
        self._discard = set(names)
        return self._discard

    # ------------------------------------------------------------------ queueing
    def on_event(self, ev: dict[str, Any], state: CommanderState) -> None:
        name = str(ev.get("event") or "")
        if not name or name in self.discard_list() or not _live_galaxy(state):
            return
        if name == "Fileheader":
            self.game_version = str(ev.get("gameversion") or "")
            self.game_build = str(ev.get("build") or "").strip()
        self.game_version = self.game_version or state.session.game_version
        self.game_build = self.game_build or state.session.build
        entry = dict(ev)
        loc = state.location
        entry["_systemName"] = loc.system or None
        entry["_systemCoordinates"] = list(loc.star_pos) if loc.star_pos else None
        entry["_stationName"] = loc.station or None
        entry["_shipId"] = state.current_ship_id or None
        self.submit([entry])

    # ------------------------------------------------------------------ sending
    def _label(self, batch: list[dict[str, Any]]) -> str:
        names = sorted({str(e.get("event")) for e in batch})
        return ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")

    def _send(self, batch: list[dict[str, Any]]) -> SendResult:
        cmdr, key = self.credentials()
        if not cmdr or not key:
            return SendResult(ok=False, block="EDSM needs your commander name and API key in Settings.", retry=True)
        data = {
            "commanderName": cmdr,
            "apiKey": key,
            "fromSoftware": SOFTWARE,
            "fromSoftwareVersion": __version__,
            "fromGameVersion": self.game_version,
            "fromGameBuild": self.game_build,
            "message": json.dumps(batch, ensure_ascii=False),
        }
        r = self._client.post(UPLOAD, data=data)
        if r.status_code == 429 or r.status_code >= 500:
            reset = r.headers.get("X-Rate-Limit-Reset")
            wait = ""
            if reset and reset.isdigit():
                wait = f" (limit resets in {max(0, int(reset) - int(time.time()))} s)"
            return SendResult(ok=False, error=f"EDSM answered {r.status_code}{wait}; trying again later.", retry=True)
        r.raise_for_status()
        reply = r.json()
        msgnum = int(reply.get("msgnum") or 0)
        msg = str(reply.get("msg") or MSG.get(msgnum, ""))
        if msgnum // 100 == 2:
            block = f"EDSM: {msg}. Check the commander name and API key in Settings." if msgnum in (201, 202, 203) else ""
            return SendResult(ok=False, error=f"EDSM {msgnum}: {msg}", retry=False, block=block)
        if msgnum // 100 == 5:
            # EDSM kept the events to process later: nothing to resend.
            return SendResult(ok=True, accepted=len(batch), error=f"EDSM {msgnum}: {msg}")
        accepted = rejected = 0
        notes = []
        for e, re_ in zip(batch, reply.get("events") or [], strict=False):
            n = int((re_ or {}).get("msgnum") or 0)
            if n // 100 == 1:
                accepted += 1
            else:
                rejected += 1
                notes.append(f"{e.get('event')}: {n} {(re_ or {}).get('msg') or MSG.get(n, '')}".strip())
        accepted += max(0, len(batch) - accepted - rejected)
        return SendResult(ok=True, accepted=accepted, rejected=rejected, notes=notes)

    # ------------------------------------------------------------------ checks
    def test(self, cmdr: str, key: str) -> dict[str, Any]:
        """get-ranks with the key: proves the name and key match an EDSM account."""
        if not cmdr or not key:
            return {"ok": False, "error": "Enter the commander name and the API key first."}
        try:
            r = self._client.get(RANKS, params={"commanderName": cmdr, "apiKey": key})
            r.raise_for_status()
            reply = r.json()
        except (httpx.HTTPError, ValueError) as e:
            return {"ok": False, "error": f"Could not reach EDSM: {e}"}
        msgnum = int(reply.get("msgnum") or 0)
        if msgnum != 100:
            return {"ok": False, "error": f"EDSM {msgnum}: {reply.get('msg') or MSG.get(msgnum, 'refused')}"}
        self.unblock()
        ranks = reply.get("ranksVerbose") or reply.get("ranks") or {}
        return {"ok": True, "ranks": ranks, "url": f"{BASE}/en/user/profile/cmdr/{cmdr.replace(' ', '+')}", "discarded": len(self.discard_list())}
