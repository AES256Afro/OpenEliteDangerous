"""Powerplay 2.0 modules: the rank at which each Power unlocks each of the twelve Power modules, where a
pledged commander stands, and which Power reaches a chosen set of modules for the fewest merits.

Pledge, rank and merits come from the journal (Powerplay at startup, PowerplayMerits, PowerplayRank).
The weekly cycle sums PowerplayMerits gains between Thursday turns (cycle_view).
The unlock matrix, rank thresholds and merit rates are community-collected (kb/powerplay.yaml), and
the page says so.
"""

from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from typing import Any

from openelite.advisor.brokers import owned_modules
from openelite.journal.state import CommanderState
from openelite.kb.loader import load

COOLDOWN = "a pledge cooldown (3 days the first time, then a week)"


def merits_for_rank(rank: int, kb: dict[str, Any] | None = None) -> int:
    """Total merits a rank needs. Rank 1 needs no merits, only the first five weekly assignments."""
    r = (kb or load("powerplay"))["ranks"]
    if rank <= 1:
        return 0
    th = {int(k): int(v) for k, v in r["thresholds"].items()}
    if rank in th:
        return th[rank]
    top = max(th)
    return th[top] + int(r["per_rank_after_5"]) * (rank - top)


def _rebuy(rank: int, kb: dict[str, Any]) -> tuple[int, dict[str, int] | None]:
    steps = sorted((int(k), int(v)) for k, v in kb["ranks"]["rebuy_off"].items())
    now = max((pct for r, pct in steps if r <= rank), default=0)
    nxt = next(({"rank": r, "pct": pct} for r, pct in steps if r > rank), None)
    return now, nxt


def _order(power: str, kb: dict[str, Any], pledged: bool, rank: int, merits: int, owned: list[tuple[str, str]]) -> list[dict[str, Any]]:
    rows = []
    seen_next = False
    for m in sorted(kb["modules"], key=lambda m: (m["ranks"][power], m["name"])):
        r = int(m["ranks"][power])
        need = merits_for_rank(r, kb)
        if pledged and rank >= r:
            status = "unlocked"
        elif not seen_next:
            status, seen_next = "next", True
        else:
            status = "locked"
        have_one = next((where for sym, where in owned if sym in m["symbols"]), "")
        rows.append({
            "key": m["key"], "name": m["name"], "what": m["what"], "rank": r, "merits": need,
            "to_go": 0 if status == "unlocked" else max(0, need - (merits if pledged else 0)),
            "status": status, "owned": f"You own one, {have_one}" if have_one else "",
        })
    return rows


def powerplay_view(state: CommanderState, want: list[str] | None = None) -> dict[str, Any]:
    kb = load("powerplay")
    keys = {m["key"] for m in kb["modules"]}
    want = [w for w in (want or []) if w in keys]
    pp = state.powerplay
    pledged_to = pp.power if pp.power in {p["name"] for p in kb["powers"]} else ""
    owned = owned_modules(state)

    powers = []
    for p in kb["powers"]:
        here = p["name"] == pledged_to
        order = _order(p["name"], kb, here, pp.rank, pp.merits, owned)
        row: dict[str, Any] = {**p, "pledged": here, "order": order, "rank_all": None, "merits_all": None}
        if want:
            rank_all = max(int(m["ranks"][p["name"]]) for m in kb["modules"] if m["key"] in want)
            row["rank_all"] = rank_all
            row["merits_all"] = 0 if here and pp.rank >= rank_all else max(0, merits_for_rank(rank_all, kb) - (pp.merits if here else 0))
        powers.append(row)
    if want:
        powers.sort(key=lambda p: (p["merits_all"], not p["pledged"], p["name"]))
    else:
        powers.sort(key=lambda p: (not p["pledged"], p["name"]))

    earliest = {}
    for m in kb["modules"]:
        low = min(int(v) for v in m["ranks"].values())
        earliest[m["key"]] = {"rank": low, "powers": sorted(k for k, v in m["ranks"].items() if int(v) == low)}

    pledge = None
    if pledged_to:
        now, nxt = _rebuy(pp.rank, kb)
        own = next(p for p in powers if p["pledged"])
        next_mod = next((o for o in own["order"] if o["status"] == "next"), None)
        pledge = {
            "power": pledged_to, "rank": pp.rank, "merits": pp.merits, "hours_pledged": round(pp.time_pledged / 3600) if pp.time_pledged else None,
            "next_rank": pp.rank + 1, "next_rank_merits": merits_for_rank(pp.rank + 1, kb),
            "to_next_rank": max(0, merits_for_rank(pp.rank + 1, kb) - pp.merits),
            "assignments_first": pp.rank == 0,
            "rebuy_now": now, "rebuy_next": nxt,
            "unlocked": sum(1 for o in own["order"] if o["status"] == "unlocked"),
            "next_module": next_mod,
        }

    return {
        "pledge": pledge, "want": want, "advice": _advice(powers, want, pledge),
        "powers": powers,
        "modules": [{k: m[k] for k in ("key", "name", "what", "ranks")} for m in kb["modules"]],
        "earliest": earliest, "merit_rates": kb["merit_rates"],
        "cycle": cycle_view(state),
    }


def _advice(powers: list[dict[str, Any]], want: list[str], pledge: dict[str, Any] | None) -> str:
    if not want:
        return ""
    best = powers[0]
    n = {1: "it", 2: "both"}.get(len(want), f"all {len(want)}")
    if pledge:
        own = next(p for p in powers if p["pledged"])
        if own["merits_all"] == 0:
            return f"You already have {n} unlocked with {own['name']}."
        if best["pledged"] or best["merits_all"] >= own["merits_all"]:
            return f"Stay with {own['name']}: you reach {n} at rank {own['rank_all']}, {own['merits_all']:,} merits from now."
        return (
            f"{best['name']} reaches {n} at rank {best['rank_all']}, {best['merits_all']:,} merits from zero, fewer than the "
            f"{own['merits_all']:,} you still need with {own['name']}. Switching resets your merits to 0 and starts {COOLDOWN}."
        )
    ties = [p["name"] for p in powers if p["merits_all"] == best["merits_all"]]
    who = ties[0] if len(ties) == 1 else ", ".join(ties[:-1]) + f" and {ties[-1]}"
    return f"{who} {'reaches' if len(ties) == 1 else 'reach'} {n} soonest, at rank {best['rank_all']} ({best['merits_all']:,} merits)."


# ----------------------------------------------------------------------------- the weekly cycle
def cycle_bounds(now: datetime, kb: dict[str, Any] | None = None) -> tuple[datetime, datetime]:
    """(start, end) of the Powerplay cycle that holds `now`: the last turn at or before it and the next."""
    c = (kb or load("powerplay"))["cycle"]
    now = now.astimezone(UTC)
    turn = now.replace(hour=int(c["hour_utc"]), minute=0, second=0, microsecond=0) - timedelta(days=(now.weekday() - int(c["weekday"])) % 7)
    if turn > now:
        turn -= timedelta(days=7)
    return turn, turn + timedelta(days=7)


def _sum_between(gains: list[tuple[str, int]], start: datetime, end: datetime) -> int:
    lo, hi = start.strftime("%Y-%m-%dT%H:%M:%SZ"), end.strftime("%Y-%m-%dT%H:%M:%SZ")
    return sum(g for ts, g in gains if lo <= ts < hi)


def cycle_view(state: CommanderState, now: datetime | None = None) -> dict[str, Any]:
    """The weekly cycle: when it turns, merits earned in it and the last one (from this PC's journals),
    rank progress, and the current system's Powerplay figures from the last arrival."""
    kb = load("powerplay")
    now = now or datetime.now(UTC)
    start, end = cycle_bounds(now, kb)
    pp = state.powerplay
    out: dict[str, Any] = {
        "start": start.isoformat(), "end": end.isoformat(), "seconds_left": int((end - now).total_seconds()),
        "at_turn": kb["cycle"]["at_turn"], "pledged": bool(pp.power), "power": pp.power,
    }
    if pp.power:
        this = _sum_between(pp.gains, start, now + timedelta(seconds=1))
        last = _sum_between(pp.gains, start - timedelta(days=7), start)
        floor, ceil = merits_for_rank(pp.rank, kb), merits_for_rank(pp.rank + 1, kb)
        to_next = max(0, ceil - pp.merits)
        pace = this if this > last else last
        out.update({
            "rank": pp.rank, "merits": pp.merits, "this_cycle": this, "last_cycle": last,
            "next_rank": pp.rank + 1, "to_next": to_next,
            "rank_progress": round(min(1.0, max(0.0, (pp.merits - floor) / (ceil - floor))), 3) if ceil > floor and pp.rank > 0 else None,
            "cycles_to_next": math.ceil(to_next / pace) if pace and to_next else None,
            "assignments_first": pp.rank == 0,
            "tracked_since": pp.gains[0][0] if pp.gains else None,
        })
    loc = state.location
    if loc.system and (loc.controlling_power or loc.powers or loc.powerplay_state):
        out["here"] = {
            "system": loc.system, "state": loc.powerplay_state, "controlling": loc.controlling_power, "powers": loc.powers,
            "progress": loc.powerplay_progress, "reinforcement": loc.powerplay_reinforcement, "undermining": loc.powerplay_undermining,
            "race": sorted(({"power": c.get("Power", ""), "progress": float(c.get("ConflictProgress") or 0.0)} for c in loc.powerplay_conflict),
                           key=lambda r: -r["progress"]),
            "yours": bool(pp.power) and pp.power in ({loc.controlling_power} | set(loc.powers)),
        }
    return out
