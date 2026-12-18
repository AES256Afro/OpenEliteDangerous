"""EDSM travel-history import: one-week windows walking back from the first journal event, visits
counted once per log line, coordinates looked up afterwards, progress saved for a resume, and the
older visits on the map."""

from __future__ import annotations

from datetime import UTC, datetime
from urllib.parse import parse_qs

import httpx
import pytest

from openelite.galaxy.map import map_data
from openelite.journal.state import CommanderState
from openelite.sources import edsm_history
from openelite.sources.edsm_history import EdsmHistory

LOGS = {
    "2026-12-10 00:00:00": [{"system": "Shinrarta Dezhra", "date": "2026-12-12 10:00:00"}, {"system": "Sol", "date": "2026-12-15 08:00:00"}],
    "2026-12-03 00:00:00": [{"system": "Sol", "date": "2026-12-05 09:00:00"}],
}


def history(tmp_path, seen, msgnum=100, launch=datetime(2026, 11, 26, tzinfo=UTC), monkeypatch=None):
    def fake(req: httpx.Request) -> httpx.Response:
        q = parse_qs(req.url.query.decode())
        seen.append((req.url.path, q))
        if req.url.path.endswith("get-logs"):
            if msgnum != 100:
                return httpx.Response(200, json={"msgnum": msgnum, "msg": "nope"})
            return httpx.Response(200, json={"msgnum": 100, "msg": "OK", "logs": LOGS.get(q["startDateTime"][0], [])})
        names = q["systemName[]"]
        known = {"Sol": {"x": 0, "y": 0, "z": 0}, "Shinrarta Dezhra": {"x": 55.7, "y": 17.6, "z": 27.2}}
        return httpx.Response(200, json=[{"name": n, "id64": 10477373803 if n == "Sol" else 3932277478106, "coords": known[n]} for n in names if n in known])

    if monkeypatch:
        monkeypatch.setattr(edsm_history, "LAUNCH", launch)
    return EdsmHistory(tmp_path / "edsm_history.json", credentials=lambda: ("CMDR Test", "key"), transport=httpx.MockTransport(fake), pace=0, coord_pace=0)


def run(h):
    while h.step()[0]:
        pass


def test_walks_back_a_week_at_a_time_then_finds_coordinates(tmp_path, monkeypatch):
    seen = []
    h = history(tmp_path, seen, monkeypatch=monkeypatch)
    h.data["until"] = "2026-12-17T19:32:26Z"
    run(h)
    windows = [(q["startDateTime"][0], q["endDateTime"][0]) for path, q in seen if path.endswith("get-logs")]
    assert windows == [("2026-12-10 19:32:26", "2026-12-17 19:32:25"), ("2026-12-03 19:32:26", "2026-12-10 19:32:25"),
                       ("2026-11-26 19:32:26", "2026-12-03 19:32:25"), ("2026-11-26 00:00:00", "2026-11-26 19:32:25")]
    st = h.status()
    assert st["phase"] == "done" and st["systems"] == 0  # the fake keys logs by midnight windows, so none matched


def test_counts_visits_and_places_them_on_the_map(tmp_path, monkeypatch):
    seen = []
    h = history(tmp_path, seen, monkeypatch=monkeypatch)
    h.data["until"] = "2026-12-17T00:00:00Z"
    run(h)
    sol = h.data["systems"]["sol"]
    assert sol["visits"] == 2 and sol["first"] == "2026-12-05T09:00:00Z" and sol["last"] == "2026-12-15T08:00:00Z"
    assert sol["coords"] == [0.0, 0.0, 0.0] and sol["id64"] == 10477373803
    st = h.status()
    assert st["systems"] == 2 and st["visits"] == 3 and st["with_coords"] == 2 and st["phase"] == "done"

    again = EdsmHistory(tmp_path / "edsm_history.json", credentials=lambda: ("CMDR Test", "key"))
    assert again.status()["phase"] == "done" and again.older_visits()["sol"]["visits"] == 2

    class Lookup:
        def sphere(self, name, radius):
            return [{"name": "Sol", "coords": {"x": 0, "y": 0, "z": 0}}]

        def coords(self, names):
            return {}

    st8 = CommanderState()
    st8.apply({"timestamp": "2026-12-17T19:32:26Z", "event": "FSDJump", "StarSystem": "Sol", "SystemAddress": 10477373803, "StarPos": [0, 0, 0]})
    m = map_data(st8, Lookup(), None, 20, older=h.older_visits())
    assert m["systems"][0]["visits"] == 3
    assert {v["name"] for v in m["visited"]} == {"Sol", "Shinrarta Dezhra"}


def test_bad_key_stops_with_a_sentence(tmp_path, monkeypatch):
    h = history(tmp_path, [], msgnum=203, monkeypatch=monkeypatch)
    h.data["until"] = "2026-12-17T00:00:00Z"
    with pytest.raises(ValueError, match="does not know that commander name"):
        h.step()
    assert h.data["cursor"] == ""


def test_needs_a_key(tmp_path):
    h = EdsmHistory(tmp_path / "x.json", credentials=lambda: ("CMDR Test", ""))
    with pytest.raises(ValueError, match="API key"):
        h.start("2026-12-17T00:00:00Z")
