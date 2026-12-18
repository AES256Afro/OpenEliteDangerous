"""Routes: ship numbers for the plotters, the forms Spansh gets, polling, progress along the path."""

from __future__ import annotations

import json
from urllib.parse import parse_qsl

import httpx
import pytest

from openelite.advisor import routes as rt
from openelite.journal.state import CommanderState
from openelite.sources import spansh
from openelite.sources.http import USER_AGENT, Cache
from tests.test_state import make_state

CASPIAN_FSD = "int_hyperdrive_overcharge_size8_class5_overchargebooster_mkii"

NEUTRON_RESULT = {
    "status": "ok", "state": "completed", "job": "J1",
    "result": {
        "source_system": "Testland", "destination_system": "Farland", "distance": 300.0, "total_jumps": 4,
        "every_jump": [
            {"system": "Testland", "id64": 42, "x": 0, "y": 0, "z": 0, "distance_jumped": 0, "neutron_star": False},
            {"system": "Hop A", "id64": 100, "x": 60, "y": 0, "z": 0, "distance_jumped": 60, "neutron_star": False},
            {"system": "Neutron B", "id64": 101, "x": 110, "y": 0, "z": 0, "distance_jumped": 50, "neutron_star": True},
            {"system": "Achenar", "id64": 102, "x": 250, "y": 0, "z": 0, "distance_jumped": 140, "neutron_star": False},
            {"system": "Farland", "id64": 103, "x": 300, "y": 0, "z": 0, "distance_jumped": 50, "neutron_star": False},
        ],
        "system_jumps": [
            {"system": "Testland", "id64": 42, "x": 0, "y": 0, "z": 0, "distance_jumped": 0, "jumps": 0, "neutron_star": False},
            {"system": "Neutron B", "id64": 101, "x": 110, "y": 0, "z": 0, "distance_jumped": 110, "jumps": 2, "neutron_star": True},
            {"system": "Achenar", "id64": 102, "x": 250, "y": 0, "z": 0, "distance_jumped": 140, "jumps": 1, "neutron_star": False},
            {"system": "Farland", "id64": 103, "x": 300, "y": 0, "z": 0, "distance_jumped": 50, "jumps": 1, "neutron_star": False},
        ],
    },
}

GALAXY_RESULT = {
    "status": "ok", "state": "completed", "job": "J2",
    "result": {"jumps": [
        {"name": "Testland", "id64": "42", "x": 0, "y": 0, "z": 0, "distance": 0, "has_neutron": False, "is_scoopable": False, "must_refuel": False, "must_inject": 0, "fuel_in_tank": 32},
        {"name": "Scoop C", "id64": "200", "x": 40, "y": 0, "z": 0, "distance": 40, "has_neutron": False, "is_scoopable": True, "must_refuel": True, "must_inject": 0, "fuel_in_tank": 28},
        {"name": "Dark D", "id64": "201", "x": 80, "y": 0, "z": 0, "distance": 40, "has_neutron": False, "is_scoopable": False, "must_refuel": False, "must_inject": 0, "fuel_in_tank": 24},
    ]},
}


def caspian_state() -> CommanderState:
    st = make_state()
    st.apply({
        "timestamp": "2026-12-17T10:10:00Z", "event": "Loadout", "Ship": "explorer_nx", "ShipID": 49, "ShipName": "", "ShipIdent": "",
        "MaxJumpRange": 54.016, "CargoCapacity": 104, "UnladenMass": 1402.6, "FuelCapacity": {"Main": 192.0, "Reserve": 1.14},
        "Modules": [{"Slot": "FrameShiftDrive", "Item": CASPIAN_FSD, "On": True, "Priority": 0, "Health": 1.0, "Engineering": {
            "Engineer": "Felicity Farseer", "EngineerID": 300100, "BlueprintName": "FSD_LongRange", "BlueprintID": 1, "Level": 5, "Quality": 1.0,
            "Modifiers": [{"Label": "Mass", "Value": 184.0, "OriginalValue": 160.0, "LessIsGood": 1},
                          {"Label": "FSDOptimalMass", "Value": 5837.5, "OriginalValue": 4670.0, "LessIsGood": 0}]}}],
    })
    return st


class FakeSpansh:
    """Answers the plotter endpoints the way Spansh does, and records what was sent."""

    def __init__(self, result, running=0, permits=None, error=None):
        self.result, self.running, self.permits, self.error = result, running, permits or {}, error
        self.sent: list[httpx.Request] = []

    def __call__(self, req: httpx.Request) -> httpx.Response:
        self.sent.append(req)
        url = str(req.url)
        if req.method == "POST":
            if self.error:
                return httpx.Response(400, json={"error": self.error})
            return httpx.Response(200, json={"job": self.result["job"], "status": "queued"})
        if "/api/results/" in url:
            if self.running > 0:
                self.running -= 1
                return httpx.Response(202, json={"job": self.result["job"], "status": "queued"})
            return httpx.Response(200, json=self.result)
        if "edsm.net" in url:
            names = [v for k, v in req.url.params.multi_items() if k == "systemName[]"]
            return httpx.Response(200, json=[{"name": n, "requirePermit": n in self.permits, **({"permitName": self.permits[n]} if n in self.permits else {})} for n in names])
        return httpx.Response(404)


def cache_for(tmp_path, fake) -> Cache:
    c = Cache(tmp_path / "cache")
    c._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    return c


def test_ship_params_from_the_journal_match_the_live_check():
    st = caspian_state()
    p = rt.ship_params(st.ships[49])
    assert p is not None
    assert p["optimal_mass"] == 5837.5 and p["max_fuel_per_jump"] == 6.8
    assert p["fuel_multiplier"] == 0.011 and p["fuel_power"] == 2.5025
    assert p["base_mass"] == 1402.6 and p["tank_size"] == 192.0 and p["internal_tank_size"] == 1.14
    assert p["supercharge_multiplier"] == 6 and p["jump_range"] == 54.02
    # An ordinary SCO drive gets the usual x4 from a neutron star.
    assert rt.ship_params(make_state().ships[3])["supercharge_multiplier"] == 4
    ships = rt.ships(st)
    assert ships[0]["ship_id"] == 49 and ships[0]["current"]


def test_forms_for_both_plotters():
    st = caspian_state()
    params = rt.ship_params(st.ships[49])
    form = rt.build_form("neutron", {"source": "Testland", "destination": "Colonia", "via": ["Sol", " ", "Achenar"]}, params)
    assert ("range", "54.02") in form and ("supercharge_multiplier", "6") in form
    # Repeated `via` fields: Spansh silently ignores `via[]`.
    assert [v for k, v in form if k == "via"] == ["Sol", "Achenar"]
    g = dict(rt.build_form("galaxy", {"source": "Testland", "destination": "Sol", "cargo": 20, "use_injections": True}, params))
    assert g["source_system"] == "Testland" and g["optimal_mass"] == "5837.5" and g["base_mass"] == "1402.6"
    assert g["cargo"] == "20" and g["use_injections_when_required"] == "1" and g["refuel_every_scoopable"] == "1"
    assert g["algorithm"] == "beam" and g["supercharge_multiplier"] == "6"
    with pytest.raises(ValueError, match="frame shift drive"):
        rt.build_form("galaxy", {"source": "A", "destination": "B"}, None)
    with pytest.raises(ValueError, match="jump range"):
        rt.build_form("neutron", {"source": "A", "destination": "B"}, None)
    with pytest.raises(ValueError, match="start and a destination"):
        rt.build_form("neutron", {"source": "A", "destination": ""}, params)


def test_neutron_route_polls_politely_and_follows_jumps(tmp_path):
    fake = FakeSpansh(NEUTRON_RESULT, running=1, permits={"Achenar": "Achenar"})
    cache = cache_for(tmp_path, fake)
    store = rt.RouteStore(tmp_path / "route.json")
    st = caspian_state()
    store.start(cache, "neutron", {"source": "Testland", "destination": "Farland"}, rt.ship_params(st.ships[49]))
    post = fake.sent[0]
    assert post.headers["User-Agent"] == USER_AGENT
    assert post.headers["Content-Type"] == "application/x-www-form-urlencoded"
    assert ("from", "Testland") in parse_qsl(post.content.decode())

    store.refresh(cache, now=1000.0)  # 202: still running
    store.refresh(cache, now=1001.0)  # too soon: no request
    assert sum("/api/results/" in str(r.url) for r in fake.sent) == 1
    store.refresh(cache, now=1002.5)
    assert store.route["state"] == "ready"

    v = rt.view(st, store)["route"]
    assert [p["system"] for p in v["path"]] == ["Testland", "Hop A", "Neutron B", "Achenar", "Farland"]
    assert [p["waypoint"] for p in v["path"]] == [True, False, True, True, True]
    assert v["reached"] == 0 and v["next"] == 2 and v["jumps_left"] == 4 and v["on_route"]
    assert v["permits"] == {"achenar": "Achenar"}
    assert any("Permit needed for Achenar" in w for w in v["warnings"])
    assert any("does not plan fuel" in w for w in v["warnings"])
    assert v["spansh_url"] == "https://spansh.co.uk/plotter/results/J1"

    # Jumping to a path system moves the route on, also when the system between is skipped.
    st.apply({"timestamp": "2026-12-17T10:20:00Z", "event": "FSDJump", "StarSystem": "Neutron B", "SystemAddress": 101, "StarPos": [110, 0, 0], "JumpDist": 110, "FuelUsed": 2, "FuelLevel": 30})
    v = rt.view(st, store)["route"]
    assert v["reached"] == 2 and v["next"] == 3 and v["jumps_left"] == 2
    # Off the route: progress stays where it was.
    st.apply({"timestamp": "2026-12-17T10:25:00Z", "event": "FSDJump", "StarSystem": "Elsewhere", "SystemAddress": 999, "StarPos": [5, 5, 5], "JumpDist": 5, "FuelUsed": 1, "FuelLevel": 29})
    v = rt.view(st, store)["route"]
    assert v["reached"] == 2 and not v["on_route"]
    # Progress survives a restart.
    again = rt.RouteStore(tmp_path / "route.json")
    assert again.route["reached"] == 2 and again.route["state"] == "ready"
    paths = rt.map_path(again)
    assert [p["done"] for p in paths] == [True, True, True, False, False]


def test_galaxy_route_and_errors(tmp_path):
    fake = FakeSpansh(GALAXY_RESULT)
    cache = cache_for(tmp_path, fake)
    store = rt.RouteStore(tmp_path / "route.json")
    st = caspian_state()
    store.start(cache, "galaxy", {"source": "Testland", "destination": "Dark D"}, rt.ship_params(st.ships[49]))
    store.refresh(cache, now=10.0)
    r = rt.view(st, store)["route"]
    assert r["state"] == "ready" and r["total_jumps"] == 2 and r["distance"] == 80.0
    assert r["path"][1]["refuel"] and r["path"][1]["scoopable"] and r["path"][2]["scoopable"] is False
    assert r["path"][1]["id64"] == 200 and r["spansh_url"].endswith("/exact-plotter/results/J2")
    assert not any("does not plan fuel" in w for w in r["warnings"])

    # The same request again within a day reuses the job: no second POST to Spansh.
    posts = sum(x.method == "POST" for x in fake.sent)
    store.start(cache, "galaxy", {"source": "Testland", "destination": "Dark D"}, rt.ship_params(st.ships[49]))
    assert sum(x.method == "POST" for x in fake.sent) == posts and store.route["job"] == "J2"

    with pytest.raises(spansh.SpanshError, match="Could not find finishing system"):
        store.start(cache_for(tmp_path, FakeSpansh(GALAXY_RESULT, error="Could not find finishing system")), "neutron", {"source": "A", "destination": "Nowhere", "range": 40}, None)

    def gone(req):
        return httpx.Response(404, json={"error": "Unable to find route"})

    store.start(cache, "neutron", {"source": "A", "destination": "B", "range": 40}, None)
    store.refresh(cache_for(tmp_path, gone), now=100.0)
    assert store.route["state"] == "error" and store.route["error"] == "Unable to find route"
    assert all(v["job"] != store.route["job"] for v in store.jobs.values())
    store.clear()
    assert rt.view(st, store)["route"] is None and json.loads((tmp_path / "route.json").read_text()) == {}

