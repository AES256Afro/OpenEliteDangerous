"""Watches EDCD's tick detector and reports each BGS tick that lands while the app is open."""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable
from datetime import datetime

import httpx

log = logging.getLogger(__name__)

# The detector's docs call a poll a minute adequate; when the game is not running nobody needs it that fast.
POLL_PLAYING_S = 60.0
POLL_IDLE_S = 600.0


def _when(iso: str) -> datetime | None:
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None


class TickWatch:
    def __init__(self, fetch: Callable[[], str | None], on_new: Callable[[str], None], playing: Callable[[], bool]):
        self.fetch = fetch
        self.on_new = on_new
        self.playing = playing
        self.last: str | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def check(self) -> str | None:
        """Fetch the latest tick; returns it and calls on_new when it is newer than the one seen before.
        The first answer after start is only remembered: a tick from before the app opened is not news."""
        try:
            latest = self.fetch()
        except (httpx.HTTPError, ValueError, OSError) as e:
            log.debug("tick detector: %s", e)
            return None
        new_at = _when(latest) if latest else None
        if new_at is None:
            return None
        old_at = _when(self.last) if self.last else None
        if old_at is not None and new_at <= old_at:
            return None
        self.last = latest
        if old_at is None:
            return None
        self.on_new(latest)
        return latest

    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="tick", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                self.check()
            except Exception:
                log.exception("tick watch")
            self._stop.wait(POLL_PLAYING_S if self.playing() else POLL_IDLE_S)
