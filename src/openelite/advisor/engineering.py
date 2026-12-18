"""Engineer progress: the knowledge base (kb/engineers.yaml) joined with the journal.

For every engineer the result says where the commander stands (Unlocked, Invited, Known, or not
yet revealed), whether the invite requirement is met as far as the journal can tell, what the
unlock hand-in needs against what is on board, and the one next thing to do. A coverage table
says, per module type, the best grade the commander can apply today and the best possible.
"""

from __future__ import annotations

from typing import Any

from openelite.advisor.howto import invite_help
from openelite.journal.state import CommanderState
from openelite.kb.loader import load, material
from openelite.kb.names import rank_name

REP_BANDS = [(-90, "Hostile"), (-35, "Unfriendly"), (4, "Neutral"), (35, "Cordial"), (90, "Friendly"), (101, "Allied")]
REP_ORDER = ["hostile", "unfriendly", "neutral", "cordial", "friendly", "allied"]


def rep_band(value: float) -> str:
    for upper, name in REP_BANDS:
        if value < upper:
            return name
    return "Allied"


def _stat(state: CommanderState, path: str) -> float | None:
    cur: Any = state.statistics
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return float(cur) if isinstance(cur, (int, float)) else None


def evaluate_invite(state: CommanderState, check: dict[str, Any] | None) -> tuple[bool | None, str]:
    """(met, progress text). met is None when the journal cannot tell."""
    if not check:
        return None, ""
    kind = check.get("type")
    if kind == "rank":
        rank = check["rank"]
        have = int(state.ranks.get(rank, 0))
        need = int(check["min"])
        return have >= need, f"{rank_name(rank, have)} now; needs {rank_name(rank, need)}"
    if kind == "reputation":
        value = float(state.reputation.get(check["superpower"], 0.0))
        band = rep_band(value)
        need = str(check["min"]).lower()
        met = REP_ORDER.index(band.lower()) >= REP_ORDER.index(need)
        return met, f"{band} with the {check['superpower']} ({value:.0f})"
    if kind == "distance":
        have = _stat(state, "Exploration.Greatest_Distance_From_Start")
        if have is None:
            return None, ""
        return have >= float(check["min_ly"]), f"farthest from start so far {have:,.0f} ly of {check['min_ly']:,}"
    if kind == "stat":
        have = _stat(state, check["path"])
        if have is None:
            return None, ""
        need = float(check["min"])
        return have >= need, f"{have:,.0f} of {need:,.0f}"
    if kind == "minor_faction_reputation":
        # Minor-faction standing only reaches the journal through the factions list of the
        # current system, so this is answered when the player is there and unknown elsewhere.
        for f in state.location.factions:
            if str(f.get("Name", "")).lower() == str(check["faction"]).lower():
                rep = float(f.get("MyReputation", 0.0))
                band = rep_band(rep)
                if "min" in check:
                    met = REP_ORDER.index(band.lower()) >= REP_ORDER.index(str(check["min"]).lower())
                else:
                    met = REP_ORDER.index(band.lower()) <= REP_ORDER.index(str(check["max"]).lower())
                return met, f"{band} with {check['faction']} ({rep:.0f})"
        return None, f"standing with {check['faction']} shows when you are in their system"
    return None, ""


def _have_for(state: CommanderState, item: dict[str, Any]) -> int | None:
    kind = item.get("kind")
    sym = str(item.get("symbol", "")).lower()
    if kind == "material":
        for store in (state.materials.raw, state.materials.manufactured, state.materials.encoded):
            if sym in store:
                return int(store[sym])
        return 0
    if kind == "commodity":
        return int(state.cargo.get(sym, 0))
    if kind == "credits":
        return int(state.credits)
    if kind == "vouchers":
        if sym == "bounty":
            return int(sum(state.unclaimed_bounties.values()))
        if sym == "combatbond":
            return int(sum(state.unclaimed_bonds.values()))
    return None


def _next_action(e: dict[str, Any]) -> str:
    status = e["status"]
    where = f"{e['workshop']}, {e['system']} {e['body']}".strip()
    if status == "Unlocked":
        if e["kind"] == "odyssey":
            return "Unlocked. Every modification they offer is available."
        if e["rank"] >= 5:
            return "Grade 5 access. Nothing to do here."
        boost = e.get("access_boost") or "none"
        extra = f" Faster: {boost[0].lower()}{boost[1:]}." if boost != "none" else ""
        return f"Raise access from grade {e['rank']} to 5 by crafting at {where}.{extra}"
    if status == "Invited":
        if e["kind"] == "odyssey":
            return f"Invited. Go to {where}; Odyssey engineers unlock on arrival."
        short = []
        for it in e.get("unlock_items", []):
            have = it.get("have")
            if have is not None and it["kind"] in ("material", "commodity"):
                short.append(f"{it['name']} {have}/{it['count']}")
        tail = f" You have {', '.join(short)}." if short else ""
        return f"Invited. Go to {where} and {e['unlock'][0].lower()}{e['unlock'][1:]}.{tail}"
    if status == "Known":
        if e.get("invite_met") is True:
            return "Requirement met. The invitation arrives on the next login if it has not already."
        prog = e.get("invite_progress")
        return f"Meet the requirement: {e['invite']}." + (f" ({prog})" if prog else "")
    ref = e.get("discovered")
    if isinstance(ref, dict):
        who = ref.get("referral")
        who = ", ".join(who) if isinstance(who, list) else who
        return f"Not revealed yet. Work with {who} to grade 3 and about half of grade 4; the referral follows."
    return "Not revealed yet."


def engineers(state: CommanderState) -> dict[str, Any]:
    kb = load("engineers")
    # state.engineers is keyed by name; the knowledge base keys on the journal EngineerID.
    by_id: dict[int, Any] = {}
    for key, st in state.engineers.items():
        try:
            by_id[int(st.engineer_id or key)] = st
        except (TypeError, ValueError):
            continue
    journal = by_id

    def build(row: dict[str, Any], kind: str) -> dict[str, Any]:
        e = dict(row)
        e["kind"] = kind
        st = journal.get(int(row["id"]))
        e["status"] = st.progress if st else "Unrevealed"
        e["rank"] = int(st.rank or 0) if st else 0
        e["rank_progress"] = int(st.rank_progress or 0) if st else 0
        met, progress = evaluate_invite(state, row.get("invite_check"))
        e["invite_met"] = met
        e["invite_progress"] = progress
        # Once invited the requirement is behind the player, whatever the check can see now.
        e["invite_help"] = invite_help(row.get("invite_check")) if met is not True and e["status"] in ("Known", "Unrevealed") else None
        items = []
        for it in row.get("unlock_items", []) or []:
            it = dict(it)
            it["have"] = _have_for(state, it)
            if it.get("kind") == "material":
                # The page sends tradeable materials to the nearest trader of this type.
                info = material(str(it.get("symbol", "")))
                if info:
                    it["type"] = info.type
                    it["tradeable"] = info.tradeable
            items.append(it)
        e["unlock_items"] = items
        if row.get("inara"):
            e["inara_url"] = f"https://inara.cz/elite/engineer/{row['inara']}/"
        e["next"] = _next_action(e)
        return e

    ship = [build(r, "ship") for r in kb.get("ship_engineers", [])]
    ody = [build(r, "odyssey") for r in kb.get("odyssey_engineers", [])]

    # Coverage: per module type, the best grade available now and the best possible anywhere.
    coverage: dict[str, dict[str, Any]] = {}
    for e in ship:
        for module, grade in (e.get("modules") or {}).items():
            c = coverage.setdefault(module, {"module": module, "now": 0, "now_by": "", "best": 0, "best_by": []})
            if grade > c["best"]:
                c["best"], c["best_by"] = grade, [e["name"]]
            elif grade == c["best"]:
                c["best_by"].append(e["name"])
            if e["status"] == "Unlocked":
                now = min(grade, max(e["rank"], 1))
                if now > c["now"]:
                    c["now"], c["now_by"] = now, e["name"]

    order = {"Unlocked": 0, "Invited": 1, "Known": 2, "Unrevealed": 3}
    ship.sort(key=lambda e: (order.get(e["status"], 9), -e["rank"], e["name"]))
    ody.sort(key=lambda e: (order.get(e["status"], 9), e["name"]))
    summary = {
        "unlocked": sum(1 for e in ship + ody if e["status"] == "Unlocked"),
        "invited": sum(1 for e in ship + ody if e["status"] == "Invited"),
        "known": sum(1 for e in ship + ody if e["status"] == "Known"),
        "unrevealed": sum(1 for e in ship + ody if e["status"] == "Unrevealed"),
        "grade5": sum(1 for e in ship if e["status"] == "Unlocked" and e["rank"] >= 5),
        "total": len(ship) + len(ody),
    }
    return {
        "summary": summary,
        "ship": ship,
        "odyssey": ody,
        "coverage": sorted(coverage.values(), key=lambda c: (c["now"] - c["best"], c["module"])),
        "access_rolls": kb.get("access_rolls", {}),
        "access_by_selling": kb.get("access_by_selling", {}),
    }
