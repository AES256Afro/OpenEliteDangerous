"""Blueprint and experimental costs from the vendored EDCD coriolis-data files (kb/vendor/coriolis).

Coriolis keys material costs by display name; here they are normalised to journal symbols using
kb/materials.yaml so the app can subtract what the commander holds.
"""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from openelite.kb.loader import kb_dir, materials_by_symbol


def _vendor(name: str) -> Any:
    path = kb_dir() / "vendor" / "coriolis" / name
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _name_to_symbol() -> dict[str, str]:
    out = {}
    for info in materials_by_symbol().values():
        out[info.name.lower()] = info.symbol
    # Spellings coriolis uses that differ from the game's current names.
    out.setdefault("flawed focus crystals", "uncutfocuscrystals")
    out.setdefault("guardian wreckage components", "guardian_sentinel_wreckagecomponents")
    return out


def _components(raw: dict[str, int]) -> list[dict[str, Any]]:
    names = _name_to_symbol()
    return [{"name": n, "symbol": names.get(n.lower()), "count": int(c)} for n, c in raw.items()]


@lru_cache(maxsize=1)
def blueprints() -> dict[str, Any]:
    """{fdname: {name, grades: {grade: {components, features}}}} with symbols attached."""
    out: dict[str, Any] = {}
    for key, bp in _vendor("blueprints.json").items():
        grades = {}
        for g, data in (bp.get("grades") or {}).items():
            grades[int(g)] = {
                "components": _components(data.get("components") or {}),
                "features": data.get("features") or {},
            }
        out[bp.get("fdname", key)] = {"key": key, "fdname": bp.get("fdname", key), "grades": grades}
    return out


@lru_cache(maxsize=1)
def specials() -> dict[str, Any]:
    out = {}
    for key, sp in _vendor("specials.json").items():
        out[sp.get("edname", key)] = {
            "edname": sp.get("edname", key),
            "name": sp.get("name", key),
            "description": sp.get("description", ""),
            "components": _components(sp.get("components") or {}),
        }
    return out


@lru_cache(maxsize=1)
def module_groups() -> dict[str, Any]:
    """Coriolis module group -> blueprints (with engineers per grade), modifications, specials."""
    out = {}
    for group, data in _vendor("modules.json").items():
        bps = {}
        for fd, bp in (data.get("blueprints") or {}).items():
            bps[fd] = {int(g): (gd.get("engineers") or []) for g, gd in (bp.get("grades") or {}).items()}
        out[group] = {
            "blueprints": bps,
            "modifications": data.get("modifications") or [],
            "specials": data.get("specials") or [],
        }
    return out


def cost_for(
    blueprint: str,
    up_to_grade: int,
    have: dict[str, int],
    rolls: dict[int, int] | None = None,
    from_grade: int = 0,
) -> dict[str, Any]:
    """Materials to take a module from `from_grade` (done) to `up_to_grade`, given the rolls per grade."""
    bp = blueprints().get(blueprint)
    if not bp:
        return {"blueprint": blueprint, "known": False, "need": []}
    rolls = rolls or {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}
    need: dict[str, dict[str, Any]] = {}
    for g in range(max(1, from_grade + 1), up_to_grade + 1):
        grade = bp["grades"].get(g)
        if not grade:
            continue
        for comp in grade["components"]:
            key = comp["symbol"] or comp["name"]
            row = need.setdefault(key, {"symbol": comp["symbol"], "name": comp["name"], "count": 0})
            row["count"] += comp["count"] * rolls.get(g, 1)
    rows = []
    for row in need.values():
        got = int(have.get(row["symbol"] or "", 0))
        rows.append({**row, "have": got, "short": max(0, row["count"] - got)})
    rows.sort(key=lambda r: (-r["short"], r["name"]))
    return {"blueprint": blueprint, "known": True, "need": rows}
