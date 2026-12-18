"""The account check: things an experienced but inattentive player tends to leave undone.

Each rule looks at the commander state (and later the knowledge base) and returns zero or
more items. Items say what, why, and what to do, and carry an optional view link inside the
app or a system to show on the map. Severity: "do" (money or progress waiting), "soon"
(will bite), "idea" (nice to have).
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from openelite.journal.state import CommanderState
from openelite.kb.loader import load
from openelite.kb.names import rank_name, ship_name

SUPERPOWER_RANKS = {"Empire": "Imperial Navy", "Federation": "Federal Navy"}


def _explo_value(state: CommanderState) -> int:
    # Imported here so the advisor loads only when there is data to price.
    from openelite.advisor.exploration import unsold

    return int(unsold(state)["value"])


def _item(
    key: str,
    severity: str,
    title: str,
    why: str,
    action: str = "",
    view: str = "",
    system: str = "",
    link: str = "",
    amount: int = 0,
) -> dict[str, Any]:
    return {
        "key": key,
        "severity": severity,
        "title": title,
        "why": why,
        "action": action,
        "view": view,
        "system": system,
        "link": link,
        "amount": amount,
    }



def _engineer_systems() -> dict[int, str]:
    return {int(e["id"]): e.get("system", "") for e in load("engineers").get("ship_engineers", []) + load("engineers").get("odyssey_engineers", [])}

def _has_module(state: CommanderState, needle: str) -> bool:
    ship = state.current_ship
    return bool(ship and any(needle in m.item for m in ship.modules))


def worth_doing(state: CommanderState, comfort_mode: bool = True) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    ship = state.current_ship

    # Money sitting around
    bounties = sum(state.unclaimed_bounties.values())
    if bounties > 0:
        items.append(_item(
            "bounties", "do",
            f"{bounties:,} Cr in bounty vouchers not yet redeemed",
            "Vouchers are lost if the ship is destroyed. Redeem at a station of the issuing faction, "
            "or through the Record Cleaner contact (the 4.5 replacement for Interstellar Factors) for a cut.",
            "Redeem at the next station with Contacts", view="commander", amount=bounties,
        ))
    bonds = sum(state.unclaimed_bonds.values())
    if bonds > 0:
        items.append(_item(
            "bonds", "do",
            f"{bonds:,} Cr in combat bonds not yet redeemed",
            "Combat bonds pay out at any station of the awarding faction.",
            "Redeem at the next station", view="commander", amount=bonds,
        ))
    if state.unsold_exploration_systems:
        n = len(state.unsold_exploration_systems)
        items.append(_item(
            "explo-data", "do",
            f"Exploration data for {n} system{'s' if n != 1 else ''} not yet sold",
            "Sell at Universal Cartographics (any station with the service), at least 20 ly from where it was "
            "scanned. Data is lost on destruction.",
            "Sell at Universal Cartographics", view="exploration", amount=_explo_value(state),
        ))
    if state.unsold_organic:
        # Imported here so the species data loads only when there are samples to price.
        from openelite.advisor.exobiology import unsold

        n = len(state.unsold_organic)
        u = unsold(state)
        items.append(_item(
            "organic-data", "do",
            f"{n} exobiology sample{'s' if n != 1 else ''} not yet sold",
            "Vista Genomics buys them (stations with the Vista Genomics service). Lost on death."
            + (f" Up to {u['best']:,} Cr where you were first to log the species." if u["best"] > u["base"] else ""),
            "Sell at Vista Genomics", view="exobiology", amount=u["base"],
        ))

    # Promotions waiting
    for key, navy in SUPERPOWER_RANKS.items():
        if state.progress.get(key, 0) >= 100 and state.ranks.get(key, 0) < 14:
            cur = rank_name(key, state.ranks.get(key, 0))
            nxt = rank_name(key, state.ranks.get(key, 0) + 1)
            items.append(_item(
                f"promo-{key.lower()}", "do",
                f"{navy} promotion waiting: {cur} to {nxt}",
                f"Your {key} rank progress is at 100%. A promotion mission from a {key}-aligned faction "
                "unlocks the next rank (ships like the Clipper, Cutter, Corvette and permits such as Sol need these).",
                f"Take a Navy mission at any {key} station", view=f"path/rank/{key}/{state.ranks.get(key, 0) + 1}",
            ))
    for key in ("Combat", "Trade", "Explore", "Exobiologist", "Soldier"):
        if state.progress.get(key, 0) >= 95 and state.ranks.get(key, 0) < 8:
            items.append(_item(
                f"rank-{key.lower()}", "idea",
                f"{key} rank {rank_name(key, state.ranks.get(key, 0))} is {state.progress.get(key)}% to the next",
                "One more session of that activity gets the rank-up.",
                view="commander",
            ))

    # Engineers
    invited = [e for e in state.engineers.values() if e.progress == "Invited"]
    for e in invited:
        items.append(_item(
            f"engineer-invited-{e.engineer_id}", "soon",
            f"{e.engineer} has invited you but is not unlocked",
            "The invitation is in hand; the unlock step still has to be done at the workshop.",
            "Open the engineer for the unlock step", view=f"engineers/{'odyssey' if e.engineer_id >= 400000 else 'ship'}/{e.engineer_id}",
            system=str(_engineer_systems().get(e.engineer_id, "")),
        ))
    unlocked = [e for e in state.engineers.values() if e.progress == "Unlocked"]
    low = [e for e in unlocked if 0 < e.rank < 5]
    if low:
        names = ", ".join(f"{e.engineer} (G{e.rank})" for e in sorted(low, key=lambda x: -x.rank)[:4])
        items.append(_item(
            "engineer-grades", "idea",
            f"{len(low)} unlocked engineer{'s' if len(low) != 1 else ''} below grade 5 access: {names}",
            "Each modification you apply raises access. Cheap grade 1 rolls on a spare module get a "
            "workshop to grade 5 fast.",
            view="engineers",
        ))

    # Ship fit, comfort and safety
    if ship:
        if ship.rebuy and state.credits < ship.rebuy * 2:
            items.append(_item(
                "rebuy", "soon",
                f"Credits cover fewer than two rebuys of {ship_name(ship.ship_type)} ({ship.rebuy:,} Cr each)",
                "Keep at least two rebuys before risky activities, or the next loss costs the ship.",
                view="ships",
            ))
        if not _has_module(state, "hyperdrive_overcharge"):
            items.append(_item(
                "sco", "idea",
                f"No supercruise overcharge (SCO) drive on {ship.name or ship_name(ship.ship_type)}",
                "SCO frame shift drives cut long in-system trips from minutes to seconds. Same size and class "
                "as the normal drive; sold at most high-tech and industrial outfitting.",
                "Compare in Loadouts", view="ships",
            ))
        if comfort_mode:
            if not _has_module(state, "int_dockingcomputer"):
                items.append(_item(
                    "docking", "idea",
                    f"No docking computer on {ship.name or ship_name(ship.ship_type)}",
                    "A size 1 advanced docking computer (about 13,000 Cr) docks and launches for you. "
                    "Comfort setting is on.",
                    view="ships",
                ))
            if not _has_module(state, "int_supercruiseassist"):
                items.append(_item(
                    "sc-assist", "idea",
                    f"No supercruise assist on {ship.name or ship_name(ship.ship_type)}",
                    "Size 1 optional module (about 9,000 Cr). Lock a destination and it flies the approach and "
                    "drops you out at the right speed. Comfort setting is on.",
                    view="ships",
                ))
        if state.fuel_capacity and state.status and state.fuel_level / state.fuel_capacity < 0.3:
            items.append(_item(
                "fuel", "soon",
                f"Fuel at {state.fuel_level:.0f} of {state.fuel_capacity:.0f} t",
                "Refuel before undocking, or scoop at a K, G, B, F, O, A or M class star on the way.",
                view="commander",
            ))
        hot = [s for s in state.ships.values() if s.hot]
        if hot:
            names = ", ".join(s.name or ship_name(s.ship_type) for s in hot[:3])
            items.append(_item(
                "hot-ships", "soon",
                f"{len(hot)} ship{'s' if len(hot) != 1 else ''} flagged hot by the authorities: {names}",
                "A hot ship gets scanned and attacked in secure systems. Clean it through the Record Cleaner "
                "contact (fee based on the ship's value).",
                view="ships",
            ))
    if state.cargo_stolen:
        n = sum(state.cargo_stolen.values())
        items.append(_item(
            "stolen-cargo", "soon",
            f"{n} t of stolen cargo aboard",
            "Any cargo scan in a secure system means a fine or a bounty. Sell at a black market, or jettison.",
            view="commander",
        ))
    if state.loan > 0:
        items.append(_item(
            "loan", "soon", f"Outstanding loan of {state.loan:,} Cr",
            "Loans are repaid automatically from income; nothing to do but worth knowing.", view="commander",
        ))

    # Missions
    now = datetime.now(UTC)
    for m in state.missions.values():
        if not m.expiry:
            continue
        try:
            exp = datetime.strptime(m.expiry, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        except ValueError:
            continue
        left = (exp - now).total_seconds()
        if 0 < left < 6 * 3600:
            where = m.destination_system or m.destination_station or ""
            items.append(_item(
                f"mission-{m.mission_id}", "soon",
                f"Mission expires in {int(left // 3600)} h {int((left % 3600) // 60)} min: {m.name_localised or m.name}",
                f"Reward {m.reward:,} Cr" + (f", deliver to {where}" if where else "") + ".",
                view="missions", system=m.destination_system,
            ))
    in_transit = [s for s in state.ships.values() if s.in_transit]
    if in_transit:
        items.append(_item(
            "transit", "idea",
            f"{len(in_transit)} ship{'s' if len(in_transit) != 1 else ''} in transfer",
            "They arrive at the shipyard you ordered them to; nothing else to do.", view="ships",
        ))

    # Stored engineered modules far away (hint)
    eng_stored = [m for m in state.stored_modules if m.engineer_modifications]
    if eng_stored:
        systems = {m.system for m in eng_stored if m.system}
        items.append(_item(
            "stored-engineered", "idea",
            f"{len(eng_stored)} engineered modules in storage across {len(systems)} system{'s' if len(systems) != 1 else ''}",
            "Engineered modules keep their rolls. Before buying a new one, check storage; transfer costs a fraction "
            "of a new module.",
            view="ships",
        ))

    order = {"do": 0, "soon": 1, "idea": 2}
    items.sort(key=lambda i: (order.get(i["severity"], 9), -i["amount"]))
    return items
