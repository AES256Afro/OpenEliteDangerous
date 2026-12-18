"""Station data in the builder: stored modules and what the docked station sells, from the journal's
Outfitting.json and Shipyard.json or from the companion API when those screens were not opened."""

from __future__ import annotations

from openelite.advisor import builder as bld
from openelite.journal.state import CommanderState

DOCK = {"timestamp": "2026-12-18T08:00:00Z", "event": "Docked", "StationName": "Jameson Memorial", "StationType": "Orbis",
        "StarSystem": "Shinrarta Dezhra", "SystemAddress": 3932277478106, "MarketID": 128666762,
        "StationServices": ["dock", "commodities", "outfitting", "shipyard"]}

CAPI_MARKET = {"id": 128666762, "name": "Jameson Memorial", "commodities": [
    {"name": "Gold", "locName": "Gold", "buyPrice": 47000, "stock": 120, "sellPrice": 46000, "demand": 1},
    {"name": "Tritium", "locName": "Tritium", "buyPrice": 0, "stock": 0, "sellPrice": 51000, "demand": 900}]}
CAPI_YARD = {"id": 128666762, "name": "Jameson Memorial",
             "modules": {"128064111": {"id": 128064111, "name": "Int_Hyperdrive_Size5_Class5", "cost": 5103950, "category": "module"}},
             "ships": {"shipyard_list": {"Python": {"id": 128049339, "name": "Python", "basevalue": 56978179}}, "unavailable_list": []}}


def docked() -> CommanderState:
    st = CommanderState()
    st.apply(DOCK)
    return st


def test_capi_fills_market_outfitting_and_shipyard_for_the_docked_station():
    st = docked()
    assert st.apply_capi_station(CAPI_MARKET, CAPI_YARD, "2026-12-18T08:01:00Z") == ["market", "outfitting", "shipyard"]
    assert st.market_stock_id == 128666762 and st.market_stock == {"gold": {"stock": 120, "price": 47000, "label": "Gold"}}
    assert st.outfitting_here["items"] == {"int_hyperdrive_size5_class5": 5103950} and st.outfitting_here["source"] == "capi"
    assert st.shipyard_here["ships"] == {"python": 56978179}
    # Another station's data, or undocked: nothing.
    other = docked()
    assert other.apply_capi_station({**CAPI_MARKET, "id": 1}, {**CAPI_YARD, "id": 1}, "") == []
    other.apply({"timestamp": "2026-12-18T08:05:00Z", "event": "Undocked", "StationName": "Jameson Memorial", "MarketID": 128666762})
    assert other.apply_capi_station(CAPI_MARKET, CAPI_YARD, "") == []


def test_journal_files_win_over_the_companion_api():
    st = docked()
    st.apply_companion("Outfitting.json", {"timestamp": "2026-12-18T08:00:30Z", "event": "Outfitting", "MarketID": 128666762, "StationName": "Jameson Memorial",
                                           "Items": [{"id": 128064111, "Name": "int_hyperdrive_size5_class5", "BuyPrice": 4900000}]})
    st.apply_companion("Shipyard.json", {"timestamp": "2026-12-18T08:00:40Z", "event": "Shipyard", "MarketID": 128666762, "StationName": "Jameson Memorial",
                                         "PriceList": [{"id": 128049339, "ShipType": "python", "ShipPrice": 55000000}]})
    assert st.apply_capi_station(CAPI_MARKET, CAPI_YARD, "") == ["market"]
    assert st.outfitting_here["items"]["int_hyperdrive_size5_class5"] == 4900000 and st.outfitting_here["source"] == "journal"

    w = bld.where(st)
    assert w["station"] == "Jameson Memorial" and w["sold_here"] == {"int_hyperdrive_size5_class5": 4900000}
    hull = next(h for h in bld.hulls(st) if h["symbol"] == "python")
    assert hull["sold_here"] == 55000000


def test_stored_modules_for_the_picker():
    st = docked()
    st.apply({"timestamp": "2026-12-18T08:02:00Z", "event": "StoredModules", "MarketID": 128666762, "StationName": "Jameson Memorial", "StarSystem": "Shinrarta Dezhra",
              "Items": [{"Name": "$int_hyperdrive_size5_class5_name;", "Name_Localised": "FSD", "StorageSlot": 1, "StarSystem": "Sol", "MarketID": 1, "BuyPrice": 5103950,
                         "Hot": False, "EngineerModifications": "FSD_LongRange", "Level": 5, "Quality": 1.0},
                        {"Name": "$int_fuelscoop_size5_class5_name;", "StorageSlot": 2, "InTransit": True}]})
    w = bld.where(st)
    assert w["stored"]["int_hyperdrive_size5_class5"][0] == {"system": "Sol", "in_transit": False, "engineered": True, "blueprint": "FSD_LongRange", "level": 5, "hot": False}
    assert w["stored"]["int_fuelscoop_size5_class5"][0]["in_transit"] is True
    assert w["sold_here"] == {}  # the outfitting screen was never read
