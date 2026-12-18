"""How to get from where the player stands to something a page says is missing: a suit, or the navy
rank a ship needs. A path is a list of steps filled in from the player's own journal (credits, rank,
the station they are docked at, the factions around them), each linking to the page of this app or
the site that does that step. Station searches come in as callables so this stays testable offline.
The game facts are in kb/howto.yaml with their sources."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from openelite.journal.state import CommanderState, Ship
from openelite.kb.loader import load
from openelite.kb.names import RANK_NAMES, ship_name

Rows = list[dict[str, Any]]
NO_SPANSH = "Spansh did not answer, so there is no list here; the Find a station link searches again."


def kb() -> dict[str, Any]:
    return load("howto")


def _sources(what: str) -> list[dict[str, str]]:
    return [{"label": s["label"], "url": s["url"]} for s in kb()["sources"] if s.get("for") == what]


def _step(text: str, status: str = "todo", detail: str = "", links: list[dict[str, str]] | None = None,
          stations: Rows | None = None) -> dict[str, Any]:
    """status: done (the journal shows it), next (do this now), todo, or info (worth knowing)."""
    return {"text": text, "status": status, "detail": detail, "links": links or [], "stations": stations or []}


def _view(label: str, view: str) -> dict[str, str]:
    return {"label": label, "view": view}


def _plot(system: str) -> dict[str, str]:
    return {"label": f"Plot a route to {system}", "plot": system}


def _ask(fn: Callable[[], Rows] | None) -> tuple[Rows, bool]:
    """(rows, answered). A search that fails is reported in the step, not raised."""
    if fn is None:
        return [], False
    try:
        return list(fn()), True
    except Exception:  # network or a Spansh error page
        return [], False


def _and(xs: list[str]) -> str:
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _a(word: str) -> str:
    return ("an " if word[:1].lower() in "aeiou" else "a ") + word


def _cr(n: int | float) -> str:
    return f"{n / 1e6:,.1f}M Cr" if n >= 1e6 else f"{int(n):,} Cr"


def suit_owned(state: CommanderState, symbol: str) -> bool:
    name = str((kb()["suits"].get(symbol) or {}).get("name", symbol)).lower()
    return any(symbol in v.lower() or name in v.lower() for v in state.odyssey.suits_owned.values())


# ----------------------------------------------------------------------------- suits
def suit_path(state: CommanderState, symbol: str, nearest: Callable[[str], Rows] | None = None) -> dict[str, Any] | None:
    """`nearest(spansh_service)` returns the nearest stations with that service."""
    data = kb()
    s = data["suits"].get(symbol)
    if not s:
        return None
    name, cost = s["name"], int(s["cost"])
    loc = state.location
    owned = suit_owned(state, symbol)
    get: list[dict[str, Any]] = []
    if owned:
        get.append(_step(f"You own an {name} suit.", "done", "The journal listed it when you bought or wore it."))
    else:
        get.append(_step(
            "Play with Odyssey on.", "done" if state.session.odyssey else "todo",
            "This session runs Odyssey." if state.session.odyssey
            else "Suits and everything on foot need the Odyssey client; this session has not said it runs it.",
        ))
        have = int(state.credits)
        get.append(_step(
            f"{_cr(cost)} for a grade 1 {name}.", "done" if have >= cost else "todo",
            f"You have {_cr(have)}." if have >= cost else f"You have {_cr(have)}, {_cr(cost - have)} short.",
            [] if have >= cost else [_view("Trade loops near you", "trade")],
        ))
        services = {x.lower() for x in loc.station_services}
        # The journal calls Pioneer Supplies "shop": a BuySuit at a station whose StationServices had
        # "shop" and no other candidate (seen 2026-12-18).
        here_has = loc.docked and bool({"shop", "pioneersupplies"} & services)
        if here_has:
            get.append(_step(
                f"{loc.station} has Pioneer Supplies: you can buy it here.", "next",
                "Walk out to the concourse; Pioneer Supplies is one of the shops there.",
            ))
        elif loc.docked:
            get.append(_step(f"{loc.station} has no Pioneer Supplies.", "info"))
        rows, answered = _ask((lambda: nearest("Pioneer Supplies")) if nearest and loc.system else None)
        rows = [r for r in rows if not (here_has and r.get("station") == loc.station)]
        get.append(_step(
            "Nearest Pioneer Supplies" + (f" from {loc.system}" if loc.system else "") + ":",
            "info" if here_has else "next",
            ("Nearest first, from Spansh. " if rows else (NO_SPANSH + " ") if nearest and not answered else "")
            + data["pioneer"]["stock"],
            [_view("Find a station: Pioneer Supplies", "finders/service/pioneer")],
            rows,
        ))
        full = data["pioneer"]["full_range"]
        get.append(_step(
            "If a store has no " + name + ", these two carry the full range:", "info",
            " ".join(f"{f['station']} ({f['system']}): {f['note']}" for f in full),
            [_plot(f["system"]) for f in full if f["system"] != loc.system],
        ))
        tools = ", ".join(s.get("tools") or [])
        get.append(_step(
            f"Buy it: Pioneer Supplies, Suits, {name}, grade 1.", "todo",
            f"It comes with its tools ({tools}). " if tools else "",
        ))
        get.append(_step(f"Wear it: make the {name} your active loadout before you leave the ship.", "todo"))
    then, links = _after(symbol)
    if then:
        get.append(_step(then, "info", links=links))

    sections = [{"title": "Get it" if not owned else "You have it", "steps": get}]
    if s.get("upgrades"):
        sections.append(_upgrades(state, s))
    return {
        "kind": "suit", "key": symbol, "title": f"{name} suit", "goal": s["for"], "have": owned,
        "sections": sections, "sources": _sources("suit"),
    }


def _after(symbol: str) -> tuple[str, list[dict[str, str]]]:
    if symbol == "explorationsuit":
        return ("Then open Exobiology: it lists what each body in the system can grow and how far apart to take the samples.",
                [_view("Exobiology", "exobiology"), _view("Activity: exobiology", "activities/exobiology")])
    if symbol == "tacticalsuit":
        return ("Then: Frontline Solutions flies you to on-foot conflict zones.", [_view("Find a station: Frontline Solutions", "finders/service/frontline")])
    if symbol == "utilitysuit":
        return ("Then: bartenders buy what you loot.", [_view("Find a station: Bartender", "finders/service/bartender")])
    return "", []


def _upgrades(state: CommanderState, s: dict[str, Any]) -> dict[str, Any]:
    items = kb()["items"]
    od = state.odyssey
    held = {**od.locker_items, **od.locker_components, **od.locker_data}
    steps = []
    for g in s["upgrades"]:
        need = ", ".join(f"{n} {item}" for item, n in g["items"].items())
        steps.append(_step(f"Grade {g['grade']}: {_cr(g['credits'])} plus {need}.", "info"))
    steps[0]["detail"] = s.get("upgrade_note", "") + " Upgrades are done at Pioneer Supplies."
    for item, row in items.items():
        if not any(item in g["items"] for g in s["upgrades"]):
            continue
        n = held.get(item.lower().replace(" ", ""), 0)
        where = []
        if row.get("settlements"):
            where.append(_and(row["settlements"]) + " settlements")
        if row.get("buildings"):
            where.append(_and(row["buildings"]) + " buildings")
        if row.get("containers"):
            where.append(("downloaded from " if row["kind"] == "data" else "in ") + _and(row["containers"]))
        steps.append(_step(
            f"{item} ({row['kind']}): you have {n}.", "done" if n else "todo",
            "Found in " + ", ".join(where) + "." + (f" {row['also']}" if row.get("also") else ""),
        ))
    steps.append(_step(
        "Or buy them: bartenders in station concourses sell on-foot goods, assets and data.", "info",
        links=[_view("Find a station: Bartender", "finders/service/bartender"), _view("Activity: settlement work on foot", "activities/onfoot")],
    ))
    return {"title": "Upgrade it later (optional)", "steps": steps}


# ----------------------------------------------------------------------------- navy ranks
def next_ship_rank(track: str, have: int) -> int:
    """The next rank above `have` that opens a ship, or the top rank."""
    nav = kb()["navies"].get(track) or {}
    for r in sorted(int(k) for k in nav.get("unlocks", {})):
        if r > have and nav["unlocks"][r].get("ships"):
            return r
    return 14


def _opens(u: dict[str, Any]) -> str:
    parts = [ship_name(x) for x in u.get("ships", [])]
    parts += [f"the {p} permit" for p in u.get("permits", [])]
    if u.get("other"):
        parts.append(u["other"])
    return ", ".join(parts)


def rank_path(state: CommanderState, track: str, target: int,
              aligned: Callable[[str], Rows] | None = None,
              shipyards: Callable[[str], Rows] | None = None) -> dict[str, Any] | None:
    """`aligned(allegiance)` returns nearby stations run by a faction of that allegiance;
    `shipyards(spansh_ship_name)` the nearest shipyards selling a hull."""
    data = kb()
    nav = data["navies"].get(track)
    names = RANK_NAMES.get(track)
    if not names:
        return None
    if not nav:
        return _pilot_path(state, track, target) if track in data.get("pilot", {}) else None
    target = max(1, min(int(target), len(names) - 1))
    have = int(state.ranks.get(track, 0))
    pct = int(state.progress.get(track, 0))
    unlocks = {int(k): v for k, v in nav["unlocks"].items()}
    opens = _opens(unlocks.get(target, {}))
    words = nav["promotion_words"]
    side = nav["aligned"]
    steps: list[dict[str, Any]] = []

    if have >= target:
        steps.append(_step(f"You hold {names[have]}, so {names[target]} is done.", "done"))
    else:
        nxt = names[have + 1] if have + 1 < len(names) else ""
        steps.append(_step(
            f"You are {names[have]} (rank {have}), {pct}% toward {nxt}. {names[target]} is rank {target}: "
            f"{target - have} promotion{'s' if target - have != 1 else ''} to go.", "info",
            links=[_view("Your ranks", "commander")],
        ))
        between = [f"{names[r]}" + (f" (opens {_opens(unlocks[r])})" if r in unlocks else "") for r in range(have + 1, target + 1)]
        steps.append(_step("The ranks on the way: " + "; ".join(between) + ".", "info"))
        if pct >= 100:
            steps.append(_step(
                f"Your bar is at {pct}%: take a promotion mission now.", "next",
                f"{side}-aligned factions where you are Cordial or better offer it on their mission board; the title "
                f"has \"{words}\" in it, for example \"{nav['examples'][0]}\". Progress past 100% is kept for the next rank.",
            ))
        else:
            how = " ".join(f"{m['kind']}: {m['how']}" for m in data["rank_missions"])
            rich = int(state.credits) >= 10_000_000
            steps.append(_step(
                f"Fill the bar: missions for {side}-aligned factions raise it.", "next",
                (f"You have {_cr(state.credits)}, so donation missions turn credits into rank with almost no flying. " if rich else "") + how,
                [_view("Your missions", "missions")],
            ))
            steps.append(_step(
                "At 100%, look for the promotion mission.", "todo",
                f"If the rank does not go up by itself, {side}-aligned factions where you are Cordial or better offer a "
                f"promotion mission with \"{words}\" in the title (for example \"{nav['examples'][0]}\"). "
                "Progress past 100% is kept, so nothing is lost while you wait for one.",
            ))
        steps.append(_here(state, side))
        rows, answered = _ask((lambda: aligned(side)) if aligned and state.location.system else None)
        steps.append(_step(
            f"Nearest stations run by {_a(side)}-aligned faction, with a mission board:", "info",
            ("Nearest first, from Spansh; each faction named is one whose missions count. " if rows
             else (NO_SPANSH + " ") if aligned and not answered else ""),
            [_view("This system's factions", "system")], rows,
        ))
    for sym in unlocks.get(target, {}).get("ships", []):
        steps.append(_ship_step(state, sym, shipyards))

    return {
        "kind": "rank", "key": f"{track}/{target}", "title": f"{nav['navy']}: {names[target]}",
        "goal": f"{names[target]} opens {opens}." if opens else f"{names[target]} is rank {target} of {len(names) - 1}.",
        "have": have >= target, "sections": [{"title": "Steps", "steps": steps}], "sources": _sources(track),
    }


def _here(state: CommanderState, side: str) -> dict[str, Any]:
    loc = state.location
    mine = [f for f in loc.factions if str(f.get("Allegiance", "")) == side]
    if not loc.system:
        return _step("The journal has no location yet.", "info")
    if not mine:
        return _step(f"No {side}-aligned faction in {loc.system}.", "info")
    parts = []
    for f in mine:
        rep = f.get("MyReputation")
        parts.append(f"{f.get('Name')}" + (f" (your reputation with them {float(rep):.0f}, on a scale of -100 to 100)" if rep is not None else ""))
    station = f" {loc.station} belongs to {loc.station_faction}." if loc.docked and loc.station_faction else ""
    return _step(f"Here in {loc.system}: " + "; ".join(parts) + f" {'is' if len(mine) == 1 else 'are'} {side}-aligned.", "next",
                 "Their missions count toward the rank." + station, [_view("This system", "system")])


def _ship_step(state: CommanderState, symbol: str, shipyards: Callable[[str], Rows] | None) -> dict[str, Any]:
    from openelite.advisor.activities import ships_kb

    row = ships_kb().get(symbol) or {}
    name = row.get("name") or ship_name(symbol)
    owned = any(s.ship_type.lower() == symbol for s in state.ships.values())
    cost = int(row.get("hull_cost") or 0)
    rows, answered = _ask((lambda: shipyards(row["spansh"])) if shipyards and row.get("spansh") and state.location.system else None)
    price = next((int(r["price"]) for r in rows if r.get("price")), cost)
    detail = f"{_cr(price)} at the nearest yard; you have {_cr(state.credits)}. " if price else ""
    detail += "Nearest shipyards selling it, from Spansh." if rows else (NO_SPANSH if shipyards and not answered else "")
    return _step(
        f"You own a {name}." if owned else f"Buy the {name}.", "done" if owned else "todo", detail,
        [_view(f"Find a station: {name}", f"finders/ship/{symbol}"), _view("Plan its fit", "loadouts")], rows,
    )


def _pilot_path(state: CommanderState, track: str, target: int) -> dict[str, Any]:
    data = kb()
    p = data["pilot"][track]
    names = RANK_NAMES[track]
    target = max(1, min(int(target), len(names) - 1))
    have = int(state.ranks.get(track, 0))
    pct = int(state.progress.get(track, 0))
    steps = []
    if have >= target:
        steps.append(_step(f"You hold {names[have]}, so {names[target]} is done.", "done"))
    else:
        nxt = names[have + 1] if have + 1 < len(names) else ""
        steps.append(_step(
            f"You are {names[have]} (rank {have}), {pct}% toward {nxt}. {names[target]} is rank {target}: "
            f"{target - have} rank{'s' if target - have != 1 else ''} to go.", "info", links=[_view("Your ranks", "commander")],
        ))
        steps.append(_step(f"What raises {p['label']} rank:", "next", p["how"], [_view(d["label"], d["view"]) for d in p.get("do", [])]))
        steps.append(_step("The rank goes up by itself when the bar fills; there is no promotion mission for Pilots Federation ranks.", "info"))
    return {
        "kind": "rank", "key": f"{track}/{target}", "title": f"{p['label']} rank: {names[target]}",
        "goal": f"{names[target]} is rank {target} of {len(names) - 1} in {p['label']}.",
        "have": have >= target, "sections": [{"title": "Steps", "steps": steps}], "sources": _sources("pilot"),
    }


# ----------------------------------------------------------------------------- engineer invitations
def invite_help(check: dict[str, Any] | None) -> dict[str, str] | None:
    """The page that works toward an engineer's invitation requirement, as a link."""
    if not check:
        return None
    kind = check.get("type")
    if kind == "rank" and check.get("rank") in RANK_NAMES:
        names = RANK_NAMES[check["rank"]]
        n = int(check.get("min") or 0)
        word = names[n] if 0 <= n < len(names) else str(n)
        return _view(f"How to reach {word}", f"path/rank/{check['rank']}/{n}")
    if kind == "stat":
        pages = kb().get("stat_pages", {})
        path = str(check.get("path", ""))
        hit = pages.get(path) or pages.get(path.split(".")[0])
        return _view(hit["label"], hit["view"]) if hit else None
    if kind in ("reputation", "minor_faction_reputation"):
        return _view("Missions raise reputation", "activities/missions")
    if kind == "distance":
        return _view("Plot a long route", "route")
    return None


# ----------------------------------------------------------------------------- modules
SIZED = re.compile(r"^(?P<fam>.+)_size(?P<size>\d)(?:_class(?P<cls>\d))?$")


SLOT_SIZE = re.compile(r"^slot\d+_size(\d)$")


def free_slots(ship: Ship) -> dict[str, Any]:
    """Free slot sizes on a ship, largest first: optional internals and utility mounts. Military slots
    are left out (they take only a few module types). For a hull the module data has no layout for
    (newer ships), "known" is False and the sizes are those of the slots the loadout shows, all taken."""
    from openelite.advisor.builder import layout

    used = {m.slot.lower() for m in ship.modules}
    out: dict[str, Any] = {"internal": [], "utility": [], "known": True}
    slots = layout(ship.ship_type.lower())
    if not slots:
        out["known"] = False
        out["internal"] = sorted((int(m[1]) for s in used if (m := SLOT_SIZE.match(s))), reverse=True)
        out["utility"] = [0 for s in used if s.startswith("tinyhardpoint")]
        return out
    for s in slots:
        if s["slot"].lower() in used or s.get("restricted"):
            continue
        if s["section"] in out:
            out[s["section"]].append(int(s["size"]))
    out["internal"].sort(reverse=True)
    return out


def module_pick(ship: Ship | None, needle: str) -> dict[str, Any] | None:
    """The module of a family to buy for this ship: the best rating in the largest free slot it fits.
    {"symbol", "name"} or {"no_slot": True}; None when the family has no single sensible pick (weapons)."""
    from openelite.advisor.builder import module_name
    from openelite.kb.modules import modules_db

    if not ship or not ship.modules:
        return None
    needle = needle.lower()
    db = modules_db()
    slots = free_slots(ship)
    utility = needle.startswith("hpt_") and any(k.startswith(needle) and "_size0_" in k for k in db)
    if needle.startswith("hpt_") and not utility:
        return None
    room = slots["utility"] if utility else slots["internal"]
    if not slots["known"] and not room:
        return None
    if needle in db:
        # A one-size module such as the detailed surface scanner.
        return {"symbol": needle, "name": module_name(needle)} if room else {"no_slot": True}
    best: dict[int, tuple[int, str]] = {}
    for k in db:
        m = SIZED.match(k)
        if m and m["fam"] == needle:
            size, cls = int(m["size"]), int(m["cls"] or 0)
            if size not in best or cls > best[size][0]:
                best[size] = (cls, k)
    if not best:
        # A family with one module in it, named by its prefix (int_detailedsurfacescanner).
        only = [k for k in db if k.startswith(needle + "_")]
        if len(only) != 1:
            return None
        return {"symbol": only[0], "name": module_name(only[0])} if room else {"no_slot": True}
    if not room:
        return {"no_slot": True}
    fits = [s for s in best if s <= room[0]]
    if not fits:
        return {"no_slot": True}
    sym = best[max(fits)][1]
    return {"symbol": sym, "name": module_name(sym)}


def module_link(state: CommanderState, ship: Ship | None, needle: str) -> dict[str, str] | None:
    """A link to the nearest stations selling the module this ship should get, noting when the station
    the player is docked at sells it."""
    pick = module_pick(ship, needle)
    if not pick:
        return None
    if pick.get("no_slot"):
        return _view("No free slot for it: plan a swap in Loadouts", "loadouts")
    sold = {}
    loc = state.location
    if loc.docked and state.outfitting_here.get("market_id") == loc.market_id:
        sold = state.outfitting_here.get("items") or {}
    if pick["symbol"] in sold:
        price = int(sold[pick["symbol"]] or 0)
        label = f"{pick['name']}: sold here" + (f" for {price:,} Cr" if price else "")
    else:
        label = f"{pick['name']}: nearest sellers"
    return _view(label, f"finders/module/{pick['symbol']}")
