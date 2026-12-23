"""Tips and dangers: kb/tips.yaml read against the live alert engine and the commander's state.

Each tip names the alert keys the engine raises for it, so the page can say "watched live" and how
often it fired this session. `right_now` is the short list of tips that apply to the commander's
current state without waiting for anything to happen.
"""

from __future__ import annotations

from typing import Any

from openelite.advisor.activities import comfort_kit
from openelite.advisor.hazards import scale
from openelite.journal.state import CommanderState
from openelite.kb.loader import load

SCOOPABLE = set("KGBFOAM")
DANGEROUS_STARS = {"N": "neutron star", "H": "black hole", "SupermassiveBlackHole": "supermassive black hole"}
LEGAL_DANGER = {"Wanted", "WantedEnemy", "Hostile"}
LEGAL_WARN = {"Warrant", "IllegalCargo", "PassengerWanted", "Speeding"}


def tips_kb() -> dict[str, Any]:
    return load("tips")


def tip_rows() -> list[dict[str, Any]]:
    return [t for topic in tips_kb().get("topics", []) for t in topic.get("tips", [])]


def _matches(key: str, watched: list[str]) -> bool:
    for w in watched:
        if w.endswith(":"):
            if key.startswith(w):
                return True
        elif key == w:
            return True
    return False


def _next_star(state: CommanderState) -> dict[str, Any] | None:
    route = state.nav_route or []
    here = (state.location.system or "").lower()
    for i, entry in enumerate(route):
        if str(entry.get("StarSystem", "")).lower() == here:
            return route[i + 1] if i + 1 < len(route) else None
    return route[0] if route and str(route[0].get("StarSystem", "")).lower() != here else None


def right_now(state: CommanderState, dangers: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """`dangers` is advisor.hazards.view for the current system, when it has been looked up."""
    out: list[dict[str, Any]] = []
    if dangers:
        heavy = [b for b in dangers["bodies"] if b["level"] >= 2]
        if heavy:
            out.append({"id": "high_gravity", "severity": heavy[0]["severity"], "title": f"{heavy[0]['label']} landing here: {heavy[0]['body']}, {heavy[0]['g']:.1f} g",
                        "detail": heavy[0]["meaning"], "view": "system"})
        rec = dangers["record"]
        if rec and rec["level"] != "typical":
            out.append({"id": "deadly_system", "severity": "warn", "title": f"Many ships are lost in {dangers['system']}",
                        "detail": f"{rec['per_100']:g} per 100 arrivals reported to EDSM, about {rec['typical_per_100']} is usual in busy systems.", "view": "system"})
    ship = state.current_ship
    label = (ship.name or ship.ship_type) if ship else "your ship"
    if ship and ship.rebuy:
        if state.credits < ship.rebuy:
            out.append({"id": "rebuy_check", "severity": "danger", "title": "Credits below the rebuy",
                        "detail": f"{state.credits:,} Cr against a rebuy of {ship.rebuy:,} Cr for {label}. One death and the ship is gone or on loan.",
                        "view": f"ships/{ship.ship_id}"})
        elif state.credits < 2 * ship.rebuy:
            out.append({"id": "rebuy_check", "severity": "warn", "title": "Less than two rebuys in the bank",
                        "detail": f"{state.credits:,} Cr against a rebuy of {ship.rebuy:,} Cr for {label}. Fine for hauling, thin for combat.",
                        "view": f"ships/{ship.ship_id}"})
    legal = state.legal_state
    if legal in LEGAL_DANGER or legal in LEGAL_WARN:
        out.append({"id": "wanted_status" if legal != "IllegalCargo" else "caught_illegal",
                    "severity": "danger" if legal in LEGAL_DANGER else "warn",
                    "title": f"Legal state: {legal}",
                    "detail": "Security will scan and act on it here. The crime tier decides where you can pay it off." if legal != "IllegalCargo" else "A cargo scan here turns into a fine or a bounty.",
                    "view": "system"})
    if state.fuel_capacity and not state.location.docked:
        frac = state.fuel_level / state.fuel_capacity
        if frac < 0.25:
            out.append({"id": "low_fuel", "severity": "warn" if frac > 0.05 else "danger", "title": f"Fuel at {round(frac * 100)}%",
                        "detail": "Route through scoopable stars (K, G, B, F, O, A, M) and scoop at the next one." if frac > 0.05 else "Nearly dry. Quit to the menu and call the Fuel Rats if the next star cannot be scooped.",
                        "view": "map"})
        nxt = _next_star(state)
        if nxt:
            cls = str(nxt.get("StarClass") or "")
            target = str(nxt.get("StarSystem") or "the next system")
            if cls in DANGEROUS_STARS:
                out.append({"id": "neutron_approach" if cls == "N" else "black_hole", "severity": "warn", "title": f"Next jump arrives at a {DANGEROUS_STARS[cls]} ({target})",
                            "detail": "Throttle down on arrival." + (" Ride the jet cone only on purpose." if cls == "N" else " Nothing to scoop there."), "view": f"map/{target}"})
            elif cls and cls[0] not in SCOOPABLE and frac < 0.5:
                out.append({"id": "not_scoopable_route", "severity": "info", "title": f"Next star ({cls}) cannot be scooped",
                            "detail": f"Tank at {round(frac * 100)}%. Make sure the jump after it is scoopable.", "view": f"map/{target}"})
    n_sys = len(state.unsold_exploration_systems)
    n_org = len(state.unsold_organic)
    if n_sys >= 20 or n_org >= 5:
        out.append({"id": "data_unsold", "severity": "info", "title": f"Unsold data aboard: {n_sys} systems, {n_org} organic samples",
                    "detail": "It dies with the ship. Sell at the next Universal Cartographics or Vista Genomics.", "view": "tonight"})
    if state.session.game_mode == "Open":
        out.append({"id": "open_mode", "severity": "info", "title": "Playing in Open",
                    "detail": "Other Commanders can interdict you. Solo and private groups pay the same.", "view": "commander"})
    if state.location.thargoid_war:
        out.append({"id": "thargoid_region", "severity": "info", "title": "This system has a Thargoid war state",
                    "detail": "Expect non-human signal sources; without AX weapons, run from anything above threat 3.", "view": "system"})
    return out


def tips_view(state: CommanderState, engine: Any = None, dangers: dict[str, Any] | None = None) -> dict[str, Any]:
    kb = tips_kb()
    recent = list(getattr(engine, "recent", []) or [])
    topics = []
    tip_count = 0
    watched_count = 0
    for topic in kb.get("topics", []):
        tips = []
        for t in topic.get("tips", []):
            watched = [str(w) for w in t.get("watched", []) or []]
            hits = [a for a in recent if _matches(a.key, watched)]
            tips.append({
                "id": t["id"],
                "title": t.get("title", ""),
                "text": str(t.get("text", "")).strip(),
                "trigger": str(t.get("trigger", "")).strip(),
                "watched": watched,
                "live": bool(watched),
                "fired": len(hits),
                "last": max((a.at for a in hits), default=None),
                "activities": [str(a) for a in t.get("activities", []) or []],
                "sources": [str(s) for s in t.get("sources", []) or []],
            })
            tip_count += 1
            watched_count += 1 if watched else 0
        topics.append({"key": topic["key"], "title": topic.get("title", topic["key"]), "tips": tips})
    kit = comfort_kit()
    rows = list(kit.values()) if isinstance(kit, dict) else list(kit)
    return {
        "now": right_now(state, dangers),
        "gravity_scale": scale(),
        "topics": topics,
        "comfort": {
            "kit": [{"key": r.get("key", ""), "name": r.get("name", ""), "slot": r.get("slot", ""), "cost": int(r.get("cost") or 0), "what": r.get("what", "")} for r in rows],
            "examples": [dict(e) for e in kb.get("comfort_examples", [])],
        },
        "tip_count": tip_count,
        "watched_count": watched_count,
        "alerts_total": len(recent),
    }
