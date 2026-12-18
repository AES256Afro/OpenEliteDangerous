"""BGS history: conflict days from EDSM's state log and the tick list, influence trends, the story's lines."""

from __future__ import annotations

from datetime import UTC, datetime

from openelite.advisor import bgs
from openelite.advisor.system_story import from_journal, story
from openelite.journal.state import CommanderState


def at(day: int, hour: int) -> int:
    return int(datetime(2026, 12, day, hour, tzinfo=UTC).timestamp())


def iso(day: int, hour: int) -> str:
    return datetime(2026, 12, day, hour, tzinfo=UTC).isoformat()


TICKS = [iso(d, 18) for d in range(5, 18)]  # a tick at 18:00 UTC every day from the 5th to the 17th


def test_days_won_in_a_row_that_settle_a_conflict():
    assert bgs.to_settle(2, 0, 3) == 2 and bgs.to_settle(0, 2, 3) == 4
    assert bgs.to_settle(1, 3, 4) == 3
    assert bgs.to_settle(0, 3, 4) is None  # three days left cannot beat a three-day lead
    assert bgs.to_settle(0, 0, 0) == 4  # four straight days decide a fresh conflict


def edsm_faction(name, *, active=None, pending=None, now_states=("War",), last=None, influence=None):
    return {
        "name": name,
        "influence": 0.3,
        "lastUpdate": last or at(17, 19),
        "activeStates": [{"state": s} for s in now_states],
        "activeStatesHistory": {str(t): [{"state": s} for s in v] for t, v in (active or {}).items()} or [],
        "pendingStatesHistory": {str(t): [{"state": s} for s in v] for t, v in (pending or {}).items()} or [],
        "influenceHistory": {str(t): v for t, v in (influence or {}).items()},
    }


def test_sightings_bound_the_start_tick():
    ticks = sorted(bgs.epoch(t) for t in TICKS)
    # Seen pending at 23:00 on the 13th, active at 19:00 on the 14th: the tick at 18:00 on the 14th began it.
    f = edsm_faction("A", pending={at(13, 23): ["War"]}, active={at(10, 12): ["Boom"], at(14, 19): ["War"]})
    first, pend = bgs.sightings(f, "War")
    assert (first, pend) == (at(14, 19), at(13, 23))
    assert bgs.days_fought(first, pend, ticks, at(17, 20)) == (3, 3)
    # A pending sighting one hour after a tick may predate that tick reaching the system.
    assert bgs.days_fought(first, at(13, 19), ticks, at(17, 20)) == (3, 4)
    # No pending sighting leaves only the lower bound.
    assert bgs.days_fought(first, None, ticks, at(17, 20)) == (3, None)
    # EDSM's log lags: the current states close the timeline, so a war it has not logged yet still counts.
    g = edsm_faction("B", active={at(1, 12): ["Civil Unrest"]}, pending={at(16, 21): ["War"]}, last=at(17, 21))
    assert bgs.sightings(g, "War") == (at(17, 21), at(16, 21))
    assert bgs.sightings(edsm_faction("C", now_states=("Boom",)), "War") == (None, None)


def journal_state() -> CommanderState:
    st = CommanderState()
    st.apply({
        "timestamp": "2026-12-17T20:00:00Z", "event": "FSDJump", "StarSystem": "Testa", "SystemAddress": 5, "StarPos": [0, 0, 0],
        "Population": 1000000, "SystemSecurity": "$SYSTEM_SECURITY_medium;", "SystemGovernment": "$government_Corporate;",
        "SystemFaction": {"Name": "Alpha Corp"},
        "Factions": [
            {"Name": "Alpha Corp", "FactionState": "War", "Government": "Corporate", "Influence": 0.37, "Allegiance": "Federation",
             "ActiveStates": [{"State": "War"}], "MyReputation": 10.0},
            {"Name": "Beta League", "FactionState": "War", "Government": "Democracy", "Influence": 0.37, "Allegiance": "Independent",
             "ActiveStates": [{"State": "War"}], "MyReputation": 0.0},
            {"Name": "Gamma Group", "FactionState": "None", "Government": "Cooperative", "Influence": 0.26, "Allegiance": "Independent", "MyReputation": 0.0},
        ],
        "Conflicts": [{"WarType": "war", "Status": "active",
                       "Faction1": {"Name": "Alpha Corp", "Stake": "Alpha Port", "WonDays": 2},
                       "Faction2": {"Name": "Beta League", "Stake": "", "WonDays": 1}}],
    })
    return st


def history() -> dict:
    return {"factions": [
        edsm_faction("Alpha Corp", pending={at(13, 23): ["War"]}, active={at(14, 19): ["War"]},
                     influence={at(1, 12): 0.30, at(10, 12): 0.32, at(15, 12): 0.35}),
        edsm_faction("Beta League", pending={at(13, 23): ["War"]}, active={at(14, 19): ["War"]},
                     influence={at(1, 12): 0.40, at(10, 12): 0.39, at(15, 12): 0.37}),
        # A stale log that runs two wars together reads as eight days of war; this side is left out.
        edsm_faction("Gamma Group", now_states=(), influence={at(10, 12): 0.26}),
    ]}


def test_story_gives_the_war_day_and_what_settles_it():
    st = journal_state()
    rec = from_journal(st)
    assert rec["factions_at"] == "2026-12-17T20:00:00Z"
    v = bgs.view(rec, history(), TICKS, TICKS[-1], at(18, 0))
    c = v["conflicts"][0]
    assert (c["fought"], c["fought_max"], c["exact"], c["left"]) == (3, 3, True, 4)
    assert c["settle"] == {"Alpha Corp": 2, "Beta League": 3}
    assert not v["before_tick"]

    s = story(rec, st, v)
    war = s["conflicts"][0]["text"]
    assert "Day 4 of up to 7. 2 more days won in a row settle it for Alpha Corp; Beta League needs 3." in war
    fight = next(o for o in s["options"] if o["kind"] == "fight" and o["for"] == "Beta League")
    assert fight["why"].endswith("Day 4 of up to 7; 3 more days won in a row settle it for them.")
    # The journal's reading at arrival closes each line; the week's change runs from the reading on the 10th.
    a = v["factions"]["Alpha Corp"]
    assert a["points"][-1] == [at(17, 20), 0.37] and a["change_7d"] == 0.05
    assert "Influence over the past week: Alpha Corp up 5.0 points, Beta League down 2.0 points." in s["paragraphs"]
    assert s["bgs"] is v

    # A tick after arrival makes the figures a day old.
    later = bgs.view(rec, history(), [*TICKS, iso(18, 18)], iso(18, 18), at(18, 20))
    assert later["before_tick"]
    assert any("came after you arrived" in w for w in story(rec, st, later)["warnings"])


def test_conflict_left_out_when_the_record_is_impossible():
    st = journal_state()
    rec = from_journal(st)
    # Both sides' logs say the war began nine days ago: no day is given rather than a wrong one, except the
    # journal's own reading (won days) still bounds it from below.
    old = {"factions": [edsm_faction(n, active={at(8, 19): ["War"]}) for n in ("Alpha Corp", "Beta League")]}
    c = bgs.view(rec, old, TICKS, TICKS[-1], at(18, 0))["conflicts"][0]
    assert c["fought"] == 3 and c["fought_max"] is None and not c["exact"] and c["settle"] == {}
    assert "At least day 4 of up to 7." in story(rec, st, bgs.view(rec, old, TICKS, TICKS[-1], at(18, 0)))["conflicts"][0]["text"]
    # Without EDSM or ticks the story is the same as before.
    plain = story(rec, st, None)
    assert "of up to 7" not in plain["conflicts"][0]["text"] and plain["bgs"] is None


def test_influence_series_window():
    f = edsm_faction("A", influence={at(1, 12) - 40 * 86400: 0.1, at(1, 12): 0.2, at(16, 12): 0.25}, last=at(17, 12))
    pts = bgs.series(f, at(18, 0))
    assert pts[0][1] == 0.1 and pts[-1] == [at(17, 12), 0.3]  # the reading before the window stays as its left edge
    assert bgs.change(pts, at(18, 0)) == 0.1
    assert bgs.change(pts[-2:], at(18, 0)) is None


def test_tick_watch_reports_only_ticks_after_start():
    import httpx

    from openelite.app.tickwatch import TickWatch

    answers = iter(["2026-12-16T18:05:20+00:00", "2026-12-16T18:05:20+00:00", httpx.ConnectError("offline"),
                    "2026-12-17T18:09:27+00:00", "2026-12-16T18:05:20+00:00", None])
    seen: list[str] = []

    def fetch():
        a = next(answers)
        if isinstance(a, Exception):
            raise a
        return a

    w = TickWatch(fetch=fetch, on_new=seen.append, playing=lambda: True)
    results = [w.check() for _ in range(6)]
    assert results == [None, None, None, "2026-12-17T18:09:27+00:00", None, None]
    assert seen == ["2026-12-17T18:09:27+00:00"] and w.last == "2026-12-17T18:09:27+00:00"


def test_tick_alert_names_the_system_and_its_war(tmp_path):
    from openelite.advisor.alerts import AlertEngine
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    st = journal_state()
    eng = AlertEngine()
    a = eng.on_tick("2026-12-17T18:09:27+00:00", st)[0]
    assert a.title == "BGS tick at 18:09 UTC" and a.severity == "info"
    assert "for Testa is from before it" in a.detail and "The war here is on its next day" in a.detail
    assert eng.on_tick("2026-12-17T18:09:28+00:00", st) == []  # one an hour at most

    rt = Runtime(Store(tmp_path))
    q = rt.subscribe()
    st.apply({"timestamp": "2026-12-17T19:00:00Z", "event": "LoadGame", "Commander": "Test", "GameMode": "Solo"})
    rt.state = st
    rt._on_tick("2026-12-17T18:09:27+00:00")
    msgs = [q.get_nowait() for _ in range(q.qsize())]
    assert [m["type"] for m in msgs] == ["alert", "state"] and msgs[0]["alert"]["key"] == "tick"
    # Off in Settings, or the game not running: the pages still refresh, no alert.
    rt.alerts = AlertEngine()
    rt.store.settings.alerts.bgs_tick = False
    rt._on_tick("2026-12-18T18:00:00+00:00")
    rt.store.settings.alerts.bgs_tick = True
    st.apply({"timestamp": "2026-12-17T21:00:00Z", "event": "Shutdown"})
    rt._on_tick("2026-12-19T18:00:00+00:00")
    msgs = [q.get_nowait() for _ in range(q.qsize())]
    assert [m["type"] for m in msgs] == ["state", "state"]
