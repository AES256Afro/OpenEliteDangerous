"""The daily background simulation tick, from EDCD's tick detector (https://tick.edcd.io/docs.html)."""

from __future__ import annotations

from datetime import date

from openelite.sources.http import Cache

LAST = "https://tick.edcd.io/api/tick"
HISTORY = "https://tick.edcd.io/api/ticks"


def last_tick(cache: Cache, ttl: float = 10 * 60) -> str | None:
    """ISO time of the latest tick. The tick watcher asks every minute while the game runs, which keeps this
    cached copy fresh for the story pages too."""
    data, _ = cache.get_json(LAST, ttl)
    return data if isinstance(data, str) and data else None


def ticks(cache: Cache, start: date) -> list[str]:
    """ISO times of every tick from start (a day) to today, oldest first."""
    data, _ = cache.get_json(HISTORY, 60 * 60, {"start": start.isoformat()})
    out = [r["TIME"] for r in data if isinstance(r, dict) and isinstance(r.get("TIME"), str)] if isinstance(data, list) else []
    return sorted(out)


def recent(cache: Cache, start: date) -> tuple[list[str], str | None]:
    """The tick list with the latest tick added: the list is cached for an hour, the latest for ten minutes."""
    hist = ticks(cache, start)
    last = last_tick(cache)
    if last and (not hist or last > hist[-1]):
        hist.append(last)
    return hist, last or (hist[-1] if hist else None)
