# OpenEliteDangerous

A desktop companion for Elite Dangerous (4.5, Odyssey). It reads the game's Player Journal on your PC and answers "what do I want to do tonight?" with your own ships, materials, engineers, ranks and location.

What it does today:

- **Tonight**: activity cards written from your fleet and progress, plus a "worth doing" list of account chores (unclaimed vouchers, a promotion waiting, an engineer's invitation, a ship with no docking computer) with a next step for each.
- **How to get there**: when a page says you lack something (an Artemis suit, the Federal Navy rank for a Corvette), a link opens the steps from where you are: does this station sell it, the nearest that do, the price against your credits, a route, and for ranks what fills the bar, the promotion mission and the aligned stations near you. Missing modules come sized to your ship's free slots, with "sold here" and the price when your station has them.
- **Activities**: 15 guides (bounty hunting, combat zones, AX, mining, exploration, exobiology, trading, smuggling, passengers and more) with the ship of yours that suits it best, what its build is missing, the hull to step up to and where it is sold, targets near you.
- **Loadouts**: a builder that starts from one of your ships (engineering kept), a stock hull or a saved build and shows jump range, power, shield, speed, price and rebuy as you change modules, calibrated to the journal's own figures; import from Coriolis, EDSY and Inara with a slot-by-slot compare; suggested fits at budget, mid, meta and comfort tiers.
- **Engineering, Engineers, Materials**: finish a ship's engineering with a shopping list and where each material comes from; every engineer with unlock state and requirements; material stores against their caps with sources and trader rates.
- **This system** and the **Map**: the story of any system (who rules, conflicts, what you can do about it, Galnet mentions, 30 days of faction influence and the BGS tick) and a 3D galaxy map with your route, visited systems, engineers, material sites and sights; click a system for the start of its story. The populated bubble works offline from a weekly copy of EDSM's data.
- **Route**: neutron or jump-by-jump routes from Spansh worked out from your own drive, followed as you jump, with permits and scoop stops, drawn on the map.
- **Exploration and Exobiology**: every scanned body priced, data aboard per system, bodies worth mapping; the species each body can grow, their values, sampler distances and what you have not sold yet.
- **Trade, Mining, Colonisation, Powerplay**: Spansh trade routes and loops; hotspot rings and sell prices; what a colonisation site still needs, the trips and the nearest markets; the Powerplay cycle with merits and rank.
- **Community goals** and **Sights**: every running goal with your part in it; famous places near you.
- **Find a station**: nearest material trader, technology broker, Interstellar Factors, Universal Cartographics, Vista Genomics and more; where to sell cargo or buy a commodity; who sells a module or a ship. From Spansh, with pad, range and price-age filters.
- **Alerts and Tips**: 73 rules (landing severity by gravity as you jump in, on approach and in the glide, falling too fast, systems where many ships are lost, interdictions, heat, shields, fuel, wanted status, crimes, dangerous stars, expiring missions, full material stores, sample distances, notable bodies and more), each spoken, shown or off, with your own spoken line if you want one and quiet times on foot or while mining; 39 tips, 28 of them watched live.
- **Sync**: EDDN sharing (on by default, nothing personal in it), EDSM flight log, Inara profile, Frontier Companion API sign-in. Each is a switch with a link to where its key is made.
- **Ask** (optional, off by default): questions about your commander answered by Claude, OpenAI, Gemini or a model on your own PC (Ollama, LM Studio), from the app's own summary of your state. You pick which parts go, and the page shows exactly what was sent; the game's files, your commander name, friends and chat never are.

Planned next: a signed installer (Windows SmartScreen warns on first run until then) and a Mac build. The full plan is in [docs/PLAN.md](docs/PLAN.md); how it is built in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); the rules it follows in [docs/LEGAL.md](docs/LEGAL.md).

## Install (Windows 10 or 11)

1. Open the [latest release](https://github.com/AES256Afro/OpenEliteDangerous/releases/latest) and download `OpenEliteDangerous-v<version>-windows-setup.exe`. The direct link follows this pattern (replace `<version>`, for example `0.2.1`): `https://github.com/AES256Afro/OpenEliteDangerous/releases/download/v<version>/OpenEliteDangerous-v<version>-windows-setup.exe`.
2. Run it. The installer is not code-signed yet, so Windows SmartScreen shows "Windows protected your PC": click **More info**, then **Run anyway**. To check the file first, compare its hash with `SHA256SUMS.txt` from the same release:

   ```powershell
   Get-FileHash "$env:USERPROFILE\Downloads\OpenEliteDangerous-v0.2.1-windows-setup.exe" -Algorithm SHA256
   ```

3. It installs for your user only, with no administrator prompt, into `%LOCALAPPDATA%\Programs\OpenEliteDangerous`, adds a Start menu entry and, if you tick the box, a desktop shortcut. Running a newer installer upgrades in place; uninstall from Settings > Apps > Installed apps. Start the game once so the journal folder exists, then open OpenEliteDangerous.

The window uses the Microsoft Edge WebView2 Runtime, which Windows 11 and most Windows 10 PCs already have. If it is missing, the installer says so, and the app opens in your default browser instead of its own window until you install the free [WebView2 Evergreen runtime](https://developer.microsoft.com/microsoft-edge/webview2/).

Prefer no installer? `OpenEliteDangerous-v<version>-windows.zip` from the same release runs from any folder: unzip it and start `OpenEliteDangerous.exe`.

First run:

- The journal folder is found on its own (`%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous`). If you moved Saved Games, set the folder in Settings > Journal.
- EDDN sharing is on by default: station market, outfitting, shipyard, system and body scan data, never your commander name or credits. The first-run notice explains it; Settings > EDDN switches it off.
- Inara, EDSM and the Frontier Companion API stay off until you set them up in Settings, which links to each page and checks each key:
  - Inara: your API key from [inara.cz/settings-api](https://inara.cz/settings-api/) (the long string under "Your personal API key") and your commander name as Inara shows it.
  - EDSM: your API key from [edsm.net/settings/api](https://www.edsm.net/settings/api).
  - Frontier cAPI: a developer client of your own from [user.frontierstore.net/developer](https://user.frontierstore.net/developer) with the redirect `https://aes256afro.github.io/OpenEliteDangerous/auth/`. Paste its Client ID in Settings and press Connect; your browser opens Frontier's login.
- Your settings, keys (in a separate secrets file), saved builds, caches and `logs\app.log` live in `%LOCALAPPDATA%\OpenEliteDangerous`. Upgrading or uninstalling leaves that folder alone; delete it by hand to remove everything. Set `OPENELITE_HOME` to use another folder.

`openelite-cli.exe` in the install folder is the command line: `serve` runs only the local server (then open http://127.0.0.1:51834 in a browser), `where` prints the data and journal folders, `summary` prints your commander, `doctor` checks the install. If something does not start, run the check and include its output in an [issue](https://github.com/AES256Afro/OpenEliteDangerous/issues), together with `%LOCALAPPDATA%\OpenEliteDangerous\logs\app.log`:

```powershell
& "$env:LOCALAPPDATA\Programs\OpenEliteDangerous\openelite-cli.exe" doctor
```

## Run it from source

Needs Python 3.13 with [uv](https://docs.astral.sh/uv/) and Node 22.

```powershell
git clone https://github.com/AES256Afro/OpenEliteDangerous.git
cd OpenEliteDangerous
cd web; npm install; npm run build; cd ..
uv sync
uv run openelite
```

`uv run openelite serve` runs the local API only (open http://127.0.0.1:51834 in a browser); `uv run openelite summary` prints your commander to the terminal; `uv run openelite doctor` checks the setup.

### Build the Windows app and installer

```powershell
cd web; npm ci; npm run build; cd ..
uv sync --all-groups
uv run pyinstaller packaging/openelite.spec --noconfirm
uv run python packaging/smoke_test.py dist/OpenEliteDangerous
uv run python packaging/third_party_notices.py dist/THIRD_PARTY_LICENSES.txt
powershell -ExecutionPolicy Bypass -File installer/build_installer.ps1
```

The app lands in `dist\OpenEliteDangerous\`, the installer in `dist\`. The last step needs Inno Setup 6: `winget install JRSoftware.InnoSetup`, or download it from [jrsoftware.org/isdl.php](https://jrsoftware.org/isdl.php). To release, set `__version__` in `src/openelite/__init__.py`, merge to `main` and push a tag `v<version>`; [.github/workflows/release.yml](.github/workflows/release.yml) builds, tests and smoke-tests both the app and the installer, then publishes the release.

## What it reads, what it sends

It reads the journal folder (`%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous`) and nothing else of the game's: no memory, no hooks, no input, no files written. Nothing about you leaves your PC unless you turn a sharing switch or the assistant on, and each one says what it sends. It also reads public pages that carry nothing about you, listed under Data and sync: Frontier's server status, the BGS tick, GalNet, community goals, this project's latest release (the update check) and its weekly offline copy of the populated bubble; the last two can be switched off in Settings. API keys live in a separate secrets file in your local app data. Details: [docs/LEGAL.md](docs/LEGAL.md).

OpenEliteDangerous was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

## License

MIT. Game data belongs to Frontier Developments plc. Vendored lookup tables come from the EDCD projects at pinned commits (see `kb/vendor/SOURCES.md`). The offline populated-bubble file on the `bubble-data` release is built from [EDSM](https://www.edsm.net/)'s nightly dump; credit to EDSM for that data.
