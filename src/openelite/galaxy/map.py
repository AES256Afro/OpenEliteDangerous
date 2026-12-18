"""Data for the galaxy map: systems around a centre, the commander's history and route, and the
places the knowledge base talks about (engineers, material sites, parked ships).

Coordinates are the game's (x, y, z) in light years. EDSM supplies systems near the centre and the
coordinates of named systems; both are cached for a long time because they do not change. When EDSM cannot
be reached, the offline copy of the populated bubble (galaxy/bubble.py) stands in.
"""

from __future__ import annotations

import math
from typing import Any, Protocol

from openelite.galaxy.bubble import Bubble
from openelite.journal.state import CommanderState
from openelite.kb.loader import load, materials_by_symbol
from openelite.sources import edsm
from openelite.sources.http import Cache


class Lookup(Protocol):
    def sphere(self, name: str, radius: float) -> list[dict[str, Any]]: ...

    def coords(self, names: list[str]) -> dict[str, list[float]]: ...


class EdsmLookup:
    def __init__(self, cache: Cache, bubble: Bubble | None = None):
        self.cache = cache
        self.bubble = bubble

    def sphere(self, name: str, radius: float) -> list[dict[str, Any]]:
        try:
            got = edsm.sphere(self.cache, name, radius)
        except Exception:
            got = []
        if got or self.bubble is None:
            return got
        return self.bubble.sphere(name, radius)

    def sphere_at(self, center: list[float], radius: float) -> list[dict[str, Any]]:
        return self.bubble.sphere_at(center, radius) if self.bubble else []

    def coords(self, names: list[str]) -> dict[str, list[float]]:
        # Populated systems come from the offline copy without a request; EDSM answers for the rest.
        out = self.bubble.coords(names) if self.bubble else {}
        rest = [n for n in names if n and n.lower() not in out]
        if rest:
            out.update(edsm.coordinates(self.cache, rest))
        return out


def _dist(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=False)))


def _short_star(t: str) -> str:
    """'K (Yellow-Orange) Star' -> 'K'; 'Neutron Star' -> 'N'; 'Black Hole' -> 'BH'."""
    t = (t or "").strip()
    if not t:
        return ""
    low = t.lower()
    if "neutron" in low:
        return "N"
    if "black hole" in low:
        return "BH"
    if "white dwarf" in low:
        return "D"
    if low.startswith(("t tauri", "tts")):
        return "TTS"
    if low.startswith("herbig"):
        return "AeBe"
    if low.startswith("wolf-rayet"):
        return "W"
    if low.startswith(("l (", "l brown")):
        return "L"
    if low.startswith(("t (", "t brown")):
        return "T"
    if low.startswith(("y (", "y brown")):
        return "Y"
    return t.split(" ")[0].split("(")[0].strip().upper()[:3]


def kb_places() -> list[dict[str, Any]]:
    """Named systems from the knowledge base with what is there."""
    out: list[dict[str, Any]] = []
    eng = load("engineers")
    for e in eng.get("ship_engineers", []):
        out.append({"kind": "engineer", "name": e["name"], "system": e["system"], "detail": e.get("workshop", "")})
    for e in eng.get("odyssey_engineers", []):
        out.append({"kind": "engineer", "name": e["name"], "system": e["system"], "detail": e.get("workshop", "") or "on foot"})
    mats = materials_by_symbol()
    for src in load("material_sources").get("sources", []):
        systems = {src.get("system")} | {b.get("system") for b in src.get("bodies", []) if b.get("system")}
        names = [mats[m].name if m in mats else m for m in src.get("materials", [])]
        detail = ", ".join(names[:6]) + (f" and {len(names) - 6} more" if len(names) > 6 else "")
        for s in systems:
            if s:
                out.append({"kind": "material", "name": src["name"], "system": s, "detail": detail})
    return out


def map_data(state: CommanderState, lookup: Lookup, center: str | None, radius: float, older: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    """`older` adds visits from before the journals on this PC (the EDSM travel-history import), keyed by lower-case name."""
    here = state.location.system
    center_name = center or here
    if not center_name:
        return {"center": None, "systems": [], "visited": [], "markers": [], "route": [], "error": "No location in the journal yet"}

    visited = {v.name.lower(): v for v in state.visited.values() if v.star_pos}
    near = lookup.sphere(center_name, radius) if center_name else []
    center_coords: list[float] | None = None
    for s in near:
        if s.get("name", "").lower() == center_name.lower() and s.get("coords"):
            c = s["coords"]
            center_coords = [float(c["x"]), float(c["y"]), float(c["z"])]
            break
    if center_coords is None:
        if center_name.lower() == (here or "").lower() and state.location.star_pos:
            center_coords = list(state.location.star_pos)
        elif center_name.lower() in visited:
            center_coords = list(visited[center_name.lower()].star_pos)
        elif older and center_name.lower() in older:
            center_coords = list(older[center_name.lower()]["coords"])
        else:
            got = lookup.coords([center_name])
            center_coords = got.get(center_name.lower())
    if center_coords is None:
        return {"center": None, "systems": [], "visited": [], "markers": [], "route": [], "error": f"EDSM does not know a system called {center_name}"}
    if not near and hasattr(lookup, "sphere_at"):
        near = lookup.sphere_at(center_coords, radius)

    systems = []
    seen = set()
    for s in near:
        c = s.get("coords") or {}
        if not c:
            continue
        pos = [float(c["x"]), float(c["y"]), float(c["z"])]
        info = s.get("information") or {}
        star = s.get("primaryStar") or {}
        name = s.get("name", "")
        v = visited.get(name.lower())
        o = (older or {}).get(name.lower())
        systems.append({
            "name": name,
            "coords": pos,
            "distance": round(_dist(pos, center_coords), 2),
            "star": _short_star(star.get("type", "")),
            "star_type": star.get("type", ""),
            "scoopable": bool(star.get("isScoopable", False)),
            "allegiance": info.get("allegiance", ""),
            "government": info.get("government", ""),
            "faction": info.get("faction", ""),
            "state": info.get("factionState", ""),
            "population": int(info.get("population") or 0),
            "security": info.get("security", ""),
            "economy": info.get("economy", ""),
            "visits": (v.visits if v else 0) + (o["visits"] if o else 0),
            "last_visit": v.last_visit if v else (o["last_visit"] if o else ""),
        })
        seen.add(name.lower())
    systems.sort(key=lambda s: s["distance"])

    visited_out = [
        {"name": v.name, "coords": list(v.star_pos), "visits": v.visits + ((older or {}).get(k) or {}).get("visits", 0), "last_visit": v.last_visit}
        for k, v in visited.items()
    ]
    visited_out += [dict(o) for k, o in (older or {}).items() if k not in visited]
    visited_out.sort(key=lambda v: v["last_visit"], reverse=True)
    visited_out = visited_out[:5000]

    # Markers: knowledge-base places plus the fleet. Coordinates come from the sphere, the journal, or EDSM.
    places = kb_places()
    for sid, ship in state.ships.items():
        if ship.stored_system and sid != state.current_ship_id:
            label = ship.name or ship.ship_type_localised or ship.ship_type
            places.append({"kind": "fleet", "name": label, "system": ship.stored_system, "detail": ship.stored_station or "in transit" if ship.in_transit else ship.stored_station})
    known = {s["name"].lower(): s["coords"] for s in systems}
    for v in visited.values():
        known.setdefault(v.name.lower(), list(v.star_pos))
    missing = sorted({p["system"] for p in places if p["system"].lower() not in known})
    if missing:
        known.update(lookup.coords(missing))
    markers = []
    for p in places:
        pos = known.get(p["system"].lower())
        if not pos:
            continue
        markers.append({**p, "coords": pos, "distance": round(_dist(pos, center_coords), 1)})
    if here and state.location.star_pos:
        markers.append({"kind": "here", "name": here, "system": here, "detail": state.location.station or "", "coords": list(state.location.star_pos), "distance": round(_dist(state.location.star_pos, center_coords), 1)})

    route = [
        {"name": r.get("StarSystem", ""), "coords": [float(x) for x in r.get("StarPos", [])], "star": r.get("StarClass", "")}
        for r in state.nav_route
        if r.get("StarPos")
    ]
    return {
        "center": {"name": center_name, "coords": center_coords, "is_here": center_name.lower() == (here or "").lower()},
        "radius": radius,
        "systems": systems,
        "visited": visited_out,
        "markers": markers,
        "route": route,
        "offline": any(s.get("offline") for s in near),
        "error": "",
    }
