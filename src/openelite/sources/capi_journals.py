"""Journals from Frontier for days this PC has none of: the companion API keeps a server-side copy
of each day's journal (`/journal/YYYY/MM/DD`; 204 when the commander did not play, 206 while the
day is still open). Frontier keeps about 25 days, so this fills recent gaps, for example after
playing on another computer or a reinstall that cleared the journal folder.

One request a minute, the pace EDCD's notes ask of every cAPI client, shared with the Pull button
through `Capi.last_pull_at`. Days are saved as ordinary journal files under the data folder
(`capi/journals/Journal.<day>T000000.00.log`) and replayed after the local files of earlier days;
the game's folder is never written to.
"""

from __future__ import annotations

import json
import threading
import time
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from openelite.journal.reader import list_journal_files, sort_key
from openelite.sources.capi import Capi, CapiError

DAYS_KEPT = 25
GAP = 60.0


def local_days(files: list[Path]) -> set[str]:
    return {sort_key(f)[0][:10] for f in files if sort_key(f)[0]}


def missing_days(have: set[str], today: date, back: int = DAYS_KEPT) -> list[str]:
    """Days before today, newest first, that no local journal file starts on."""
    out = []
    for i in range(1, back + 1):
        d = (today - timedelta(days=i)).isoformat()
        if d not in have:
            out.append(d)
    return out


def replay_files(local: list[Path], folder: Path) -> list[Path]:
    """Local journals plus Frontier's copies of the days the local folder lacks, in time order."""
    have = local_days(local)
    extra = [f for f in list_journal_files(folder) if sort_key(f)[0][:10] not in have] if folder.is_dir() else []
    return sorted(local + extra, key=sort_key)


class CapiJournals:
    def __init__(self, capi: Capi, local: Callable[[], list[Path]], on_saved: Callable[[], None] = lambda: None,
                 gap: float = GAP, today: Callable[[], date] = lambda: datetime.now(UTC).date(), sleep: Callable[[float], None] | None = None):
        self.capi = capi
        self.local = local
        self.on_saved = on_saved
        self.gap = gap
        self.today = today
        self.folder = capi.folder / "journals"
        self.state_path = capi.folder / "journals.json"
        self._stop = threading.Event()
        self._sleep = sleep or (lambda s: self._stop.wait(s))
        self._thread: threading.Thread | None = None
        self.error = ""
        self.checked: dict[str, str] = self._load()

    def _load(self) -> dict[str, str]:
        try:
            d = json.loads(self.state_path.read_text(encoding="utf-8"))
            return {k: v for k, v in d.items() if isinstance(v, str)} if isinstance(d, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save(self) -> None:
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(self.checked, indent=1, sort_keys=True), encoding="utf-8")

    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def todo(self) -> list[str]:
        """Missing days not settled yet: never asked, or asked while the day was still open."""
        saved = local_days(list_journal_files(self.folder)) if self.folder.is_dir() else set()
        return [d for d in missing_days(local_days(self.local()), self.today()) if d not in saved and self.checked.get(d) != "none"]

    def start(self) -> dict[str, Any]:
        if not self.capi.connected:
            raise ValueError("Connect the Frontier companion API in Settings first.")
        if not self.running:
            self.error = ""
            self._stop.clear()
            self._thread = threading.Thread(target=self._run, name="capi-journals", daemon=True)
            self._thread.start()
        return self.status()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        saved = 0
        tried: set[str] = set()
        try:
            while not self._stop.is_set():
                days = [d for d in self.todo() if d not in tried]
                if not days:
                    break
                tried.add(days[0])
                wait = self.gap - (time.time() - self.capi.last_pull_at)
                if wait > 0:
                    self._sleep(wait)
                    if self._stop.is_set():
                        break
                saved += self.step(days[0])
        except CapiError as e:
            self.error = str(e)
        except Exception as e:  # network
            self.error = f"Could not reach Frontier ({type(e).__name__}). Press Continue to try again."
        if saved:
            self.on_saved()

    def step(self, day: str) -> int:
        """Ask for one day; returns 1 when a journal was saved."""
        self.capi.last_pull_at = time.time()
        status, text = self.capi.journal(day)
        if status == 204 or (status == 200 and not text.strip()):
            self.checked[day] = "none"
            self._save()
            return 0
        if status == 206:
            # Frontier has not closed the day: count it as not done, so a later run asks again.
            self.checked[day] = "open"
            self._save()
            return 0
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / f"Journal.{day}T000000.00.log").write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
        self.checked[day] = "saved"
        self._save()
        return 1

    def status(self) -> dict[str, Any]:
        files = list_journal_files(self.folder) if self.folder.is_dir() else []
        missing = missing_days(local_days(self.local()), self.today())
        todo = self.todo()
        return {
            "connected": self.capi.connected, "running": self.running, "error": self.error,
            "missing": len(missing), "saved": len(files), "no_play": sum(1 for d in missing if self.checked.get(d) == "none"),
            "todo": len(todo), "minutes_left": round(len(todo) * self.gap / 60), "folder": str(self.folder),
            "days": sorted((sort_key(f)[0][:10] for f in files), reverse=True),
        }
