"""Finders: the nearest station with a service, the best place to buy or sell a commodity, and
where a module or ship is sold, all through the Spansh station search.

Every answer carries a link to the same search on Spansh (its saved-search page) so the player can
page through more results, and an Inara nearest-stations link where Inara has a code for the
service. Prices and stock come from EDDN uploads, so each row says how old its data is.
"""

from __future__ import annotations

import csv
from functools import lru_cache
from typing import Any
from urllib.parse import quote

from openelite.advisor.activities import ships_kb
from openelite.journal.state import CommanderState
from openelite.kb.loader import kb_dir, load
from openelite.kb.names import ship_name
from openelite.sources import spansh
from openelite.sources.http import Cache

MOUNT = {"Fixed": "Fixed", "Gimballed": "Gimbal", "Turreted": "Turret"}
INARA_NEAREST = "https://inara.cz/elite/nearest-stations/"


@lru_cache(maxsize=1)
def services() -> list[dict[str, Any]]:
    return list(load("finders").get("services", []))


def service(key: str) -> dict[str, Any] | None:
    return next((s for s in services() if s["key"] == key), None)


@lru_cache(maxsize=1)
def commodities() -> list[dict[str, Any]]:
    """Every market commodity (FDevIDs), rare goods included, sorted by name."""
    out: dict[str, dict[str, Any]] = {}
    base = kb_dir() / "vendor" / "fdevids"
    for fname, rare in (("commodity.csv", False), ("rare_commodity.csv", True)):
        path = base / fname
        if not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name = (row.get("name") or "").strip()
                if name and row.get("category") != "NonMarketable":
                    out[(row.get("symbol") or name).lower()] = {"symbol": (row.get("symbol") or "").lower(), "name": name, "category": row.get("category") or "", "rare": rare}
    return sorted(out.values(), key=lambda c: c["name"])


def commodity_name(symbol_or_name: str) -> str:
    key = (symbol_or_name or "").strip().lower()
    for c in commodities():
        if c["symbol"] == key or c["name"].lower() == key:
            return c["name"]
    return symbol_or_name.strip()


@lru_cache(maxsize=1)
def _outfitting() -> dict[str, dict[str, str]]:
    path = kb_dir() / "vendor" / "fdevids" / "outfitting.csv"
    out: dict[str, dict[str, str]] = {}
    if not path.exists():
        return out
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            sym = (row.get("symbol") or "").lower()
            # Odyssey gear rows reuse a few ship symbols; the ship module is the one sold in outfitting.
            if sym and not (sym in out and row.get("category") == "mercgear"):
                out[sym] = row
    return out


def module_label(symbol: str) -> str:
    row = _outfitting().get(symbol.lower())
    if not row:
        return symbol
    label = f"{row['name']} {row.get('class', '')}{row.get('rating', '')}".strip()
    return f"{label} ({row['mount'].lower()})" if row.get("mount") else label


def ships() -> list[dict[str, Any]]:
    """Every hull a shipyard can list, cheapest first, for the ship finder."""
    rows = [{"symbol": sym, "name": r.get("name", sym), "size": r.get("size", ""), "available": r.get("available", "")} for sym, r in ships_kb().items() if r.get("spansh")]
    return sorted(rows, key=lambda r: r["name"])


def pad_for(state: CommanderState) -> str:
    ship = state.current_ship
    row = ships_kb().get((ship.ship_type if ship else "") or "")
    return str(row.get("size") or "") if row else ""


def defaults(state: CommanderState) -> dict[str, Any]:
    ship = state.current_ship
    cargo = [
        {"symbol": sym, "name": state.cargo_names.get(sym) or commodity_name(sym), "count": n, "stolen": state.cargo_stolen.get(sym, 0)}
        for sym, n in sorted(state.cargo.items(), key=lambda kv: -kv[1])
        if n > 0
    ]
    return {
        "system": state.location.system,
        "pad": pad_for(state),
        "ship": ship_name(ship.ship_type, ship.ship_type_localised) if ship else "",
        "cargo": cargo,
    }


def _envelope(reference: str, rows: list[dict[str, Any]], env: dict[str, Any], inara: str = "") -> dict[str, Any]:
    return {
        "reference": reference,
        "count": int(env.get("count") or 0),
        "rows": rows,
        "fetched_at": env.get("fetched_at"),
        "spansh_url": spansh.page_url(str(env.get("search_reference") or "")),
        "inara_url": inara,
    }


def _inara(reference: str, code: str | None) -> str:
    url = f"{INARA_NEAREST}?ps1={quote(reference)}"
    return f"{url}&pa1%5B%5D={quote(code)}" if code else url


def _trim(rows: list[dict[str, Any]], pad: str, size: int) -> list[dict[str, Any]]:
    return [r for r in rows if spansh.pad_fits(r, pad)][:size]


def find_service(cache: Cache, key: str, reference: str, *, pad: str = "", max_ls: int = 0, carriers: bool = False, size: int = 10) -> dict[str, Any]:
    svc = service(key)
    if not svc:
        raise ValueError(f"No service called {key}")
    (field, value), = svc["spansh"].items()
    raw, env = spansh.search(cache, reference, spansh.field_filter(field, value), pad=pad, max_ls=max_ls, carriers=carriers, size=size)
    rows = _trim([spansh._station(r) for r in raw], pad, size)
    out = _envelope(reference, rows, env, _inara(reference, svc.get("inara")))
    out["service"] = svc
    return out


def find_commodity(
    cache: Cache, name: str, mode: str, reference: str, *, pad: str = "", max_ly: float = 0, max_ls: int = 0,
    max_age_days: int = 2, min_qty: int = 0, carriers: bool = False, size: int = 10,
) -> dict[str, Any]:
    """mode "sell": highest price paid, where demand is at least min_qty. mode "buy": lowest price
    asked, where supply is at least min_qty. Without max_ly the search covers the whole galaxy
    sorted by price, so a range is the usual choice."""
    if mode not in ("buy", "sell"):
        raise ValueError("mode is buy or sell")
    cname = commodity_name(name)
    qty_field = "demand" if mode == "sell" else "supply"
    filt = {"market": [{"name": cname, qty_field: {"comparison": "<=>", "value": [max(int(min_qty), 1), 1_000_000_000]}}]}
    sort = [{"market_sell_price" if mode == "sell" else "market_buy_price": [{"name": cname, "direction": "desc" if mode == "sell" else "asc"}]}]
    raw, env = spansh.search(
        cache, reference, filt, sort, pad=pad, max_ly=max_ly, max_ls=max_ls, max_age_days=max_age_days,
        age_field="market_updated_at", carriers=carriers, size=size, ttl=spansh.TTL_MARKET,
    )
    rows = []
    for r in raw:
        row = spansh._station(r, "market_updated_at")
        m = next((x for x in r.get("market") or [] if (x.get("commodity") or "").lower() == cname.lower()), None)
        if not m:
            continue
        row["price"] = int(m.get("sell_price" if mode == "sell" else "buy_price") or 0)
        row["quantity"] = int(m.get(qty_field) or 0)
        rows.append(row)
    out = _envelope(reference, _trim(rows, pad, size), env)
    out.update({"commodity": cname, "mode": mode})
    return out


def find_module(cache: Cache, symbol: str, reference: str, *, pad: str = "", carriers: bool = False, max_age_days: int = 0, size: int = 10) -> dict[str, Any]:
    row = _outfitting().get(symbol.lower())
    if not row:
        raise ValueError(f"No module called {symbol} in the FDevIDs list")
    filt: dict[str, Any] = {"name": [row["name"]]}
    if row.get("class"):
        filt["class"] = [row["class"]]
    if row.get("rating"):
        filt["rating"] = [row["rating"]]
    if row.get("mount") in MOUNT:
        filt["weapon_mode"] = [MOUNT[row["mount"]]]
    raw, env = spansh.search(
        cache, reference, {"modules": [filt]}, pad=pad, carriers=carriers, max_age_days=max_age_days,
        age_field="outfitting_updated_at", size=size,
    )
    rows = []
    for r in raw:
        st = spansh._station(r, "outfitting_updated_at")
        m = next((x for x in r.get("modules") or [] if (x.get("ed_symbol") or "").lower() == symbol.lower()), None)
        if not m:
            continue  # same name, class and rating but another variant (a pre-engineered one, say)
        st["price"] = int(m.get("price") or 0)
        rows.append(st)
    out = _envelope(reference, _trim(rows, pad, size), env)
    out.update({"module": symbol.lower(), "label": module_label(symbol)})
    return out


def find_ship(cache: Cache, ship_symbol: str, reference: str, *, pad: str = "", size: int = 10) -> dict[str, Any]:
    row = ships_kb().get(ship_symbol.lower())
    if not row or not row.get("spansh"):
        raise ValueError(f"No ship called {ship_symbol}")
    name = row["spansh"]
    raw, env = spansh.search(cache, reference, {"ships": {"value": [name]}}, pad=pad or str(row.get("size") or ""), size=size)
    rows = []
    for r in raw:
        st = spansh._station(r, "shipyard_updated_at")
        st["price"] = next((s.get("price") for s in r.get("ships") or [] if s.get("name") == name), None)
        rows.append(st)
    out = _envelope(reference, _trim(rows, pad or str(row.get("size") or ""), size), env)
    out.update({"ship": ship_symbol.lower(), "label": row.get("name", name), "available": row.get("available", "")})
    return out
