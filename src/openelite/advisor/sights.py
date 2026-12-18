"""Sights near you: the nearest points of interest in EDAstro's Galactic Exploration Catalog to the
commander's position, for the relax card and the Sights page."""

from __future__ import annotations

import math
from typing import Any

from openelite.journal.state import CommanderState
from openelite.sources import edastro, edsm
from openelite.sources.http import Cache


def _row(p: dict[str, Any], pos: list[float]) -> dict[str, Any]:
    c = p.get("coordinates") or [0, 0, 0]
    return {
        "id": p.get("id"), "name": p.get("name", ""), "type": p.get("type", ""), "type2": p.get("type2") or "",
        "region": p.get("region", ""), "system": p.get("galMapSearch", ""), "summary": (p.get("summary") or "").strip(),
        "rating": p.get("rating"), "votes": p.get("votes") or 0, "rare": bool(p.get("rare")), "url": p.get("poiUrl") or "",
        "distance_ly": round(math.dist(pos, c), 1) if len(pos) == 3 and len(c) == 3 else None,
    }


def nearest(pois: list[dict[str, Any]], pos: list[float], *, category: str = "", min_rating: float = 0, max_ly: float = 0,
            size: int = 15) -> list[dict[str, Any]]:
    rows = []
    for p in pois:
        if category and category not in (p.get("type"), p.get("type2")):
            continue
        if min_rating and float(p.get("rating") or 0) < min_rating:
            continue
        r = _row(p, pos)
        if r["distance_ly"] is None or (max_ly and r["distance_ly"] > max_ly):
            continue
        rows.append(r)
    rows.sort(key=lambda r: r["distance_ly"])
    return rows[:size]


def map_markers(pois: list[dict[str, Any]], center: list[float], radius: float, size: int = 60) -> list[dict[str, Any]]:
    """Sights inside the map's sphere as map markers, nearest first."""
    out = []
    for r in nearest(pois, center, max_ly=radius, size=size):
        p = next((p for p in pois if p.get("id") == r["id"]), {})
        rating = f"rated {float(r['rating']):.1f}" if r["rating"] not in (None, "") else ""
        out.append({
            "kind": "sight", "name": r["name"], "system": r["system"], "coords": [float(x) for x in p.get("coordinates") or []],
            "distance": r["distance_ly"], "detail": " · ".join(x for x in (r["type"], rating) if x),
            "summary": r["summary"], "url": r["url"],
        })
    return [m for m in out if len(m["coords"]) == 3]


def view(cache: Cache, state: CommanderState, *, category: str = "", min_rating: float = 0, max_ly: float = 0, size: int = 15) -> dict[str, Any]:
    pois, at = edastro.catalog(cache)
    pos = list(state.location.star_pos)
    cats = sorted({t for p in pois for t in (p.get("type"), p.get("type2")) if t})
    rows = nearest(pois, pos, category=category, min_rating=min_rating, max_ly=max_ly, size=size) if len(pos) == 3 else []
    # EDSM's permit list, cached a month: a sight behind a permit is no use to most commanders.
    locked = edsm.permits(cache, [r["system"] for r in rows])
    for r in rows:
        r["permit"] = locked.get(r["system"].lower(), "")
    return {
        "here": state.location.system, "has_position": len(pos) == 3, "fetched_at": at, "total": len(pois),
        "categories": cats, "rows": rows, "attribution": edastro.ATTRIBUTION,
    }


def tonight_sight(cache: Cache | None, state: CommanderState) -> dict[str, Any] | None:
    """The nearest well-rated sight from the copy on disk, or None before the Sights page has fetched one."""
    pos = list(state.location.star_pos)
    pois = edastro.peek(cache) if cache and len(pos) == 3 else None
    if not pois:
        return None
    rows = nearest(pois, pos, min_rating=4, size=5)
    locked = edsm.permits(cache, [r["system"] for r in rows]) if cache else {}
    return next((r for r in rows if r["system"].lower() not in locked), None)
