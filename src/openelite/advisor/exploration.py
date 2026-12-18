"""Exploration data: what each scanned body pays at Universal Cartographics, what the data aboard is worth,
which bodies in this system are worth mapping, and how far the Explorer rank is.

The value formula is MattG's (Frontier forum, "Exploration value formulae"), as EDSM's server and the Canonn
EDMC plugin implement it, with the Odyssey mapping bonus (+30%, at least 555 Cr). It matches Spansh's body
estimates to the credit and the fandom wiki's 3.3 payout table (tests/test_exploration.py).
"""

from __future__ import annotations

from typing import Any

from openelite.advisor.callouts import body_notes
from openelite.journal.state import Body, CommanderState
from openelite.kb.loader import load
from openelite.kb.names import RANK_NAMES

Q = 0.56591828
FIRST_DISCOVERY = 2.6
MAP_FIRST_BOTH = 3.699622554  # first to discover and first to map
MAP_FIRST_MAPPER = 8.0956  # first to map a body someone else discovered
MAP_AGAIN = 10 / 3
EFFICIENT = 1.25

PLANET_K = {
    "Metal rich body": (21790, 0),
    "Ammonia world": (96932, 0),
    "Sudarsky class I gas giant": (1656, 0),
    "Sudarsky class II gas giant": (9654, 100677),
    "High metal content body": (9654, 100677),
    "Water world": (64831, 116295),
}
OTHER_K = (300, 93328)
TERRAFORM = {"Terraformable", "Terraforming"}

NAMES = {
    "Earthlike body": "Earth-like world", "Water world": "water world", "Ammonia world": "ammonia world",
    "High metal content body": "high metal content", "Metal rich body": "metal-rich", "Rocky body": "rocky",
    "Icy body": "icy", "Rocky ice body": "rocky ice", "Sudarsky class I gas giant": "class I gas giant",
    "Sudarsky class II gas giant": "class II gas giant", "Sudarsky class III gas giant": "class III gas giant",
    "Sudarsky class IV gas giant": "class IV gas giant", "Sudarsky class V gas giant": "class V gas giant",
    "Gas giant with water based life": "gas giant, water-based life", "Gas giant with ammonia based life": "gas giant, ammonia-based life",
    "Water giant": "water giant", "Helium rich gas giant": "helium-rich gas giant", "Helium gas giant": "helium gas giant",
}


def star_k(star_type: str) -> float:
    if star_type in ("N", "H"):
        return 22628
    if star_type == "SupermassiveBlackHole":
        return 33.5678
    if star_type.startswith("D"):
        return 14057
    return 1200


def planet_k(planet_class: str, terraform: str) -> float:
    if planet_class == "Earthlike body":
        return 64831 + 116295
    base, tf = PLANET_K.get(planet_class, OTHER_K)
    return base + (tf if terraform in TERRAFORM else 0)


def body_value(*, star: str = "", planet: str = "", terraform: str = "", mass: float = 0.0, first_discovery: bool = False,
               mapped: bool = False, first_mapped: bool = False, efficient: bool = False, odyssey: bool = True) -> int:
    """Credits for one body's data at Universal Cartographics."""
    if star:
        k = star_k(star)
        value = k + (mass or 1.0) * k / 66.25
        return round(value * (FIRST_DISCOVERY if first_discovery else 1))
    if not planet:
        return 0
    k = planet_k(planet, terraform)
    value = k + k * Q * (mass if mass > 0 else 1.0) ** 0.2
    if mapped:
        value *= MAP_FIRST_BOTH if first_discovery and first_mapped else MAP_FIRST_MAPPER if first_mapped else MAP_AGAIN
        if odyssey:
            value += max(value * 0.3, 555)
        if efficient:
            value *= EFFICIENT
    value = max(500, value)
    return round(value * (FIRST_DISCOVERY if first_discovery else 1))


def odyssey_client(state: CommanderState) -> bool:
    # The mapping bonus came with the 4.0 client; only a 3.x (Legacy) journal lacks it.
    return not state.session.game_version.startswith("3.")


def _kb() -> dict[str, Any]:
    return load("exploration")


def _record_value(r: dict[str, Any], odyssey: bool) -> tuple[int, int]:
    """(as scanned now, if mapped efficiently) for an unsold record."""
    first = not r.get("discovered", True)
    first_map = not r.get("mapped_before", True)
    common = {"star": r.get("star", ""), "planet": r.get("planet", ""), "terraform": r.get("terraform", ""),
              "mass": float(r.get("mass") or 0), "first_discovery": first, "first_mapped": first_map, "odyssey": odyssey}
    now = body_value(**common, mapped=bool(r.get("mapped")), efficient=bool(r.get("efficient")))
    best = now if r.get("star") or r.get("mapped") else body_value(**common, mapped=True, efficient=True)
    return now, best


def kind(star: str, planet: str, terraform: str) -> str:
    if star:
        if star in ("N", "H", "SupermassiveBlackHole"):
            return {"N": "neutron star", "H": "black hole"}.get(star, "supermassive black hole")
        if star.startswith("D"):
            return f"white dwarf ({star})"
        return f"{star} star" if len(star) <= 3 else star.replace("_", " ").lower()
    name = NAMES.get(planet, planet.lower())
    return f"terraformable {name}" if terraform in TERRAFORM else name


def unsold(state: CommanderState) -> dict[str, Any]:
    """Data aboard per system: bodies, first discoveries, value now and if every planet were mapped."""
    ody = odyssey_client(state)
    systems: dict[str, dict[str, Any]] = {}
    total = best_total = 0
    for r in state.unsold_exploration.values():
        now, best = _record_value(r, ody)
        s = systems.setdefault(r.get("system", ""), {"system": r.get("system", ""), "bodies": 0, "first": 0, "mapped": 0, "value": 0, "best": 0, "since": r.get("timestamp", "")})
        s["bodies"] += 1
        s["first"] += 0 if r.get("discovered", True) else 1
        s["mapped"] += 1 if r.get("mapped") else 0
        s["value"] += now
        s["best"] += best
        s["since"] = min(s["since"], r.get("timestamp", "")) or s["since"]
        total += now
        best_total += best
    rows = sorted(systems.values(), key=lambda s: -s["value"])
    here = (state.location.system or "").lower()
    return {
        "systems": rows, "value": total, "bodies": sum(s["bodies"] for s in rows),
        "first_discoveries": sum(s["first"] for s in rows),
        # The 20 ly rule: data from this system cannot be sold here.
        "here_unsellable": next((s["value"] for s in rows if s["system"].lower() == here), 0),
    }


def body_row(state: CommanderState, b: Body, ody: bool) -> dict[str, Any]:
    first = not b.was_discovered
    first_map = not b.was_mapped
    common = {"star": b.star_type, "planet": b.planet_class, "terraform": b.terraform_state,
              "mass": b.stellar_mass if b.star_type else b.mass_em, "first_discovery": first, "first_mapped": first_map, "odyssey": ody}
    now = body_value(**common, mapped=b.mapped_by_me, efficient=b.mapped_efficiently)
    mapped = body_value(**common, mapped=True, efficient=True) if b.planet_class and not b.mapped_by_me else now
    return {
        "body": b.body_name, "body_id": b.body_id, "kind": kind(b.star_type, b.planet_class, b.terraform_state),
        "star": bool(b.star_type), "distance_ls": round(b.distance_ls), "mass": round(common["mass"], 4),
        "terraformable": b.terraform_state in TERRAFORM, "landable": b.landable, "first_discovery": first,
        "first_mapped": first_map and bool(b.planet_class), "mapped": b.mapped_by_me, "efficient": b.mapped_efficiently,
        "value": now, "mapped_value": mapped, "gain": 0 if b.mapped_by_me or not b.planet_class else mapped - now,
        "bio": b.bio_signals,
        "notes": body_notes(b, state.bodies if state.bodies.get(b.body_id) is b else None),
    }


def system_view(state: CommanderState) -> dict[str, Any]:
    ody = odyssey_client(state)
    floor = int(_kb().get("worth_mapping_cr", 100000))
    rows = [body_row(state, b, ody) for b in state.bodies.values() if b.star_type or b.planet_class]
    for r in rows:
        r["worth_mapping"] = r["gain"] >= floor
    rows.sort(key=lambda r: (-(r["value"] + r["gain"]), r["distance_ls"]))
    return {
        "bodies": rows, "scanned": len(rows), "count": state.system_body_count, "all_found": state.system_bodies_found,
        "value": sum(r["value"] for r in rows), "if_mapped": sum(r["value"] + (r["gain"] if r["worth_mapping"] else 0) for r in rows),
        "worth_mapping": [r["body"] for r in rows if r["worth_mapping"]],
    }


def rank(state: CommanderState) -> dict[str, Any]:
    r = int(state.ranks.get("Explore", 0) or 0)
    pct = float(state.progress.get("Explore", 0) or 0)
    th = [int(x) for x in _kb().get("rank_profit", [])]
    names = RANK_NAMES["Explore"]
    out: dict[str, Any] = {"rank": r, "name": names[r] if r < len(names) else str(r), "progress": pct, "next": None, "to_next": None}
    if r + 1 < len(th) and r + 1 < len(names):
        out.update(next=names[r + 1], to_next=round((th[r + 1] - th[r]) * (100 - pct) / 100))
    return out


def edsm_estimate(raw: dict[str, Any] | None, state: CommanderState) -> dict[str, Any] | None:
    """EDSM's figures for the whole system, with the valuable bodies you have not scanned yet."""
    if not raw or "estimatedValue" not in raw:
        return None
    scanned = {b.body_name.lower() for b in state.bodies.values()}
    return {
        "value": int(raw.get("estimatedValue") or 0), "mapped": int(raw.get("estimatedValueMapped") or 0), "url": raw.get("url", ""),
        "unscanned": [{"body": v.get("bodyName", ""), "distance_ls": v.get("distance"), "value": v.get("valueMax")}
                      for v in raw.get("valuableBodies") or [] if str(v.get("bodyName", "")).lower() not in scanned],
    }


def view(state: CommanderState, edsm: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "system": state.location.system,
        "odyssey_bonus": odyssey_client(state),
        "unsold": unsold(state),
        "here": system_view(state),
        "edsm": edsm_estimate(edsm, state),
        "rank": rank(state),
        "sold_total": state.totals.exploration_sold,
        "rules": _kb().get("rules", []),
    }
