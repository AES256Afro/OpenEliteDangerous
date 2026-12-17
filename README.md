# OpenEliteDangerous

A desktop companion for Elite Dangerous (4.5, Odyssey). It reads the game's Player Journal on your PC and answers "what do I want to do tonight?" with your own ships, materials, engineers, ranks and location.

What it does today:

- **Tonight**: activity cards written from your fleet and progress, plus a "worth doing" list of account chores (unclaimed vouchers, a promotion waiting, an engineer's invitation, a ship with no docking computer) with a next step for each.
- **Activities**: 16 guides (bounty hunting, combat zones, AX, mining, exploration, exobiology, trading, smuggling, passengers and more) with the ship of yours that suits it best, what its build is missing, the hull to step up to and where it is sold, targets near you.
- **Loadouts**: a builder that starts from one of your ships (engineering kept), a stock hull or a saved build and shows jump range, power, shield, speed, price and rebuy as you change modules, calibrated to the journal's own figures; import from Coriolis, EDSY and Inara with a slot-by-slot compare; suggested fits at budget, mid, meta and comfort tiers.
- **Engineering, Engineers, Materials**: finish a ship's engineering with a shopping list and where each material comes from; every engineer with unlock state and requirements; material stores against their caps with sources and trader rates.
- **This system** and the **Map**: the story of any system (who rules, conflicts, what you can do about it, Galnet mentions) and a 3D galaxy map with your route, visited systems, engineers and material sites.
- **Find a station**: nearest material trader, technology broker, Interstellar Factors, Universal Cartographics, Vista Genomics and more; where to sell cargo or buy a commodity; who sells a module or a ship. From Spansh, with pad, range and price-age filters.
- **Alerts and Tips**: interdictions, heat, shields, fuel, wanted status, crimes, dangerous stars, expiring missions, full material stores, as toasts and optionally spoken; 35 tips, 24 of them watched live.
- **Sync**: EDDN sharing (on by default, nothing personal in it), EDSM flight log, Inara profile, Frontier Companion API sign-in. Each is a switch with a link to where its key is made.

Planned next: routes drawn inside the app, a high-grade emissions finder, exobiology values, exploration earnings, BGS and Powerplay cards, trade routes and mining hotspots, a Mac build. The full plan is in [docs/PLAN.md](docs/PLAN.md); how it is built in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); the rules it follows in [docs/LEGAL.md](docs/LEGAL.md).

## Install (Windows 10 or 11)

1. Open the [Releases page](https://github.com/AES256Afro/OpenEliteDangerous/releases) and download `OpenEliteDangerous-<version>-setup.exe` from the newest release. (No release is published yet: until the first one is, use "Run it from source" below.)
2. Run it. The installer is not code-signed yet, so Windows SmartScreen shows "Windows protected your PC": click **More info**, then **Run anyway**. To check the file first, compare its hash with `SHA256SUMS.txt` from the same release:

   ```powershell
   Get-FileHash "$env:USERPROFILE\Downloads\OpenEliteDangerous-0.1.0-setup.exe" -Algorithm SHA256
   ```

3. It installs for your user only, with no administrator prompt, into `%LOCALAPPDATA%\Programs\OpenEliteDangerous`, and adds a Start menu entry. Start the game once so the journal folder exists, then open OpenEliteDangerous.

The window uses Microsoft Edge WebView2, which Windows 11 includes. If it is missing (some Windows 10 PCs), the app opens in your browser instead; install the free [WebView2 Evergreen runtime](https://developer.microsoft.com/microsoft-edge/webview2/) to get the window.

Prefer no installer? `OpenEliteDangerous-<version>-windows-portable.zip` from the same release runs from any folder: unzip it and start `OpenEliteDangerous.exe`.

Your settings, keys and saved builds live in `%LOCALAPPDATA%\OpenEliteDangerous`. Uninstalling (Settings, Apps) leaves that folder alone; delete it by hand to remove everything.

If something does not start, run the check from the install folder and include its output in an [issue](https://github.com/AES256Afro/OpenEliteDangerous/issues), together with `%LOCALAPPDATA%\OpenEliteDangerous\logs\app.log`:

```powershell
& "$env:LOCALAPPDATA\Programs\OpenEliteDangerous\openelite.exe" doctor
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

To build the installer yourself: `uv sync --all-groups`, then `uv run pyinstaller packaging/OpenEliteDangerous.spec --noconfirm` (output in `dist\OpenEliteDangerous`), then, with [Inno Setup 6](https://jrsoftware.org/isdl.php) installed (`winget install JRSoftware.InnoSetup`), `iscc /DAppVersion=0.1.0 installer\OpenEliteDangerous.iss`. Pushing a tag `v<version>` does the same on GitHub Actions and attaches the files to a draft release.

## What it reads, what it sends

It reads the journal folder (`%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous`) and nothing else of the game's: no memory, no hooks, no input, no files written. Nothing leaves your PC unless you turn a sharing switch on, and each one says what it sends. API keys live in a separate secrets file in your local app data. Details: [docs/LEGAL.md](docs/LEGAL.md).

OpenEliteDangerous was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

## License

MIT. Game data belongs to Frontier Developments plc. Vendored lookup tables come from the EDCD projects at pinned commits (see `kb/vendor/SOURCES.md`).
