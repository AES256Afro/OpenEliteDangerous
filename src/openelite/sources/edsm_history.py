"""EDSM travel history: the systems in the commander's own EDSM flight log from before the oldest
journal on this PC, so the map and visit counts cover years the journals here do not.

`api-logs-v1/get-logs` returns at most one week per request and allows 360 requests an hour per
user (EDSM's API page, read through the Wayback Machine copy of 2026-02-16). The import walks
backward a week at a time from the first journal event to the game's launch on 2014-12-16, one
request every 11 seconds, then looks up coordinates for the systems found, 25 names a request.
Progress is saved after every request, so it resumes after a restart. The import reads only; it
never writes to EDSM.
"""

from __future__ import annotations

import json
import threading
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx

from openelite.sources.edsm_sync import BASE, USER_AGENT, Credentials

GET_LOGS = f"{BASE}/api-logs-v1/get-logs"
SYSTEMS = f"{BASE}/api-v1/systems"
LAUNCH = datetime(2014, 12, 16, tzinfo=UTC)
WEEK = timedelta(days=7)
PACE = 11.0
COORD_PACE = 3.0
BATCH = 25
FMT = "%Y-%m-%d %H:%M:%S"

MSG = {
    201: "EDSM wants a commander name: add it in Settings.",
    202: "EDSM wants an API key: add it in Settings.",
    203: "EDSM does not know that commander name and API key together. Check both in Settings.",
}


class SlowDown(Exception):
    pass


def _when(text: str) -> datetime | None:
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return None


def _iso(d: datetime) -> str:
    return d.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _blank() -> dict[str, Any]:
    return {"systems": {}, "until": "", "cursor": "", "logs_done": False, "coords_done": False, "error": "", "requests": 0, "updated": ""}


class EdsmHistory:
    def __init__(self, path: Path, credentials: Credentials, transport: httpx.BaseTransport | None = None,
                 pace: float = PACE, coord_pace: float = COORD_PACE, now: Callable[[], datetime] = lambda: datetime.now(UTC)):
        self.path = path
        self.credentials = credentials
        self.pace = pace
        self.coord_pace = coord_pace
        self.now = now
        self._client = httpx.Client(timeout=httpx.Timeout(30.0), headers={"User-Agent": USER_AGENT}, transport=transport)
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.data = self._load()

    # ------------------------------------------------------------------ storage
    def _load(self) -> dict[str, Any]:
        try:
            d = json.loads(self.path.read_text(encoding="utf-8"))
            return {**_blank(), **d} if isinstance(d, dict) else _blank()
        except (OSError, ValueError):
            return _blank()

    def _save(self) -> None:
        self.data["updated"] = _iso(self.now())
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data), encoding="utf-8")
        tmp.replace(self.path)

    # ------------------------------------------------------------------ control
    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def start(self, journal_since: str) -> dict[str, Any]:
        cmdr, key = self.credentials()
        if not cmdr or not key:
            raise ValueError("Add your EDSM commander name and API key in Settings first.")
        with self._lock:
            if self.running:
                return self.status()
            if not self.data["until"]:
                start = _when(journal_since) or self.now()
                self.data["until"] = _iso(start)
            self.data["error"] = ""
            self._stop.clear()
            self._thread = threading.Thread(target=self._run, name="edsm-history", daemon=True)
            self._thread.start()
        return self.status()

    def stop(self) -> None:
        self._stop.set()

    def reset(self) -> None:
        self.stop()
        if self._thread:
            self._thread.join(timeout=5)
        with self._lock:
            self.data = _blank()
            self.path.unlink(missing_ok=True)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                more, wait = self.step()
            except SlowDown:
                with self._lock:
                    self.data["error"] = "EDSM asked to slow down; trying again in two minutes."
                self._stop.wait(120)
                continue
            except Exception as e:  # network or EDSM refusing
                with self._lock:
                    self.data["error"] = str(e) if isinstance(e, ValueError) else f"EDSM did not answer ({type(e).__name__}). Press Continue to try again."
                    self._save()
                return
            if not more:
                return
            self._stop.wait(wait)

    # ------------------------------------------------------------------ work
    def step(self) -> tuple[bool, float]:
        """One request. Returns (more to do, seconds to wait before the next)."""
        if not self.data["logs_done"]:
            self._logs_step()
            return True, self.pace
        if not self.data["coords_done"]:
            more = self._coords_step()
            return more, self.coord_pace
        return False, 0.0

    def _logs_step(self) -> None:
        end = _when(self.data["cursor"] or self.data["until"]) or self.now()
        if end <= LAUNCH:
            with self._lock:
                self.data["logs_done"] = True
                self._save()
            return
        start = max(end - WEEK, LAUNCH)
        cmdr, key = self.credentials()
        # Windows are [start, end): EDSM's dates are inclusive, so the end stops a second short.
        r = self._client.get(GET_LOGS, params={"commanderName": cmdr, "apiKey": key, "startDateTime": start.strftime(FMT),
                                               "endDateTime": (end - timedelta(seconds=1)).strftime(FMT)})
        if r.status_code == 429:
            raise SlowDown()
        r.raise_for_status()
        body = r.json()
        num = int(body.get("msgnum") or 0)
        if num == 429:
            raise SlowDown()
        if num != 100:
            raise ValueError(MSG.get(num, f"EDSM answered {num}: {body.get('msg', '')}"))
        with self._lock:
            for log in body.get("logs") or []:
                name = str(log.get("system") or "").strip()
                when = str(log.get("date") or "").replace(" ", "T") + "Z"
                if not name:
                    continue
                s = self.data["systems"].setdefault(name.lower(), {"name": name, "first": when, "last": when, "visits": 0, "coords": None})
                s["visits"] += 1
                s["first"] = min(s["first"], when)
                s["last"] = max(s["last"], when)
            self.data["cursor"] = _iso(start)
            self.data["requests"] += 1
            if start <= LAUNCH:
                self.data["logs_done"] = True
            self._save()

    def _coords_step(self) -> bool:
        with self._lock:
            todo = [s["name"] for s in self.data["systems"].values() if s.get("coords") is None][:BATCH]
            if not todo:
                self.data["coords_done"] = True
                self._save()
                return False
        r = self._client.get(SYSTEMS, params={"systemName[]": todo, "showCoordinates": 1, "showId": 1})
        if r.status_code == 429:
            raise SlowDown()
        r.raise_for_status()
        found = {}
        for s in r.json() if isinstance(r.json(), list) else []:
            c = s.get("coords") or {}
            if s.get("name") and c:
                found[s["name"].lower()] = ([float(c["x"]), float(c["y"]), float(c["z"])], int(s.get("id64") or 0))
        with self._lock:
            for name in todo:
                s = self.data["systems"].get(name.lower())
                if s is None:
                    continue
                coords, id64 = found.get(name.lower(), ([], 0))
                s["coords"] = coords
                if id64:
                    s["id64"] = id64
            self.data["requests"] += 1
            self._save()
        return True

    # ------------------------------------------------------------------ views
    def status(self) -> dict[str, Any]:
        d = self.data
        systems = d["systems"].values()
        cursor = d["cursor"] or d["until"]
        total = (_when(d["until"]) - LAUNCH).days if _when(d["until"]) else 0
        done = (_when(d["until"]) - (_when(cursor) or LAUNCH)).days if _when(d["until"]) and cursor else 0
        phase = "done" if d["coords_done"] else ("coords" if d["logs_done"] else ("logs" if d["until"] else "idle"))
        return {
            "phase": phase, "running": self.running, "error": d["error"], "until": d["until"], "back_to": cursor,
            "days_done": max(0, done), "days_total": max(0, total), "systems": len(d["systems"]),
            "with_coords": sum(1 for s in systems if s.get("coords")), "visits": sum(s["visits"] for s in d["systems"].values()),
            "requests": d["requests"], "updated": d["updated"],
            "minutes_left": round(((max(0, total - done) / 7) * self.pace + sum(1 for s in d["systems"].values() if s.get("coords") is None) / BATCH * self.coord_pace) / 60),
        }

    def older_visits(self) -> dict[str, dict[str, Any]]:
        """Systems from the import that have coordinates, keyed by lower-case name, for the map."""
        with self._lock:
            return {k: {"name": s["name"], "coords": s["coords"], "visits": s["visits"], "last_visit": s["last"]}
                    for k, s in self.data["systems"].items() if s.get("coords")}
