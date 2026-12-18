"""Trade routes and loops: the start station from the journal, the forms Spansh expects, the results
(shapes from a live run near Sirius on 2026-12-18) and the job store, with no network."""

from __future__ import annotations

from urllib.parse import parse_qsl

import httpx
import pytest

from openelite.advisor import trade
from openelite.advisor.tonight import tonight
from openelite.sources.http import USER_AGENT, Cache
from tests.test_routes import caspian_state


def stop(station, system, ls, mid, at=1797539690):
    return {"station": station, "system": system, "distance_to_arrival": ls, "market_id": mid, "market_updated_at": at,
            "system_id64": 1, "x": 0, "y": 0, "z": 0}


ROUTE = [
    {"commodities": [
        {"amount": 397, "name": "Advanced Catalysers", "profit": 775, "total_profit": 307675,
         "source_commodity": {"buy_price": 2659, "supply": 397}, "destination_commodity": {"sell_price": 3434, "demand": 3742}},
        {"amount": 393, "name": "Advanced Medicines", "profit": 530, "total_profit": 208290,
         "source_commodity": {"buy_price": 1145, "supply": 5000}, "destination_commodity": {"sell_price": 1675, "demand": 1125}}],
     "cumulative_profit": 515965, "total_profit": 515965, "distance": 25.08,
     "source": stop("Stronghold Carrier", "Sirius", 958, 3930469633), "destination": stop("Mining Station 1", "LHS 3531", 210, 128118008, 1797518491)},
    {"commodities": [{"amount": 790, "name": "Silver", "profit": 300, "total_profit": 237000,
                      "source_commodity": {"buy_price": 33000, "supply": 9000}, "destination_commodity": {"sell_price": 33300, "demand": 9000}}],
     "cumulative_profit": 752965, "total_profit": 237000, "distance": 12.0,
     "source": stop("Mining Station 1", "LHS 3531", 210, 128118008, 1797518491), "destination": stop("Hickman City", "AD Leonis", 996, 4207646211)},
]

LOOPS = {"loops": [{"average_profit": 10351, "profit": 20701, "total_distance": 58.57, "hops": [
    {"commodity": {"name": "Silver", "profit": 15590, "source_commodity": {"buy_price": 33501, "supply": 1979},
                   "destination_commodity": {"sell_price": 49091, "demand": 444458}},
     "distance": 29.28, "profit": 15590, "source": stop("Katzenstein Dock", "36 Ophiuchi", 4216443, 3228939264, 1797568444),
     "destination": stop("Hickman City", "AD Leonis", 996, 4207646211, 1797484639)},
    {"commodity": {"name": "Bertrandite", "profit": 5111, "source_commodity": {"buy_price": 16400, "supply": 76734},
                   "destination_commodity": {"sell_price": 21511, "demand": 500}},
     "distance": 29.28, "profit": 5111, "source": stop("Hickman City", "AD Leonis", 996, 4207646211, 1797484639),
     "destination": stop("Katzenstein Dock", "36 Ophiuchi", 4216443, 3228939264, 1797568444)},
]}]}


def cache_for(tmp_path, fake) -> Cache:
    c = Cache(tmp_path / "cache")
    c._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    return c


def test_last_market_docked_at_and_the_start_station(tmp_path):
    st = caspian_state()
    st.apply({"timestamp": "2026-12-18T06:00:00Z", "event": "Docked", "StarSystem": "Sirius", "MarketID": 3930469633,
              "StationName": "Stronghold Carrier", "StationType": "MegaShip", "StationServices": ["dock", "commodities"]})
    assert trade.origin(None, st, "docked", "", "L")["market_id"] == 3930469633  # type: ignore[arg-type]
    st.apply({"timestamp": "2026-12-18T06:10:00Z", "event": "Undocked", "MarketID": 3930469633})
    with pytest.raises(ValueError):
        trade.origin(None, st, "docked", "", "L")  # type: ignore[arg-type]
    assert trade.origin(None, st, "last", "", "L")["station"] == "Stronghold Carrier"  # type: ignore[arg-type]
    # A construction site has no market to trade from, so it does not replace the last station.
    st.apply({"timestamp": "2026-12-18T06:20:00Z", "event": "Docked", "StarSystem": "Hopeful", "MarketID": 9, "StationName": "Orbital Construction Site: X",
              "StationType": "SpaceConstructionDepot", "StationServices": ["dock", "colonisationcontribution"]})
    assert st.last_dock["market_id"] == 3930469633
    v = trade.view(st, trade.TradeStore(tmp_path / "trade.json"))
    assert v["docked"] is None and v["last_dock"]["station"] == "Stronghold Carrier"


def test_forms_for_the_planner_and_the_loop_finder():
    info = {"ship": "Caspian", "cargo": 790, "laden_range": 30.0, "pad": "L"}
    start = {"market_id": 3930469633, "station": "Stronghold Carrier", "system": "Sirius"}
    f = dict(trade.build_form("trade", {"max_hops": 12, "max_ls": 5000, "max_age_days": 3, "avoid_loops": True}, start, info, 50_000_000))
    assert f["starting_market_id"] == "3930469633" and f["starting_capital"] == "50000000" and f["max_cargo"] == "790"
    assert f["max_hops"] == "10" and f["unique"] == "1" and f["requires_large_pad"] == "1"
    assert f["max_price_age"] == str(3 * 86400) and f["max_system_distance"] == "5000" and f["allow_player_owned"] == "0"
    g = dict(trade.build_form("loops", {"loop_size": 1, "within": 25}, start, info, 0))
    assert g["near_market_id"] == "3930469633" and g["loop_size"] == "2" and g["within"] == "25" and g["min_supply"] == "790"
    with pytest.raises(ValueError):
        trade.build_form("trade", {}, start, info, 0)
    with pytest.raises(ValueError):
        trade.build_form("loops", {}, start, {**info, "cargo": 0}, 1)


def test_route_and_loops_from_spansh_results():
    r = trade.normalise_trade(ROUTE, {"laden_range": 20.0})
    assert r["profit"] == 752965 and len(r["hops"]) == 2
    h = r["hops"][0]
    assert h["tonnes"] == 790 and h["cost"] == 397 * 2659 + 393 * 1145 and h["jumps"] == 2
    assert h["from"]["station"] == "Stronghold Carrier" and h["to"]["updated"] == "2026-12-17T14:41:31Z"
    assert r["jumps"] == 3 and r["oldest"] == "2026-12-17T14:41:31Z"

    lp = trade.normalise_loops(LOOPS, {"laden_range": 30.0, "cargo": 790, "credits": 20_000_000})["loops"][0]
    # Silver fills the hold; Bertrandite only sells 500 t at the far end.
    assert [h["load"] for h in lp["hops"]] == [790, 500]
    assert lp["per_loop"] == 15590 * 790 + 5111 * 500
    assert lp["capital"] == 33501 * 790 and lp["affordable"] is False and lp["jumps"] == 2


def test_store_polls_the_job_and_feeds_tonight(tmp_path):
    seen = []

    def fake(req: httpx.Request) -> httpx.Response:
        seen.append((req.method, req.url.path))
        if req.method == "POST":
            assert req.url.path == "/api/trade/route"
            assert dict(parse_qsl(req.content.decode()))["starting_market_id"] == "3930469633"
            return httpx.Response(202, json={"job": "J1", "status": "queued"})
        return httpx.Response(200, json={"state": "completed", "status": "ok", "result": ROUTE})

    cache = cache_for(tmp_path, fake)
    store = trade.TradeStore(tmp_path / "trade.json")
    info = {"ship": "Caspian", "cargo": 790, "laden_range": 20.0, "pad": "L"}
    start = {"market_id": 3930469633, "station": "Stronghold Carrier", "system": "Sirius"}
    form = trade.build_form("trade", {}, start, info, 50_000_000)
    store.start(cache, "trade", form, {**start, **info, "credits": 50_000_000})
    assert store.plan["spansh_url"] == "https://spansh.co.uk/trade/results/J1"
    store.refresh(cache, now=1e12)
    assert store.plan["state"] == "ready" and store.plan["result"]["profit"] == 752965
    # The same request within half an hour reuses the job, and the plan survives a restart.
    store.start(cache, "trade", form, {**start, **info, "credits": 50_000_000})
    assert [m for m, _ in seen].count("POST") == 1
    store.refresh(cache, now=2e12)
    again = trade.TradeStore(tmp_path / "trade.json")
    assert again.plan["result"]["hops"][0]["goods"][0]["name"] == "Advanced Catalysers"
    st = caspian_state()
    haul = next(c for c in tonight(st, trade.tonight_line(st, again)) if c["key"] == "haul")
    assert haul["view"] == "trade" and "752,965 Cr over 2 hops" in " ".join(haul["lines"])


def test_first_hop_checked_against_the_open_market(tmp_path):
    st = caspian_state()
    store = trade.TradeStore(tmp_path / "trade.json")
    store.plan = {"kind": "trade", "state": "ready", "created_at": 0, "meta": {}, "result": trade.normalise_trade(ROUTE, {"laden_range": 20.0})}
    assert trade.view(st, store)["live"] is None
    st.apply_companion("Market.json", {"MarketID": 3930469633, "Items": [
        {"Name": "$advancedcatalysers_name;", "Name_Localised": "Advanced Catalysers", "BuyPrice": 2700, "Stock": 300},
        {"Name": "$advancedmedicines_name;", "Name_Localised": "Advanced Medicines", "BuyPrice": 1100, "Stock": 4000}]})
    live = {g["name"]: g for g in trade.view(st, store)["live"]}
    assert live["Advanced Catalysers"] == {"name": "Advanced Catalysers", "planned": 2659, "price": 2700, "stock": 300, "short": True}
    assert live["Advanced Medicines"]["short"] is False


def test_a_session_that_starts_on_foot_in_a_station_knows_its_market():
    st = caspian_state()
    st.apply({"timestamp": "2026-12-17T13:33:00Z", "event": "Location", "Docked": False, "OnFoot": True, "StarSystem": "Herculis Sector LX-U b2-2",
              "Body": "Jacky Burns Memorial Fish Bar", "BodyType": "Station", "StationName": "Jacky Burns Memorial Fish Bar", "StationType": "Orbis",
              "MarketID": 4245010435})
    assert st.location.docked and st.last_dock["market_id"] == 4245010435
    st.apply({"timestamp": "2026-12-17T13:40:00Z", "event": "Embark", "SRV": False, "Taxi": False, "OnStation": True,
              "StationName": "Jacky Burns Memorial Fish Bar", "StationType": "Orbis", "MarketID": 4245010435, "StarSystem": "Herculis Sector LX-U b2-2"})
    assert st.last_dock["at"] == "2026-12-17T13:40:00Z"
