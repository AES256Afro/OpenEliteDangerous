"""Remote workshop: whether an engineering job needs a trip to the engineer or can be done from the
Remote Workshop in any station's Outfitting.

Rules (docs/research/engineering-and-materials.md, section 1 item 6 and the closing notes item 8):
once an engineer is unlocked, a blueprint already on a module can be rolled again, taken up a grade
within the commander's rank with that engineer, and given an experimental effect remotely, for a
credit fee. Starting a new blueprint needs a visit, unless an unlocked engineer has that blueprint
pinned (one pin per engineer). The journal has no event for pins, so the commander records them here
(pins.json in the data folder).
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from openelite.config import atomic_write_text
from openelite.kb import blueprints as bp
from openelite.kb.loader import load
from openelite.kb.modules import ENGINEER_MODULE

REMOTE = "the Remote Workshop in Outfitting at any station"


class Pins:
    """Blueprint pinned at each engineer, by journal EngineerID, kept in pins.json."""

    def __init__(self, path: Path):
        self.path = path
        self.pins: dict[str, str] = {}
        if path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                self.pins = {str(k): str(v) for k, v in (data.get("pins") or {}).items() if v}
            except (OSError, json.JSONDecodeError, AttributeError):
                self.pins = {}

    def set(self, engineer_id: int, blueprint: str) -> None:
        if blueprint:
            self.pins[str(engineer_id)] = blueprint
        else:
            self.pins.pop(str(engineer_id), None)
        atomic_write_text(self.path, json.dumps({"pins": self.pins}, indent=2))


@lru_cache(maxsize=1)
def _engineers_kb() -> dict[int, dict[str, Any]]:
    return {int(e["id"]): e for e in load("engineers").get("ship_engineers", [])}


def engineer_blueprints(engineer_id: int) -> list[dict[str, str]]:
    """Every blueprint an engineer offers, as {blueprint, module}, for the pin picker."""
    e = _engineers_kb().get(int(engineer_id))
    if not e:
        return []
    groups = bp.module_groups()
    out = {}
    for module in e.get("modules") or {}:
        for grp, name in ENGINEER_MODULE.items():
            if name != module:
                continue
            for fd in (groups.get(grp) or {}).get("blueprints") or {}:
                out.setdefault(fd, module)
    return sorted(({"blueprint": k, "module": v} for k, v in out.items()), key=lambda r: (r["module"], r["blueprint"]))


def _distance(here: list[float] | None, engineer_id: int) -> float | None:
    c = (_engineers_kb().get(int(engineer_id)) or {}).get("coords")
    if not here or len(here) != 3 or not c:
        return None
    return round(math.dist(here, [float(x) for x in c]), 1)


def _place(e: dict[str, Any]) -> str:
    d = e.get("distance_ly")
    return f"{e['name']}, {e['system']}" + (f" ({d:,.1f} ly)" if d is not None else "")


def _nearest(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return min(rows, key=lambda e: (e["distance_ly"] is None, e["distance_ly"] or 0, -e["now"], e["name"]))


def advise(
    engineers: list[dict[str, Any]],
    here: list[float] | None,
    *,
    current_bp: str,
    current_grade: int,
    target_bp: str,
    target_grade: int,
    experimental: str = "",
    experimental_done: bool = False,
    pins: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Where a job can be done. `engineers` are the rows from wishlist._engineer_grades for the module."""
    rows = [{**e, "distance_ly": _distance(here, e["id"])} for e in engineers]
    unlocked = [e for e in rows if e["status"] == "Unlocked" and e["now"] >= 1]
    pins = pins or {}
    exp = (bp.specials().get(experimental) or {}).get("name", "") if experimental and not experimental_done else ""
    same = bool(current_bp) and current_bp == target_bp and current_grade >= 1

    def out(where: str, text: str, e: dict[str, Any] | None = None, upto: int | None = None) -> dict[str, Any]:
        return {
            "where": where, "text": text, "upto": upto,
            "engineer": e["name"] if e else "", "engineer_id": e["id"] if e else None,
            "system": e["system"] if e else "", "distance_ly": e["distance_ly"] if e else None,
        }

    def unlock_line(grade: int) -> dict[str, Any]:
        locked = [e for e in rows if e["status"] != "Unlocked" and e["max_grade"] >= grade]
        if not locked:
            return out("none", f"No engineer offers grade {grade} on this module.")
        e = _nearest(locked)
        state = "invited, not unlocked yet" if e["status"] == "Invited" else "not unlocked yet"
        return out("unlock", f"No engineer you have unlocked can do this. Nearest who can: {_place(e)}, {state}.", e)

    if same and current_grade >= target_grade and not exp:
        return out("done", "")

    if same:
        need = max(target_grade, current_grade)
        # With no grade left to roll, only the experimental remains, and any unlocked engineer for the module applies it.
        ok = [e for e in unlocked if e["now"] >= target_grade] if target_grade > current_grade else unlocked
        if ok:
            e = max(ok, key=lambda e: e["now"])
            steps = f"G{current_grade + 1} to G{target_grade}" if target_grade > current_grade else ""
            job = ", then ".join(x for x in (steps, exp) if x) or "the next roll"
            return out("remote", f"No trip needed: open {REMOTE} and pick {e['name']}: {job}.", e)
        part = [e for e in unlocked if e["now"] > current_grade]
        offers = [e for e in unlocked if e["max_grade"] >= need]
        if part or offers:
            e = max(part or offers, key=lambda e: e["now"])
            reach = f"The Remote Workshop takes it to G{e['now']} with {e['name']} from any station" if e["now"] > current_grade else f"Your rank with {e['name']} stops at G{e['now']}"
            more = (
                f"; G{max(e['now'] + 1, current_grade + 1)} and up need a higher rank with an engineer who offers them. Rolling with them raises your rank."
                if e["max_grade"] >= need else f"; for G{need} unlock an engineer who offers it."
            )
            return out("rank", reach + more, e, e["now"] if e["now"] > current_grade else None)
        return unlock_line(need)

    pinned = [e for e in unlocked if pins.get(str(e["id"])) == target_bp]
    if pinned:
        e = max(pinned, key=lambda e: e["now"])
        return out("pinned", f"No trip needed: you pinned this blueprint at {e['name']}, so {REMOTE} can start it.", e)
    if unlocked:
        full = [e for e in unlocked if e["now"] >= target_grade]
        offers = [e for e in unlocked if e["max_grade"] >= target_grade]
        e = _nearest(full or offers or unlocked)
        if e["now"] >= target_grade:
            limit = "."
        elif e["max_grade"] >= target_grade:
            limit = f", up to G{e['now']} at your rank with them."
        else:
            limit = f", up to G{e['max_grade']}, the most {e['name']} offers on this module."
        return out("trip", f"Trip needed to start a new blueprint: {_place(e)}. After the first roll there, the rest can be done from any station's Remote Workshop{limit}", e)
    return unlock_line(1)


def trips(jobs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group jobs that need a visit by engineer, nearest first. Each job carries `workshop` and `label`."""
    by: dict[str, dict[str, Any]] = {}
    for j in jobs:
        w = j.get("workshop") or {}
        if w.get("where") not in ("trip", "unlock") or not w.get("engineer"):
            continue
        t = by.setdefault(w["engineer"], {
            "engineer": w["engineer"], "engineer_id": w["engineer_id"], "system": w["system"],
            "distance_ly": w["distance_ly"], "unlock": w["where"] == "unlock", "jobs": [],
        })
        t["jobs"].append(j["label"])
    return sorted(by.values(), key=lambda t: (t["distance_ly"] is None, t["distance_ly"] or 0))
