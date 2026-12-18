"""Colonisation: depots and claims from the journal, the depot view, market ranking (no network),
the alerts and the Tonight card."""

from __future__ import annotations

import json
from datetime import UTC, datetime

import httpx

from openelite.advisor import colonisation as colony
from openelite.advisor.alerts import AlertEngine
from openelite.advisor.tonight import tonight
from openelite.journal.state import CommanderState
from openelite.sources.http import Cache

SITE = 3958371586
SHIP = "$EXT_PANEL_ColonisationShip; Hope's Anchor"


def need(sym, label, required, provided):
    return {"Name": f"${sym}_name;", "Name_Localised": label, "RequiredAmount": required, "ProvidedAmount": provided, "Payment": 1000}


def depot_event(ts, provided_steel=2000, complete=False):
    return {"timestamp": ts, "event": "ColonisationConstructionDepot", "MarketID": SITE, "ConstructionProgress": 0.25,
            "ConstructionComplete": complete, "ConstructionFailed": False,
            "ResourcesRequired": [need("steel", "Steel", 6000, provided_steel), need("cmmcomposite", "CMM Composite", 4000, 0),
                                  need("water", "Water", 700, 700), need("titanium", "Titanium", 1500, 500)]}


def hauler() -> CommanderState:
    st = CommanderState()
    st.apply({"timestamp": "2026-12-15T09:00:00Z", "event": "Loadout", "Ship": "type9", "ShipID": 7, "ShipName": "", "ShipIdent": "",
              "CargoCapacity": 790, "Modules": []})
    st.apply({"timestamp": "2026-12-15T09:00:01Z", "event": "Cargo", "Vessel": "Ship", "Count": 600,
              "Inventory": [{"Name": "steel", "Count": 400}, {"Name": "titanium", "Count": 200}]})
    st.apply({"timestamp": "2026-12-15T10:00:00Z", "event": "Docked", "StarSystem": "Hopeful", "SystemAddress": 42, "MarketID": SITE,
              "StationName": SHIP, "StationType": "SurfaceStation", "StationServices": ["colonisationcontribution"]})
    st.apply(depot_event("2026-12-15T10:00:05Z"))
    return st


def test_depot_and_deliveries_from_the_journal():
    st = hauler()
    d = st.depots[SITE]
    assert (d.system, d.station, d.progress) == ("Hopeful", SHIP, 0.25)
    assert [(n.name, n.required, n.provided) for n in d.needs][:2] == [("steel", 6000, 2000), ("cmmcomposite", 4000, 0)]
    st.apply({"timestamp": "2026-12-15T10:01:00Z", "event": "ColonisationContribution", "MarketID": SITE,
              "Contributions": [{"Name": "$steel_name;", "Name_Localised": "Steel", "Amount": 400}]})
    assert d.mine == {"steel": 400} and "steel" not in st.cargo and st.cargo["titanium"] == 200
    assert next(n for n in d.needs if n.name == "steel").provided == 2400
    # Undocked, a later depot event for the same market keeps the names it learned while docked.
    st.apply({"timestamp": "2026-12-15T10:05:00Z", "event": "Undocked", "MarketID": SITE})
    st.apply(depot_event("2026-12-15T10:06:00Z", provided_steel=2400))
    assert st.depots[SITE].system == "Hopeful"

    # Finished sites go 14 days after their last update; open ones after 90.
    st.apply({"timestamp": "2026-12-15T11:00:00Z", "event": "ColonisationConstructionDepot", "MarketID": 1, "ConstructionProgress": 1.0,
              "ConstructionComplete": True, "ConstructionFailed": False, "ResourcesRequired": []})
    st.apply(depot_event("2027-01-02T10:00:00Z"))
    assert set(st.depots) == {SITE}


def test_claim_beacon_and_release():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-15T09:00:00Z", "event": "ColonisationSystemClaim", "StarSystem": "Hopeful", "SystemAddress": 42})
    st.apply({"timestamp": "2026-12-15T12:00:00Z", "event": "FSDJump", "StarSystem": "Hopeful", "SystemAddress": 42, "StarPos": [0, 0, 0]})
    st.apply({"timestamp": "2026-12-15T12:10:00Z", "event": "ColonisationBeaconDeployed"})
    c = colony.claim_view(st, datetime(2026, 12, 16, tzinfo=UTC))[0]
    assert c["beacon"] == "2026-12-15T12:10:00Z" and c["beacon_by"] is None
    assert c["port_by"] == "2027-01-12T09:00:00+00:00" and not c["built"]
    st.apply({"timestamp": "2026-12-16T09:00:00Z", "event": "ColonisationSystemClaimRelease", "StarSystem": "Hopeful", "SystemAddress": 42})
    assert st.claims == []


def test_depot_view_counts_the_hold_and_trips():
    st = hauler()
    v = colony.colonisation_view(st, datetime(2026, 12, 15, 11, tzinfo=UTC))
    d = v["depots"][0]
    assert d["station"] == "Colonisation Ship Hope's Anchor" and d["kind"] == "colonisation ship" and d["here"]
    assert [n["symbol"] for n in d["needs"]] == ["cmmcomposite", "steel", "titanium", "water"]
    assert (d["left"], d["in_hold"]) == (4000 + 4000 + 1000, 600)
    # 600 t aboard is one trip, then 8,400 t at 790 t a load.
    assert d["trips"] == 1 + 11
    assert d["opens_at"] is None

    st.apply(depot_event("2026-12-15T12:00:00Z", complete=True))
    d = colony.colonisation_view(st, datetime(2026, 12, 15, 13, tzinfo=UTC))["depots"][0]
    assert d["complete"] and d["opens_at"] == "2026-12-17T07:00:00+00:00"


def test_markets_rank_by_tonnes_covered(tmp_path):
    sent: list = []
    stock = {
        "Steel Works": [("Steel", 50000), ("Titanium", 300)],
        "Composite Hub": [("CMM Composite", 2500), ("Steel", 1000)],
        "Water Shop": [("Water", 9999)],
    }
    far = {"Steel Works": 12.0, "Composite Hub": 6.0, "Water Shop": 1.0}

    def handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        sent.append(body)
        want = body["filters"]["market"][0]["name"]
        results = [{"name": n, "system_name": "Near", "distance": far[n], "distance_to_arrival": 100, "type": "Coriolis Starport", "large_pads": 2,
                    "medium_pads": 2, "small_pads": 2, "market_id": i, "market_updated_at": "2026-12-15T08:00:00Z",
                    "market": [{"commodity": c, "supply": q, "buy_price": 900} for c, q in goods]}
                   for i, (n, goods) in enumerate(stock.items()) if any(c == want for c, _ in goods)]
        return httpx.Response(200, json={"count": len(results), "search_reference": "REF", "results": results})

    cache = Cache(tmp_path)
    cache._client = httpx.Client(transport=httpx.MockTransport(handler))
    st = hauler()
    out = colony.markets(cache, st, SITE, "Hopeful", max_ly=40)
    # One search per remaining need, largest first (ties keep the site's order); water is already delivered.
    assert [b["filters"]["market"][0]["name"] for b in sent] == ["Steel", "CMM Composite", "Titanium"]
    assert sent[0]["filters"]["has_large_pad"] == {"value": True} and sent[0]["reference_system"] == "Hopeful"
    assert [(r["station"], r["tonnes"], r["count"]) for r in out["rows"]] == [("Steel Works", 4300, 2), ("Composite Hub", 3500, 2)]
    assert out["left"] == 9000 and out["goods"] == 3
    assert out["rows"][0]["lacks"] == ["CMM Composite", "Titanium (only 300)"]
    assert out["rows"][1]["lacks"] == ["Titanium", "CMM Composite (only 2,500)", "Steel (only 1,000)"]


def test_alerts_and_tonight_card():
    st = hauler()
    st.apply({"timestamp": "2026-12-15T10:01:00Z", "event": "ColonisationContribution", "MarketID": SITE,
              "Contributions": [{"Name": "$steel_name;", "Amount": 400}]})
    st.apply({"timestamp": "2026-12-15T11:00:00Z", "event": "Undocked", "MarketID": SITE})
    st.apply({"timestamp": "2026-12-15T11:30:00Z", "event": "Docked", "StarSystem": "Near", "SystemAddress": 43, "MarketID": 777,
              "StationName": "Steel Works", "StationType": "Coriolis"})
    st.apply_companion("Market.json", {"MarketID": 777, "Items": [
        {"Name": "$steel_name;", "Name_Localised": "Steel", "Stock": 50000, "BuyPrice": 900},
        {"Name": "$gold_name;", "Name_Localised": "Gold", "Stock": 10, "BuyPrice": 40000},
        {"Name": "$water_name;", "Name_Localised": "Water", "Stock": 0, "BuyPrice": 300}]})
    eng = AlertEngine()
    a = eng.on_market(st)
    assert len(a) == 1 and a[0].title == "This market sells 1 of the goods Colonisation Ship Hope's Anchor needs"
    assert "Steel (3,600 t left, 50,000 in stock)" in a[0].detail

    ev = {"timestamp": "2026-12-15T12:00:00Z", "event": "ColonisationSystemClaim", "StarSystem": "Farther", "SystemAddress": 99}
    st.apply(ev)
    a = eng.on_event(ev, st)
    assert a[0].title == "Claimed Farther: deploy the beacon by 16 Dec 12:00 UTC" and a[0].severity == "warn"

    cards = tonight(st)
    card = next(c for c in cards if c["key"] == "colonisation")
    assert card["view"] == "colonisation"
    assert card["lines"][0].startswith("Claim on Farther: deploy the beacon before")
    assert "Colonisation Ship Hope's Anchor in Hopeful: 25% built, 8,600 t left" in card["lines"][1]


def test_no_mission_board_line_at_a_construction_site():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-15T09:00:00Z", "event": "Fileheader", "part": 1, "Odyssey": True, "gameversion": "4.2.0.0", "build": "r1"})
    st.apply({"timestamp": "2026-12-15T10:00:00Z", "event": "Docked", "StarSystem": "Hopeful", "MarketID": SITE, "StationName": SHIP,
              "StationType": "SurfaceStation", "StationServices": ["dock", "colonisationcontribution"]})
    onfoot = next(c for c in tonight(st) if c["key"] == "onfoot")
    assert not any("mission board" in x for x in onfoot["lines"])
    st.apply({"timestamp": "2026-12-15T11:00:00Z", "event": "Docked", "StarSystem": "Hopeful", "MarketID": 5, "StationName": "Port",
              "StationType": "Coriolis", "StationServices": ["dock", "missions", "commodities"]})
    onfoot = next(c for c in tonight(st) if c["key"] == "onfoot")
    assert any("mission board" in x for x in onfoot["lines"])


def test_carrier_cargo_from_the_companion_api(tmp_path):
    fc = tmp_path / "fleetcarrier.json"
    fc.write_text(json.dumps({"name": {"callsign": "X9X-99X", "vanityName": "48617070792048617573"}, "cargo": [
        {"commodity": "Steel", "qty": 3000, "stolen": False}, {"commodity": "Steel", "qty": 500, "stolen": False},
        {"commodity": "CMMComposite", "qty": 200, "stolen": False}, {"commodity": "Gold", "qty": 50, "stolen": True}]}), encoding="utf-8")
    carrier = colony.carrier_cargo(fc)
    assert carrier["name"] == "Happy Haus" and carrier["cargo"] == {"steel": 3500, "cmmcomposite": 200}
    st = hauler()
    v = colony.colonisation_view(st, datetime(2026, 12, 15, 11, tzinfo=UTC), carrier=carrier)
    d = v["depots"][0]
    by = {n["symbol"]: n for n in d["needs"]}
    # Steel: 4,000 left, 400 in the hold, so the carrier covers 3,500 of the other 3,600.
    assert by["steel"]["on_carrier"] == 3500 and by["cmmcomposite"]["on_carrier"] == 200 and by["water"]["on_carrier"] == 0
    assert d["on_carrier"] == 3700 and v["carrier"]["tonnes"] == 3700 and v["carrier"]["callsign"] == "X9X-99X"
    assert colony.carrier_cargo(tmp_path / "missing.json") is None


def test_hidden_sites(tmp_path):
    st = hauler()
    h = colony.Hidden(tmp_path / "colonisation_hidden.json")
    assert h.get() == set()
    h.set(SITE, True)
    v = colony.colonisation_view(st, datetime(2026, 12, 15, 11, tzinfo=UTC), hidden=h.get())
    assert v["depots"] == [] and v["hidden"] == 1
    v = colony.colonisation_view(st, datetime(2026, 12, 15, 11, tzinfo=UTC), hidden=h.get(), show_hidden=True)
    assert v["depots"][0]["hidden"] is True
    assert h.set(SITE, False) == set()
