"""Spansh station search: which station near a system sells a ship or offers a service.

Spansh (https://spansh.co.uk) keeps station data from EDDN and answers a POST at
/api/stations/search with filters, a reference system and a sort. The names it wants in the
`ships` filter are its own ("Python MkII", "Krait MkII"); kb/ships.yaml carries them as `spansh`.
Answers are cached for six hours because shipyards change slowly and the search costs Spansh a
query each time.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode

from openelite.sources.http import Cache

BASE = "https://spansh.co.uk"
SEARCH = f"{BASE}/api/stations/search"
SYSTEMS = f"{BASE}/api/systems/search"
BODIES = f"{BASE}/api/bodies/search"
TTL_STATES = 60 * 60
TTL = 6 * 60 * 60
TTL_MARKET = 30 * 60
CARRIER = "Drake-Class Carrier"

# Station types that are ordinary ports, so a fleet carrier parked for a week does not show as
# "the nearest shipyard" and then leave.
PORT_TYPES = [
    "Coriolis Starport", "Orbis Starport", "Ocellus Starport", "Dodec Starport", "Asteroid base",
    "Outpost", "Planetary Outpost", "Planetary Port", "Mega ship", "Settlement", "Surface Settlement",
    "Dockable Planet Station",
]


def field_filter(field: str, value: str) -> dict[str, Any]:
    """One station-search filter. `services` is a combined field: Spansh accepts
    {"services": {"value": [...]}} without error and ignores it, returning every station (checked
    live on 2026-12-17), so it gets the list-of-objects shape. Single-value fields such as
    `material_trader`, `technology_broker` and `ships` take {"value": [...]}."""
    if field == "services":
        return {field: [{"name": [value]}]}
    return {field: {"value": [value]}}


def _station(r: dict[str, Any], updated_field: str = "") -> dict[str, Any]:
    return {
        "station": r.get("name", ""),
        "system": r.get("system_name", ""),
        "distance_ly": round(float(r.get("distance") or 0.0), 1),
        "distance_ls": round(float(r.get("distance_to_arrival") or 0.0)),
        "type": r.get("type", ""),
        "large_pads": int(r.get("large_pads") or 0),
        "medium_pads": int(r.get("medium_pads") or 0),
        "small_pads": int(r.get("small_pads") or 0),
        "planetary": bool(r.get("is_planetary")),
        "carrier": r.get("type") == CARRIER,
        "economy": r.get("primary_economy") or "",
        "market_id": r.get("market_id"),
        "updated": (r.get(updated_field) if updated_field else None) or r.get("shipyard_updated_at") or r.get("updated_at") or "",
    }


def page_url(search_reference: str) -> str:
    """The Spansh results page for a search it has just answered, so the player can page on."""
    return f"{BASE}/stations/search/{search_reference}/1" if search_reference else f"{BASE}/stations"


def pad_fits(row: dict[str, Any], pad: str) -> bool:
    if pad == "L":
        return row["large_pads"] > 0
    if pad == "M":
        return row["large_pads"] + row["medium_pads"] > 0
    return True


def search(
    cache: Cache,
    reference_system: str,
    filters: dict[str, Any],
    sort: list[dict[str, Any]] | None = None,
    *,
    size: int = 10,
    pad: str = "",
    max_ls: int = 0,
    max_ly: float = 0,
    max_age_days: int = 0,
    age_field: str = "updated_at",
    carriers: bool = False,
    ttl: float = TTL,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Raw Spansh station results plus the response envelope (count, search_reference).

    Ports only unless `carriers`: a carrier parked for a week is a poor answer to "nearest". A
    medium pad has no single Spansh filter (a medium ship also fits a large-pad-only settlement),
    so medium is checked here on a larger page.
    """
    f = dict(filters)
    f["type"] = {"value": PORT_TYPES + ([CARRIER] if carriers else [])}
    if pad == "L":
        f["has_large_pad"] = {"value": True}
    if max_ls:
        f["distance_to_arrival"] = {"comparison": "<=>", "value": [0, int(max_ls)]}
    if max_ly:
        f["distance"] = {"min": "0", "max": str(max_ly)}
    if max_age_days:
        # Whole days, so the cache key (the payload) holds for the rest of the day.
        since = (datetime.now(UTC) - timedelta(days=int(max_age_days))).strftime("%Y-%m-%dT00:00:00Z")
        f[age_field] = {"comparison": "<=>", "value": [since, "2100-01-01T00:00:00Z"]}
    want = size * 3 if pad == "M" else size
    payload = {
        "filters": f,
        "sort": sort or [{"distance": {"direction": "asc"}}],
        "size": min(want, 50),
        "page": 0,
        "reference_system": reference_system,
    }
    data, at = cache.post_json(SEARCH, ttl, payload)
    env = {k: v for k, v in data.items() if k != "results"}
    env["fetched_at"] = at
    return list(data.get("results", []) or []), env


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
        "filters": {**field_filter("services", service), "type": {"value": PORT_TYPES}},
        "sort": [{"distance": {"direction": "asc"}}],
        "size": size,
        "page": 0,
        "reference_system": reference_system,
    }
    data, _ = cache.post_json(SEARCH, TTL, payload)
    return [_station(r) for r in data.get("results", []) or []]


def nearest_aligned(cache: Cache, allegiance: str, reference_system: str, size: int = 5) -> list[dict[str, Any]]:
    """Ordinary ports with a mission board whose controlling faction has `allegiance` (Federation,
    Empire, Alliance, Independent), nearest first, each with the faction's name: their missions are
    the ones that raise that superpower's navy rank."""
    payload = {
        "filters": {"allegiance": {"value": [allegiance]}, **field_filter("services", "Missions"), "type": {"value": PORT_TYPES}},
        "sort": [{"distance": {"direction": "asc"}}],
        "size": size,
        "page": 0,
        "reference_system": reference_system,
    }
    data, _ = cache.post_json(SEARCH, TTL, payload)
    return [{**_station(r), "faction": r.get("controlling_minor_faction") or "", "state": r.get("state") or ""}
            for r in data.get("results", []) or []]


def web_search_url(reference_system: str) -> str:
    """The Spansh station search page, for the player to refine a query by hand."""
    return f"{BASE}/stations"


def _since(days: int) -> dict[str, Any]:
    # Whole days, so the cache key (the payload) holds for the rest of the day.
    since = (datetime.now(UTC) - timedelta(days=int(days))).strftime("%Y-%m-%dT00:00:00Z")
    return {"comparison": "<=>", "value": [since, "2100-01-01T00:00:00Z"]}


def search_systems(
    cache: Cache, reference_system: str, filters: dict[str, Any], *, max_ly: float = 0, max_age_days: int = 0,
    size: int = 10, ttl: float = TTL_STATES,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Spansh system search, nearest first. Faction filters go in `minor_faction_presences` as a
    list of objects ({"state": [...], "allegiance": [...]}, both matched on the same faction);
    a {"value": ...} wrapper there returns nothing (checked live on 2026-12-17). `updated_at` is
    the last EDDN report for the system, which carries the faction states, so it is the age limit."""
    f = dict(filters)
    if max_ly:
        f["distance"] = {"min": "0", "max": str(max_ly)}
    if max_age_days:
        f["updated_at"] = _since(max_age_days)
    payload = {"filters": f, "sort": [{"distance": {"direction": "asc"}}], "size": min(size, 50), "page": 0, "reference_system": reference_system}
    data, at = cache.post_json(SYSTEMS, ttl, payload)
    env = {k: v for k, v in data.items() if k != "results"}
    env["fetched_at"] = at
    return list(data.get("results", []) or []), env


def search_bodies(
    cache: Cache, reference_system: str, filters: dict[str, Any], sort: list[dict[str, Any]], *, max_ly: float = 0,
    size: int = 10, ttl: float = TTL,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Spansh body search. A share range on `materials` is accepted and ignored (checked live on
    2026-12-17), so callers sort by the material's share instead and read it from each result."""
    f = dict(filters)
    if max_ly:
        f["distance"] = {"min": "0", "max": str(max_ly)}
    payload = {"filters": f, "sort": sort, "size": min(size, 50), "page": 0, "reference_system": reference_system}
    data, at = cache.post_json(BODIES, ttl, payload)
    env = {k: v for k, v in data.items() if k != "results"}
    env["fetched_at"] = at
    return list(data.get("results", []) or []), env


def system_bodies(cache: Cache, name: str, id64: int = 0) -> dict[str, list[dict[str, Any]]]:
    """The landable bodies of one system, heaviest first, and its stars, nearest the arrival point first. The system
    record (GET /api/system/{id64}) carries no gravity; the body search does (checked live on 2026-12-22)."""
    where: dict[str, Any] = {"system_id64": {"value": id64}} if id64 else {"system_name": {"value": [name]}}

    def rows(filters: dict[str, Any], sort: str, direction: str) -> list[dict[str, Any]]:
        payload = {"filters": {**where, **filters}, "sort": [{sort: {"direction": direction}}], "size": 200, "page": 0}
        data, _ = cache.post_json(BODIES, 24 * 60 * 60, payload)
        # Spansh ignores a filter it does not understand, so the system is checked again here.
        return [b for b in data.get("results") or []
                if (b.get("system_id64") == id64 if id64 else str(b.get("system_name") or "").lower() == name.lower())]

    return {"landable": [b for b in rows({"is_landable": {"value": True}}, "gravity", "desc") if b.get("is_landable")],
            "stars": [b for b in rows({"type": {"value": ["Star"]}}, "distance_to_arrival", "asc") if b.get("type") == "Star"]}


def systems_page_url(search_reference: str) -> str:
    return f"{BASE}/systems/search/{search_reference}/1" if search_reference else ""


def bodies_page_url(search_reference: str) -> str:
    return f"{BASE}/bodies/search/{search_reference}/1" if search_reference else ""


# Route plotters (checked live 2026-12-17). Each is a job: POST a form, get {"job": id}, then GET
# /api/results/{job}: 202 while it runs, 200 with `result` when done, 4xx with {"error": text}.
# Via systems go as repeated `via` fields; `via[]` is accepted and silently ignored.
ROUTE = f"{BASE}/api/route"
GENERIC_ROUTE = f"{BASE}/api/generic/route"
EXOBIOLOGY_ROUTE = f"{BASE}/api/exobiology/route"
RICHES_ROUTE = f"{BASE}/api/riches/route"
TRADE_ROUTE = f"{BASE}/api/trade/route"
TRADE_LOOPS = f"{BASE}/api/trade/loops"
ROUTE_URLS = {"neutron": ROUTE, "galaxy": GENERIC_ROUTE, "exobiology": EXOBIOLOGY_ROUTE, "riches": RICHES_ROUTE,
              "trade": TRADE_ROUTE, "loops": TRADE_LOOPS}
ROUTE_PAGES = {"neutron": "plotter", "galaxy": "exact-plotter", "exobiology": "exobiology", "riches": "riches",
               "trade": "trade", "loops": "milk-run"}
RESULTS = f"{BASE}/api/results/"


class SpanshError(Exception):
    pass


def queue_route(cache: Cache, kind: str, form: list[tuple[str, str]]) -> str:
    """Queue a neutron, galaxy plotter ("galaxy"), exobiology or Road to Riches ("riches") route and return the job id."""
    r = cache.live(
        "POST", ROUTE_URLS[kind],
        content=urlencode(form), headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.status_code >= 400 or not body.get("job"):
        raise SpanshError(body.get("error") or f"Spansh answered {r.status_code}")
    return str(body["job"])


def route_result(cache: Cache, job: str) -> dict[str, Any] | None:
    """The finished job, or None while it is still running."""
    r = cache.live("GET", RESULTS + job)
    if r.status_code == 202:
        return None
    try:
        body = r.json()
    except ValueError:
        body = {}
    if r.status_code >= 400 or body.get("status") == "error":
        raise SpanshError(body.get("error") or f"Spansh answered {r.status_code}")
    return body if body.get("state") == "completed" else None


def route_page_url(kind: str, job: str) -> str:
    return f"{BASE}/{ROUTE_PAGES[kind]}/results/{job}"


def system_landmarks(cache: Cache, id64: int) -> dict[str, list[dict[str, Any]]]:
    """Species other commanders found and shared, per body of a system: body name -> [{type, subtype, value,
    count}]. From the system record (GET /api/system/{id64}), cached a day; empty when Spansh does not know it."""
    try:
        data, _ = cache.get_json(f"{BASE}/api/system/{id64}", 24 * 60 * 60)
    except Exception:
        return {}
    rec = data.get("record") or data if isinstance(data, dict) else {}
    out: dict[str, list[dict[str, Any]]] = {}
    for b in rec.get("bodies") or []:
        marks = [m for m in b.get("landmarks") or [] if int(m.get("value") or 0) > 0]
        if marks and b.get("name"):
            out[b["name"]] = marks
    return out
