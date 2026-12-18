"""Engineering plans: finish this ship, and a wishlist with a shopping list of materials.

Everything here is computed from the commander state plus the knowledge base. The wishlist itself is
the only persistent piece (wishlist.json in the data folder).
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

from openelite.advisor.workshop import advise, trips
from openelite.config import atomic_write_text
from openelite.journal.state import CommanderState, Ship, ShipModule
from openelite.kb import blueprints as bp
from openelite.kb.loader import load, materials_by_symbol
from openelite.kb.modules import engineer_module_name, group_for, group_label
from openelite.kb.modules import groups as module_groups
from openelite.kb.names import ship_name

# Rolls per grade at full access since the 18.08 rebalance (1 + 2 + 3 + 4 + 5 = 15 for grade 5).
ROLLS = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5}

TRADER_FOR = {"Raw": "Raw", "Manufactured": "Manufactured", "Encoded": "Encoded"}


def _have(state: CommanderState) -> dict[str, int]:
    m = state.materials
    return {**m.raw, **m.manufactured, **m.encoded}


def _norm_bp(name: str) -> str:
    return "Weapon_Overcharged" if name == "MC_Overcharged" else name


def _group_blueprints(grp: str) -> dict[str, dict[int, list[str]]]:
    """blueprint -> {grade: [engineer names]} for a coriolis group."""
    g = bp.module_groups().get(grp) or {}
    out: dict[str, dict[int, list[str]]] = {}
    for fd, grades in (g.get("blueprints") or {}).items():
        out[_norm_bp(fd)] = grades
    return out


def _engineer_grades(state: CommanderState, module_name: str | None) -> list[dict[str, Any]]:
    """Engineers who work on this module name, with the grade each can apply for this commander."""
    if not module_name:
        return []
    kb = load("engineers")
    by_id = {}
    for key, st in state.engineers.items():
        try:
            by_id[int(st.engineer_id or key)] = st
        except (TypeError, ValueError):
            continue
    rows = []
    for e in kb.get("ship_engineers", []):
        grade = (e.get("modules") or {}).get(module_name)
        if not grade:
            continue
        st = by_id.get(int(e["id"]))
        status = st.progress if st else "Unrevealed"
        rank = int(st.rank or 0) if st else 0
        now = min(int(grade), max(rank, 1)) if status == "Unlocked" else 0
        rows.append({
            "id": e["id"], "name": e["name"], "system": e.get("system", ""), "max_grade": int(grade),
            "status": status, "rank": rank, "now": now,
        })
    rows.sort(key=lambda r: (-r["now"], -r["max_grade"], r["name"]))
    return rows


def _special_cost(edname: str, have: dict[str, int]) -> list[dict[str, Any]]:
    sp = bp.specials().get(edname)
    if not sp:
        return []
    rows = []
    for c in sp["components"]:
        got = int(have.get(c["symbol"] or "", 0))
        rows.append({**c, "have": got, "short": max(0, c["count"] - got)})
    return rows


def _here(state: CommanderState) -> list[float] | None:
    pos = state.location.star_pos
    return list(pos) if len(pos) == 3 else None


def _module_entry(
    state: CommanderState, ship: Ship, m: ShipModule, have: dict[str, int], names: dict[str, str], pins: dict[str, str] | None = None
) -> dict[str, Any] | None:
    grp = group_for(m.item)
    if not grp:
        return None
    bps = _group_blueprints(grp)
    if not bps:
        return None
    module_name = engineer_module_name(m.item, grp)
    eng = m.engineering
    current_bp = _norm_bp(eng.blueprint_name) if eng else ""
    level = int(eng.level) if eng else 0
    max_grade = max((max(g.keys()) for g in bps.values() if g), default=5)
    engineers = _engineer_grades(state, module_name)
    best_now = max((r["now"] for r in engineers), default=0)
    here = _here(state)
    picks = []
    for p in (load("blueprint_picks").get("picks") or {}).get(grp, []) or []:
        sp = bp.specials().get(p.get("experimental") or "")
        picks.append({
            "blueprint": p["blueprint"],
            "experimental": p.get("experimental") or "",
            "experimental_name": sp["name"] if sp else "",
            "roles": p.get("roles") or [],
            "why": p.get("why", ""),
            "optional": bool(p.get("optional")),
            "workshop": advise(
                engineers, here, current_bp=current_bp, current_grade=level, target_bp=_norm_bp(p["blueprint"]), target_grade=max_grade,
                experimental=p.get("experimental") or "", experimental_done=bool(eng) and eng.experimental_effect == (p.get("experimental") or ""), pins=pins,
            ),
        })
    finish = None
    if current_bp and level < max_grade:
        finish = bp.cost_for(current_bp, max_grade, have, ROLLS, from_grade=level)
    return {
        "ship_id": ship.ship_id,
        "slot": m.slot,
        "item": m.item,
        "item_name": names.get(m.item.lower(), m.item),
        "group": grp,
        "group_label": group_label(grp),
        "blueprint": current_bp,
        "grade": level,
        "experimental": eng.experimental_effect if eng else "",
        "experimental_name": (eng.experimental_effect_localised or eng.experimental_effect) if eng else "",
        "engineer": eng.engineer if eng else "",
        "max_grade": max_grade,
        "best_now": best_now,
        "engineers": engineers,
        "picks": picks,
        "finish": finish,
        "done": bool(current_bp) and level >= max_grade,
        "workshop": advise(engineers, here, current_bp=current_bp, current_grade=level, target_bp=current_bp, target_grade=max_grade, pins=pins) if current_bp else None,
    }


def ship_plan(state: CommanderState, ship: Ship, names: dict[str, str], pins: dict[str, str] | None = None) -> dict[str, Any]:
    have = _have(state)
    rows = []
    for m in ship.modules:
        e = _module_entry(state, ship, m, have, names, pins)
        if e:
            rows.append(e)
    order = {"standard": 0, "internal": 1, "hardpoints": 2}
    kinds = module_groups()
    rows.sort(key=lambda r: (order.get((kinds.get(r["group"]) or {}).get("kind", ""), 3), r["done"], r["group_label"]))
    engineered = sum(1 for r in rows if r["blueprint"])
    done = sum(1 for r in rows if r["done"])
    short = sum(1 for r in rows if r["finish"] and any(x["short"] for x in r["finish"]["need"]))
    return {
        "ship_id": ship.ship_id,
        "ship_name": ship.name or ship_name(ship.ship_type, ship.ship_type_localised),
        "ship_type": ship.ship_type,
        "modules": rows,
        "summary": {"engineerable": len(rows), "engineered": engineered, "grade_max": done, "short_of_materials": short},
    }


class Wishlist:
    """Modules the commander means to engineer, kept in wishlist.json."""

    def __init__(self, path: Path):
        self.path = path
        self.entries: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.entries = [e for e in data.get("entries", []) if isinstance(e, dict)]
        except (OSError, json.JSONDecodeError):
            self.entries = []

    def save(self) -> None:
        atomic_write_text(self.path, json.dumps({"entries": self.entries}, indent=2))

    def add(self, entry: dict[str, Any]) -> dict[str, Any]:
        entry = dict(entry)
        entry["id"] = max((int(e.get("id", 0)) for e in self.entries), default=0) + 1
        entry["added_at"] = time.time()
        # One entry per module slot: adding again replaces the old target.
        self.entries = [
            e for e in self.entries
            if not (e.get("ship_id") == entry.get("ship_id") and e.get("slot") == entry.get("slot"))
        ]
        self.entries.append(entry)
        self.save()
        return entry

    def remove(self, entry_id: int) -> None:
        self.entries = [e for e in self.entries if int(e.get("id", 0)) != int(entry_id)]
        self.save()


def sources_for(symbol: str) -> list[dict[str, Any]]:
    out = []
    for src in load("material_sources").get("sources", []):
        mats = src.get("materials") or []
        via_trade = symbol in (src.get("trade_into") or [])
        if symbol in mats or via_trade or any(str(x).startswith("any") for x in mats):
            how = src.get("how", "")
            if via_trade and symbol not in mats:
                how = f"Farm the grade 5 materials here, then trade them 6 to 1 at an Encoded trader. {how}"
            out.append({
                "key": src["key"], "name": src["name"], "system": src.get("system", ""), "kind": src.get("kind", ""),
                "how": how, "specific": symbol in mats or via_trade, "via_trade": via_trade and symbol not in mats,
            })
    out.sort(key=lambda s: (not s["specific"], s["name"]))
    return out


def trade_hints(symbol: str, short: int, have: dict[str, int]) -> list[dict[str, Any]]:
    """Ways to cover a shortfall at a material trader from what is already held."""
    mats = materials_by_symbol()
    me = mats.get(symbol)
    if not me or not me.tradeable or short <= 0:
        return []
    hints = []
    for other in mats.values():
        if other.symbol == symbol or not other.tradeable or other.type != me.type:
            continue
        got = int(have.get(other.symbol, 0))
        if got <= 0:
            continue
        same_cat = other.category == me.category and bool(me.category)
        diff = other.grade - me.grade
        per_unit = 1.0
        if diff > 0:
            # Trading down: 1 gives 3 per grade in the same category; a category change costs 2 for 1 first.
            per_unit = 3 ** diff if same_cat else (3 ** diff) / 2
            need_units = math.ceil(short / per_unit)
        elif diff == 0 and not same_cat:
            need_units = short * 6
        elif diff < 0:
            # Trading up: 6 per grade in the same category, 6 more for a category change.
            need_units = short * (6 ** (-diff)) * (1 if same_cat else 6)
        else:
            continue
        if need_units <= got:
            trader = TRADER_FOR.get(me.type, me.type)
            yield_units = int(need_units * per_unit) if diff > 0 else short
            hints.append({
                "symbol": other.symbol, "name": other.name, "grade": other.grade, "units": int(need_units),
                "have": got, "trader": trader,
                "text": f"Trade {int(need_units)} {other.name} (G{other.grade}) at a {trader} trader for {yield_units} {me.name}",
            })
    hints.sort(key=lambda h: (h["units"] / max(h["have"], 1), -h["grade"]))
    return hints[:3]


def _entry_need(state: CommanderState, e: dict[str, Any], have: dict[str, int]) -> tuple[Any, Any, int, bool, int, list[dict[str, Any]]]:
    """One wishlist entry: its ship, module, grade now, special done, target grade and the materials still to spend."""
    ship = state.ships.get(int(e.get("ship_id", -1)))
    module = None
    if ship:
        module = next((m for m in ship.modules if m.slot == e.get("slot")), None)
    current = 0
    has_special = False
    if module and module.engineering and _norm_bp(module.engineering.blueprint_name) == e.get("blueprint"):
        current = int(module.engineering.level)
        has_special = bool(module.engineering.experimental_effect) and module.engineering.experimental_effect == e.get("experimental")
    target = int(e.get("target_grade", 5))
    cost = bp.cost_for(e.get("blueprint", ""), target, have, ROLLS, from_grade=current)
    special_rows = [] if (not e.get("experimental") or has_special) else _special_cost(e["experimental"], have)
    return ship, module, current, has_special, target, cost["need"] + special_rows


def material_targets(state: CommanderState, wl: Wishlist) -> dict[str, dict[str, Any]]:
    """What the wishlist still needs of each material in total, and for which modules: the alert that says a
    target is reached reads this."""
    have = _have(state)
    out: dict[str, dict[str, Any]] = {}
    for e in wl.entries:
        ship, _module, current, has_special, target, rows = _entry_need(state, e, have)
        if current >= target and (has_special or not e.get("experimental")):
            continue
        label = f"{group_label(e.get('group', ''))} on {(ship.name or ship_name(ship.ship_type, ship.ship_type_localised)) if ship else e.get('ship_name', '')}"
        for r in rows:
            if r["symbol"]:
                t = out.setdefault(r["symbol"], {"count": 0, "for": []})
                t["count"] += r["count"]
                if label not in t["for"]:
                    t["for"].append(label)
    return out


def wishlist_plan(state: CommanderState, wl: Wishlist, names: dict[str, str], pins: dict[str, str] | None = None) -> dict[str, Any]:
    have = _have(state)
    here = _here(state)
    mats = materials_by_symbol()
    entries = []
    totals: dict[str, dict[str, Any]] = {}
    for e in wl.entries:
        ship, module, current, has_special, target, rows = _entry_need(state, e, have)
        for r in rows:
            key = r["symbol"] or r["name"]
            t = totals.setdefault(key, {"symbol": r["symbol"], "name": r["name"], "count": 0})
            t["count"] += r["count"]
        sp = bp.specials().get(e.get("experimental") or "")
        done = current >= target and (has_special or not e.get("experimental"))
        current_bp = _norm_bp(module.engineering.blueprint_name) if module and module.engineering else ""
        workshop = None
        if module and not done:
            workshop = advise(
                _engineer_grades(state, engineer_module_name(module.item, e.get("group") or group_for(module.item))), here,
                current_bp=current_bp, current_grade=int(module.engineering.level) if module.engineering else 0,
                target_bp=e.get("blueprint", ""), target_grade=target, experimental=e.get("experimental") or "",
                experimental_done=has_special, pins=pins,
            )
        entries.append({
            **e,
            "item_name": names.get(str(e.get("item", "")).lower(), e.get("item_name") or e.get("item")),
            "group_label": group_label(e.get("group", "")),
            "ship_name": (ship.name or ship_name(ship.ship_type, ship.ship_type_localised)) if ship else e.get("ship_name", ""),
            "present": module is not None,
            "current_grade": current,
            "target_grade": target,
            "experimental_name": sp["name"] if sp else "",
            "experimental_done": has_special,
            "done": done,
            "workshop": workshop,
            "label": f"{group_label(e.get('group', ''))} on {(ship.name or ship_name(ship.ship_type, ship.ship_type_localised)) if ship else e.get('ship_name', '')}",
            "need": rows,
            "rolls_left": sum(ROLLS.get(g, 1) for g in range(current + 1, target + 1)),
        })
    shopping = []
    for t in totals.values():
        got = int(have.get(t["symbol"] or "", 0))
        info = mats.get(t["symbol"] or "")
        short = max(0, t["count"] - got)
        shopping.append({
            **t, "have": got, "short": short,
            "grade": info.grade if info else 0, "type": info.type if info else "", "category": info.category if info else "",
            "cap": (300 if info and info.grade == 1 else 250 if info and info.grade == 2 else 200 if info and info.grade == 3 else 150 if info and info.grade == 4 else 100) if info else 0,
            "sources": sources_for(t["symbol"]) if short and t["symbol"] else [],
            "trade": trade_hints(t["symbol"], short, have) if short and t["symbol"] else [],
        })
    shopping.sort(key=lambda r: (-r["short"], r["type"], -r["grade"], r["name"]))
    return {
        "entries": entries,
        "shopping": shopping,
        "summary": {
            "entries": len(entries),
            "done": sum(1 for e in entries if e["done"]),
            "materials_short": sum(1 for s in shopping if s["short"]),
            "rolls_left": sum(e["rolls_left"] for e in entries),
            "remote": sum(1 for e in entries if (e["workshop"] or {}).get("where") in ("remote", "pinned")),
            "trips": sum(1 for e in entries if (e["workshop"] or {}).get("where") in ("trip", "unlock")),
        },
        "trips": trips(entries),
    }
