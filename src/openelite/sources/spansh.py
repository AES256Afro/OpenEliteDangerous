"""Spansh station search: which station near a system sells a ship or offers a service.

Spansh (https://spansh.co.uk) keeps station data from EDDN and answers a POST at
/api/stations/search with filters, a reference system and a sort. The names it wants in the
`ships` filter are its own ("Python MkII", "Krait MkII"); kb/ships.yaml carries them as `spansh`.
Answers are cached for six hours because shipyards change slowly and the search costs Spansh a
query each time.
"""

from __future__ import annotations

from typing import Any

from openelite.sources.http import Cache

BASE = "https://spansh.co.uk"
SEARCH = f"{BASE}/api/stations/search"
TTL = 6 * 60 * 60

# Station types that are ordinary ports, so a fleet carrier parked for a week does not show as
# "the nearest shipyard" and then leave.
PORT_TYPES = [
    "Coriolis Starport", "Orbis Starport", "Ocellus Starport", "Dodec Starport", "Asteroid base",
    "Outpost", "Planetary Outpost", "Planetary Port", "Mega ship",
]


def _station(r: dict[str, Any]) -> dict[str, Any]:
    return {
        "station": r.get("name", ""),
        "system": r.get("system_name", ""),
        "distance_ly": round(float(r.get("distance") or 0.0), 1),
        "distance_ls": round(float(r.get("distance_to_arrival") or 0.0)),
        "type": r.get("type", ""),
        "large_pads": int(r.get("large_pads") or 0),
        "market_id": r.get("market_id"),
        "updated": r.get("shipyard_updated_at") or r.get("updated_at") or "",
    }


def nearest_shipyards(cache: Cache, spansh_ship: str, reference_system: str, size: int = 3) -> list[dict[str, Any]]:
    """Ordinary ports selling `spansh_ship`, nearest first, each with the price Spansh last saw."""
    payload = {
        "filters": {"ships": {"value": [spansh_ship]}, "type": {"value": PORT_TYPES}},
        "sort": [{"distance": {"direction": "asc"}}],
        "size": size,
        "page": 0,
        "reference_system": reference_system,
    }
    data, _ = cache.post_json(SEARCH, TTL, payload)
    out = []
    for r in data.get("results", []) or []:
        row = _station(r)
        price = None
        for s in r.get("ships") or []:
            if (s.get("name") or "") == spansh_ship:
                price = s.get("price")
                break
        row["price"] = price
        out.append(row)
    return out


def nearest_with_service(cache: Cache, service: str, reference_system: str, size: int = 3) -> list[dict[str, Any]]:
    """Ordinary ports offering `service` (a Spansh service name such as "Material Trader",
    "Technology Broker", "Vista Genomics", "Black Market", "Frontline Solutions", "Shipyard")."""
    payload = {
        "filters": {"services": {"value": [service]}, "type": {"value": PORT_TYPES}},
        "sort": [{"distance": {"direction": "asc"}}],
        "size": size,
        "page": 0,
        "reference_system": reference_system,
    }
    data, _ = cache.post_json(SEARCH, TTL, payload)
    return [_station(r) for r in data.get("results", []) or []]


def web_search_url(reference_system: str) -> str:
    """The Spansh station search page, for the player to refine a query by hand."""
    return f"{BASE}/stations"
