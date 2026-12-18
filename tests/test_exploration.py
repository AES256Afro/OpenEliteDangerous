"""Exploration data: the value formula, unsold records in the state, this system's bodies, rank, Road to Riches."""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qsl

import httpx
import pytest

from openelite.advisor import exploration as ex
from openelite.advisor import routes as rt
from openelite.advisor.worth_doing import worth_doing
from openelite.journal.state import CommanderState
from tests.test_routes import cache_for

SYS = 41849321693770
T = "2026-12-17T12:00:00Z"


# The fandom wiki's 3.3 payout table (median masses, before the Odyssey mapping bonus):
# FSS, FSS with first discovery, efficient map, efficient map with first discovery and first mapped.
WIKI = [
    ("Earthlike body", "", 0.498039, 270290, 702753, 1126206, 3249900),
    ("Water world", "Terraformable", 0.453011, 268616, 698400, 1119231, 3229773),
    ("High metal content body", "", 0.344919, 14070, 36581, 58624, 169171),
    ("High metal content body", "Terraformable", 0.466929, 163948, 426264, 683116, 1971272),
    ("Ammonia world", "", 0.43914, 143463, 373004, 597762, 1724965),
    ("Metal rich body", "", 0.323933, 31632, 82244, 131802, 380341),
    ("Icy body", "", 0.01854, 500, 1300, 1569, 4527),
    ("Sudarsky class II gas giant", "", 476.240875, 28405, 73853, 118354, 341536),
]


@pytest.mark.parametrize("planet,tf,mass,fss,fd,dss,all_first", WIKI)
def test_formula_matches_the_wiki_table(planet, tf, mass, fss, fd, dss, all_first):
    v = ex.body_value
    got = (v(planet=planet, terraform=tf, mass=mass, odyssey=False),
           v(planet=planet, terraform=tf, mass=mass, first_discovery=True, odyssey=False),
           v(planet=planet, terraform=tf, mass=mass, mapped=True, efficient=True, odyssey=False),
           v(planet=planet, terraform=tf, mass=mass, first_discovery=True, mapped=True, first_mapped=True, efficient=True, odyssey=False))
    assert all(abs(g - w) <= 1 for g, w in zip(got, (fss, fd, dss, all_first), strict=True)), got


def test_formula_matches_spansh_with_the_odyssey_bonus():
    # Spansh's estimates for Eol Prou NR-L c8-152 bodies: already discovered and mapped, no efficiency bonus.
    hmc = {"planet": "High metal content body", "terraform": "Terraformable", "mass": 0.337788}
    assert ex.body_value(**hmc) == 160586 and ex.body_value(**hmc, mapped=True) == 695873
    elw = {"planet": "Earthlike body", "mass": 0.760965}
    assert ex.body_value(**elw) in (278178, 278179) and ex.body_value(**elw, mapped=True) in (1205440, 1205441)
    # Stars: the mass term, the white dwarf and neutron constants, first discovery.
    assert ex.body_value(star="K", mass=0.8) == round(1200 + 0.8 * 1200 / 66.25)
    assert ex.body_value(star="N", mass=1.2, first_discovery=True) == round((22628 + 1.2 * 22628 / 66.25) * 2.6)
    assert ex.body_value(star="DA", mass=0.6) == round(14057 + 0.6 * 14057 / 66.25)
    assert ex.body_value() == 0  # a belt cluster


def explore_state() -> CommanderState:
    st = CommanderState()
    for ev in [
        {"timestamp": T, "event": "Fileheader", "gameversion": "4.2.0.0", "Odyssey": True},
        {"timestamp": T, "event": "Rank", "Explore": 4},
        {"timestamp": T, "event": "Progress", "Explore": 25},
        {"timestamp": T, "event": "FSDJump", "StarSystem": "Eol Prou NR-L c8-152", "SystemAddress": SYS, "StarPos": [-9520.0, -910.0, 19800.0]},
        {"timestamp": T, "event": "FSSDiscoveryScan", "BodyCount": 12, "SystemName": "Eol Prou NR-L c8-152", "SystemAddress": SYS},
        {"timestamp": T, "event": "Scan", "ScanType": "AutoScan", "BodyName": "Eol Prou NR-L c8-152 A", "BodyID": 1, "StarSystem": "Eol Prou NR-L c8-152",
         "SystemAddress": SYS, "StarType": "K", "StellarMass": 0.8, "DistanceFromArrivalLS": 0.0, "WasDiscovered": True, "WasMapped": False},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Eol Prou NR-L c8-152 A 7", "BodyID": 7, "StarSystem": "Eol Prou NR-L c8-152",
         "SystemAddress": SYS, "PlanetClass": "Earthlike body", "TerraformState": "", "MassEM": 0.760965, "DistanceFromArrivalLS": 499.0,
         "WasDiscovered": False, "WasMapped": False},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Eol Prou NR-L c8-152 A 6", "BodyID": 6, "StarSystem": "Eol Prou NR-L c8-152",
         "SystemAddress": SYS, "PlanetClass": "High metal content body", "TerraformState": "Terraformable", "MassEM": 0.337788, "DistanceFromArrivalLS": 279.0,
         "WasDiscovered": True, "WasMapped": True},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Eol Prou NR-L c8-152 A 2", "BodyID": 2, "StarSystem": "Eol Prou NR-L c8-152",
         "SystemAddress": SYS, "PlanetClass": "Icy body", "MassEM": 0.01, "DistanceFromArrivalLS": 120.0, "WasDiscovered": True, "WasMapped": False},
        {"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Eol Prou NR-L c8-152 A A Belt Cluster 1", "BodyID": 3,
         "StarSystem": "Eol Prou NR-L c8-152", "SystemAddress": SYS, "DistanceFromArrivalLS": 2.0},
    ]:
        st.apply(ev)
    return st


def test_unsold_records_mapping_and_sale():
    st = explore_state()
    assert len(st.unsold_exploration) == 4  # the belt cluster pays nothing and is not kept
    elw = ex.body_value(planet="Earthlike body", mass=0.760965, first_discovery=True)
    assert ex.unsold(st)["value"] == elw + ex.body_value(planet="High metal content body", terraform="Terraformable", mass=0.337788) \
        + 500 + ex.body_value(star="K", mass=0.8)
    assert ex.unsold(st)["first_discoveries"] == 1 and ex.unsold(st)["here_unsellable"] == ex.unsold(st)["value"]

    here = ex.system_view(st)
    assert here["bodies"][0]["body"] == "Eol Prou NR-L c8-152 A 7" and here["bodies"][0]["worth_mapping"]
    assert here["bodies"][0]["mapped_value"] == ex.body_value(planet="Earthlike body", mass=0.760965, first_discovery=True, mapped=True, first_mapped=True, efficient=True)
    assert here["worth_mapping"] == ["Eol Prou NR-L c8-152 A 7", "Eol Prou NR-L c8-152 A 6"]
    assert here["scanned"] == 4 and here["count"] == 12

    # Mapping within the probe target sets the efficient mark on the body and the unsold record.
    st.apply({"timestamp": T, "event": "SAAScanComplete", "BodyName": "Eol Prou NR-L c8-152 A 7", "BodyID": 7, "SystemAddress": SYS, "ProbesUsed": 5, "EfficiencyTarget": 6})
    rec = st.unsold_exploration[f"{SYS}:7"]
    assert rec["mapped"] and rec["efficient"]
    assert ex.unsold(st)["systems"][0]["mapped"] == 1
    st.apply({"timestamp": T, "event": "SAAScanComplete", "BodyName": "Eol Prou NR-L c8-152 A 6", "BodyID": 6, "SystemAddress": SYS, "ProbesUsed": 9, "EfficiencyTarget": 6})
    assert st.unsold_exploration[f"{SYS}:6"]["mapped"] and not st.unsold_exploration[f"{SYS}:6"]["efficient"]

    # Worth doing prices the data and keeps the 20 ly rule.
    item = next(i for i in worth_doing(st) if i["key"] == "explo-data")
    assert item["amount"] == ex.unsold(st)["value"] and "20 ly" in item["why"] and item["view"] == "exploration"

    # A scan from a navigation beacon is not kept; a sale clears the system; a death clears the rest.
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Beacon Land", "SystemAddress": 77, "StarPos": [0, 0, 0]})
    st.apply({"timestamp": T, "event": "Scan", "ScanType": "NavBeaconDetail", "BodyName": "Beacon Land 1", "BodyID": 1, "StarSystem": "Beacon Land",
              "SystemAddress": 77, "PlanetClass": "Water world", "MassEM": 0.5, "WasDiscovered": True, "WasMapped": True})
    assert all(r["system"] != "Beacon Land" for r in st.unsold_exploration.values())
    st.apply({"timestamp": T, "event": "MultiSellExplorationData", "Discovered": [{"SystemName": "Eol Prou NR-L c8-152", "NumBodies": 4}], "BaseValue": 1, "Bonus": 0, "TotalEarnings": 1})
    assert st.unsold_exploration == {}
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Later", "SystemAddress": 78, "StarPos": [0, 0, 0]})
    st.apply({"timestamp": T, "event": "Scan", "ScanType": "Detailed", "BodyName": "Later 1", "BodyID": 1, "StarSystem": "Later", "SystemAddress": 78,
              "PlanetClass": "Water world", "MassEM": 0.5, "WasDiscovered": True, "WasMapped": True})
    assert len(st.unsold_exploration) == 1
    st.apply({"timestamp": T, "event": "Died"})
    assert st.unsold_exploration == {}


def test_rank_and_legacy_client():
    st = explore_state()
    r = ex.rank(st)
    assert r["name"] == "Trailblazer" and r["next"] == "Pathfinder" and r["to_next"] == round((10_000_000 - 4_200_000) * 0.75)
    assert ex.odyssey_client(st)
    st.apply({"timestamp": T, "event": "Fileheader", "gameversion": "3.8.0.407"})
    assert not ex.odyssey_client(st)


def test_edsm_estimate_lists_valuable_bodies_not_scanned():
    st = explore_state()
    raw = {"estimatedValue": 1090072, "estimatedValueMapped": 3621396, "url": "https://www.edsm.net/x",
           "valuableBodies": [{"bodyName": "Eol Prou NR-L c8-152 A 7", "distance": 499, "valueMax": 927262},
                              {"bodyName": "Eol Prou NR-L c8-152 B 4", "distance": 3371, "valueMax": 498265}]}
    e = ex.edsm_estimate(raw, st)
    assert e["value"] == 1090072 and [u["body"] for u in e["unscanned"]] == ["Eol Prou NR-L c8-152 B 4"]
    assert ex.edsm_estimate({}, st) is None


RICHES = json.loads((Path(__file__).parent / "fixtures" / "spansh_riches_route.json").read_text(encoding="utf-8"))


def test_road_to_riches_route(tmp_path):
    sent: list[httpx.Request] = []

    def fake(req: httpx.Request) -> httpx.Response:
        sent.append(req)
        if req.method == "POST":
            return httpx.Response(200, json={"job": RICHES["job"], "status": "queued"})
        if "/api/results/" in str(req.url):
            return httpx.Response(200, json=RICHES)
        if "edsm.net" in str(req.url):
            return httpx.Response(200, json=[])
        return httpx.Response(404)

    cache = cache_for(tmp_path, fake)
    store = rt.RouteStore(tmp_path / "route.json")
    store.start(cache, "riches", {"source": "Colonia", "range": 54, "radius": 50, "max_results": 8, "min_value": 300_000, "max_distance": 10000}, None)
    assert str(sent[0].url) == "https://spansh.co.uk/api/riches/route"
    form = dict(parse_qsl(sent[0].content.decode()))
    assert form["use_mapping_value"] == "1" and form["loop"] == "1" and form["min_value"] == "300000"
    store.refresh(cache, now=1000.0)
    st = CommanderState()
    st.apply({"timestamp": T, "event": "FSDJump", "StarSystem": "Colonia", "SystemAddress": 3238296097059, "StarPos": [-9530.5, -910.28125, 19808.125]})
    v = rt.view(st, store)["route"]
    assert [p["system"] for p in v["path"]] == ["Colonia", "Eol Prou NR-L c8-152", "Eol Prou RS-T d3-555", "Colonia"]
    stop = v["path"][1]
    elw = next(b for b in stop["bodies"] if b["name"] == "Eol Prou NR-L c8-152 A 7")
    assert elw["scan_value"] == 278178 and elw["mapping_value"] == 1205440 and elw["value"] == 1205440 and elw["species"] == []
    assert stop["bodies"][0]["value"] >= stop["bodies"][-1]["value"]
    assert v["jumps_left"] == 3 and v["spansh_url"] == "https://spansh.co.uk/riches/results/RR1"
    assert any("first to map" in w for w in v["warnings"])
    with pytest.raises(ValueError, match="Road to Riches route needs a jump range"):
        rt.build_form("riches", {"source": "Colonia"}, None)
