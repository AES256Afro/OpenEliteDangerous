"""A background sender shared by the EDSM and Inara uploads.

Both services want the same thing: queue what the journal produced, post it in batches on a timer,
back off when the service is down, stop for good when the key is wrong, and show the commander
what happened. The EDDN sender predates this and keeps its own loop because its retry rules are
EDDN's own.
"""

from __future__ import annotations

import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SendResult:
    ok: bool
    accepted: int = 0
    rejected: int = 0
    error: str = ""
    retry: bool = False  # keep the batch and try again later
    block: str = ""  # a reason to stop trying until the settings change
    notes: list[str] = field(default_factory=list)


class BatchSender:
    name = "sender"
    interval = 30.0  # seconds between posts
    max_batch = 200
    max_queue = 5000

    def __init__(self, enabled: Callable[[], bool] = lambda: True):
        self.enabled = enabled
        self._queue: deque[Any] = deque()
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.sent = 0
        self.rejected = 0
        self.failed = 0
        self.last_sent_at = 0.0
        self.last_error = ""
        self.blocked = ""
        self.history: deque[dict[str, Any]] = deque(maxlen=30)
        self._next_try = 0.0
        self._backoff = 60.0

    # ------------------------------------------------------------------ lifecycle
    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name=self.name, daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()

    def _run(self) -> None:
        while not self._stop.is_set():
            self._wake.wait(timeout=self.interval)
            self._wake.clear()
            if self._stop.is_set():
                break
            self.flush()

    # ------------------------------------------------------------------ queue
    def submit(self, items: list[Any]) -> None:
        if not items:
            return
        with self._lock:
            self._queue.extend(items)
            while len(self._queue) > self.max_queue:
                self._queue.popleft()

    def pending(self) -> int:
        with self._lock:
            return len(self._queue)

    def unblock(self) -> None:
        """Settings changed: try again."""
        self.blocked = ""
        self._next_try = 0.0
        self._backoff = 60.0

    # ------------------------------------------------------------------ sending
    def _send(self, batch: list[Any]) -> SendResult:  # pragma: no cover - subclasses
        raise NotImplementedError

    def _label(self, batch: list[Any]) -> str:
        return f"{len(batch)} item{'s' if len(batch) != 1 else ''}"

    def flush(self) -> None:
        if self.blocked or not self.enabled() or time.time() < self._next_try:
            return
        with self._lock:
            if not self._queue:
                return
            batch = [self._queue.popleft() for _ in range(min(len(self._queue), self.max_batch))]
        try:
            result = self._send(batch)
        except Exception as e:  # network, JSON, anything: keep the batch
            result = SendResult(ok=False, error=f"{type(e).__name__}: {e}", retry=True)
        self._record(batch, result)

    def _record(self, batch: list[Any], r: SendResult) -> None:
        if r.ok:
            self.sent += r.accepted
            self.rejected += r.rejected
            self.last_sent_at = time.time()
            self.last_error = r.error
            self._backoff = 60.0
        else:
            self.failed += 1
            self.last_error = r.error
            if r.retry:
                with self._lock:
                    self._queue.extendleft(reversed(batch))
                self._next_try = time.time() + self._backoff
                self._backoff = min(self._backoff * 2, 900.0)
            if r.block:
                self.blocked = r.block
        self.history.appendleft({"at": time.time(), "label": self._label(batch), "ok": r.ok, "accepted": r.accepted, "rejected": r.rejected, "error": r.error, "notes": r.notes[:5]})

    # ------------------------------------------------------------------ status
    def status(self) -> dict[str, Any]:
        return {
            "pending": self.pending(),
            "sent": self.sent,
            "rejected": self.rejected,
            "failed": self.failed,
            "last_sent_at": self.last_sent_at,
            "last_error": self.last_error,
            "blocked": self.blocked,
            "next_try_in": max(0, int(self._next_try - time.time())) if self._next_try else 0,
            "history": list(self.history),
        }
