"""Tips and dangers: the knowledge base, what applies right now, and the alert rules the tips name."""

from __future__ import annotations

import json
import time

from openelite.advisor.activities import activity_rows
from openelite.advisor.alerts import F2_GLIDE, F2_SCO, F_IN_MAIN_SHIP, F_SUPERCRUISE, AlertEngine
from openelite.advisor.tips import right_now, tip_rows, tips_view
from openelite.journal.state import Body
from openelite.kb.loader import load
from tests.test_state import make_state


def test_kb_tips_are_consistent():
    rows = tip_rows()
    ids = [t["id"] for t in rows]
    assert len(ids) == len(set(ids)) and len(ids) >= 30
    acts = {a["key"] for a in activity_rows()}
    for t in rows:
        assert t.get("title") and t.get("text") and t.get("trigger"), t["id"]
        assert set(t.get("activities", [])) <= acts, t["id"]
        for w in t.get("watched", []):
            assert isinstance(w, str) and w, t["id"]
        for s in t.get("sources", []):
            assert s.startswith("https://"), t["id"]
    text = json.dumps(load("tips"))
    assert "—" not in text and "–" not in text
    # Every alert key a tip names is one the engine actually raises somewhere.
    source = open("src/openelite/advisor/alerts.py", encoding="utf-8").read()
    for t in rows:
        for w in t.get("watched", []):
            needle = f'"{w[:-1]}:' if w.endswith(":") else f'"{w}"'
            assert needle in source, f"{t['id']}: alert key {w} is not raised by the engine"


def test_right_now_reads_the_state():
    st = make_state()
    assert right_now(st) == []
    st.credits = 1_000_000
    now = right_now(st)
    assert now[0]["id"] == "rebuy_check" and now[0]["severity"] == "danger" and now[0]["view"] == "ships/3"
    st.credits = 4_000_000
    assert right_now(st)[0]["severity"] == "warn"
    st.credits = 50_000_000
    st.legal_state = "Wanted"
    assert [n["id"] for n in right_now(st)] == ["wanted_status"]
    st.legal_state = ""
    st.location.docked = False
    st.fuel_capacity, st.fuel_level = 32.0, 4.0
    st.nav_route = [{"StarSystem": "Testland", "StarClass": "K"}, {"StarSystem": "Dark Place", "StarClass": "N"}]
    ids = [n["id"] for n in right_now(st)]
    assert ids == ["low_fuel", "neutron_approach"]
    st.nav_route[1]["StarClass"] = "T"
    assert [n["id"] for n in right_now(st)] == ["low_fuel", "not_scoopable_route"]
    st.session.game_mode = "Open"
    st.unsold_exploration_systems = [f"S{i}" for i in range(25)]
    ids = [n["id"] for n in right_now(st)]
    assert "data_unsold" in ids and "open_mode" in ids


def test_tips_view_counts_alerts_against_tips():
    st = make_state()
    eng = AlertEngine()
    eng.on_event({"event": "Interdicted", "Submitted": True, "Interdictor": "Pirate", "IsPlayer": False}, st)
    eng.on_event({"event": "StartJump", "JumpType": "Hyperspace", "StarSystem": "Jackson's Lighthouse", "StarClass": "N"}, st)
    v = tips_view(st, eng)
    tips = {t["id"]: t for topic in v["topics"] for t in topic["tips"]}
    assert tips["interdiction"]["live"] and tips["interdiction"]["fired"] == 1 and tips["interdiction"]["last"]
    assert tips["neutron_approach"]["fired"] == 1 and tips["black_hole"]["fired"] == 1  # both watch the star: prefix
    assert tips["cz_side"]["live"] is False and tips["cz_side"]["fired"] == 0
    assert v["alerts_total"] == 2 and v["watched_count"] < v["tip_count"]
    assert v["comfort"]["kit"] and v["comfort"]["examples"]


def test_new_alert_rules():
    st = make_state()
    eng = AlertEngine()
    # Rebuy on undock.
    st.credits = 1_000_000
    out = eng.on_event({"event": "Undocked", "StationName": "Test Port"}, st)
    assert [a.key for a in out] == ["rebuy"] and out[0].severity == "danger"
    # Hyperdiction, boosted jump, unsold data, resurrect.
    assert [a.key for a in eng.on_event({"event": "Interdicted", "IsThargoid": True, "Submitted": False}, st)] == ["hyperdiction"]
    assert [a.key for a in eng.on_event({"event": "FSDJump", "StarSystem": "X", "BoostUsed": True}, st)] == ["boosted"]
    st.unsold_organic = [{"genus": "x"}] * 6
    assert [a.key for a in eng.on_event({"event": "FSDJump", "StarSystem": "Y"}, st)] == ["unsold"]
    assert eng.on_event({"event": "Resurrect", "Option": "rebuy", "Cost": 2_500_000}, st)[0].title == "Rebuy paid: 2,500,000 Cr"
    # High gravity on approach.
    st.bodies[7] = Body(body_name="Testland A 7", body_id=7, surface_gravity=24.0)
    out = eng.on_event({"event": "ApproachBody", "Body": "Testland A 7"}, st)
    # 2.4 g alone is a warn; the test ship has no shield, which grades it one step worse.
    assert out[0].key == "gravity:Testland A 7" and out[0].severity == "danger" and "2.4 g" in out[0].title
    assert [a.key for a in eng.on_event({"event": "ApproachBody", "Body": "Nowhere"}, st)] == ["gravity-unknown:Nowhere"]


def test_status_rules_glide_sco_and_empty_tank():
    st = make_state()
    eng = AlertEngine()
    flying = F_IN_MAIN_SHIP | F_SUPERCRUISE
    eng.on_status({"Flags": flying, "Flags2": 0}, st)  # first reading only seeds
    assert [a.key for a in eng.on_status({"Flags": flying, "Flags2": F2_GLIDE}, st)] == ["glide"]
    # A Mandalay is an SCO hull: a long burst raises nothing.
    eng._sco_since = time.time() - 60
    assert eng.on_status({"Flags": flying, "Flags2": F2_SCO}, st) == []
    st.ships[3].ship_type = "krait_mkii"
    eng._sco_since = time.time() - 60
    assert [a.key for a in eng.on_status({"Flags": flying, "Flags2": F2_SCO}, st)] == ["sco"]
    # The flag dropping resets the timer.
    eng.on_status({"Flags": flying, "Flags2": 0}, st)
    assert eng._sco_since == 0.0
    # Out of fuel in flight, but not while scooping.
    st.fuel_capacity = 32.0
    assert [a.key for a in eng.on_status({"Flags": flying, "Flags2": 0, "Fuel": {"FuelMain": 0.1, "FuelReservoir": 0.4}}, st)] == ["nofuel"]
    eng2 = AlertEngine()
    eng2.on_status({"Flags": flying, "Flags2": 0}, st)
    assert eng2.on_status({"Flags": flying | (1 << 11), "Flags2": 0, "Fuel": {"FuelMain": 0.1}}, st) == []
