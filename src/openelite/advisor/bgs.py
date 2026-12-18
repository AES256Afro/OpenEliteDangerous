"""Background simulation history for one system: influence over 30 days, how far into each conflict
the sides are, and whether the figures shown predate the last daily tick.

Conflict rules (fandom wiki, Influence page): a conflict lasts up to seven days, one result per tick,
and ends early once the leader's margin in days won is more than the days left.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from openelite.advisor.system_story import norm_state

CONFLICT_DAYS = 7
# The tick detector reports when the first systems change; the rest follow over the next hours (EDSM
# shows systems still pending well after the detected time). A pending sighting this soon after a tick
# does not prove that tick had reached the system.
TICK_SPREAD = 4 * 3600
HISTORY_DAYS = 30
WAR_STATE = {"war": "War", "civilwar": "Civil War", "election": "Election"}


def epoch(v: Any) -> int | None:
    if isinstance(v, (int, float)) and v > 0:
        return int(v)
    if isinstance(v, str) and v:
        try:
            return int(datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp())
        except ValueError:
            return None
    return None


def _states(v: Any) -> set[str]:
    return {norm_state(x.get("state")) for x in (v or []) if isinstance(x, dict)}


def timeline(f: dict[str, Any]) -> list[tuple[int, set[str]]]:
    """EDSM's record of a faction's active states, oldest first, ending with the current ones. EDSM logs
    changes and its log can lag the current states, so the faction's present states close the list."""
    ash = f.get("activeStatesHistory")
    if isinstance(ash, dict) and ash:
        rows = [(int(t), _states(v)) for t, v in ash.items()]
    else:
        sh = f.get("stateHistory")
        rows = [(int(t), {norm_state(v)} - {"None"}) for t, v in sh.items()] if isinstance(sh, dict) else []
    rows.sort()
    last = int(f.get("lastUpdate") or 0)
    if last and (not rows or rows[-1][0] < last):
        rows.append((last, _states(f.get("activeStates"))))
    return rows


def sightings(f: dict[str, Any], state: str) -> tuple[int | None, int | None]:
    """(first time EDSM saw the state active in its current run, last time it saw it pending before then)."""
    tl = timeline(f)
    if not tl or state not in tl[-1][1]:
        return None, None
    first = tl[-1][0]
    for t, states in reversed(tl):
        if state not in states:
            break
        first = t
    ph = f.get("pendingStatesHistory")
    pend = [int(t) for t, v in ph.items() if first - 7 * 86400 < int(t) < first and state in _states(v)] if isinstance(ph, dict) else []
    return first, (max(pend) if pend else None)


def days_fought(first: int, pending: int | None, ticks: list[int], at: int) -> tuple[int, int | None] | None:
    """Days of the conflict decided by `at`, as (fewest, most). The conflict began at a tick after it was
    last seen pending and no later than it was first seen active; most is None when no pending sighting
    bounds it."""
    latest = [t for t in ticks if t <= first]
    if not latest:
        return None
    lo = sum(1 for t in ticks if latest[-1] < t <= at)
    if pending is None:
        return lo, None
    earliest = [t for t in ticks if pending - TICK_SPREAD < t <= latest[-1]]
    if not earliest:
        return lo, None
    return lo, sum(1 for t in ticks if earliest[0] < t <= at)


def to_settle(mine: int, theirs: int, fought: int) -> int | None:
    """Days won in a row from now that settle the conflict for this side, or None if it cannot win."""
    left = CONFLICT_DAYS - fought
    for k in range(1, left + 1):
        if mine + k - theirs > left - k:
            return k
    return None


def series(f: dict[str, Any], now: int) -> list[list[float]]:
    hist = f.get("influenceHistory")
    pts = sorted((int(t), float(v)) for t, v in hist.items()) if isinstance(hist, dict) else []
    last = (int(f.get("lastUpdate") or 0), float(f.get("influence") or 0.0))
    if last[0] and (not pts or pts[-1][0] < last[0]):
        pts.append(last)
    since = now - HISTORY_DAYS * 86400
    # Keep the last point before the window so the line starts at the window's edge with a known value.
    before = [p for p in pts if p[0] < since][-1:]
    return [[t, round(v, 4)] for t, v in before + [p for p in pts if p[0] >= since]]


def change(points: list[list[float]], now: int, days: int = 7) -> float | None:
    """Influence change over the last `days`, from the last reading at or before then to the latest."""
    if len(points) < 2:
        return None
    base = [p for p in points if p[0] <= now - days * 86400]
    if not base:
        return None
    # Rounded to a tenth of a point here so the story and the table print the same figure.
    return round(points[-1][1] - base[-1][1], 3)


def view(sysrec: dict[str, Any], edsm_factions: dict[str, Any] | None, ticks: list[str], last_tick: str | None, now: int) -> dict[str, Any]:
    by_name = {f.get("name"): f for f in (edsm_factions or {}).get("factions", []) if isinstance(f, dict)}
    journal = sysrec.get("source") == "journal"
    data_at = epoch(sysrec.get("factions_at")) if journal else epoch(sysrec.get("updated"))
    tick_times = sorted(t for t in (epoch(x) for x in ticks) if t)
    tick_at = epoch(last_tick)

    factions = {}
    for f in sysrec.get("factions", []):
        e = by_name.get(f["name"])
        pts = series(e, now) if e else []
        if journal and data_at and (not pts or pts[-1][0] < data_at):
            pts.append([data_at, round(float(f["influence"]), 4)])
        factions[f["name"]] = {"points": pts, "change_7d": change(pts, now)}

    conflicts = []
    for c in sysrec.get("conflicts", []):
        sides = c.get("sides") or []
        if len(sides) < 2:
            continue
        names = [s["name"] for s in sides]
        info: dict[str, Any] = {"sides": names, "fought": None, "fought_max": None, "exact": False, "left": None, "settle": {}}
        if (c.get("status") or "").lower() == "pending":
            info.update(fought=0, fought_max=0, exact=True, left=CONFLICT_DAYS)
        else:
            state = WAR_STATE.get(c.get("war_type", ""), "")
            at = data_at or now
            # Each side's record bounds the same start tick. EDSM's log can join two runs of a state into
            # one, which shows as a conflict older than seven days; that side's record is left out.
            spans = [days_fought(f, p, tick_times, at) for f, p in (sightings(by_name[n], state) for n in names if n in by_name) if f]
            spans = [sp for sp in spans if sp and sp[0] < CONFLICT_DAYS]
            if not spans and journal and data_at:
                spans = [sp for sp in [days_fought(data_at, None, tick_times, at)] if sp]
            a, b = sides[0].get("won_days"), sides[1].get("won_days")
            if spans and tick_times:
                lo = max(sp[0] for sp in spans)
                his = [sp[1] for sp in spans if sp[1] is not None]
                hi = min(his) if his and min(his) >= lo else None
                if a is not None and b is not None:
                    lo = max(lo, a + b)
                hi = min(max(hi, lo), CONFLICT_DAYS - 1) if hi is not None else None
                if lo < CONFLICT_DAYS:
                    exact = hi == lo
                    info.update(fought=lo, fought_max=hi, exact=exact,
                                left=CONFLICT_DAYS - lo if exact else None)
                    if exact and a is not None and b is not None:
                        info["settle"] = {names[0]: to_settle(a, b, lo), names[1]: to_settle(b, a, lo)}
        conflicts.append(info)

    return {
        "tick": {"last": last_tick, "page": "https://tick.edcd.io/"} if last_tick else None,
        "data_at": data_at,
        "before_tick": bool(tick_at and data_at and data_at < tick_at),
        "factions": factions,
        "conflicts": conflicts,
        "has_history": any(len(v["points"]) > 1 for v in factions.values()),
    }

