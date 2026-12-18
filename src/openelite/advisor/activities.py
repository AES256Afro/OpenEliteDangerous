"""Activities: what the commander can do tonight, tied to their own fleet and location.

The knowledge base (kb/activities.yaml, kb/ships.yaml) says what each activity wants. This module
joins it with the commander's state: which owned ship fits best and what its build is missing,
which top hull they do not own yet and where it is sold, and what in the current (or chosen)
system is worth doing right now. Nothing here reads the network itself; the server passes in a
`Lookup` for coordinates and a `shipyard` callable for Spansh so the rules stay testable.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import lru_cache
from typing import Any

from openelite.advisor.howto import module_link
from openelite.advisor.system_story import from_journal, story
from openelite.galaxy.map import Lookup, _dist, kb_places
from openelite.journal.state import CommanderState, Ship
from openelite.kb.loader import load
from openelite.kb.modules import ships_db
from openelite.kb.names import RANK_NAMES, ship_name

TIER_ORDER = {"budget": 0, "mid": 1, "meta": 2, "comfort": 3}
TIER_WEIGHT = {"budget": 1.0, "mid": 2.0, "meta": 3.0, "comfort": 3.0}

INARA_NEAREST_SYSTEMS = "https://inara.cz/elite/nearest-systems/"
INARA_NEAREST_STATIONS = "https://inara.cz/elite/nearest-stations/"
SPANSH_STATIONS = "https://spansh.co.uk/stations"

# Journal StationServices values (lower case) worth pointing at per activity. Pioneer Supplies is "shop".
SERVICES: dict[str, list[tuple[str, str]]] = {
    "combat": [("shipyard", "Shipyard"), ("outfitting", "Outfitting"), ("contacts", "Administrative contact (redeem bounties)")],
    "conflict": [("frontlinesolutions", "Frontline Solutions (ground conflict zones)"), ("outfitting", "Outfitting"), ("contacts", "Combat bond contact")],
    "ax": [("techbroker", "Technology broker"), ("outfitting", "Outfitting"), ("shipyard", "Shipyard")],
    "mining": [("commodities", "Commodities market"), ("outfitting", "Outfitting"), ("refinery", "Refinery contact")],
    "exploration": [("exploration", "Universal Cartographics"), ("outfitting", "Outfitting")],
    "exobiology": [("vistagenomics", "Vista Genomics (sell organic data)"), ("shop", "Pioneer Supplies (Artemis suit)"), ("exploration", "Universal Cartographics")],
    "trading": [("commodities", "Commodities market"), ("shipyard", "Shipyard")],
    "colonization": [("commodities", "Commodities market"), ("refinery", "Refinery contact"), ("colonisationcontribution", "Colonisation contribution")],
    "smuggling": [("blackmarket", "Black market"), ("commodities", "Commodities market")],
    "passengers": [("crewlounge", "Passenger lounge"), ("outfitting", "Outfitting")],
    "missions": [("missions", "Mission board"), ("contacts", "Contacts")],
    "piracy": [("blackmarket", "Black market"), ("outfitting", "Outfitting")],
    "onfoot": [("shop", "Pioneer Supplies"), ("bartender", "Bartender (on-foot goods and data)"), ("frontlinesolutions", "Frontline Solutions"), ("apexinterstellar", "Apex Interstellar")],
    "powerplay": [("powerplay", "Power contact"), ("commodities", "Commodities market")],
    "community": [("missions", "Mission board (community goal sign-up)")],
}

STATE_FOR_ACTIVITY: dict[str, set[str]] = {
    "combat": {"Civil Unrest", "Lockdown", "Pirate Attack", "Outbreak", "Terrorist Attack"},
    "missions": {"Civil Unrest", "Pirate Attack", "Boom", "Outbreak", "Famine", "Infrastructure Failure"},
    "trading": {"Boom", "Famine", "Outbreak", "Blight", "Drought", "Infrastructure Failure"},
    "smuggling": {"Civil Unrest", "Lockdown", "Outbreak", "Famine"},
    "piracy": {"Boom", "Civil Unrest"},
    "onfoot": {"Civil Unrest", "Infrastructure Failure"},
}

RING_WORDS = {
    "ering class_metalic": "metallic", "eringclass_metalic": "metallic", "eringclass_metallic": "metallic",
    "eringclass_metalrich": "metal rich", "eringclass_icy": "icy", "eringclass_rocky": "rocky",
}

STAR_WARNINGS = {
    "N": "Neutron star: supercharge in the jet cone with a scoop fitted, never drop to normal space inside it.",
    "H": "Black hole: not scoopable, the lensing hides the exclusion zone. Throttle down on arrival.",
}


# ----------------------------------------------------------------------------- knowledge base
@lru_cache(maxsize=1)
def activities_kb() -> dict[str, Any]:
    return load("activities")


@lru_cache(maxsize=1)
def ships_kb() -> dict[str, dict[str, Any]]:
    return {str(row["symbol"]).lower(): row for row in load("ships").get("ships", [])}


def activity_rows() -> list[dict[str, Any]]:
    return list(activities_kb().get("activities", []))


def activity_row(key: str) -> dict[str, Any] | None:
    return next((a for a in activity_rows() if a.get("key") == key), None)


def comfort_kit() -> dict[str, dict[str, Any]]:
    return {item["key"]: item for item in activities_kb().get("comfort_kit", [])}


def hull_cost(row: dict[str, Any]) -> int:
    """Shipyard price with stock modules: coriolis-data when it has the hull, else the KB figure."""
    cid = row.get("coriolis")
    if cid:
        db = ships_db()
        if cid in db and db[cid].get("retailCost"):
            return int(db[cid]["retailCost"])
    return int(row.get("hull_cost") or 0)


def _ring_word(ring: dict[str, Any]) -> str:
    cls = str(ring.get("RingClass") or ring.get("ring_class") or "").lower().replace(" ", "")
    for k, v in RING_WORDS.items():
        if k.replace(" ", "") == cls:
            return v
    return cls.replace("eringclass_", "") or "unknown"


def _has(ship: Ship | None, needles: list[str]) -> bool | None:
    """True or False from the fitted loadout; None when the journal has not listed the ship's modules
    yet (stored ships stay unknown until the commander boards them)."""
    if not ship or not ship.modules:
        return None
    items = [m.item.lower() for m in ship.modules]
    return any(n in item for n in needles for item in items)


def _rank_need(row: dict[str, Any], state: CommanderState) -> dict[str, Any] | None:
    need = row.get("rank") or {}
    if not need:
        return None
    (track, name), = need.items()
    names = RANK_NAMES.get(track, [])
    want = names.index(name) if name in names else None
    have = int(state.ranks.get(track, 0))
    return {
        "track": track,
        "name": name,
        "have": names[have] if have < len(names) else str(have),
        "met": want is not None and have >= want,
        "path": f"path/rank/{track}/{want}" if want is not None else "",
    }


# ----------------------------------------------------------------------------- ships
def _ship_label(ship: Ship) -> tuple[str, str]:
    display = ship_name(ship.ship_type, ship.ship_type_localised)
    return (ship.name or display), display


def _tier_for(symbol: str, act: dict[str, Any]) -> str | None:
    tiers = [s["tier"] for s in act.get("ships", []) if str(s.get("symbol", "")).lower() == symbol]
    if not tiers:
        return None
    return max(tiers, key=lambda t: TIER_WEIGHT.get(t, 0))


def _module_checks(ship: Ship | None, act: dict[str, Any], state: CommanderState | None = None) -> list[dict[str, Any]]:
    out = []
    for m in act.get("modules", []):
        needles = [n.lower() for n in m.get("any", [])]
        row = {"name": m["name"], "why": m.get("why", ""), "have": _has(ship, needles)}
        if row["have"] is False and state is not None:
            # The first family with a single sensible pick for this ship (weapons have none).
            row["buy"] = next((lk for lk in (module_link(state, ship, n) for n in needles) if lk), None)
        out.append(row)
    return out


def _comfort_checks(ship: Ship | None, act: dict[str, Any]) -> list[dict[str, Any]]:
    kit = comfort_kit()
    out = []
    for key in act.get("comfort", []):
        item = kit.get(key)
        if not item:
            continue
        out.append({
            "key": key, "name": item["name"], "what": item.get("what", ""), "cost": int(item.get("cost") or 0),
            "slot": item.get("slot", ""), "have": _has(ship, [n.lower() for n in item.get("any", [])]),
        })
    return out


def _candidates(state: CommanderState, act: dict[str, Any]) -> list[Ship]:
    kb = ships_kb()
    wanted_roles = set(act.get("roles", []))
    listed = {str(s.get("symbol", "")).lower() for s in act.get("ships", [])}
    out = []
    for ship in state.ships.values():
        sym = (ship.ship_type or "").lower()
        roles = set((kb.get(sym) or {}).get("roles", []))
        if sym in listed or roles & wanted_roles:
            out.append(ship)
    return out


def ship_card(state: CommanderState, ship: Ship, act: dict[str, Any]) -> dict[str, Any]:
    name, display = _ship_label(ship)
    mods = _module_checks(ship, act, state)
    comfort = _comfort_checks(ship, act)
    tier = _tier_for((ship.ship_type or "").lower(), act)
    is_current = ship.ship_id == state.current_ship_id
    known = bool(ship.modules)
    have = sum(1 for m in mods if m["have"])
    fit = TIER_WEIGHT.get(tier or "", 0.5) + ((3.0 * have / len(mods)) if (mods and known) else 1.5) + (0.5 if is_current else 0.0)
    if is_current:
        where = state.location.system + (f", {state.location.station}" if state.location.station else "")
    else:
        where = ship.stored_system + (f", {ship.stored_station}" if ship.stored_station else "")
    return {
        "ship_id": ship.ship_id,
        "name": name,
        "display_name": display,
        "ship_type": ship.ship_type,
        "tier": tier,
        "is_current": is_current,
        "in_transit": ship.in_transit,
        "where": where,
        "value": ship.value or (ship.hull_value + ship.modules_value),
        "jump": ship.max_jump_range,
        "cargo": ship.cargo_capacity,
        "loadout_known": known,
        "modules": mods,
        "missing": [m["name"] for m in mods if m["have"] is False],
        "comfort": comfort,
        "comfort_missing": [c["name"] for c in comfort if c["have"] is False],
        "fit": round(fit, 2),
        "links": {"ship": f"ships/{ship.ship_id}", "engineering": f"engineering/ship/{ship.ship_id}"},
    }


def your_ships(state: CommanderState, act: dict[str, Any]) -> list[dict[str, Any]]:
    cards = [ship_card(state, s, act) for s in _candidates(state, act)]
    cards.sort(key=lambda c: (-c["fit"], -c["value"]))
    return cards


def tiers(state: CommanderState, act: dict[str, Any]) -> list[dict[str, Any]]:
    kb = ships_kb()
    owned: dict[str, Ship] = {}
    for s in state.ships.values():
        owned.setdefault((s.ship_type or "").lower(), s)
    out = []
    for row in act.get("ships", []):
        sym = str(row.get("symbol", "")).lower()
        ship = kb.get(sym) or {}
        o = owned.get(sym)
        build = row.get("build") or []
        out.append({
            "tier": row["tier"],
            "symbol": sym,
            "name": ship.get("name") or ship_name(sym),
            "maker": ship.get("maker", ""),
            "size": ship.get("size", ""),
            "hull_cost": hull_cost(ship) if ship else 0,
            "build": [int(build[0]), int(build[1])] if len(build) == 2 else None,
            "note": row.get("note", ""),
            "sco": bool(ship.get("sco")),
            "available": ship.get("available", "credits"),
            "rank": _rank_need(ship, state) if ship else None,
            "owned": o is not None,
            "owned_ship_id": o.ship_id if o else None,
        })
    out.sort(key=lambda t: (TIER_ORDER.get(t["tier"], 9), t["hull_cost"]))
    return out


def buy_suggestions(state: CommanderState, act: dict[str, Any], reference_system: str,
                    shipyard: Callable[[str, str], list[dict[str, Any]]] | None = None, limit: int = 2) -> list[dict[str, Any]]:
    """The top hulls for this activity that the commander does not own, cheapest meta first, with
    the nearest shipyard that sells each when a Spansh lookup is available."""
    kb = ships_kb()
    owned = {(s.ship_type or "").lower() for s in state.ships.values()}
    owned_tiers = {_tier_for(sym, act) for sym in owned}
    # Someone who already flies a meta hull is only shown the other meta hulls, never a step down.
    tiers_wanted = ("meta",) if owned_tiers & {"meta", "comfort"} else ("meta", "mid")
    rows = [r for r in act.get("ships", []) if r["tier"] in tiers_wanted and str(r.get("symbol", "")).lower() not in owned]

    def order(r: dict[str, Any]) -> tuple[int, int, int]:
        ship = kb.get(str(r.get("symbol", "")).lower()) or {}
        rank = _rank_need(ship, state) if ship else None
        return (0 if r["tier"] == "meta" else 1, 0 if (rank is None or rank["met"]) else 1, hull_cost(ship))

    rows.sort(key=order)
    seen: set[str] = set()
    out = []
    for r in rows:
        sym = str(r.get("symbol", "")).lower()
        if sym in seen:
            continue
        seen.add(sym)
        ship = kb.get(sym) or {}
        cost = hull_cost(ship) if ship else 0
        build = r.get("build") or []
        rank = _rank_need(ship, state) if ship else None
        entry: dict[str, Any] = {
            "symbol": sym,
            "name": ship.get("name") or ship_name(sym),
            "maker": ship.get("maker", ""),
            "size": ship.get("size", ""),
            "tier": r["tier"],
            "note": r.get("note", ""),
            "hull_cost": cost,
            "build": [int(build[0]), int(build[1])] if len(build) == 2 else None,
            "sco": bool(ship.get("sco")),
            "available": ship.get("available", "credits"),
            "kb_note": ship.get("note", ""),
            "rank": rank,
            "affordable_hull": state.credits >= cost > 0,
            "affordable_build": bool(build) and state.credits >= int(build[0]),
            "credits": state.credits,
            "where": [],
            "where_error": "",
            "links": [
                {"name": "Spansh station search", "url": SPANSH_STATIONS},
                {"name": "Inara nearest stations", "url": INARA_NEAREST_STATIONS},
            ],
        }
        if shipyard and ship.get("spansh") and reference_system and entry["available"] == "credits":
            try:
                entry["where"] = shipyard(ship["spansh"], reference_system)
            except Exception as e:  # network; the page still works without it
                entry["where_error"] = f"Spansh did not answer: {e}"
        out.append(entry)
        if len(out) >= limit:
            break
    return out


# ----------------------------------------------------------------------------- requirements
def requirements(state: CommanderState, act: dict[str, Any]) -> list[dict[str, Any]]:
    out = []
    needs = act.get("needs") or {}
    if needs.get("odyssey"):
        out.append({
            "name": "Odyssey",
            "met": bool(state.session.odyssey),
            "detail": "This session runs Odyssey." if state.session.odyssey else "Odyssey is off in this session (or the journal has not said yet). The activity needs it.",
        })
    suits = {str(v).lower() for v in state.odyssey.suits_owned.values()}
    for s in act.get("suits", []):
        sym = str(s.get("symbol", "")).lower()
        name = s.get("name", sym)
        have = any(sym in v or name.split()[0].lower() in v for v in suits)
        # A suit the journal has not named is not proof of absence: the game lists one when it is
        # bought or switched to. So this never blocks an activity.
        out.append({"name": name, "kind": "suit", "met": True if have else None,
                    "detail": s.get("why", "") + ("" if have else " Not seen in this journal yet; the game lists a suit when you buy it or switch to it."),
                    "path": f"path/suit/{sym}"})
    kb = ships_kb()
    for row in act.get("ships", []):
        ship = kb.get(str(row.get("symbol", "")).lower()) or {}
        rank = _rank_need(ship, state) if ship else None
        if rank and row["tier"] == "meta":
            out.append({
                "name": f"{ship.get('name')}: {rank['track']} rank {rank['name']}",
                "kind": "rank",
                "met": rank["met"],
                "detail": f"You are {rank['have']}. The other hulls in the list need no rank." if not rank["met"] else f"You hold {rank['have']}.",
                "path": rank["path"],
            })
    return out


# ----------------------------------------------------------------------------- near you
def _system_context(state: CommanderState, sysrec: dict[str, Any] | None) -> tuple[dict[str, Any], dict[str, Any]]:
    """(sysrec, story) for the current system or a chosen one."""
    if sysrec is None:
        sysrec = from_journal(state)
    st = story(sysrec, state)
    return sysrec, st


def near_targets(state: CommanderState, act: dict[str, Any], sysrec: dict[str, Any], st: dict[str, Any],
                 lookup: Lookup | None = None) -> list[dict[str, Any]]:
    key = act["key"]
    here = bool(sysrec.get("here"))
    name = sysrec.get("system") or state.location.system or ""
    detectors = set(act.get("near", []))
    out: list[dict[str, Any]] = []
    loc = state.location
    sec = (sysrec.get("security") or "").strip()

    def add(kind: str, title: str, detail: str = "", **extra: Any) -> None:
        out.append({"kind": kind, "title": title, "detail": detail, **extra})

    if "conflicts" in detectors:
        wars = [c for c in st.get("conflicts", []) if c.get("war_type") in ("war", "civilwar")]
        for c in wars:
            a, b = c["sides"][0], c["sides"][1]
            add("conflict", f"{c['kind_word'].capitalize()}: {a['name']} against {b['name']}", c.get("text", ""), view=f"system/{name}")
        if not wars:
            add("conflict", "No war or civil war here", "Conflict zones only appear where two factions fight. Inara lists nearby systems by state.", link=INARA_NEAREST_SYSTEMS)

    if "security" in detectors and sec:
        low = sec.lower()
        if "high" in low:
            detail = {"combat": "Police arrive fast at Low and High RES and do half the work; assists pay full vouchers.",
                      "smuggling": "Scans on every approach and a fast response. Carry no bounty in here.",
                      "piracy": "Security above Low is the wrong place to work.",
                      "trading": "The safest place to sell a full hold."}.get(key, "Security is high.")
        elif "medium" in low:
            detail = "Some police, slower response."
        elif "low" in low:
            detail = {"combat": "Few police. Expect Enforcers and pirates in the lanes.",
                      "trading": "Low security systems now spawn Enforcers who pirate valuable cargo (4.5.0.0)."}.get(key, "Few police. Enforcers and pirates work the lanes.")
        else:
            detail = {"smuggling": "A Criminal system: illegal goods sell openly at the market.",
                      "piracy": "No security, and no bounty for crimes against non-local factions."}.get(key, "No security forces here.")
        add("security", f"{sec} security", detail)

    if "states" in detectors:
        wanted = STATE_FOR_ACTIVITY.get(key, set())
        for s in st.get("states", []):
            if s.get("pending") or s["state"] not in wanted:
                continue
            add("state", f"{s['faction']}: {s['state']}", s.get("for_you") or s.get("meaning", ""), view=f"system/{name}")

    if "rings" in detectors or "hotspots" in detectors:
        if here:
            for b in state.bodies.values():
                if not b.rings:
                    continue
                words = sorted({_ring_word(r) for r in b.rings})
                reserve = b.reserve_level.replace("$ReserveLevel", "").replace(";", "").strip() or "unknown reserves"
                if key == "mining":
                    use = []
                    if "metallic" in words:
                        use.append("laser platinum")
                    if "icy" in words:
                        use.append("cores for Void Opals and Low Temperature Diamonds")
                    if "metal rich" in words:
                        use.append("painite and platinum cores")
                    detail = f"{', '.join(words)} ring, {reserve.lower()}." + (f" Good for {', '.join(use)}." if use else " Rocky rings pay little.")
                else:
                    detail = f"{', '.join(words)} ring, {reserve.lower()}. Resource extraction sites show in the nav panel within about 1,000 ls."
                add("ring", f"{b.body_name}: ringed", detail, body=b.body_name)
                if "hotspots" in detectors and b.hotspots:
                    hs = ", ".join(f"{n}x {c}" for c, n in sorted(b.hotspots.items(), key=lambda kv: -kv[1]))
                    add("hotspot", f"{b.body_name}: hotspots {hs}", "Drop between two overlapping hotspots of the mineral you want.", body=b.body_name)
        elif name:
            add("ring", "Ring details come from your own scans", f"Jump to {name} and honk; the bodies and rings fill in here. Spansh lists ringed bodies with reserves for any system.", link="https://spansh.co.uk/bodies")

    if "nav_beacon" in detectors and (sysrec.get("population") or 0) > 0:
        add("beacon", "Nav beacon near the main star", "Every inhabited system has one. A Compromised Nav Beacon ('System Link Error' on entry) has no security and the same high-bounty ships as a hazardous RES.")

    if "bio" in detectors:
        if here:
            found = False
            for b in state.bodies.values():
                n = sum(c for k, c in b.signals.items() if "bio" in k.lower())
                if not n and not b.genuses:
                    continue
                found = True
                g = b.surface_gravity / 9.81 if b.surface_gravity else 0.0
                parts = []
                if b.genuses:
                    parts.append(", ".join(b.genuses))
                if b.atmosphere:
                    parts.append(b.atmosphere)
                if g:
                    parts.append(f"{g:.2f} g" + (" (high, land slowly)" if g > 1.0 else ""))
                if not b.landable and b.scan_type:
                    parts.append("not landable")
                add("bio", f"{b.body_name}: {n or len(b.genuses)} biological signal{'s' if (n or len(b.genuses)) != 1 else ''}", "; ".join(parts) or "Map it with the DSS to see the genera.", body=b.body_name)
            if not found:
                add("bio", "No biological signals seen here yet", "Honk, then check the FSS and the system map Features tab. Thin water and sulphur dioxide atmospheres pay best.")
        else:
            add("bio", "Body details come from your own scans", f"Jump to {name} and honk; bodies with biological signals fill in here.", link="https://spansh.co.uk/bodies")

    if "stars" in detectors and here:
        for b in state.bodies.values():
            w = STAR_WARNINGS.get((b.star_type or "").upper()[:1] if b.star_type in ("N", "H") else "")
            if b.star_type.upper().startswith("D") and len(b.star_type) <= 3 and b.star_type != "":
                w = "White dwarf: a short cone and a large exclusion zone. Skip the boost in a small or fragile ship."
            if w:
                add("star", f"{b.body_name}: {b.star_type} star", w, body=b.body_name)

    if "route" in detectors and state.nav_route:
        nxt = [r for r in state.nav_route if (r.get("StarSystem") or "").lower() != (loc.system or "").lower()][:3]
        if nxt:
            scoop = {"O", "B", "A", "F", "G", "K", "M"}
            parts = [f"{r.get('StarSystem')} ({r.get('StarClass')}{', scoopable' if str(r.get('StarClass', ''))[:1].upper() in scoop else ', not scoopable'})" for r in nxt]
            add("route", f"Route plotted, {len(state.nav_route) - 1} jump{'s' if len(state.nav_route) - 1 != 1 else ''}", "Next: " + "; ".join(parts), view="map")

    if "unsold" in detectors:
        n_sys = len(state.unsold_exploration_systems)
        n_org = len(state.unsold_organic)
        if n_sys or n_org:
            parts = []
            if n_sys:
                parts.append(f"{n_sys} system{'s' if n_sys != 1 else ''} of cartography")
            if n_org:
                parts.append(f"{n_org} organic sample{'s' if n_org != 1 else ''}")
            add("unsold", "Unsold data aboard: " + " and ".join(parts), "Lost if the ship is destroyed. Sell at Universal Cartographics or Vista Genomics at least 20 ly from the source.")

    if "bounties" in detectors:
        total = sum(state.unclaimed_bounties.values())
        if total:
            add("vouchers", f"{total:,} Cr in bounty vouchers waiting", "Redeem at any Administrative Contact in any system; no local bonus since 4.5.")
    if "bonds" in detectors:
        total = sum(state.unclaimed_bonds.values())
        if total:
            add("vouchers", f"{total:,} Cr in combat bonds waiting", "Redeem at the Combat Bond contact of the issuing faction.")

    if "services" in detectors and here and loc.docked and loc.station:
        svc = {s.lower() for s in loc.station_services}
        hits = [label for k, label in SERVICES.get(key, []) if k in svc]
        if hits:
            add("services", f"At {loc.station}: {', '.join(hits)}", "Docked here now.")
    if "vista" in detectors and here and loc.docked and "vistagenomics" in {s.lower() for s in loc.station_services}:
        add("services", f"Vista Genomics at {loc.station}", "Sell organic data here before you fly on.")

    if "missions" in detectors and state.missions:
        words = {"combat": ("massacre", "assassin"), "conflict": ("massacre", "war"), "missions": (), "trading": ("delivery", "collect"),
                 "passengers": ("passenger",), "onfoot": ("onfoot",), "smuggling": ("smuggl", "illegal")}.get(key, ())
        picked = [m for m in state.missions.values() if not words or any(w in (m.name or "").lower() for w in words)]
        if picked:
            dests = sorted({m.destination_system for m in picked if m.destination_system})[:3]
            add("missions", f"{len(picked)} active mission{'s' if len(picked) != 1 else ''}", ("Destinations: " + ", ".join(dests)) if dests else "", view="missions")

    if "powerplay" in detectors:
        if state.powerplay.power:
            add("powerplay", f"Pledged to {state.powerplay.power}, rank {state.powerplay.rank}, {state.powerplay.merits:,} merits", st.get("powerplay") or "")
        elif st.get("powerplay"):
            add("powerplay", "Powerplay here", st["powerplay"])

    if "carrier" in detectors and state.carrier.get("Location"):
        add("carrier", f"Your carrier is in {state.carrier.get('Location')}", "Park it at the ring or the market and sell in bulk later.", view=f"map/{state.carrier.get('Location')}")

    if "community" in detectors:
        for cg in state.community_goals[:3]:
            add("community", cg.get("Title") or cg.get("title") or "Community goal", f"{cg.get('SystemName') or cg.get('system', '')} {cg.get('MarketName') or ''}".strip(), view="goals")

    if "thargoid_region" in detectors:
        detail = "Non-Human Signal Sources are in the Pleiades (about 175 ly around Merope), the Coalsack and Witch Head nebulae; AX conflict zones only in the California Nebula around HIP 18390."
        extra: dict[str, Any] = {"view": "map/Merope"}
        if lookup and loc.star_pos:
            try:
                got = lookup.coords(["Merope", "HIP 18390"])
                parts = []
                if got.get("merope"):
                    parts.append(f"Merope {_dist(loc.star_pos, got['merope']):.0f} ly")
                if got.get("hip 18390"):
                    parts.append(f"HIP 18390 {_dist(loc.star_pos, got['hip 18390']):.0f} ly")
                if parts:
                    extra["distance_text"] = ", ".join(parts) + " from here"
            except Exception:  # network
                pass
        if sysrec.get("thargoid_war") and sysrec["thargoid_war"].get("CurrentState"):
            detail = f"Thargoid activity reported here: {sysrec['thargoid_war'].get('CurrentState')}. " + detail
        add("region", "Where the Thargoids are", detail, **extra)

    return out


def materials_near(state: CommanderState, lookup: Lookup | None, limit: int = 5) -> list[dict[str, Any]]:
    """Knowledge-base material sites sorted by distance from the commander, when coordinates are known."""
    if not state.location.star_pos:
        return []
    places = [p for p in kb_places() if p["kind"] == "material"]
    names = sorted({p["system"] for p in places})
    known: dict[str, list[float]] = {}
    for v in state.visited.values():
        if v.star_pos:
            known[v.name.lower()] = list(v.star_pos)
    if state.location.system and state.location.star_pos:
        known[state.location.system.lower()] = list(state.location.star_pos)
    missing = [n for n in names if n.lower() not in known]
    if lookup and missing:
        try:
            known.update(lookup.coords(missing))
        except Exception:  # network
            pass
    out = []
    for p in places:
        pos = known.get(p["system"].lower())
        if not pos:
            continue
        out.append({**p, "distance": round(_dist(state.location.star_pos, pos), 1), "view": f"map/{p['system']}"})
    out.sort(key=lambda p: p["distance"])
    seen: set[str] = set()
    nearest = []
    for p in out:
        if p["name"] in seen:
            continue
        seen.add(p["name"])
        nearest.append(p)
    return nearest[:limit]


# ----------------------------------------------------------------------------- public
def _system_summary(state: CommanderState, sysrec: dict[str, Any]) -> dict[str, Any]:
    return {
        "name": sysrec.get("system") or state.location.system or "",
        "here": bool(sysrec.get("here")),
        "security": sysrec.get("security") or "",
        "population": sysrec.get("population") or 0,
        "controlling_faction": sysrec.get("controlling_faction") or "",
        "source": sysrec.get("source", "journal"),
    }


def activities_index(state: CommanderState, sysrec: dict[str, Any] | None = None, lookup: Lookup | None = None) -> dict[str, Any]:
    sysrec, st = _system_context(state, sysrec)
    cards = []
    for act in activity_rows():
        ships = your_ships(state, act)
        pick = ships[0] if ships else None
        reqs = requirements(state, act)
        blocked = [r for r in reqs if r["met"] is False and r.get("kind") is None]
        near = near_targets(state, act, sysrec, st, None)
        live = [n for n in near if n["kind"] not in ("conflict",) or "No war" not in n["title"]]
        buy = buy_suggestions(state, act, "", None, limit=1)
        cards.append({
            "key": act["key"],
            "title": act["title"],
            "short": act.get("short", ""),
            "group": act.get("group", "other"),
            "tag": act.get("tag", ""),
            "needs_ok": not blocked,
            "needs_text": "; ".join(r["name"] + ": " + r["detail"] for r in blocked),
            "pick": {"ship_id": pick["ship_id"], "name": pick["name"], "display_name": pick["display_name"], "tier": pick["tier"], "missing": pick["missing"], "is_current": pick["is_current"], "loadout_known": pick["loadout_known"]} if pick else None,
            "buy": {"name": buy[0]["name"], "hull_cost": buy[0]["hull_cost"], "affordable_hull": buy[0]["affordable_hull"]} if buy else None,
            "near_count": len(live),
            "near_top": live[0]["title"] if live else "",
            "income": act.get("income", {}),
        })
    return {
        "system": _system_summary(state, sysrec),
        "activities": cards,
        "hge_here": st.get("hge", []),
        "materials_near": materials_near(state, lookup),
        "groups": [
            {"key": "combat", "title": "Fight"},
            {"key": "credits", "title": "Earn"},
            {"key": "explore", "title": "Explore"},
            {"key": "odyssey", "title": "On foot"},
            {"key": "other", "title": "Long games"},
        ],
    }


def activity_detail(key: str, state: CommanderState, sysrec: dict[str, Any] | None = None, lookup: Lookup | None = None,
                    shipyard: Callable[[str, str], list[dict[str, Any]]] | None = None) -> dict[str, Any] | None:
    act = activity_row(key)
    if not act:
        return None
    sysrec, st = _system_context(state, sysrec)
    ref = sysrec.get("system") or state.location.system or ""
    ships = your_ships(state, act)
    out = {k: v for k, v in act.items() if k not in ("modules", "comfort", "ships", "roles", "near")}
    out.update({
        "system": _system_summary(state, sysrec),
        "requirements": requirements(state, act),
        "your_ships": ships,
        "pick": ships[0] if ships else None,
        "buy": buy_suggestions(state, act, ref, shipyard),
        "tiers": tiers(state, act),
        "near": near_targets(state, act, sysrec, st, lookup),
        "comfort_kit": _comfort_checks(ships[0] and state.ships.get(ships[0]["ship_id"]), act) if ships else _comfort_checks(None, act),
        "module_checks": _module_checks(None, act),
        "story_options": [o for o in st.get("options", []) if o.get("kind") in {"combat": ("fight", "bounty"), "conflict": ("fight",), "missions": ("missions",), "trading": ("trade",)}.get(key, ())],
        "tier_meanings": activities_kb().get("tiers", {}),
    })
    return out
