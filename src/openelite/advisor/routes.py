"""Routes inside the app: Spansh's neutron plotter and galaxy (jump by jump) plotter, fed with a ship's
frame shift drive from the journal, kept as the active route in route.json in the data folder.

The journal's position moves the route along: the furthest path system the commander has been in
since the route was plotted counts as reached, and the next waypoint is the first one after it.
Spansh is one volunteer's service, so a running job is polled at most once every two seconds and
only while the page asks for it, and the same request within a day reuses the job it already has
(route_jobs.json) instead of queueing another.
"""

from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Any

from openelite.advisor import builder
from openelite.config import atomic_write_text
from openelite.journal.state import CommanderState, Ship
from openelite.kb.names import ship_name
from openelite.sources import edsm, spansh
from openelite.sources.http import Cache

POLL_EVERY = 2.0
REUSE_FOR = 24 * 60 * 60
ALGORITHMS = ["beam", "fuel", "fuel_jumps", "guided", "optimistic", "pessimistic"]


def ship_params(ship: Ship) -> dict[str, Any] | None:
    """The galaxy plotter's ship fields from the journal loadout, or None when the drive is not known."""
    fsd = next((m for m in ship.modules if m.slot == "FrameShiftDrive"), None)
    if not fsd or ship.unladen_mass <= 0:
        return None
    eng = {"Modifiers": fsd.engineering.modifiers} if fsd.engineering else None
    e = builder.effective(fsd.item.lower(), eng)
    if not e or not e.get("optmass") or not e.get("maxfuel"):
        return None
    boost = 0.0
    for m in ship.modules:
        b = builder.effective(m.item.lower(), None)
        if b and b.get("grp") == "gfsb":
            boost += float(b.get("jumpboost") or 0)
    return {
        "ship_id": ship.ship_id,
        "ship_name": ship.name or ship_name(ship.ship_type, ship.ship_type_localised),
        "base_mass": round(ship.unladen_mass, 3),
        "optimal_mass": round(float(e["optmass"]), 3),
        "max_fuel_per_jump": round(float(e["maxfuel"]), 3),
        "fuel_multiplier": float(e["fuelmul"]),
        "fuel_power": float(e["fuelpower"]),
        "tank_size": ship.fuel_main,
        "internal_tank_size": ship.fuel_reserve,
        "range_boost": boost,
        "jump_range": round(ship.max_jump_range or builder.jump_range(ship.unladen_mass + float(e["maxfuel"]), e, None, boost), 2),
        "cargo_capacity": ship.cargo_capacity,
        # The Caspian's Mk II Supercharge Optimised drive gets x6 from a neutron star, every other drive x4.
        "supercharge_multiplier": 6 if "overchargebooster_mkii" in fsd.item.lower() else 4,
    }


def ships(state: CommanderState) -> list[dict[str, Any]]:
    """Every ship with a known drive, current first, for the plotter's ship picker."""
    out = []
    for s in state.ships.values():
        p = ship_params(s)
        if p:
            out.append({**p, "current": s.ship_id == state.current_ship_id})
    out.sort(key=lambda p: (not p["current"], p["ship_name"]))
    return out


def build_form(kind: str, req: dict[str, Any], params: dict[str, Any] | None) -> list[tuple[str, str]]:
    """The form Spansh expects. Raises ValueError with a sentence for the page when something is missing."""
    src, dst = (req.get("source") or "").strip(), (req.get("destination") or "").strip()
    flag = lambda v: "1" if v else "0"  # noqa: E731
    loops = ("exobiology", "riches")
    if not src or (not dst and kind not in loops):
        raise ValueError("A route needs a start and a destination.")
    if kind in loops:
        rng = float(req.get("range") or (params or {}).get("jump_range") or 0)
        if rng <= 0:
            raise ValueError(f"The {'exobiology' if kind == 'exobiology' else 'Road to Riches'} route needs a jump range.")
        default_min = 1_000_000 if kind == "exobiology" else 300_000
        form = [("from", src), ("range", f"{rng:g}"), ("radius", str(int(req.get("radius") or 25))),
                ("max_results", str(int(req.get("max_results") or 10))), ("min_value", str(int(req.get("min_value") or default_min))),
                ("avoid_thargoids", "1"), ("loop", flag(req.get("loop", True) and not dst))]
        if kind == "riches":
            form.append(("use_mapping_value", flag(req.get("use_mapping_value", True))))
        if dst:
            form.append(("to", dst))
        if req.get("max_distance"):
            form.append(("max_distance", str(int(req["max_distance"]))))
        return form
    if kind == "neutron":
        rng = float(req.get("range") or (params or {}).get("jump_range") or 0)
        if rng <= 0:
            raise ValueError("The neutron plotter needs a jump range.")
        form = [("from", src), ("to", dst), ("range", f"{rng:g}"),
                ("supercharge_multiplier", str(int(req.get("supercharge_multiplier") or (params or {}).get("supercharge_multiplier") or 4)))]
        form += [("via", v.strip()) for v in req.get("via") or [] if v and v.strip()]
        return form
    if not params:
        raise ValueError("The jump-by-jump plotter needs the ship's frame shift drive, and the journal has not shown this ship's modules yet. Board it once, or use the neutron plotter.")
    algo = req.get("algorithm") or "beam"
    if algo not in ALGORITHMS:
        raise ValueError(f"Unknown algorithm {algo}.")
    return [
        ("source_system", src), ("destination_system", dst), ("algorithm", algo),
        ("base_mass", f"{params['base_mass']:g}"), ("optimal_mass", f"{params['optimal_mass']:g}"),
        ("tank_size", f"{params['tank_size']:g}"), ("internal_tank_size", f"{params['internal_tank_size']:g}"),
        ("max_fuel_per_jump", f"{params['max_fuel_per_jump']:g}"), ("fuel_multiplier", f"{params['fuel_multiplier']:g}"),
        ("fuel_power", f"{params['fuel_power']:g}"), ("range_boost", f"{params['range_boost']:g}"),
        ("cargo", str(int(req.get("cargo") or 0))),
        ("use_supercharge", flag(req.get("use_supercharge", True))),
        ("supercharge_multiplier", str(params["supercharge_multiplier"])),
        ("use_injections_when_required", flag(req.get("use_injections"))),
        ("refuel_every_scoopable", flag(req.get("refuel_every_scoopable", True))),
        ("exclude_secondary", flag(req.get("exclude_secondary"))),
    ]


def normalise(kind: str, result: dict[str, Any]) -> dict[str, Any]:
    """Spansh's result as one path of systems, each jump in order, with the stops worth plotting to marked."""
    path: list[dict[str, Any]] = []
    if kind == "neutron":
        stops = {int(s["id64"]): s for s in result.get("system_jumps") or []}
        every = result.get("every_jump") or result.get("system_jumps") or []
        for j in every:
            st = stops.get(int(j["id64"]))
            path.append({
                "system": j["system"], "id64": int(j["id64"]), "x": j["x"], "y": j["y"], "z": j["z"],
                "neutron": bool(j.get("neutron_star")), "distance": round(float(j.get("distance_jumped") or 0), 2),
                "waypoint": st is not None, "refuel": False, "scoopable": None,
            })
        total = int(result.get("total_jumps") or max(0, len(path) - 1))
        distance = float(result.get("distance") or 0)
    elif kind in ("exobiology", "riches"):
        # A list of systems to visit, each with its bodies: the species other commanders found there, or the
        # scan and mapping value of the bodies worth the trip.
        prev = None
        total = 0
        distance = 0.0
        for i, s in enumerate(result if isinstance(result, list) else []):
            d = math.dist((prev["x"], prev["y"], prev["z"]), (s["x"], s["y"], s["z"])) if prev else 0.0
            bodies = []
            for b in s.get("bodies") or []:
                common = {"name": b.get("name", ""), "distance_ls": round(float(b.get("distance_to_arrival") or 0)), "subtype": b.get("subtype", "")}
                if kind == "riches":
                    scan, mapped = int(b.get("estimated_scan_value") or 0), int(b.get("estimated_mapping_value") or 0)
                    bodies.append({**common, "species": [], "scan_value": scan, "mapping_value": mapped,
                                   "terraformable": bool(b.get("is_terraformable")), "value": max(scan, mapped)})
                    continue
                marks = [{"name": m.get("subtype", ""), "genus": m.get("type", ""), "value": int(m.get("value") or 0), "count": int(m.get("count") or 0)}
                         for m in b.get("landmarks") or [] if int(m.get("value") or 0) > 0]
                if marks:
                    bodies.append({**common, "species": sorted(marks, key=lambda m: -m["value"]), "value": sum(m["value"] for m in marks)})
            bodies.sort(key=lambda b: -b["value"])
            jumps = int(s.get("jumps") or 0) if i else 0
            total += jumps
            distance += d
            path.append({
                "system": s["name"], "id64": int(s["id64"]), "x": s["x"], "y": s["y"], "z": s["z"], "neutron": False,
                "distance": round(d, 2), "waypoint": True, "refuel": False, "scoopable": None, "jumps": jumps,
                "bodies": bodies, "value": sum(b["value"] for b in bodies),
            })
            prev = s
    else:
        for j in result.get("jumps") or []:
            path.append({
                "system": j["name"], "id64": int(j["id64"]), "x": j["x"], "y": j["y"], "z": j["z"],
                "neutron": bool(j.get("has_neutron")), "distance": round(float(j.get("distance") or 0), 2),
                "waypoint": True, "refuel": bool(j.get("must_refuel")), "scoopable": bool(j.get("is_scoopable")),
                "inject": int(j.get("must_inject") or 0), "fuel_in_tank": j.get("fuel_in_tank"),
            })
        total = max(0, len(path) - 1)
        distance = sum(p["distance"] for p in path)
    if path:
        path[0]["waypoint"] = True
        path[-1]["waypoint"] = True
    return {"path": path, "total_jumps": total, "distance": round(distance, 1)}


class RouteStore:
    """The active route, kept in route.json so it survives a restart."""

    def __init__(self, path: Path):
        self.path = path
        self.route: dict[str, Any] | None = None
        self._polled = 0.0
        self.jobs_path = path.with_name("route_jobs.json")
        self.jobs: dict[str, dict[str, Any]] = {}
        if self.jobs_path.exists():
            try:
                self.jobs = json.loads(self.jobs_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                self.jobs = {}
        if path.exists():
            try:
                self.route = json.loads(path.read_text(encoding="utf-8")) or None
            except (OSError, json.JSONDecodeError):
                self.route = None

    def save(self) -> None:
        atomic_write_text(self.path, json.dumps(self.route or {}, indent=1))

    def clear(self) -> None:
        self.route = None
        self.save()

    def start(self, cache: Cache, kind: str, req: dict[str, Any], params: dict[str, Any] | None) -> dict[str, Any]:
        form = build_form(kind, req, params)
        now = time.time()
        key = kind + " " + json.dumps(form)
        self.jobs = {k: v for k, v in self.jobs.items() if now - v["at"] < REUSE_FOR}
        if key in self.jobs:
            job = self.jobs[key]["job"]
        else:
            job = spansh.queue_route(cache, kind, form)
            self.jobs[key] = {"job": job, "at": now}
        atomic_write_text(self.jobs_path, json.dumps(self.jobs))
        self.route = {
            "kind": kind, "job": job, "state": "running", "error": "", "created_at": time.time(),
            "source": req.get("source"), "destination": req.get("destination"), "via": req.get("via") or [],
            "ship": (params or {}).get("ship_name", ""), "form": form, "reached": 0, "path": [],
            "total_jumps": 0, "distance": 0.0, "spansh_url": spansh.route_page_url(kind, job), "permits": {},
        }
        self._polled = 0.0
        self.save()
        return self.route

    def refresh(self, cache: Cache, now: float | None = None) -> None:
        """Poll a running job, at most every POLL_EVERY seconds; store the result when it is done."""
        r = self.route
        if not r or r["state"] != "running":
            return
        now = time.time() if now is None else now
        if now - self._polled < POLL_EVERY:
            return
        self._polled = now
        try:
            body = spansh.route_result(cache, r["job"])
        except spansh.SpanshError as e:
            r.update(state="error", error=str(e))
            self.save()
            # A reused job Spansh no longer has must not come back on the next try.
            self.jobs = {k: v for k, v in self.jobs.items() if v["job"] != r["job"]}
            atomic_write_text(self.jobs_path, json.dumps(self.jobs))
            return
        except Exception:
            return  # a network hiccup: try again on the next poll
        if body is None:
            return
        r.update(normalise(r["kind"], body.get("result") or {}), state="ready")
        stops = [p["system"] for p in r["path"] if p["waypoint"]]
        r["permits"] = edsm.permits(cache, stops)
        self.save()

    def advance(self, state: CommanderState) -> None:
        """Move `reached` up to the current system when it is on the path."""
        r = self.route
        if not r or not r.get("path"):
            return
        here = state.location.system.lower()
        addr = state.location.system_address

        def at(p: dict[str, Any]) -> bool:
            return bool(addr and p["id64"] == addr) or p["system"].lower() == here

        # Still where the route stands: a loop ends where it starts, and that is not arriving.
        if at(r["path"][r["reached"]]):
            return
        for i in range(len(r["path"]) - 1, r["reached"], -1):
            if at(r["path"][i]):
                r["reached"] = i
                self.save()
                return


def view(state: CommanderState, store: RouteStore) -> dict[str, Any]:
    store.advance(state)
    r = store.route
    out: dict[str, Any] = {"here": state.location.system, "ships": ships(state), "algorithms": ALGORITHMS, "route": None}
    if not r:
        return out
    path = r.get("path") or []
    reached = int(r.get("reached") or 0)
    nxt = next((i for i, p in enumerate(path) if i > reached and p["waypoint"]), None)
    permits = r.get("permits") or {}
    warnings = []
    locked = [f"{p['system']} ({permits[p['system'].lower()]})" for p in path if p["waypoint"] and p["system"].lower() in permits]
    if locked:
        warnings.append(f"Permit needed for {', '.join(locked)}. The game will not let you jump there without it.")
    if r["kind"] == "neutron" and any(p["neutron"] for p in path):
        warnings.append("The neutron plotter does not plan fuel. Scoop at every star you can between neutron stars, or plot jump by jump if the tank is small.")
    if r["kind"] == "exobiology":
        warnings.append("These species were found and shared by other commanders, so the first-logged bonus on these bodies is gone. Values are base pay.")
    if r["kind"] == "riches":
        warnings.append("Values are Spansh's estimates for bodies someone has already discovered and mapped. Mapping with no more probes than the target adds 25%, and where you are the first to map a body it pays about 2.4 times the mapped figure.")
    out["route"] = {
        **{k: r.get(k) for k in ("kind", "job", "state", "error", "source", "destination", "via", "ship", "total_jumps", "distance", "spansh_url", "created_at")},
        "reached": reached,
        "next": nxt,
        "jumps_left": (sum(int(p.get("jumps") or 0) for p in path[reached + 1:]) if r["kind"] in ("exobiology", "riches") else max(0, len(path) - 1 - reached)) if path else None,
        "path": path,
        "permits": permits,
        "warnings": warnings,
        "on_route": state.location.system.lower() == path[reached]["system"].lower() if path else False,
    }
    return out


def map_path(store: RouteStore) -> list[dict[str, Any]]:
    r = store.route
    if not r or not r.get("path"):
        return []
    reached = int(r.get("reached") or 0)
    return [{"system": p["system"], "x": p["x"], "y": p["y"], "z": p["z"], "neutron": p["neutron"], "waypoint": p["waypoint"], "done": i <= reached}
            for i, p in enumerate(r["path"])]
