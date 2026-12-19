"""Exobiology: species prediction from scan facts, the sampler, unsold values, rank and the loop route."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qsl

import httpx

from openelite.advisor import exobiology as ex
from openelite.advisor import routes as rt
from openelite.journal.state import CommanderState
from tests.test_routes import cache_for

SYS = 3107509474002
T = "2026-12-17T11:00:00Z"


def thin_co2(temperature: float = 180.0) -> dict:
    return {"planet_class": "High metal content body", "atmosphere": "CarbonDioxide", "so2": 0.0, "gravity": 2.5,
            "temperature": temperature, "pressure": 3000.0, "volcanism": "", "parent_star": "K", "main_star": "K",
            "position": [0.0, 0.0, 0.0], "bio_signals": 3}


def bio_state() -> CommanderState:
    st = CommanderState()
    for ev in [
        {"timestamp": T, "event": "LoadGame", "Commander": "Test", "Odyssey": True, "Credits": 1},
        {"timestamp": T, "event": "FSDJump", "StarSystem": "Bio Test", "SystemAddress": SYS, "StarPos": [10.0, 0.0, 0.0]},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Bio Test", "BodyID": 0, "StarSystem": "Bio Test",
         "SystemAddress": SYS, "StarType": "K", "DistanceFromArrivalLS": 0.0},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Bio Test 1", "BodyID": 5, "StarSystem": "Bio Test",
         "SystemAddress": SYS, "Parents": [{"Null": 1}, {"Star": 0}], "DistanceFromArrivalLS": 520.0, "PlanetClass": "High metal content body",
         "Atmosphere": "thin carbon dioxide atmosphere", "AtmosphereType": "CarbonDioxide",
         "AtmosphereComposition": [{"Name": "CarbonDioxide", "Percent": 99.0}, {"Name": "SulphurDioxide", "Percent": 1.0}],
         "Volcanism": "", "SurfaceGravity": 2.5, "SurfaceTemperature": 180.0, "SurfacePressure": 3000.0, "Landable": True,
         "WasDiscovered": False, "WasMapped": False, "WasFootfalled": False},
        {"timestamp": T, "event": "FSSBodySignals", "BodyName": "Bio Test 1", "BodyID": 5, "SystemAddress": SYS,
         "Signals": [{"Type": "$SAA_SignalType_Biological;", "Type_Localised": "Biological", "Count": 2}]},
    ]:
        st.apply(ev)
    return st


def test_vendored_data_loads_with_values_and_ranges():
    cat = ex.catalogue()
    assert len(cat["species"]) == 117 and cat["multiplier"] == 5
    tect = ex.species_of("$Codex_Ent_Stratum_07_Name;")
    assert tect["name"] == "Stratum Tectonicas" and tect["value"] == 19_010_800 and tect["colony_m"] == 500
    # A variant's symbol and a localised "Species - Colour" name find the species too.
    assert ex.species_of("$Codex_Ent_Stratum_07_K_Name;")["symbol"] == tect["symbol"]
    assert ex.species_of(name="Bacterium Cerbrus - Teal")["value"] == 1_689_800
    assert ex.species_of("$Codex_Ent_TubeABCD_03_Name;")["name"] == "Caeruleum Sinuous Tubers"
    assert all(s["colony_m"] for s in cat["species"].values() if s["genus"] != "$Codex_Ent_Ingensradices_Genus_Name;")


def test_prediction_follows_the_habitats():
    names = {p["species"]["name"] for p in ex.possible(thin_co2())}
    assert {"Stratum Tectonicas", "Bacterium Aurasus", "Tussock Albata"} <= names
    assert "Stratum Tectonicas" not in {p["species"]["name"] for p in ex.possible(thin_co2(temperature=900.0))}
    # A volcanism rule: no species that needs volcanism fits a quiet body, and the kind is read from the journal text.
    assert ex.volcanism_kind("Major Water Geysers Volcanism") == "water geysers" and ex.volcanism_kind("No volcanism") == ""
    assert ex.star_class("K_OrangeGiant") == "K" and ex.star_class("DA") == "D" and ex.star_class("TTS") == "TTS"


def test_body_view_and_mapped_genera():
    st = bio_state()
    body = st.bodies[5]
    assert body.bio_signals == 2 and body.parents == [{"Null": 1}, {"Star": 0}]
    assert body.atmosphere_composition["SulphurDioxide"] == 1.0 and body.was_footfalled is False
    v = ex.body_view(st, body)
    assert v["first_footfall"] is True and not v["mapped"] and v["signals"] == 2
    assert v["high"] >= 19_010_800 + 6_284_600 and v["low"] > 0
    st.apply({"timestamp": T, "event": "SAASignalsFound", "BodyName": "Bio Test 1", "BodyID": 5, "SystemAddress": SYS,
              "Signals": [{"Type": "$SAA_SignalType_Biological;", "Type_Localised": "Biological", "Count": 2}],
              "Genuses": [{"Genus": "$Codex_Ent_Stratum_Genus_Name;", "Genus_Localised": "Stratum"},
                          {"Genus": "$Codex_Ent_Bacterial_Genus_Name;", "Genus_Localised": "Bacterium"}]})
    v = ex.body_view(st, st.bodies[5])
    assert v["mapped"] and {g["genus"] for g in v["genera"]} == {"Stratum", "Bacterium"}
    assert all(g["confirmed"] for g in v["genera"])
    assert v["high"] == 19_010_800 + 1_000_000
    # Species others shared through Spansh set the value and end the first-logged hope.
    known = ex.body_view(st, st.bodies[5], [{"codex": "$Codex_Ent_Stratum_07_Name;", "subtype": "Stratum Tectonicas", "type": "Stratum", "value": 19_010_800}])
    assert known["low"] == known["high"] == 19_010_800 and known["first_footfall"] is True
    rows = ex.system_view(st)
    assert [r["body"] for r in rows] == ["Bio Test 1"]


def test_sampler_positions_distances_and_unsold_value():
    st = bio_state()
    def status(lat, lon, ts):
        st.apply_status({"timestamp": ts, "event": "Status", "Flags": 0, "Latitude": lat, "Longitude": lon, "PlanetRadius": 3_000_000.0, "BodyName": "Bio Test 1"})
    def scan(kind, ts):
        st.apply({"timestamp": ts, "event": "ScanOrganic", "ScanType": kind, "Genus": "$Codex_Ent_Stratum_Genus_Name;", "Genus_Localised": "Stratum",
                  "Species": "$Codex_Ent_Stratum_07_Name;", "Species_Localised": "Stratum Tectonicas",
                  "Variant": "$Codex_Ent_Stratum_07_K_Name;", "Variant_Localised": "Stratum Tectonicas - Teal", "SystemAddress": SYS, "Body": 5})
    status(10.0, 20.0, "2026-12-17T11:05:00Z")
    scan("Log", "2026-12-17T11:05:01Z")
    # 0.005 degrees on a 3,000 km radius is about 262 m: short of the 500 m Stratum range.
    status(10.005, 20.0, "2026-12-17T11:06:00Z")
    s = ex.sampling(st)
    assert s["stage"] == 1 and s["colony_m"] == 500 and s["positioned"]
    assert 255 <= s["distances"][0] <= 270 and s["far_enough"] is False
    status(10.01, 20.0, "2026-12-17T11:07:00Z")
    assert ex.sampling(st)["far_enough"] is True
    scan("Sample", "2026-12-17T11:07:02Z")
    # A replayed event whose Status is another moment records no position.
    st.status["timestamp"] = "2026-12-17T12:00:00Z"
    scan("Sample", "2026-12-17T11:09:00Z")
    assert st.organic_current["samples"][2] is None
    scan("Analyse", "2026-12-17T11:10:00Z")
    assert st.organic_current == {} and ex.sampling(st) is None
    u = ex.unsold(st)
    assert len(u["rows"]) == 1 and u["base"] == 19_010_800 and u["best"] == 5 * 19_010_800
    assert u["rows"][0]["first_footfall"] is True
    assert ex.body_view(st, st.bodies[5])["done"] == ["$Codex_Ent_Stratum_07_Name;"]
    # Starting a second species before the third sample throws the first away.
    scan("Log", "2026-12-17T11:20:00Z")
    st.apply({"timestamp": "2026-12-17T11:21:00Z", "event": "ScanOrganic", "ScanType": "Log", "Genus": "$Codex_Ent_Bacterial_Genus_Name;",
              "Species": "$Codex_Ent_Bacterial_04_Name;", "Species_Localised": "Bacterium Aurasus", "SystemAddress": SYS, "Body": 5})
    assert st.organic_current["species"] == "Bacterium Aurasus" and len(st.organic_current["samples"]) == 1
    st.apply({"timestamp": "2026-12-17T12:00:00Z", "event": "SellOrganicData", "MarketID": 1, "BioData": [{"Genus": "$Codex_Ent_Stratum_Genus_Name;", "Species": "$Codex_Ent_Stratum_07_Name;", "Value": 19_010_800, "Bonus": 76_043_200}]})
    assert ex.unsold(st)["rows"] == []


def test_rank_progress():
    st = CommanderState()
    st.apply({"timestamp": T, "event": "Rank", "Exobiologist": 2})
    st.apply({"timestamp": T, "event": "Progress", "Exobiologist": 50})
    r = ex.rank(st)
    assert r["name"] == "Compiler" and r["next"] == "Collector"
    assert r["to_next"] == round((210_560_000 - 83_475_000) / 2)


EXO_RESULT = json.loads((Path(__file__).parent / "fixtures" / "spansh_exobiology_route.json").read_text(encoding="utf-8"))


def test_exobiology_loop_route(tmp_path):
    sent: list[httpx.Request] = []

    def fake(req: httpx.Request) -> httpx.Response:
        sent.append(req)
        if req.method == "POST":
            return httpx.Response(200, json={"job": EXO_RESULT["job"], "status": "queued"})
        if "/api/results/" in str(req.url):
            return httpx.Response(200, json=EXO_RESULT)
        if "edsm.net" in str(req.url):
            return httpx.Response(200, json=[])
        return httpx.Response(404)

    cache = cache_for(tmp_path, fake)
    store = rt.RouteStore(tmp_path / "route.json")
    store.start(cache, "exobiology", {"source": "Herculis Sector LX-U b2-2", "range": 54, "radius": 25, "max_results": 5, "min_value": 5_000_000, "max_distance": 10000}, None)
    assert str(sent[0].url) == "https://spansh.co.uk/api/exobiology/route"
    form = dict(parse_qsl(sent[0].content.decode()))
    assert form["from"] == "Herculis Sector LX-U b2-2" and form["loop"] == "1" and form["min_value"] == "5000000" and "to" not in form
    store.refresh(cache, now=1000.0)
    st = CommanderState()
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Herculis Sector LX-U b2-2", "SystemAddress": 5067658962361, "StarPos": [-98.71875, 36.0625, 43.5]})
    v = rt.view(st, store)["route"]
    assert [p["system"] for p in v["path"]][1] == "Kucumana" and v["path"][0]["system"] == v["path"][-1]["system"]
    assert v["reached"] == 0 and v["next"] == 1 and v["jumps_left"] == len(v["path"]) - 1
    k = v["path"][1]
    assert k["bodies"][0]["species"][0]["name"] == "Stratum Tectonicas" and k["value"] >= 19_010_800
    assert any("first-logged bonus" in w for w in v["warnings"])
    assert v["spansh_url"].startswith("https://spansh.co.uk/exobiology/results/")
    # Back at the start after the loop: the route is done, not stuck at the first stop.
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Kucumana", "SystemAddress": int(v["path"][1]["id64"]), "StarPos": [0, 0, 0]})
    assert rt.view(st, store)["route"]["reached"] == 1
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Herculis Sector LX-U b2-2", "SystemAddress": 5067658962361, "StarPos": [-98.71875, 36.0625, 43.5]})
    v = rt.view(st, store)["route"]
    assert v["reached"] == len(v["path"]) - 1 and v["jumps_left"] == 0


def test_far_enough_and_analysed_alerts():
    from openelite.advisor.alerts import F2_ON_FOOT, AlertEngine

    st = bio_state()
    eng = AlertEngine()

    def status(lat, ts):
        obj = {"timestamp": ts, "event": "Status", "Flags": 0, "Flags2": F2_ON_FOOT, "Latitude": lat, "Longitude": 20.0, "PlanetRadius": 3_000_000.0, "BodyName": "Bio Test 1"}
        st.apply_status(obj)
        return [a.key for a in eng.on_status(obj, st) if a.key.startswith("bio")]

    def scan(kind, ts):
        ev = {"timestamp": ts, "event": "ScanOrganic", "ScanType": kind, "Genus": "$Codex_Ent_Stratum_Genus_Name;", "Species": "$Codex_Ent_Stratum_07_Name;",
              "Species_Localised": "Stratum Tectonicas", "SystemAddress": SYS, "Body": 5}
        st.apply(ev)
        return eng.on_event(ev, st)

    status(10.0, "2026-12-17T11:05:00Z")
    scan("Log", "2026-12-17T11:05:01Z")
    assert status(10.005, "2026-12-17T11:06:00Z") == []  # about 262 m, short of 500 m
    assert status(10.01, "2026-12-17T11:07:00Z") == ["bio-far:Stratum Tectonicas:1"]
    assert status(10.011, "2026-12-17T11:07:10Z") == []  # said once
    done = scan("Analyse", "2026-12-17T11:10:00Z")
    assert [(a.title, a.detail) for a in done if a.key.startswith("bio-done")] == [("Analyzed: Stratum Tectonicas", "19,010,800 Cr at Vista Genomics.")]
