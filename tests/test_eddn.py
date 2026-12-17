"""Every message the EDDN builder produces must validate against the vendored live schemas and
carry nothing about the commander."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from jsonschema import Draft4Validator

from openelite.sources.eddn import (
    EddnBuilder,
    EddnSender,
    Message,
    canonical_commodity,
    canonical_module,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "kb" / "vendor" / "eddn" / "schemas"

FILES = {
    "journal/1": "journal-v1.0.json",
    "commodity/3": "commodity-v3.0.json",
    "outfitting/2": "outfitting-v2.0.json",
    "shipyard/2": "shipyard-v2.0.json",
    "navroute/1": "navroute-v1.0.json",
    "codexentry/1": "codexentry-v1.0.json",
    "fssdiscoveryscan/1": "fssdiscoveryscan-v1.0.json",
    "fssbodysignals/1": "fssbodysignals-v1.0.json",
    "fssallbodiesfound/1": "fssallbodiesfound-v1.0.json",
    "approachsettlement/1": "approachsettlement-v1.0.json",
    "navbeaconscan/1": "navbeaconscan-v1.0.json",
    "scanbarycentre/1": "scanbarycentre-v1.0.json",
    "dockinggranted/1": "dockinggranted-v1.0.json",
    "dockingdenied/1": "dockingdenied-v1.0.json",
    "fsssignaldiscovered/1": "fsssignaldiscovered-v1.0.json",
}


def validate(m: Message) -> None:
    schema = json.loads((SCHEMAS / FILES[m.schema]).read_text(encoding="utf-8"))
    Draft4Validator.check_schema(schema)
    errors = sorted(Draft4Validator(schema).iter_errors(m.envelope()), key=lambda e: list(e.path))
    assert not errors, f"{m.schema}: " + "; ".join(f"{list(e.path)}: {e.message}" for e in errors)


def walk(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield f"{path}.{k}", k
            yield from walk(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk(v, f"{path}[{i}]")


def assert_clean(m: Message) -> None:
    keys = [k for _, k in walk(m.body)]
    assert not any(k.endswith("_Localised") for k in keys), m.body
    for k in ("Wanted", "ActiveFine", "FuelLevel", "FuelUsed", "JumpDist", "BoostUsed", "CockpitBreach", "MyReputation", "HomeSystem", "HappiestSystem", "SquadronFaction", "Taxi", "Multicrew", "OnFoot"):
        assert k not in keys, (k, m.body)
    assert m.header["softwareName"] == "OpenEliteDangerous"
    assert m.header["gameversion"] == "4.5.0.2" and m.header["gamebuild"] == "r999/r0 "


SYSTEM = {"StarSystem": "Testland", "SystemAddress": 123456789, "StarPos": [10.0, -20.5, 30.25]}

START = [
    {"timestamp": "2026-12-17T10:00:00Z", "event": "Fileheader", "gameversion": "4.5.0.2", "build": "r999/r0 ", "Odyssey": True},
    {"timestamp": "2026-12-17T10:00:02Z", "event": "LoadGame", "Commander": "Test Pilot", "FID": "F0000001", "Horizons": True, "Odyssey": True,
     "Ship": "mandalay", "ShipID": 3, "Credits": 1, "FuelLevel": 10.0, "GameMode": "Solo"},
    {"timestamp": "2026-12-17T10:00:05Z", "event": "Location", **SYSTEM, "Docked": True, "StationName": "Test Port", "StationType": "Coriolis",
     "MarketID": 3700000001, "Body": "Testland A", "BodyID": 1, "BodyType": "Star", "Wanted": True, "Taxi": False, "Multicrew": False, "OnFoot": False,
     "SystemAllegiance": "Independent", "SystemEconomy": "$economy_HighTech;", "SystemEconomy_Localised": "High Tech",
     "Factions": [{"Name": "Test Corp", "FactionState": "War", "Influence": 0.5, "MyReputation": 90.0, "HomeSystem": True, "SquadronFaction": False, "HappiestSystem": True}],
     "Population": 1000, "StationServices": ["dock", "market"], "StationEconomies": [{"Name": "$economy_HighTech;", "Name_Localised": "High Tech", "Proportion": 1.0}]},
]


def fresh() -> tuple[EddnBuilder, list[Message]]:
    b = EddnBuilder()
    out: list[Message] = []
    for ev in START:
        out.extend(b.on_event(ev))
    return b, out


def test_location_and_jump_make_clean_journal_messages():
    b, out = fresh()
    assert [m.schema for m in out] == ["journal/1"]
    validate(out[0])
    assert_clean(out[0])
    assert out[0].body["horizons"] is True and out[0].body["odyssey"] is True
    assert out[0].body["Factions"][0] == {"Name": "Test Corp", "FactionState": "War", "Influence": 0.5}
    jump = {"timestamp": "2026-12-17T10:05:00Z", "event": "FSDJump", "StarSystem": "Elsewhere", "SystemAddress": 987654321,
            "StarPos": [1.0, 2.0, 3.0], "JumpDist": 20.1, "FuelUsed": 1.2, "FuelLevel": 9.0, "BoostUsed": 1, "Body": "Elsewhere A", "BodyID": 0, "BodyType": "Star"}
    (m,) = b.on_event(jump)
    validate(m)
    assert_clean(m)
    assert b.system == "Elsewhere" and b.system_address == 987654321


def test_scan_gets_star_pos_only_when_the_system_matches():
    b, _ = fresh()
    scan = {"timestamp": "2026-12-17T10:01:00Z", "event": "Scan", "ScanType": "Detailed", "BodyName": "Testland 1", "BodyID": 2,
            "StarSystem": "Testland", "SystemAddress": 123456789, "DistanceFromArrivalLS": 100.0, "PlanetClass": "Earthlike body",
            "Materials": [{"Name": "iron", "Name_Localised": "Iron", "Percent": 20.0}], "Landable": False, "WasDiscovered": True, "WasMapped": False}
    (m,) = b.on_event(scan)
    validate(m)
    assert_clean(m)
    assert m.body["StarPos"] == SYSTEM["StarPos"]
    assert m.label == "Scan of Testland 1"
    stale = {**scan, "SystemAddress": 555, "StarSystem": "Old Place"}
    assert b.on_event(stale) == []
    assert "Scan" in b.dropped[-1]


def test_event_schemas_validate():
    b, _ = fresh()
    events = [
        {"timestamp": "2026-12-17T10:02:00Z", "event": "FSSDiscoveryScan", "Progress": 0.4, "BodyCount": 12, "NonBodyCount": 3, "SystemName": "Testland", "SystemAddress": 123456789},
        {"timestamp": "2026-12-17T10:02:10Z", "event": "FSSAllBodiesFound", "SystemName": "Testland", "SystemAddress": 123456789, "Count": 12},
        {"timestamp": "2026-12-17T10:02:20Z", "event": "FSSBodySignals", "BodyName": "Testland 2", "BodyID": 3, "SystemAddress": 123456789,
         "Signals": [{"Type": "$SAA_SignalType_Biological;", "Type_Localised": "Biological", "Count": 4}]},
        {"timestamp": "2026-12-17T10:02:30Z", "event": "NavBeaconScan", "SystemAddress": 123456789, "NumBodies": 12},
        {"timestamp": "2026-12-17T10:02:40Z", "event": "ScanBaryCentre", "StarSystem": "Testland", "SystemAddress": 123456789, "BodyID": 7,
         "SemiMajorAxis": 1.0e10, "Eccentricity": 0.1, "OrbitalInclination": 2.0, "Periapsis": 3.0, "OrbitalPeriod": 4.0e6, "AscendingNode": 1.0, "MeanAnomaly": 2.0},
        {"timestamp": "2026-12-17T10:02:50Z", "event": "CodexEntry", "EntryID": 2310301, "Name": "$Codex_Ent_Bacterial_01_Name;", "Name_Localised": "Bacterium Aurasus",
         "SubCategory": "$Codex_SubCategory_Organic_Structures;", "SubCategory_Localised": "Organic structures", "Category": "$Codex_Category_Biology;",
         "Category_Localised": "Biological and Geological", "Region": "$Codex_RegionName_18;", "Region_Localised": "Inner Orion Spur",
         "System": "Testland", "SystemAddress": 123456789, "Latitude": 1.5, "Longitude": 2.5, "IsNewEntry": True, "VoucherAmount": 50000},
        {"timestamp": "2026-12-17T10:03:00Z", "event": "ApproachSettlement", "Name": "Test Base", "MarketID": 3900000001, "SystemAddress": 123456789,
         "BodyID": 4, "BodyName": "Testland 3", "Latitude": 10.0, "Longitude": 20.0, "StationFaction": {"Name": "Test Corp", "FactionState": "War"},
         "StationGovernment": "$government_Corporate;", "StationGovernment_Localised": "Corporate", "StationServices": ["dock"],
         "StationEconomy": "$economy_Military;", "StationEconomy_Localised": "Military",
         "StationEconomies": [{"Name": "$economy_Military;", "Name_Localised": "Military", "Proportion": 1.0}]},
        {"timestamp": "2026-12-17T10:03:10Z", "event": "DockingGranted", "LandingPad": 12, "MarketID": 3700000001, "StationName": "Test Port", "StationType": "Coriolis"},
        {"timestamp": "2026-12-17T10:03:20Z", "event": "DockingDenied", "Reason": "NoSpace", "MarketID": 3700000001, "StationName": "Test Port", "StationType": "Coriolis"},
    ]
    seen = []
    for ev in events:
        msgs = b.on_event(ev)
        assert len(msgs) == 1, ev["event"]
        validate(msgs[0])
        assert_clean(msgs[0])
        seen.append(msgs[0].schema)
    assert seen == ["fssdiscoveryscan/1", "fssallbodiesfound/1", "fssbodysignals/1", "navbeaconscan/1", "scanbarycentre/1",
                    "codexentry/1", "approachsettlement/1", "dockinggranted/1", "dockingdenied/1"]


def test_codex_body_name_comes_from_status_only_when_it_matches_the_journal():
    b, _ = fresh()
    b.on_event({"timestamp": "2026-12-17T10:02:00Z", "event": "ApproachBody", "StarSystem": "Testland", "SystemAddress": 123456789, "Body": "Testland 3", "BodyID": 4})
    b.on_status({"Flags": 0, "BodyName": "Testland 3"})
    codex = {"timestamp": "2026-12-17T10:02:50Z", "event": "CodexEntry", "EntryID": 1, "Name": "$x;", "Category": "$c;", "SubCategory": "$s;", "Region": "$r;",
             "System": "Testland", "SystemAddress": 123456789}
    (m,) = b.on_event(codex)
    assert m.body["BodyName"] == "Testland 3" and m.body["BodyID"] == 4
    b.on_status({"Flags": 0, "BodyName": "Testland 3 a"})
    (m2,) = b.on_event(codex)
    assert m2.body["BodyName"] == "Testland 3 a" and "BodyID" not in m2.body
    validate(m2)


def test_signals_are_batched_and_mission_targets_dropped():
    b, _ = fresh()
    sig = lambda n, **kw: {"timestamp": "2026-12-17T10:04:00Z", "event": "FSSSignalDiscovered", "SystemAddress": 123456789, "SignalName": n, **kw}  # noqa: E731
    assert b.on_event(sig("Test Port", SignalType="StationCoriolis", IsStation=True)) == []
    assert b.on_event(sig("$USS;", SignalName_Localised="Unidentified signal source", SignalType="USS", USSType="$USS_Type_MissionTarget;", USSType_Localised="Mission target", ThreatLevel=0, TimeRemaining=100.0)) == []
    assert b.on_event(sig("$USS;", SignalName_Localised="Unidentified signal source", SignalType="USS", USSType="$USS_Type_VeryValuableSalvage;", ThreatLevel=2, TimeRemaining=200.0)) == []
    out = b.on_event({"timestamp": "2026-12-17T10:04:30Z", "event": "Music", "MusicTrack": "Supercruise"})
    assert len(out) == 1 and out[0].schema == "fsssignaldiscovered/1"
    validate(out[0])
    assert_clean(out[0])
    names = [s["SignalName"] for s in out[0].body["signals"]]
    assert names == ["Test Port", "$USS;"]
    assert all("TimeRemaining" not in s for s in out[0].body["signals"])


def test_station_files_make_commodity_outfitting_and_shipyard(tmp_path: Path):
    b, _ = fresh()
    market = {"timestamp": "2026-12-17T10:06:00Z", "event": "Market", "MarketID": 3700000001, "StationName": "Test Port", "StationType": "Coriolis", "StarSystem": "Testland",
              "Items": [
                  {"id": 128049204, "Name": "$gold_name;", "Name_Localised": "Gold", "Category": "$MARKET_category_metals;", "Category_Localised": "Metals",
                   "BuyPrice": 9000, "SellPrice": 8800, "MeanPrice": 9400, "StockBracket": 2, "DemandBracket": 0, "Stock": 100, "Demand": 0, "Consumer": False, "Producer": True, "Rare": False},
                  {"id": 128049270, "Name": "$drones_name;", "Name_Localised": "Limpet", "Category": "$MARKET_category_nonmarketable;", "Category_Localised": "Nonmarketable",
                   "BuyPrice": 101, "SellPrice": 0, "MeanPrice": 101, "StockBracket": 2, "DemandBracket": 0, "Stock": 10000, "Demand": 0, "Consumer": False, "Producer": True, "Rare": False},
              ]}
    (tmp_path / "Market.json").write_text(json.dumps(market), encoding="utf-8")
    (tmp_path / "Outfitting.json").write_text(json.dumps({
        "timestamp": "2026-12-17T10:06:10Z", "event": "Outfitting", "MarketID": 3700000001, "StationName": "Test Port", "StarSystem": "Testland", "Horizons": True,
        "Items": [{"id": 1, "Name": "hpt_beamlaser_gimbal_medium", "BuyPrice": 1}, {"id": 2, "Name": "int_planetapproachsuite", "BuyPrice": 1},
                  {"id": 3, "Name": "int_fueltank_size4_class3", "BuyPrice": 1}, {"id": 4, "Name": "paintjob_python_blue", "BuyPrice": 1},
                  {"id": 5, "Name": "python_armour_grade3", "BuyPrice": 1}]}), encoding="utf-8")
    (tmp_path / "Shipyard.json").write_text(json.dumps({
        "timestamp": "2026-12-17T10:06:20Z", "event": "Shipyard", "MarketID": 3700000001, "StationName": "Test Port", "StarSystem": "Testland", "Horizons": True, "AllowCobraMkIV": False,
        "PriceList": [{"id": 1, "ShipType": "python", "ShipType_Localised": "Python", "ShipPrice": 1}, {"id": 2, "ShipType": "adder", "ShipPrice": 1}]}), encoding="utf-8")
    ev = {"timestamp": "2026-12-17T10:06:00Z", "event": "Market", "MarketID": 3700000001, "StationName": "Test Port", "StarSystem": "Testland"}
    (m,) = b.on_event(ev, tmp_path)
    validate(m)
    assert m.schema == "commodity/3" and [c["name"] for c in m.body["commodities"]] == ["gold"]
    assert m.body["stationType"] == "Coriolis" and m.body["marketId"] == 3700000001
    assert b.on_event(ev, tmp_path) == []  # same list again: nothing new to say
    (o,) = b.on_event({**ev, "event": "Outfitting"}, tmp_path)
    validate(o)
    assert o.body["modules"] == ["Hpt_beamlaser_gimbal_medium", "Int_fueltank_size4_class3", "python_Armour_grade3"]
    (s,) = b.on_event({**ev, "event": "Shipyard"}, tmp_path)
    validate(s)
    assert s.body["ships"] == ["adder", "python"] and s.body["allowCobraMkIV"] is False
    # A file for another station is never trusted.
    assert b.on_event({**ev, "MarketID": 1}, tmp_path) == []


def test_navroute_file(tmp_path: Path):
    b, _ = fresh()
    (tmp_path / "NavRoute.json").write_text(json.dumps({"timestamp": "2026-12-17T10:07:00Z", "event": "NavRoute", "Route": [
        {"StarSystem": "Testland", "SystemAddress": 123456789, "StarPos": [10.0, -20.5, 30.25], "StarClass": "K"},
        {"StarSystem": "Elsewhere", "SystemAddress": 987654321, "StarPos": [1.0, 2.0, 3.0], "StarClass": "M"},
    ]}), encoding="utf-8")
    (m,) = b.on_event({"timestamp": "2026-12-17T10:07:00Z", "event": "NavRoute"}, tmp_path)
    validate(m)
    assert m.label == "Route of 2 jumps to Elsewhere"


def test_beta_crew_and_missing_flags():
    b = EddnBuilder()
    b.on_event({"timestamp": "2026-12-17T10:00:00Z", "event": "Fileheader", "gameversion": "4.6.0.0 beta", "build": "r1"})
    b.on_event({"timestamp": "2026-12-17T10:00:02Z", "event": "LoadGame", "Commander": "Test Pilot", "Horizons": True})
    (m,) = b.on_event({"timestamp": "2026-12-17T10:00:05Z", "event": "Location", **SYSTEM, "Docked": False})
    assert m.schema_ref.endswith("/journal/1/test")
    assert m.body["horizons"] is True and "odyssey" not in m.body
    b.on_event({"timestamp": "2026-12-17T10:01:00Z", "event": "JoinACrew", "Captain": "Someone Else"})
    assert b.on_event({"timestamp": "2026-12-17T10:01:05Z", "event": "DockingGranted", "LandingPad": 1, "MarketID": 1, "StationName": "X"}) == []
    b.on_event({"timestamp": "2026-12-17T10:02:00Z", "event": "QuitACrew", "Captain": "Someone Else"})
    assert len(b.on_event({"timestamp": "2026-12-17T10:02:05Z", "event": "DockingGranted", "LandingPad": 1, "MarketID": 1, "StationName": "X"})) == 1


def test_canonical_names():
    assert canonical_commodity("$Gold_name;") == "gold"
    assert canonical_commodity("lowtemperaturediamond") == "lowtemperaturediamond"
    assert canonical_module("hpt_railgun_fixed_medium") == "Hpt_railgun_fixed_medium"
    assert canonical_module("federation_corvette_armour_grade1") == "federation_corvette_Armour_grade1"


def test_sender_retries_and_drops_correctly(tmp_path: Path):
    codes = iter([200, 400, 503])
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append((request.headers.get("content-type"), request.headers.get("content-encoding"), request.headers.get("user-agent")))
        return httpx.Response(next(codes), text="ok")

    s = EddnSender(tmp_path / "pending.json", transport=httpx.MockTransport(handler), gateway="https://example.invalid/upload/")
    hdr = {"uploaderID": "x", "softwareName": "OpenEliteDangerous", "softwareVersion": "0.1.0", "gameversion": "4.5.0.2", "gamebuild": "r"}
    msgs = [Message("journal/1", {"event": "Scan"}, hdr, "one"), Message("journal/1", {"event": "Scan"}, hdr, "two"), Message("journal/1", {"event": "Scan"}, hdr, "three")]
    s.submit(msgs)
    s.send_due(now=1000.0)
    st = s.status()
    assert st["sent"] == 1 and st["rejected"] == 1 and st["pending"] == 1 and st["retrying"] == 1
    assert seen[0][0] == "application/json" and seen[0][1] is None and seen[0][2].startswith("OpenEliteDangerous/")
    assert s.send_due(now=1010.0) >= 30.0  # the retry is not due for a minute
    # The pending retry survives a restart, so it is not lost with the app.
    s.stop()
    again = EddnSender(tmp_path / "pending.json", transport=httpx.MockTransport(lambda r: httpx.Response(200)), gateway="https://example.invalid/upload/")
    assert again.status()["pending"] == 1
    again.send_due(now=5000.0)
    assert again.status()["sent"] == 1 and again.status()["pending"] == 0


def test_station_data_is_not_persisted(tmp_path: Path):
    s = EddnSender(tmp_path / "pending.json", transport=httpx.MockTransport(lambda r: httpx.Response(503)), gateway="https://example.invalid/upload/")
    hdr = {"uploaderID": "x", "softwareName": "OpenEliteDangerous", "softwareVersion": "0.1.0"}
    s.submit([Message("commodity/3", {"commodities": []}, hdr, "prices")])
    s.send_due(now=1.0)
    s.stop()
    assert json.loads((tmp_path / "pending.json").read_text()) == []


@pytest.mark.parametrize("name", sorted(FILES.values()))
def test_vendored_schema_files_parse(name: str):
    Draft4Validator.check_schema(json.loads((SCHEMAS / name).read_text(encoding="utf-8")))
