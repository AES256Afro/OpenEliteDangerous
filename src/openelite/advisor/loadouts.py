"""Loadouts: hand a ship to Coriolis or EDSY, bring a build back, compare it slot by slot.

The exchange format is the journal `Loadout` event. Coriolis, EDSY and Inara all read it, and
SLEF (Ship Loadout Exchange Format) is that event wrapped in `[{"header": {...}, "data": {...}}]`.
The import links use the same encoding EDMC's Coriolis and EDSY plugins use: the Loadout JSON,
gzip, urlsafe base64, `=` written as `%3D`. Saved builds live in builds.json under the data folder.
"""

from __future__ import annotations

import base64
import gzip
import io
import json
import re
import time
from pathlib import Path
from typing import Any

from openelite import __version__
from openelite.advisor.activities import activity_rows, tiers
from openelite.config import atomic_write_text
from openelite.journal.state import CommanderState, Ship, ShipModule
from openelite.kb.modules import modules_db
from openelite.kb.names import ship_name

CORIOLIS_IMPORT = "https://coriolis.io/import?data="
EDSY_IMPORT = "https://edsy.org/#/I="
COSMETIC = re.compile(r"^(Decal|PaintJob|Bobble|VesselVoice|WeaponColour|EngineColour|ShipName|ShipID|ShipKit|StringLights|CockpitLights|ShipCockpit|CargoHatch|PlanetaryApproachSuite|DataLinkScanner|CodexScanner|DiscoveryScanner|Hologram)", re.I)
CORE_ORDER = ["Armour", "PowerPlant", "MainEngines", "FrameShiftDrive", "LifeSupport", "PowerDistributor", "Radar", "FuelTank"]
HARDPOINT_RANK = {"Huge": 0, "Large": 1, "Medium": 2, "Small": 3}

# coriolis-data carries no price for these (cost 0); the in-game shipyard prices are fixed.
KNOWN_PRICES = {"int_detailedsurfacescanner_tiny": 250_000}

HOW_TO_GET_A_BUILD = (
    "Paste a SLEF document or a journal Loadout event. Coriolis: open the build, Export, SLEF. "
    "EDSY: Export..., SLEF. Inara: your ship page, Export to SLEF. Or paste a Loadout line from your own journal."
)


# ----------------------------------------------------------------------------- export
def loadout_event(ship: Ship) -> dict[str, Any]:
    """The ship as a journal Loadout event, rebuilt from what the journal told us."""
    mods = []
    for m in ship.modules:
        if COSMETIC.match(m.slot):
            continue
        row: dict[str, Any] = {"Slot": m.slot, "Item": m.item, "On": m.on, "Priority": m.priority, "Health": m.health}
        if m.value:
            row["Value"] = m.value
        if m.ammo_in_clip is not None:
            row["AmmoInClip"] = m.ammo_in_clip
        if m.ammo_in_hopper is not None:
            row["AmmoInHopper"] = m.ammo_in_hopper
        if m.engineering:
            e = m.engineering
            eng: dict[str, Any] = {
                "Engineer": e.engineer, "EngineerID": e.engineer_id, "BlueprintName": e.blueprint_name,
                "BlueprintID": e.blueprint_id, "Level": e.level, "Quality": e.quality, "Modifiers": e.modifiers,
            }
            if e.experimental_effect:
                eng["ExperimentalEffect"] = e.experimental_effect
                eng["ExperimentalEffect_Localised"] = e.experimental_effect_localised or e.experimental_effect
            row["Engineering"] = eng
        mods.append(row)
    return {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "event": "Loadout",
        "Ship": ship.ship_type,
        "ShipID": ship.ship_id,
        "ShipName": ship.name,
        "ShipIdent": ship.ident,
        "HullValue": ship.hull_value,
        "ModulesValue": ship.modules_value,
        "HullHealth": ship.hull_health,
        "UnladenMass": ship.unladen_mass,
        "CargoCapacity": ship.cargo_capacity,
        "MaxJumpRange": ship.max_jump_range,
        "FuelCapacity": {"Main": ship.fuel_main, "Reserve": ship.fuel_reserve},
        "Rebuy": ship.rebuy,
        "Modules": mods,
    }


def slef(ship: Ship) -> list[dict[str, Any]]:
    return [{"header": {"appName": "OpenEliteDangerous", "appVersion": __version__}, "data": loadout_event(ship)}]


def encode_for_url(loadout: dict[str, Any]) -> str:
    raw = json.dumps(loadout, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="w", mtime=0) as f:
        f.write(raw)
    return base64.urlsafe_b64encode(out.getvalue()).decode().replace("=", "%3D")


def decode_from_url(encoded: str) -> dict[str, Any]:
    """The inverse of encode_for_url, for tests and for links pasted back in."""
    data = base64.urlsafe_b64decode(encoded.replace("%3D", "="))
    return json.loads(gzip.decompress(data).decode("utf-8"))


def coriolis_url(loadout: dict[str, Any]) -> str:
    return CORIOLIS_IMPORT + encode_for_url(loadout)


def edsy_url(loadout: dict[str, Any]) -> str:
    return EDSY_IMPORT + encode_for_url(loadout)


def export_ship(ship: Ship) -> dict[str, Any]:
    ev = loadout_event(ship)
    label = ship.name or ship_name(ship.ship_type, ship.ship_type_localised)
    safe = re.sub(r"[^A-Za-z0-9]+", "-", f"{label}-{ship.ident or ship.ship_id}").strip("-").lower()
    return {
        "ship_id": ship.ship_id,
        "label": label,
        "display_name": ship_name(ship.ship_type, ship.ship_type_localised),
        "known": bool(ship.modules),
        "modules": len(ev["Modules"]),
        "loadout": ev,
        "slef": [{"header": {"appName": "OpenEliteDangerous", "appVersion": __version__}, "data": ev}],
        "coriolis_url": coriolis_url(ev) if ship.modules else "",
        "edsy_url": edsy_url(ev) if ship.modules else "",
        "filename": f"{safe}.slef.json",
    }


# ----------------------------------------------------------------------------- import
def parse_build(text: str) -> dict[str, Any]:
    """A Loadout-shaped dict from SLEF, a journal Loadout event, or a Coriolis/EDSY import link.
    Raises ValueError with a sentence the page can show."""
    s = (text or "").strip().lstrip("﻿")
    if not s:
        raise ValueError("Nothing to read. " + HOW_TO_GET_A_BUILD)
    source = ""
    if s.startswith("http"):
        m = re.search(r"(?:data=|#/I=)([A-Za-z0-9_\-%=]+)", s)
        if not m:
            raise ValueError("That link carries no build. " + HOW_TO_GET_A_BUILD)
        try:
            data: Any = decode_from_url(m.group(1))
        except Exception as e:
            raise ValueError(f"The link's build data did not decode ({e}).") from e
        source = "Coriolis link" if "coriolis" in s else "EDSY link" if "edsy" in s else "link"
    else:
        try:
            data = json.loads(s)
        except json.JSONDecodeError as e:
            raise ValueError(f"Not JSON (line {e.lineno}, column {e.colno}). " + HOW_TO_GET_A_BUILD) from e
    if isinstance(data, list):
        if not data:
            raise ValueError("The SLEF document is empty.")
        first = data[0]
        if isinstance(first, dict) and "data" in first:
            source = source or str((first.get("header") or {}).get("appName") or "SLEF")
            data = first["data"]
        else:
            data = first
    if isinstance(data, dict) and "data" in data and "Modules" not in data:
        source = source or str((data.get("header") or {}).get("appName") or "SLEF")
        data = data["data"]
    if not isinstance(data, dict) or not isinstance(data.get("Modules"), list) or not data.get("Ship"):
        raise ValueError("That is JSON, but not a ship build (no Ship and Modules). " + HOW_TO_GET_A_BUILD)
    mods = []
    for m in data["Modules"]:
        if not isinstance(m, dict) or not m.get("Slot") or not m.get("Item"):
            continue
        if COSMETIC.match(str(m["Slot"])):
            continue
        eng = m.get("Engineering") if isinstance(m.get("Engineering"), dict) else None
        mods.append({
            "Slot": str(m["Slot"]),
            "Item": str(m["Item"]).lower(),
            "On": bool(m.get("On", True)),
            "Priority": int(m.get("Priority") or 0),
            "Engineering": {
                "BlueprintName": str(eng.get("BlueprintName") or ""),
                "Level": int(eng.get("Level") or 0),
                "Quality": float(eng.get("Quality") or 0.0),
                "ExperimentalEffect": str(eng.get("ExperimentalEffect") or ""),
                "Engineer": str(eng.get("Engineer") or ""),
                "Modifiers": [x for x in eng.get("Modifiers") or [] if isinstance(x, dict)],
            } if eng else None,
        })
    return {
        "Ship": str(data["Ship"]).lower(),
        "ShipName": str(data.get("ShipName") or ""),
        "ShipIdent": str(data.get("ShipIdent") or ""),
        "Modules": mods,
        "source": source or "journal Loadout",
    }


# ----------------------------------------------------------------------------- compare
def _slot_key(slot: str) -> tuple[int, int, str]:
    m = re.match(r"^(Huge|Large|Medium|Small)Hardpoint(\d+)", slot)
    if m:
        return (0, HARDPOINT_RANK[m.group(1)] * 10 + int(m.group(2)), slot)
    m = re.match(r"^TinyHardpoint(\d+)", slot)
    if m:
        return (1, int(m.group(1)), slot)
    if slot in CORE_ORDER:
        return (2, CORE_ORDER.index(slot), slot)
    m = re.match(r"^Military(\d+)", slot)
    if m:
        return (3, int(m.group(1)), slot)
    m = re.match(r"^Slot(\d+)_Size(\d)", slot)
    if m:
        return (4, int(m.group(1)), slot)
    return (5, 0, slot)


def slot_label(slot: str) -> str:
    out = re.sub(r"^(Small|Medium|Large|Huge)Hardpoint(\d+)", r"\1 hardpoint \2", slot)
    out = re.sub(r"^TinyHardpoint(\d+)", r"Utility \1", out)
    out = re.sub(r"^Slot(\d+)_Size(\d)", r"Optional \1 (size \2)", out)
    out = re.sub(r"^Military(\d+)", r"Military \1", out)
    out = out.replace("MainEngines", "Thrusters").replace("Radar", "Sensors")
    return re.sub(r"([a-z])([A-Z])", r"\1 \2", out)


def module_label(item: str, names: dict[str, str]) -> str:
    if item in names:
        return names[item]
    words = re.sub(r"^(int|hpt)_", "", item).replace("_", " ")
    return words.title()


def _eng_tuple(e: dict[str, Any] | None) -> tuple[str, int, str] | None:
    if not e or not e.get("BlueprintName"):
        return None
    return (e["BlueprintName"], int(e.get("Level") or 0), e.get("ExperimentalEffect") or "")


def _ship_eng(m: ShipModule | None) -> dict[str, Any] | None:
    if not m or not m.engineering or not m.engineering.blueprint_name:
        return None
    e = m.engineering
    return {"BlueprintName": e.blueprint_name, "Level": e.level, "Quality": e.quality, "ExperimentalEffect": e.experimental_effect, "Engineer": e.engineer}


def compare(build: dict[str, Any], ship: Ship | None, names: dict[str, str]) -> dict[str, Any]:
    """Slot by slot: what the build wants against what the ship carries."""
    db = modules_db()
    wanted = {m["Slot"]: m for m in build["Modules"]}
    have: dict[str, ShipModule] = {m.slot: m for m in (ship.modules if ship else []) if not COSMETIC.match(m.slot)}
    rows = []
    to_buy = []
    to_engineer = []
    same = 0
    for slot in sorted(set(wanted) | set(have), key=_slot_key):
        w = wanted.get(slot)
        h = have.get(slot)
        w_item = w["Item"] if w else ""
        h_item = h.item if h else ""
        if w and h:
            status = "same" if w_item == h_item else "different"
        elif w:
            status = "missing"
        else:
            status = "extra"
        w_eng = w["Engineering"] if w else None
        h_eng = _ship_eng(h)
        eng_status = "none"
        if w_eng and _eng_tuple(w_eng) == _eng_tuple(h_eng) and status == "same":
            eng_status = "same"
        elif w_eng and status in ("same", "different", "missing"):
            eng_status = "needs"
        elif h_eng and not w_eng and status == "same":
            eng_status = "spare"
        if status == "same" and eng_status in ("same", "none", "spare"):
            same += 1
        cost = (int((db.get(w_item) or {}).get("cost") or 0) or KNOWN_PRICES.get(w_item, 0)) if w_item else 0
        row = {
            "slot": slot,
            "slot_label": slot_label(slot),
            "wanted": w_item,
            "wanted_name": module_label(w_item, names) if w_item else "",
            "have": h_item,
            "have_name": module_label(h_item, names) if h_item else "",
            "status": status,
            "wanted_engineering": w_eng,
            "have_engineering": h_eng,
            "engineering_status": eng_status,
            "cost": cost,
        }
        rows.append(row)
        if status in ("missing", "different") and w_item:
            to_buy.append({"slot": slot, "item": w_item, "name": row["wanted_name"], "cost": cost})
        if eng_status == "needs" and w_eng:
            to_engineer.append({"slot": slot, "item": w_item, "name": row["wanted_name"], "blueprint": w_eng["BlueprintName"], "level": w_eng["Level"], "experimental": w_eng.get("ExperimentalEffect", "")})
    ship_type = (ship.ship_type or "").lower() if ship else ""
    return {
        "build_ship": build["Ship"],
        "build_ship_name": ship_name(build["Ship"]),
        "build_label": build.get("ShipName") or ship_name(build["Ship"]),
        "source": build.get("source", ""),
        "ship_id": ship.ship_id if ship else None,
        "ship_label": (ship.name or ship_name(ship.ship_type, ship.ship_type_localised)) if ship else "",
        "ship_type": ship_type,
        "hull_matches": bool(ship) and ship_type == build["Ship"],
        "loadout_known": bool(ship and ship.modules),
        "rows": rows,
        "same": same,
        "to_buy": to_buy,
        "cost_total": sum(b["cost"] for b in to_buy),
        "unpriced": [b["name"] for b in to_buy if not b["cost"]],
        "to_engineer": to_engineer,
    }


# ----------------------------------------------------------------------------- saved builds
class Builds:
    """Imported builds, kept in builds.json."""

    def __init__(self, path: Path):
        self.path = path
        self.entries: list[dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.entries = [e for e in data.get("entries", []) if isinstance(e, dict) and isinstance(e.get("build"), dict)]
        except (OSError, json.JSONDecodeError):
            self.entries = []

    def save(self) -> None:
        atomic_write_text(self.path, json.dumps({"entries": self.entries}, indent=2))

    def add(self, build: dict[str, Any], name: str = "", note: str = "") -> dict[str, Any]:
        entry = {
            "id": max((int(e.get("id", 0)) for e in self.entries), default=0) + 1,
            "name": name.strip() or build.get("ShipName") or ship_name(build["Ship"]),
            "ship": build["Ship"],
            "ship_display": ship_name(build["Ship"]),
            "source": build.get("source", ""),
            "modules": len(build["Modules"]),
            "engineered": sum(1 for m in build["Modules"] if m.get("Engineering")),
            "note": note.strip(),
            "added_at": time.time(),
            "build": build,
        }
        self.entries.append(entry)
        self.save()
        return entry

    def get(self, entry_id: int) -> dict[str, Any] | None:
        return next((e for e in self.entries if int(e.get("id", 0)) == int(entry_id)), None)

    def remove(self, entry_id: int) -> bool:
        before = len(self.entries)
        self.entries = [e for e in self.entries if int(e.get("id", 0)) != int(entry_id)]
        if len(self.entries) != before:
            self.save()
            return True
        return False


def build_meta(entry: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in entry.items() if k != "build"}


# ----------------------------------------------------------------------------- summary
def suggested_fits(state: CommanderState) -> list[dict[str, Any]]:
    """Every activity's ship tiers with what the commander can pay for right now."""
    out = []
    for act in activity_rows():
        rows = tiers(state, act)
        for r in rows:
            r["affordable_hull"] = state.credits >= r["hull_cost"] > 0
            r["affordable_build"] = bool(r["build"]) and state.credits >= r["build"][0]
        out.append({"key": act["key"], "title": act["title"], "group": act.get("group", ""), "tiers": rows})
    return out


def summary(state: CommanderState, builds: Builds) -> dict[str, Any]:
    ships = []
    for s in sorted(state.ships.values(), key=lambda s: (s.ship_id != state.current_ship_id, -(s.value or s.hull_value))):
        ships.append({
            "ship_id": s.ship_id,
            "label": s.name or ship_name(s.ship_type, s.ship_type_localised),
            "display_name": ship_name(s.ship_type, s.ship_type_localised),
            "ship_type": s.ship_type,
            "known": bool(s.modules),
            "is_current": s.ship_id == state.current_ship_id,
        })
    return {
        "credits": state.credits,
        "ships": ships,
        "builds": [build_meta(e) for e in builds.entries],
        "fits": suggested_fits(state),
        "how_to_get_a_build": HOW_TO_GET_A_BUILD,
    }
