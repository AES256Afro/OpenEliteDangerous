"""The activities advisor: knowledge base integrity, ship picks, build gaps, near-you targets."""

from __future__ import annotations

import json

import httpx

from openelite.advisor.activities import (
    activities_index,
    activity_detail,
    activity_rows,
    comfort_kit,
    hull_cost,
    ships_kb,
)
from openelite.journal.state import CommanderState
from openelite.kb.loader import load, outfitting_names
from openelite.kb.modules import ships_db
from openelite.kb.names import SHIP_NAMES
from openelite.sources import spansh
from openelite.sources.http import Cache
from tests.test_state import EVENTS, make_state

KNOWN_DETECTORS = {
    "conflicts", "security", "states", "rings", "hotspots", "nav_beacon", "bio", "stars", "route", "unsold", "bounties",
    "bonds", "services", "vista", "missions", "powerplay", "carrier", "community", "thargoid_region", "suits",
}


def test_kb_ships_resolve():
    kb = ships_kb()
    assert len(kb) >= 45
    db = ships_db()
    for sym, row in kb.items():
        assert row.get("name") and row.get("maker") and row.get("size") in ("S", "M", "L"), sym
        assert row.get("roles"), sym
        if row.get("coriolis"):
            assert row["coriolis"] in db, f"{sym}: coriolis id {row['coriolis']} not in the vendored ship files"
        if not row.get("symbol_unverified"):
            assert sym in SHIP_NAMES, f"{sym} is not a known journal ship symbol"
        assert hull_cost(row) > 0
    # Every journal symbol the app names has a catalog row.
    for sym in SHIP_NAMES:
        assert sym in kb, f"{sym} missing from kb/ships.yaml"


def test_kb_activities_are_consistent():
    rows = activity_rows()
    keys = [a["key"] for a in rows]
    assert len(keys) == len(set(keys))
    # Exobiology is its own activity, not folded into exploration.
    assert "exobiology" in keys and "exploration" in keys
    kb = ships_kb()
    kit = comfort_kit()
    names = outfitting_names()
    for a in rows:
        assert a.get("title") and a.get("short") and a.get("what"), a["key"]
        assert set(a.get("near", [])) <= KNOWN_DETECTORS, a["key"]
        assert set(a.get("comfort", [])) <= set(kit), a["key"]
        assert a.get("steps") and len(a["steps"]) == 3, a["key"]
        assert a.get("tips") and a.get("dangers") and a.get("tools"), a["key"]
        assert {"budget", "mid", "meta"} & {s["tier"] for s in a["ships"]}, a["key"]
        for s in a["ships"]:
            assert s["symbol"].lower() in kb, f"{a['key']}: unknown ship {s['symbol']}"
            assert s["tier"] in ("budget", "mid", "meta", "comfort")
            assert len(s.get("build", [])) == 2 and s["build"][0] <= s["build"][1]
        for m in a.get("modules", []):
            for needle in m["any"]:
                assert needle.startswith(("int_", "hpt_")) and needle == needle.lower(), needle
        for t in a.get("tools", []):
            assert t["url"].startswith("https://")
    # The needles the fleet is judged by must match real module symbols (new 4.5 modules excepted).
    new_in_45 = {"hpt_manifestscanneutraliser", "hpt_scannerscrambler", "hpt_mining_volleyrepeater", "int_multidronecontrol_mining"}
    for a in rows:
        for m in a.get("modules", []):
            for needle in m["any"]:
                if needle in new_in_45:
                    continue
                assert any(needle in sym for sym in names), f"{a['key']}: {needle} matches no FDevIDs module"


def test_no_dashes_in_player_text():
    text = json.dumps(load("activities")) + json.dumps(load("ships"))
    assert "—" not in text and "–" not in text


def test_index_picks_and_near():
    st = make_state()
    idx = activities_index(st)
    assert idx["system"]["name"] == "Testland" and idx["system"]["here"]
    # High grade emissions come as display text (the page once called .join on it and broke).
    assert {"faction": "Test Blues", "materials": "Core Dynamics Composites, Proprietary Composites"} in idx["hge_here"]
    by_key = {c["key"]: c for c in idx["activities"]}
    # Combat is not blocked by the Corvette's rank requirement.
    assert by_key["combat"]["needs_ok"]
    assert by_key["combat"]["near_top"].startswith("Civil war")
    # The Mandalay is the explorer pick; the fuel scoop is fitted, the DSS is not.
    ex = by_key["exploration"]["pick"]
    assert ex and ex["name"] == "Wander" and ex["tier"] == "meta"
    assert "Detailed surface scanner" in ex["missing"] and "Fuel scoop" not in ex["missing"]
    # No combat hull owned: the index offers the cheapest meta hull.
    assert by_key["combat"]["pick"] is None and by_key["combat"]["buy"]["name"] == "Python Mk II"
    # Exobiology needs Odyssey, which this session has.
    assert by_key["exobiology"]["needs_ok"]


def test_detail_combat_here():
    st = make_state()
    d = activity_detail("combat", st)
    assert d is not None
    kinds = {n["kind"] for n in d["near"]}
    assert {"conflict", "security", "beacon", "vouchers", "services"} <= kinds
    voucher = next(n for n in d["near"] if n["kind"] == "vouchers")
    assert "120,000 Cr" in voucher["title"]
    tiers = d["tiers"]
    assert [t["tier"] for t in tiers] == sorted((t["tier"] for t in tiers), key=lambda t: {"budget": 0, "mid": 1, "meta": 2, "comfort": 3}[t])
    corvette = next(t for t in tiers if t["symbol"] == "federation_corvette")
    assert corvette["rank"] == {"track": "Federation", "name": "Rear Admiral", "have": "Post Commander", "met": False,
                                "path": "path/rank/Federation/12"}
    assert all(not t["owned"] for t in tiers)
    assert d["buy"] and d["buy"][0]["symbol"] == "python_nx" and d["buy"][0]["affordable_hull"] is False
    # Story options come through for the civil war.
    assert any(o["kind"] == "fight" for o in d["story_options"])


def test_detail_exploration_build_gap_and_comfort():
    st = make_state()
    d = activity_detail("exploration", st)
    p = d["pick"]
    assert p["links"] == {"ship": "ships/3", "engineering": "engineering/ship/3"}
    assert p["is_current"] and p["where"].startswith("Testland")
    fitted = {m["name"] for m in p["modules"] if m["have"]}
    assert fitted == {"Fuel scoop"}
    comfort = {c["key"]: c["have"] for c in p["comfort"]}
    assert comfort["scoop"] is True and comfort["sco"] is True and comfort["sca"] is False
    assert d["requirements"] == []


def test_rank_met_when_high_enough():
    st = CommanderState()
    for ev in EVENTS:
        if ev["event"] == "Rank":
            ev = {**ev, "Federation": 12, "Empire": 12}
        st.apply(ev)
    d = activity_detail("trading", st)
    cutter = next(t for t in d["tiers"] if t["symbol"] == "cutter")
    assert cutter["rank"]["met"] and cutter["rank"]["have"] == "Duke"


def test_pinned_system_from_edsm_shape():
    st = make_state()
    rec = {
        "source": "edsm", "system": "Elsewhere", "security": "Low", "population": 1000, "controlling_faction": "Far Co",
        "factions": [{"name": "Far Co", "allegiance": "Independent", "government": "Corporate", "influence": 0.6, "state": "None",
                      "active_states": ["Pirate Attack"], "pending_states": [], "recovering_states": [], "happiness": "", "my_reputation": 0.0, "is_squadron": False}],
        "conflicts": [], "here": False,
    }
    d = activity_detail("combat", st, sysrec=rec)
    assert d["system"] == {"name": "Elsewhere", "here": False, "security": "Low", "population": 1000, "controlling_faction": "Far Co", "source": "edsm"}
    kinds = [n["kind"] for n in d["near"]]
    assert "state" in kinds and "conflict" in kinds
    ring = next(n for n in activity_detail("mining", st, sysrec=rec)["near"] if n["kind"] == "ring")
    assert "your own scans" in ring["title"]


def test_buy_uses_shipyard_lookup_and_survives_failure():
    st = make_state()
    calls = []

    def yard(name, ref):
        calls.append((name, ref))
        return [{"station": "Garay Terminal", "system": "Deciat", "distance_ly": 0.0, "distance_ls": 62, "type": "Coriolis Starport", "large_pads": 9, "price": 67527361, "updated": "2026-12-17T21:08:19Z"}]

    d = activity_detail("combat", st, shipyard=yard)
    assert calls and calls[0] == ("Python MkII", "Testland")
    assert d["buy"][0]["where"][0]["station"] == "Garay Terminal"

    def broken(name, ref):
        raise httpx.ConnectError("offline")

    d = activity_detail("combat", st, shipyard=broken)
    assert d["buy"][0]["where"] == [] and "Spansh did not answer" in d["buy"][0]["where_error"]


def test_spansh_client_parses_results(tmp_path):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"count": 1, "results": [
            {"name": "Garay Terminal", "system_name": "Deciat", "distance": 0.0, "distance_to_arrival": 62.5, "type": "Coriolis Starport",
             "large_pads": 9, "market_id": 3229756160, "shipyard_updated_at": "2026-12-17T21:08:19Z",
             "ships": [{"name": "Anaconda", "price": 146969450}, {"name": "Python MkII", "price": 67527361}]},
        ]})

    cache = Cache(tmp_path)
    cache._client = httpx.Client(transport=httpx.MockTransport(handler))
    rows = spansh.nearest_shipyards(cache, "Python MkII", "Deciat")
    assert seen["body"]["filters"]["ships"]["value"] == ["Python MkII"]
    assert seen["body"]["reference_system"] == "Deciat"
    assert "Drake-Class Carrier" not in seen["body"]["filters"]["type"]["value"]
    assert rows == [{"station": "Garay Terminal", "system": "Deciat", "distance_ly": 0.0, "distance_ls": 62, "type": "Coriolis Starport",
                     "large_pads": 9, "medium_pads": 0, "small_pads": 0, "planetary": False, "carrier": False, "economy": "",
                     "market_id": 3229756160, "updated": "2026-12-17T21:08:19Z", "price": 67527361}]
    # Second call is served from the cache, no request made.
    cache._client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    assert spansh.nearest_shipyards(cache, "Python MkII", "Deciat") == rows


def test_material_places_use_names():
    from openelite.galaxy.map import kb_places
    from openelite.kb.loader import materials_by_symbol

    symbols = set(materials_by_symbol())
    places = [p for p in kb_places() if p["kind"] == "material"]
    assert places
    for p in places:
        assert not (set(p["detail"].replace(" and ", ", ").split(", ")) & symbols), p
    crash = next(p for p in places if p["name"] == "Crashed Anaconda sites")
    assert crash["detail"].startswith("Chemical Manipulators, Conductive Polymers")
