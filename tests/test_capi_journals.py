"""Journals from Frontier: which days are missing, one request per day, 204 and 206 handled, files
saved outside the game folder, and the replay reading them in order without doubling events that a
local file already has."""

from __future__ import annotations

import json
from datetime import date

from openelite.app.runtime import Runtime
from openelite.config import Store
from openelite.sources.capi_journals import CapiJournals, local_days, missing_days, replay_files


def line(ts, event, **kw):
    return json.dumps({"timestamp": ts, "event": event, **kw})


class FakeCapi:
    def __init__(self, folder, answers):
        self.folder = folder
        self.connected = True
        self.last_pull_at = 0.0
        self.answers = answers
        self.asked = []

    def journal(self, day):
        self.asked.append(day)
        return self.answers.get(day, (204, ""))


def test_missing_days_and_replay_order(tmp_path):
    game = tmp_path / "game"
    game.mkdir()
    (game / "Journal.2026-12-17T133233.01.log").write_text("", encoding="utf-8")
    (game / "Journal.221231235959.01.log").write_text("", encoding="utf-8")
    files = sorted(game.iterdir())
    assert local_days(files) == {"2026-12-17", "2022-12-31"}
    miss = missing_days(local_days(files), date(2026, 12, 18), back=3)
    assert miss == ["2026-12-16", "2026-12-15"]  # the 17th has a file; today is never asked

    capi_dir = tmp_path / "capi" / "journals"
    capi_dir.mkdir(parents=True)
    (capi_dir / "Journal.2026-12-16T000000.00.log").write_text("", encoding="utf-8")
    (capi_dir / "Journal.2026-12-17T000000.00.log").write_text("", encoding="utf-8")  # local wins for the 17th
    order = [f.name for f in replay_files([game / "Journal.221231235959.01.log", game / "Journal.2026-12-17T133233.01.log"], capi_dir)]
    assert order == ["Journal.221231235959.01.log", "Journal.2026-12-16T000000.00.log", "Journal.2026-12-17T133233.01.log"]


def test_backfill_asks_each_day_once_and_saves(tmp_path):
    game = tmp_path / "game"
    game.mkdir()
    (game / "Journal.2026-12-17T133233.01.log").write_text("", encoding="utf-8")
    capi = FakeCapi(tmp_path / "capi", {
        "2026-12-16": (200, line("2026-12-16T20:00:00Z", "Location", StarSystem="Sol", StarPos=[0, 0, 0], SystemAddress=10477373803)),
        "2026-12-15": (206, "partial"),
    })
    saved = []
    j = CapiJournals(capi, local=lambda: sorted(game.iterdir()), on_saved=lambda: saved.append(1), gap=0, today=lambda: date(2026, 12, 18))
    j._run()  # what the thread runs, here in the test's own thread
    assert capi.asked[:3] == ["2026-12-16", "2026-12-15", "2026-12-14"] and len(capi.asked) == 25 - 1
    assert (capi.folder / "journals" / "Journal.2026-12-16T000000.00.log").exists() and saved == [1]
    st = j.status()
    assert st["missing"] == 24 and st["saved"] == 1 and st["no_play"] == 22 and st["todo"] == 1  # the open day is asked again later
    again = CapiJournals(capi, local=lambda: sorted(game.iterdir()), gap=0, today=lambda: date(2026, 12, 18))
    assert again.todo() == ["2026-12-15"]


def test_replay_skips_events_a_local_file_already_has(tmp_path):
    game = tmp_path / "game"
    game.mkdir()
    # A local session that ran past midnight into the 17th, and Frontier's copy of the 17th.
    (game / "Journal.2026-12-16T230000.01.log").write_text("\n".join([
        line("2026-12-16T23:00:00Z", "Fileheader", gameversion="4.0.0.1", build="r1"),
        line("2026-12-16T23:00:05Z", "LoadGame", Commander="Test", FID="F1", GameMode="Solo"),
        line("2026-12-17T00:30:00Z", "FSDJump", StarSystem="Sol", SystemAddress=1, StarPos=[0, 0, 0]),
    ]) + "\n", encoding="utf-8")
    (tmp_path / "home").mkdir()
    store = Store(tmp_path / "home")
    rt = Runtime(store)
    capi_dir = rt.capi_journals.folder
    capi_dir.mkdir(parents=True)
    (capi_dir / "Journal.2026-12-17T000000.00.log").write_text("\n".join([
        line("2026-12-17T00:30:00Z", "FSDJump", StarSystem="Sol", SystemAddress=1, StarPos=[0, 0, 0]),
        line("2026-12-17T01:00:00Z", "FSDJump", StarSystem="Alpha Centauri", SystemAddress=2, StarPos=[3, 0, 3]),
    ]) + "\n", encoding="utf-8")
    rt.journal_dir = game
    rt._replay()
    st = rt.snapshot()
    assert st.visited["Sol"].visits == 1 and st.visited["Alpha Centauri"].visits == 1
    assert st.location.system == "Alpha Centauri"


def test_capi_journal_request(tmp_path):
    import time

    import httpx

    from openelite.sources.capi import Capi

    seen = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append(req.url.path)
        if req.url.path == "/journal/2026/12/16":
            return httpx.Response(200, text=line("2026-12-16T20:00:00Z", "Shutdown") + "\n")
        if req.url.path == "/journal/2026/12/15":
            return httpx.Response(204)
        return httpx.Response(206, text="partial")

    store = Store(tmp_path)
    store.secrets.capi_access_token = "acc"
    store.secrets.capi_refresh_token = "ref"
    store.secrets.capi_token_expires = time.time() + 3600
    c = Capi(store, transport=httpx.MockTransport(handler))
    assert c.journal("2026-12-16") == (200, line("2026-12-16T20:00:00Z", "Shutdown") + "\n")
    assert c.journal("2026-12-15") == (204, "")
    assert c.journal("2026-12-17")[0] == 206
    assert seen == ["/journal/2026/12/16", "/journal/2026/12/15", "/journal/2026/12/17"]
