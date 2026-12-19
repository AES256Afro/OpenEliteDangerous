"""The "what do you want to do tonight?" cards.

Each card is one activity with a line written from the commander's own state: which owned
ship fits, what is missing, what is waiting. The knowledge base (kb/activities.yaml) adds
ship roles and tips; the rules here only use what the journal gives.
"""

from __future__ import annotations

from typing import Any

from openelite.advisor.howto import module_link
from openelite.journal.state import CommanderState, Ship
from openelite.kb.names import ship_name

# Ship roles from the hull alone (the loadout refines them). Symbols as the journal writes them.
ROLES: dict[str, set[str]] = {
    "explore": {"mandalay", "explorer_nx", "diamondbackxl", "asp", "krait_light", "anaconda", "dolphin",
                "orca", "python_nx", "cobramkv", "krait_mkii", "type8"},
    "mine": {"lakonminer", "python", "python_nx", "type9", "type8", "krait_mkii", "anaconda", "cutter",
             "federation_corvette", "asp", "type10", "type9_military"},
    "fight": {"vulture", "ferdelance", "mamba", "krait_mkii", "python_nx", "corsair", "typex", "typex_3",
              "federation_corvette", "cutter", "anaconda", "federation_gunship", "viper", "viper_mkiv",
              "eagle", "empire_courier", "cobramkv", "python", "type9_military", "panthermkii"},
    "haul": {"type9", "type8", "type7", "type6", "cutter", "panthermkii", "anaconda", "python", "keelback",
             "independant_trader", "hauler", "corsair"},
    "passengers": {"belugaliner", "orca", "dolphin", "python", "anaconda", "corsair"},
}

CARDS: list[dict[str, Any]] = [
    {"key": "relax", "title": "Relax: jump and scan", "tag": "low effort", "view": "exploration"},
    {"key": "mine", "title": "Mine", "tag": "credits", "view": "mining"},
    {"key": "exobio", "title": "Exobiology", "tag": "Odyssey", "view": "exobiology"},
    {"key": "fight", "title": "Fight", "tag": "bounties", "view": "activities/combat"},
    {"key": "engineer", "title": "Engineer", "tag": "progress", "view": "engineers"},
    {"key": "haul", "title": "Trade and haul", "tag": "credits", "view": "trade"},
    {"key": "onfoot", "title": "On foot", "tag": "Odyssey", "view": "activities/onfoot"},
    {"key": "missions", "title": "Missions", "tag": "", "view": "missions"},
]


def _owned_for(state: CommanderState, role: str) -> list[Ship]:
    wanted = ROLES.get(role, set())
    ships = [s for s in state.ships.values() if s.ship_type in wanted]
    cur = state.current_ship
    ships.sort(key=lambda s: (s is not cur, -(s.max_jump_range or 0), -(s.value or s.hull_value)))
    return ships


def _names(ships: list[Ship], n: int = 3) -> str:
    out = []
    for s in ships[:n]:
        label = ship_name(s.ship_type, s.ship_type_localised)
        if s.name:
            label = f"{label} \"{s.name}\""
        out.append(label)
    return ", ".join(out)


def _has(ship: Ship | None, needle: str) -> bool:
    return bool(ship and any(needle in m.item for m in ship.modules))


def _link(card: dict[str, Any], link: dict[str, str] | None) -> None:
    if link:
        card.setdefault("links", []).append(link)


def _ships(card: dict[str, Any], *symbols: str) -> None:
    for s in symbols:
        _link(card, {"label": f"Where to buy a {ship_name(s)}", "view": f"finders/ship/{s}"})


def tonight(state: CommanderState, trade_line: str = "", sight: dict[str, Any] | None = None,
            community: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    cur = state.current_ship
    cur_name = (cur.name or ship_name(cur.ship_type, cur.ship_type_localised)) if cur else "no ship"
    here = state.location.system or "unknown system"
    out: list[dict[str, Any]] = []

    for card in CARDS:
        c = dict(card)
        key = c["key"]
        lines: list[str] = []
        ready = ""
        if key == "relax":
            ex = _owned_for(state, "explore")
            if cur and cur.ship_type in ROLES["explore"]:
                lines.append(f"You are already in {cur_name}, {cur.max_jump_range:.0f} ly jump range.")
            elif ex:
                lines.append(f"Explorers you own: {_names(ex)}.")
            else:
                lines.append("No dedicated explorer owned; any ship with a fuel scoop works for a quiet loop.")
            if cur and not _has(cur, "int_fuelscoop"):
                lines.append("No fuel scoop fitted: fit one before a long loop.")
                _link(c, module_link(state, cur, "int_fuelscoop"))
            if cur and not _has(cur, "int_detailedsurfacescanner"):
                lines.append("No detailed surface scanner: mapping pays most of the money.")
                _link(c, module_link(state, cur, "int_detailedsurfacescanner_tiny"))
            if state.unsold_exploration:
                # Imported here so the advisor loads only when there is data to price.
                from openelite.advisor.exploration import unsold

                u = unsold(state)
                lines.append(f"Data aboard from {len(u['systems'])} system{'s' if len(u['systems']) != 1 else ''} worth {u['value'] / 1e6:.1f}M Cr.")
            if sight and sight.get("system"):
                gist = sight["summary"].split(". ")[0].rstrip(".")
                lines.append(f"Nearest sight: {sight['name']}, {sight['distance_ly']:,.0f} ly. {gist[:140]}.")
                c["plot"] = [sight["system"]]
            ready = "What each body pays, which to map, a Road to Riches loop"
        elif key == "mine":
            miners = _owned_for(state, "mine")
            if cur and cur.ship_type in ROLES["mine"] and _has(cur, "hpt_mininglaser"):
                lines.append(f"{cur_name} is fitted for mining ({cur.cargo_capacity} t cargo).")
            elif miners:
                lines.append(f"Mining hulls you own: {_names(miners)}.")
            else:
                lines.append("No mining hull owned. A Python Mk II or Type-8 is the usual mid-range pick.")
                _ships(c, "python_nx", "type8")
            if cur and _has(cur, "hpt_mininglaser"):
                if not _has(cur, "int_dronecontrol_collection"):
                    lines.append("No collector limpet controller fitted.")
                    _link(c, module_link(state, cur, "int_dronecontrol_collection"))
                if not _has(cur, "int_refinery"):
                    lines.append("No refinery fitted.")
                    _link(c, module_link(state, cur, "int_refinery"))
            lines.append(f"{state.totals.mined_tons} t refined since the journal started.")
            ready = "The nearest rings with hotspots for a mineral, and where it sells best"
        elif key == "exobio":
            suits = list(state.odyssey.suits_owned.values())
            artemis = any("exploration" in s.lower() or "artemis" in s.lower() for s in suits)
            if not state.session.odyssey:
                lines.append("Odyssey is off in this session; exobiology needs it.")
            elif artemis:
                lines.append("Artemis suit owned: the genetic sampler is built in.")
            else:
                lines.append("No Artemis suit seen yet. Only the Artemis carries the genetic sampler; Pioneer Supplies sells it.")
                _link(c, {"label": "Where to buy one and what it costs", "view": "path/suit/explorationsuit"})
            bio_bodies = [b for b in state.bodies.values() if b.bio_signals or any("Bio" in k for k in b.signals)]
            if bio_bodies:
                lines.append(f"{len(bio_bodies)} bod{'ies' if len(bio_bodies) != 1 else 'y'} with biological signals in {here}.")
            if state.unsold_organic:
                # Imported here so the species data loads only when there are samples to price.
                from openelite.advisor.exobiology import unsold

                u = unsold(state)
                n = len(state.unsold_organic)
                lines.append(f"{n} sample{'s' if n != 1 else ''} aboard worth {u['base'] / 1e6:.1f}M Cr; sell at Vista Genomics.")
            else:
                lines.append(f"{state.totals.organic_species_logged} species fully scanned this journal.")
            if state.session.odyssey:
                from openelite.advisor.exobiology import gaps

                gp = gaps(state)
                if gp["rows"] and gp["rows"][0]["value"]:
                    top = gp["rows"][0]
                    lines.append(f"{gp['analysed']} of {gp['total']} species analyzed in your journals; the dearest still to do is {top['name']} ({top['value'] / 1e6:.1f}M Cr).")
            ready = "What each body can grow, sample distances, species not analyzed yet and the nearest known find"
        elif key == "fight":
            fighters = _owned_for(state, "fight")
            if cur and cur.ship_type in ROLES["fight"]:
                lines.append(f"{cur_name} can fight.")
            elif fighters:
                lines.append(f"Combat hulls you own: {_names(fighters)}.")
            else:
                lines.append("No combat hull owned; a Vulture or Krait Mk II is the usual start.")
                _ships(c, "vulture", "krait_mkii")
            b = sum(state.unclaimed_bounties.values())
            if b:
                lines.append(f"{b:,} Cr in bounty vouchers waiting.")
            lines.append(f"Combat rank {state.ranks.get('Combat', 0)}, {state.progress.get('Combat', 0)}% to the next.")
            ready = "Resource sites and conflict zones near you, what to bring"
        elif key == "engineer":
            unlocked = [e for e in state.engineers.values() if e.progress == "Unlocked"]
            invited = [e for e in state.engineers.values() if e.progress == "Invited"]
            lines.append(f"{len(unlocked)} engineers unlocked, {len(state.engineers)} known.")
            if invited:
                lines.append(f"Invitation waiting from {', '.join(e.engineer for e in invited)}.")
            m = state.materials
            lines.append(f"Materials: {sum(m.raw.values())} raw, {sum(m.manufactured.values())} manufactured, "
                         f"{sum(m.encoded.values())} encoded.")
            ready = "What is missing for each engineer and where to get it"
        elif key == "haul":
            haulers = _owned_for(state, "haul")
            if cur and cur.ship_type in ROLES["haul"]:
                lines.append(f"{cur_name} carries {cur.cargo_capacity} t.")
            elif haulers:
                lines.append(f"Haulers you own: {_names(haulers)}.")
            else:
                lines.append("No hauler owned; a Type-8 or Type-9 is the usual pick.")
                _ships(c, "type8", "type9")
            lines.append(f"Trade rank {state.ranks.get('Trade', 0)}, {state.progress.get('Trade', 0)}% to the next.")
            if trade_line:
                lines.append(trade_line)
            ready = "The best trades and loops from here, sized to your hold and credits"
        elif key == "onfoot":
            if not state.session.odyssey:
                lines.append("Odyssey is off in this session.")
            else:
                suits = list(state.odyssey.suits_owned.values())
                lines.append(f"Suits seen: {len(suits)}. Soldier rank {state.ranks.get('Soldier', 0)}, "
                             f"{state.progress.get('Soldier', 0)}% to the next.")
                loc = state.location
                # Construction sites and Colonisation Ships have no mission board.
                if loc.docked and loc.station and (not loc.station_services or "missions" in loc.station_services):
                    lines.append(f"Docked at {loc.station}: the mission board here has on-foot work.")
            ready = "Settlement raids, data theft, what each suit is for"
        elif key == "missions":
            n = len(state.missions)
            if n:
                lines.append(f"{n} active mission{'s' if n != 1 else ''}.")
                systems = {m.destination_system for m in state.missions.values() if m.destination_system}
                if systems:
                    lines.append(f"Destinations: {', '.join(sorted(systems)[:3])}.")
                c["plot"] = sorted(s for s in systems if s.lower() != state.location.system.lower())[:3]
            else:
                lines.append("No active missions. Boards refresh every 10 minutes.")
            lines.append(f"{state.totals.missions_completed} completed since the journal started.")
            ready = "Track them, stack them, see where they all go"
        c["lines"] = lines
        c["ready"] = ready
        out.append(c)
        if key == "engineer" and state.powerplay.power:
            out.append(_powerplay_card(state))
        if key == "haul" and (state.depots or state.claims):
            # Imported here so the colonisation advisor loads only once a site or claim is in the journal.
            from openelite.advisor.colonisation import tonight_lines

            colony = tonight_lines(state)
            if colony:
                out.append({"key": "colonisation", "title": "Colonisation", "tag": "hauling", "view": "colonisation", "lines": colony,
                            "ready": "What each site still needs, your hold against it, markets that stock the most of it"})
    if community:
        # A goal already joined runs out on a clock, so it leads; one not joined is an option among the rest.
        joined = any(line.startswith("Your part:") for line in community["lines"])
        if joined:
            out.insert(0, community)
        else:
            out.append(community)
    return out


def _left(seconds: int) -> str:
    d, rest = divmod(max(0, seconds), 86400)
    h, rest = divmod(rest, 3600)
    return f"{d} d {h} h" if d else f"{h} h {rest // 60} min"


def _powerplay_card(state: CommanderState) -> dict[str, Any]:
    # Imported here so the Powerplay KB loads only for a pledged commander.
    from openelite.advisor.powerplay import cycle_view

    cy = cycle_view(state)
    lines = [f"The cycle turns in {_left(cy['seconds_left'])} (Thursday, about 07:00 UTC)."]
    if cy["assignments_first"]:
        lines.append("Rank 0: finish five weekly assignments from the Powerplay panel to start ranking.")
    else:
        lines.append(f"{cy['this_cycle']:,} merits this cycle. Rank {cy['rank']}, {cy['to_next']:,} merits to rank {cy['next_rank']}.")
    here = cy.get("here")
    if here and here["yours"] and here["undermining"] > here["reinforcement"]:
        lines.append(f"{here['system']} is being undermined: {here['undermining']:,} against {here['reinforcement']:,} reinforcement this cycle.")
    return {"key": "powerplay", "title": f"Powerplay for {state.powerplay.power}", "tag": "weekly", "view": "engineering/powerplay",
            "lines": lines, "ready": "Cycle countdown, rank progress, module unlocks"}
