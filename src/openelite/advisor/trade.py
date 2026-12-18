"""Trade routes and milk runs from Spansh: the trade planner (`/api/trade/route`, the most profitable
chain of trades from one station) and the loop finder (`/api/trade/loops`, round trips near a
station that can be flown again and again), fed with the commander's credits, hold and pad.

Both are Spansh jobs like the route plotters, so the store polls at most every two seconds while the
page asks, and an identical request within 30 minutes reuses its job: prices move, so a day-old
answer is not reused the way a route is. The last plan is kept in trade.json in the data folder.
"""

from __future__ import annotations

import json
import math
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from openelite.advisor import builder, routes
from openelite.advisor.finders import pad_for
from openelite.config import atomic_write_text
from openelite.journal.state import CommanderState
from openelite.kb.names import ship_name
from openelite.sources import spansh
from openelite.sources.http import Cache

POLL_EVERY = 2.0
REUSE_FOR = 30 * 60
DAY = 86400


def ship_info(state: CommanderState) -> dict[str, Any]:
    """The current ship's hold and its jump range with a full tank and a full hold."""
    ship = state.current_ship
    out: dict[str, Any] = {"ship": "", "cargo": 0, "laden_range": 0.0, "pad": pad_for(state)}
    if not ship:
        return out
    out["ship"] = ship.name or ship_name(ship.ship_type, ship.ship_type_localised)
    out["cargo"] = ship.cargo_capacity
    p = routes.ship_params(ship)
    if p:
        fsd = {"optmass": p["optimal_mass"], "maxfuel": p["max_fuel_per_jump"], "fuelmul": p["fuel_multiplier"], "fuelpower": p["fuel_power"]}
        mass = p["base_mass"] + p["tank_size"] + p["internal_tank_size"] + ship.cargo_capacity
        out["laden_range"] = round(builder.jump_range(mass, fsd, None, p["range_boost"]), 2)
    return out


def origin(cache: Cache, state: CommanderState, mode: str, system: str, pad: str) -> dict[str, Any]:
    """The station a plan starts from: the one docked at, the last one with a market, or the nearest
    market to a system. Raises ValueError with a sentence for the page."""
    loc = state.location
    if mode == "docked":
        if not (loc.docked and loc.market_id) or "ConstructionDepot" in loc.station_type:
            raise ValueError("You are not docked at a station with a market. Pick the last station or the nearest market instead.")
        return {"market_id": loc.market_id, "station": loc.station, "system": loc.system}
    if mode == "last":
        d = state.last_dock
        if not d.get("market_id"):
            raise ValueError("The journal shows no station with a market yet. Pick the nearest market instead.")
        return {"market_id": int(d["market_id"]), "station": d.get("station", ""), "system": d.get("system", "")}
    ref = (system or loc.system).strip()
    if not ref:
        raise ValueError("Type a system to start near.")
    rows, _ = spansh.search(cache, ref, {"has_market": {"value": True}}, size=5, pad=pad, ttl=spansh.TTL)
    for r in rows:
        row = spansh._station(r)
        if row["market_id"] and spansh.pad_fits(row, pad):
            return {"market_id": int(row["market_id"]), "station": row["station"], "system": row["system"], "distance_ly": row["distance_ly"]}
    raise ValueError(f"Spansh knows no market near {ref} that fits your pad.")


def build_form(kind: str, req: dict[str, Any], start: dict[str, Any], info: dict[str, Any], credits: int) -> list[tuple[str, str]]:
    flag = lambda v: "1" if v else "0"  # noqa: E731
    cargo = int(req.get("cargo") or info["cargo"] or 0)
    if cargo <= 0:
        raise ValueError("The current ship has no cargo racks. Type the hold size to plan for another ship.")
    common = [
        ("max_hop_distance", f"{float(req.get('max_hop_distance') or 30):g}"),
        ("requires_large_pad", flag(info["pad"] == "L")),
        ("allow_prohibited", "0"),
        ("allow_planetary", flag(req.get("planetary"))),
        ("allow_player_owned", "0"),
        ("allow_restricted_access", "0"),
        ("permit", "0"),
        ("max_system_distance", str(int(req.get("max_ls") or 0))),
        ("max_price_age", str(int(float(req.get("max_age_days") or 0) * DAY))),
    ]
    if kind == "trade":
        capital = int(req.get("capital") or credits or 0)
        if capital <= 0:
            raise ValueError("The trade planner needs credits to start with.")
        return [
            ("starting_market_id", str(start["market_id"])), ("starting_capital", str(capital)), ("max_cargo", str(cargo)),
            ("max_hops", str(max(1, min(10, int(req.get("max_hops") or 3))))), ("unique", "1" if req.get("avoid_loops") else "0"),
        ] + common
    return [
        ("near_market_id", str(start["market_id"])), ("within", f"{float(req.get('within') or 40):g}"),
        ("loop_size", str(max(2, min(5, int(req.get("loop_size") or 2))))), ("top", "10"), ("trips_per_station", "30"),
        # A loop is only worth flying if each stop can fill the hold.
        ("min_supply", str(cargo)), ("allow_mined", "0"),
    ] + common


def _iso(epoch: Any) -> str:
    try:
        return datetime.fromtimestamp(int(epoch), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError):
        return ""


def _stop(s: dict[str, Any]) -> dict[str, Any]:
    return {"station": s.get("station", ""), "system": s.get("system", ""), "distance_ls": round(float(s.get("distance_to_arrival") or 0)),
            "market_id": s.get("market_id"), "updated": _iso(s.get("market_updated_at"))}


def _jumps(distance: float, laden: float) -> int | None:
    return math.ceil(distance / laden) if laden > 0 and distance > 0 else (0 if distance <= 0 else None)


def normalise_trade(result: Any, meta: dict[str, Any]) -> dict[str, Any]:
    laden = float(meta.get("laden_range") or 0)
    hops = []
    for h in result if isinstance(result, list) else []:
        goods = [{
            "name": c.get("name", ""), "amount": int(c.get("amount") or 0),
            "buy": int((c.get("source_commodity") or {}).get("buy_price") or 0),
            "sell": int((c.get("destination_commodity") or {}).get("sell_price") or 0),
            "profit": int(c.get("profit") or 0), "total": int(c.get("total_profit") or 0),
            "supply": int((c.get("source_commodity") or {}).get("supply") or 0),
            "demand": int((c.get("destination_commodity") or {}).get("demand") or 0),
        } for c in h.get("commodities") or []]
        dist = float(h.get("distance") or 0)
        hops.append({
            "from": _stop(h.get("source") or {}), "to": _stop(h.get("destination") or {}), "distance_ly": round(dist, 1),
            "jumps": _jumps(dist, laden), "goods": goods, "tonnes": sum(g["amount"] for g in goods),
            "cost": sum(g["amount"] * g["buy"] for g in goods), "profit": int(h.get("total_profit") or 0),
            "cumulative": int(h.get("cumulative_profit") or 0),
        })
    # The start's prices are shown on their own: when docked there, the game's market says more than Spansh.
    stamps = [h["to"]["updated"] for h in hops if h["to"]["updated"]]
    return {
        "hops": hops, "profit": hops[-1]["cumulative"] if hops else 0,
        "distance_ly": round(sum(h["distance_ly"] for h in hops), 1),
        "jumps": sum(h["jumps"] or 0 for h in hops) if hops and all(h["jumps"] is not None for h in hops) else None,
        "oldest": min(stamps) if stamps else "", "start_updated": hops[0]["from"]["updated"] if hops else "",
    }


def normalise_loops(result: Any, meta: dict[str, Any]) -> dict[str, Any]:
    laden = float(meta.get("laden_range") or 0)
    cargo = int(meta.get("cargo") or 0)
    credits = int(meta.get("credits") or 0)
    loops = []
    found = result.get("loops") or [] if isinstance(result, dict) else []
    for lp in found:
        hops = []
        for h in lp.get("hops") or []:
            c = h.get("commodity") or {}
            src, dst = c.get("source_commodity") or {}, c.get("destination_commodity") or {}
            dist = float(h.get("distance") or 0)
            load = min(cargo, int(src.get("supply") or 0), int(dst.get("demand") or 0)) if cargo else 0
            hops.append({
                "from": _stop(h.get("source") or {}), "to": _stop(h.get("destination") or {}), "distance_ly": round(dist, 1),
                "jumps": _jumps(dist, laden), "commodity": c.get("name", ""), "buy": int(src.get("buy_price") or 0),
                "sell": int(dst.get("sell_price") or 0), "profit_t": int(c.get("profit") or h.get("profit") or 0),
                "supply": int(src.get("supply") or 0), "demand": int(dst.get("demand") or 0), "load": load,
            })
        capital = max((h["buy"] * cargo for h in hops), default=0)
        stamps = [h["from"]["updated"] for h in hops if h["from"]["updated"]]
        loops.append({
            "hops": hops, "profit_t": int(lp.get("profit") or 0),
            "per_loop": sum(h["profit_t"] * h["load"] for h in hops),
            "capital": capital, "affordable": not credits or capital <= credits,
            "distance_ly": round(float(lp.get("total_distance") or 0), 1),
            "jumps": sum(h["jumps"] or 0 for h in hops) if hops and all(h["jumps"] is not None for h in hops) else None,
            "oldest": min(stamps) if stamps else "",
        })
    return {"loops": loops}


class TradeStore:
    """The last trade plan, kept in trade.json so it survives a restart."""

    def __init__(self, path: Path):
        self.path = path
        self.plan: dict[str, Any] | None = None
        self.jobs: dict[str, dict[str, Any]] = {}
        self._polled = 0.0
        if path.exists():
            try:
                saved = json.loads(path.read_text(encoding="utf-8")) or {}
                self.plan = saved.get("plan") or None
                self.jobs = saved.get("jobs") or {}
            except (OSError, json.JSONDecodeError):
                self.plan = None

    def save(self) -> None:
        atomic_write_text(self.path, json.dumps({"plan": self.plan, "jobs": self.jobs}, indent=1))

    def clear(self) -> None:
        self.plan = None
        self.save()

    def start(self, cache: Cache, kind: str, form: list[tuple[str, str]], meta: dict[str, Any]) -> dict[str, Any]:
        now = time.time()
        key = kind + " " + json.dumps(form)
        self.jobs = {k: v for k, v in self.jobs.items() if now - v["at"] < REUSE_FOR}
        if key in self.jobs:
            job = self.jobs[key]["job"]
        else:
            job = spansh.queue_route(cache, kind, form)
            self.jobs[key] = {"job": job, "at": now}
        self.plan = {"kind": kind, "job": job, "state": "running", "error": "", "created_at": now, "meta": meta,
                     "spansh_url": spansh.route_page_url(kind, job), "result": None}
        self._polled = 0.0
        self.save()
        return self.plan

    def refresh(self, cache: Cache, now: float | None = None) -> None:
        p = self.plan
        if not p or p["state"] != "running":
            return
        now = time.time() if now is None else now
        if now - self._polled < POLL_EVERY:
            return
        self._polled = now
        try:
            body = spansh.route_result(cache, p["job"])
        except spansh.SpanshError as e:
            p.update(state="error", error=str(e))
            self.jobs = {k: v for k, v in self.jobs.items() if v["job"] != p["job"]}
            self.save()
            return
        except Exception:
            return  # a network hiccup: try again on the next poll
        if body is None:
            return
        res = body.get("result")
        p["result"] = normalise_trade(res, p["meta"]) if p["kind"] == "trade" else normalise_loops(res, p["meta"])
        p["state"] = "ready"
        self.save()


def live_check(state: CommanderState, plan: dict[str, Any] | None) -> list[dict[str, Any]] | None:
    """The first hop's goods against the market open in the game (Market.json), when that is the start."""
    if not plan or plan.get("kind") != "trade" or not (plan.get("result") or {}).get("hops"):
        return None
    first = plan["result"]["hops"][0]
    if not state.market_stock_id or state.market_stock_id != first["from"]["market_id"]:
        return None
    by_label = {str(v.get("label") or "").lower(): v for v in state.market_stock.values()}
    rows = []
    for g in first["goods"]:
        live = by_label.get(g["name"].lower()) or state.market_stock.get(g["name"].lower().replace(" ", "").replace("-", ""))
        rows.append({"name": g["name"], "planned": g["buy"], "price": live["price"] if live else None, "stock": live["stock"] if live else 0,
                     "short": not live or live["stock"] < g["amount"]})
    return rows


def view(state: CommanderState, store: TradeStore) -> dict[str, Any]:
    loc = state.location
    docked = None
    if loc.docked and loc.market_id and "ConstructionDepot" not in loc.station_type:
        docked = {"station": loc.station, "system": loc.system}
    last = {k: state.last_dock.get(k) for k in ("station", "system", "at")} if state.last_dock.get("market_id") else None
    return {"here": loc.system, "credits": state.credits, "ship": ship_info(state), "docked": docked, "last_dock": last, "plan": store.plan,
            "live": live_check(state, store.plan)}


def tonight_line(state: CommanderState, store: TradeStore | None) -> str:
    """One line for the Trade and haul card from the last plan, when it is recent and ready."""
    p = store.plan if store else None
    if not p or p.get("state") != "ready" or time.time() - float(p.get("created_at") or 0) > DAY or not p.get("result"):
        return ""
    m = p["meta"]
    if p["kind"] == "trade" and p["result"]["hops"]:
        r = p["result"]
        return f"Last trade plan from {m['station']}: {r['profit']:,} Cr over {len(r['hops'])} hop{'s' if len(r['hops']) != 1 else ''}."
    if p["kind"] == "loops" and p["result"]["loops"]:
        best = p["result"]["loops"][0]
        stops = " and ".join(h["from"]["station"] for h in best["hops"])
        return f"Best loop near {m['station']}: {stops}, {best['per_loop']:,} Cr a round trip."
    return ""
