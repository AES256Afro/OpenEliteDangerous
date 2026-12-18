"""Mining hotspots: the Spansh ring search (no network), rings scanned here from the journal, and
minerals in the hold."""

from __future__ import annotations

import json

import httpx
import pytest

from openelite.advisor import mining
from openelite.journal.state import CommanderState
from openelite.sources.http import USER_AGENT, Cache


def ring(name, kind, signals, at="2026-12-05T03:55:49Z"):
    return {"name": name, "type": kind, "signals": [{"name": k, "count": v} for k, v in signals.items()], "signals_updated_at": at}


# Shapes from a live search near Herculis Sector LX-U b2-2 on 2026-12-18.
BODIES = {"count": 92, "search_reference": "REF", "results": [
    {"name": "Njulan 1", "system_name": "Njulan", "distance": 16.1, "distance_to_arrival": 968.2, "reserve_level": "Major",
     "rings": [ring("Njulan 1 A Ring", "Metal Rich", {"Monazite": 1, "Serendibite": 1}), ring("Njulan 1 B Ring", "Metal Rich", {"Monazite": 3, "Platinum": 1})]},
    {"name": "Ari Hesa A 6", "system_name": "Ari Hesa", "distance": 30.6, "distance_to_arrival": 2601, "reserve_level": "Major",
     "rings": [ring("Ari Hesa A 6 A Ring", "Metal Rich", {"Monazite": 3, "Painite": 1, "Platinum": 2}), ring("Ari Hesa A 6 B Ring", "Icy", {"Alexandrite": 2})]},
]}


def test_rings_with_enough_hotspots_of_the_mineral(tmp_path):
    sent = []

    def fake(req: httpx.Request) -> httpx.Response:
        sent.append(json.loads(req.content))
        return httpx.Response(200, json=BODIES)

    c = Cache(tmp_path / "cache")
    c._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    out = mining.hotspots(c, "Herculis Sector LX-U b2-2", "Platinum", reserves=["Pristine", "Major"], max_ly=60)
    f = sent[0]["filters"]
    assert f["ring_signals"] == [{"name": ["Platinum"], "comparison": "<=>", "value": [1, 100]}]
    assert f["reserve_level"] == {"value": ["Pristine", "Major"]} and f["distance"] == {"min": "0", "max": "60"}
    assert [(r["body"], r["ring"], r["count"]) for r in out["rows"]] == [("Njulan 1", "B Ring", 1), ("Ari Hesa A 6", "A Ring", 2)]
    assert out["rows"][1]["others"] == [("Monazite", 3), ("Painite", 1)]
    assert out["spansh_url"] == "https://spansh.co.uk/bodies/search/REF/1"
    # Spansh ignores the count range, so two or more is checked per ring here.
    two = mining.hotspots(c, "Herculis Sector LX-U b2-2", "Platinum", min_count=2, max_ly=60)
    assert [r["body"] for r in two["rows"]] == ["Ari Hesa A 6"] and sent[-1]["size"] == 50
    with pytest.raises(ValueError):
        mining.hotspots(c, "Sol", "Gold")


def test_rings_scanned_here_and_minerals_in_the_hold():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T08:00:00Z", "event": "Loadout", "Ship": "python", "ShipID": 3, "ShipName": "", "ShipIdent": "",
              "CargoCapacity": 192, "Modules": []})
    st.apply({"timestamp": "2026-12-18T08:01:00Z", "event": "Scan", "BodyName": "Tong 1", "BodyID": 5, "DistanceFromArrivalLS": 2239.7,
              "PlanetClass": "Icy body", "ReserveLevel": "MajorResources",
              "Rings": [{"Name": "Tong 1 A Ring", "RingClass": "eRingClass_MetalRich", "MassMT": 1, "InnerRad": 1, "OuterRad": 2}]})
    st.apply({"timestamp": "2026-12-18T08:05:00Z", "event": "SAASignalsFound", "BodyName": "Tong 1 A Ring", "BodyID": 6,
              "Signals": [{"Type": "Painite", "Type_Localised": "Painite", "Count": 4}, {"Type": "Monazite", "Count": 2}]})
    st.apply({"timestamp": "2026-12-18T09:00:00Z", "event": "Cargo", "Vessel": "Ship", "Count": 130,
              "Inventory": [{"Name": "painite", "Count": 120}, {"Name": "drones", "Count": 10}]})
    v = mining.view(st)
    assert v["scanned"] == [{"ring": "Tong 1 A Ring", "type": "Metal Rich", "reserve": "Major", "distance_ls": 2240,
                             "hotspots": [("Painite", 4), ("Monazite", 2)]}]
    assert v["in_hold"] == [{"name": "Painite", "count": 120}] and v["cargo"] == 192
