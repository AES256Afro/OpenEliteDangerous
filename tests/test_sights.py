"""Sights near you: EDAstro's GEC list fetched once and sorted by distance here, the filters, and the
relax card line from the copy on disk (no network)."""

from __future__ import annotations

import httpx

from openelite.advisor import sights
from openelite.advisor.tonight import tonight
from openelite.journal.state import CommanderState
from openelite.sources import edastro
from openelite.sources.http import USER_AGENT, Cache

POIS = [
    {"id": 254, "type": "Historical", "type2": "Inhabited System", "name": "The Solar System", "region": "Inner Orion Spur", "galMapSearch": "Sol",
     "coordinates": [0, 0, 0], "summary": "The birthplace of Humanity and the capital of the Federation. More text.", "rating": 7.68, "votes": 40,
     "poiUrl": "https://edastro.com/gec/view/254", "rare": False},
    {"id": 31, "type": "Planetary Features", "type2": "", "name": "Mitterand Hollow", "region": "Inner Orion Spur", "galMapSearch": "Ngalinn",
     "coordinates": [-20.0, 30.0, 40.0], "summary": "One of the great wonders of the galaxy.", "rating": 7.24, "votes": 30,
     "poiUrl": "https://edastro.com/gec/view/31", "rare": True},
    {"id": 99, "type": "Tourist Beacons", "type2": "", "name": "Low rated beacon", "region": "Inner Orion Spur", "galMapSearch": "Near",
     "coordinates": [-90.0, 36.0, 43.0], "summary": "Close but rated low.", "rating": 2.1, "votes": 3, "poiUrl": "https://edastro.com/gec/view/99"},
]


def cache_for(tmp_path, calls):
    def fake(req: httpx.Request) -> httpx.Response:
        if req.url.host == "www.edsm.net":
            return httpx.Response(200, json=[{"name": "Sol", "requirePermit": True, "permitName": "Sol"}, {"name": "Ngalinn", "requirePermit": False}])
        calls.append(str(req.url))
        return httpx.Response(200, json=POIS)

    c = Cache(tmp_path / "cache")
    c._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    return c


def commander_at(pos) -> CommanderState:
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T08:00:00Z", "event": "FSDJump", "StarSystem": "Herculis Sector LX-U b2-2", "SystemAddress": 1, "StarPos": pos})
    return st


def test_nearest_sights_with_filters(tmp_path):
    calls = []
    c = cache_for(tmp_path, calls)
    st = commander_at([-98.71875, 36.0625, 43.5])
    v = sights.view(c, st)
    assert [r["name"] for r in v["rows"]] == ["Low rated beacon", "Mitterand Hollow", "The Solar System"]
    assert v["rows"][1]["distance_ly"] == 79.0 and v["rows"][1]["url"] == "https://edastro.com/gec/view/31"
    assert "Inhabited System" in v["categories"] and v["attribution"] == edastro.ATTRIBUTION
    assert [r["permit"] for r in v["rows"]] == ["", "", "Sol"]
    assert [r["name"] for r in sights.view(c, st, min_rating=4)["rows"]] == ["Mitterand Hollow", "The Solar System"]
    assert [r["name"] for r in sights.view(c, st, category="Inhabited System")["rows"]] == ["The Solar System"]
    assert [r["name"] for r in sights.view(c, st, max_ly=100)["rows"]] == ["Low rated beacon", "Mitterand Hollow"]
    assert calls == [edastro.ALL]  # one download a day, however often the page asks


def test_relax_card_uses_the_copy_on_disk(tmp_path):
    calls = []
    c = cache_for(tmp_path, calls)
    st = commander_at([-98.71875, 36.0625, 43.5])
    assert sights.tonight_sight(c, st) is None and calls == []
    sights.view(c, st)
    # Sol is nearer than nothing else rated 4 here, but it needs a permit, so the card skips it.
    near_sol = commander_at([1.0, 1.0, 1.0])
    assert sights.tonight_sight(c, near_sol)["name"] == "Mitterand Hollow"
    s = sights.tonight_sight(c, st)
    assert s["name"] == "Mitterand Hollow"
    relax = next(card for card in tonight(st, sight=s) if card["key"] == "relax")
    assert "Nearest sight: Mitterand Hollow, 79 ly. One of the great wonders of the galaxy." in relax["lines"]
    assert relax["plot"] == ["Ngalinn"]


def test_sights_inside_the_map_sphere_become_markers():
    got = sights.map_markers(POIS, [-98.71875, 36.0625, 43.5], 100)
    assert [m["name"] for m in got] == ["Low rated beacon", "Mitterand Hollow"]
    m = got[1]
    assert m["kind"] == "sight" and m["system"] == "Ngalinn" and m["coords"] == [-20.0, 30.0, 40.0] and m["distance"] == 79.0
    assert m["detail"] == "Planetary Features · rated 7.2" and m["url"] == "https://edastro.com/gec/view/31"
    assert sights.map_markers(POIS, [0, 0, 0], 10)[0]["name"] == "The Solar System" and sights.map_markers([], [0, 0, 0], 50) == []
