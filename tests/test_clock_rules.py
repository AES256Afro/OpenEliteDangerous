"""Route fuel, low fuel steps, mission timers, carrier countdown, Powerplay turn."""

from __future__ import annotations

from datetime import UTC, datetime

from openelite.advisor.alerts import F_IN_MAIN_SHIP, F_SUPERCRUISE, AlertEngine
from openelite.journal.state import Mission
from tests.test_state import make_state


def _ts(s: str) -> float:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC).timestamp()


def test_route_fuel_counts_jumps_to_the_next_scoopable_star():
    st = make_state()
    here = st.location.system
    st.fuel_per_jump = [2.0, 2.0, 2.0]
    st.fuel_level = 5.0
    route = [{"StarSystem": here, "StarClass": "K"}, {"StarSystem": "A", "StarClass": "D"}, {"StarSystem": "B", "StarClass": "N"},
             {"StarSystem": "C", "StarClass": "MS"}, {"StarSystem": "D", "StarClass": "K"}]
    st.nav_route = route
    out = AlertEngine().on_event({"event": "NavRoute"}, st)
    assert [a.key for a in out] == [f"routefuel:{here.lower()}"]
    assert out[0].title == "Fuel for about 2 jumps; the next scoopable star is jump 4" and "2.00 t a jump" in out[0].detail
    st.fuel_level = 8.0  # four jumps reach D
    assert AlertEngine().on_event({"event": "NavRoute"}, st) == []
    st.nav_route = route[:4]
    st.fuel_level = 5.0
    assert "no star on the rest of the route" in AlertEngine().on_event({"event": "NavRoute"}, st)[0].title
    st.fuel_per_jump = []
    assert AlertEngine().on_event({"event": "NavRoute"}, st) == []


def test_low_fuel_steps_once_each_until_refuelled():
    st = make_state()
    st.fuel_capacity = 32.0
    eng = AlertEngine()
    flying = F_IN_MAIN_SHIP | F_SUPERCRUISE
    eng.on_status({"Flags": flying, "Flags2": 0}, st)

    def at(tons):
        return [a.key for a in eng.on_status({"Flags": flying, "Flags2": 0, "Fuel": {"FuelMain": tons}}, st)]

    assert at(6.0) == ["lowfuel:20"]  # 18.75%
    assert at(5.9) == []
    assert at(3.0) == ["lowfuel:10"]  # 9.4%: the 15 step is passed over, not repeated
    assert at(1.5) == ["lowfuel:5"]
    assert at(20.0) == []  # refuelled: steps reset
    assert at(6.0) == []  # same key inside its cooldown


def test_mission_timers_hand_in_and_leaving():
    st = make_state()
    now = _ts("2026-12-18T12:00:00Z")
    st.missions = {1: Mission(mission_id=1, name="Mission_Delivery_name", name_localised="Deliver 10 t of gold", expiry="2026-12-18T12:25:00Z",
                              destination_system="Testb", destination_station="Hand Port")}
    eng = AlertEngine()
    out = eng.on_clock(st, now)
    assert [(a.key, a.severity, a.title) for a in out] == [("mission:1:30", "warn", "Mission expires in 25 min")]
    assert eng.on_clock(st, now + 60) == []
    assert [a.key for a in eng.on_clock(st, now + 16 * 60)] == ["mission:1:10"]
    # Docking at the destination station.
    out = AlertEngine().on_event({"event": "Docked", "StationName": "Hand Port", "MarketID": 9}, st)
    assert [a.key for a in out] == ["handin:9"] and out[0].title == "1 mission ends here" and "Deliver 10 t of gold" in out[0].detail
    # Jumping away from the destination system with the clock running.
    eng = AlertEngine()
    st.location.system = "Testb"
    eng.on_event({"event": "StartJump", "JumpType": "Hyperspace", "StarSystem": "Elsewhere"}, st)
    st.location.system = "Elsewhere"
    st.missions[1].expiry = datetime.fromtimestamp(datetime.now(UTC).timestamp() + 900, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    keys = [a.key for a in eng.on_event({"event": "FSDJump", "StarSystem": "Elsewhere"}, st)]
    assert "mission-left:1" in keys
    st.missions = {}
    assert [a.key for a in AlertEngine().on_event({"event": "MissionCompleted", "MissionID": 1}, st)] == ["missions-done"]


def test_carrier_countdown_follows_the_departure():
    st = make_state()
    st.apply({"timestamp": "2026-12-18T12:00:00Z", "event": "CarrierJumpRequest", "CarrierID": 1, "SystemName": "Far", "Body": "Far A 1",
              "SystemAddress": 5, "BodyID": 3, "DepartureTime": "2026-12-18T12:15:00Z"})
    dep = _ts("2026-12-18T12:15:00Z")
    eng = AlertEngine()
    assert eng.on_clock(st, dep - 900) == []
    assert [a.title for a in eng.on_clock(st, dep - 590)] == ["Carrier jumps to Far A 1 in 10 minutes"]
    assert eng.on_clock(st, dep - 500) == []
    lock = eng.on_clock(st, dep - 190)  # the 5 minute stage passed while the app was closed: only the current one speaks
    assert [(a.title, a.severity) for a in lock] == [("Carrier lockdown", "warn")]
    assert [a.title for a in eng.on_clock(st, dep + 400)] == ["Carrier can jump again"]
    st.apply({"timestamp": "2026-12-18T12:01:00Z", "event": "CarrierJumpCancelled", "CarrierID": 1})
    assert st.carrier_jump == {} and AlertEngine().on_clock(st, dep - 30) == []


def test_powerplay_turn_warning_only_when_pledged():
    st = make_state()
    thursday = _ts("2026-12-24T06:30:00Z")
    st.powerplay.power = ""
    assert AlertEngine().on_clock(st, thursday) == []
    st.powerplay.power = "Aisling Duval"
    out = AlertEngine().on_clock(st, thursday)
    assert [a.title for a in out] == ["Powerplay cycle turns in 30 min"]


def test_runtime_clock_runs_only_while_playing(tmp_path):
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    q = rt.subscribe()
    st = make_state()
    st.missions = {1: Mission(mission_id=1, name="M", expiry="2026-12-18T12:05:00Z")}
    rt.state = st
    rt._server_due = float("inf")  # no network from this test
    rt._galnet_session = st.session.started = "2026-12-18T11:00:00Z"
    st.session.running = False
    rt._clock(_ts("2026-12-18T12:00:00Z"))
    assert q.qsize() == 0
    st.session.running = True
    rt._clock(_ts("2026-12-18T12:00:00Z"))
    assert q.get_nowait()["alert"]["key"] == "mission:1:10"


RSS = """<?xml version="1.0"?><rss><channel>
<item><title>Old news</title><link>https://example.test/old</link><description>Was here.</description><pubDate>Thu, 17 Dec 3312 10:00:00 +0000</pubDate></item>
{extra}
</channel></rss>"""


def _runtime_with(tmp_path, answers):
    import httpx

    from openelite.app.runtime import Runtime
    from openelite.config import Store
    from openelite.sources.http import USER_AGENT

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))

    def fake(req: httpx.Request) -> httpx.Response:
        body = answers[req.url.host]
        return httpx.Response(200, text=body() if callable(body) else body)

    rt.http._client = httpx.Client(transport=httpx.MockTransport(fake), headers={"User-Agent": USER_AGENT})
    return rt


def test_server_status_alerts_on_change(tmp_path):
    rt = _runtime_with(tmp_path, {"ed-server-status.orerve.net": '{"status": "Good", "message": "", "code": 1}'})
    q = rt.subscribe()
    rt.check_server()
    assert rt.server["status"] == "Good" and rt.server["error"] == "" and q.qsize() == 0
    alerts = rt.alerts.on_server("Good", {"status": "Maintenance", "message": "Back at 10:00 UTC"})
    assert [(a.key, a.severity, a.title, a.detail) for a in alerts] == [("server:trouble", "warn", "Frontier servers: Maintenance", "Back at 10:00 UTC")]
    assert rt.alerts.on_server("Maintenance", {"status": "Maintenance"}) == []
    assert [a.key for a in rt.alerts.on_server("Maintenance", {"status": "Good"})] == ["server:good"]
    assert rt.alerts.on_server("", {"status": "Good"}) == []


def test_galnet_digest_once_a_session(tmp_path):
    feed = {"body": RSS.format(extra="")}
    rt = _runtime_with(tmp_path, {"www.elitedangerous.com": lambda: feed["body"]})
    q = rt.subscribe()
    rt.check_galnet()  # first run: remembers, says nothing
    assert q.qsize() == 0 and rt.galnet_new() == set()
    feed["body"] = RSS.format(extra="<item><title>Fresh story</title><link>https://example.test/new</link><description>New.</description><pubDate>Fri, 18 Dec 3312 10:00:00 +0000</pubDate></item>")
    import shutil
    shutil.rmtree(rt.store.cache_dir / "http", ignore_errors=True)
    (rt.store.cache_dir / "http").mkdir(parents=True, exist_ok=True)
    rt.check_galnet()
    msgs = [q.get_nowait() for _ in range(q.qsize())]
    alerts = [m["alert"] for m in msgs if m["type"] == "alert"]
    assert [a["title"] for a in alerts] == ["1 new GalNet article"] and alerts[0]["detail"].startswith("Fresh story.")
    assert rt.galnet_new() == {"https://example.test/new"}
