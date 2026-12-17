"""Ship module and hull database from the vendored EDCD coriolis-data files (kb/vendor/coriolis).

Used to put a journal item symbol (``int_hyperdrive_size5_class5``) into a coriolis module group
(``fsd``) so blueprints, engineers and picks can be looked up, and later by the loadout builder.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

from openelite.kb.loader import kb_dir

# Group code -> the module name kb/engineers.yaml uses, so an engineer's grade can be found.
ENGINEER_MODULE: dict[str, str] = {
    "am": "Auto Field-Maintenance Unit",
    "bh": "Armour",
    "bl": "Beam Laser",
    "ul": "Burst Laser",
    "c": "Cannon",
    "ch": "Chaff Launcher",
    "cc": "Collector Limpet Controller",
    "ss": "Detailed Surface Scanner",
    "ec": "Electronic Countermeasure",
    "fi": "FSD Interdictor",
    "fc": "Fragment Cannon",
    "fsd": "Frame Shift Drive",
    "ws": "Frame Shift Wake Scanner",
    "fs": "Fuel Scoop",
    "fx": "Fuel Transfer Limpet Controller",
    "hb": "Hatch Breaker Limpet Controller",
    "hs": "Heat Sink Launcher",
    "hr": "Hull Reinforcement Package",
    "ls": "Life Support",
    "cs": "Manifest Scanner",
    "nl": "Mine Launcher",
    "mr": "Missile Rack",
    "amr": "Missile Rack",
    "mc": "Multi-cannon",
    "advmc": "Multi-cannon",
    "pa": "Plasma Accelerator",
    "po": "Point Defence",
    "pd": "Power Distributor",
    "pp": "Power Plant",
    "pc": "Prospector Limpet Controller",
    "pl": "Pulse Laser",
    "rg": "Rail Gun",
    "rf": "Refinery",
    "s": "Sensors",
    "sb": "Shield Booster",
    "scb": "Shield Cell Bank",
    "sg": "Shield Generator",
    "bsg": "Shield Generator",
    "psg": "Shield Generator",
    "t": "Thrusters",
    "tp": "Torpedo Pylon",
}

LABEL_FIXES = {
    "psg": "Prismatic Shield Generator",
    "pv": "Planetary Vehicle Hangar",
    "ews": "Experimental Weapon Stabiliser",
    "mc": "Multi-cannon",
    "advmc": "Advanced Multi-cannon",
    "axmc": "AX Multi-cannon",
    "axmce": "Enhanced AX Multi-cannon",
    "axmr": "AX Missile Rack",
    "axmre": "Enhanced AX Missile Rack",
    "fsd": "Frame Shift Drive",
    "fi": "Frame Shift Drive Interdictor",
    "cs": "Manifest Scanner",
    "ss": "Detailed Surface Scanner",
    "ws": "Frame Shift Wake Scanner",
    "am": "Auto Field-Maintenance Unit",
    "pas": "Planetary Approach Suite",
    "kw": "Kill Warrant Scanner (removed in 4.5)",
    "cc": "Collector Limpet Controller",
    "pc": "Prospector Limpet Controller",
    "fx": "Fuel Transfer Limpet Controller",
    "rpl": "Repair Limpet Controller",
    "mlc": "Multi Limpet Controller",
}

# Journal symbol prefixes for modules the vendored data does not list (new Mk II items and the like).
PREFIX_GROUPS: list[tuple[str, str]] = [
    ("hpt_multicannon", "mc"), ("hpt_beamlaser", "bl"), ("hpt_pulselaserburst", "ul"), ("hpt_pulselaser", "pl"),
    ("hpt_cannon", "c"), ("hpt_slugshot", "fc"), ("hpt_railgun", "rg"), ("hpt_plasmaaccelerator", "pa"),
    ("hpt_dumbfiremissilerack", "mr"), ("hpt_basicmissilerack", "mr"), ("hpt_minelauncher", "nl"),
    ("hpt_advancedtorppylon", "tp"), ("hpt_shieldbooster", "sb"), ("hpt_heatsinklauncher", "hs"),
    ("hpt_chafflauncher", "ch"), ("hpt_plasmapointdefence", "po"), ("hpt_electroniccountermeasure", "ec"),
    ("hpt_cloudscanner", "ws"), ("hpt_cargoscanner", "cs"), ("hpt_crimescanner", "kw"),
    ("int_hyperdrive", "fsd"), ("int_engine", "t"), ("int_powerplant", "pp"), ("int_powerdistributor", "pd"),
    ("int_lifesupport", "ls"), ("int_sensors", "s"), ("int_shieldgenerator", "sg"), ("int_hullreinforcement", "hr"),
    ("int_fuelscoop", "fs"), ("int_refinery", "rf"), ("int_repairer", "am"), ("int_shieldcellbank", "scb"),
    ("int_fsdinterdictor", "fi"), ("int_detailedsurfacescanner", "ss"), ("int_dronecontrol_collection", "cc"),
    ("int_dronecontrol_prospector", "pc"), ("int_dronecontrol_fueltransfer", "fx"),
    ("int_dronecontrol_resourcesiphon", "hb"), ("int_dronecontrol_repair", "rpl"), ("int_cargorack", "cr"),
    ("int_dockingcomputer", "dc"), ("int_supercruiseassist", "sfn"), ("int_fueltank", "ft"),
    ("int_modulereinforcement", "mrp"), ("int_guardianfsdbooster", "gfsb"), ("int_planetapproachsuite", "pas"),
    ("int_buggybay", "pv"), ("int_fighterbay", "fh"), ("int_passengercabin", "pce"),
]


def _vendor_dir() -> Path:
    return kb_dir() / "vendor" / "coriolis"


def _title(stem: str) -> str:
    words = stem.replace("_", " ").split()
    return " ".join(w.upper() if w in {"ax", "fsd"} else w.capitalize() for w in words)


@lru_cache(maxsize=1)
def _load() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    by_symbol: dict[str, dict[str, Any]] = {}
    groups: dict[str, dict[str, Any]] = {}
    for kind in ("standard", "internal", "hardpoints"):
        folder = _vendor_dir() / "modules" / kind
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            for grp, items in data.items():
                label = LABEL_FIXES.get(grp) or _title(path.stem)
                g = groups.setdefault(grp, {"grp": grp, "label": label, "kind": kind, "count": 0})
                for it in items if isinstance(items, list) else []:
                    sym = str(it.get("symbol", "")).lower()
                    if not sym or str(it.get("rating") or "") == "Z":
                        continue
                    # coriolis-data repeats some symbols as unpriced "PreEng" or "V1" variants; keep the shop entry.
                    prev = by_symbol.get(sym)
                    if prev and prev.get("cost") and not it.get("cost"):
                        continue
                    by_symbol[sym] = {
                        "id": str(it.get("id", "")),
                        "raw": it,
                        "symbol": sym,
                        "grp": grp,
                        "kind": kind,
                        "class": it.get("class"),
                        "rating": it.get("rating"),
                        "mount": it.get("mount"),
                        "missile": it.get("missile"),
                        "cost": it.get("cost"),
                        "mass": it.get("mass"),
                        "power": it.get("power"),
                        "ed_id": it.get("edID"),
                    }
                    g["count"] += 1
    # Bulkheads live on the hulls in coriolis-data, not in the module files, but they take blueprints.
    groups.setdefault("bh", {"grp": "bh", "label": "Armour", "kind": "standard", "count": 0})
    return by_symbol, groups


def modules_db() -> dict[str, dict[str, Any]]:
    """journal symbol (lower case) -> module facts."""
    return _load()[0]


def groups() -> dict[str, dict[str, Any]]:
    """group code -> {grp, label, kind, count}."""
    return _load()[1]


def group_label(grp: str) -> str:
    g = groups().get(grp)
    return g["label"] if g else LABEL_FIXES.get(grp, grp)


def group_for(item: str) -> str | None:
    """Coriolis group for a journal item symbol, or None for hull-only items and unknowns."""
    sym = (item or "").lower()
    if not sym:
        return None
    hit = modules_db().get(sym)
    if hit:
        return hit["grp"]
    if "_armour_" in sym:
        return "bh"
    for prefix, grp in PREFIX_GROUPS:
        if sym.startswith(prefix):
            return grp
    return None


def engineer_module_name(item: str, grp: str | None) -> str | None:
    """The kb/engineers.yaml module name that covers this item."""
    if not grp:
        return None
    if grp in ("mr", "amr") and "basicmissilerack" in (item or "").lower():
        return "Seeker Missile Rack"
    return ENGINEER_MODULE.get(grp)


_SIZE_RE = re.compile(r"size(\d+)_class(\d+)")


def size_class(item: str) -> tuple[int | None, str | None]:
    """(size, rating) read from a journal symbol, e.g. int_hyperdrive_size5_class5 -> (5, 'A')."""
    m = _SIZE_RE.search((item or "").lower())
    if not m:
        return None, None
    rating = "EDCBA"[int(m.group(2)) - 1] if 1 <= int(m.group(2)) <= 5 else None
    return int(m.group(1)), rating


@lru_cache(maxsize=1)
def ships_db() -> dict[str, dict[str, Any]]:
    """coriolis ship key -> {properties, slots, defaults, retailCost, bulkheads}."""
    out: dict[str, dict[str, Any]] = {}
    folder = _vendor_dir() / "ships"
    if not folder.is_dir():
        return out
    for path in sorted(folder.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for key, ship in data.items():
            out[key] = ship
    return out
