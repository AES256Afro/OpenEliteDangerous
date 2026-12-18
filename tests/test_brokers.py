"""Technology brokers and the material finder (no network)."""

from __future__ import annotations

import csv
import json

import httpx

from openelite.advisor import finders as fd
from openelite.advisor.brokers import brokers_view
from openelite.journal.state import CommanderState
from openelite.kb.loader import kb_dir, load, materials_by_symbol
from openelite.sources.http import Cache

UNTRACKED = {"Caustic Shard", "Corrosive Mechanisms", "Massive Energy Surge Analytics"}


def _outfitting_symbols() -> list[str]:
    with (kb_dir() / "vendor" / "fdevids" / "outfitting.csv").open(encoding="utf-8", newline="") as f:
        return [r["symbol"].lower() for r in csv.DictReader(f)]


def test_broker_costs_resolve_to_journal_symbols():
    kb = load("brokers")
    mats = materials_by_symbol()
    goods = {c["symbol"] for c in fd.commodities()}
    outfitting = _outfitting_symbols()
    untracked = set()
    for it in kb["items"]:
        assert it["broker"] in kb["brokers"], it["key"]
        assert it["kind"] in ("unlock", "purchase", "cosmetic"), it["key"]
        for v in it["variants"]:
            for p in v["modules"]:
                assert any(s.startswith(p) for s in outfitting), (it["key"], p)
            for c in v["cost"]:
                assert int(c["count"]) > 0
                if "symbol" in c:
                    assert c["symbol"] in mats, (it["key"], c)
                elif "commodity" in c:
                    assert c["commodity"] in goods, (it["key"], c)
                else:
                    untracked.add(c["name"])
    assert untracked == UNTRACKED
    for sym in kb["commodity_notes"]:
        assert sym in goods
    sco = next(i for i in kb["items"] if i["key"] == "sco-v1")
    assert sorted(int(v["size"]) for v in sco["variants"]) == [2, 3, 4, 5, 6, 7]


def _ship_loadout(fsd: dict, ship: str = "python_nx", ship_id: int = 7) -> dict:
    return {
        "timestamp": "2026-12-17T10:00:00Z", "event": "Loadout", "Ship": ship, "ShipID": ship_id, "ShipName": "", "ShipIdent": "",
        "Modules": [{"Slot": "FrameShiftDrive", "Item": fsd["Item"], "On": True, "Priority": 0, "Health": 1.0, **({"Engineering": fsd["Engineering"]} if "Engineering" in fsd else {})}],
    }


def test_unlocks_from_the_journal_and_owned_modules():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-17T10:00:00Z", "event": "Materials", "Raw": [], "Manufactured": [{"Name": "guardian_powercell", "Count": 30}], "Encoded": []})
    st.apply({
        "timestamp": "2026-12-17T11:00:00Z", "event": "TechnologyBroker", "BrokerType": "guardian", "MarketID": 1,
        "ItemsUnlocked": [{"Name": "Hpt_Guardian_GaussCannon_Fixed_Medium", "Name_Localised": "Guardian Gauss Cannon"}],
        "Materials": [{"Name": "guardian_powercell", "Count": 18, "Category": "Manufactured"}], "Commodities": [],
    })
    st.apply({"timestamp": "2026-12-17T11:05:00Z", "event": "StoredModules", "MarketID": 1, "StationName": "X", "StarSystem": "Sol", "Items": [
        {"Name": "Int_GuardianFSDBooster_Size5", "Name_Localised": "Guardian FSD Booster", "StorageSlot": 1, "StarSystem": "Sol", "MarketID": 1, "BuyPrice": 1, "Hot": False},
    ]})
    assert st.broker_unlocks[0]["name"] == "hpt_guardian_gausscannon_fixed_medium"
    assert st.materials.manufactured["guardian_powercell"] == 12

    v = brokers_view(st)
    items = {i["key"]: i for i in v["items"]}
    gauss = {x["variant"]: x for x in items["guardian-gauss"]["variants"]}
    assert gauss["Fixed, Class 2"]["status"] == "unlocked" and gauss["Fixed, Class 2"]["evidence"].startswith("Unlocked 2026-12-17")
    assert gauss["Fixed, Class 1"]["status"] == "short"
    booster = items["guardian-fsd-booster"]["variants"][0]
    assert booster["status"] == "unlocked" and "stored at Sol" in booster["evidence"]
    cell = next(c for c in items["guardian-pd"]["variants"][0]["cost"] if c["symbol"] == "guardian_powercell")
    assert (cell["have"], cell["count"], cell["short"]) == (12, 24, 12)
    heat = next(c for c in items["guardian-pd"]["variants"][0]["cost"] if c["kind"] == "commodity")
    assert heat["name"] == "Heatsink Interlink" and heat["buyable"]
    titan = next(c for c in items["bobblehead"]["variants"][0]["cost"] if c["symbol"] == "thargoidheart")
    assert not titan["buyable"] and "Interceptor" in titan["how"]


def test_v1_sco_advice_per_ship():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-17T10:00:00Z", "event": "StoredShips", "StationName": "X", "MarketID": 1, "StarSystem": "Sol",
              "ShipsHere": [{"ShipID": i, "ShipType": t, "Value": 1, "Hot": False} for i, t in ((2, "python_nx"), (3, "explorer_nx"), (4, "vulture"))], "ShipsRemote": []})
    st.apply(_ship_loadout({"Item": "int_hyperdrive_overcharge_size5_class5", "Engineering": {
        "Engineer": "", "BlueprintName": "FSD_LongRange", "Level": 5, "Quality": 1.0, "Modifiers": [
            {"Label": "FSDOptimalMass", "Value": 1500.0, "OriginalValue": 1050.0, "LessIsGood": 0},
            {"Label": "BootTime", "Value": 4.0, "OriginalValue": 10.0, "LessIsGood": 1},
        ]}}, ship_id=2))
    st.apply(_ship_loadout({"Item": "int_hyperdrive_overcharge_size8_class5_overchargebooster_mkii"}, ship="explorer_nx", ship_id=3))
    st.apply(_ship_loadout({"Item": "int_hyperdrive_overcharge_size5_class5"}, ship_id=1))
    sco = {r["ship_id"]: r for r in brokers_view(st)["sco"]}
    assert sco[1]["status"] == "buy" and sco[1]["variant"] == "Class 5A" and sco[1]["seen"]
    assert any(c["name"] == "Titan Drive Component" and not c["buyable"] for c in sco[1]["cost"])
    assert sco[2]["status"] == "has"
    assert sco[3]["status"] == "none" and "Felicity Farseer" in sco[3]["text"]
    # Not boarded since the journal began: the hull's slot size still picks the drive.
    assert sco[4]["status"] == "buy" and sco[4]["variant"] == "Class 4A" and not sco[4]["seen"]


def _sending_cache(tmp_path, sent, answers):
    def handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        sent.append((req.url.path, body))
        return httpx.Response(200, json={"count": 3, "search_reference": "REF", "results": answers(req.url.path, body)})

    c = Cache(tmp_path)
    c._client = httpx.Client(transport=httpx.MockTransport(handler))
    return c


def test_hge_rules_cover_the_grade_five_set():
    assert fd.hge_rule("militarygradealloys")["states"] == ["War", "Civil War"]
    assert fd.hge_rule("militarygradealloys")["allegiance"] == ["Independent", "Alliance"]
    assert fd.hge_rule("imperialshielding") == {"condition": "Empire faction (any state)", "allegiance": ["Empire"], "states": [], "min_population": 1_000_000}
    for sym in ("fedcorecomposites", "improvisedcomponents", "protoradiolicalloys", "pharmaceuticalisolators"):
        assert fd.hge_rule(sym)
    assert fd.hge_rule("polonium") is None


def test_material_finder_hge_payload_and_best_line(tmp_path):
    sent: list = []

    def answers(path, body):
        if "name" in body["filters"]:
            return [{"name": "Hyades Sector DR-V c2-23", "distance": 120.0}]
        return [{
            "name": "Warzone", "distance": 12.34, "population": 5_000_000, "security": "Medium", "updated_at": "2026-12-17T09:00:00Z",
            "minor_faction_presences": [
                {"name": "Feds", "allegiance": "Federation", "state": "War", "influence": 0.4},
                {"name": "Locals", "allegiance": "Independent", "state": "War", "active_states": ["War"], "influence": 0.35},
            ],
        }]

    c = _sending_cache(tmp_path, sent, answers)
    out = fd.find_material(c, "militarygradealloys", {}, "Sol", need=10, max_ly=40, max_age_days=2)
    path, body = sent[0]
    assert path == "/api/systems/search"
    f = body["filters"]
    assert f["minor_faction_presences"] == [{"allegiance": ["Independent", "Alliance"], "state": ["War", "Civil War"]}]
    assert f["population"]["value"][0] == 1_000_000 and f["distance"] == {"min": "0", "max": "40"}
    assert f["updated_at"]["comparison"] == "<=>"
    row = out["hge"]["rows"][0]
    # The Federal faction at war gives Federal composites, not alloys, so only the Independent one counts.
    assert [x["name"] for x in row["factions"]] == ["Locals"] and row["factions"][0]["influence"] == 35.0
    assert out["hge"]["spansh_url"] == "https://spansh.co.uk/systems/search/REF/1"
    assert out["best"].startswith("Fly to Warzone (12.3 ly)") and "Locals (Independent, War)" in out["best"]
    assert out["bodies"] is None

    # A cheap trade from what is held beats the trip.
    out = fd.find_material(c, "militarygradealloys", {"militarysupercapacitors": 0, "protoheatradiators": 100, "protolightalloys": 0}, "Sol", need=10)
    assert out["trade"] and out["trade"][0]["units"] == 60
    assert out["best"].startswith("Fly to Warzone")  # 60 for 10 is dearer than a nearby HGE system
    assert "Or, without the trip: trade 60" in out["best"]


def test_material_finder_raw_bodies_and_fixed_site_distances(tmp_path):
    sent: list = []

    def answers(path, body):
        if path == "/api/bodies/search":
            return [
                {"system_name": "Near", "name": "Near 1 a", "distance": 8.0, "distance_to_arrival": 300, "gravity": 0.12, "volcanism_type": "Rocky Magma",
                 "materials": [{"name": "Iron", "share": 20.0}, {"name": "Polonium", "share": 1.3}], "signals": [{"name": "Geological", "count": 2}]},
                {"system_name": "None", "name": "Bare 2", "distance": 9.0, "gravity": 0.1, "materials": [{"name": "Iron", "share": 30.0}]},
            ]
        return [{"name": "HIP 36601", "distance": 1500.0}, {"name": "Synuefe XO-P c22-17", "distance": 700.0}]

    c = _sending_cache(tmp_path, sent, answers)
    out = fd.find_material(c, "polonium", {}, "Sol", max_gravity=0.5)
    bodies = next(b for p, b in sent if p == "/api/bodies/search")
    assert bodies["sort"] == [{"materials": [{"name": "Polonium", "direction": "desc"}]}]
    assert bodies["filters"]["is_landable"] == {"value": True} and bodies["filters"]["gravity"]["value"] == [0, 0.5]
    assert [b["body"] for b in out["bodies"]["rows"]] == ["Near 1 a"]  # a body without Polonium is dropped
    assert out["bodies"]["rows"][0]["geological"] == 2
    assert out["best"].startswith("Land on Near 1 a (8.0 ly, 0.12 g), 1.3% Polonium")
    shards = next(s for s in out["fixed"] if s["key"] == "hip36601-shards")
    assert shards["places"] == [{"system": "HIP 36601", "body": "C 1 a", "notes": "", "distance_ly": 1500.0}]
    assert out["hge"] is None and out["errors"] == []


def test_encoded_grade_five_points_at_the_jameson_site_through_a_trade(tmp_path):
    c = _sending_cache(tmp_path, [], lambda path, body: [{"name": "HIP 12099", "distance": 250.0}])
    out = fd.find_material(c, "dataminedwake", {}, "Sol")
    jameson = next(s for s in out["fixed"] if s["key"] == "jameson-crash")
    assert jameson["specific"] and jameson["via_trade"] and jameson["how"].startswith("Farm the grade 5")
    assert out["best"] == "Jameson crash site (grade 5 encoded), 250.0 ly from here. Farm the grade 5 there, then trade 6 to 1 at an Encoded trader."


def test_material_finder_keeps_local_answers_when_spansh_fails(tmp_path):
    def handler(req: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="down")

    c = Cache(tmp_path)
    c._client = httpx.Client(transport=httpx.MockTransport(handler))
    out = fd.find_material(c, "militarygradealloys", {"protoheatradiators": 100}, "Sol", need=10)
    assert out["hge"] is None and out["trade"] and any("High grade emission" in e for e in out["errors"])
    assert out["best"].startswith("Trade 60 Proto Heat Radiators")
