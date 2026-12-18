"""Powerplay module matrix and the pledge advisor."""

from __future__ import annotations

import csv

from openelite.advisor.powerplay import merits_for_rank, powerplay_view
from openelite.journal.state import CommanderState
from openelite.kb.loader import kb_dir, load


def test_every_power_unlocks_one_module_per_rank_step():
    kb = load("powerplay")
    steps = sorted(kb["ranks"]["module_ranks"])
    names = {p["name"] for p in kb["powers"]}
    assert len(names) == 12 and len(kb["modules"]) == 12
    for p in names:
        assert sorted(int(m["ranks"][p]) for m in kb["modules"]) == steps, p
    with (kb_dir() / "vendor" / "fdevids" / "outfitting.csv").open(encoding="utf-8", newline="") as f:
        outfitting = {r["symbol"].lower() for r in csv.DictReader(f)}
    for m in kb["modules"]:
        assert set(m["ranks"]) == names, m["key"]
        assert all(s in outfitting for s in m["symbols"]), m["key"]


def test_rank_thresholds():
    assert [merits_for_rank(r) for r in (0, 1, 2, 5, 6, 10, 34, 50, 100)] == [0, 0, 2000, 15000, 23000, 55000, 247000, 375000, 775000]


def test_unpledged_picks_rank_the_powers():
    v = powerplay_view(CommanderState(), ["pack-hound", "nonsense"])
    assert v["want"] == ["pack-hound"] and v["pledge"] is None
    assert v["powers"][0]["name"] == "Li Yong-Rui" and v["powers"][0]["merits_all"] == 247000
    assert v["advice"] == "Li Yong-Rui reaches it soonest, at rank 34 (247,000 merits)."
    v = powerplay_view(CommanderState(), ["pack-hound", "prismatic"])
    assert v["advice"].startswith("Denton Patreus and Edmund Mahon reach both soonest, at rank 57")
    assert v["earliest"]["prismatic"] == {"rank": 34, "powers": ["Aisling Duval"]}
    assert all(s["status"] in ("next", "locked") for p in v["powers"] for s in p["order"])


def _pledged(power: str, rank: int, merits: int) -> CommanderState:
    st = CommanderState()
    st.apply({"timestamp": "2026-12-17T10:00:00Z", "event": "Powerplay", "Power": power, "Rank": rank, "Merits": merits, "TimePledged": 7200})
    return st


def test_pledged_progress_and_owned_module():
    st = _pledged("Aisling Duval", 40, 300000)
    st.apply({"timestamp": "2026-12-17T10:01:00Z", "event": "Loadout", "Ship": "python", "ShipID": 1, "ShipName": "", "ShipIdent": "",
              "Modules": [{"Slot": "Slot01_Size5", "Item": "Int_ShieldGenerator_Size5_Class5_Strong", "On": True, "Priority": 0, "Health": 1.0}]})
    v = powerplay_view(st)
    p = v["pledge"]
    assert (p["rank"], p["to_next_rank"], p["unlocked"], p["rebuy_now"], p["rebuy_next"]) == (40, 3000, 2, 100, None)
    assert p["next_module"]["name"] == "Advanced Plasma Accelerator" and p["next_module"]["to_go"] == 27000
    own = v["powers"][0]
    assert own["pledged"] and [s["status"] for s in own["order"][:4]] == ["unlocked", "unlocked", "next", "locked"]
    assert own["order"][0]["owned"].startswith("You own one, fitted on")
    assert v["advice"] == ""


def test_switch_advice_names_the_cost():
    # Pack-Hound is rank 70 with Aisling (535,000 merits) and rank 34 with Li Yong-Rui (247,000 from zero).
    stay = powerplay_view(_pledged("Aisling Duval", 40, 300000), ["pack-hound"])
    assert stay["advice"] == "Stay with Aisling Duval: you reach it at rank 70, 235,000 merits from now."
    move = powerplay_view(_pledged("Aisling Duval", 10, 55000), ["pack-hound"])
    assert move["advice"].startswith("Li Yong-Rui reaches it at rank 34, 247,000 merits from zero, fewer than the 480,000")
    assert "resets your merits to 0" in move["advice"]
    done = powerplay_view(_pledged("Li Yong-Rui", 35, 255000), ["pack-hound"])
    assert done["advice"] == "You already have it unlocked with Li Yong-Rui."


def test_rank_zero_waits_for_assignments_and_leave_clears():
    st = _pledged("Yuri Grom", 0, 4000)
    v = powerplay_view(st)
    assert v["pledge"]["assignments_first"] and v["pledge"]["to_next_rank"] == 0
    st.apply({"timestamp": "2026-12-17T11:00:00Z", "event": "PowerplayLeave", "Power": "Yuri Grom"})
    assert powerplay_view(st)["pledge"] is None
