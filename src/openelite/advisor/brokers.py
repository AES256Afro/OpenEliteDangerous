"""Technology brokers: what each unlock or pre-engineered purchase costs against what the commander
holds, which ones are already unlocked, and which ships a pre-engineered V1 SCO drive would improve.

Proof of an unlock comes from the journal's TechnologyBroker events (ItemsUnlocked) and from owning
the module, fitted or stored. Unlocks made before the oldest journal on this PC leave no trace
unless the module is still owned, so the page says "not seen" rather than "locked".
"""

from __future__ import annotations

import re
from typing import Any

from openelite.advisor import builder, finders
from openelite.journal.state import CommanderState, ShipModule
from openelite.kb.loader import load, material
from openelite.kb.names import ship_name

FSD = re.compile(r"int_hyperdrive(_overcharge)?_size(\d)_class(\d)")
RATING = {1: "E", 2: "D", 3: "C", 4: "B", 5: "A"}


def _have(state: CommanderState) -> dict[str, int]:
    m = state.materials
    return {**m.raw, **m.manufactured, **m.encoded}


def _commodity_category(symbol: str) -> str:
    return next((c["category"] for c in finders.commodities() if c["symbol"] == symbol), "")


def cost_rows(cost: list[dict[str, Any]], have: dict[str, int], cargo: dict[str, int], notes: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for c in cost:
        count = int(c["count"])
        if c.get("symbol"):
            info = material(c["symbol"])
            got = int(have.get(c["symbol"], 0))
            rows.append({
                "kind": "material", "symbol": c["symbol"], "name": info.name if info else c["symbol"], "count": count,
                "have": got, "short": max(0, count - got), "type": info.type if info else "", "grade": info.grade if info else 0,
                "tradeable": bool(info and info.tradeable),
            })
        elif c.get("commodity"):
            sym = c["commodity"]
            got = int(cargo.get(sym, 0))
            note = notes.get(sym) or {}
            rows.append({
                "kind": "commodity", "symbol": sym, "name": c.get("name") or finders.commodity_name(sym), "count": count,
                "have": got, "short": max(0, count - got), "category": _commodity_category(sym),
                "buyable": not note, "how": note.get("how", ""), "source": note.get("source", ""),
            })
        else:
            rows.append({"kind": "untracked", "symbol": "", "name": c.get("name", ""), "count": count, "have": None, "short": None})
    return rows


def owned_modules(state: CommanderState) -> list[tuple[str, str]]:
    """Every module the commander owns with where it is: (symbol, "fitted on X" or "stored at Y")."""
    out = []
    for ship in state.ships.values():
        label = ship.name or ship_name(ship.ship_type, ship.ship_type_localised)
        for m in ship.modules:
            out.append((m.item.lower(), f"fitted on {label}"))
    for sm in state.stored_modules:
        out.append((sm.name.lower(), f"stored at {sm.system}" if sm.system else "in storage"))
    return out


def _evidence(prefixes: list[str], owned: list[tuple[str, str]], unlocks: list[dict[str, Any]]) -> str:
    for u in unlocks:
        if any(u["name"].startswith(p) for p in prefixes):
            return f"Unlocked {u['when'][:10]}" if u.get("when") else "Unlocked"
    for sym, where in owned:
        if any(sym.startswith(p) for p in prefixes):
            return f"You own one, {where}"
    return ""


def _variant_status(kind: str, evidence: str, rows: list[dict[str, Any]]) -> tuple[str, int | None]:
    tracked = [r for r in rows if r["have"] is not None]
    enough = all(r["have"] >= r["count"] for r in tracked)
    times = min((r["have"] // r["count"] for r in tracked), default=0) if tracked else 0
    if kind == "unlock" and evidence:
        return "unlocked", None
    if len(tracked) < len(rows):
        return ("maybe" if enough else "short"), times
    return ("ready" if enough else "short"), times


def _pre_engineered(m: ShipModule) -> bool:
    """Increased Range plus a shorter boot time: a combination normal engineering cannot make, so
    the drive came from a broker (V1) or a Community Goal."""
    e = m.engineering
    if not e or e.blueprint_name.lower() != "fsd_longrange":
        return False
    return any("boot" in str(x.get("Label", "")).lower() and float(x.get("Value", 0)) < float(x.get("OriginalValue", 0)) for x in e.modifiers)


def sco_advice(state: CommanderState, sco: dict[str, Any], have: dict[str, int], notes: dict[str, Any]) -> list[dict[str, Any]]:
    by_size = {int(v["size"]): v for v in sco["variants"]}
    out = []
    for ship in sorted(state.ships.values(), key=lambda s: s.ship_id != state.current_ship_id):
        label = ship.name or ship_name(ship.ship_type, ship.ship_type_localised)
        row: dict[str, Any] = {"ship_id": ship.ship_id, "ship": label, "hull": ship_name(ship.ship_type, ship.ship_type_localised), "current": ship.ship_id == state.current_ship_id}
        fsd = next((m for m in ship.modules if m.slot.lower() == "frameshiftdrive"), None)
        m = FSD.match(fsd.item.lower()) if fsd else None
        seen = bool(fsd and m)
        if seen:
            size, cls, is_sco = int(m.group(2)), int(m.group(3)), bool(m.group(1))
            e = fsd.engineering
            drive = f"{size}{RATING.get(cls, '?')} {'SCO ' if is_sco else ''}drive"
            if e and e.blueprint_name:
                drive += f", {e.blueprint_name.replace('FSD_', '').replace('LongRange', 'Increased Range').replace('FastBoot', 'Faster Boot Sequence')} G{e.level}"
            row["drive"] = drive
        else:
            # Ships other than the current one have no module list in the journal until boarded; the
            # hull's FSD slot size still says which V1 drive fits.
            slot = next((x for x in builder.layout(ship.ship_type) if x["slot"] == "FrameShiftDrive"), None)
            if not slot:
                out.append({**row, "status": "unknown", "text": "The journal has not listed this ship's modules yet. Switch to it once and they appear."})
                continue
            size = int(slot["size"])
            row["drive"] = f"class {size} slot, modules not seen yet"
        if seen and _pre_engineered(fsd):
            out.append({**row, "status": "has", "text": "Already a pre-engineered drive. Nothing to gain from a V1."})
        elif size not in by_size:
            out.append({**row, "status": "none", "text": f"No pre-engineered drive is sold for class {size}. Take this one to grade 5 Increased Range at Felicity Farseer, Elvira Martuuk or Mel Brandon instead."})
        else:
            v = by_size[size]
            rows = cost_rows(v["cost"], have, state.cargo, notes)
            status, times = _variant_status("purchase", "", rows)
            text = f"A V1 SCO class {size}A has Increased Range and Faster Boot Sequence together, which engineering cannot give this drive."
            if not seen:
                text = f"This hull takes a class {size} drive, so the V1 SCO class {size}A fits. The journal has not listed this ship's modules yet: if it already carries a V1, skip it."
            out.append({**row, "status": "buy", "seen": seen, "variant": v["variant"], "cost": rows, "ready": status == "ready", "times": times, "text": text})
    return out


def brokers_view(state: CommanderState) -> dict[str, Any]:
    kb = load("brokers")
    notes = kb.get("commodity_notes") or {}
    have = _have(state)
    owned = owned_modules(state)
    unlocks = list(state.broker_unlocks)
    items = []
    for it in kb.get("items", []):
        if it["key"] == "sco-v1":
            continue
        loc_hit = next((u for u in unlocks if (u.get("localised") or "").lower().startswith(it["name"].lower())), None)
        variants = []
        for v in it["variants"]:
            rows = cost_rows(v["cost"], have, state.cargo, notes)
            evidence = _evidence(v.get("modules") or [], owned, unlocks)
            if not evidence and loc_hit and len(it["variants"]) == 1:
                evidence = f"Unlocked {loc_hit['when'][:10]}" if loc_hit.get("when") else "Unlocked"
            status, times = _variant_status(it["kind"], evidence, rows)
            variants.append({"variant": v.get("variant", ""), "status": status, "evidence": evidence, "times": times, "cost": rows})
        items.append({
            "key": it["key"], "name": it["name"], "broker": it["broker"], "kind": it["kind"], "what": it.get("what", ""),
            "variants": variants,
            "unlocked": sum(1 for v in variants if v["status"] == "unlocked"),
            "ready": sum(1 for v in variants if v["status"] == "ready"),
            "journal_note": "An unlock of this item is in the journal; which variant it was is not." if loc_hit and len(it["variants"]) > 1 else "",
        })
    sco = next((i for i in kb.get("items", []) if i["key"] == "sco-v1"), None)
    return {
        "brokers": kb.get("brokers", {}),
        "items": items,
        "sco": sco_advice(state, sco, have, notes) if sco else [],
        "sco_item": {"name": sco["name"], "what": sco.get("what", "")} if sco else None,
        "unlocks_seen": len(unlocks),
    }
