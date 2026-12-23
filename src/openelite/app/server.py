"""The local HTTP API the page talks to. Binds to 127.0.0.1 only.

Requests must come from the app's own page: the Host header has to be a loopback address and
any Origin header has to match it (or the Vite dev server when OPENELITE_DEV is set).
"""

from __future__ import annotations

import asyncio
import json
import os
import queue
import sys
import threading
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Literal

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

from openelite import __version__
from openelite.advisor import assistant, community, hazards, howto, mining, sights
from openelite.advisor import bgs as bgs_view
from openelite.advisor import builder as bld
from openelite.advisor import colonisation as colony
from openelite.advisor import exobiology as exo
from openelite.advisor import exploration as explo
from openelite.advisor import finders as fd
from openelite.advisor import loadouts as lo
from openelite.advisor import routes as route_plan
from openelite.advisor import trade as trade_plan
from openelite.advisor.activities import activities_index, activity_detail
from openelite.advisor.alerts import CONTEXT_WORDS, Alert, spoken_line
from openelite.advisor.alerts import RULES as ALERT_RULES
from openelite.advisor.brokers import brokers_view
from openelite.advisor.colonisation import colonisation_view
from openelite.advisor.engineering import engineers as engineers_view
from openelite.advisor.powerplay import powerplay_view
from openelite.advisor.system_story import from_journal, story
from openelite.advisor.tips import tips_view
from openelite.advisor.tonight import tonight
from openelite.advisor.wishlist import ship_plan, wishlist_plan
from openelite.advisor.workshop import Pins, engineer_blueprints
from openelite.advisor.worth_doing import worth_doing
from openelite.app.runtime import Runtime
from openelite.config import Secrets, Settings
from openelite.galaxy.map import EdsmLookup, map_data
from openelite.kb import blueprints as bp
from openelite.kb.loader import load as kb_load
from openelite.kb.loader import materials_by_symbol, outfitting_names
from openelite.kb.names import rank_name, ship_name, suit_name
from openelite.sources import edastro, edsm, spansh
from openelite.sources import tick as tick_src
from openelite.sources.capi import CapiError, parse_callback
from openelite.sources.galnet import community_goals, galnet
from openelite.sources.http import Cache

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "[::1]"}
DEV_ORIGINS = {"http://localhost:5173", "http://127.0.0.1:5173"}


def _capi_page(ok: bool, text: str) -> Response:
    tone = "#7bd88f" if ok else "#ff7a6b"
    title = "Connected" if ok else "Not connected"
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>OpenEliteDangerous: {title}</title>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#0b0d10;color:#e6e9ee;font:15px/1.5 system-ui,sans-serif}}
main{{max-width:560px;padding:32px 24px}}h1{{font-size:20px;margin:0 0 8px;color:{tone}}}a{{color:#f0a030}}</style></head>
<body><main><h1>{title}</h1><p>{text}</p><p>You can close this tab. <a href="/#/sync">Back to Data and sync</a> in the app.</p></main></body></html>"""
    return Response(html, media_type="text/html")


def static_dir() -> Path | None:
    """The built page: web/dist when running from a checkout, app/static when packaged."""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        p = base / "openelite" / "app" / "static"
        return p if p.is_dir() else None
    here = Path(__file__).resolve()
    for candidate in (here.parent / "static", here.parents[3] / "web" / "dist"):
        if (candidate / "index.html").exists():
            return candidate
    return None


class AskRequest(BaseModel):
    question: str
    history: list[dict[str, str]] = []


class SayLine(BaseModel):
    rule: str
    line: str = ""


class HideRequest(BaseModel):
    market_id: int
    hidden: bool = True


class PastedLink(BaseModel):
    text: str


class BuildText(BaseModel):
    text: str
    ship_id: int | None = None


class BuildSave(BaseModel):
    text: str
    name: str = ""
    note: str = ""


class BuilderFit(BaseModel):
    ship: str
    modules: list[dict[str, Any]]
    name: str = ""
    note: str = ""
    mass_offset: float = 0.0


class TradeRequest(BaseModel):
    kind: Literal["trade", "loops"] = "trade"
    origin: Literal["docked", "last", "near"] = "docked"
    system: str = ""
    capital: int | None = None
    cargo: int | None = None
    max_hops: int = 3
    max_hop_distance: float = 30
    within: float = 40
    loop_size: int = 2
    max_ls: int = 5000
    max_age_days: float = 3
    planetary: bool = False
    avoid_loops: bool = False


class RouteRequest(BaseModel):
    kind: Literal["neutron", "galaxy", "exobiology", "riches"] = "neutron"
    source: str = ""
    destination: str = ""
    via: list[str] = []
    ship_id: int | None = None
    range: float | None = None
    supercharge_multiplier: int | None = None
    cargo: int = 0
    algorithm: str = "beam"
    use_supercharge: bool = True
    use_injections: bool = False
    refuel_every_scoopable: bool = True
    exclude_secondary: bool = False
    radius: int = 25
    max_results: int = 10
    min_value: int = 1_000_000
    max_distance: int | None = None
    loop: bool = True
    use_mapping_value: bool = True


class PinSet(BaseModel):
    engineer_id: int
    blueprint: str = ""


class WishlistAdd(BaseModel):
    ship_id: int
    slot: str
    item: str = ""
    group: str = ""
    blueprint: str
    target_grade: int = 5
    experimental: str = ""


def create_app(runtime: Runtime) -> FastAPI:
    app = FastAPI(title="OpenEliteDangerous", version=__version__, docs_url=None, redoc_url=None)
    dev = os.environ.get("OPENELITE_DEV") == "1"
    cache = Cache(runtime.store.cache_dir / "http")

    @app.middleware("http")
    async def guard(request: Request, call_next):
        host = (request.headers.get("host") or "").split(":")[0]
        if host not in LOOPBACK_HOSTS:
            return JSONResponse({"error": "bad host"}, status_code=403)
        origin = request.headers.get("origin")
        if origin:
            ok = origin.split("//", 1)[-1].split(":")[0] in LOOPBACK_HOSTS
            if not ok and not (dev and origin in DEV_ORIGINS):
                return JSONResponse({"error": "bad origin"}, status_code=403)
        resp: Response = await call_next(request)
        if dev and origin in DEV_ORIGINS:
            resp.headers["Access-Control-Allow-Origin"] = origin
            resp.headers["Access-Control-Allow-Headers"] = "content-type"
            resp.headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "no-referrer"
        return resp

    if dev:

        @app.options("/{path:path}")
        async def preflight(path: str):
            return Response(status_code=204)

    # ------------------------------------------------------------------ meta
    @app.get("/api/health")
    async def health():
        return {"ok": True, "app": "openelite", "version": __version__, "shell": runtime.shell["mode"]}

    @app.get("/api/app")
    async def app_info():
        return {"version": __version__, "shell": runtime.shell, "update": runtime.update if runtime.store.settings.update_check else None}

    @app.post("/api/app/quit")
    async def app_quit():
        if runtime.shell["mode"] != "browser":
            raise HTTPException(409, "Close the window to quit.")
        runtime.quit_event.set()
        return {"ok": True}

    @app.post("/api/app/focus")
    async def app_focus():
        # A second launch calls this so the running copy comes to the front instead of a second server starting.
        if runtime.focus is not None:
            runtime.focus()
            return {"ok": True, "shell": runtime.shell["mode"]}
        return {"ok": False, "shell": runtime.shell["mode"]}

    @app.get("/api/journal")
    async def journal():
        return runtime.journal_status()

    @app.get("/api/eddn")
    async def eddn_status():
        st = runtime.eddn_sender.status()
        st["enabled"] = runtime.store.settings.eddn.enabled
        st["dropped"] = list(runtime.eddn.dropped)
        st["software"] = {"name": "OpenEliteDangerous", "version": __version__}
        return st

    @app.post("/api/journal/rescan")
    async def rescan():
        runtime.rescan()
        return {"ok": True}

    # ------------------------------------------------------------------ state
    @app.get("/api/state")
    async def state():
        snap = runtime.snapshot()
        data = snap.model_dump(mode="json", exclude={"recent_events", "statistics"})
        data["version"] = runtime.version
        data["display"] = {
            "ranks": {k: rank_name(k, v) for k, v in snap.ranks.items()},
            "ships": {str(sid): ship_name(sh.ship_type, sh.ship_type_localised) for sid, sh in snap.ships.items()},
            "suits": {str(k): suit_name(v) for k, v in snap.odyssey.suits_owned.items()},
        }
        names = outfitting_names()
        for sid, sh in data["ships"].items():
            sh["display_name"] = data["display"]["ships"][sid]
            for m in sh.get("modules", []):
                m["item_name"] = names.get(str(m.get("item", "")).lower(), "")
        return data

    @app.get("/api/state/statistics")
    async def statistics():
        return runtime.snapshot().statistics

    @app.get("/api/state/recent")
    async def recent():
        return runtime.snapshot().recent_events

    @app.get("/api/events")
    async def events(request: Request):
        q = runtime.subscribe()

        async def gen():
            try:
                yield {"event": "hello", "data": json.dumps({"version": runtime.version})}
                while True:
                    if await request.is_disconnected():
                        break
                    try:
                        msg = q.get_nowait()
                    except queue.Empty:
                        await asyncio.sleep(0.25)
                        continue
                    yield {"event": msg.get("type", "message"), "data": json.dumps(msg)}
            finally:
                runtime.unsubscribe(q)

        return EventSourceResponse(gen(), ping=15)

    # ------------------------------------------------------------------ advisor
    async def _tonight_cards(snap: Any) -> list[dict[str, Any]]:
        sight = await asyncio.to_thread(sights.tonight_sight, cache, snap)
        rows, _, _ = await asyncio.to_thread(_cg_rows, snap)
        return tonight(snap, trade_plan.tonight_line(snap, trade_store), sight, community.tonight_card(rows))

    @app.get("/api/advisor/tonight")
    async def advisor_tonight():
        return await _tonight_cards(runtime.snapshot())

    async def _assistant_context(snap: Any) -> list[dict[str, Any]]:
        shopping = (await asyncio.to_thread(wishlist_plan, snap, wishlist, outfitting_names(), pins.pins))["shopping"]
        return assistant.context(snap, outfitting_names(), shopping, await _tonight_cards(snap))

    @app.get("/api/assistant")
    async def assistant_view():
        ai = runtime.store.settings.ai
        sections = await _assistant_context(runtime.snapshot())
        sent = [s for s in sections if s["key"] in ai.sections]
        return {
            "provider": ai.provider, "model": ai.model or assistant.DEFAULT_MODEL.get(ai.provider, ""),
            "ready": ai.provider != "none" and (ai.provider in ("anthropic", "local") or bool(runtime.store.secrets.ai_api_key)),
            "key_stored": bool(runtime.store.secrets.ai_api_key), "sections": sections, "chosen": ai.sections,
            # About four characters to a token for English text.
            "tokens": sum(len(s["text"]) for s in sent) // 4,
        }

    @app.post("/api/assistant/ask")
    async def assistant_ask(body: AskRequest):
        question = body.question.strip()
        if not question:
            raise HTTPException(400, "Ask something first.")
        ai = runtime.store.settings.ai
        user = assistant.message(await _assistant_context(runtime.snapshot()), ai.sections, question[:4000])
        try:
            out = await asyncio.to_thread(assistant.ask, ai.provider, ai.model, ai.base_url, runtime.store.secrets.ai_api_key, user, body.history)
        except assistant.AssistantError as e:
            raise HTTPException(502, str(e)) from e
        return {**out, "question": question, "user": user}

    @app.get("/api/advisor/worth-doing")
    async def advisor_worth_doing():
        return worth_doing(runtime.snapshot(), comfort_mode=runtime.store.settings.comfort_mode)

    bgs_failed = {"at": 0.0}

    def _bgs_fetch(sysrec: dict[str, Any]) -> dict[str, Any] | None:
        try:
            hist = edsm.factions(cache, sysrec["system"])
        except (httpx.HTTPError, ValueError):
            hist = None
        try:
            ticks, last = tick_src.recent(cache, (datetime.now(UTC) - timedelta(days=14)).date())
        except (httpx.HTTPError, ValueError):
            ticks, last = [], None
        if hist is None and not ticks:
            bgs_failed["at"] = time.time()
            return None
        return bgs_view.view(sysrec, hist, ticks, last, int(time.time()))

    async def _bgs(sysrec: dict[str, Any]) -> dict[str, Any] | None:
        # The story is asked for on every journal event, so history is skipped for five minutes after
        # both sources fail, and a slow answer leaves the story without it (the fetch still fills the cache).
        if not sysrec.get("system") or time.time() - bgs_failed["at"] < 300:
            return None
        try:
            return await asyncio.wait_for(asyncio.to_thread(_bgs_fetch, sysrec), 8)
        except TimeoutError:
            return None

    @app.get("/api/system/story")
    async def system_story_here():
        snap = runtime.snapshot()
        rec = from_journal(snap)
        return story(rec, snap, await _bgs(rec))

    @app.get("/api/system/{name}/story")
    async def system_story_named(name: str):
        snap = runtime.snapshot()
        if name.lower() == (snap.location.system or "").lower():
            rec = from_journal(snap)
            return story(rec, snap, await _bgs(rec))
        try:
            rec = await asyncio.to_thread(edsm.system_record, cache, name)
        except Exception as e:  # network
            raise HTTPException(502, f"EDSM did not answer: {e}") from e
        if not rec:
            raise HTTPException(404, f"EDSM does not know a system called {name}")
        return story(rec, snap, await _bgs(rec))

    async def _sysrec(snap, system: str):
        """Journal record for the current system, EDSM for a chosen one, None to mean "here"."""
        if not system or system.lower() == (snap.location.system or "").lower():
            return None
        try:
            rec = await asyncio.to_thread(edsm.system_record, cache, system)
        except Exception as e:  # network
            raise HTTPException(502, f"EDSM did not answer: {e}") from e
        if not rec:
            raise HTTPException(404, f"EDSM does not know a system called {system}")
        return rec

    @app.get("/api/activities")
    async def activities_list(system: str = ""):
        snap = runtime.snapshot()
        rec = await _sysrec(snap, system)
        return await asyncio.to_thread(activities_index, snap, rec, EdsmLookup(cache, runtime.bubble))

    @app.get("/api/activities/{key}")
    async def activity_one(key: str, system: str = ""):
        snap = runtime.snapshot()
        rec = await _sysrec(snap, system)

        def shipyard(spansh_name: str, reference: str):
            return spansh.nearest_shipyards(cache, spansh_name, reference)

        out = await asyncio.to_thread(activity_detail, key, snap, rec, EdsmLookup(cache, runtime.bubble), shipyard)
        if out is None:
            raise HTTPException(404, f"No activity called {key}")
        return out

    # ------------------------------------------------------------ how to get there
    @app.get("/api/path/suit/{symbol}")
    async def path_suit(symbol: str):
        snap = runtime.snapshot()
        ref = snap.location.system

        def nearest(service: str):
            return spansh.nearest_with_service(cache, service, ref, size=3)

        out = await asyncio.to_thread(howto.suit_path, snap, symbol.lower(), nearest)
        if out is None:
            raise HTTPException(404, f"No suit called {symbol}")
        return out

    @app.get("/api/path/rank/{track}/{rank}")
    async def path_rank(track: str, rank: str):
        snap = runtime.snapshot()
        ref = snap.location.system
        have = int(snap.ranks.get(track, 0))
        target = howto.next_ship_rank(track, have) if rank == "next-ship" else int(rank) if rank.isdigit() else -1
        if target < 0:
            raise HTTPException(404, f"No rank {rank}")

        def aligned(allegiance: str):
            return spansh.nearest_aligned(cache, allegiance, ref)

        def shipyards(spansh_name: str):
            return spansh.nearest_shipyards(cache, spansh_name, ref)

        out = await asyncio.to_thread(howto.rank_path, snap, track, target, aligned, shipyards)
        if out is None:
            raise HTTPException(404, f"No navy rank track called {track}")
        return out

    # ------------------------------------------------------------ finders (Spansh)
    async def _finder(system: str, fn, *args, **kw):
        snap = runtime.snapshot()
        ref = (system or snap.location.system or "").strip()
        if not ref:
            raise HTTPException(400, "No reference system: the journal has no location yet. Type a system name.")
        try:
            return await asyncio.to_thread(fn, cache, *args, ref, **kw)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        except Exception as e:  # network or a Spansh error page
            raise HTTPException(502, f"Spansh did not answer ({type(e).__name__}). Try again in a minute, or use the Spansh link.") from e

    @app.get("/api/finders")
    async def finders_meta():
        mats = [
            {"symbol": m.symbol, "name": m.name, "type": m.type, "grade": m.grade, "hge": fd.hge_rule(m.symbol) is not None}
            for m in sorted(materials_by_symbol().values(), key=lambda m: (m.type, m.name))
        ]
        return {"defaults": fd.defaults(runtime.snapshot()), "services": fd.services(), "commodities": fd.commodities(), "ships": fd.ships(), "materials": mats}

    @app.get("/api/finders/service")
    async def finder_service(key: str, system: str = "", pad: str = "", max_ls: int = 0, carriers: bool = False):
        return await _finder(system, fd.find_service, key, pad=pad, max_ls=max_ls, carriers=carriers)

    @app.get("/api/finders/commodity")
    async def finder_commodity(
        name: str, mode: str = "sell", system: str = "", pad: str = "", max_ly: float = 50, max_ls: int = 0,
        max_age: int = 2, min_qty: int = 0, carriers: bool = False,
    ):
        return await _finder(
            system, fd.find_commodity, name, mode, pad=pad, max_ly=max_ly, max_ls=max_ls, max_age_days=max_age, min_qty=min_qty, carriers=carriers,
        )

    @app.get("/api/finders/module")
    async def finder_module(symbol: str, system: str = "", pad: str = "", carriers: bool = False):
        return await _finder(system, fd.find_module, symbol, pad=pad, carriers=carriers)

    @app.get("/api/finders/material")
    async def finder_material(symbol: str, system: str = "", need: int = 0, max_ly: float = 60, max_age: int = 3, max_gravity: float = 1.0):
        m = runtime.snapshot().materials
        have = {**m.raw, **m.manufactured, **m.encoded}
        return await _finder(system, fd.find_material, symbol.lower(), have, need=need, max_ly=max_ly, max_age_days=max_age, max_gravity=max_gravity)

    @app.get("/api/finders/ship")
    async def finder_ship(symbol: str, system: str = "", pad: str = ""):
        return await _finder(system, fd.find_ship, symbol, pad=pad)

    @app.get("/api/shipyard/nearest")
    async def shipyard_nearest(ship: str, system: str = ""):
        snap = runtime.snapshot()
        ref = system or snap.location.system
        if not ref:
            raise HTTPException(400, "No reference system: the journal has no location yet")
        try:
            return await asyncio.to_thread(spansh.nearest_shipyards, cache, ship, ref, 5)
        except Exception as e:  # network
            raise HTTPException(502, f"Spansh did not answer: {e}") from e

    @app.get("/api/map")
    async def galaxy_map(center: str = "", radius: float = 50):
        radius = max(5.0, min(float(radius), 100.0))
        snap = runtime.snapshot()
        data = await asyncio.to_thread(map_data, snap, EdsmLookup(cache, runtime.bubble), center or None, radius, runtime.edsm_history.older_visits())
        data["plotted"] = route_plan.map_path(route_store)
        data["offline_info"] = runtime.bubble.info() if data.get("offline") else None
        if data.get("center"):
            try:
                pois, _ = await asyncio.to_thread(edastro.catalog, cache)
            except Exception:  # network: the copy on disk, if any, still draws
                pois = await asyncio.to_thread(edastro.peek, cache) or []
            data["markers"] += sights.map_markers(pois, data["center"]["coords"], radius)
            data["sights_attribution"] = edastro.ATTRIBUTION if pois else ""
        return data

    @app.get("/api/routes")
    async def routes_view():
        await asyncio.to_thread(route_store.refresh, cache)
        return route_plan.view(runtime.snapshot(), route_store)

    @app.post("/api/routes")
    async def routes_plot(body: RouteRequest):
        snap = runtime.snapshot()
        ship = snap.ships.get(body.ship_id if body.ship_id is not None else (snap.current_ship_id or -1))
        req = body.model_dump()
        req["source"] = (body.source or snap.location.system).strip()
        try:
            await asyncio.to_thread(route_store.start, cache, body.kind, req, route_plan.ship_params(ship) if ship else None)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        except spansh.SpanshError as e:
            raise HTTPException(502, f"Spansh: {e}") from e
        except httpx.HTTPError as e:
            raise HTTPException(502, f"Spansh did not answer: {e}") from e
        return route_plan.view(snap, route_store)

    @app.delete("/api/routes")
    async def routes_clear():
        route_store.clear()
        return route_plan.view(runtime.snapshot(), route_store)

    @app.get("/api/trade")
    async def trade_view():
        await asyncio.to_thread(trade_store.refresh, cache)
        return trade_plan.view(runtime.snapshot(), trade_store)

    @app.post("/api/trade")
    async def trade_start(body: TradeRequest):
        snap = runtime.snapshot()
        info = trade_plan.ship_info(snap)
        if body.cargo:
            info["cargo"] = body.cargo
        req = body.model_dump()
        try:
            start = await asyncio.to_thread(trade_plan.origin, cache, snap, body.origin, body.system, info["pad"])
            form = trade_plan.build_form(body.kind, req, start, info, snap.credits)
            meta = {**start, **info, "credits": int(body.capital or snap.credits or 0), "request": req}
            await asyncio.to_thread(trade_store.start, cache, body.kind, form, meta)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e
        except spansh.SpanshError as e:
            raise HTTPException(502, f"Spansh: {e}") from e
        except httpx.HTTPError as e:
            raise HTTPException(502, f"Spansh did not answer: {e}") from e
        return trade_plan.view(snap, trade_store)

    @app.delete("/api/trade")
    async def trade_clear():
        trade_store.clear()
        return trade_plan.view(runtime.snapshot(), trade_store)

    @app.get("/api/galnet")
    async def galnet_api(mention: str = ""):
        try:
            out = await asyncio.to_thread(galnet, cache, mention)
        except Exception as e:
            raise HTTPException(502, f"Galnet feed did not answer: {e}") from e
        new = runtime.galnet_new()
        for item in out.get("items", []):
            item["new"] = item.get("link") in new
        return out

    @app.get("/api/feeds")
    async def feeds_api():
        settings = runtime.store.settings
        info = await asyncio.to_thread(runtime.bubble.info)
        return {
            "server": runtime.server, "tick": runtime.ticks.last, "galnet_new": len(runtime.galnet_new()),
            "update": runtime.update if settings.update_check else None,
            "bubble": {"enabled": settings.offline_bubble, "info": info, "status": runtime.bubble_status},
        }

    @app.post("/api/bubble/refresh")
    async def bubble_refresh():
        if runtime.bubble_status.get("state") != "fetching":
            await asyncio.to_thread(runtime.refresh_bubble)
        return {"info": await asyncio.to_thread(runtime.bubble.info), "status": runtime.bubble_status}

    def _cg_rows(snap: Any) -> tuple[list[dict[str, Any]], float | None, str]:
        try:
            feed = community_goals(cache)
            raw, at, error = feed["goals"], feed["fetched_at"], ""
        except Exception as e:
            # The journal's own goals still show when Frontier's list is down.
            raw, at, error = [], None, f"Frontier's goal list did not answer: {e}"
        return community.goals(raw, snap, lookup=EdsmLookup(cache, runtime.bubble)), at, error

    @app.get("/api/community-goals")
    async def cg_api():
        rows, at, error = await asyncio.to_thread(_cg_rows, runtime.snapshot())
        return {"goals": rows, "fetched_at": at, "error": error}

    @app.get("/api/alerts")
    async def alerts_recent():
        return [a.as_dict() for a in reversed(runtime.alerts.recent)]

    @app.post("/api/alerts/test")
    async def alerts_test():
        return runtime.test_alert()

    @app.post("/api/alerts/say")
    async def alerts_say(body: SayLine):
        # Plays a rule's line with a sample alert, so the Alerts page can preview an edit before saving it.
        rule = next((r for r in ALERT_RULES if r["key"] == body.rule), None)
        if rule is None:
            raise HTTPException(404, f"No alert rule {body.rule}")
        sample = Alert(key=body.rule, severity="info", title=rule["label"], speak=rule["label"])
        text = spoken_line(sample, {body.rule: body.line})
        if runtime.speaker.available:
            runtime.speaker.set_rate(runtime.store.settings.alerts.voice_rate)
            runtime.speaker.say(text)
        return {"text": text, "spoken": runtime.speaker.available}

    @app.get("/api/alerts/context")
    async def alerts_context():
        ctx = runtime.alerts.context()
        cfg = runtime.store.settings.alerts
        return {"context": ctx, "words": CONTEXT_WORDS.get(ctx, ""), "quiet": bool(ctx) and getattr(cfg, f"quiet_{ctx}", False)}

    @app.get("/api/alerts/rules")
    async def alerts_rules():
        cfg = runtime.store.settings.alerts
        off, quiet = set(cfg.off), set(cfg.quiet)
        return [{**r, "on": r["key"] not in off, "mode": "off" if r["key"] in off else "shown" if r["key"] in quiet else "spoken", "line": cfg.lines.get(r["key"], "")}
                for r in ALERT_RULES]

    @app.get("/api/engineers")
    async def engineers_api():
        return engineers_view(runtime.snapshot())

    # ------------------------------------------------------------------ sync: EDSM, Inara, cAPI
    @app.get("/api/sync")
    async def sync_status():
        snap = runtime.snapshot()
        s = runtime.store.settings
        sec = runtime.store.secrets
        edsm_st = runtime.edsm.status()
        edsm_st.update({"enabled": s.edsm.enabled, "commander": s.edsm.commander_name or snap.commander, "key": bool(sec.edsm_api_key), "discarded": len(runtime.edsm.discard_list())})
        inara_st = runtime.inara.status()
        inara_st.update({"enabled": s.inara.enabled, "commander": s.inara.commander_name or snap.commander, "key": bool(sec.inara_api_key), "profile": runtime.inara.profile})
        return {"edsm": edsm_st, "inara": inara_st, "capi": runtime.capi.status(snap.fid), "live_only": True}

    @app.post("/api/edsm/test")
    async def edsm_test():
        snap = runtime.snapshot()
        return runtime.edsm.test(runtime.store.settings.edsm.commander_name.strip() or snap.commander, runtime.store.secrets.edsm_api_key.strip())

    @app.get("/api/edsm/history")
    async def edsm_history_status():
        return runtime.edsm_history.status()

    @app.post("/api/edsm/history")
    async def edsm_history_start():
        try:
            return runtime.edsm_history.start(runtime.snapshot().journal_since)
        except ValueError as e:
            raise HTTPException(400, str(e)) from e

    @app.post("/api/edsm/history/stop")
    async def edsm_history_stop():
        runtime.edsm_history.stop()
        return runtime.edsm_history.status()

    @app.delete("/api/edsm/history")
    async def edsm_history_reset():
        await asyncio.to_thread(runtime.edsm_history.reset)
        return runtime.edsm_history.status()

    @app.post("/api/inara/test")
    async def inara_test():
        snap = runtime.snapshot()
        return runtime.inara.test(runtime.store.settings.inara.commander_name.strip() or snap.commander, runtime.store.secrets.inara_api_key.strip(), snap.fid)

    @app.get("/api/capi/status")
    async def capi_status():
        return runtime.capi.status(runtime.snapshot().fid)

    @app.get("/api/capi/login")
    async def capi_login(open: bool = False):
        try:
            url = runtime.capi.login_url()
        except CapiError as e:
            raise HTTPException(400, str(e)) from e
        if open:
            import webbrowser

            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        return {"url": url}

    def _finish(code: str, state: str) -> dict[str, Any]:
        snap = runtime.snapshot()
        return runtime.capi.finish_login(code, state, snap.fid)

    @app.get("/api/capi/callback")
    async def capi_callback(code: str = "", state: str = "", error: str = "", error_description: str = ""):
        if error:
            return _capi_page(False, f"Frontier answered: {error}. {error_description}".strip())
        try:
            out = _finish(code, state)
        except CapiError as e:
            return _capi_page(False, str(e))
        return _capi_page(True, f"Connected to Frontier as customer F{out.get('customer_id') or '?'}.")

    @app.post("/api/capi/paste")
    async def capi_paste(body: PastedLink):
        try:
            code, state = parse_callback(body.text)
            return _finish(code, state)
        except CapiError as e:
            raise HTTPException(400, str(e)) from e

    @app.post("/api/capi/pull")
    async def capi_pull():
        snap = runtime.snapshot()
        legacy = False
        try:
            legacy = int((snap.session.game_version or "4").split(".")[0]) < 4
        except ValueError:
            pass
        try:
            out = runtime.capi.pull(fid=snap.fid, docked_station=snap.location.station if snap.location.docked else "", legacy=legacy, has_carrier=bool(snap.carrier))
        except CapiError as e:
            raise HTTPException(400, str(e)) from e
        out["filled"] = runtime.capi_station() if not legacy else []
        return out

    @app.get("/api/capi/journals")
    async def capi_journals_status():
        return runtime.capi_journals.status()

    @app.post("/api/capi/journals")
    async def capi_journals_start():
        try:
            return runtime.capi_journals.start()
        except ValueError as e:
            raise HTTPException(400, str(e)) from e

    @app.post("/api/capi/journals/stop")
    async def capi_journals_stop():
        runtime.capi_journals.stop()
        return runtime.capi_journals.status()

    @app.post("/api/capi/disconnect")
    async def capi_disconnect():
        runtime.capi.disconnect()
        return {"ok": True}

    @app.get("/api/tips")
    async def tips_api():
        snap = runtime.snapshot()
        report = runtime.hazards.get((snap.location.system or "").lower())
        return tips_view(snap, runtime.alerts, hazards.view(snap, report, here=True) if report else None)

    @app.get("/api/hazards")
    async def hazards_api(system: str = ""):
        snap = runtime.snapshot()
        here = not system or runtime.is_here(system)
        name = snap.location.system if here else system.strip()
        if not name:
            raise HTTPException(400, "No current system yet.")
        report = await asyncio.to_thread(runtime.hazard_report, name, snap.location.system_address if here else 0)
        return hazards.view(snap, report, here=here)

    wishlist = runtime.wishlist
    pins = Pins(runtime.store.home / "pins.json")
    route_store = route_plan.RouteStore(runtime.store.home / "route.json")
    trade_store = trade_plan.TradeStore(runtime.store.home / "trade.json")
    builds = lo.Builds(runtime.store.builds_path)

    @app.get("/api/loadouts")
    async def loadouts_summary():
        return lo.summary(runtime.snapshot(), builds)

    @app.get("/api/loadouts/export/{ship_id}")
    async def loadouts_export(ship_id: int):
        ship = runtime.snapshot().ships.get(ship_id)
        if not ship:
            raise HTTPException(404, f"No ship with id {ship_id}")
        return lo.export_ship(ship)

    @app.get("/api/loadouts/export/{ship_id}/file")
    async def loadouts_export_file(ship_id: int):
        ship = runtime.snapshot().ships.get(ship_id)
        if not ship:
            raise HTTPException(404, f"No ship with id {ship_id}")
        out = lo.export_ship(ship)
        return Response(
            json.dumps(out["slef"], indent=2),
            media_type="application/json",
            headers={"Content-Disposition": f'attachment; filename="{out["filename"]}"'},
        )

    @app.post("/api/loadouts/compare")
    async def loadouts_compare(body: BuildText):
        snap = runtime.snapshot()
        try:
            build = lo.parse_build(body.text)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        ship = snap.ships.get(body.ship_id) if body.ship_id is not None else None
        if ship is None and body.ship_id is None:
            # Default to the ship of the same hull the commander flies most recently, else the current one.
            same = [s for s in snap.ships.values() if (s.ship_type or "").lower() == build["Ship"]]
            same.sort(key=lambda s: (s.ship_id != snap.current_ship_id, not s.modules))
            ship = same[0] if same else snap.current_ship
        return lo.compare(build, ship, outfitting_names())

    @app.get("/api/loadouts/builds/{build_id}/compare")
    async def loadouts_saved_compare(build_id: int, ship_id: int | None = None):
        snap = runtime.snapshot()
        entry = builds.get(build_id)
        if not entry:
            raise HTTPException(404, f"No saved build {build_id}")
        build = entry["build"]
        ship = snap.ships.get(ship_id) if ship_id is not None else None
        if ship is None and ship_id is None:
            same = [s for s in snap.ships.values() if (s.ship_type or "").lower() == build["Ship"]]
            same.sort(key=lambda s: (s.ship_id != snap.current_ship_id, not s.modules))
            ship = same[0] if same else snap.current_ship
        out = lo.compare(build, ship, outfitting_names())
        out["saved"] = lo.build_meta(entry)
        out["links"] = {"coriolis": lo.coriolis_url(build), "edsy": lo.edsy_url(build)}
        return out

    @app.post("/api/loadouts/builds")
    async def loadouts_save(body: BuildSave):
        try:
            build = lo.parse_build(body.text)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        return lo.build_meta(builds.add(build, body.name, body.note))

    # ------------------------------------------------------------------ loadout builder
    @app.get("/api/builder/catalog")
    async def builder_catalog():
        return bld.catalog()

    @app.get("/api/builder/where")
    async def builder_where():
        return bld.where(runtime.snapshot())

    @app.get("/api/builder/hulls")
    async def builder_hulls():
        return {"hulls": bld.hulls(runtime.snapshot())}

    @app.get("/api/builder/start")
    async def builder_start(ship_id: int | None = None, hull: str = "", build: int | None = None):
        snap = runtime.snapshot()
        try:
            if build is not None:
                entry = builds.get(build)
                if not entry:
                    raise HTTPException(404, f"No saved build {build}")
                return bld.start(snap, build=entry["build"], build_name=entry.get("name", ""))
            if ship_id is None and not hull:
                if snap.current_ship and snap.current_ship.modules:
                    ship_id = snap.current_ship_id
                else:
                    hull = (snap.current_ship.ship_type if snap.current_ship else "") or "sidewinder"
            return bld.start(snap, ship_id=ship_id, hull_symbol=hull)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e

    @app.post("/api/builder/stats")
    async def builder_stats(body: BuilderFit):
        snap = runtime.snapshot()
        st = bld.stats(body.ship, body.modules, snap.credits, mass_offset=body.mass_offset)
        out = {"stats": st}
        if st.get("known"):
            out["export"] = bld.export(body.ship, body.modules, body.name, st)
        return out

    @app.post("/api/builder/save")
    async def builder_save(body: BuilderFit):
        if not bld.hull(body.ship):
            raise HTTPException(422, "That hull has no slot data, so the build cannot be saved here.")
        ex = bld.export(body.ship, body.modules, body.name)
        build = lo.parse_build(json.dumps(ex["slef"]))
        build["source"] = "OpenEliteDangerous builder"
        return lo.build_meta(builds.add(build, body.name, body.note))

    @app.delete("/api/loadouts/builds/{build_id}")
    async def loadouts_delete(build_id: int):
        if not builds.remove(build_id):
            raise HTTPException(404, f"No saved build {build_id}")
        return {"ok": True}

    def _ship_for(ship_id: int | None):
        snap = runtime.snapshot()
        if ship_id is None:
            return snap, snap.current_ship
        return snap, snap.ships.get(int(ship_id))

    @app.get("/api/engineering/ship")
    async def engineering_current_ship():
        snap, ship = _ship_for(None)
        if not ship:
            raise HTTPException(404, "No current ship in the journal yet")
        return ship_plan(snap, ship, outfitting_names(), pins.pins)

    @app.get("/api/engineering/ship/{ship_id}")
    async def engineering_ship(ship_id: int):
        snap, ship = _ship_for(ship_id)
        if not ship:
            raise HTTPException(404, f"No ship with id {ship_id}")
        return ship_plan(snap, ship, outfitting_names(), pins.pins)

    @app.get("/api/engineering/brokers")
    async def engineering_brokers():
        return brokers_view(runtime.snapshot())

    @app.get("/api/exobiology")
    async def exobiology_view():
        snap = runtime.snapshot()
        addr = snap.bodies_system_address or snap.location.system_address
        known = await asyncio.to_thread(spansh.system_landmarks, cache, addr) if addr else {}
        return exo.view(snap, known)

    @app.get("/api/exploration")
    async def exploration_view():
        snap = runtime.snapshot()
        est = await asyncio.to_thread(edsm.estimated_value, cache, snap.location.system) if snap.location.system else None
        return explo.view(snap, est)

    @app.get("/api/exobiology/species")
    async def exobiology_species():
        return exo.species_table()

    @app.get("/api/exobiology/gaps")
    async def exobiology_gaps():
        return exo.gaps(runtime.snapshot())

    @app.get("/api/exobiology/nearest")
    async def exobiology_nearest(species: str, system: str = ""):
        snap = runtime.snapshot()
        ref = (system or snap.location.system).strip()
        if not ref:
            raise HTTPException(400, "No current system yet.")
        try:
            return await asyncio.to_thread(exo.nearest_known, cache, ref, species)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        except Exception as e:
            raise HTTPException(502, f"Spansh did not answer ({type(e).__name__}). Try again in a minute.") from e

    colony_hidden = colony.Hidden(runtime.store.home / "colonisation_hidden.json")

    @app.get("/api/colonisation")
    async def colonisation(show_hidden: bool = False):
        return colonisation_view(runtime.snapshot(), carrier=colony.carrier_cargo(runtime.capi.folder / "fleetcarrier.json"),
                                 hidden=colony_hidden.get(), show_hidden=show_hidden)

    @app.post("/api/colonisation/hide")
    async def colonisation_hide(body: HideRequest):
        return {"hidden": sorted(colony_hidden.set(body.market_id, body.hidden))}

    @app.get("/api/colonisation/markets")
    async def colonisation_markets(market_id: int, system: str = "", max_ly: float = 40, max_age: int = 7):
        snap = runtime.snapshot()
        depot = snap.depots.get(market_id)
        ref = (system or (depot.system if depot else "") or snap.location.system).strip()
        if not ref:
            raise HTTPException(400, "No reference system: the site's system is not known yet. Type a system name.")
        try:
            return await asyncio.to_thread(colony.markets, cache, snap, market_id, ref, max_ly=max_ly, max_age_days=max_age)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        except Exception as e:  # network or a Spansh error page
            raise HTTPException(502, f"Spansh did not answer ({type(e).__name__}). Try again in a minute.") from e

    @app.get("/api/sights")
    async def sights_view(category: str = "", min_rating: float = 0, max_ly: float = 0):
        snap = runtime.snapshot()
        try:
            return await asyncio.to_thread(sights.view, cache, snap, category=category, min_rating=min_rating, max_ly=max_ly)
        except Exception as e:  # network, or EDAstro's limit page
            raise HTTPException(502, f"EDAstro did not answer ({type(e).__name__}). Try again in a few minutes.") from e

    @app.get("/api/mining")
    async def mining_view():
        return mining.view(runtime.snapshot())

    @app.get("/api/mining/hotspots")
    async def mining_hotspots(mineral: str, min_count: int = 1, reserves: str = "", max_ly: float = 60, system: str = ""):
        snap = runtime.snapshot()
        ref = (system or snap.location.system).strip()
        if not ref:
            raise HTTPException(400, "No reference system yet. Type a system name.")
        try:
            return await asyncio.to_thread(mining.hotspots, cache, ref, mineral, min_count=min_count,
                                           reserves=[r for r in reserves.split(",") if r], max_ly=max_ly)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        except Exception as e:  # network or a Spansh error page
            raise HTTPException(502, f"Spansh did not answer ({type(e).__name__}). Try again in a minute.") from e

    @app.get("/api/mining/prices")
    async def mining_prices(mineral: str, max_ly: float = 60):
        snap = runtime.snapshot()
        if not snap.location.system:
            raise HTTPException(400, "No current system yet.")
        try:
            return await asyncio.to_thread(mining.best_prices, cache, snap, mineral, max_ly=max_ly)
        except ValueError as e:
            raise HTTPException(422, str(e)) from e
        except Exception as e:
            raise HTTPException(502, f"Spansh did not answer ({type(e).__name__}). Try again in a minute.") from e

    @app.get("/api/engineering/powerplay")
    async def engineering_powerplay(want: str = ""):
        return powerplay_view(runtime.snapshot(), [w for w in want.split(",") if w])

    @app.get("/api/engineering/wishlist")
    async def engineering_wishlist():
        return wishlist_plan(runtime.snapshot(), wishlist, outfitting_names(), pins.pins)

    @app.post("/api/engineering/wishlist")
    async def engineering_wishlist_add(body: WishlistAdd):
        snap = runtime.snapshot()
        ship = snap.ships.get(body.ship_id)
        entry = body.model_dump()
        entry["ship_name"] = (ship.name or ship.ship_type_localised or ship.ship_type) if ship else ""
        wishlist.add(entry)
        return wishlist_plan(snap, wishlist, outfitting_names(), pins.pins)

    @app.delete("/api/engineering/wishlist/{entry_id}")
    async def engineering_wishlist_remove(entry_id: int):
        wishlist.remove(entry_id)
        return wishlist_plan(runtime.snapshot(), wishlist, outfitting_names(), pins.pins)

    @app.get("/api/engineering/pins")
    async def engineering_pins():
        snap = runtime.snapshot()
        rows = []
        for st in snap.engineers.values():
            opts = engineer_blueprints(st.engineer_id) if st.progress == "Unlocked" else []
            if opts:
                rows.append({"engineer_id": st.engineer_id, "name": st.engineer, "pinned": pins.pins.get(str(st.engineer_id), ""), "options": opts})
        return sorted(rows, key=lambda r: r["name"])

    @app.post("/api/engineering/pins")
    async def engineering_pin(body: PinSet):
        pins.set(body.engineer_id, body.blueprint)
        return await engineering_pins()

    @app.get("/api/kb/material-sources")
    async def kb_material_sources():
        return kb_load("material_sources").get("sources", [])

    @app.get("/api/kb/blueprints")
    async def kb_blueprints():
        return {"blueprints": bp.blueprints(), "specials": bp.specials(), "groups": bp.module_groups()}

    @app.get("/api/kb/blueprints/{name}/cost")
    async def kb_blueprint_cost(name: str, grade: int = 5):
        snap = runtime.snapshot()
        have = {**snap.materials.raw, **snap.materials.manufactured, **snap.materials.encoded}
        return bp.cost_for(name, grade, have)

    @app.get("/api/materials")
    async def materials_view():
        snap = runtime.snapshot()
        out: list[dict[str, Any]] = []
        for kind in ("raw", "manufactured", "encoded"):
            have: dict[str, int] = getattr(snap.materials, kind)
            seen: set[str] = set()
            for info in materials_by_symbol().values():
                if info.type != kind:
                    continue
                seen.add(info.symbol)
                out.append({
                    "symbol": info.symbol, "name": info.name, "type": kind, "category": info.category,
                    "grade": info.grade, "cap": info.cap, "tradeable": info.tradeable,
                    "count": have.get(info.symbol, 0),
                })
            for sym, count in have.items():
                if sym not in seen:
                    out.append({
                        "symbol": sym, "name": snap.materials.names.get(sym, sym), "type": kind,
                        "category": "Other", "grade": 0, "cap": 0, "tradeable": False, "count": count,
                    })
        return out

    # ------------------------------------------------------------------ settings
    @app.get("/api/settings")
    async def get_settings():
        s = runtime.store.secrets
        return {
            "settings": runtime.store.settings.model_dump(),
            "secrets_present": {
                "inara_api_key": bool(s.inara_api_key),
                "edsm_api_key": bool(s.edsm_api_key),
                "capi_refresh_token": bool(s.capi_refresh_token),
                "ai_api_key": bool(s.ai_api_key),
            },
            "data_home": str(runtime.store.home),
            "journal_dir_detected": runtime.journal_status()["dir"],
        }

    @app.put("/api/settings")
    async def put_settings(body: dict[str, Any]):
        try:
            new = Settings.model_validate({**runtime.store.settings.model_dump(), **body})
        except Exception as e:
            raise HTTPException(400, str(e)) from e
        folder_changed = new.journal_dir != runtime.store.settings.journal_dir
        runtime.store.settings = new
        runtime.store.save()
        runtime.edsm.unblock()
        runtime.inara.unblock()
        if folder_changed:
            runtime.rescan()
        return {"ok": True, "settings": new.model_dump()}

    @app.put("/api/secrets")
    async def put_secrets(body: dict[str, Any]):
        allowed = set(Secrets.model_fields)
        bad = set(body) - allowed
        if bad:
            raise HTTPException(400, f"unknown secret: {', '.join(sorted(bad))}")
        current = runtime.store.secrets.model_dump()
        current.update({k: str(v) for k, v in body.items()})
        runtime.store.secrets = Secrets.model_validate(current)
        runtime.store.save()
        if "edsm_api_key" in body:
            runtime.edsm.unblock()
        if "inara_api_key" in body:
            runtime.inara.unblock()
        return {"ok": True}

    # ------------------------------------------------------------------ static page
    sd = static_dir()
    if sd is not None:
        assets = sd / "assets"
        if assets.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets)), name="assets")

        @app.get("/{path:path}")
        async def spa(path: str):
            target = (sd / path) if path else sd / "index.html"
            if path and target.is_file() and sd in target.resolve().parents:
                return FileResponse(str(target))
            # The page itself must never be cached: its asset names change on every build.
            return FileResponse(str(sd / "index.html"), headers={"Cache-Control": "no-cache, no-store, must-revalidate"})

    return app


def run_server(runtime: Runtime, host: str = "127.0.0.1", port: int = 51834, log_level: str = "warning") -> None:
    import uvicorn

    uvicorn.run(create_app(runtime), host=host, port=port, log_level=log_level)
