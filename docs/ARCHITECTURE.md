# Architecture

One Python process serves a local API and opens a window on it. The page is a Vite/React bundle served from the same process. Nothing listens outside 127.0.0.1.

```
Elite Dangerous ──writes──> %USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous\
                                 Journal.*.log, Status.json, Cargo.json, NavRoute.json, ...
                                              │ read only
                                              ▼
  openelite (Python 3.13) ─────────────────────────────────────────────────────────────
  │ journal/   paths, reader (tail), state (CommanderState.apply)                      │
  │ advisor/   tonight, worth_doing, engineering, system_story, alerts                 │
  │ kb/        YAML knowledge + vendored EDCD data (coriolis-data, FDevIDs)            │
  │ sources/   http cache, edsm, galnet (later: spansh, inara, eddn, capi)             │
  │ app/       runtime (replay + tail + pubsub), server (FastAPI), voice, window       │
  └───────────────────────────────── http://127.0.0.1:51834 ─────────────────────────┘
                                              │ JSON + SSE
                                              ▼
  web/ (Vite + React + TypeScript) ── one bundle, hash routing, three looks via body[data-look]
```

## Backend

- `openelite.journal.paths`: finds the journal folder per platform (Windows uses the Saved Games known folder, not a hard-coded path).
- `openelite.journal.reader`: lists journal files in order, parses lines, tails the newest file with a partial-line buffer, and watches the companion JSON files by mtime.
- `openelite.journal.state`: `CommanderState` is a pydantic model; `apply(event)` dispatches to `_on_<Event>` handlers. It is the single source of truth for everything the UI shows. Companion files are applied through `apply_companion`.
- `openelite.app.runtime`: replays every journal file into a fresh state, then polls once a second. Every change bumps a version and publishes `{type: state}`; selected live events publish `{type: journal}`; alert rules publish `{type: alert}` and, when enabled, speak.
- `openelite.app.server`: FastAPI routes under `/api/`, SSE at `/api/events`, static SPA from `web/dist` (or the packaged copy). A middleware rejects any request whose Host is not loopback or whose Origin is foreign, so a web page in a browser cannot read the local API.
- `openelite.advisor.*`: pure functions from state (and the knowledge base) to JSON the page renders. No I/O except the KB loader.
- `openelite.sources.http.Cache`: one `httpx` client with the EDCD-style `User-Agent`, a disk cache keyed by URL, and stale-on-error.
- `openelite.kb.loader`: reads `kb/*.yaml` from the checkout or from the packaged `kb_data`; `kb.blueprints` reads the vendored coriolis-data and maps material display names to journal symbols.

## Frontend

- `src/api.ts`: fetch helpers and `useCommanderState()` (SSE with reconnect and a 300 ms coalesced refresh).
- `src/ui.tsx`: `useFetch`, `useRoute` (hash routing), Panel, KV, Badge, Bar, Tabs and friends.
- `src/views/*`: one file per page. Views receive `state` and re-fetch their own endpoint when `state.version` changes.
- `src/styles.css`: all styling. Looks are three sets of CSS custom properties on `body[data-look]`.

## Data folder

`%LOCALAPPDATA%\OpenEliteDangerous` (override with `OPENELITE_HOME`): `settings.json`, `secrets.json` (API keys and tokens, separate so settings can be shared or screenshotted), `cache/http/` (fetched pages), later `galaxy.sqlite` and `builds.json`.

## Knowledge base

`kb/materials.yaml` (143 materials with caps), `kb/engineers.yaml` (25 ship and 13 Odyssey engineers with evaluable invite checks), `kb/material_sources.yaml` (sites with coordinates), `kb/bgs.yaml` (governments, states, HGE tables), `kb/vendor/` (EDCD coriolis-data modifications and FDevIDs CSVs at pinned commits, see `kb/vendor/SOURCES.md`). Every file states its sources. The research behind them is under `docs/research/`.

## Build and run

```powershell
cd web; npm install; npm run build
uv sync
uv run openelite            # opens the window
uv run openelite serve      # API only, for the browser pane or a dev server
uv run openelite summary    # prints the commander state to the terminal
```

Development with hot reload: `uv run openelite serve` and, in `web/`, `npm run dev` (Vite proxies `/api` to the Python server; set `OPENELITE_DEV=1` so the server accepts the Vite origin).

## Packaging (planned)

PyInstaller onedir with `kb/` and `web/dist` included (hatch force-include already maps them to `openelite/kb_data` and `openelite/app/static`), Inno Setup installer, GitHub Actions building the web bundle before the Python package. Same shape as OpenWarframe.
