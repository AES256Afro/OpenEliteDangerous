"""Loadout builder: slot layout, stock fits, stats against journal figures, warnings, export."""

from __future__ import annotations

from openelite.advisor import builder as b
from openelite.advisor.loadouts import decode_from_url
from openelite.journal.state import CommanderState, Engineering, Ship, ShipModule

# A Caspian Explorer fit (generic game data, no commander details). The journal reported
# UnladenMass 1402.6 t and MaxJumpRange 54.016 ly for exactly this fit.
FSD_MODS = [
    {"Label": "FSDOptimalMass", "Value": 5837.5, "OriginalValue": 4670.0, "LessIsGood": 0},
    {"Label": "Mass", "Value": 184.0, "OriginalValue": 160.0, "LessIsGood": 1},
    {"Label": "PowerDraw", "Value": 1.113, "OriginalValue": 1.05, "LessIsGood": 1},
]
CASPIAN = [
    ("LargeHardpoint1", "hpt_railgun_fixed_medium"), ("MediumHardpoint1", "hpt_slugshot_turret_medium"),
    ("MediumHardpoint3", "hpt_slugshot_turret_medium"), ("MediumHardpoint4", "hpt_slugshot_turret_medium"),
    ("MediumHardpoint5", "hpt_railgun_fixed_medium"), ("MediumHardpoint6", "hpt_railgun_fixed_medium"),
    ("TinyHardpoint1", "hpt_heatsinklauncher_turret_tiny"), ("TinyHardpoint2", "hpt_plasmapointdefence_turret_tiny"),
    ("TinyHardpoint3", "hpt_plasmapointdefence_turret_tiny"), ("TinyHardpoint4", "hpt_plasmapointdefence_turret_tiny"),
    ("TinyHardpoint5", "hpt_plasmapointdefence_turret_tiny"), ("Armour", "explorer_nx_armour_grade1"),
    ("PowerPlant", "int_powerplant_size8_class5"), ("MainEngines", "int_engine_size7_class5_gravityoptimised_mkii"),
    ("FrameShiftDrive", "int_hyperdrive_overcharge_size8_class5_overchargebooster_mkii"), ("LifeSupport", "int_lifesupport_size5_class2"),
    ("PowerDistributor", "int_powerdistributor_size7_class5"), ("Radar", "int_sensors_size8_class2"), ("FuelTank", "int_fueltank_size7_class3"),
    ("Slot01_Size7", "int_fuelscoop_size7_class5"), ("Slot02_Size6", "int_fueltank_size6_class3"), ("Slot03_Size6", "int_cargorack_size6_class1"),
    ("Slot04_Size5", "int_cargorack_size5_class1"), ("Slot05_Size5", "int_shieldgenerator_size5_class2"),
    ("Slot06_Size5", "int_dronecontrol_collection_size1_class5"), ("Slot07_Size5", "int_fighterbay_size5_class1"),
    ("Slot08_Size4", "int_multidronecontrol_rescue_size3_class2"), ("Slot09_Size4", "int_cargorack_size3_class1"),
    ("Slot10_Size3", "int_repairer_size3_class2"), ("Slot11_Size2", "int_dronecontrol_unkvesselresearch"),
    ("Slot12_Size1", "int_detailedsurfacescanner_tiny"), ("Slot13_Size1", "int_supercruiseassist"), ("Slot14_Size1", "int_dockingcomputer_advanced"),
    ("PlanetaryApproachSuite", "int_planetapproachsuite_advanced"),
]


def caspian_modules() -> list[dict]:
    out = []
    for slot, item in CASPIAN:
        row = {"slot": slot, "item": item}
        if slot == "FrameShiftDrive":
            row["engineering"] = {"BlueprintName": "FSD_LongRange", "Level": 5, "Quality": 1.0, "Modifiers": FSD_MODS}
        out.append(row)
    return out


def test_layout_names_match_the_journal():
    lay = {s["slot"]: s for s in b.layout("explorer_nx")}
    for slot, _ in CASPIAN:
        assert slot in lay, slot
    assert lay["Slot01_Size7"]["size"] == 7 and lay["Slot14_Size1"]["size"] == 1
    assert lay["FrameShiftDrive"]["groups"] == ["fsd"] and lay["FrameShiftDrive"]["size"] == 8
    assert lay["PlanetaryApproachSuite"]["section"] == "pas"
    assert lay["TinyHardpoint1"]["section"] == "utility" and lay["LargeHardpoint1"]["section"] == "weapon"
    conda = {s["slot"]: s for s in b.layout("anaconda")}
    assert conda["Military01"]["restricted"] == "military" and "hr" in conda["Military01"]["groups"] and "fs" not in conda["Military01"]["groups"]
    assert conda["HugeHardpoint1"]["size"] == 4
    assert b.layout("mediumsmuggler01") == []  # no coriolis-data file yet


# An Anaconda Mk II fit (generic game data). The journal reported UnladenMass 2145.8 t, MaxJumpRange
# 27.397 ly and CargoCapacity 96 for exactly this fit, with no engineering.
CONDA2 = [
    ("HugeHardpoint1", "hpt_multicannon_gimbal_huge"), ("LargeHardpoint1", "hpt_pulselaser_gimbal_large"),
    ("LargeHardpoint2", "hpt_pulselaser_gimbal_large"), ("LargeHardpoint3", "hpt_multicannon_gimbal_large"),
    ("LargeHardpoint4", "hpt_pulselaser_gimbal_large"), ("SmallHardpoint1", "hpt_multicannon_gimbal_small"),
    ("SmallHardpoint2", "hpt_pulselaser_gimbal_small"), ("TinyHardpoint1", "hpt_shieldbooster_size0_class5"),
    ("TinyHardpoint2", "hpt_shieldbooster_size0_class5"), ("TinyHardpoint3", "hpt_plasmapointdefence_turret_tiny"),
    ("TinyHardpoint4", "hpt_shieldbooster_size0_class5"), ("TinyHardpoint5", "hpt_shieldbooster_size0_class5"),
    ("TinyHardpoint6", "hpt_shieldbooster_size0_class5"), ("TinyHardpoint7", "hpt_shieldbooster_size0_class5"),
    ("TinyHardpoint8", "hpt_heatsinklauncher_turret_tiny"), ("Armour", "anacondamkii_armour_grade3"),
    ("PowerPlant", "int_powerplant_size8_class5"), ("MainEngines", "int_engine_size7_class5"),
    ("FrameShiftDrive", "int_hyperdrive_overcharge_size8_class5"), ("LifeSupport", "int_lifesupport_size5_class5"),
    ("PowerDistributor", "int_powerdistributor_size8_class5"), ("Radar", "int_sensors_size8_class5"), ("FuelTank", "int_fueltank_size6_class3"),
    ("Slot01_Size8", "int_shieldgenerator_size8_class3_fast"), ("Slot02_Size7", "int_fuelscoop_size7_class5"),
    ("Slot03_Size7", "int_multidronecontrol_universal_size7_class5"), ("Slot04_Size5", "int_fighterbay_size5_class1"),
    ("Slot05_Size5", "int_hullreinforcement_size5_class2"), ("Slot06_Size5", "int_hullreinforcement_size5_class2"),
    ("Slot07_Size4", "int_hullreinforcement_size4_class2"), ("Slot08_Size4", "int_mkiilargebuggybay_size4_class3"),
    ("Slot09_Size3", "int_hullreinforcement_size3_class2"), ("Slot10_Size2", "int_detailedsurfacescanner_tiny"),
    ("Slot11_Size1", "int_dockingcomputer_advanced"), ("Cargo01", "int_largecargorack_size6_class1"),
    ("Military01", "int_hullreinforcement_size5_class2"), ("Military02", "int_hullreinforcement_size5_class2"),
    ("PlanetaryApproachSuite", "int_planetapproachsuite_advanced"),
]


def test_anaconda_mk_ii_matches_the_journal():
    mods = [{"slot": s, "item": i} for s, i in CONDA2]
    lay = {s["slot"]: s for s in b.layout("anacondamkii")}
    assert set(lay) == {s for s, _ in CONDA2}
    assert lay["Cargo01"]["restricted"] == "cargo" and lay["Cargo01"]["groups"] == ["cr", "crl", "ft"]
    st = b.stats("anacondamkii", mods)
    assert st["unknown"] == [] and st["warnings"] == []
    assert abs(st["mass"]["unladen"] - 2145.8) < 0.05 and abs(st["jump"]["unladen"] - 27.397) < 0.01 and st["cargo"] == 96
    # Mining Volley Repeaters fit only the last two large hardpoints.
    assert [s for s, v in lay.items() if v.get("mvr")] == ["LargeHardpoint3", "LargeHardpoint4"]
    bad = b.stats("anacondamkii", [{"slot": "LargeHardpoint1", "item": "hpt_miningtoolv2_fixed_large"}])
    assert any("cannot go in Large hardpoint 1" in w["text"] for w in bad["warnings"])


def test_restricted_slots_and_hull_only_modules():
    assert {s["slot"] for s in b.layout("panthermkii")} >= {"Cargo01", "Cargo02"}
    assert {s["slot"] for s in b.layout("mediumtransport01")} >= {"Passenger01", "Passenger02", "Passenger03"}
    assert {s["slot"] for s in b.layout("lakonminer")} >= {"LimpetController01", "FighterBay01", "LargeMiningHardpoint1", "MediumHardpoint3", "SmallHardpoint2"}
    assert b.armour_options("explorer_nx")[0]["symbol"] == "explorer_nx_armour_grade1_default"
    assert b.effective("explorer_nx_armour_grade1", None)["mass"] == 15
    cat = {m["symbol"]: m["ships"] for m in b.catalog()["modules"]}
    assert cat["hpt_miningtoolv2_fixed_large"] == ["lakonminer", "anacondamkii"]
    assert cat["int_mkii_passengercabin_size6_class1"] == ["mediumtransport01"] and cat["int_fuelscoop_size7_class5"] == []


def test_stock_fit_puts_modules_in_the_right_kind_of_slot():
    fit = b.stock("python")
    slots = {m["slot"]: m["item"] for m in fit}
    assert slots["Armour"] == "python_armour_grade1"
    assert all(k in slots for k, _, _ in b.CORE)
    assert slots["FrameShiftDrive"] == "int_hyperdrive_size5_class1"
    for slot, item in slots.items():
        if "Hardpoint" in slot:
            assert item.startswith("hpt_"), (slot, item)
        elif slot.startswith("Slot"):
            assert item.startswith("int_"), (slot, item)
    st = b.stats("python", fit)
    assert st["known"] and not [w for w in st["warnings"] if w["tone"] == "bad"]
    assert 5 < st["jump"]["unladen"] < 15 and st["cost"]["hull"] > 50_000_000


def test_stats_match_the_journal_with_engineering_and_calibration():
    mods = caspian_modules()
    raw = b.stats("explorer_nx", mods)
    assert raw["unknown"] == []
    assert abs(raw["mass"]["unladen"] - 1402.6) < 0.05
    st = raw
    assert abs(st["jump"]["unladen"] - 54.016) < 0.05
    assert st["jump"]["laden"] < st["jump"]["unladen"] and st["jump"]["full_tank"] > 1000
    assert st["cargo"] == 104 and st["fuel"]["total"] == 192 and st["fuel"]["main"] == 128
    assert st["power"]["available"] == 36 and 0 < st["power"]["retracted"] < st["power"]["deployed"] < 36
    assert st["shield"] > 0 and st["armour"] >= 345 and st["speed"]["can_boost"]
    assert all(c["have"] for c in st["comfort"])
    # The engineered FSD is what gets the range: without its modifiers the same fit jumps shorter.
    plain = [dict(m, engineering=None) for m in mods]
    assert b.stats("explorer_nx", plain, mass_offset=st["mass"]["offset"])["jump"]["unladen"] < 45


def test_effective_applies_modifiers_by_ratio():
    v = b.effective("int_hyperdrive_overcharge_size8_class5_overchargebooster_mkii", {"Modifiers": FSD_MODS})
    assert v["optmass"] == 5837.5 and v["mass"] == 184 and abs(v["power"] - 1.113) < 1e-9
    hrp = b.effective("int_hullreinforcement_size5_class2", {"Modifiers": [{"Label": "DefenceModifierHealthMultiplier", "Value": 12.0, "OriginalValue": 0}]})
    assert abs(hrp["hullboost"] - 0.12) < 1e-9
    assert b.effective("python_armour_grade3", None, "python")["hullboost"] == 2.5
    assert b.effective("no_such_module", None) is None


def test_warnings():
    fit = [m for m in b.stock("python") if m["slot"] != "LifeSupport"]
    fit = [m for m in fit if m["slot"] != "PowerPlant"] + [{"slot": "PowerPlant", "item": "int_powerplant_size2_class1"}]
    fit += [{"slot": "Slot05_Size5", "item": "int_shieldgenerator_size5_class1"}]  # a second shield generator
    fit += [{"slot": "Slot09_Size2", "item": "int_fuelscoop_size5_class5"}]  # too big for the slot
    st = b.stats("python", fit, credits=1000)
    text = " ".join(w["text"] for w in st["warnings"])
    assert "No life support fitted" in text
    assert "over the plant" in text
    assert "Two shield generators" in text
    assert "too big" in text
    assert "rebuy" in text
    conda = b.stats("anaconda", [{"slot": "Military01", "item": "int_fuelscoop_size5_class5"}])
    assert any("cannot go in Military slot 1" in w["text"] for w in conda["warnings"])
    unknown = b.stats("mediumsmuggler01", [])
    assert not unknown["known"] and "coriolis-data" in unknown["warnings"][0]["text"]


def test_comfort_add_suggestion_and_export_roundtrip():
    fit = b.stock("python")
    st = b.stats("python", fit)
    sca = next(c for c in st["comfort"] if c["key"] == "sca")
    assert not sca["have"] and sca["add"]["item"] == "int_supercruiseassist" and sca["add"]["slot"].startswith("Slot")
    fit.append({"slot": sca["add"]["slot"], "item": sca["add"]["item"]})
    assert next(c for c in b.stats("python", fit)["comfort"] if c["key"] == "sca")["have"]
    ex = b.export("python", fit, "Test build")
    lo = decode_from_url(ex["coriolis_url"].split("data=")[1])
    assert lo["Ship"] == "python" and lo["ShipName"] == "Test build" and len(lo["Modules"]) == len(fit)
    assert ex["slef"][0]["data"]["MaxJumpRange"] > 0 and ex["edsy_url"].startswith("https://edsy.org/#/I=")


def test_start_from_own_ship_calibrates():
    st = CommanderState()
    st.credits = 1_000_000_000
    mods = []
    for slot, item in CASPIAN:
        eng = Engineering(blueprint_name="FSD_LongRange", level=5, quality=1.0, modifiers=FSD_MODS) if slot == "FrameShiftDrive" else None
        mods.append(ShipModule(slot=slot, item=item, engineering=eng))
    mods.append(ShipModule(slot="PaintJob", item="paintjob_explorer_nx_02_07"))
    mods.append(ShipModule(slot="Hologram", item="explorer_nx_holograma_01"))
    st.ships = {7: Ship(ship_id=7, ship_type="explorer_nx", name="Test", modules=mods, unladen_mass=1392.6, max_jump_range=54.016, rebuy=245312)}
    out = b.start(st, ship_id=7)
    # A journal mass that differs from the tables is taken as the truth.
    assert out["calibration"]["mass_offset"] == -10.0 and out["calibration"]["journal_rebuy"] == 245312
    assert abs(out["stats"]["mass"]["unladen"] - 1392.6) < 0.05 and out["stats"]["jump"]["unladen"] > 54.016
    assert not any(m["slot"] in ("PaintJob", "Hologram") for m in out["modules"])
    fsd = next(m for m in out["modules"] if m["slot"] == "FrameShiftDrive")
    assert fsd["engineering"]["BlueprintName"] == "FSD_LongRange" and fsd["engineering"]["Modifiers"] == FSD_MODS
    stock = b.start(st, hull_symbol="mandalay")
    assert stock["source"]["kind"] == "hull" and stock["calibration"]["mass_offset"] == 0


def test_catalog():
    cat = b.catalog()
    syms = {m["symbol"] for m in cat["modules"]}
    assert not any(s.startswith(("int_missing", "hpt_missing")) for s in syms)
    fsd = next(m for m in cat["modules"] if m["symbol"] == "int_hyperdrive_overcharge_size5_class5")
    assert fsd["section"] == "core" and fsd["cost"] > 0 and fsd["stats"]["optmass"] == 1175
    assert next(m for m in cat["modules"] if m["symbol"] == "hpt_shieldbooster_size0_class5")["section"] == "utility"


def test_kb_flow_mappings_are_not_cut_at_commas():
    """An unquoted comma inside `{what: a, b}` makes YAML drop everything after it into stray keys."""
    from pathlib import Path

    import yaml

    stray = []

    def walk(x, path, name):
        if isinstance(x, dict):
            stray.extend((name, path, k) for k, v in x.items() if v is None and isinstance(k, str) and (" " in k or k[:1].isupper()))
            for k, v in x.items():
                walk(v, f"{path}.{k}", name)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}[{i}]", name)

    for f in sorted((Path(__file__).resolve().parents[1] / "kb").glob("*.yaml")):
        walk(yaml.safe_load(f.read_text(encoding="utf-8")), "", f.name)
    assert stray == []


def test_weapon_names_are_ship_weapons():
    from openelite.kb.loader import outfitting_names

    assert outfitting_names()["hpt_railgun_fixed_medium"] == "Rail Gun 2B (fixed)"
