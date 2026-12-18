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


def test_cycle_turns_thursday_0700_utc():
    from datetime import UTC, datetime

    from openelite.advisor.powerplay import cycle_bounds

    # 2026-12-17 is a Thursday.
    assert cycle_bounds(datetime(2026, 12, 17, 6, 59, tzinfo=UTC)) == (datetime(2026, 12, 10, 7, tzinfo=UTC), datetime(2026, 12, 17, 7, tzinfo=UTC))
    assert cycle_bounds(datetime(2026, 12, 17, 7, 0, tzinfo=UTC))[0] == datetime(2026, 12, 17, 7, tzinfo=UTC)
    assert cycle_bounds(datetime(2026, 12, 22, 23, 0, tzinfo=UTC)) == (datetime(2026, 12, 17, 7, tzinfo=UTC), datetime(2026, 12, 24, 7, tzinfo=UTC))


def test_cycle_sums_merits_since_the_turn():
    from datetime import UTC, datetime

    from openelite.advisor.powerplay import cycle_view
    from openelite.advisor.tonight import tonight

    st = CommanderState()
    st.apply({"timestamp": "2026-12-09T20:00:00Z", "event": "Powerplay", "Power": "Yuri Grom", "Rank": 12, "Merits": 72000, "TimePledged": 7200})
    gains = [("2026-11-01T10:00:00Z", 999), ("2026-12-09T21:00:00Z", 300), ("2026-12-16T22:00:00Z", 1200),
             ("2026-12-17T07:30:00Z", 400), ("2026-12-18T12:00:00Z", 250)]
    total = 72000
    for ts, g in gains:
        total += g
        st.apply({"timestamp": ts, "event": "PowerplayMerits", "Power": "Yuri Grom", "MeritsGained": g, "TotalMerits": total})
    # The 1 Nov gain is more than 35 days before the last one, so it is dropped.
    assert [g for _, g in st.powerplay.gains] == [300, 1200, 400, 250]
    # A new session's Powerplay event for the same Power keeps the log.
    st.apply({"timestamp": "2026-12-18T13:00:00Z", "event": "Powerplay", "Power": "Yuri Grom", "Rank": 12, "Merits": total, "TimePledged": 9000})
    assert len(st.powerplay.gains) == 4

    c = cycle_view(st, datetime(2026, 12, 19, 7, 0, tzinfo=UTC))
    # 9 Dec 21:00 falls in the cycle before last (3 to 10 Dec).
    assert (c["this_cycle"], c["last_cycle"]) == (650, 1200)
    # Rank 12 starts at 15,000 + 7 x 8,000 = 71,000 and rank 13 at 79,000.
    assert (c["next_rank"], c["to_next"]) == (13, 79000 - total)
    assert c["rank_progress"] == round((total - 71000) / 8000, 3)
    # 3,851 to go at last cycle's 1,200.
    assert c["cycles_to_next"] == 4
    assert c["seconds_left"] == 5 * 86400 and c["end"] == "2026-12-24T07:00:00+00:00"

    cards = tonight(st)
    pp = next(x for x in cards if x["key"] == "powerplay")
    assert [x["key"] for x in cards].index("powerplay") == [x["key"] for x in cards].index("engineer") + 1
    assert pp["view"] == "engineering/powerplay" and "merits this cycle" in pp["lines"][1]

    st.apply({"timestamp": "2026-12-19T08:00:00Z", "event": "PowerplayDefect", "FromPower": "Yuri Grom", "ToPower": "Zemina Torval"})
    assert st.powerplay.power == "Zemina Torval" and st.powerplay.gains == [] and st.powerplay.merits == 0


def test_cycle_reads_the_system_on_arrival():
    from datetime import UTC, datetime

    from openelite.advisor.powerplay import cycle_view

    st = CommanderState()
    st.apply({"timestamp": "2026-12-17T10:00:00Z", "event": "Powerplay", "Power": "Yuri Grom", "Rank": 0, "Merits": 0, "TimePledged": 60})
    st.apply({"timestamp": "2026-12-17T10:05:00Z", "event": "FSDJump", "StarSystem": "Fusang", "SystemAddress": 1, "StarPos": [0, 0, 0],
              "ControllingPower": "Yuri Grom", "Powers": ["Yuri Grom", "Jerome Archer"], "PowerplayState": "Fortified",
              "PowerplayStateControlProgress": 0.430706, "PowerplayStateReinforcement": 273, "PowerplayStateUndermining": 9232})
    c = cycle_view(st, datetime(2026, 12, 17, 11, tzinfo=UTC))
    assert c["assignments_first"] and c["rank_progress"] is None
    h = c["here"]
    assert (h["state"], h["progress"], h["reinforcement"], h["undermining"], h["yours"]) == ("Fortified", 0.430706, 273, 9232, True)
    st.apply({"timestamp": "2026-12-17T10:30:00Z", "event": "FSDJump", "StarSystem": "Nowhere", "SystemAddress": 2, "StarPos": [1, 0, 0],
              "Powers": ["Yuri Grom", "Jerome Archer"], "PowerplayState": "Unoccupied",
              "PowerplayConflictProgress": [{"Power": "Yuri Grom", "ConflictProgress": 0.2}, {"Power": "Jerome Archer", "ConflictProgress": 0.55}]})
    h = cycle_view(st, datetime(2026, 12, 17, 11, tzinfo=UTC))["here"]
    assert h["race"] == [{"power": "Jerome Archer", "progress": 0.55}, {"power": "Yuri Grom", "progress": 0.2}] and h["progress"] is None
