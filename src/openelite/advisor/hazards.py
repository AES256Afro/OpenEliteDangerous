"""What can kill you in a system: landable bodies by gravity, stars near the arrival point and the system's own
record of ship losses (EDSM), with the likely reasons.

`landing` grades a body for the ship being flown. `fetch` reads what Spansh and EDSM know about a system before
you have scanned anything in it; `view` joins that with the journal's own scans.
"""

from __future__ import annotations

from typing import Any

from openelite.journal.state import CommanderState
from openelite.kb.loader import load

G = 9.80665
COMPACT = {"neutron star": "neutron star", "black hole": "black hole", "white dwarf": "white dwarf"}


def kb() -> dict[str, Any]:
    return load("hazards")


def level_index(g: float) -> int:
    return max(i for i, lv in enumerate(kb()["levels"]) if g >= lv["from_g"])


def ship_factors(state: CommanderState) -> list[str]:
    """What about the ship being flown makes a heavy landing worse. Empty when nothing does or it is unknown."""
    ship = state.current_ship
    if not ship or not ship.modules:
        return []
    # Imported here: the builder loads the module catalog, which alerts do not need at startup.
    from openelite.advisor.builder import effective, from_ship

    out = []
    items = {m["slot"]: m for m in from_ship(ship)}
    engines = items.get("MainEngines")
    vals = effective(engines["item"], engines.get("engineering"), ship.ship_type) if engines else None
    optimal = float((vals or {}).get("optmass") or 0)
    mass = ship.unladen_mass + state.fuel_level + sum(state.cargo.values())
    if optimal and ship.unladen_mass and mass > optimal:
        out.append(f"this ship weighs {mass:,.0f} t, over its thrusters' optimal {optimal:,.0f} t")
    if not any("shieldgenerator" in m["item"] for m in items.values()):
        out.append("no shield generator to absorb a hard touchdown")
    if ship.hull_health < 0.5:
        out.append(f"hull at {round(ship.hull_health * 100)}%")
    return out


def landing(g: float, factors: list[str] | None = None) -> dict[str, Any]:
    """The severity of landing at `g`. Anything wrong with the ship moves a body of 1 g or more up one step."""
    data = kb()
    levels = data["levels"]
    base = level_index(g)
    i = min(base + 1, len(levels) - 1) if base and factors else base
    lv = levels[i]
    return {"g": round(g, 2), "level": i, "key": lv["key"], "label": lv["label"], "severity": lv["severity"],
            # What the gravity itself means; only the grade and the advice move with the ship.
            "meaning": levels[base]["meaning"],
            "advice": lv["advice"], "raised": i > base, "factors": list(factors or []) if base else [], "walk": g <= data["walk_limit_g"]}


def fetch(cache: Any, system: str, id64: int = 0) -> dict[str, Any]:
    """Landable bodies and stars from Spansh, losses and arrivals from EDSM. A source that fails is named in `errors`."""
    from openelite.sources import edsm, spansh

    out: dict[str, Any] = {"system": system, "bodies": [], "stars": [], "deaths": None, "traffic": None, "errors": []}
    try:
        rows = spansh.system_bodies(cache, system, id64)
        out["bodies"] = [{"body": b.get("name") or "", "g": float(b["gravity"]), "distance_ls": round(float(b.get("distance_to_arrival") or 0))}
                         for b in rows["landable"] if b.get("gravity") is not None]
        out["stars"] = [{"star": s.get("name") or "", "kind": s.get("subtype") or "star", "main": bool(s.get("is_main_star")),
                         "distance_ls": round(float(s.get("distance_to_arrival") or 0), 1)} for s in rows["stars"]]
    except Exception:
        out["errors"].append("Spansh")
    try:
        out["deaths"] = edsm.losses(cache, system)
        # Arrivals only matter next to a count worth judging, which saves EDSM a request for most systems.
        if out["deaths"] and out["deaths"]["total"] >= kb()["losses"]["min_deaths"]:
            out["traffic"] = edsm.arrivals(cache, system)
    except Exception:
        out["errors"].append("EDSM")
    return out


def _record(report: dict[str, Any]) -> dict[str, Any] | None:
    d, t = report.get("deaths"), report.get("traffic")
    rule = kb()["losses"]
    if not d or not t or not t["total"] or d["total"] < rule["min_deaths"]:
        return None
    ratio = d["total"] / t["total"]
    week = d["week"] / t["week"] if t["week"] else 0.0
    recent = d["week"] >= rule["week_min_deaths"] and week >= rule["week_elevated"]
    level = "high" if ratio >= rule["high"] else "elevated" if ratio >= rule["elevated"] or recent else "typical"
    return {"level": level, "recent": recent, "deaths": d["total"], "arrivals": t["total"], "per_100": round(100 * ratio, 1),
            "typical_per_100": round(100 * rule["typical"]), "deaths_week": d["week"], "arrivals_week": t["week"]}


def _engineers(system: str) -> list[str]:
    data = load("engineers")
    return [e["name"] for v in data.values() if isinstance(v, list) for e in v
            if isinstance(e, dict) and str(e.get("system") or "").lower() == system.lower()]


def _clues(state: CommanderState, system: str, here: bool, heavy: list[dict[str, Any]], stars: list[dict[str, Any]]) -> list[str]:
    """Likely reasons for losses, from facts the app has. They are leads, not causes of death: EDSM does not record those."""
    out = []
    crowd = [f"{n} has a workshop here" for n in _engineers(system)]
    crowd += [f"the community goal \"{c.get('Title')}\" is here" for c in state.community_goals
              if str(c.get("SystemName") or "").lower() == system.lower() and not c.get("IsComplete")]
    if crowd:
        safe = state.session.game_mode in ("Solo", "Group")
        out.append(f"{'; '.join(crowd)}, so it draws a crowd. " + ("You are not in Open, so other commanders outside your session cannot attack you."
                   if safe else "In Open, other commanders can attack you; Solo avoids that."))
    if heavy:
        out.append(f"{heavy[0]['body']} is landable at {heavy[0]['g']:.1f} g.")
    if stars:
        out.append(f"{stars[0]['star']} sits {stars[0]['distance_ls']:g} ls from where you arrive.")
    if here:
        if state.location.thargoid_war:
            out.append("The system has a Thargoid war state.")
        sec = state.location.security.lower()
        if "anarchy" in sec or "lawless" in sec:
            out.append("It is an anarchy: no security answers an attack.")
    return out


def view(state: CommanderState, report: dict[str, Any], here: bool = False) -> dict[str, Any]:
    """The dangers of one system. `here` adds the bodies scanned this visit, which win over Spansh's copy."""
    factors = ship_factors(state)
    known = {b["body"]: b for b in report.get("bodies") or []}
    if here:
        for b in state.bodies.values():
            if b.landable and b.surface_gravity > 0:
                known[b.body_name] = {"body": b.body_name, "g": b.surface_gravity / G, "distance_ls": round(b.distance_ls)}
    bodies = sorted(({**b, **landing(b["g"], factors)} for b in known.values()), key=lambda b: (-b["g"], b["body"]))
    heavy = [b for b in bodies if b["level"] > 0]
    limit = kb()["close_star_ls"]
    stars = []
    for s in report.get("stars") or []:
        compact = next((w for k, w in COMPACT.items() if k in s["kind"].lower()), "")
        if not s["main"] and s["distance_ls"] <= limit:
            stars.append({**s, "compact": compact})
    record = _record(report)
    errors = list(report.get("errors") or [])
    return {
        "system": report.get("system") or "", "bodies": heavy, "landable": len(bodies),
        "gravities": {b["body"]: b["g"] for b in bodies}, "stars": stars, "record": record,
        "clues": _clues(state, report.get("system") or "", here, heavy, stars) if record and record["level"] != "typical" else [],
        "ship": factors, "errors": errors,
        # Nothing found is only good news when somebody has looked.
        "charted": bool(known or report.get("stars")),
        "worst": heavy[0]["key"] if heavy else "normal",
        "checklist": kb()["checklist"] if heavy else [],
    }


def scale() -> list[dict[str, Any]]:
    levels = kb()["levels"]
    return [{**lv, "to_g": levels[i + 1]["from_g"] if i + 1 < len(levels) else None} for i, lv in enumerate(levels)]
