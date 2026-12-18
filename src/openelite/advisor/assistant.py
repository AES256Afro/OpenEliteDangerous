"""The optional assistant: the text the app tells a language model about the commander, and the call itself.

Only the app's own summaries are sent (docs/LEGAL.md: Frontier's EULA bars feeding the game to AI tools):
never journal files, screenshots, the commander name or FID, ship names or IDs, friends or chat. The player picks which sections go,
and the Ask page shows the exact text before and after it is sent.

Claude goes through the official `anthropic` SDK. OpenAI, Gemini and local servers (Ollama, LM Studio) share
the OpenAI chat-completions API, which Gemini also serves at its OpenAI-compatible address.
"""

from __future__ import annotations

import re
import time
from typing import Any

import httpx

from openelite.journal.state import CommanderState, Ship
from openelite.kb.names import rank_name, ship_name

SECTIONS = [
    {"key": "ship", "label": "Current ship and loadout"},
    {"key": "location", "label": "Location, fuel, cargo and legal state"},
    {"key": "missions", "label": "Active missions"},
    {"key": "progress", "label": "Credits, ranks, engineers and Powerplay"},
    {"key": "fleet", "label": "Other ships, where they are and their fits"},
    {"key": "materials", "label": "Materials the engineering wishlist is short of"},
    {"key": "tonight", "label": "The Tonight suggestions"},
]

SYSTEM = (
    "You help an Elite Dangerous player decide what to do and how to do it. The game is version 4.5 "
    "(Odyssey, Colonisation, Powerplay 2.0). Each question comes with a summary of the player's state that "
    "the desktop app OpenEliteDangerous wrote from the game's journal. Answer from that summary and your "
    "knowledge of the game. When the summary lacks what an answer needs, say what is missing and where in the "
    "game to find it. Say so when you are not sure something still holds in the current game version. The "
    "player reads answers between jumps: keep them short and practical, in plain text; short dash lists are "
    "fine, Markdown headings and bold are not.\n\n"
    "The summary lists the fit of every ship the app has seen the player fly, stored ships included, and names "
    "the ships whose fit it has not seen. The app itself can do much of what an answer may suggest, so point to "
    "its pages before other websites: Trade (trade routes and loops from Spansh), Find a station (stations "
    "selling a commodity, module or ship, material traders, technology brokers, interstellar factors, "
    "shipyards), Route (neutron and jump routes), Engineering (wishlist, finishing a ship, technology brokers, "
    "Powerplay modules and the weekly cycle), Engineers (unlock steps), Materials, Ships (the fleet), Mining "
    "(hotspot rings and sell prices), Exobiology, Exploration, Colonisation, Community goals, Sights, Activities "
    "(guides), This system (factions, conflicts, what pays there), Missions, Loadouts (builder and fits) and Map."
)

DEFAULT_MODEL = {"anthropic": "claude-opus-5-5"}
OPENAI_BASES = {"openai": "https://api.openai.com/v1", "gemini": "https://generativelanguage.googleapis.com/v1beta/openai"}
# Models that take an effort setting and the server-side refusal fallback.
CURRENT_CLAUDE = ("claude-opus-5", "claude-sonnet-5", "claude-fable-5", "claude-haiku-5")
FALLBACK_CLAUDE = ("claude-opus-5", "claude-sonnet-5-5", "claude-fable-5-1", "claude-fable-5-2")
COSMETIC = ("paintjob", "decal", "nameplate", "bobble", "voicepack", "shipkit", "weaponcustomisation", "enginecustomisation",
            "string_lights", "shipname", "shipid", "cockpit", "hologram", "cargobaydoor")
SKIP_SLOTS = ("decal", "nameplate", "paint", "bobble", "voice", "shipkit", "colour", "hologram", "cargohatch", "shipname", "shipid")
HISTORY_TURNS = 6


class AssistantError(Exception):
    pass


def _ship_line(ship: Ship) -> str:
    # The hull only: a ship's own name can carry the commander's.
    return ship_name(ship.ship_type, ship.ship_type_localised)


def _fit(ship: Ship, names: dict[str, str], indent: str = "") -> list[str]:
    lines = []
    for m in ship.modules:
        item = m.item.lower()
        if any(c in item for c in COSMETIC) or any(c in m.slot.lower() for c in SKIP_SLOTS):
            continue
        text = f"{indent}- {m.slot}: {names.get(item, m.item)}"
        e = m.engineering
        if e and e.blueprint_name:
            text += f", engineered {e.blueprint_name.replace('_', ' ')} grade {e.level}"
            if e.experimental_effect_localised or e.experimental_effect:
                text += f" with {e.experimental_effect_localised or e.experimental_effect}"
        if not m.on:
            text += " (off)"
        lines.append(text)
    return lines


def _ship(state: CommanderState, names: dict[str, str]) -> str:
    ship = state.current_ship
    if not ship:
        return "No ship in the journal yet."
    lines = [
        f"Ship: {_ship_line(ship)}. Jump range {ship.max_jump_range:.1f} ly, cargo {ship.cargo_capacity} t, "
        f"hull {round(ship.hull_health * 100)}%, rebuy {ship.rebuy:,} Cr."
    ]
    return "\n".join(lines + _fit(ship, names))


def _location(state: CommanderState) -> str:
    loc = state.location
    where = loc.system or "unknown system"
    if loc.station:
        where += f", {'docked at' if loc.docked else 'near'} {loc.station}" + (f" ({loc.station_type})" if loc.station_type else "")
    elif loc.body:
        where += f", {'landed on' if loc.landed else 'near'} {loc.body}"
    doing = [w for w, on in (("on foot", loc.on_foot), ("in the SRV", loc.in_srv), ("in supercruise", loc.in_supercruise)) if on]
    lines = [f"Location: {where}" + (f" ({', '.join(doing)})" if doing else "") + "."]
    facts = [f"{k} {v}" for k, v in (("allegiance", loc.allegiance), ("government", loc.government), ("security", loc.security),
                                     ("economy", loc.economy), ("controlling faction", loc.controlling_faction),
                                     ("faction state", loc.controlling_faction_state), ("power", loc.controlling_power),
                                     ("Powerplay state", loc.powerplay_state)) if v]
    if facts:
        lines.append("System: " + ", ".join(facts) + ".")
    if state.fuel_capacity:
        lines.append(f"Fuel: {state.fuel_level:.1f} of {state.fuel_capacity:.0f} t.")
    if state.legal_state:
        lines.append(f"Legal state: {state.legal_state}.")
    if state.cargo:
        items = [f"{state.cargo_names.get(k, k)} {n}" + (f" ({state.cargo_stolen[k]} stolen)" if state.cargo_stolen.get(k) else "") for k, n in sorted(state.cargo.items())]
        lines.append("Cargo: " + ", ".join(items) + ".")
    else:
        lines.append("Cargo: empty.")
    cur = state.current_ship_id
    bounties = [b for b in state.bounties if b.get("ship_id") == cur]
    if bounties:
        lines.append("Bounties on this ship: " + ", ".join(f"{b['faction']} {int(b['amount']):,} Cr" for b in bounties) + ".")
    return "\n".join(lines)


def _missions(state: CommanderState) -> str:
    if not state.missions:
        return "No active missions."
    lines = ["Active missions:"]
    for m in sorted(state.missions.values(), key=lambda m: m.expiry or "~"):
        text = f"- {m.name_localised or m.name}"
        dest = ", ".join(x for x in (m.destination_system, m.destination_station or m.destination_settlement) if x)
        if dest:
            text += f", to {dest}"
        if m.commodity_localised or m.commodity:
            text += f", {m.count} {m.commodity_localised or m.commodity}"
        if m.kill_count:
            text += f", {m.kill_count} kills"
        if m.expiry:
            text += f", expires {m.expiry}"
        if m.reward:
            text += f", reward {m.reward:,} Cr"
        lines.append(text)
    return "\n".join(lines)


def _progress(state: CommanderState) -> str:
    lines = [f"Credits: {state.credits:,}."]
    ranks = [f"{k} {rank_name(k, v)}" + (f" ({state.progress[k]}%)" if k in state.progress else "") for k, v in state.ranks.items()]
    if ranks:
        lines.append("Ranks: " + ", ".join(ranks) + ".")
    unlocked = sorted((e for e in state.engineers.values() if e.progress == "Unlocked"), key=lambda e: e.engineer)
    if unlocked:
        offers = _engineer_offers()
        lines.append("Engineers unlocked (the player's access grade, then what each one modifies and its top grade):")
        for e in unlocked:
            # By id: the journal and the knowledge base quote nicknames differently (Tod 'The Blaster' McQuinn).
            offer = offers.get(e.engineer_id) or offers.get(e.engineer)
            lines.append(f"- {e.engineer}: access grade {e.rank}" + (f"; {offer}" if offer else ""))
    invited = sorted(e.engineer for e in state.engineers.values() if e.progress == "Invited")
    if invited:
        lines.append("Engineers that invited the player: " + ", ".join(invited) + ".")
    pp = state.powerplay
    if pp.power:
        lines.append(f"Powerplay: pledged to {pp.power}" + (f", rank {pp.rank}" if pp.rank else "") + ".")
    return "\n".join(lines)


def _fleet(state: CommanderState, names: dict[str, str]) -> str:
    others = sorted((s for sid, s in state.ships.items() if sid != state.current_ship_id), key=lambda s: s.ship_type)
    if not others:
        return "No other ships."
    here = state.location.station if state.location.docked else ""
    lines = ["Other ships:"]
    unknown = []
    for s in others:
        if s.in_transit:
            where = "in transit"
        elif here and s.stored_station == here:
            where = f"here at {here}, where the player is docked"
        else:
            where = ", ".join(x for x in (s.stored_system, s.stored_station) if x) or "location unknown"
        if not s.modules:
            unknown.append(f"{_ship_line(s)} ({where})")
            continue
        facts = [f"jump range {s.max_jump_range:.1f} ly" if s.max_jump_range else "", f"cargo {s.cargo_capacity} t",
                 f"rebuy {s.rebuy:,} Cr" if s.rebuy else ""]
        flown = f", fit as of {s.last_seen[:10]}" if s.last_seen else ""
        lines.append(f"- {_ship_line(s)}: {where}; " + ", ".join(f for f in facts if f) + f"{flown}:")
        lines += _fit(s, names, indent="  ")
    if unknown:
        # The journal records a fit only when the player flies the ship; Frontier's API gives the current ship's alone.
        lines.append("Ships whose fit the app has not seen (not flown since the oldest journal on this PC): " + "; ".join(unknown) + ".")
    return "\n".join(lines)


def _engineer_offers() -> dict[int | str, str]:
    """What each engineer modifies, keyed by journal id and by name."""
    from openelite.kb.loader import load

    kb = load("engineers")
    out: dict[int | str, str] = {}
    for e in kb.get("ship_engineers", []):
        out[e["id"]] = out[e["name"]] = ", ".join(f"{m} {g}" for m, g in (e.get("modules") or {}).items())
    for e in kb.get("odyssey_engineers", []):
        mods = [*(e.get("suit_mods") or []), *(e.get("weapon_mods") or [])]
        out[e["id"]] = out[e["name"]] = "on foot: " + ", ".join(str(m) for m in mods)
    return out


def _materials(shopping: list[dict[str, Any]] | None) -> str:
    short = [r for r in shopping or [] if r.get("short")]
    if not short:
        return "The engineering wishlist is short of nothing (or empty)."
    lines = ["Materials the engineering wishlist still needs (have / need):"]
    lines += [f"- {r['name']}: {r['have']} / {r['count']} (grade {r['grade']} {r['type'].lower()})" for r in short[:25]]
    return "\n".join(lines)


def _tonight(cards: list[dict[str, Any]] | None) -> str:
    if not cards:
        return "No Tonight suggestions."
    lines = ["The app's Tonight suggestions:"]
    for c in cards:
        body = " ".join(str(x).strip() for x in (c.get("lines") or [])[:4])
        lines.append(f"- {c.get('title', '')}" + (f": {body}" if body else ""))
    return "\n".join(lines)


def _scrub(text: str, state: CommanderState) -> str:
    # The Tonight and worth-doing cards name ships by their own names for the player's eyes; a ship's name or
    # ID can carry the commander's, so every section is cleaned here, whichever builder wrote the line.
    for ship in state.ships.values():
        hull = ship_name(ship.ship_type, ship.ship_type_localised)
        for word in {w.strip() for w in (ship.name, ship.ident)} - {"", hull}:
            text = re.sub(rf'\s*"{re.escape(word)}"', "", text)
            text = re.sub(rf"(?<!\w){re.escape(word)}(?!\w)", hull, text)
    for word, stand_in in ((state.commander, "the commander"), (state.fid, "")):
        if word.strip():
            text = re.sub(rf"(?<!\w){re.escape(word.strip())}(?!\w)", stand_in, text, flags=re.IGNORECASE)
    return text


def context(state: CommanderState, names: dict[str, str], shopping: list[dict[str, Any]] | None = None,
            cards: list[dict[str, Any]] | None = None) -> list[dict[str, Any]]:
    """Every section with its text. The caller decides which are sent."""
    text = {
        "ship": _ship(state, names), "location": _location(state), "missions": _missions(state), "progress": _progress(state),
        "fleet": _fleet(state, names), "materials": _materials(shopping), "tonight": _tonight(cards),
    }
    return [{**s, "text": _scrub(text[s["key"]], state)} for s in SECTIONS]


def message(sections: list[dict[str, Any]], chosen: list[str], question: str) -> str:
    """The user turn that goes to the model: the chosen sections, then the question."""
    parts = [s["text"] for s in sections if s["key"] in chosen]
    head = "What the app knows right now:\n\n" + "\n\n".join(parts) if parts else "The player chose to send no state with this question."
    return f"{head}\n\nQuestion: {question.strip()}"


def _messages(history: list[dict[str, str]], user: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    whole = [t for t in history if t.get("user") and t.get("assistant")]
    for turn in whole[-HISTORY_TURNS:]:
        out += [{"role": "user", "content": turn["user"]}, {"role": "assistant", "content": turn["assistant"]}]
    out.append({"role": "user", "content": user})
    return out


def _ask_claude(model: str, key: str, messages: list[dict[str, str]]) -> dict[str, Any]:
    import anthropic

    try:
        # With no key the SDK falls back to ANTHROPIC_API_KEY or an `ant auth login` sign-in on this PC.
        client = anthropic.Anthropic(api_key=key or None, timeout=180.0)
        kwargs: dict[str, Any] = {
            "model": model, "max_tokens": 16000, "system": SYSTEM, "messages": messages,
            # A conversation replays its earlier turns unchanged, so they come from the cache.
            "cache_control": {"type": "ephemeral"},
        }
        if model.startswith(CURRENT_CLAUDE):
            kwargs["output_config"] = {"effort": "medium"}
        if model.startswith(FALLBACK_CLAUDE):
            resp = client.beta.messages.create(betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
        else:
            resp = client.messages.create(**kwargs)
    except anthropic.AuthenticationError as e:
        raise AssistantError("Anthropic refused the key. Check it in Settings > Assistant.") from e
    except anthropic.PermissionDeniedError as e:
        raise AssistantError(f"This key may not use {model}.") from e
    except anthropic.NotFoundError as e:
        raise AssistantError(f"Anthropic has no model called {model}. Clear the Model field to use {DEFAULT_MODEL['anthropic']}.") from e
    except anthropic.RateLimitError as e:
        raise AssistantError("Anthropic is rate limiting this key; try again in a minute.") from e
    except anthropic.BadRequestError as e:
        raise AssistantError(f"Anthropic did not accept the request: {e.message}") from e
    except anthropic.APIStatusError as e:
        raise AssistantError(f"Anthropic answered {e.status_code}: {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise AssistantError("Could not reach Anthropic. Check the connection.") from e
    except anthropic.AnthropicError as e:
        raise AssistantError(f"No Anthropic credentials: paste a key in Settings > Assistant ({e}).") from e
    if resp.stop_reason == "refusal":
        cat = getattr(resp.stop_details, "category", None) if resp.stop_details else None
        raise AssistantError("The model declined to answer" + (f" ({cat})." if cat else "."))
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    u = resp.usage
    return {"answer": text, "model": resp.model, "truncated": resp.stop_reason == "max_tokens",
            # input_tokens leaves out what was written to or read from the cache, so the total is summed here.
            "usage": {"input": u.input_tokens + (getattr(u, "cache_creation_input_tokens", 0) or 0) + (getattr(u, "cache_read_input_tokens", 0) or 0),
                      "output": u.output_tokens, "cached": getattr(u, "cache_read_input_tokens", 0) or 0}}


def _ask_openai(provider: str, base: str, model: str, key: str, messages: list[dict[str, str]]) -> dict[str, Any]:
    if not model:
        raise AssistantError("Name a model in Settings > Assistant; this provider has no default.")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    body = {"model": model, "messages": [{"role": "system", "content": SYSTEM}, *messages]}
    try:
        r = httpx.post(base.rstrip("/") + "/chat/completions", json=body, headers=headers, timeout=300.0)
    except httpx.ConnectError as e:
        if provider == "local":
            raise AssistantError(f"Nothing answered at {base}. Start Ollama, or turn on the server on LM Studio's Developer tab.") from e
        raise AssistantError(f"Could not reach {provider.capitalize()}. Check the connection.") from e
    except httpx.HTTPError as e:
        raise AssistantError(f"The request to {base} failed: {e}") from e
    try:
        data = r.json()
    except ValueError:
        data = {}
    if r.status_code >= 400:
        err = data.get("error") if isinstance(data, dict) else None
        msg = err.get("message") if isinstance(err, dict) else (err or r.text[:300])
        raise AssistantError(f"{provider.capitalize()} answered {r.status_code}: {msg}")
    try:
        choice = data["choices"][0]
        text = str(choice["message"]["content"] or "").strip()
    except (KeyError, IndexError, TypeError) as e:
        raise AssistantError("The answer came back in a shape the app does not know.") from e
    u = data.get("usage") or {}
    return {"answer": text, "model": data.get("model") or model, "truncated": choice.get("finish_reason") == "length",
            "usage": {"input": u.get("prompt_tokens"), "output": u.get("completion_tokens"), "cached": 0}}


def ask(provider: str, model: str, base_url: str, key: str, user: str, history: list[dict[str, str]]) -> dict[str, Any]:
    started = time.monotonic()
    messages = _messages(history, user)
    if provider == "anthropic":
        out = _ask_claude(model or DEFAULT_MODEL["anthropic"], key, messages)
    elif provider in OPENAI_BASES:
        out = _ask_openai(provider, OPENAI_BASES[provider], model, key, messages)
    elif provider == "local":
        out = _ask_openai(provider, base_url, model, key, messages)
    else:
        raise AssistantError("The assistant is off. Pick a provider in Settings > Assistant.")
    return {**out, "provider": provider, "seconds": round(time.monotonic() - started, 1)}
