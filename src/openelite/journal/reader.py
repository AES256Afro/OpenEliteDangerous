"""Reading journal files and the companion JSON files.

The game appends one JSON object per line to Journal.<timestamp>.<part>.log and rewrites the
companion files (Status.json, Cargo.json, ...) whole. Two file name styles exist:
Journal.2026-12-17T133233.01.log (since 4.0) and Journal.221231235959.01.log (older). Both
sort correctly once the timestamp is normalised.
"""

from __future__ import annotations

import json
import logging
import re
import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

NAME_RE = re.compile(
    r"^Journal(?:Alpha|Beta)?\.(?P<stamp>\d{4}-\d{2}-\d{2}T\d{6}|\d{12})\.(?P<part>\d+)\.log$"
)

COMPANION_FILES = (
    "Status.json",
    "Cargo.json",
    "Market.json",
    "Outfitting.json",
    "Shipyard.json",
    "ModulesInfo.json",
    "NavRoute.json",
    "Backpack.json",
    "ShipLocker.json",
    "FCMaterials.json",
)


def sort_key(path: Path) -> tuple[str, int]:
    m = NAME_RE.match(path.name)
    if not m:
        return ("", 0)
    stamp = m.group("stamp")
    if len(stamp) == 12:  # YYMMDDHHMMSS -> 20YY-MM-DDTHHMMSS
        stamp = f"20{stamp[0:2]}-{stamp[2:4]}-{stamp[4:6]}T{stamp[6:12]}"
    return (stamp, int(m.group("part")))


def list_journal_files(folder: Path) -> list[Path]:
    files = [p for p in folder.glob("Journal*.log") if NAME_RE.match(p.name)]
    files.sort(key=sort_key)
    return files


def parse_line(line: str) -> dict[str, Any] | None:
    line = line.strip()
    if not line:
        return None
    try:
        obj = json.loads(line)
    except json.JSONDecodeError:
        return None
    return obj if isinstance(obj, dict) and "event" in obj else None


def iter_events(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8", errors="replace") as f:
        for line in f:
            ev = parse_line(line)
            if ev is not None:
                yield ev


def read_companion(folder: Path, name: str, retries: int = 3) -> dict[str, Any] | None:
    """Read Status.json and friends. The game rewrites them whole, so a read can land on an
    empty or half-written file; retry briefly."""
    path = folder / name
    for attempt in range(retries):
        try:
            text = path.read_text(encoding="utf-8")
            if not text.strip():
                raise ValueError("empty")
            obj = json.loads(text)
            return obj if isinstance(obj, dict) else None
        except FileNotFoundError:
            return None
        except (ValueError, OSError):
            if attempt + 1 < retries:
                time.sleep(0.05)
    return None


@dataclass
class Tail:
    """Follows the newest journal file and switches when a newer one appears."""

    folder: Path
    path: Path | None = None
    offset: int = 0
    buffer: str = ""
    companion_mtimes: dict[str, float] = field(default_factory=dict)

    def start_at_end(self) -> None:
        files = list_journal_files(self.folder)
        if files:
            self.path = files[-1]
            self.offset = self.path.stat().st_size

    def poll(self) -> list[dict[str, Any]]:
        """New events since the last poll, in order."""
        events: list[dict[str, Any]] = []
        files = list_journal_files(self.folder)
        if not files:
            return events
        newest = files[-1]
        if self.path is None:
            self.path, self.offset = newest, 0
        # Drain the current file, then any files that appeared after it.
        while True:
            events.extend(self._read_new())
            if self.path == newest:
                break
            later = [p for p in files if sort_key(p) > sort_key(self.path)]
            if not later:
                break
            self.path, self.offset, self.buffer = later[0], 0, ""
        return events

    def _read_new(self) -> list[dict[str, Any]]:
        assert self.path is not None
        out: list[dict[str, Any]] = []
        try:
            size = self.path.stat().st_size
        except FileNotFoundError:
            return out
        if size < self.offset:  # truncated or replaced
            self.offset, self.buffer = 0, ""
        if size == self.offset:
            return out
        with self.path.open("r", encoding="utf-8", errors="replace") as f:
            f.seek(self.offset)
            chunk = f.read()
            self.offset = f.tell()
        data = self.buffer + chunk
        lines = data.split("\n")
        self.buffer = lines.pop()  # possibly incomplete last line
        for line in lines:
            ev = parse_line(line)
            if ev is not None:
                out.append(ev)
        return out

    def changed_companions(self) -> dict[str, dict[str, Any]]:
        """Companion files whose mtime moved since the last call, with their content."""
        changed: dict[str, dict[str, Any]] = {}
        for name in COMPANION_FILES:
            p = self.folder / name
            try:
                mtime = p.stat().st_mtime
            except FileNotFoundError:
                continue
            if self.companion_mtimes.get(name) == mtime:
                continue
            self.companion_mtimes[name] = mtime
            obj = read_companion(self.folder, name)
            if obj is not None:
                changed[name] = obj
        return changed
