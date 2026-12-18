"""Codex gaps: species analysed or seen in the journals, codex entries per region, the never-analysed
line in the biological-signal alert, and the nearest known find on Spansh (no network)."""

from __future__ import annotations

import json

import httpx

from openelite.advisor import exobiology as exo
from openelite.advisor.alerts import AlertEngine
from openelite.journal.state import CommanderState, _species_base
from openelite.sources.http import USER_AGENT, Cache

TECTONICAS = "$Codex_Ent_Stratum_07_Name;"


def test_species_base_keeps_unnumbered_species():
    assert _species_base("$Codex_Ent_Stratum_07_K_Name;") == TECTONICAS
    assert _species_base(TECTONICAS) == TECTONICAS
    assert _species_base("$Codex_Ent_Cone_Name;") == "$Codex_Ent_Cone_Name;"


def test_analysed_seen_and_codex_by_region():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-01T10:00:00Z", "event": "Fileheader", "gameversion": "4.2", "Odyssey": True})
    st.apply({"timestamp": "2026-12-01T10:05:00Z", "event": "CodexEntry", "EntryID": 2420703, "Name": "$Codex_Ent_Stratum_07_K_Name;",
              "Name_Localised": "Stratum Tectonicas - Green", "Category": "$Codex_Category_Biology;", "Category_Localised": "Biological and Geological",
              "SubCategory": "$Codex_SubCategory_Organic_Structures;", "Region": "$Codex_RegionName_18;", "Region_Localised": "Inner Orion Spur",
              "System": "Uzbekree", "IsNewEntry": True})
    st.apply({"timestamp": "2026-12-01T10:06:00Z", "event": "CodexEntry", "Name": "$Codex_Ent_Gas_Vents_SilicateVapourGeysers_Name;",
              "Category": "$Codex_Category_Biology;", "Category_Localised": "Biological and Geological", "Region_Localised": "Inner Orion Spur"})
    assert st.journal_since == "2026-12-01T10:00:00Z"
    assert st.species_logged[TECTONICAS] == {"first_at": "2026-12-01T10:05:00Z", "system": "Uzbekree", "seen": True}
    g = exo.gaps(st)
    row = next(r for r in g["rows"] if r["symbol"] == TECTONICAS)
    assert row["seen"] and g["analysed"] == 0 and g["regions"] == ["Inner Orion Spur"]
    assert g["codex"] == {"Biological and Geological": 2}
    for stage in ("Log", "Sample", "Analyse"):
        st.apply({"timestamp": "2026-12-01T10:30:00Z", "event": "ScanOrganic", "ScanType": stage, "Genus": "$Codex_Ent_Stratum_Genus_Name;",
                  "Species": TECTONICAS, "Species_Localised": "Stratum Tectonicas", "Variant": "$Codex_Ent_Stratum_07_K_Name;",
                  "SystemAddress": 1, "Body": 3})
    g = exo.gaps(st)
    assert g["analysed"] == 1 and all(r["symbol"] != TECTONICAS for r in g["rows"])
    # Dearest first.
    assert g["rows"][0]["value"] >= g["rows"][-1]["value"]


def test_bio_alert_names_species_not_analysed():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-01T10:00:00Z", "event": "Fileheader", "gameversion": "4.2", "Odyssey": True})
    st.apply({"timestamp": "2026-12-01T10:01:00Z", "event": "FSDJump", "StarSystem": "Testbio", "SystemAddress": 7, "StarPos": [0, 0, 0]})
    st.apply({"timestamp": "2026-12-01T10:02:00Z", "event": "Scan", "BodyName": "Testbio A", "BodyID": 0, "StarType": "K", "DistanceFromArrivalLS": 0})
    st.apply({"timestamp": "2026-12-01T10:03:00Z", "event": "Scan", "BodyName": "Testbio 3", "BodyID": 3, "PlanetClass": "High metal content body",
              "Atmosphere": "thin carbon dioxide atmosphere", "AtmosphereType": "CarbonDioxide", "AtmosphereComposition": [{"Name": "CarbonDioxide", "Percent": 99}],
              "Landable": True, "SurfaceGravity": 2.5, "SurfaceTemperature": 180, "SurfacePressure": 1000, "Volcanism": "",
              "DistanceFromArrivalLS": 500, "Parents": [{"Star": 0}]})
    ev = {"timestamp": "2026-12-01T10:04:00Z", "event": "SAASignalsFound", "BodyName": "Testbio 3", "BodyID": 3,
          "Signals": [{"Type": "$SAA_SignalType_Biological;", "Count": 1}],
          "Genuses": [{"Genus": "$Codex_Ent_Stratum_Genus_Name;", "Genus_Localised": "Stratum"}]}
    st.apply(ev)
    bv = exo.body_view(st, st.bodies[3])
    new = exo.never_logged(st, bv)
    assert new and all(s["genus_symbol"] == "$Codex_Ent_Stratum_Genus_Name;" for s in new)
    alert = AlertEngine().on_event(ev, st)[0]
    assert "Not analysed in your journals yet: " + new[0]["name"] in alert.detail


def test_nearest_known_find_on_spansh(tmp_path):
    sent = []

    def fake(req: httpx.Request) -> httpx.Response:
        sent.append(json.loads(req.content))
        return httpx.Response(200, json={"count": 9, "search_reference": "R", "results": [
            {"name": "Uzbekree A 1", "system_name": "Uzbekree", "distance": 6.83, "distance_to_arrival": 120.4, "gravity": 0.31,
             "landmarks": [{"subtype": "Stratum Tectonicas", "type": "Stratum", "variant": "Green", "latitude": -56.07756, "longitude": -54.578835, "value": 19010800},
                           {"subtype": "Bacterium Cerbrus", "type": "Bacterium", "variant": "Teal"}]}]})

    c = Cache(tmp_path / "cache")
    c._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    out = exo.nearest_known(c, "Herculis Sector LX-U b2-2", "Stratum Tectonicas")
    assert sent[0]["filters"] == {"landmarks": [{"subtype": "Stratum Tectonicas"}]}
    assert out["rows"] == [{"body": "Uzbekree A 1", "system": "Uzbekree", "distance_ly": 6.8, "distance_ls": 120, "gravity_g": 0.31,
                            "variants": ["Green"], "where": [{"lat": -56.08, "lon": -54.58}]}]
