"""Dangers of a system: landing severity, the loss record, and the alerts that say so in time. No network."""

from __future__ import annotations

import time

import pytest

from openelite.advisor import hazards
from openelite.advisor.alerts import (
    F2_GLIDE,
    F_ALT_AVERAGE,
    F_HAS_LAT_LONG,
    F_IN_MAIN_SHIP,
    F_LANDED,
    F_SUPERCRUISE,
    AlertEngine,
    G,
)
from openelite.app.runtime import Runtime
from openelite.config import Store
from openelite.sources import edsm, spansh
from tests.test_state import make_state

ENGINES = {"slot": "MainEngines", "item": "int_engine_size5_class5"}


def report(**kw):
    return {"system": "Heavyland", "bodies": [], "stars": [], "deaths": None, "traffic": None, "errors": [], **kw}


def body(name, g):
    return {"body": name, "g": g, "distance_ls": 100}


def fit_ship(st, shield=True):
    """A shield, so the bare test ship does not raise every grade."""
    mods = st.current_ship.modules
    if shield:
        mods.append(mods[0].model_copy(update={"slot": "Slot02_Size5", "item": "int_shieldgenerator_size5_class5", "engineering": None}))
    return st


def keys(alerts):
    return [a.key for a in alerts]


@pytest.mark.parametrize(("g", "key", "severity", "walk"), [
    (0.05, "normal", "info", True), (0.99, "normal", "info", True), (1.0, "caution", "warn", True), (1.5, "hard", "warn", True),
    (2.5, "dangerous", "danger", True), (2.7, "dangerous", "danger", False), (4.0, "extreme", "danger", False), (45, "extreme", "danger", False),
])
def test_landing_steps(g, key, severity, walk):
    got = hazards.landing(g)
    assert (got["key"], got["severity"], got["walk"]) == (key, severity, walk)


def test_ship_moves_heavy_bodies_one_step_only():
    assert hazards.landing(1.6, ["no shield"])["key"] == "dangerous"
    raised = hazards.landing(2.6, ["no shield"])
    assert raised["key"] == "extreme" and raised["meaning"] == hazards.landing(2.6)["meaning"]  # not "among the heaviest known"
    assert hazards.landing(0.4, ["no shield"])["key"] == "normal"
    assert hazards.landing(5, ["a", "b"])["key"] == "extreme" and not hazards.landing(5, ["a"])["raised"]


def test_ship_factors_read_mass_shield_and_hull():
    st = make_state()
    assert any("shield" in f for f in hazards.ship_factors(st))
    fit_ship(st)
    st.current_ship.modules.append(st.current_ship.modules[0].model_copy(update={"slot": ENGINES["slot"], "item": ENGINES["item"], "engineering": None}))
    assert hazards.ship_factors(st) == []
    st.cargo = {"gold": 5000}
    st.current_ship.hull_health = 0.3
    got = hazards.ship_factors(st)
    assert len(got) == 2 and "optimal" in got[0] and got[1] == "hull at 30%"


def test_entering_warns_with_the_worst_body_and_light_moons_stay_known():
    st, eng = fit_ship(make_state()), AlertEngine()
    v = hazards.view(st, report(bodies=[body("Heavyland 2", 0.2), body("Heavyland 1", 6.7), body("Heavyland 3", 1.2)]))
    assert [b["body"] for b in v["bodies"]] == ["Heavyland 1", "Heavyland 3"] and v["landable"] == 3
    out = eng.on_hazards(v)
    assert keys(out) == ["gravity-system:Heavyland"] and out[0].severity == "danger" and "6.7 g on Heavyland 1" in out[0].title
    assert not eng.on_hazards(v)  # said once per visit
    # The report also answers on approach: heavy warns, light says nothing, unheard-of asks for a look.
    assert eng.on_event({"event": "ApproachBody", "Body": "Heavyland 1"}, st)[0].severity == "danger"
    assert not eng.on_event({"event": "ApproachBody", "Body": "Heavyland 2"}, st)
    assert keys(eng.on_event({"event": "ApproachBody", "Body": "Heavyland 9"}, st)) == ["gravity-unknown:Heavyland 9"]
    mild = AlertEngine().on_hazards(hazards.view(st, report(bodies=[body("Heavyland 3", 1.2)])))
    assert mild[0].severity == "info"


def test_own_scans_win_and_warn_when_nobody_reported_the_body():
    st, eng = fit_ship(make_state()), AlertEngine()
    ev = {"event": "Scan", "SystemAddress": 42, "BodyID": 5, "BodyName": "Testland 5", "PlanetClass": "Metal rich body", "Landable": True, "SurfaceGravity": 3 * G, "WasDiscovered": True}
    st.apply(ev)
    got = [a for a in eng.on_event(ev, st) if a.key.startswith("gravity-scan")]
    assert got[0].severity == "danger" and "3.0 g" in got[0].title
    assert not [a for a in eng.on_event(ev, st) if a.key.startswith("gravity-scan")]
    v = hazards.view(st, {**report(bodies=[body("Testland 5", 1.1)]), "system": "Testland"}, here=True)
    assert v["bodies"][0]["g"] == 3.0


def test_loss_record_and_its_clues():
    st = make_state()

    def rec(total, arrivals, week=0, week_in=0):
        return hazards.view(st, {**report(), "system": "Deciat", "deaths": {"total": total, "week": week, "day": 0}, "traffic": {"total": arrivals, "week": week_in, "day": 0}})

    # The counts read from EDSM on 2026-12-22.
    assert rec(333, 19074)["record"]["level"] == "typical" and rec(333, 19074)["clues"] == []
    assert rec(2290, 5111)["record"]["level"] == "high"
    deciat = rec(7391, 40804, 18, 283)
    assert deciat["record"]["level"] == "elevated" and deciat["record"]["recent"]
    assert "Felicity Farseer" in deciat["clues"][0] and "not in Open" in deciat["clues"][0]
    st.session.game_mode = "Open"
    assert "other commanders can attack you" in rec(7391, 40804)["clues"][0]
    assert rec(10, 20)["record"] is None  # too few to judge
    assert keys(AlertEngine().on_hazards(deciat)) == ["losses:Deciat"]


def test_close_stars_and_route_end():
    st = fit_ship(make_state())
    stars = [{"star": "Heavyland A", "kind": "K star", "main": True, "distance_ls": 0.0}, {"star": "Heavyland B", "kind": "M star", "main": False, "distance_ls": 5.8},
             {"star": "Heavyland C", "kind": "M star", "main": False, "distance_ls": 35000.0}]
    v = hazards.view(st, report(stars=stars))
    assert [s["star"] for s in v["stars"]] == ["Heavyland B"]
    assert keys(AlertEngine().on_hazards(v)) == ["close-star:Heavyland"]
    assert keys(AlertEngine().on_hazards(v, ahead=True)) == ["destination:Heavyland"]
    assert not AlertEngine().on_hazards(hazards.view(st, report(bodies=[body("Heavyland 3", 1.2)])), ahead=True)


def fly(eng, st, samples, flags=F_IN_MAIN_SHIP | F_HAS_LAT_LONG, flags2=0):
    out = []
    for sec, alt in samples:
        out += eng.on_status({"timestamp": f"2026-12-22T10:00:{sec:02d}Z", "Flags": flags, "Flags2": flags2, "Altitude": alt, "BodyName": "Testland 5"}, st)
    return [a for a in out if a.key == "sink"]


def test_sink_rate():
    st = make_state()
    fall = [(0, 3000), (1, 2700), (2, 2400), (3, 2100), (4, 1800), (5, 1500), (6, 1200)]
    got = fly(AlertEngine(), st, fall)
    assert got and got[0].severity == "danger" and "300 m/s" in got[0].title
    assert not fly(AlertEngine(), st, [(i, 300 - 10 * i) for i in range(20)])  # a normal descent
    assert not fly(AlertEngine(), st, [(i, 1000 + 300 * i) for i in range(6)])  # climbing
    for flags in (F_LANDED, F_SUPERCRUISE, F_ALT_AVERAGE):
        assert not fly(AlertEngine(), st, fall, F_IN_MAIN_SHIP | F_HAS_LAT_LONG | flags)
    assert not fly(AlertEngine(), st, fall, flags2=F2_GLIDE)
    # 50 m/s at 400 m: fine on a moon, late on a heavy body.
    slow = [(i, 700 - 50 * i) for i in range(7)]
    assert not fly(AlertEngine(), st, slow)
    heavy = AlertEngine()
    heavy.known_g["Testland 5"] = 2.0
    assert fly(heavy, st, slow)


def test_glide_repeats_the_warning_on_a_heavy_body():
    st, eng = fit_ship(make_state()), AlertEngine()
    eng.known_g["Testland 5"] = 2.8
    eng.on_status({"Flags": F_IN_MAIN_SHIP}, st)
    out = eng.on_status({"Flags": F_IN_MAIN_SHIP, "Flags2": F2_GLIDE, "BodyName": "Testland 5"}, st)
    assert keys(out) == ["gravity:glide:Testland 5", "glide"] and out[0].severity == "danger" and "on foot" in out[0].detail


class FakeCache:
    def __init__(self, down=()):
        self.down, self.asked = down, []

    def post_json(self, url, ttl, payload):
        self.asked.append("spansh")
        if "spansh" in self.down:
            raise OSError
        star = "type" in payload["filters"]
        rows = [{"system_name": "Heavyland", "name": "Heavyland A", "type": "Star", "subtype": "K star", "is_main_star": True, "distance_to_arrival": 0}] if star else [
            {"system_name": "Heavyland", "name": "Heavyland 1", "type": "Planet", "is_landable": True, "gravity": 4.4, "distance_to_arrival": 12.2},
            {"system_name": "Elsewhere", "name": "Elsewhere 1", "type": "Planet", "is_landable": True, "gravity": 9.9}]
        return {"results": rows}, time.time()

    def get_json(self, url, ttl, params=None):
        kind = url.rsplit("/", 1)[1]
        self.asked.append(kind)
        if "edsm" in self.down:
            raise OSError
        return {kind: {"total": 60 if kind == "deaths" else 100, "week": 0, "day": 0}}, time.time()


def test_fetch_joins_sources_and_names_the_one_that_failed():
    got = hazards.fetch(FakeCache(), "Heavyland")
    assert [b["body"] for b in got["bodies"]] == ["Heavyland 1"] and got["traffic"]["total"] == 100 and got["errors"] == []
    assert hazards.fetch(FakeCache(down=("spansh",)), "Heavyland")["errors"] == ["Spansh"]
    down = hazards.fetch(FakeCache(down=("spansh", "edsm")), "Heavyland")
    assert down["errors"] == ["Spansh", "EDSM"] and not hazards.view(make_state(), down)["charted"]
    assert spansh.system_bodies(FakeCache(), "Heavyland", 7) == {"landable": [], "stars": []}  # rows of another system are dropped
    assert edsm.losses(FakeCache(), "Heavyland") == {"total": 60, "week": 0, "day": 0}


def test_runtime_looks_up_jumps_and_the_end_of_a_route(tmp_path, monkeypatch):
    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    asked = []
    monkeypatch.setattr(rt, "_hazard_start", lambda system, id64, ahead: asked.append((system, id64, ahead)))
    jump = {"event": "StartJump", "JumpType": "Hyperspace", "StarSystem": "Heavyland", "SystemAddress": 7}
    rt._hazard_triggers([jump, {"event": "StartJump", "JumpType": "Supercruise"}], route=False)
    rt.state.nav_route = [{"StarSystem": s, "SystemAddress": i} for i, s in enumerate(("Here", "Mid", "End"))]
    rt._hazard_triggers([], route=True)
    rt.store.settings.alerts.hazard_lookup = False
    rt._hazard_triggers([jump], route=True)
    assert asked == [("Heavyland", 7, False), ("End", 2, True)]


def test_runtime_check_publishes_the_alert_and_keeps_the_report(tmp_path):
    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    rt.http = FakeCache()
    q = rt.subscribe()
    rt._hazard_check("Heavyland", 0, False)
    sent = []
    while not q.empty():
        m = q.get_nowait()
        if m["type"] == "alert":
            sent.append(m["alert"]["key"])
    assert sent == ["gravity-system:Heavyland", "losses:Heavyland"]
    n = len(rt.http.asked)
    assert rt.hazard_report("HEAVYLAND")["bodies"] and len(rt.http.asked) == n
