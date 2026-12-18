"""The offline populated bubble: building it from EDSM's dump lines, reading it back, and the lookup that falls
back to it when EDSM cannot be reached."""

from __future__ import annotations

import gzip
import json

import httpx

from openelite.galaxy.bubble import Bubble, build
from openelite.galaxy.map import EdsmLookup, map_data
from openelite.journal.state import CommanderState
from openelite.sources.http import USER_AGENT, Cache

DUMP = [
    {"id": 1, "name": "Sol", "coords": {"x": 0, "y": 0, "z": 0}, "allegiance": "Federation", "government": "Democracy", "state": "None",
     "economy": "Refinery", "security": "High", "population": 22780919531, "controllingFaction": {"name": "Mother Gaia"},
     "bodies": [{"name": "Sol", "subType": "G (White-Yellow) Star", "isMainStar": True, "isScoopable": True}], "stations": [{"name": "Abraham Lincoln"}]},
    {"id": 2, "name": "Alpha Centauri", "coords": {"x": 3.03125, "y": -0.09375, "z": 3.15625}, "allegiance": "Independent", "government": "Corporate",
     "state": "Boom", "economy": "Tourism", "security": "Low", "population": 0, "controllingFaction": {"name": "Hutton Orbital Truckers"}, "bodies": []},
    {"id": 3, "name": "Far Away", "coords": {"x": 500, "y": 0, "z": 0}, "allegiance": "Empire", "government": "Patronage", "economy": "Agriculture",
     "security": "Medium", "population": 1000, "controllingFaction": {"name": "Someone"}},
    {"id": 4, "name": "No Coordinates"},
]


def _dump(tmp_path, rows=DUMP):
    lines = "[\n" + ",\n".join(json.dumps(r) for r in rows) + "\n]\n"
    p = tmp_path / "dump.json.gz"
    p.write_bytes(gzip.compress(lines.encode()))
    return p


def test_build_and_read_back(tmp_path):
    out = tmp_path / "bubble.json.gz"
    assert build(_dump(tmp_path), out, "Fri, 18 Dec 2026 06:07:02 GMT") == 3
    b = Bubble([out])
    info = b.info()
    assert info["systems"] == 3 and info["source_date"].startswith("Fri") and not info["packaged"]
    assert b.coords(["sol", "ALPHA CENTAURI", "nowhere"]) == {"sol": [0, 0, 0], "alpha centauri": [3.03125, -0.09375, 3.15625]}
    near = b.sphere("Sol", 10)
    assert [s["name"] for s in near] == ["Sol", "Alpha Centauri"]
    sol = near[0]
    assert sol["information"]["faction"] == "Mother Gaia" and sol["information"]["population"] == 22780919531
    assert sol["primaryStar"] == {"type": "G (White-Yellow) Star", "isScoopable": True} and sol["offline"]
    assert near[1]["information"]["factionState"] == "Boom" and near[1]["primaryStar"]["type"] == ""
    assert b.sphere_at([499, 0, 0], 5)[0]["name"] == "Far Away"
    # An uncompressed dump builds the same.
    raw = tmp_path / "dump.json"
    raw.write_bytes(gzip.decompress(_dump(tmp_path).read_bytes()))
    assert build(raw, tmp_path / "b2.json.gz") == 3


def test_newest_copy_wins_and_missing_is_harmless(tmp_path):
    a, b = tmp_path / "a.json.gz", tmp_path / "b.json.gz"
    build(_dump(tmp_path), a)
    data = json.loads(gzip.decompress(a.read_bytes()))
    data["built"] = "2000-01-01T00:00:00Z"
    b.write_bytes(gzip.compress(json.dumps(data).encode()))
    assert Bubble([b, a]).info()["path"] == str(a)
    assert Bubble([tmp_path / "missing.json.gz"]).info() is None
    assert Bubble([tmp_path / "missing.json.gz"]).sphere("Sol", 10) == []


def _offline_cache(tmp_path) -> Cache:
    cache = Cache(tmp_path / "http")

    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("offline", request=request)

    cache._client = httpx.Client(transport=httpx.MockTransport(down), headers={"User-Agent": USER_AGENT})
    return cache


def test_map_falls_back_to_the_offline_copy(tmp_path):
    out = tmp_path / "bubble.json.gz"
    build(_dump(tmp_path), out)
    lookup = EdsmLookup(_offline_cache(tmp_path), Bubble([out]))
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T10:00:00Z", "event": "Location", "StarSystem": "Sol", "SystemAddress": 10477373803, "StarPos": [0, 0, 0]})
    data = map_data(st, lookup, None, 20)
    assert data["offline"] and [s["name"] for s in data["systems"]] == ["Sol", "Alpha Centauri"]
    assert data["systems"][0]["scoopable"] and data["systems"][0]["faction"] == "Mother Gaia"
    # Out in the black the name is unknown offline, so the sphere is taken around the journal's coordinates.
    st.apply({"timestamp": "2026-12-18T10:05:00Z", "event": "FSDJump", "StarSystem": "Deep Space", "SystemAddress": 5, "StarPos": [2, 0, 2]})
    deep = map_data(st, lookup, None, 5)
    assert deep["center"]["name"] == "Deep Space" and [s["name"] for s in deep["systems"]] == ["Alpha Centauri", "Sol"]
    # Populated systems get coordinates without a request.
    assert lookup.coords(["Sol", "Unknown"]) == {"sol": [0, 0, 0]}
