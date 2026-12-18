"""The story of a system: who runs it, who is fighting whom, what each state means, and what the
commander can do about any of it. Works from a normalised system record, which the journal gives
for the current system and EDSM for any other.
"""

from __future__ import annotations

import re
from typing import Any

from openelite.advisor.engineering import rep_band
from openelite.journal.state import CommanderState
from openelite.kb.loader import load, materials_by_symbol

TRADER_BY_ECONOMY = {"High Tech": "Encoded", "Military": "Encoded", "Extraction": "Raw", "Refinery": "Raw", "Industrial": "Manufactured"}
BROKER_BY_ECONOMY = {"High Tech": "Guardian"}


def _clean(s: Any) -> str:
    s = str(s or "")
    s = re.sub(r"^\$|;$", "", s)
    s = re.sub(r"^(government|faction_)", "", s, flags=re.I)
    s = s.replace("_", " ")
    return s.strip()


def norm_state(name: Any) -> str:
    """'CivilUnrest', 'Civil unrest' and 'civil_unrest' all become 'Civil Unrest' (the KB key)."""
    s = _clean(name)
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)
    return " ".join(w.capitalize() for w in s.split()) or "None"


def _article(word: str) -> str:
    return "an" if word[:1].lower() in "aeiou" else "a"


def econ_word(value: Any) -> str:
    """'$economy_HighTech;' and 'High Tech' both become 'High Tech'."""
    s = _clean(value)
    s = re.sub(r"^economy\s*", "", s, flags=re.I)
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", s)
    return s.strip()


def _pct(x: float) -> str:
    return f"{round(x * 100)}%"


def _state_names(items: Any) -> list[str]:
    out = []
    for it in items or []:
        name = it.get("State") if isinstance(it, dict) else it
        name = norm_state(name)
        if name and name != "None":
            out.append(name)
    return out


def from_journal(state: CommanderState) -> dict[str, Any]:
    loc = state.location
    factions = []
    for f in loc.factions:
        factions.append({
            "name": f.get("Name", ""),
            "allegiance": f.get("Allegiance", ""),
            "government": _clean(f.get("Government", "")),
            "influence": float(f.get("Influence") or 0.0),
            "state": norm_state(f.get("FactionState", "None")),
            "active_states": _state_names(f.get("ActiveStates")) or ([norm_state(f.get("FactionState"))] if norm_state(f.get("FactionState", "None")) != "None" else []),
            "pending_states": _state_names(f.get("PendingStates")),
            "recovering_states": _state_names(f.get("RecoveringStates")),
            "happiness": f.get("Happiness_Localised", "") or "",
            "my_reputation": float(f.get("MyReputation") or 0.0),
            "is_squadron": bool(f.get("SquadronFaction")),
        })
    conflicts = []
    for c in loc.conflicts:
        conflicts.append({
            "war_type": _clean(c.get("WarType", "")).lower(),
            "status": _clean(c.get("Status", "")),
            "sides": [
                {"name": s.get("Name", ""), "stake": s.get("Stake", ""), "won_days": int(s.get("WonDays") or 0)}
                for s in (c.get("Faction1"), c.get("Faction2")) if s
            ],
        })
    return {
        "source": "journal",
        "system": loc.system,
        "allegiance": loc.allegiance,
        "government": _clean(loc.government),
        "security": _clean(loc.security).replace("Security", "").strip(),
        "population": loc.population,
        "economy": _clean(loc.economy),
        "second_economy": _clean(loc.second_economy),
        "controlling_faction": loc.controlling_faction,
        "controlling_faction_state": norm_state(loc.controlling_faction_state),
        "factions": factions,
        "factions_at": loc.factions_at,
        "conflicts": conflicts,
        "powers": loc.powers,
        "controlling_power": loc.controlling_power,
        "powerplay_state": loc.powerplay_state,
        "thargoid_war": loc.thargoid_war,
        "signals": [s for s in state.system_signals if s["kind"] not in ("station", "carrier")],
        "station": {
            "name": loc.station,
            "type": loc.station_type,
            "services": loc.station_services,
            "economy": loc.station_economy,
            "faction": loc.station_faction,
        } if loc.station else None,
        "here": True,
    }


def story(sysrec: dict[str, Any], state: CommanderState | None = None, bgs: dict[str, Any] | None = None) -> dict[str, Any]:
    kb = load("bgs")
    govs = kb.get("governments", {})
    states_kb = kb.get("states", {})
    mats = materials_by_symbol()

    def gov_noun(g: str, plural: bool = False) -> str:
        row = govs.get(g) or govs.get(g.replace(" ", "")) or {}
        return row.get("plural" if plural else "noun", g.lower() or "faction")

    def mat_names(symbols: list[str]) -> str:
        return ", ".join(mats[s].name if s in mats else s for s in symbols)

    name = sysrec.get("system") or "this system"
    factions = sorted(sysrec.get("factions", []), key=lambda f: -f["influence"])
    present = [f for f in factions if f["influence"] > 0]
    ctrl_name = sysrec.get("controlling_faction") or (present[0]["name"] if present else "")
    ctrl = next((f for f in factions if f["name"] == ctrl_name), None)
    pop = int(sysrec.get("population") or 0)
    sec = sysrec.get("security") or ""
    sec_row = kb.get("security", {}).get(sec, {})
    paragraphs: list[str] = []
    options: list[dict[str, Any]] = []
    warnings: list[str] = []

    # Paragraph 1: the system.
    bits = []
    if sec_row.get("words"):
        bits.append(sec_row["words"])
    if sysrec.get("economy"):
        econ = sysrec["economy"].lower()
        if sysrec.get("second_economy") and sysrec["second_economy"] != "None":
            econ += f" and {sysrec['second_economy'].lower()}"
        bits.append(econ)
    alleg = sysrec.get("allegiance") or "Independent"
    if pop:
        paragraphs.append(f"{name} is a {', '.join(bits)} {alleg} system of {pop:,} people." if bits else f"{name} is an {alleg} system of {pop:,} people.")
    elif present:
        paragraphs.append(f"{name} is an {alleg} system with no recorded population.")
    else:
        paragraphs.append(f"{name} has no factions on record. Nobody lives here.")

    # Paragraph 2: who runs it.
    if ctrl:
        others = [f for f in present if f["name"] != ctrl["name"]]
        noun = gov_noun(ctrl["government"])
        line = f"{ctrl['name']}, {_article(noun)} {noun}" + (f" aligned with the {ctrl['allegiance']}" if ctrl["allegiance"] in ("Federation", "Empire", "Alliance") else "") + f", holds {_pct(ctrl['influence'])} of the influence and runs the system."
        if others:
            parts = [f"{f['name']} ({gov_noun(f['government'])}, {_pct(f['influence'])})" for f in others[:4]]
            line += " The rest is split between " + ", ".join(parts) + ("." if len(others) <= 4 else f" and {len(others) - 4} more.")
        paragraphs.append(line)
        top = present[0] if present else ctrl
        runner = next((f for f in present if f["name"] != ctrl["name"]), None)
        if top["name"] != ctrl["name"]:
            kind = "election" if _same_family(kb, ctrl["government"], top["government"]) else "civil war"
            paragraphs.append(f"{top['name']} has more influence ({_pct(top['influence'])}) than the rulers. Control changes hands through {_article(kind)} {kind} when the simulation catches up.")
        elif ctrl["influence"] > 0.75:
            paragraphs.append("At over 75% they are about to expand into a neighbouring system; nobody here can challenge them soon.")
        elif runner and runner["influence"] > ctrl["influence"] - 0.1:
            kind = "election" if _same_family(kb, ctrl["government"], runner["government"]) else "civil war"
            paragraphs.append(f"{runner['name']} is within {_pct(ctrl['influence'] - runner['influence'])} of the top. If they cross, {_article(kind)} {kind} for control follows.")

    moved = _movers(bgs)
    if moved:
        paragraphs.append("Influence over the past week: " + ", ".join(f"{n} {'up' if d > 0 else 'down'} {abs(d) * 100:.1f} points" for n, d in moved) + ".")

    # Conflicts.
    conflicts_out = []
    for c in sysrec.get("conflicts", []):
        if len(c["sides"]) < 2:
            continue
        a, b = c["sides"]
        fa = next((f for f in factions if f["name"] == a["name"]), None)
        fb = next((f for f in factions if f["name"] == b["name"]), None)
        kind = c["war_type"]
        kind_word = {"war": "war", "civilwar": "civil war", "election": "election"}.get(kind, kind)
        status = c["status"].lower() or "active"
        known_score = a.get("won_days") is not None and b.get("won_days") is not None
        score = f", {a['won_days']} to {b['won_days']} days" if known_score else ""
        desc = f"{a['name']} ({gov_noun(fa['government']) if fa else 'faction'}) and {b['name']} ({gov_noun(fb['government']) if fb else 'faction'}) are in {_article(kind_word)} {kind_word}"
        desc += f", {status}{score}." if status != "pending" else " that starts at the next server tick."
        cday = _conflict_for(bgs, [a["name"], b["name"]]) if status != "pending" else None
        day_note = ""
        if cday and cday["fought"] is not None:
            day_note = _day_note(cday)
            desc += f" {day_note}."
            settle = cday.get("settle") or {}
            if settle:
                need_a, need_b = settle.get(a["name"]), settle.get(b["name"])
                first = f"{_settle(need_a)} for {a['name']}" if need_a else f"{a['name']} can no longer win it"
                second = f"{b['name']} needs {need_b}" if need_b else f"{b['name']} can no longer win it"
                desc += f" {first[0].upper()}{first[1:]}; {second}."
        stakes = []
        if a.get("stake"):
            stakes.append(f"{a['name']} stands to lose {a['stake']}")
        if b.get("stake"):
            stakes.append(f"{b['name']} stands to lose {b['stake']}")
        if stakes:
            desc += " " + "; ".join(stakes) + "."
        paragraphs.append(desc)
        conflicts_out.append({**c, "kind_word": kind_word, "text": desc})
        if kind in ("war", "civilwar"):
            for side, other in ((a, b), (b, a)):
                fs = next((f for f in factions if f["name"] == side["name"]), None)
                rep = _rep_note(fs, state)
                options.append({
                    "kind": "fight",
                    "title": f"Fight for {side['name']} in the conflict zones",
                    "why": f"{kind_word.capitalize()} against {other['name']}, {status}. Each day won pushes the {kind_word} their way" + (f" and keeps {side['stake']}" if side.get('stake') else "") + "." + _day_why(day_note, cday, side["name"]),
                    "payoff": f"Combat bonds (more in high-intensity zones), paid at any {side['name']} station in the system; reputation with them" + (f" and with the {fs['allegiance']}" if fs and fs['allegiance'] in ('Federation', 'Empire', 'Alliance') else "") + ".",
                    "for": side["name"],
                    "note": rep,
                })
        elif kind == "election":
            for side in (a, b):
                options.append({
                    "kind": "missions",
                    "title": f"Back {side['name']} in the election",
                    "why": "Elections are decided by missions, trade and exploration data, never by combat." + _day_why(day_note, cday, side["name"]),
                    "payoff": f"Mission credits plus reputation; the winner keeps or takes {a.get('stake') or b.get('stake') or 'the contested asset'}.",
                    "for": side["name"],
                    "note": _rep_note(next((f for f in factions if f["name"] == side["name"]), None), state),
                })

    # States.
    states_out = []
    hge: dict[str, list[str]] = {}
    for f in present:
        for st in f["active_states"]:
            row = states_kb.get(st) or {}
            if row.get("kind") == "conflict":
                continue  # covered by the conflict block
            states_out.append({"faction": f["name"], "state": st, "meaning": row.get("meaning", ""), "for_you": row.get("for_you", ""), "pending": False})
            for sym in row.get("hge", []) or []:
                hge.setdefault(f["name"], []).append(sym)
            _state_options(options, f, st, row, state)
        for st in f["pending_states"]:
            row = states_kb.get(st) or {}
            states_out.append({"faction": f["name"], "state": st, "meaning": row.get("meaning", ""), "for_you": "", "pending": True})
        if f["allegiance"] in kb.get("hge_by_allegiance", {}):
            hge.setdefault(f["name"], []).extend(kb["hge_by_allegiance"][f["allegiance"]])
    if states_out:
        active = [s for s in states_out if not s["pending"]]
        pending = [s for s in states_out if s["pending"]]
        if active:
            paragraphs.append("Right now: " + "; ".join(f"{s['faction']} is in {s['state']}" for s in active) + ".")
        if pending:
            paragraphs.append("Coming: " + "; ".join(f"{s['faction']} heads into {s['state']}" for s in pending) + ".")
    elif present and not conflicts_out:
        paragraphs.append("Nothing is happening: no wars, no elections, every faction in its normal state." + (" " + _happiness_line(present) if _happiness_line(present) else ""))

    # Standing options: bounties, trade, reputation.
    if pop > 0 and sec not in ("Anarchy", "Lawless"):
        options.append({
            "kind": "bounty",
            "title": "Bounty hunt at the nav beacon or a resource extraction site",
            "why": f"Populated {sec_row.get('words', 'inhabited')} system; wanted ships spawn at the beacon and in any rings.",
            "payoff": f"Vouchers pay the faction that issued them, mostly {ctrl_name}; handing them in also raises that faction's influence a little.",
            "for": ctrl_name,
        })
    if pop > 0:
        options.append({
            "kind": "trade",
            "title": "Sell at a station here",
            "why": "Any profitable sale raises the station owner's influence; this is the quiet way to push a faction.",
            "payoff": "Profit plus influence for the station's faction. In a Boom both are higher.",
            "for": ctrl_name,
        })
    eng_f = kb.get("engineer_factions", {})
    for f in present:
        if f["name"] in eng_f:
            need = eng_f[f["name"]]
            options.append({
                "kind": "reputation",
                "title": f"Run missions for {f['name']}",
                "why": f"{need['engineer']} needs you {need['need']} with them." + (f" You are {rep_band(f['my_reputation'])}." if state is not None else ""),
                "payoff": "Each completed mission raises reputation; Allied also opens their best missions.",
                "for": f["name"],
            })

    # Powerplay.
    pp_line = ""
    if sysrec.get("controlling_power"):
        pp_line = f"Powerplay: {sysrec['controlling_power']} controls this system ({sysrec.get('powerplay_state') or 'controlled'})."
        if sysrec.get("powers") and len(sysrec["powers"]) > 1:
            pp_line += " Also present: " + ", ".join(p for p in sysrec["powers"] if p != sysrec["controlling_power"]) + "."
    elif sysrec.get("powers"):
        pp_line = f"Powerplay: unoccupied, with {', '.join(sysrec['powers'])} trying to take it ({sysrec.get('powerplay_state') or 'contested'})."
    if pp_line:
        paragraphs.append(pp_line)

    # Warnings.
    if sec_row.get("police"):
        warnings.append(sec_row["police"])
    if any(f["government"] in ("Anarchy", "Criminal") for f in present):
        gangs = [f["name"] for f in present if f["government"] in ("Anarchy", "Criminal")]
        warnings.append(f"Criminal faction present ({', '.join(gangs)}): more pirates at the signal sources and in supercruise.")
    if state is not None and state.legal_state and state.legal_state not in ("Clean", ""):
        warnings.append(f"Your legal state is {state.legal_state}; security here will act on it.")
    if bgs and bgs.get("before_tick"):
        warnings.append(
            "The daily BGS tick came after you arrived, so influence and days won here are a day old. Jump out and back, or relog, to refresh them."
            if sysrec.get("source") == "journal"
            else "EDSM's figures for this system are from before the last BGS tick; they refresh when someone visits."
        )
    tw = sysrec.get("thargoid_war") or {}
    if tw and tw.get("CurrentState"):
        warnings.append(f"Thargoid activity: {_clean(tw.get('CurrentState'))}. Bring AX weapons or stay out of the signal sources.")

    # Station services here.
    station = sysrec.get("station")
    services_out = []
    if station and station.get("services"):
        svc = {s.lower() for s in station["services"]}
        econ = econ_word(station.get("economy") or sysrec.get("economy") or "")
        if "materialtrader" in svc:
            services_out.append(f"Material trader ({TRADER_BY_ECONOMY.get(econ, 'type by economy')})")
        if "techbroker" in svc:
            services_out.append(f"Technology broker ({BROKER_BY_ECONOMY.get(econ, 'Human')})")
        if "engineer" in svc:
            services_out.append("Engineer workshop")
        for key, label in (("shipyard", "Shipyard"), ("outfitting", "Outfitting"), ("blackmarket", "Black market"), ("searchrescue", "Search and rescue"), ("bartender", "Bartender (sells on-foot goods and data)"), ("vistagenomics", "Vista Genomics (sell exobiology)"), ("pioneersupplies", "Pioneer Supplies"), ("exploration", "Universal Cartographics"), ("refinery", "Refinery contact (colonisation)")):
            if key in svc:
                services_out.append(label)

    headline = f"{name}"
    sub = f"{ctrl_name} ({gov_noun(ctrl['government']) if ctrl else ''}) in charge" if ctrl else "uninhabited"
    if conflicts_out:
        sub += f" · {len(conflicts_out)} {'conflict' if len(conflicts_out) == 1 else 'conflicts'}"

    return {
        "system": name,
        "source": sysrec.get("source", "journal"),
        "here": bool(sysrec.get("here")),
        "updated": sysrec.get("updated"),
        "headline": headline,
        "sub": sub,
        "paragraphs": paragraphs,
        "factions": [{**f, "government_word": gov_noun(f["government"]), "standing": rep_band(f["my_reputation"]) if sysrec.get("source") == "journal" else ""} for f in factions],
        "conflicts": conflicts_out,
        "states": states_out,
        "options": options,
        "warnings": warnings,
        "hge": [{"faction": k, "materials": mat_names(sorted(set(v)))} for k, v in hge.items()],
        "signals": sysrec.get("signals") or [],
        "station": station,
        "services": services_out,
        "powerplay": pp_line,
        "bgs": bgs,
    }


def _movers(bgs: dict[str, Any] | None, limit: int = 3) -> list[tuple[str, float]]:
    """Factions whose influence moved a point or more over the last week, biggest first."""
    if not bgs:
        return []
    moved = [(n, v["change_7d"]) for n, v in bgs["factions"].items() if v["change_7d"] is not None and abs(v["change_7d"]) >= 0.01]
    return sorted(moved, key=lambda x: -abs(x[1]))[:limit]


def _conflict_for(bgs: dict[str, Any] | None, names: list[str]) -> dict[str, Any] | None:
    if not bgs:
        return None
    return next((c for c in bgs["conflicts"] if set(c["sides"]) == set(names)), None)


def _day_note(c: dict[str, Any]) -> str:
    lo, hi = c["fought"] + 1, (c["fought_max"] + 1 if c.get("fought_max") is not None else None)
    if c.get("exact"):
        return f"Day {lo} of up to 7"
    if hi is not None:
        return f"Day {lo} or {hi} of up to 7" if hi == lo + 1 else f"Between day {lo} and day {hi} of up to 7"
    return f"At least day {lo} of up to 7"


def _settle(k: int) -> str:
    return "1 more day won settles it" if k == 1 else f"{k} more days won in a row settle it"


def _day_why(day_note: str, cday: dict[str, Any] | None, side: str) -> str:
    if not day_note:
        return ""
    k = ((cday or {}).get("settle") or {}).get(side)
    return f" {day_note}" + (f"; {_settle(k)} for them." if k else ".")


def _same_family(kb: dict[str, Any], g1: str, g2: str) -> bool:
    for fam in kb.get("election_families", []):
        if g1 in fam and g2 in fam:
            return True
    return False


def _happiness_line(present: list[dict[str, Any]]) -> str:
    moods = {f["happiness"] for f in present if f.get("happiness")}
    if not moods:
        return ""
    if moods == {"Happy"}:
        return "Everyone reports being happy."
    return "Moods: " + ", ".join(f"{f['name']} {f['happiness'].lower()}" for f in present if f.get("happiness")) + "."


def _rep_note(f: dict[str, Any] | None, state: CommanderState | None) -> str:
    if not f or state is None:
        return ""
    band = rep_band(f["my_reputation"])
    if band in ("Friendly", "Allied"):
        return f"You are {band} with them already."
    if band in ("Hostile", "Unfriendly"):
        return f"You are {band} with them; expect to be shot at by their ships either way."
    return ""


def _state_options(options: list[dict[str, Any]], f: dict[str, Any], st: str, row: dict[str, Any], state: CommanderState | None) -> None:
    kind = row.get("kind")
    if kind == "humanitarian":
        options.append({
            "kind": "trade",
            "title": f"Bring relief goods to {f['name']}",
            "why": f"{st}: {row.get('meaning', '')}",
            "payoff": row.get("for_you", ""),
            "for": f["name"],
        })
    elif st in ("Civil Unrest", "Lockdown", "Pirate Attack", "Terrorist Attack"):
        options.append({
            "kind": "bounty",
            "title": f"Hand bounty vouchers to {f['name']}",
            "why": f"{st}: {row.get('meaning', '')}",
            "payoff": row.get("for_you", ""),
            "for": f["name"],
        })
    elif st in ("Boom", "Expansion", "Investment"):
        options.append({
            "kind": "trade",
            "title": f"Trade and run missions for {f['name']}",
            "why": f"{st}: {row.get('meaning', '')}",
            "payoff": row.get("for_you", ""),
            "for": f["name"],
        })
    elif st == "Retreat":
        options.append({
            "kind": "missions",
            "title": f"Decide whether {f['name']} stays",
            "why": row.get("meaning", ""),
            "payoff": row.get("for_you", ""),
            "for": f["name"],
        })
