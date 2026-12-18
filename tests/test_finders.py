"""Finders: the Spansh payloads they send and how they read the answers (no network)."""

from __future__ import annotations

import json

import httpx

from openelite.advisor import finders as fd
from openelite.sources import spansh
from openelite.sources.http import Cache


def station(name, *, large=0, medium=0, small=0, typ="Coriolis Starport", **extra):
    return {
        "name": name, "system_name": "Testland", "distance": 4.25, "distance_to_arrival": 812.4, "type": typ,
        "large_pads": large, "medium_pads": medium, "small_pads": small, "market_id": hash(name) % 100000,
        "updated_at": "2026-12-17T10:00:00Z", **extra,
    }


def mock(results, sent):
    def handler(req: httpx.Request) -> httpx.Response:
        sent.append(json.loads(req.content))
        return httpx.Response(200, json={"count": 99, "search_reference": "ABC-123", "results": results})

    return handler


def cache_with(tmp_path, results, sent):
    c = Cache(tmp_path)
    c._client = httpx.Client(transport=httpx.MockTransport(mock(results, sent)))
    return c


def test_service_filters_and_links(tmp_path):
    sent: list = []
    c = cache_with(tmp_path, [station("Big Port", large=4, medium=8)], sent)
    out = fd.find_service(c, "trader-encoded", "Sol", pad="L", max_ls=5000)
    f = sent[0]["filters"]
    assert f["material_trader"] == {"value": ["Encoded"]}
    assert f["has_large_pad"] == {"value": True}
    assert f["distance_to_arrival"]["value"] == [0, 5000]
    assert spansh.CARRIER not in f["type"]["value"] and "Settlement" in f["type"]["value"]
    assert sent[0]["reference_system"] == "Sol"
    assert out["rows"][0]["station"] == "Big Port" and out["count"] == 99
    assert out["spansh_url"] == "https://spansh.co.uk/stations/search/ABC-123/1"
    assert out["inara_url"].endswith("ps1=Sol&pa1%5B%5D=25-12")
    fd.find_service(c, "vista", "Sol", carriers=True)
    # The list shape: Spansh ignores {"services": {"value": [...]}} and returns every station.
    assert sent[1]["filters"]["services"] == [{"name": ["Vista Genomics"]}]
    assert spansh.CARRIER in sent[1]["filters"]["type"]["value"]
    fd.find_service(c, "broker-guardian", "Sol")
    assert sent[2]["filters"]["technology_broker"] == {"value": ["Guardian"]}


def test_every_service_sends_a_shape_spansh_filters_on(tmp_path):
    sent: list = []
    c = cache_with(tmp_path, [], sent)
    for s in fd.services():
        fd.find_service(c, s["key"], "Sol")
        (field, value), = s["spansh"].items()
        got = sent[-1]["filters"][field]
        assert got == ([{"name": [value]}] if field == "services" else {"value": [value]}), s["key"]
    spansh.nearest_with_service(c, "Black Market", "Sol")
    assert sent[-1]["filters"]["services"] == [{"name": ["Black Market"]}]


def test_commodity_sell_reads_price_and_checks_medium_pads(tmp_path):
    sent: list = []
    gold = lambda price, demand: {"market": [{"commodity": "Gold", "sell_price": price, "buy_price": 0, "demand": demand, "supply": 0}], "market_updated_at": "2026-12-17T09:00:00Z"}  # noqa: E731
    rows = [
        station("Small Only", small=2, **gold(70000, 900)),
        station("Large Only Settlement", large=1, typ="Settlement", **gold(65000, 2000)),
        station("Outpost", medium=1, small=2, typ="Outpost", **gold(60000, 400)),
    ]
    c = cache_with(tmp_path, rows, sent)
    out = fd.find_commodity(c, "gold", "sell", "Sol", pad="M", max_ly=60, max_age_days=2, min_qty=300, size=2)
    p = sent[0]
    assert p["sort"] == [{"market_sell_price": [{"name": "Gold", "direction": "desc"}]}]
    assert p["filters"]["market"] == [{"name": "Gold", "demand": {"comparison": "<=>", "value": [300, 1_000_000_000]}}]
    assert p["filters"]["distance"] == {"min": "0", "max": "60"}
    since = p["filters"]["market_updated_at"]["value"][0]
    assert since.endswith("T00:00:00Z")  # whole days keep the cache key stable
    assert p["size"] == 6  # medium is checked locally on a larger page
    assert [r["station"] for r in out["rows"]] == ["Large Only Settlement", "Outpost"]
    assert out["rows"][0]["price"] == 65000 and out["rows"][0]["quantity"] == 2000
    assert out["rows"][0]["updated"] == "2026-12-17T09:00:00Z"
    fd.find_commodity(c, "Tritium", "buy", "Sol")
    assert sent[1]["sort"] == [{"market_buy_price": [{"name": "Tritium", "direction": "asc"}]}]
    assert "supply" in sent[1]["filters"]["market"][0]


def test_module_matches_the_exact_symbol(tmp_path):
    sent: list = []
    rows = [
        station("Has Variant", large=2, modules=[{"ed_symbol": "Hpt_Railgun_Fixed_Medium_Burst", "name": "Rail Gun", "class": 2, "rating": "B", "price": 1}]),
        station("Has It", large=2, modules=[{"ed_symbol": "Hpt_Railgun_Fixed_Medium", "name": "Rail Gun", "class": 2, "rating": "B", "price": 412800}]),
    ]
    c = cache_with(tmp_path, rows, sent)
    out = fd.find_module(c, "hpt_railgun_fixed_medium", "Sol")
    assert sent[0]["filters"]["modules"] == [{"name": ["Rail Gun"], "class": ["2"], "rating": ["B"], "weapon_mode": ["Fixed"]}]
    assert [r["station"] for r in out["rows"]] == ["Has It"] and out["rows"][0]["price"] == 412800
    assert out["label"] == "Rail Gun 2B (fixed)"


def test_ship_uses_the_spansh_name_and_hull_pad(tmp_path):
    sent: list = []
    c = cache_with(tmp_path, [station("Yard", large=3, medium=4, ships=[{"name": "Copperhead", "price": 73249727}])], sent)
    out = fd.find_ship(c, "mediumsmuggler01", "Sol")
    assert sent[0]["filters"]["ships"] == {"value": ["Copperhead"]}
    assert out["rows"][0]["price"] == 73249727 and out["label"] == "Copperhead"


def test_catalogs():
    keys = [s["key"] for s in fd.services()]
    assert len(keys) == len(set(keys)) and "trader-raw" in keys and "broker-guardian" in keys
    for s in fd.services():
        assert len(s["spansh"]) == 1 and s["what"].endswith(".")
    names = {c["name"] for c in fd.commodities()}
    assert {"Tritium", "Gold", "Painite"} <= names
    assert fd.commodity_name("tritium") == "Tritium"
    assert any(s["symbol"] == "mediumsmuggler01" for s in fd.ships())
