"""EDSM upload, Inara events and the Frontier sign-in, each against a fake server."""

from __future__ import annotations

import base64
import hashlib
import json
import time
from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from openelite import __version__
from openelite.config import Store
from openelite.sources import capi as capi_mod
from openelite.sources.capi import Capi, CapiError, parse_callback, pkce_pair
from openelite.sources.edsm_sync import EdsmUploader
from openelite.sources.inara import InaraBuilder, InaraSender
from tests.test_state import make_state


# ----------------------------------------------------------------------------- EDSM
def test_edsm_upload_shape_and_discard():
    st = make_state()
    seen = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append(req)
        form = parse_qs(req.content.decode())
        events = json.loads(form["message"][0])
        return httpx.Response(200, json={"msgnum": 100, "msg": "OK", "events": [{"msgnum": 100, "msg": "OK"} for _ in events]})

    up = EdsmUploader(credentials=lambda: ("Test Pilot", "key123"), transport=httpx.MockTransport(handler))
    assert "Music" in up.discard_list()  # vendored fallback list
    up.on_event({"timestamp": "2026-12-17T12:00:00Z", "event": "Music", "MusicTrack": "NoTrack"}, st)
    up.on_event({"timestamp": "2026-12-17T12:00:01Z", "event": "FSDJump", "StarSystem": "Testland", "StarPos": [1.0, 2.0, 3.0], "JumpDist": 10.0}, st)
    up.on_event({"timestamp": "2026-12-17T12:00:02Z", "event": "Scan", "BodyName": "Testland A"}, st)
    assert up.pending() == 2
    up.flush()
    assert len(seen) == 1
    form = parse_qs(seen[0].content.decode())
    assert form["commanderName"] == ["Test Pilot"] and form["apiKey"] == ["key123"]
    assert form["fromSoftware"] == ["OpenEliteDangerous"] and form["fromSoftwareVersion"] == [__version__]
    assert form["fromGameVersion"][0].startswith("4.")
    events = json.loads(form["message"][0])
    assert [e["event"] for e in events] == ["FSDJump", "Scan"]
    assert events[0]["_systemName"] == "Testland" and events[0]["_stationName"] == "Test Port" and events[0]["_shipId"] == 3
    assert events[0]["_systemCoordinates"] == list(st.location.star_pos)
    assert seen[0].headers["user-agent"].startswith("EDCD-OpenEliteDangerous-")
    s = up.status()
    assert s["sent"] == 2 and s["pending"] == 0 and s["history"][0]["label"] == "FSDJump, Scan"


def test_edsm_bad_key_blocks_and_server_error_retries():
    st = make_state()
    answers = iter([
        httpx.Response(200, json={"msgnum": 202, "msg": "Invalid API key"}),
    ])
    up = EdsmUploader(credentials=lambda: ("Test Pilot", "bad"), transport=httpx.MockTransport(lambda r: next(answers)))
    up.on_event({"timestamp": "t", "event": "FSDJump", "StarSystem": "X"}, st)
    up.flush()
    assert up.status()["blocked"].startswith("EDSM: Invalid API key")
    up.on_event({"timestamp": "t", "event": "FSDJump", "StarSystem": "Y"}, st)
    up.flush()  # blocked: nothing posted, nothing lost
    assert up.pending() == 1
    up.unblock()

    down = EdsmUploader(credentials=lambda: ("Test Pilot", "key"), transport=httpx.MockTransport(lambda r: httpx.Response(503)))
    down.on_event({"timestamp": "t", "event": "FSDJump", "StarSystem": "X"}, st)
    down.flush()
    s = down.status()
    assert s["failed"] == 1 and s["pending"] == 1 and s["next_try_in"] > 0 and "503" in s["last_error"]

    missing = EdsmUploader(credentials=lambda: ("", ""), transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    missing.on_event({"timestamp": "t", "event": "FSDJump", "StarSystem": "X"}, st)
    missing.flush()
    assert "commander name and API key" in missing.status()["blocked"] and missing.pending() == 1


def test_edsm_test_call():
    def handler(req: httpx.Request) -> httpx.Response:
        q = parse_qs(urlparse(str(req.url)).query)
        if q["apiKey"] == ["good"]:
            return httpx.Response(200, json={"msgnum": 100, "msg": "OK", "ranks": {"Combat": 5}, "ranksVerbose": {"Combat": "Competent"}})
        return httpx.Response(200, json={"msgnum": 203, "msg": "Commander name/API Key not found"})

    up = EdsmUploader(credentials=lambda: ("", ""), transport=httpx.MockTransport(handler))
    ok = up.test("Test Pilot", "good")
    assert ok["ok"] and ok["ranks"] == {"Combat": "Competent"} and ok["url"].endswith("/cmdr/Test+Pilot")
    assert up.test("Test Pilot", "bad") == {"ok": False, "error": "EDSM 203: Commander name/API Key not found"}


# ----------------------------------------------------------------------------- Inara
def test_inara_builder_startup_and_travel():
    st = make_state()
    b = InaraBuilder()
    out = b.on_event({"timestamp": "2026-12-17T12:00:00Z", "event": "FSDJump", "StarSystem": "Elsewhere", "StarPos": [1, 2, 3], "JumpDist": 12.5,
                      "Factions": [{"Name": "Far Co", "MyReputation": 50.0}]}, st)
    names = [e.name for e in out]
    # The first live event carries the commander's standing state before the jump itself.
    assert names[:3] == ["setCommanderReputationMajorFaction", "setCommanderRankEngineer", "setCommanderRankPilot"]
    assert "setCommanderShip" in names and "setCommanderShipLoadout" in names
    jump = next(e for e in out if e.name == "addCommanderTravelFSDJump")
    assert jump.data == {"starsystemName": "Elsewhere", "starsystemCoords": [1, 2, 3], "jumpDistance": 12.5, "shipType": "mandalay", "shipGameID": 3}
    rep = next(e for e in out if e.name == "setCommanderReputationMinorFaction")
    assert rep.data == [{"minorfactionName": "Far Co", "minorfactionReputation": 0.5}]
    assert names[-2:] == ["setCommanderInventoryCargo", "setCommanderInventoryMaterials"]
    pilot = next(e for e in out if e.name == "setCommanderRankPilot")
    assert {"rankName": "federation", "rankValue": st.ranks["Federation"], "rankProgress": st.progress.get("Federation", 0) / 100} in pilot.data
    lo = next(e for e in out if e.name == "setCommanderShipLoadout")
    assert lo.data["shipGameID"] == 3 and {m["slotName"] for m in lo.data["shipLoadout"]} == {m.slot for m in st.ships[3].modules}
    # Nothing changed: a second event sends no inventories again.
    again = b.on_event({"timestamp": "t", "event": "Music", "MusicTrack": "NoTrack"}, st)
    assert again == []


def test_inara_builder_docking_missions_and_suppression():
    st = make_state()
    b = InaraBuilder()
    b.on_event({"timestamp": "t", "event": "Music"}, st)  # startup done
    dock = b.on_event({"timestamp": "t", "event": "Docked", "StarSystem": "Testland", "StationName": "Test Port", "MarketID": 123}, st)
    assert [e.name for e in dock] == ["addCommanderTravelDock"]
    assert dock[0].data == {"starsystemName": "Testland", "stationName": "Test Port", "shipType": "mandalay", "shipGameID": 3, "marketID": 123}
    # A Location while docked is followed by a Docked the game writes for the same stop: not a new arrival.
    b.on_event({"timestamp": "t", "event": "Location", "StarSystem": "Testland", "StarPos": [0, 0, 0], "Docked": True, "StationName": "Test Port", "MarketID": 123, "BodyType": "Station"}, st)
    assert b.on_event({"timestamp": "t", "event": "Docked", "StarSystem": "Testland", "StationName": "Test Port", "MarketID": 123}, st) == []
    taxi = b.on_event({"timestamp": "t", "event": "Docked", "StarSystem": "Testland", "StationName": "Test Port", "Taxi": True}, st)
    assert taxi[0].data == {"starsystemName": "Testland", "stationName": "Test Port", "isTaxiShuttle": True}
    m = b.on_event({"timestamp": "t", "event": "MissionAccepted", "Name": "Mission_Courier", "MissionID": 7, "Influence": "+", "Reputation": "+", "Faction": "Test Reds",
                    "DestinationSystem": "Far", "DestinationStation": "Far Port", "Expiry": "2026-12-18T00:00:00Z"}, st)
    assert m[0].name == "addCommanderMission" and m[0].data["starsystemNameTarget"] == "Far" and m[0].data["starsystemNameOrigin"] == "Testland"
    done = b.on_event({"timestamp": "t", "event": "MissionCompleted", "MissionID": 7, "Reward": 100000, "PermitsAwarded": ["Sol"],
                       "FactionEffects": [{"Faction": "Test Reds", "Influence": [{"Influence": "++"}], "Reputation": "+"}]}, st)
    assert [e.name for e in done] == ["addCommanderPermit", "setCommanderMissionCompleted"]
    assert done[1].data == {"missionGameID": 7, "rewardCredits": 100000, "rewardPermits": [{"starsystemName": "Sol"}], "minorfactionEffects": [{"minorfactionName": "Test Reds", "influenceGain": "++", "reputationGain": "+"}]}
    died = b.on_event({"timestamp": "t", "event": "Died", "KillerName": "Cmdr X", "KillerShip": "anaconda"}, st)
    assert died[0].data == {"starsystemName": "Testland", "opponentName": "Cmdr X"}
    assert b.on_event({"timestamp": "t", "event": "Died"}, st) == []  # no opponent: not sent


def test_inara_sender_header_and_statuses():
    seen = []

    def handler(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        seen.append(body)
        if body["events"][0]["eventName"] == "getCommanderProfile":
            return httpx.Response(200, json={"header": {"eventStatus": 200}, "events": [{"eventStatus": 200, "eventData": {"userName": "Test Pilot", "inaraURL": "https://inara.cz/elite/cmdr/1/", "commanderRanksPilot": []}}]})
        statuses = [{"eventStatus": 200}, {"eventStatus": 204, "eventStatusText": "Nothing changed"}, {"eventStatus": 400, "eventStatusText": "Unknown ship"}]
        return httpx.Response(200, json={"header": {"eventStatus": 200}, "events": statuses[: len(body["events"])]})

    snd = InaraSender(credentials=lambda: ("Test Pilot", "k", "F123"), transport=httpx.MockTransport(handler))
    st = make_state()
    events = InaraBuilder().on_event({"timestamp": "t", "event": "Music"}, st)[:3]
    snd.submit(events)
    snd.flush()
    hdr = seen[0]["header"]
    assert hdr == {"appName": "OpenEliteDangerous", "appVersion": __version__, "isBeingDeveloped": True, "APIkey": "k", "commanderName": "Test Pilot", "commanderFrontierID": "F123"}
    assert {"eventName", "eventTimestamp", "eventData"} == set(seen[0]["events"][0])
    s = snd.status()
    assert s["sent"] == 2 and s["rejected"] == 1 and s["history"][0]["notes"][-1].startswith(f"{events[2].name}: 400 Unknown ship")
    ok = snd.test("Test Pilot", "k", "F123")
    assert ok["ok"] and ok["url"] == "https://inara.cz/elite/cmdr/1/"

    bad = InaraSender(credentials=lambda: ("Test Pilot", "k", "F123"), transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"header": {"eventStatus": 400, "eventStatusText": "Invalid API key"}})))
    bad.submit(events)
    bad.flush()
    assert bad.status()["blocked"].startswith("Inara: Invalid API key")


# ----------------------------------------------------------------------------- cAPI
def test_pkce_and_callback_parsing():
    verifier, challenge = pkce_pair()
    assert len(verifier) == 43 and "=" not in verifier
    assert challenge == base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    assert parse_callback("https://aes256afro.github.io/OpenEliteDangerous/auth/?code=abc&state=xyz") == ("abc", "xyz")
    assert parse_callback("http://127.0.0.1:51834/api/capi/callback?state=s1&code=c1") == ("c1", "s1")
    with pytest.raises(CapiError):
        parse_callback("https://example.com/?nothing=1")


def _capi(tmp_path, handler) -> tuple[Capi, Store]:
    store = Store(tmp_path)
    store.settings.capi.client_id = "client-uuid"
    store.save()
    return Capi(store, transport=httpx.MockTransport(handler)), store


def test_capi_login_roundtrip_and_fid_check(tmp_path):
    seen = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append(req)
        if req.url.path == "/token":
            form = parse_qs(req.content.decode())
            assert form["grant_type"] == ["authorization_code"] and form["client_id"] == ["client-uuid"]
            assert form["redirect_uri"] == ["https://aes256afro.github.io/OpenEliteDangerous/auth/"]
            assert form["code"] == ["the-code"] and form["code_verifier"][0]
            return httpx.Response(200, json={"access_token": "acc", "refresh_token": "ref", "token_type": "Bearer", "expires_in": 14400})
        if req.url.path == "/decode":
            return httpx.Response(200, json={"usr": {"customer_id": "44396"}})
        return httpx.Response(404)

    c, store = _capi(tmp_path, handler)
    url = c.login_url()
    q = parse_qs(urlparse(url).query)
    assert url.startswith("https://auth.frontierstore.net/auth?")
    assert q["scope"] == ["auth capi"] and q["code_challenge_method"] == ["S256"] and q["client_id"] == ["client-uuid"]
    assert q["audience"] == ["frontier,steam,epic"] and q["response_type"] == ["code"]
    state = q["state"][0]
    assert c.login_pending
    # A wrong account is refused and nothing is stored.
    with pytest.raises(CapiError, match="not the one in this journal"):
        c.finish_login("the-code", state, fid="F99999")
    assert not c.connected
    # The state was used up; a fresh login is needed.
    with pytest.raises(CapiError, match="Press Connect again"):
        c.finish_login("the-code", state, fid="F44396")
    state = parse_qs(urlparse(c.login_url()).query)["state"][0]
    out = c.finish_login("the-code", state, fid="F44396")
    assert out == {"ok": True, "customer_id": "44396"}
    assert store.secrets.capi_refresh_token == "ref" and store.secrets.capi_customer_id == "44396"
    assert Store(tmp_path).secrets.capi_access_token == "acc"  # persisted
    st = c.status("F44396")
    assert st["connected"] and st["fid_match"] is True and st["customer_id"] == "F44396" and st["token_expires_in"] > 14000
    assert all(r.headers["user-agent"].startswith("EDCD-OpenEliteDangerous-") for r in seen)


def test_capi_refresh_pull_and_rate_gap(tmp_path):
    calls = []

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        if req.url.path == "/token":
            form = parse_qs(req.content.decode())
            assert form["grant_type"] == ["refresh_token"] and form["refresh_token"] == ["old-ref"]
            return httpx.Response(200, json={"access_token": "new-acc", "refresh_token": "new-ref", "expires_in": 14400})
        assert req.headers["authorization"] == "Bearer new-acc"
        if req.url.path == "/profile":
            return httpx.Response(200, json={"commander": {"name": "Test Pilot", "credits": 123, "debt": 0, "docked": True, "rank": {"combat": 3}},
                                             "lastSystem": {"name": "Testland"}, "lastStarport": {"name": "Test Port"},
                                             "ship": {"id": 3, "name": "Mandalay", "shipName": "Wander"}, "ships": {"3": {}, "4": {}}})
        if req.url.path == "/market":
            return httpx.Response(200, json={"commodities": [{"name": "Gold"}, {"name": "Silver"}]})
        if req.url.path == "/shipyard":
            return httpx.Response(200, json={"ships": {"shipyard_list": {"a": {}, "b": {}}, "unavailable_list": [{}]}, "modules": {"1": {}}})
        return httpx.Response(500)

    c, store = _capi(tmp_path, handler)
    store.secrets.capi_refresh_token = "old-ref"
    store.secrets.capi_access_token = "stale"
    store.secrets.capi_token_expires = time.time() + 10  # inside the refresh margin
    store.secrets.capi_customer_id = "44396"
    store.save()
    out = c.pull(fid="F44396", docked_station="Test Port")
    assert calls == ["/token", "/profile", "/market", "/shipyard"]
    assert out["commander"] == "Test Pilot" and out["credits"] == 123 and out["ships"] == 2 and out["ship_name"] == "Wander"
    assert out["market_items"] == 2 and out["shipyard_ships"] == 3 and out["outfitting_modules"] == 1
    assert out["fid_match"] is True and out["station_match"] is True
    assert (tmp_path / "capi" / "profile.json").exists() and (tmp_path / "capi" / "market.json").exists()
    assert store.secrets.capi_access_token == "new-acc" and store.secrets.capi_refresh_token == "new-ref"
    with pytest.raises(CapiError, match="one query set a minute"):
        c.pull(fid="F44396")
    # Docked somewhere else than the cAPI thinks: market and shipyard are skipped.
    c.last_pull_at = 0
    calls.clear()
    out = c.pull(fid="F44396", docked_station="Other Port")
    assert calls == ["/profile"] and out["station_match"] is False and out["market_items"] == 0


def test_capi_revoked_login_clears_tokens(tmp_path):
    c, store = _capi(tmp_path, lambda r: httpx.Response(401, json={"error": "invalid_grant"}))
    store.secrets.capi_refresh_token = "ref"
    store.save()
    with pytest.raises(CapiError, match="no longer accepts"):
        c.ensure_token()
    assert not c.connected and Store(tmp_path).secrets.capi_refresh_token == ""
    assert capi_mod.MIN_GAP == 60.0
