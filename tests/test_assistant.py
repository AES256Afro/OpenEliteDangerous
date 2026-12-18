"""The optional assistant: the summary it sends (and what it never sends), the message it builds, and the
Claude and OpenAI-compatible calls with the network faked."""

from __future__ import annotations

from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from openelite.advisor import assistant
from openelite.app.runtime import Runtime
from openelite.app.server import create_app
from openelite.config import Store
from openelite.kb.loader import outfitting_names
from tests.test_state import make_state

HEADERS = {"host": "127.0.0.1:51834"}


def test_context_sections_leave_out_who_the_player_is():
    st = make_state()
    st.apply({"timestamp": "2026-12-17T11:00:00Z", "event": "ReceiveText", "From": "Friend Name", "Message": "hello there", "Channel": "friend"})
    sections = assistant.context(st, outfitting_names(), [{"name": "Arsenic", "have": 0, "count": 5, "short": 5, "grade": 2, "type": "Raw"}],
                                 [{"title": "Engineer", "lines": ["Farseer is 12 ly away"]}])
    assert [s["key"] for s in sections] == [s["key"] for s in assistant.SECTIONS]
    text = "\n".join(s["text"] for s in sections)
    assert "Test Pilot" not in text and "F0000001" not in text and "Friend Name" not in text and "hello there" not in text
    st.current_ship.name, st.current_ship.ident = "Pilot's Pride", "PP-01"
    hull = assistant._ship_line(st.current_ship)
    cards = [{"title": "Fly", "lines": [f'{hull} "Pilot\'s Pride" is ready.', "No docking computer on Pilot's Pride (PP-01).",
                                        "Test Pilot, F0000001 here."]}]
    named = {s["key"]: s["text"] for s in assistant.context(st, outfitting_names(), None, cards)}
    assert all("Pilot's Pride" not in t and "PP-01" not in t and "Test Pilot" not in t and "F0000001" not in t for t in named.values())
    assert f"- Fly: {hull} is ready. No docking computer on {hull} ({hull}). the commander,  here." == named["tonight"].splitlines()[1]
    by = {s["key"]: s["text"] for s in sections}
    assert by["ship"].startswith("Ship: ") and "FrameShiftDrive" in by["ship"]
    assert "Arsenic: 0 / 5" in by["materials"] and "Engineer: Farseer is 12 ly away" in by["tonight"]
    msg = assistant.message(sections, ["ship", "tonight"], "  Where should I engineer?  ")
    assert msg.startswith("What the app knows right now:") and msg.endswith("Question: Where should I engineer?")
    assert by["ship"] in msg and by["location"] not in msg
    assert assistant.message(sections, [], "Hi").startswith("The player chose to send no state")


def test_history_is_trimmed_to_whole_turns():
    hist = [{"user": f"u{i}", "assistant": f"a{i}"} for i in range(10)] + [{"user": "half"}]
    msgs = assistant._messages(hist, "now")
    assert len(msgs) == 2 * assistant.HISTORY_TURNS + 1 and msgs[0]["content"] == "u4" and msgs[-1] == {"role": "user", "content": "now"}


class _FakeClaude:
    calls: list[dict] = []
    reply = None

    def __init__(self, api_key=None, timeout=None):
        self.api_key = api_key
        outer = self

        class Msgs:
            def create(self, **kw):
                outer.calls.append({"beta": False, **kw})
                return _FakeClaude.reply

        class BetaMsgs:
            def create(self, **kw):
                outer.calls.append({"beta": True, **kw})
                return _FakeClaude.reply

        self.messages = Msgs()
        self.beta = SimpleNamespace(messages=BetaMsgs())


def _reply(text="Go to Farseer.", stop="end_turn", category=None):
    return SimpleNamespace(
        content=[SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)],
        stop_reason=stop, stop_details=SimpleNamespace(category=category) if stop == "refusal" else None,
        model="claude-opus-5-5", usage=SimpleNamespace(input_tokens=1200, output_tokens=80, cache_read_input_tokens=0),
    )


def test_claude_call(monkeypatch):
    import anthropic

    monkeypatch.setattr(anthropic, "Anthropic", _FakeClaude)
    _FakeClaude.calls = []
    _FakeClaude.reply = _reply()
    out = assistant.ask("anthropic", "", "", "sk-test", "Question: x", [])
    assert out["answer"] == "Go to Farseer." and out["model"] == "claude-opus-5-5" and out["usage"]["input"] == 1200
    call = _FakeClaude.calls[0]
    # The default model, with the server-side refusal fallback and an explicit effort.
    assert call["beta"] and call["model"] == "claude-opus-5-5" and call["fallbacks"] == "default"
    assert call["betas"] == ["server-side-fallback-2026-07-01"] and call["output_config"] == {"effort": "medium"}
    assert call["system"] == assistant.SYSTEM and call["messages"] == [{"role": "user", "content": "Question: x"}]
    # An older model named by hand gets neither.
    assistant.ask("anthropic", "claude-haiku-4-5", "", "sk-test", "Question: y", [])
    old = _FakeClaude.calls[1]
    assert not old["beta"] and "fallbacks" not in old and "output_config" not in old
    _FakeClaude.reply = _reply(stop="refusal", category="cyber")
    with pytest.raises(assistant.AssistantError, match="declined to answer \\(cyber\\)"):
        assistant.ask("anthropic", "", "", "sk-test", "Question: z", [])


def test_openai_compatible_call(monkeypatch):
    seen = {}

    def fake_post(url, json=None, headers=None, timeout=None):
        seen.update(url=url, body=json, headers=headers)
        if json["model"] == "missing":
            return httpx.Response(404, json={"error": {"message": "model not found"}})
        return httpx.Response(200, json={"model": "llama3.1:8b", "choices": [{"message": {"content": " Mine painite. "}, "finish_reason": "stop"}],
                                         "usage": {"prompt_tokens": 900, "completion_tokens": 20}})

    monkeypatch.setattr(httpx, "post", fake_post)
    out = assistant.ask("local", "llama3.1:8b", "http://127.0.0.1:11434/v1/", "", "Question: money?", [{"user": "u", "assistant": "a"}])
    assert out["answer"] == "Mine painite." and out["usage"] == {"input": 900, "output": 20, "cached": 0}
    assert seen["url"] == "http://127.0.0.1:11434/v1/chat/completions" and seen["headers"] == {}
    assert [m["role"] for m in seen["body"]["messages"]] == ["system", "user", "assistant", "user"]
    assistant.ask("gemini", "gemini-x", "", "key", "Question: q", [])
    assert seen["url"].startswith("https://generativelanguage.googleapis.com/v1beta/openai/") and seen["headers"] == {"Authorization": "Bearer key"}
    with pytest.raises(assistant.AssistantError, match="404: model not found"):
        assistant.ask("openai", "missing", "", "key", "Question: q", [])
    def refused(url, json=None, headers=None, timeout=None):
        raise httpx.ConnectError("refused")

    monkeypatch.setattr(httpx, "post", refused)
    with pytest.raises(assistant.AssistantError, match="Start Ollama"):
        assistant.ask("local", "m", "http://localhost:1234/v1", "", "Question: q", [])
    with pytest.raises(assistant.AssistantError, match="Name a model"):
        assistant.ask("openai", "", "", "key", "Question: q", [])


def test_endpoints(tmp_path, monkeypatch):
    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    client = TestClient(create_app(rt))
    view = client.get("/api/assistant", headers=HEADERS).json()
    assert view["provider"] == "none" and not view["ready"] and len(view["sections"]) == len(assistant.SECTIONS)
    r = client.post("/api/assistant/ask", json={"question": "hello"}, headers=HEADERS)
    assert r.status_code == 502 and "assistant is off" in r.json()["detail"]
    assert client.post("/api/assistant/ask", json={"question": "  "}, headers=HEADERS).status_code == 400
    rt.store.settings.ai.provider = "local"
    rt.store.settings.ai.model = "m"
    rt.store.settings.ai.sections = ["missions"]
    monkeypatch.setattr(httpx, "post", lambda url, json=None, headers=None, timeout=None: httpx.Response(200, json={"choices": [{"message": {"content": "ok"}}]}))
    got = client.post("/api/assistant/ask", json={"question": "What now?"}, headers=HEADERS).json()
    assert got["answer"] == "ok" and got["user"].endswith("Question: What now?") and "No active missions." in got["user"] and "Ship:" not in got["user"]
