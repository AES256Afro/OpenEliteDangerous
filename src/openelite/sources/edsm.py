"""EDSM read-only lookups (no account needed): system facts, factions, bodies, stations, nearby.

Rate limits are generous but not unlimited; everything is cached for an hour unless noted.
"""

from __future__ import annotations

import time
from typing import Any

from openelite.advisor.system_story import norm_state
from openelite.sources.http import Cache

BASE = "https://www.edsm.net"


def system(cache: Cache, name: str) -> dict[str, Any] | None:
    data, _ = cache.get_json(f"{BASE}/api-v1/system", 60 * 60, {
        "systemName": name, "showInformation": 1, "showCoordinates": 1, "showPrimaryStar": 1, "showId": 1,
    })
    return data if isinstance(data, dict) and data.get("name") else None


def factions(cache: Cache, name: str) -> dict[str, Any] | None:
    """Factions with their influence and state history (EDSM keeps a reading per update)."""
    data, _ = cache.get_json(f"{BASE}/api-system-v1/factions", 30 * 60, {"systemName": name, "showHistory": 1})
    return data if isinstance(data, dict) and data.get("name") else None


def stations(cache: Cache, name: str) -> list[dict[str, Any]]:
    data, _ = cache.get_json(f"{BASE}/api-system-v1/stations", 6 * 60 * 60, {"systemName": name})
    return data.get("stations", []) if isinstance(data, dict) else []


def sphere(cache: Cache, name: str, radius: float = 40.0) -> list[dict[str, Any]]:
    data, _ = cache.get_json(f"{BASE}/api-v1/sphere-systems", 24 * 60 * 60, {
        "systemName": name, "radius": min(radius, 100), "showCoordinates": 1, "showInformation": 1, "showPrimaryStar": 1,
    })
    return data if isinstance(data, list) else []


def coordinates(cache: Cache, names: list[str]) -> dict[str, list[float]]:
    """name (lower case) -> [x, y, z] for the systems EDSM knows. Coordinates never change, so a month."""
    out: dict[str, list[float]] = {}
    todo = sorted({n for n in names if n})
    for i in range(0, len(todo), 25):
        chunk = todo[i:i + 25]
        try:
            data, _ = cache.get_json(f"{BASE}/api-v1/systems", 30 * 24 * 60 * 60, {
                "systemName[]": chunk, "showCoordinates": 1,
            })
        except Exception:
            continue
        for s in data if isinstance(data, list) else []:
            c = s.get("coords") or {}
            if s.get("name") and c:
                out[s["name"].lower()] = [float(c["x"]), float(c["y"]), float(c["z"])]
    return out



def estimated_value(cache: Cache, name: str) -> dict[str, Any] | None:
    """EDSM's estimate for a whole system and its valuable bodies, cached a day. Its figures predate the
    Odyssey mapping bonus. None when EDSM does not know the system or does not answer."""
    try:
        data, _ = cache.get_json(f"{BASE}/api-system-v1/estimated-value", 24 * 60 * 60, {"systemName": name})
    except Exception:
        return None
    return data if isinstance(data, dict) and data.get("estimatedValue") is not None else None


def _counts(cache: Cache, path: str, key: str, name: str) -> dict[str, int] | None:
    data, _ = cache.get_json(f"{BASE}/api-system-v1/{path}", 24 * 60 * 60, {"systemName": name})
    got = data.get(key) if isinstance(data, dict) else None
    return {k: int(got.get(k) or 0) for k in ("total", "week", "day")} if isinstance(got, dict) else None


def losses(cache: Cache, name: str) -> dict[str, int] | None:
    """Ships lost in a system as reported to EDSM: total, last week, last day. None when EDSM does not know it."""
    return _counts(cache, "deaths", "deaths", name)


def arrivals(cache: Cache, name: str) -> dict[str, int] | None:
    """Ships that arrived in a system as reported to EDSM, the same three counts."""
    return _counts(cache, "traffic", "traffic", name)


def permits(cache: Cache, names: list[str]) -> dict[str, str]:
    """name (lower case) -> permit name, for the systems that need a permit. A month: permits rarely change."""
    out: dict[str, str] = {}
    todo = sorted({n for n in names if n})
    for i in range(0, len(todo), 25):
        try:
            data, _ = cache.get_json(f"{BASE}/api-v1/systems", 30 * 24 * 60 * 60, {"systemName[]": todo[i:i + 25], "showPermit": 1})
        except Exception:
            continue
        for s in data if isinstance(data, list) else []:
            if s.get("name") and s.get("requirePermit"):
                out[s["name"].lower()] = s.get("permitName") or s["name"]
    return out

def system_record(cache: Cache, name: str) -> dict[str, Any] | None:
    """The same shape advisor.system_story.from_journal produces, from EDSM data."""
    sysinfo = system(cache, name)
    if not sysinfo:
        return None
    info = sysinfo.get("information") or {}
    fac = factions(cache, name) or {}
    flist = []
    updated = 0
    for f in fac.get("factions", []):
        updated = max(updated, int(f.get("lastUpdate") or 0))
        flist.append({
            "name": f.get("name", ""),
            "allegiance": f.get("allegiance", ""),
            "government": f.get("government", ""),
            "influence": float(f.get("influence") or 0.0),
            "state": norm_state(f.get("state") or "None"),
            "active_states": [norm_state(s.get("state")) for s in f.get("activeStates", []) if s.get("state")],
            "pending_states": [norm_state(s.get("state")) for s in f.get("pendingStates", []) if s.get("state")],
            "recovering_states": [norm_state(s.get("state")) for s in f.get("recoveringStates", []) if s.get("state")],
            "happiness": f.get("happiness") or "",
            "my_reputation": 0.0,
            "is_squadron": False,
        })
    # EDSM carries conflicts only through the factions' states; a War or Civil War state on two
    # factions with the same state is read as a conflict between them.
    conflicts = []
    for kind in ("War", "Civil War", "Election"):
        sides = [f for f in flist if kind in f["active_states"]]
        if len(sides) == 2:
            conflicts.append({
                "war_type": kind.replace(" ", "").lower(),
                "status": "active",
                "sides": [{"name": s["name"], "stake": "", "won_days": None} for s in sides],
            })
    ctrl = (fac.get("controllingFaction") or {}).get("name") or info.get("faction", "")
    return {
        "source": "edsm",
        "system": sysinfo["name"],
        "id64": sysinfo.get("id64"),
        "coords": sysinfo.get("coords"),
        "allegiance": info.get("allegiance", ""),
        "government": info.get("government", ""),
        "security": info.get("security", ""),
        "population": info.get("population", 0),
        "economy": info.get("economy", ""),
        "second_economy": info.get("secondEconomy", ""),
        "controlling_faction": ctrl,
        "controlling_faction_state": info.get("factionState", ""),
        "factions": flist,
        "conflicts": conflicts,
        "powers": [],
        "controlling_power": "",
        "powerplay_state": "",
        "thargoid_war": {},
        "station": None,
        "here": False,
        "updated": updated or int(time.time()),
        "edsm_url": sysinfo.get("url") or fac.get("url"),
    }
