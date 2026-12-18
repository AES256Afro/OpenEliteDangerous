# Architecture

One Python process serves a local API and opens a window on it. The page is a Vite/React bundle served from the same process. Nothing listens outside 127.0.0.1.

```
Elite Dangerous ──writes──> %USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous\
                                 Journal.*.log, Status.json, Cargo.json, NavRoute.json, ...
                                              │ read only
                                              ▼
  openelite (Python 3.13) ─────────────────────────────────────────────────────────────
  │ journal/   paths, reader (tail), state (CommanderState.apply)                      │
  │ advisor/   tonight, worth_doing, engineering, system_story, alerts, routes,        │
  │            bgs, exploration, exobiology                                            │
  │ kb/        YAML knowledge + vendored data (coriolis-data, FDevIDs, edcas exobio)   │
  │ sources/   http cache, edsm, galnet, spansh (search, routes), inara, eddn, capi,   │
  │            tick (EDCD tick detector)                                               │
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

`kb/materials.yaml` (143 materials with caps), `kb/engineers.yaml` (25 ship and 13 Odyssey engineers with evaluable invite checks), `kb/material_sources.yaml` (sites with coordinates), `kb/bgs.yaml` (governments, states, HGE tables), `kb/brokers.yaml` (technology broker items with costs and the module symbols that prove an unlock), `kb/powerplay.yaml` (Power module unlock ranks per Power, rank thresholds, Power benefits), `kb/vendor/` (EDCD coriolis-data modifications and FDevIDs CSVs at pinned commits, see `kb/vendor/SOURCES.md`). Every file states its sources. The research behind them is under `docs/research/`.

## Build and run

```powershell
cd web; npm install; npm run build
uv sync
uv run openelite            # opens the window
uv run openelite serve      # API only, for the browser pane or a dev server
uv run openelite summary    # prints the commander state to the terminal
```

Development with hot reload: `uv run openelite serve` and, in `web/`, `npm run dev` (Vite proxies `/api` to the Python server; set `OPENELITE_DEV=1` so the server accepts the Vite origin).

## Packaging

Same shape as OpenWarframe. Windows only for now; the macOS bundle comes later.

- `packaging/openelite.spec`: PyInstaller one-folder build into `dist/OpenEliteDangerous/` with two executables on one runtime: `OpenEliteDangerous.exe` (windowed, `packaging/entry_app.py`) and `openelite-cli.exe` (console, `packaging/entry_cli.py`). Both run `openelite.cli`, so no arguments opens the window and `serve`, `summary`, `where` work from either. `web/dist` goes to `_internal/openelite/app/static` and `kb/` (with `kb/vendor/`) to `_internal/openelite/kb_data`, the paths `static_dir()` and `kb_dir()` look up under `sys._MEIPASS`. The windowed exe has no console, so `entry_app.py` points `sys.stdout` and `sys.stderr` at `<data folder>/logs/app.log` (uvicorn's log formatter calls `sys.stdout.isatty()` and would kill the server thread otherwise). The exe icon is `packaging/icon.ico`, drawn by `packaging/make_icon.py` (which also writes `web/public/favicon.svg`); the version resource comes from `openelite.__version__`.
- `openelite doctor` (`openelite-cli doctor` in a build) checks an install: data folder, journal folder, knowledge base, page files, the WebView2 runtime, that pywebview's WinForms backend loads, the port. Its output and `logs/app.log` are what a bug report needs.
- `packaging/smoke_test.py`: runs both executables against a temporary data folder (empty journal, EDDN off) and checks `/api/health`, the page, materials, activities, tips and blueprints.
- `packaging/third_party_notices.py`: writes `THIRD_PARTY_LICENSES.txt` from the installed runtime dependencies.
- `installer/openelite.iss`: Inno Setup 6, per-user into `%LOCALAPPDATA%\Programs\OpenEliteDangerous`, Start menu entry, optional desktop shortcut, uninstaller, upgrade in place (fixed AppId, `_internal` cleared first), a WebView2 Runtime check that links to Microsoft's download page. The version is read from the exe. `installer/build_installer.ps1` finds ISCC and builds; `installer/smoke_test.ps1` installs, upgrades and uninstalls on a CI runner.
- `.github/workflows/release.yml`: on a `v*` tag matching `__version__`, builds the page, `uv sync --locked`, lint, tests, PyInstaller, both smoke tests, the installer, then publishes the setup exe, a zip of the folder and `SHA256SUMS.txt` to a GitHub release (draft first, public once every file is attached).
