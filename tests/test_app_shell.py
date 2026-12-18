"""The update check, the offline bubble refresh, and the endpoints the desktop launcher uses
(health, quit in browser mode, focus for a second launch)."""

from __future__ import annotations

import gzip
import json

import httpx
from fastapi.testclient import TestClient

from openelite.app.runtime import Runtime
from openelite.app.server import create_app
from openelite.config import Store
from openelite.galaxy.bubble import compact
from openelite.sources.http import USER_AGENT, Cache
from openelite.sources.updates import latest, parse

HEADERS = {"host": "127.0.0.1:51834"}


def _mock(cache: Cache, handler) -> None:
    cache._client = httpx.Client(transport=httpx.MockTransport(handler), headers={"User-Agent": USER_AGENT}, follow_redirects=True)


def test_update_check_compares_versions(tmp_path):
    assert parse("v0.10.2") == (0, 10, 2) and parse("bubble-data") is None
    cache = Cache(tmp_path / "http")
    _mock(cache, lambda req: httpx.Response(200, json={"tag_name": "v0.2.0", "html_url": "https://github.com/x/releases/tag/v0.2.0", "published_at": "2026-12-20T00:00:00Z"}))
    got = latest(cache, "0.1.0")
    assert got["newer"] and got["latest"] == "0.2.0" and got["url"].endswith("v0.2.0")
    assert latest(cache, "0.2.0")["newer"] is False
    assert latest(cache, "0.3.0")["newer"] is False


def test_bubble_refresh_keeps_only_a_sound_file(tmp_path):
    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    good = gzip.compress(json.dumps(compact({"name": f"S{i}", "coords": {"x": i, "y": 0, "z": 0}} for i in range(1200))).encode())
    answers = {"body": gzip.compress(b'{"count": 0, "name": []}')}
    _mock(rt.http, lambda req: httpx.Response(200, content=answers["body"]))
    rt.refresh_bubble()
    assert rt.bubble_status["state"] == "error" and not rt.bubble_path.exists()
    def missing(req):
        return httpx.Response(404)

    _mock(rt.http, missing)
    rt.refresh_bubble()
    assert rt.bubble_status["error"] == "GitHub answered 404"
    _mock(rt.http, lambda req: httpx.Response(200, content=answers["body"]))
    answers["body"] = good
    rt.refresh_bubble()
    assert rt.bubble_status["state"] == "done" and rt.bubble.info()["systems"] == 1200


def test_launcher_endpoints(tmp_path):
    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    client = TestClient(create_app(rt))
    h = client.get("/api/health", headers=HEADERS).json()
    assert h["ok"] and h["app"] == "openelite" and h["shell"] == "server"
    # Quit only stops the browser mode; a window closes itself.
    assert client.post("/api/app/quit", headers=HEADERS).status_code == 409
    rt.shell = {"mode": "browser", "reason": "The Microsoft Edge WebView2 runtime is not installed, so the window would stay blank."}
    info = client.get("/api/app", headers=HEADERS).json()
    assert info["shell"]["mode"] == "browser" and "WebView2" in info["shell"]["reason"]
    assert client.post("/api/app/quit", headers=HEADERS).json() == {"ok": True} and rt.quit_event.is_set()
    # A second launch asks the running copy to come forward.
    assert client.post("/api/app/focus", headers=HEADERS).json()["ok"] is False
    called = []
    rt.focus = lambda: called.append(1)
    assert client.post("/api/app/focus", headers=HEADERS).json()["ok"] and called == [1]
    # A page on another site cannot stop the app.
    assert client.post("/api/app/quit", headers={**HEADERS, "origin": "https://example.com"}).status_code == 403
