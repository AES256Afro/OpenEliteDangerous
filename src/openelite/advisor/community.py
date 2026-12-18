"""Community goals: Frontier's public list joined with the journal's CommunityGoal event.

The list (api.orerve.net/2.0/website/initiatives/list) is undocumented. Field names come from two
public readers that agree: DrinkyBird/birdnet scripts/scrape_goals.py and uruskan/EliteNexus
docs/research/websites.md: id, title, expiry ("YYYY-MM-DD HH:MM:SS", UTC), market_name,
starsystem_name, activityType, target_commodity_list, qty, target_qty, objective, bulletin, news,
all values strings. The journal adds the commander's own part: contribution, percentile band, tier.
"""

from __future__ import annotations

import html
import math
import re
from datetime import UTC, datetime
from typing import Any

from openelite.galaxy.map import Lookup
from openelite.journal.state import CommanderState


def _int(v: Any) -> int:
    try:
        return int(float(str(v).replace(",", "")))
    except (TypeError, ValueError):
        return 0


def _text(s: Any) -> str:
    t = re.sub(r"<[^>]+>", " ", str(s or ""))
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def _when(s: Any) -> datetime | None:
    raw = str(s or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(raw, fmt).replace(tzinfo=UTC)
        except ValueError:
            continue
    return None


def _activity(s: Any) -> str:
    """'tradeList' -> 'trade list'."""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", str(s or "")).lower().strip()


def _tier(s: Any) -> int:
    m = re.search(r"(\d+)", str(s or ""))
    return int(m.group(1)) if m else 0


def _dist(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=False)))


def goals(feed: list[dict[str, Any]], state: CommanderState, now: datetime | None = None,
          lookup: Lookup | None = None) -> list[dict[str, Any]]:
    now = now or datetime.now(UTC)
    mine = {_int(g.get("CGID")): g for g in state.community_goals if g.get("CGID") is not None}
    rows: list[dict[str, Any]] = []
    seen: set[int] = set()

    def add(gid: int, f: dict[str, Any], j: dict[str, Any]) -> None:
        ends = _when(f.get("expiry")) or _when(j.get("Expiry"))
        if ends and ends <= now:
            return
        qty = _int(f.get("qty")) or _int(j.get("CurrentTotal"))
        target = _int(f.get("target_qty"))
        row: dict[str, Any] = {
            "id": gid,
            "title": _text(f.get("title") or j.get("Title")),
            "system": _text(f.get("starsystem_name") or j.get("SystemName")),
            "station": _text(f.get("market_name") or j.get("MarketName")),
            "activity": _activity(f.get("activityType")),
            "objective": _text(f.get("objective")),
            "bulletin": _text(f.get("bulletin"))[:700],
            "commodities": _text(f.get("target_commodity_list")),
            "qty": qty,
            "target": target,
            "pct": round(100 * qty / target, 1) if target else None,
            "expiry": ends.isoformat().replace("+00:00", "Z") if ends else "",
            "seconds_left": int((ends - now).total_seconds()) if ends else None,
            "joined": bool(j),
            "distance_ly": None,
        }
        if j:
            row.update({
                "contribution": _int(j.get("PlayerContribution")),
                "band": _int(j.get("PlayerPercentileBand")),
                "tier": _tier(j.get("TierReached")),
                "top_tier": _tier((j.get("TopTier") or {}).get("Name")),
                "bonus": _int(j.get("Bonus")),
                "contributors": _int(j.get("NumContributors")),
                "top_rank": bool(j.get("PlayerInTopRank")),
                "top_size": _int(j.get("TopRankSize")),
                "complete": bool(j.get("IsComplete")),
            })
        rows.append(row)
        seen.add(gid)

    for f in feed:
        gid = _int(f.get("id"))
        add(gid, f, mine.get(gid, {}))
    # A goal joined in game but missing from the list (the list failed, or it is regional) still shows.
    for gid, j in mine.items():
        if gid not in seen:
            add(gid, {}, j)

    here = state.location.star_pos
    if lookup and here and rows:
        try:
            got = lookup.coords(sorted({r["system"] for r in rows if r["system"]}))
        except Exception:
            got = {}
        for r in rows:
            pos = got.get(r["system"].lower())
            if pos:
                r["distance_ly"] = round(_dist(here, pos), 1)
    rows.sort(key=lambda r: (not r["joined"], r["distance_ly"] if r["distance_ly"] is not None else 1e9, r["seconds_left"] or 0))
    return rows


def _left(seconds: int | None) -> str:
    if seconds is None:
        return "end not given"
    d, rest = divmod(max(0, seconds), 86400)
    h = rest // 3600
    return f"{d} d {h} h left" if d else f"{h} h {rest % 3600 // 60} min left"


def tonight_card(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None
    lines: list[str] = []
    for r in rows[:2]:
        where = f"{r['station']}, {r['system']}" if r["station"] else r["system"]
        dist = f", {r['distance_ly']:,.0f} ly" if r["distance_ly"] is not None else ""
        line = f"{r['title']}: {where}{dist}. {_left(r['seconds_left'])}"
        if r["pct"] is not None:
            line += f", {r['pct']:.0f}% of the target"
        lines.append(line + ".")
        if r["joined"]:
            band = f", top {r['band']}%" if r.get("band") else ""
            lines.append(f"Your part: {r['contribution']:,}{band}, tier {r['tier']} of {r['top_tier']} reached.")
    if len(rows) > 2:
        lines.append(f"{len(rows) - 2} more running.")
    return {"key": "community", "title": "Community goals", "tag": "this week", "view": "goals", "lines": lines,
            "plot": [r["system"] for r in rows[:2] if r["system"]],
            "ready": "Every running goal, what it asks for, how far along it is, your part in it"}
