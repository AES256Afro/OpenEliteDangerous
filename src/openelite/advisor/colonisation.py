"""Colonisation depots: what each construction site still needs, what is in the hold for it, the
trips left in the current ship, and which markets near the site sell the most of the rest.

Depot figures come from the journal: ColonisationConstructionDepot (written every 15 seconds while
docked at a site, so a site shows here once you have docked there) and ColonisationContribution.
Claim timings are from the wiki's System Colonisation page: the beacon must go up within 24 hours
of the claim and the primary port must be finished within four weeks, or the claim is revoked and
the goods are lost. Frontier's own guide says only "a fixed period", so the dates are approximate.

Carrier cargo comes from the companion API's /fleetcarrier answer (saved at each Pull): the journal
logs transfers to and from a carrier but never the whole hold, so it cannot be rebuilt from events.
"""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from openelite.advisor.finders import commodity_name, pad_for
from openelite.advisor.powerplay import cycle_bounds
from openelite.journal.state import CommanderState, Depot, _commodity
from openelite.sources import spansh
from openelite.sources.capi import carrier_name
from openelite.sources.http import Cache

BEACON_HOURS = 24
PRIMARY_DAYS = 28
SHIP_PREFIX = "$EXT_PANEL_ColonisationShip"
MARKET_GOODS = 5  # Spansh searches per "find markets": the five largest needs


def _when(ts: str) -> datetime | None:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(UTC)
    except (ValueError, AttributeError):
        return None


def _epoch(ts: str) -> float:
    t = _when(ts)
    return t.timestamp() if t else 0.0


def _day_time(iso: str) -> str:
    t = _when(iso)
    return f"{t.day} {t:%b %H:%M}" if t else ""


def _spansh_name(symbol: str, label: str) -> str:
    """The market name Spansh uses: FDevIDs' name for the symbol, else the journal's own label."""
    name = commodity_name(symbol)
    return name if name.lower() != symbol.lower() else (label or symbol)


def station_label(name: str) -> str:
    """"$EXT_PANEL_ColonisationShip; Schroter's Progress" -> "Colonisation Ship Schroter's Progress"."""
    if name.startswith(SHIP_PREFIX):
        rest = name.split(";", 1)[1].strip() if ";" in name else ""
        return f"Colonisation Ship {rest}".strip()
    return name


def _kind(d: Depot) -> str:
    if d.station.startswith(SHIP_PREFIX):
        return "colonisation ship"
    if d.station_type == "PlanetaryConstructionDepot" or d.station.lower().startswith("planetary construction site"):
        return "surface site"
    return "orbital site"


def _name(need_name: str, label: str) -> str:
    return label or commodity_name(need_name)


def carrier_cargo(path: Path) -> dict[str, Any] | None:
    """The carrier's hold from the last companion API pull: {name, callsign, at, cargo: {commodity: tonnes}}."""
    try:
        fc = json.loads(path.read_text(encoding="utf-8"))
        at = datetime.fromtimestamp(path.stat().st_mtime, UTC).isoformat()
    except (OSError, ValueError):
        return None
    if not isinstance(fc, dict):
        return None
    name = fc.get("name") if isinstance(fc.get("name"), dict) else {}
    cargo: dict[str, int] = {}
    for c in fc.get("cargo") or []:
        if isinstance(c, dict) and c.get("commodity") and not c.get("stolen"):
            k = _commodity(c["commodity"])
            cargo[k] = cargo.get(k, 0) + int(c.get("qty") or 0)
    return {"name": carrier_name(name.get("vanityName")), "callsign": name.get("callsign", ""), "at": at, "cargo": cargo}


def depot_view(state: CommanderState, d: Depot, now: datetime, carrier: dict[str, int] | None = None) -> dict[str, Any]:
    carrier = carrier or {}
    ship = state.current_ship
    cap = ship.cargo_capacity if ship else 0
    rows = []
    for n in d.needs:
        left = max(0, n.required - n.provided)
        held = min(left, state.cargo.get(n.name, 0)) if left else 0
        rows.append({
            "symbol": n.name, "name": _name(n.name, n.label), "required": n.required, "provided": n.provided, "left": left,
            "in_hold": held, "mine": d.mine.get(n.name, 0), "on_carrier": min(left - held, carrier.get(n.name, 0)) if left else 0,
        })
    rows.sort(key=lambda r: (r["left"] == 0, -r["left"], r["name"]))
    left = sum(r["left"] for r in rows)
    total = sum(r["required"] for r in rows)
    in_hold = sum(r["in_hold"] for r in rows)
    on_carrier = sum(r["on_carrier"] for r in rows)
    out: dict[str, Any] = {
        "market_id": d.market_id, "system": d.system, "station": station_label(d.station) or f"Market {d.market_id}", "kind": _kind(d),
        "progress": round(d.progress, 4), "complete": d.complete, "failed": d.failed, "updated": d.updated, "first_seen": d.first_seen,
        "needs": rows, "left": left, "total": total, "in_hold": in_hold, "on_carrier": on_carrier, "mine": sum(d.mine.values()), "last_delivery": d.last_delivery,
        "cargo_capacity": cap, "trips": math.ceil((left - in_hold) / cap) + (1 if in_hold else 0) if cap and left else 0,
        "here": state.location.docked and state.location.market_id == d.market_id,
        "opens_at": None,
    }
    done = _when(d.completed_at)
    if d.complete and done:
        # Services start at the first weekly turn after the last delivery (wiki).
        _, turn = cycle_bounds(done)
        out["opens_at"] = turn.isoformat() if turn > now else None
    return out


def claim_view(state: CommanderState, now: datetime) -> list[dict[str, Any]]:
    out = []
    for c in state.claims:
        at = _when(c.claimed)
        if not at or now - at > timedelta(days=PRIMARY_DAYS + 7):
            continue
        built = any(d.complete and d.system == c.system and _kind(d) == "colonisation ship" for d in state.depots.values())
        out.append({
            "system": c.system, "claimed": c.claimed, "beacon": c.beacon or None,
            "beacon_by": None if c.beacon else (at + timedelta(hours=BEACON_HOURS)).isoformat(),
            "port_by": None if built else (at + timedelta(days=PRIMARY_DAYS)).isoformat(),
            "built": built,
        })
    return out


class Hidden:
    """Sites the commander hid from the page (docked once, not hauling for them), by market id."""

    def __init__(self, path: Path):
        self.path = path

    def get(self) -> set[int]:
        try:
            return {int(x) for x in json.loads(self.path.read_text(encoding="utf-8"))}
        except (OSError, ValueError, TypeError):
            return set()

    def set(self, market_id: int, hidden: bool) -> set[int]:
        ids = self.get()
        (ids.add if hidden else ids.discard)(int(market_id))
        self.path.write_text(json.dumps(sorted(ids)), encoding="utf-8")
        return ids


def colonisation_view(state: CommanderState, now: datetime | None = None, carrier: dict[str, Any] | None = None,
                      hidden: set[int] | None = None, show_hidden: bool = False) -> dict[str, Any]:
    now = now or datetime.now(UTC)
    hidden = hidden or set()
    depots = [depot_view(state, d, now, (carrier or {}).get("cargo")) for d in state.depots.values()]
    for d in depots:
        d["hidden"] = d["market_id"] in hidden
    hidden_count = sum(1 for d in depots if d["hidden"])
    if not show_hidden:
        depots = [d for d in depots if not d["hidden"]]
    # Sites you are hauling for first, then the one you are docked at, then by last update.
    depots.sort(key=lambda d: (d["complete"] or d["failed"], not (d["mine"] or d["here"]), -_epoch(d["updated"])))
    ship = state.current_ship
    fc = {k: carrier[k] for k in ("name", "callsign", "at")} | {"tonnes": sum(carrier["cargo"].values())} if carrier else None
    return {"depots": depots, "claims": claim_view(state, now), "pad": pad_for(state), "ship_cargo": ship.cargo_capacity if ship else 0, "carrier": fc,
            "hidden": hidden_count}


def markets(cache: Cache, state: CommanderState, market_id: int, reference: str, *, max_ly: float = 40, max_age_days: int = 7) -> dict[str, Any]:
    """Stations near `reference` ranked by how many tonnes of the site's remaining needs they stock.

    Spansh's market filter with several goods returns only stations that sell all of them, so this
    runs one search per large need and scores every station found against the whole list (each
    result carries its full market). Stations that cover the same tenth of the list are ordered by
    how many of the goods they stock (each missing good is another stop), then by distance, so a
    near station is not beaten by a far one for a few tonnes more."""
    d = state.depots.get(market_id)
    if not d:
        raise ValueError("That site is not in the journal; dock there once so the game writes what it needs.")
    need = {n.name: max(0, n.required - n.provided) for n in d.needs}
    need = {k: v for k, v in need.items() if v}
    if not need:
        return {"reference": reference, "rows": [], "searched": [], "left": 0}
    names = {n.name: _name(n.name, n.label) for n in d.needs}
    pad = pad_for(state)
    searched = sorted(need, key=lambda k: -need[k])[:MARKET_GOODS]
    found: dict[Any, dict[str, Any]] = {}
    links = []
    for key in searched:
        cname = _spansh_name(key, names[key])
        raw, env = spansh.search(
            cache, reference, {"market": [{"name": cname, "supply": {"comparison": "<=>", "value": [1, 1_000_000_000]}}]},
            size=15, pad=pad, max_ly=max_ly, max_age_days=max_age_days, age_field="market_updated_at", ttl=spansh.TTL_MARKET,
        )
        links.append({"name": names[key], "spansh_url": spansh.page_url(str(env.get("search_reference") or ""))})
        for r in raw:
            found.setdefault(r.get("market_id"), r)
    rows = []
    for r in found.values():
        row = spansh._station(r, "market_updated_at")
        if not spansh.pad_fits(row, pad):
            continue
        stock = {(m.get("commodity") or "").lower(): m for m in r.get("market") or [] if int(m.get("supply") or 0) > 0}
        goods = []
        for key, left in need.items():
            m = stock.get(_spansh_name(key, names[key]).lower()) or stock.get(names[key].lower())
            if m:
                goods.append({"name": names[key], "left": left, "supply": int(m["supply"]), "price": int(m.get("buy_price") or 0),
                              "covers": min(left, int(m["supply"]))})
        if not goods:
            continue
        goods.sort(key=lambda g: -g["covers"])
        stocked = {g["name"] for g in goods}
        short = [f"{g['name']} (only {g['supply']:,})" for g in goods if g["supply"] < g["left"]]
        row.update({"goods": goods, "tonnes": sum(g["covers"] for g in goods), "count": len(goods),
                    "lacks": [names[k] for k in need if names[k] not in stocked] + short})
        rows.append(row)
    total = sum(need.values())
    rows.sort(key=lambda r: (-(r["tonnes"] * 10 // total), -r["count"], r["distance_ly"], -r["tonnes"]))
    return {"reference": reference, "pad": pad, "rows": rows[:12], "searched": links, "left": sum(need.values()), "goods": len(need),
            "max_ly": max_ly, "max_age_days": max_age_days}


def tonight_lines(state: CommanderState, now: datetime | None = None) -> list[str]:
    """Lines for the Tonight card: the site you are hauling for, or nothing."""
    v = colonisation_view(state, now)
    lines = []
    for c in v["claims"]:
        if c["beacon_by"]:
            lines.append(f"Claim on {c['system']}: deploy the beacon before {_day_time(c['beacon_by'])} UTC or the claim lapses.")
        elif c["port_by"]:
            lines.append(f"Primary port in {c['system']} due by about {_day_time(c['port_by'])[:-6]}.")
    open_ = [d for d in v["depots"] if not d["complete"] and not d["failed"] and (d["mine"] or d["here"])]
    if open_:
        d = open_[0]
        line = f"{d['station']} in {d['system']}: {d['progress'] * 100:.0f}% built, {d['left']:,} t left"
        if d["trips"]:
            line += f", {d['trips']} trip{'s' if d['trips'] != 1 else ''} at {d['cargo_capacity']:,} t"
        lines.append(line + ".")
        if d["in_hold"]:
            lines.append(f"{d['in_hold']:,} t of what it needs is in your hold.")
    return lines
