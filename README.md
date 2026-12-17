# OpenEliteDangerous

A desktop companion for Elite Dangerous (4.5, Odyssey). It reads the game's Player Journal on your PC and answers "what do I want to do tonight?" with your own ships, materials, engineers, ranks and location.

What it does today:

- **Tonight**: eight activity cards written from your fleet and progress, plus a "worth doing" list of account chores (unclaimed vouchers, a promotion waiting, an engineer's invitation, a ship with no docking computer) with a next step for each.
- **Engineers**: every ship and on-foot engineer, where they are, how they are found, whether you meet the invite requirement, what the unlock needs against what you carry, your access grade, and the best grade you can apply per module right now.
- **Materials**: all three stores against their caps, and where each material comes from (sites with coordinates, HGE faction rules, trader rates).
- **This system**: the story of the system you are in or any system you look up: who rules, who is at war with whom and over what, what each state means, and what you can do about it with the payoff for each option. Galnet items that mention the system float to the top.
- **Alerts**: interdictions, heat, shields, hull, fuel, wanted status, crimes, pirates, dangerous stars on the next jump, expiring missions, full material stores, valuable scan results. As toasts and, if you turn it on, spoken aloud by the Windows voice.
- **Ships, Commander, Missions, Data and sync, Settings** with three switchable looks.

Planned next, in order: activity guides with loadouts at four tiers (budget, mid, meta, comfort), the 3D galaxy map, engineering wishlists, EDDN / Inara / EDSM / Frontier cAPI sync, a loadout builder with Coriolis, EDSY and Inara import, an installer. The full plan is in [docs/PLAN.md](docs/PLAN.md); how it is built in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); the rules it follows in [docs/LEGAL.md](docs/LEGAL.md).

## Run it from source

Needs Python 3.13 with [uv](https://docs.astral.sh/uv/) and Node 22.

```powershell
git clone https://github.com/AES256Afro/OpenEliteDangerous.git
cd OpenEliteDangerous
cd web; npm install; npm run build; cd ..
uv sync
uv run openelite
```

`uv run openelite serve` runs the local API only (open http://127.0.0.1:51834 in a browser); `uv run openelite summary` prints your commander to the terminal.

## What it reads, what it sends

It reads the journal folder (`%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous`) and nothing else of the game's: no memory, no hooks, no input, no files written. Nothing leaves your PC unless you turn a sharing switch on, and each one says what it sends. API keys live in a separate secrets file in your local app data. Details: [docs/LEGAL.md](docs/LEGAL.md).

OpenEliteDangerous was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

## License

MIT. Game data belongs to Frontier Developments plc. Vendored lookup tables come from the EDCD projects at pinned commits (see `kb/vendor/SOURCES.md`).
