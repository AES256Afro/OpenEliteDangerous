"""Loadouts: export to the builders, import SLEF and Loadout events, slot by slot comparison, saved builds."""

from __future__ import annotations

import json

import pytest

from openelite.advisor import loadouts as lo
from openelite.journal.state import Ship, ShipModule
from openelite.kb.loader import outfitting_names
from tests.test_state import make_state

SLEF = json.dumps([{
    "header": {"appName": "EDSY", "appVersion": 1},
    "data": {
        "event": "Loadout", "Ship": "Mandalay", "ShipName": "Target", "ShipIdent": "TG-01",
        "Modules": [
            {"Slot": "ShipCockpit", "Item": "Mandalay_Cockpit", "On": True, "Priority": 1},
            {"Slot": "PaintJob", "Item": "paintjob_mandalay_default", "On": True, "Priority": 1},
            {"Slot": "FrameShiftDrive", "Item": "Int_Hyperdrive_Overcharge_Size5_Class5", "On": True, "Priority": 0,
             "Engineering": {"Engineer": "Felicity Farseer", "BlueprintName": "FSD_LongRange", "Level": 5, "Quality": 1.0, "ExperimentalEffect": "special_fsd_heavy"}},
            {"Slot": "Slot01_Size5", "Item": "Int_FuelScoop_Size5_Class5", "On": True, "Priority": 0},
            {"Slot": "Slot02_Size4", "Item": "Int_DetailedSurfaceScanner_Tiny", "On": True, "Priority": 0},
            {"Slot": "Slot03_Size3", "Item": "Int_Repairer_Size3_Class5", "On": True, "Priority": 0},
        ],
    },
}])


def test_export_roundtrip():
    st = make_state()
    ship = st.ships[3]
    out = lo.export_ship(ship)
    assert out["known"] and out["label"] == "Wander" and out["filename"] == "wander-wa-01.slef.json"
    assert out["coriolis_url"].startswith("https://coriolis.io/import?data=")
    assert out["edsy_url"].startswith("https://edsy.org/#/I=")
    decoded = lo.decode_from_url(out["coriolis_url"].split("data=", 1)[1])
    assert decoded["event"] == "Loadout" and decoded["Ship"] == "mandalay"
    assert {m["Slot"] for m in decoded["Modules"]} == {m.slot for m in ship.modules}
    # SLEF wraps the same event.
    assert out["slef"][0]["header"]["appName"] == "OpenEliteDangerous"
    assert out["slef"][0]["data"]["Modules"] == decoded["Modules"]


def test_parse_accepts_slef_loadout_and_links():
    b = lo.parse_build(SLEF)
    assert b["Ship"] == "mandalay" and b["source"] == "EDSY" and b["ShipName"] == "Target"
    # Cosmetics are dropped, items are lower case, engineering is trimmed to what matters.
    # Cockpit, hatch and the built-in scanners are fixed per hull, so they never count as a slot to fill.
    assert [m["Slot"] for m in b["Modules"]] == ["FrameShiftDrive", "Slot01_Size5", "Slot02_Size4", "Slot03_Size3"]
    fsd = b["Modules"][0]
    assert fsd["Item"] == "int_hyperdrive_overcharge_size5_class5"
    assert fsd["Engineering"] == {"BlueprintName": "FSD_LongRange", "Level": 5, "Quality": 1.0, "ExperimentalEffect": "special_fsd_heavy", "Engineer": "Felicity Farseer", "Modifiers": []}
    # A bare Loadout event works.
    ev = json.loads(SLEF)[0]["data"]
    assert lo.parse_build(json.dumps(ev))["source"] == "journal Loadout"
    # A link from either builder works.
    url = lo.edsy_url(ev)
    assert lo.parse_build(url)["source"] == "EDSY link"
    assert lo.parse_build(lo.coriolis_url(ev))["source"] == "Coriolis link"


@pytest.mark.parametrize("text,needle", [
    ("", "Nothing to read"),
    ("not json", "Not JSON"),
    ('{"a": 1}', "not a ship build"),
    ("[]", "empty"),
    ("https://coriolis.io/", "carries no build"),
])
def test_parse_rejects_with_a_sentence(text, needle):
    with pytest.raises(ValueError, match=needle):
        lo.parse_build(text)


def test_compare_lists_buys_and_blueprints():
    st = make_state()
    b = lo.parse_build(SLEF)
    r = lo.compare(b, st.ships[3], outfitting_names())
    assert r["hull_matches"] and r["loadout_known"] and r["ship_label"] == "Wander"
    by = {x["slot"]: x for x in r["rows"]}
    # Wander has the SCO FSD unengineered: same module, blueprint to roll.
    assert by["FrameShiftDrive"]["status"] == "same" and by["FrameShiftDrive"]["engineering_status"] == "needs"
    assert by["Slot01_Size5"]["status"] == "same" and by["Slot01_Size5"]["engineering_status"] == "none"
    assert by["Slot02_Size4"]["status"] == "missing" and by["Slot02_Size4"]["wanted_name"]
    assert by["Slot03_Size3"]["status"] == "missing"
    assert [x["slot"] for x in r["to_buy"]] == ["Slot02_Size4", "Slot03_Size3"]
    assert r["cost_total"] > 0 and r["unpriced"] == []
    assert r["to_engineer"] == [{"slot": "FrameShiftDrive", "item": "int_hyperdrive_overcharge_size5_class5", "name": by["FrameShiftDrive"]["wanted_name"], "blueprint": "FSD_LongRange", "level": 5, "experimental": "special_fsd_heavy"}]
    # Hardpoints come first, then utilities, core, military, optionals.
    order = [x["slot"] for x in r["rows"]]
    assert order.index("FrameShiftDrive") < order.index("Slot01_Size5")


def test_compare_without_a_ship_or_with_another_hull():
    b = lo.parse_build(SLEF)
    r = lo.compare(b, None, outfitting_names())
    assert r["ship_id"] is None and not r["hull_matches"]
    assert all(x["status"] == "missing" for x in r["rows"])
    other = Ship(ship_id=9, ship_type="krait_mkii", name="Other", modules=[ShipModule(slot="FrameShiftDrive", item="int_hyperdrive_size5_class5")])
    r2 = lo.compare(b, other, outfitting_names())
    assert not r2["hull_matches"] and r2["ship_type"] == "krait_mkii"
    assert next(x for x in r2["rows"] if x["slot"] == "FrameShiftDrive")["status"] == "different"


def test_builds_store(tmp_path):
    store = lo.Builds(tmp_path / "builds.json")
    e = store.add(lo.parse_build(SLEF), name="Explorer target", note="from EDSY")
    assert e["id"] == 1 and e["ship"] == "mandalay" and e["modules"] == 4 and e["engineered"] == 1
    again = lo.Builds(tmp_path / "builds.json")
    assert [x["name"] for x in again.entries] == ["Explorer target"]
    assert again.get(1)["build"]["Ship"] == "mandalay"
    assert again.remove(1) and not again.remove(1)
    assert lo.Builds(tmp_path / "builds.json").entries == []


def test_summary_prices_tiers_against_credits(tmp_path):
    st = make_state()
    s = lo.summary(st, lo.Builds(tmp_path / "builds.json"))
    assert s["credits"] == st.credits
    assert s["ships"][0]["is_current"] and s["ships"][0]["label"] == "Wander"
    fits = {f["key"]: f for f in s["fits"]}
    assert "exobiology" in fits and "combat" in fits
    for t in fits["combat"]["tiers"]:
        assert t["affordable_hull"] == (st.credits >= t["hull_cost"])
