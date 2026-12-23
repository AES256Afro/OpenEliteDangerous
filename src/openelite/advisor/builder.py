"""Loadout builder: lay out a hull's slots, fit modules, and work out what the fit does.

Stats follow EDCD coriolis's Calculations.js (jump range, shield curve, thruster curve) on the
vendored coriolis-data module and hull files. Engineered modules carried over from the journal keep
their effect: each journal modifier scales the base value by Value / OriginalValue. Weapon damage,
resistances and heat are left to Coriolis and EDSY, which the export links open.
"""

from __future__ import annotations

import math
import re
import time
from functools import lru_cache
from typing import Any

from openelite import __version__
from openelite.advisor.activities import comfort_kit
from openelite.journal.state import CommanderState, Ship
from openelite.kb.loader import load, outfitting_names
from openelite.kb.modules import group_label, modules_db, ships_db
from openelite.kb.names import ship_name

CORE = [
    ("PowerPlant", "pp", "Power plant"),
    ("MainEngines", "t", "Thrusters"),
    ("FrameShiftDrive", "fsd", "Frame shift drive"),
    ("LifeSupport", "ls", "Life support"),
    ("PowerDistributor", "pd", "Power distributor"),
    ("Radar", "s", "Sensors"),
    ("FuelTank", "ft", "Fuel tank"),
]
HARDPOINT_SIZE = {1: "Small", 2: "Medium", 3: "Large", 4: "Huge"}
ARMOUR_SUFFIX = ["grade1", "grade2", "grade3", "mirrored", "reactive"]
# Restricted optional slots: coriolis name -> (journal slot prefix, label, key the page shows).
RESTRICTED = {
    "Military": ("Military", "Military slot", "military"),
    "Cargo": ("Cargo", "Cargo slot", "cargo"),
    "MkIIPassenger": ("Passenger", "Passenger slot", "passenger"),
    "Limpets": ("LimpetController", "Limpet controller slot", "limpets"),
    "Fighter": ("FighterBay", "Hangar slot", "hangar"),
}
SHIELD_GROUPS = {"sg", "bsg", "psg"}
# Optional modules a ship can carry one of; a second one does nothing or the game refuses it.
UNIQUE_GROUPS = {"sg": "shield generator", "bsg": "shield generator", "psg": "shield generator", "fs": "fuel scoop", "rf": "refinery",
                 "dc": "docking computer", "sua": "supercruise assist", "fi": "FSD interdictor", "fh": "fighter hangar",
                 "pv": "planetary vehicle hangar", "ss": "detailed surface scanner", "gfsb": "Guardian FSD booster"}

# Journal modifier label -> coriolis fields it scales.
SCALE: dict[str, tuple[str, ...]] = {
    "Mass": ("mass",),
    "PowerDraw": ("power",),
    "PowerCapacity": ("pgen",),
    "FSDOptimalMass": ("optmass",),
    "MaxFuelPerJump": ("maxfuel",),
    "EngineOptimalMass": ("minmass", "optmass", "maxmass"),
    "EngineOptPerformance": ("minmul", "optmul", "maxmul"),
    "ShieldGenOptimalMass": ("minmass", "optmass", "maxmass"),
    "ShieldGenStrength": ("minmul", "optmul", "maxmul"),
    "DefenceModifierShieldMultiplier": ("shieldboost",),
    "DefenceModifierShieldAddition": ("shieldaddition",),
    "DefenceModifierHealthAddition": ("hullreinforcement",),
    "DefenceModifierHealthMultiplier": ("hullboost",),
    "FSDJumpRangeBoost": ("jumpboost",),
    "EnginesCapacity": ("engcap",),
    "SystemsCapacity": ("syscap",),
    "WeaponsCapacity": ("wepcap",),
    "EnginesRecharge": ("engrate",),
    "SystemsRecharge": ("sysrate",),
    "WeaponsRecharge": ("weprate",),
    "FuelScoopRate": ("rate",),
}
# Labels whose journal value is a percentage of a base that may be zero (HRP hull boost, booster bonus).
PERCENT = {"DefenceModifierShieldMultiplier", "DefenceModifierHealthMultiplier"}

STAT_KEYS = ("pgen", "optmass", "maxfuel", "fuelmul", "fuelpower", "minmass", "maxmass", "minmul", "optmul", "maxmul", "shieldboost",
             "shieldaddition", "hullreinforcement", "hullboost", "jumpboost", "engcap", "syscap", "wepcap", "engrate", "sysrate", "weprate",
             "cargo", "fuel", "passengers", "rate", "bays", "damage", "dps", "explres", "kinres", "thermres", "causres")


# ----------------------------------------------------------------------------- data
@lru_cache(maxsize=1)
def hull_rows() -> dict[str, dict[str, Any]]:
    """journal ship symbol -> kb/ships.yaml row, for hulls coriolis-data knows."""
    out = {}
    db = ships_db()
    for row in load("ships").get("ships", []):
        key = row.get("coriolis")
        if key and key in db:
            out[row["symbol"]] = row
    return out


def hull(symbol: str) -> dict[str, Any] | None:
    row = hull_rows().get((symbol or "").lower())
    return ships_db().get(row["coriolis"]) if row else None


@lru_cache(maxsize=1)
def _symbol_by_key() -> dict[str, str]:
    return {row["coriolis"]: sym for sym, row in hull_rows().items()}


def only_on(raw: dict[str, Any]) -> list[str]:
    """Journal symbols of the hulls a module is limited to; empty when any hull takes it."""
    ships = raw.get("ship") or []
    return [_symbol_by_key().get(k, k) for k in ([ships] if isinstance(ships, str) else ships)]


def section_of(entry: dict[str, Any]) -> str:
    if entry["kind"] == "standard":
        return "core"
    if entry["kind"] == "hardpoints":
        return "utility" if not entry.get("class") else "weapon"
    return "internal"


def module_name(symbol: str, names: dict[str, str] | None = None) -> str:
    names = names if names is not None else outfitting_names()
    hit = names.get(symbol)
    if hit:
        return hit
    m = modules_db().get(symbol)
    if m:
        return f"{group_label(m['grp'])} {m.get('class') or ''}{m.get('rating') or ''}".strip()
    return symbol


@lru_cache(maxsize=1)
def catalog() -> dict[str, Any]:
    names = outfitting_names()
    mods = []
    groups: dict[str, dict[str, Any]] = {}
    for sym, m in sorted(modules_db().items()):
        if sym.startswith(("int_missing", "hpt_missing")):
            continue
        sec = section_of(m)
        raw = m.get("raw") or {}
        mods.append({
            "symbol": sym,
            "grp": m["grp"],
            "section": sec,
            "class": int(m.get("class") or 0),
            "rating": m.get("rating") or "",
            "mount": m.get("mount") or "",
            "name": module_name(sym, names),
            "cost": int(m.get("cost") or 0),
            "mass": float(m.get("mass") or 0),
            "power": float(m.get("power") or 0),
            "ships": only_on(raw),
            "stats": {k: raw[k] for k in STAT_KEYS if isinstance(raw.get(k), (int, float))},
        })
        g = groups.setdefault(m["grp"], {"grp": m["grp"], "label": group_label(m["grp"]), "section": sec, "count": 0})
        g["count"] += 1
    return {"modules": mods, "groups": sorted(groups.values(), key=lambda g: (g["section"], g["label"]))}


def _by_id(kind: str) -> dict[str, str]:
    """coriolis module id -> symbol, within one kind (ids repeat between hardpoints and internals)."""
    out = {}
    for sym, m in modules_db().items():
        if m.get("id") and m["kind"] == kind:
            out.setdefault(str(m["id"]), sym)
    return out


# ----------------------------------------------------------------------------- slots
def layout(symbol: str) -> list[dict[str, Any]]:
    """Every slot of the hull with what may go in it, named the way the journal names them."""
    h = hull(symbol)
    if not h:
        return []
    slots = h["slots"]
    out: list[dict[str, Any]] = [{"slot": "Armour", "section": "core", "size": 0, "label": "Armour", "groups": ["bh"]}]
    for (slot, grp, label), size in zip(CORE, slots.get("standard", []), strict=False):
        out.append({"slot": slot, "section": "core", "size": int(size), "label": f"{label}, class {size}", "groups": [grp]})
    counts: dict[str, int] = {}
    tiny = 0
    for hp in slots.get("hardpoints", []):
        spec = hp if isinstance(hp, dict) else {"class": hp}
        size = int(spec.get("class", 0))
        if size == 0:
            tiny += 1
            out.append({"slot": f"TinyHardpoint{tiny}", "section": "utility", "size": 0, "label": f"Utility mount {tiny}", "groups": None})
        else:
            word = HARDPOINT_SIZE.get(size, "Large")
            counts[word] = counts.get(word, 0) + 1
            mining = spec.get("name") == "Mining"
            eligible = spec.get("eligible") or {}
            out.append({"slot": f"{word}{'Mining' if mining else ''}Hardpoint{counts[word]}", "section": "weapon", "size": size,
                        "label": f"{word} {'mining ' if mining else ''}hardpoint {counts[word]}", "groups": sorted(eligible) or None,
                        "mvr": bool(spec.get("mvr") or eligible.get("mvr"))})
    n = 0
    special: dict[str, int] = {}
    for s in slots.get("internal", []):
        if isinstance(s, dict):
            size = int(s.get("class", 1))
            if s.get("name") == "PlanetaryApproachSuite":
                out.append({"slot": "PlanetaryApproachSuite", "section": "pas", "size": 1, "label": "Planetary approach suite", "groups": ["pas"]})
                continue
            prefix, label, key = RESTRICTED[s["name"]]
            special[prefix] = special.get(prefix, 0) + 1
            out.append({"slot": f"{prefix}{special[prefix]:02d}", "section": "internal", "size": size, "label": f"{label} {special[prefix]}, class {size}",
                        "groups": sorted(s.get("eligible") or {}), "restricted": key})
            continue
        n += 1
        out.append({"slot": f"Slot{n:02d}_Size{int(s)}", "section": "internal", "size": int(s), "label": f"Optional slot {n}, class {s}", "groups": None})
    return out


def armour_options(symbol: str) -> list[dict[str, Any]]:
    h = hull(symbol)
    if not h:
        return []
    out = []
    bulkheads = h.get("bulkheads") or []
    # Hulls with Mk II ablative armour list the free stock alloy first, as a sixth entry.
    suffixes = ["grade1_default", *ARMOUR_SUFFIX] if len(bulkheads) > len(ARMOUR_SUFFIX) else ARMOUR_SUFFIX
    for suffix, b in zip(suffixes, bulkheads, strict=False):
        out.append({"symbol": f"{symbol}_armour_{suffix}", "name": b.get("name") or suffix, "cost": int(b.get("cost") or 0),
                    "mass": float(b.get("mass") or 0), "hullboost": float(b.get("hullboost") or 0)})
    return out


def stock(symbol: str) -> list[dict[str, Any]]:
    """The fit the shipyard sells the hull with."""
    h = hull(symbol)
    if not h:
        return []
    lay = layout(symbol)
    db = modules_db()
    defaults = h.get("defaults") or {}
    out = [{"slot": "Armour", "item": armour_options(symbol)[0]["symbol"]}]
    std_ids = _by_id("standard")
    for (slot, grp, _), code in zip(CORE, defaults.get("standard", []), strict=False):
        m = re.match(r"^(\d)([A-E])$", str(code))
        if not m:
            # Newer hulls name their stock module by coriolis id (an SCO drive, for example).
            hit = std_ids.get(str(code))
        else:
            same = [s for s, e in db.items() if e["grp"] == grp and str(e.get("class")) == m.group(1) and e.get("rating") == m.group(2)]
            plain = [s for s in same if not any(x in s for x in ("overcharge", "_fast", "mkii"))]
            hit = (plain or sorted(same, key=len) or [None])[0]
        if hit:
            out.append({"slot": slot, "item": hit})
    for kind, codes in (("hardpoints", defaults.get("hardpoints", [])), ("internal", defaults.get("internal", []))):
        ids = _by_id(kind)
        slots = [s for s in lay if (s["section"] in ("weapon", "utility")) == (kind == "hardpoints") and s["section"] != "core"]
        for s, code in zip(slots, codes, strict=False):
            if code in (0, "0", "", None):
                continue
            sym = ids.get(str(code))
            if sym:
                out.append({"slot": s["slot"], "item": sym})
    return out


def from_ship(ship: Ship) -> list[dict[str, Any]]:
    from openelite.advisor.loadouts import COSMETIC

    out = []
    for m in ship.modules:
        if (COSMETIC.match(m.slot) or m.slot.startswith("Hologram")) and m.slot != "PlanetaryApproachSuite":
            continue
        row: dict[str, Any] = {"slot": m.slot, "item": m.item.lower()}
        if m.engineering and m.engineering.blueprint_name:
            e = m.engineering
            row["engineering"] = {
                "Engineer": e.engineer, "EngineerID": e.engineer_id, "BlueprintName": e.blueprint_name, "BlueprintID": e.blueprint_id,
                "Level": e.level, "Quality": e.quality, "Modifiers": e.modifiers,
                **({"ExperimentalEffect": e.experimental_effect, "ExperimentalEffect_Localised": e.experimental_effect_localised or e.experimental_effect} if e.experimental_effect else {}),
            }
        out.append(row)
    return out


def from_build(build: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    for m in build.get("Modules") or []:
        row: dict[str, Any] = {"slot": m["Slot"], "item": str(m["Item"]).lower()}
        if m.get("Engineering"):
            row["engineering"] = m["Engineering"]
        out.append(row)
    return out


# ----------------------------------------------------------------------------- stats
def effective(item: str, engineering: dict[str, Any] | None, symbol: str = "") -> dict[str, Any] | None:
    """Base coriolis values for the module with the journal's engineering applied."""
    db = modules_db()
    m = db.get(item)
    if m:
        vals: dict[str, Any] = {k: v for k, v in (m.get("raw") or {}).items() if isinstance(v, (int, float))}
        vals["grp"] = m["grp"]
        vals["class"] = int(m.get("class") or 0)
        vals["cost"] = int(m.get("cost") or 0)
    elif "_armour_" in item:
        opts = {o["symbol"]: o for o in armour_options(symbol or item.split("_armour_")[0])}
        o = opts.get(item)
        if not o:
            return None
        vals = {"grp": "bh", "class": 0, "cost": o["cost"], "mass": o["mass"], "hullboost": o["hullboost"]}
    else:
        return None
    for k in ("mass", "power"):
        vals[k] = float(vals.get(k) or 0)
    if engineering:
        for mod in engineering.get("Modifiers") or []:
            label = mod.get("Label")
            fields = SCALE.get(label or "")
            value = mod.get("Value")
            if not fields or not isinstance(value, (int, float)):
                continue
            orig = mod.get("OriginalValue")
            if isinstance(orig, (int, float)) and orig:
                ratio = value / orig
                for f in fields:
                    if isinstance(vals.get(f), (int, float)):
                        vals[f] = vals[f] * ratio
                    elif len(fields) == 1:
                        vals[f] = value / 100 if label in PERCENT else value
            elif label in PERCENT:
                vals[fields[0]] = float(vals.get(fields[0]) or 0) + value / 100
            elif len(fields) == 1:
                vals[fields[0]] = value
    return vals


def _curve(mass: float, minmass: float, optmass: float, maxmass: float, minmul: float, optmul: float, maxmul: float) -> float:
    """coriolis normValues: the multiplier a shield generator or thruster gives at this mass."""
    if maxmass <= minmass or maxmul == minmul:
        return optmul
    xnorm = min(1.0, (maxmass - mass) / (maxmass - minmass))
    if xnorm <= 0:
        return minmul
    try:
        exponent = math.log((optmul - minmul) / (maxmul - minmul)) / math.log(min(1.0, (maxmass - optmass) / (maxmass - minmass)))
    except (ValueError, ZeroDivisionError):
        return optmul
    return minmul + xnorm**exponent * (maxmul - minmul)


def jump_range(mass: float, fsd: dict[str, Any], fuel: float | None = None, boost: float = 0.0) -> float:
    maxfuel = float(fsd.get("maxfuel") or 0)
    if not maxfuel or not fsd.get("fuelmul") or not fsd.get("fuelpower") or mass <= 0:
        return 0.0
    f = maxfuel if fuel is None else min(fuel, maxfuel)
    return (f / fsd["fuelmul"]) ** (1 / fsd["fuelpower"]) * float(fsd.get("optmass") or 0) / mass + boost


def total_range(mass: float, fsd: dict[str, Any], fuel: float, boost: float = 0.0) -> float:
    total = 0.0
    left = fuel
    maxfuel = float(fsd.get("maxfuel") or 0)
    while left > 0.01 and maxfuel:
        use = min(left, maxfuel)
        total += jump_range(mass, fsd, use, boost)
        mass -= use
        left -= use
    return total


def stats(symbol: str, modules: list[dict[str, Any]], credits: int = 0, names: dict[str, str] | None = None, mass_offset: float = 0.0) -> dict[str, Any]:
    """What the fit does. ``mass_offset`` is the gap between coriolis-data and the journal's UnladenMass
    for the ship the build started from, so swapping modules moves the numbers the game shows."""
    symbol = (symbol or "").lower()
    h = hull(symbol)
    row = hull_rows().get(symbol, {})
    if not h:
        return {"known": False, "ship": symbol, "ship_display": ship_name(symbol),
                "warnings": [{"tone": "warn", "text": f"{ship_name(symbol)} is not in the coriolis-data files this app carries yet, so its slots and stats are unknown. Coriolis and EDSY may have it."}]}
    names = names if names is not None else outfitting_names()
    p = h["properties"]
    lay = {s["slot"]: s for s in layout(symbol)}
    fitted: list[tuple[dict[str, Any], dict[str, Any], dict[str, Any]]] = []
    unknown = []
    warnings: list[dict[str, str]] = []
    for m in modules:
        item = str(m.get("item") or "").lower()
        if not item:
            continue
        v = effective(item, m.get("engineering"), symbol)
        if v is None:
            unknown.append(item)
            continue
        fitted.append((m, v, lay.get(m.get("slot", ""), {})))

    by_slot = {m["slot"]: v for m, v, _ in fitted}
    hull_mass = float(p.get("hullMass") or 0)
    mass = hull_mass + sum(v["mass"] for _, v, _ in fitted) + mass_offset
    fuel = sum(float(v.get("fuel") or 0) for _, v, _ in fitted if v["grp"] == "ft")
    main_tank = float(by_slot.get("FuelTank", {}).get("fuel") or 0)
    cargo = sum(float(v.get("cargo") or 0) for _, v, _ in fitted if v["grp"] in ("cr", "crl"))
    passengers = int(sum(float(v.get("passengers") or 0) for _, v, _ in fitted))
    reserve = float(p.get("reserveFuelCapacity") or 0)
    pp = by_slot.get("PowerPlant")
    available = float((pp or {}).get("pgen") or 0)
    deployed = sum(v["power"] for m, v, _ in fitted if m["slot"] != "PowerPlant")
    retracted = sum(v["power"] for m, v, s in fitted if m["slot"] != "PowerPlant" and s.get("section") != "weapon")

    fsd = by_slot.get("FrameShiftDrive")
    jboost = sum(float(v.get("jumpboost") or 0) for _, v, _ in fitted if v["grp"] == "gfsb")
    jump: dict[str, Any] = {"unladen": 0.0, "laden": 0.0, "full_tank": 0.0, "fuel_per_jump": 0.0}
    if fsd:
        maxfuel = float(fsd.get("maxfuel") or 0)
        # The in-game figure (and the journal's MaxJumpRange) carries one jump's fuel, no reserve, no cargo.
        jump["unladen"] = jump_range(mass + min(maxfuel, fuel), fsd, None, jboost)
        jump["laden"] = jump_range(mass + fuel + cargo + reserve, fsd, None, jboost)
        jump["full_tank"] = total_range(mass + fuel + reserve, fsd, fuel, jboost)
        jump["fuel_per_jump"] = maxfuel

    sg = next((v for _, v, _ in fitted if v["grp"] in SHIELD_GROUPS), None)
    boosters = sum(float(v.get("shieldboost") or 0) for _, v, _ in fitted if v["grp"] == "sb")
    shield = 0.0
    if sg:
        mul = _curve(hull_mass, sg.get("minmass", 0), sg.get("optmass", 0), sg.get("maxmass", 0), sg.get("minmul", 1), sg.get("optmul", 1), sg.get("maxmul", 1))
        shield = float(p.get("baseShieldStrength") or 0) * mul * (1 + boosters)
        shield += sum(float(v.get("shieldaddition") or 0) for _, v, _ in fitted)
    base_armour = float(p.get("baseArmour") or 0)
    armour = base_armour * (1 + float(by_slot.get("Armour", {}).get("hullboost") or 0))
    armour += sum(float(v.get("hullreinforcement") or 0) + float(v.get("hullboost") or 0) * base_armour for m, v, _ in fitted if m["slot"] != "Armour")

    thr = by_slot.get("MainEngines")
    pd = by_slot.get("PowerDistributor")
    speed = {"top": 0.0, "boost": 0.0, "can_boost": False}
    if thr:
        mul = _curve(mass + fuel, thr.get("minmass", 0), thr.get("optmass", 0), thr.get("maxmass", 0), thr.get("minmul", 1), thr.get("optmul", 1), thr.get("maxmul", 1))
        speed["top"] = float(p.get("speed") or 0) * mul
        speed["can_boost"] = bool(pd) and float((pd or {}).get("engcap") or 0) >= float(p.get("boostEnergy") or 0)
        speed["boost"] = float(p.get("boost") or 0) * mul if speed["can_boost"] else 0.0
        if mass + fuel > float(thr.get("maxmass") or 0):
            warnings.append({"tone": "bad", "text": f"The ship is heavier ({mass + fuel:.0f} t) than these thrusters can move ({thr.get('maxmass', 0):.0f} t). The game will not let it launch; fit bigger thrusters."})

    hull_cost = int(p.get("hullCost") or row.get("hull_cost") or 0)
    modules_cost = sum(int(v.get("cost") or 0) for _, v, _ in fitted)
    unpriced = sorted({m["item"] for m, v, _ in fitted if not v.get("cost") and v["grp"] not in ("bh",) and not str(m["item"]).endswith("_armour_grade1")})
    total = hull_cost + modules_cost
    rebuy = int(round(total * 0.05))

    # ------------------------------------------------------------ warnings
    for slot, _grp, label in CORE:
        if slot not in by_slot:
            warnings.append({"tone": "bad", "text": f"No {label.lower()} fitted. Every core slot needs a module."})
    if available and retracted > available:
        warnings.append({"tone": "bad", "text": f"Power draw ({retracted:.2f} MW) is over the plant's {available:.2f} MW with hardpoints retracted. Modules will shut down; fit a bigger plant or drop modules."})
    elif available and deployed > available:
        warnings.append({"tone": "warn", "text": f"With hardpoints out the draw is {deployed:.2f} MW against {available:.2f} MW. Set module priorities in the game so the shield and thrusters stay on."})
    if thr and not speed["can_boost"]:
        warnings.append({"tone": "warn", "text": "The power distributor's engine capacitor is too small to boost. Fit a bigger distributor."})
    seen: dict[str, str] = {}
    for m, v, s in fitted:
        g = v["grp"]
        if g in UNIQUE_GROUPS:
            name = UNIQUE_GROUPS[g]
            if name in seen:
                warnings.append({"tone": "warn", "text": f"Two {name}s fitted ({seen[name]} and {m['slot']}). Only one works."})
            seen[name] = m["slot"]
        size = s.get("size")
        if s and size is not None and v.get("class", 0) > size and s.get("section") not in ("utility", "pas") and g != "bh":
            warnings.append({"tone": "bad", "text": f"{module_name(m['item'], names)} is class {v['class']}, too big for {s.get('label', m['slot'])}."})
        allowed = s.get("groups")
        if allowed and g not in allowed and g != "bh":
            warnings.append({"tone": "bad", "text": f"{module_name(m['item'], names)} cannot go in {s.get('label', m['slot'])}."})
        elif g == "mvr" and s.get("mvr") is False:
            warnings.append({"tone": "bad", "text": f"{module_name(m['item'], names)} cannot go in {s.get('label', m['slot'])}."})
    if credits and rebuy > credits:
        warnings.append({"tone": "warn", "text": f"The rebuy ({rebuy:,} Cr) is more than you have ({credits:,} Cr). Losing this ship would leave you unable to buy it back."})
    if unknown:
        warnings.append({"tone": "warn", "text": f"{len(unknown)} module{'s' if len(unknown) != 1 else ''} not in the module data, so mass and power leave {'them' if len(unknown) != 1 else 'it'} out: {', '.join(unknown[:4])}."})

    # ------------------------------------------------------------ comfort kit
    fitted_items = [m["item"] for m, _, _ in fitted]
    free = sorted((s for s in layout(symbol) if s["section"] == "internal" and not s.get("restricted") and s["slot"] not in by_slot), key=lambda s: s["size"])
    comfort = []
    for k in comfort_kit().values():
        have = any(any(n in it for n in k.get("any") or []) for it in fitted_items)
        row_c: dict[str, Any] = {"key": k["key"], "name": k["name"], "have": have, "what": k.get("what", ""), "slot": k.get("slot", ""), "add": None}
        if not have and k["key"] in ("sca", "adc"):
            target = next((s for s in free if s["size"] >= 1), None)
            if target:
                row_c["add"] = {"slot": target["slot"], "item": "int_supercruiseassist" if k["key"] == "sca" else "int_dockingcomputer_advanced", "label": target["label"]}
        comfort.append(row_c)

    return {
        "known": True,
        "ship": symbol,
        "ship_display": ship_name(symbol),
        "hull": {
            "cost": hull_cost, "mass": hull_mass, "shield": p.get("baseShieldStrength"), "armour": base_armour, "speed": p.get("speed"),
            "boost": p.get("boost"), "reserve": reserve, "pad": {1: "small", 2: "medium", 3: "large"}.get(int(p.get("class") or 0), ""),
            "sco": bool(row.get("sco")), "maker": p.get("manufacturer", ""),
        },
        "cost": {"hull": hull_cost, "modules": modules_cost, "total": total, "rebuy": rebuy, "unpriced": unpriced},
        "mass": {"unladen": round(mass, 2), "fuel": fuel, "cargo": cargo, "laden": round(mass + fuel + cargo + reserve, 2), "offset": round(mass_offset, 2)},
        "fuel": {"main": main_tank, "total": fuel, "reserve": reserve},
        "cargo": cargo,
        "passengers": passengers,
        "power": {"available": round(available, 3), "retracted": round(retracted, 3), "deployed": round(deployed, 3)},
        "jump": {k: round(v, 2) for k, v in jump.items()},
        "jump_boost": jboost,
        "shield": round(shield, 1),
        "armour": round(armour, 1),
        "speed": {"top": round(speed["top"], 1), "boost": round(speed["boost"], 1), "can_boost": speed["can_boost"]},
        "warnings": warnings,
        "comfort": comfort,
        "unknown": unknown,
    }


# ----------------------------------------------------------------------------- export
def loadout(symbol: str, modules: list[dict[str, Any]], name: str = "", st: dict[str, Any] | None = None) -> dict[str, Any]:
    st = st or stats(symbol, modules)
    mods = []
    for m in modules:
        item = str(m.get("item") or "").lower()
        if not item:
            continue
        v = effective(item, m.get("engineering"), symbol) or {}
        row: dict[str, Any] = {"Slot": m["slot"], "Item": item, "On": True, "Priority": 1, "Health": 1.0}
        if v.get("cost"):
            row["Value"] = int(v["cost"])
        if m.get("engineering"):
            row["Engineering"] = m["engineering"]
        mods.append(row)
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "event": "Loadout",
        "Ship": symbol,
        "ShipID": 0,
        "ShipName": name,
        "ShipIdent": "",
        "HullValue": st.get("cost", {}).get("hull", 0),
        "ModulesValue": st.get("cost", {}).get("modules", 0),
        "HullHealth": 1.0,
        "UnladenMass": st.get("mass", {}).get("unladen", 0),
        "CargoCapacity": int(st.get("cargo") or 0),
        "MaxJumpRange": st.get("jump", {}).get("unladen", 0),
        "FuelCapacity": {"Main": st.get("fuel", {}).get("main", 0), "Reserve": st.get("fuel", {}).get("reserve", 0)},
        "Rebuy": st.get("cost", {}).get("rebuy", 0),
        "Modules": mods,
    }


def export(symbol: str, modules: list[dict[str, Any]], name: str = "", st: dict[str, Any] | None = None) -> dict[str, Any]:
    from openelite.advisor.loadouts import coriolis_url, edsy_url

    lo = loadout(symbol, modules, name, st)
    return {
        "loadout": lo,
        "slef": [{"header": {"appName": "OpenEliteDangerous", "appVersion": __version__}, "data": lo}],
        "coriolis_url": coriolis_url(lo),
        "edsy_url": edsy_url(lo),
    }


# ----------------------------------------------------------------------------- start points
def hulls(state: CommanderState) -> list[dict[str, Any]]:
    owned: dict[str, int] = {}
    for s in state.ships.values():
        owned[s.ship_type] = owned.get(s.ship_type, 0) + 1
    here = state.location.market_id if state.location.docked else 0
    yard = state.shipyard_here.get("ships") or {} if here and state.shipyard_here.get("market_id") == here else {}
    out = []
    for sym, row in hull_rows().items():
        h = hull(sym) or {}
        p = h.get("properties") or {}
        out.append({
            "symbol": sym, "name": row.get("name") or ship_name(sym), "maker": row.get("maker", ""), "size": row.get("size", ""),
            "cost": int(p.get("hullCost") or row.get("hull_cost") or 0), "owned": owned.get(sym, 0), "sco": bool(row.get("sco")),
            "roles": row.get("roles") or [], "available": row.get("available", ""), "sold_here": yard.get(sym),
        })
    out.sort(key=lambda r: (r["cost"], r["name"]))
    return out


def start(state: CommanderState, *, ship_id: int | None = None, hull_symbol: str = "", build: dict[str, Any] | None = None, build_name: str = "") -> dict[str, Any]:
    """The opening fit for the builder, from one of the commander's ships, a stock hull or a saved build."""
    if ship_id is not None:
        ship = state.ships.get(int(ship_id))
        if not ship:
            raise ValueError("No ship with that id in this commander's fleet.")
        if not ship.modules:
            raise ValueError(f"{ship.name or ship_name(ship.ship_type)} has not been boarded since the journal began, so its modules are unknown. Board it once, or start from the stock hull.")
        symbol, mods = ship.ship_type, from_ship(ship)
        name = ship.name or ship_name(ship.ship_type, ship.ship_type_localised)
        source = {"kind": "ship", "ship_id": ship.ship_id, "label": name}
    elif build is not None:
        symbol, mods = build["Ship"], from_build(build)
        name = build_name or build.get("ShipName") or ship_name(build["Ship"])
        source = {"kind": "build", "label": name}
    else:
        symbol = (hull_symbol or "").lower()
        if not hull(symbol):
            raise ValueError(f"No slot data for {ship_name(symbol)} in coriolis-data yet.")
        mods = stock(symbol)
        name = f"Stock {ship_name(symbol)}"
        source = {"kind": "hull", "label": name}
    if not hull(symbol):
        raise ValueError(f"{ship_name(symbol)} is not in the coriolis-data files this app carries yet, so the builder cannot lay out its slots.")
    lay = layout(symbol)
    # Keep the journal's own slot names: a ship may number its slots differently from the guess.
    known = {s["slot"] for s in lay}
    for m in mods:
        if m["slot"] not in known:
            size = re.search(r"Size(\d+)", m["slot"])
            lay.append({"slot": m["slot"], "section": "internal" if m["slot"].startswith(("Slot", "Military")) else "weapon" if "Hardpoint" in m["slot"] and not m["slot"].startswith("Tiny") else "utility",
                        "size": int(size.group(1)) if size else 0, "label": m["slot"], "groups": None})
    calibration: dict[str, Any] = {"mass_offset": 0.0}
    if ship_id is not None:
        ship = state.ships[int(ship_id)]
        raw = stats(symbol, mods, state.credits)
        if ship.unladen_mass and not raw.get("unknown"):
            gap = round(float(ship.unladen_mass) - raw["mass"]["unladen"], 2)
            if abs(gap) >= 0.5:
                calibration = {"mass_offset": gap, "journal_mass": ship.unladen_mass, "journal_jump": ship.max_jump_range}
        calibration["journal_jump"] = ship.max_jump_range
        calibration["journal_rebuy"] = ship.rebuy
    st = stats(symbol, mods, state.credits, mass_offset=calibration["mass_offset"])
    return {"ship": symbol, "ship_display": ship_name(symbol), "name": name, "source": source, "layout": lay, "armour": armour_options(symbol),
            "modules": mods, "stats": st, "calibration": calibration, "export": export(symbol, mods, name, st)}


def where(state: CommanderState) -> dict[str, Any]:
    """For the module picker: modules the commander has in storage, and what the station they are docked
    at sells (Outfitting.json, or the companion API when the outfitting screen was not opened)."""
    stored: dict[str, list[dict[str, Any]]] = {}
    for m in state.stored_modules:
        # StoredModules names come as "$int_hyperdrive_size5_class5_name;".
        sym = m.name.lower().removeprefix("$").removesuffix("_name;")
        stored.setdefault(sym, []).append({
            "system": m.system, "in_transit": m.in_transit, "engineered": bool(m.engineer_modifications),
            "blueprint": m.engineer_modifications, "level": m.level, "hot": m.hot,
        })
    here = state.location.market_id if state.location.docked else 0
    out = state.outfitting_here if here and state.outfitting_here.get("market_id") == here else {}
    return {
        "station": out.get("station", "") if out else "", "source": out.get("source", "") if out else "",
        "read_at": out.get("at", "") if out else "", "sold_here": dict(out.get("items") or {}) if out else {},
        "stored": stored, "docked": bool(here),
    }
