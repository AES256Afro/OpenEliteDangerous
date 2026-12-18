"""Mining hotspots: the nearest rings with hotspots of a chosen mineral (Spansh body search on
`ring_signals`), the best sell price near the commander for it, and the rings scanned in the
current system from the journal.

Spansh accepts a count range on `ring_signals` but ignores it, and its rings list every hotspot per
ring (checked live on 2026-12-18), so the search asks for any ring with the mineral and the count per
ring is checked here. Two hotspots of one mineral in a ring often overlap but not always; the
detailed surface scanner shows where they sit.
"""

from __future__ import annotations

from typing import Any

from openelite.advisor import finders
from openelite.journal.state import CommanderState
from openelite.sources import spansh
from openelite.sources.http import Cache

# Spansh's ring signal names (its RingSignals schema), the names the game's ring scan uses in English.
MINERALS = [
    "Platinum", "Painite", "Low Temperature Diamonds", "Tritium", "Void Opal", "Alexandrite", "Benitoite",
    "Grandidierite", "Monazite", "Musgravite", "Rhodplumsite", "Serendibite", "Bromellite",
    "Bertrandite", "Gallite", "Indite", "Coltan", "Lepidolite", "Uraninite", "Rutile", "Bauxite",
    "Cobalt", "Samarium", "Praseodymium", "Lithium Hydroxide", "Methane Clathrate",
    "Methanol Monohydrate Crystals", "Liquid oxygen", "Hydrogen Peroxide", "Water",
]
RESERVES = ["Pristine", "Major", "Common", "Low", "Depleted"]


def _ring_short(ring: str, body: str) -> str:
    return ring[len(body):].strip() if body and ring.startswith(body) else ring


def hotspots(
    cache: Cache, reference: str, mineral: str, *, min_count: int = 1, reserves: list[str] | None = None,
    max_ly: float = 60, size: int = 12,
) -> dict[str, Any]:
    if mineral not in MINERALS:
        raise ValueError(f"Spansh has no ring hotspot called {mineral}.")
    filt: dict[str, Any] = {"ring_signals": [{"name": [mineral], "comparison": "<=>", "value": [1, 100]}]}
    if reserves:
        bad = [r for r in reserves if r not in RESERVES]
        if bad:
            raise ValueError(f"Unknown reserve level {bad[0]}.")
        filt["reserve_level"] = {"value": list(reserves)}
    # A larger page than shown, since rings with fewer hotspots than asked are dropped here.
    raw, env = spansh.search_bodies(cache, reference, filt, [{"distance": {"direction": "asc"}}], max_ly=max_ly, size=50 if min_count > 1 else size * 2)
    rows = []
    for b in raw:
        for ring in b.get("rings") or []:
            sig = {s.get("name", ""): int(s.get("count") or 0) for s in ring.get("signals") or []}
            n = sig.get(mineral, 0)
            if n < max(1, min_count):
                continue
            rows.append({
                "system": b.get("system_name", ""), "body": b.get("name", ""), "ring": _ring_short(ring.get("name", ""), b.get("name", "")),
                "type": ring.get("type", ""), "count": n, "others": sorted(((k, v) for k, v in sig.items() if k != mineral), key=lambda kv: -kv[1]),
                "reserve": b.get("reserve_level") or "", "distance_ly": round(float(b.get("distance") or 0), 1),
                "distance_ls": round(float(b.get("distance_to_arrival") or 0)), "updated": ring.get("signals_updated_at") or "",
            })
    rows.sort(key=lambda r: (r["distance_ly"], -r["count"]))
    return {
        "reference": reference, "mineral": mineral, "min_count": min_count, "max_ly": max_ly, "rows": rows[:size],
        "spansh_url": spansh.bodies_page_url(str(env.get("search_reference") or "")), "fetched_at": env.get("fetched_at"),
    }


def best_prices(cache: Cache, state: CommanderState, mineral: str, *, max_ly: float = 60, size: int = 5) -> dict[str, Any]:
    """Where the mineral sells best near the commander, for a hold's worth of demand."""
    ship = state.current_ship
    out = finders.find_commodity(
        cache, mineral, "sell", state.location.system, pad=finders.pad_for(state), max_ly=max_ly,
        min_qty=max(1, ship.cargo_capacity if ship else 1), size=size,
    )
    return {k: out.get(k) for k in ("reference", "rows", "spansh_url", "fetched_at", "commodity")}


def _reserve_word(raw: str) -> str:
    return raw.replace("$ReserveLevel", "").replace("Resources", "").replace(";", "").strip()


def scanned_here(state: CommanderState) -> list[dict[str, Any]]:
    """Rings in the current system whose hotspots the detailed surface scanner has shown."""
    by_name = {b.body_name: b for b in state.bodies.values()}
    out = []
    for b in state.bodies.values():
        if not b.hotspots or " Ring" not in b.body_name:
            continue
        parent_name = b.body_name.rsplit(" ", 2)[0]
        parent = by_name.get(parent_name)
        ring_type = ""
        if parent:
            for r in parent.rings:
                if r.get("Name") == b.body_name:
                    ring_type = str(r.get("RingClass") or "").replace("eRingClass_", "").replace("MetalRich", "Metal Rich")
        out.append({
            "ring": b.body_name, "type": ring_type, "reserve": _reserve_word(parent.reserve_level) if parent else "",
            "distance_ls": round(parent.distance_ls) if parent and parent.distance_ls else None,
            "hotspots": sorted(b.hotspots.items(), key=lambda kv: -kv[1]),
        })
    out.sort(key=lambda r: r["ring"])
    return out


def view(state: CommanderState) -> dict[str, Any]:
    ship = state.current_ship
    mined = {sym: n for sym, n in state.cargo.items() if n > 0 and finders.commodity_name(sym) in MINERALS}
    return {
        "here": state.location.system, "minerals": MINERALS, "reserves": RESERVES, "pad": finders.pad_for(state),
        "cargo": ship.cargo_capacity if ship else 0, "scanned": scanned_here(state),
        "in_hold": [{"name": finders.commodity_name(sym), "count": n} for sym, n in sorted(mined.items(), key=lambda kv: -kv[1])],
    }
