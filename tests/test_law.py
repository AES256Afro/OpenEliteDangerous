"""Bounties per ship, law alerts on arrival, per-rule alert switches, community goals."""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from openelite.advisor import alerts as alerts_mod
from openelite.advisor import community
from openelite.advisor.alerts import RULES, AlertEngine
from tests.test_state import make_state

HIGH = "$SYSTEM_SECURITY_high;"


def test_bounties_follow_the_ship_and_clear_when_paid():
    st = make_state()
    ship = st.current_ship_id
    st.apply({"timestamp": "2026-12-18T10:00:00Z", "event": "CommitCrime", "CrimeType": "assault", "Faction": "Testa Patrol", "Bounty": 400})
    st.apply({"timestamp": "2026-12-18T10:01:00Z", "event": "CommitCrime", "CrimeType": "assault", "Faction": "Testa Patrol", "Bounty": 600})
    st.apply({"timestamp": "2026-12-18T10:02:00Z", "event": "CommitCrime", "CrimeType": "collidedAtSpeedInNoFireZone", "Faction": "Other Lot", "Fine": 400})
    assert [(b["faction"], b["amount"], b["ship_id"]) for b in st.bounties] == [("Testa Patrol", 1000, ship)]
    st.apply({"timestamp": "2026-12-18T11:00:00Z", "event": "PayBounties", "Amount": 1000, "Faction": "Other Lot", "ShipID": ship})
    assert len(st.bounties) == 1  # another faction's payment leaves it
    st.apply({"timestamp": "2026-12-18T11:01:00Z", "event": "PayBounties", "Amount": 1000, "Faction": "Testa Patrol", "ShipID": ship})
    assert st.bounties == []


def test_law_alerts_on_arrival():
    st = make_state()
    st.apply({"timestamp": "2026-12-18T10:00:00Z", "event": "CommitCrime", "CrimeType": "assault", "Faction": "Testa Patrol", "Bounty": 2500})
    eng = AlertEngine()
    jump = {"event": "FSDJump", "StarSystem": "Testb", "SystemAddress": 42, "SystemSecurity": HIGH, "Factions": [{"Name": "Testa Patrol"}, {"Name": "Someone Else"}]}
    out = eng.on_event(jump, st)
    assert [a.key for a in out] == ["bounty-here:42"] and out[0].severity == "warn" and "2,500 Cr" in out[0].detail
    # Wanted in the system already raises its own alert; no second one for the same bounty.
    eng = AlertEngine()
    keys = [a.key for a in eng.on_event({**jump, "Wanted": True}, st)]
    assert "wanted-system" in keys and not any(k.startswith("bounty-here") for k in keys)
    # Another ship carries no bounty.
    st.current_ship_id = (st.current_ship_id or 0) + 99
    assert AlertEngine().on_event(jump, st) == []
    # Stolen goods into high security, and an anarchy.
    st.cargo_stolen = {"gold": 4}
    out = AlertEngine().on_event(jump, st)
    assert [a.key for a in out] == ["stolen-security:42"] and "4 t aboard" in out[0].detail
    st.cargo_stolen = {}
    out = AlertEngine().on_event({"event": "FSDJump", "StarSystem": "Freeport", "SystemAddress": 7, "SystemSecurity": "$GAlAXY_MAP_INFO_state_anarchy;"}, st)
    assert [a.key for a in out] == ["anarchy:7"] and out[0].severity == "info"


def test_every_alert_key_has_a_switch():
    src = Path(alerts_mod.__file__).read_text(encoding="utf-8")
    emitted = set(re.findall(r'_emit\(\s*out,\s*f?"([a-z-]+)', src))
    known = {r["key"] for r in RULES}
    assert emitted and emitted <= known, emitted - known
    assert len(known) == len(RULES)


def test_rules_switched_off_stay_quiet(tmp_path):
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    q = rt.subscribe()
    st = make_state()
    a = AlertEngine().on_event({"event": "FSDJump", "StarSystem": "Freeport", "SystemAddress": 7, "SystemSecurity": "$GALAXY_MAP_INFO_state_lawless;"}, st)[0]
    rt.store.settings.alerts.off = ["anarchy"]
    rt._alert(a)
    assert q.qsize() == 0
    rt.store.settings.alerts.off = []
    rt._alert(a)
    assert q.get_nowait()["alert"]["key"] == "anarchy:7"


class FakeLookup:
    def sphere(self, name, radius):
        return []

    def coords(self, names):
        return {"cg land": [3.0, 4.0, 0.0], "far away": [0.0, 0.0, 100.0]}


def test_community_goals_join_the_list_and_the_journal():
    st = make_state()
    st.location.star_pos = [0.0, 0.0, 0.0]
    st.apply({"timestamp": "2026-12-18T09:00:00Z", "event": "CommunityGoal", "CurrentGoals": [
        {"CGID": 801, "Title": "Feed the Guards", "SystemName": "CG Land", "MarketName": "Goal Port", "Expiry": "2026-12-24T07:00:00Z",
         "IsComplete": False, "CurrentTotal": 5000, "PlayerContribution": 320, "NumContributors": 900, "TopTier": {"Name": "Tier 8", "Bonus": ""},
         "TopRankSize": 10, "PlayerInTopRank": False, "TierReached": "Tier 2", "PlayerPercentileBand": 50, "Bonus": 1500000},
        {"CGID": 802, "Title": "Joined, not on the list", "SystemName": "Far Away", "MarketName": "", "Expiry": "2026-12-20T07:00:00Z", "CurrentTotal": 1},
    ]})
    feed = [
        {"id": "801", "title": "Feed the Guards", "expiry": "2026-12-24 07:00:00", "market_name": "Goal Port", "starsystem_name": "CG Land",
         "activityType": "tradeList", "target_commodity_list": "Food Cartridges", "qty": "60000", "target_qty": "120000",
         "objective": "<p>Deliver food &amp; water</p>", "bulletin": "Guards are hungry."},
        {"id": "799", "title": "Over", "expiry": "2026-12-01 07:00:00", "starsystem_name": "Old", "qty": "1", "target_qty": "2"},
        {"id": "803", "title": "Not joined", "expiry": "2026-12-25 07:00:00", "market_name": "Hall", "starsystem_name": "Elsewhere", "qty": "0", "target_qty": "0"},
    ]
    now = datetime(2026, 12, 18, 12, tzinfo=UTC)
    rows = community.goals(feed, st, now, FakeLookup())
    assert [r["id"] for r in rows] == [801, 802, 803]  # joined first, nearest first; the expired one is gone
    g = rows[0]
    assert g["pct"] == 50.0 and g["activity"] == "trade list" and g["objective"] == "Deliver food & water"
    assert g["joined"] and g["contribution"] == 320 and g["band"] == 50 and g["tier"] == 2 and g["top_tier"] == 8
    assert g["distance_ly"] == 5.0 and g["seconds_left"] == 5 * 86400 + 19 * 3600
    assert rows[1]["joined"] and rows[1]["target"] == 0 and rows[1]["pct"] is None and rows[1]["distance_ly"] == 100.0
    assert not rows[2]["joined"] and rows[2]["distance_ly"] is None
    card = community.tonight_card(rows)
    assert card and card["plot"] == ["CG Land", "Far Away"]
    assert card["lines"][0] == "Feed the Guards: Goal Port, CG Land, 5 ly. 5 d 19 h left, 50% of the target."
    assert card["lines"][1] == "Your part: 320, top 50%, tier 2 of 8 reached." and card["lines"][-1] == "1 more running."
    assert community.tonight_card([]) is None


def test_quiet_rules_show_but_never_speak(tmp_path):
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    said: list[str] = []
    rt.speaker.say = said.append
    rt.speaker.set_rate = lambda rate: None
    rt.store.settings.alerts.voice = True
    rt.store.settings.alerts.voice_min_severity = "info"
    q = rt.subscribe()
    a = AlertEngine().on_event({"event": "FSDJump", "StarSystem": "Freeport", "SystemAddress": 7, "SystemSecurity": "$GALAXY_MAP_INFO_state_anarchy;"}, make_state())[0]
    rt._alert(a)
    assert q.qsize() == 1 and said == ["Freeport is an anarchy"]
    rt.store.settings.alerts.quiet = ["anarchy"]
    rt._alert(a)
    assert q.qsize() == 2 and len(said) == 1


def test_quiet_while_on_foot_or_mining(tmp_path):
    from openelite.advisor.alerts import Alert
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    said: list[str] = []
    rt.speaker.say = said.append
    rt.speaker.set_rate = lambda rate: None
    cfg = rt.store.settings.alerts
    cfg.voice, cfg.voice_min_severity = True, "info"
    eng, st = rt.alerts, make_state()
    codex = Alert(key="codex:x", severity="info", title="New codex entry")
    oxygen = Alert(key="oxygen", severity="danger", title="Suit oxygen low")
    hot = Alert(key="temp", severity="warn", title="Suit temperature critical")
    fuel = Alert(key="lowfuel", severity="warn", title="Fuel low")
    cap = Alert(key="cap:iron", severity="info", title="Iron is full")

    eng.on_status({"Flags": 0, "Flags2": 0}, st)
    eng.on_status({"Flags": 0, "Flags2": 1}, st)  # on foot
    assert eng.context() == "on_foot"
    for a in (codex, oxygen, hot):
        rt._alert(a)
    assert said == ["New codex entry", "Suit oxygen low", "Suit temperature critical"]  # the switch is off
    said.clear()
    cfg.quiet_on_foot = True
    for a in (codex, oxygen, hot):
        rt._alert(a)
    assert said == ["Suit oxygen low", "Suit temperature critical"]

    said.clear()
    eng.on_status({"Flags": 1 << 24, "Flags2": 0}, st)  # back in the ship, in normal space
    assert eng.context() == ""
    eng.on_event({"event": "LaunchDrone", "Type": "Prospector"}, st)
    assert eng.context() == "mining"
    cfg.quiet_mining = True
    for a in (codex, fuel, cap):
        rt._alert(a)
    assert said == ["Iron is full"]
    assert eng.context(now=eng._mining_at + 601) == ""  # ten quiet minutes end it
    eng.on_event({"event": "MiningRefined", "Type": "$painite_name;"}, st)
    eng.on_status({"Flags": (1 << 24) | (1 << 4), "Flags2": 0}, st)  # supercruise
    assert eng.context() == ""
    eng.on_event({"event": "SupercruiseEntry", "StarSystem": "X"}, st)
    eng.on_status({"Flags": 1 << 24, "Flags2": 0}, st)
    assert eng.context() == ""


def test_undocking_without_limpets():
    from openelite.journal.state import ShipModule as Module

    st = make_state()
    ship = st.current_ship
    ship.modules.append(Module(slot="Slot05_Size2", item="int_dronecontrol_collection_size1_class1"))
    ship.modules.append(Module(slot="Slot06_Size3", item="int_multidronecontrol_mining_size3_classa"))
    st.credits = 10**9
    st.cargo = {}
    out = AlertEngine().on_event({"event": "Undocked", "StationName": "Test Port"}, st)
    assert [a.key for a in out] == ["limpets"] and "collector, mining multi limpet controllers" in out[0].detail
    st.cargo = {"drones": 8}
    assert AlertEngine().on_event({"event": "Undocked", "StationName": "Test Port"}, st) == []


def test_own_spoken_line_per_rule(tmp_path):
    from openelite.advisor.alerts import Alert, spoken_line
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    hull = Alert(key="hull", severity="danger", title="Hull at 45%", speak="Hull 45 percent")
    assert spoken_line(hull, {}) == "Hull 45 percent"
    assert spoken_line(hull, {"hull": "Commander, {line}"}) == "Commander, Hull 45 percent"
    assert spoken_line(hull, {"hull": "Ouch. {title}"}) == "Ouch. Hull at 45%"
    assert spoken_line(hull, {"hull": "Get out"}) == "Get out" and spoken_line(hull, {"hull": "  "}) == "Hull 45 percent"
    assert spoken_line(Alert(key="crime:Assault", severity="warn", title="Crime"), {"crime": "{title} again"}) == "Crime again"

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    said: list[str] = []
    rt.speaker.say = said.append
    rt.speaker.set_rate = lambda rate: None
    rt.store.settings.alerts.voice = True
    rt.store.settings.alerts.lines = {"hull": "Commander, {line}"}
    rt._alert(hull)
    assert said == ["Commander, Hull 45 percent"]


def test_hear_a_line_before_saving_it(tmp_path):
    from fastapi.testclient import TestClient

    from openelite.app.runtime import Runtime
    from openelite.app.server import create_app
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    said: list[str] = []
    rt.speaker.say = said.append
    rt.speaker.set_rate = lambda rate: None
    client = TestClient(create_app(rt))
    headers = {"host": "127.0.0.1:51834", "origin": "http://127.0.0.1:51834"}
    r = client.post("/api/alerts/say", json={"rule": "hull", "line": "Commander, {line}"}, headers=headers).json()
    assert r["text"] == "Commander, Hull damage" and said == (["Commander, Hull damage"] if r["spoken"] else [])
    assert client.post("/api/alerts/say", json={"rule": "nope", "line": "x"}, headers=headers).status_code == 404
    rt.store.settings.alerts.lines = {"hull": "Get out"}
    rules = {x["key"]: x for x in client.get("/api/alerts/rules", headers=headers).json()}
    assert rules["hull"]["line"] == "Get out" and rules["heat"]["line"] == ""
