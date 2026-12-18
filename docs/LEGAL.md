# Legal and fair-play checklist

Frontier Developments' rules for third-party tools, and how this app follows them. Details and sources in [research/frontier-rules-and-capi.md](research/frontier-rules-and-capi.md).

## What the app reads

| Source | Allowed by Frontier | How it is used here |
|---|---|---|
| Player Journal files and companion JSON (Status, Cargo, NavRoute, ShipLocker, Backpack, Market, Outfitting, Shipyard, ModulesInfo) | Yes, published for this purpose (Journal Manual) | Read only, tailed once a second. Never written. |
| Companion API (cAPI) | Yes, through the official OAuth 2.0 PKCE flow with a registered client | Read only: profile, market, shipyard, fleet carrier, journals. One authorization per account; refresh tokens rotate; forced re-login after 25 days. |
| Public community APIs (EDSM, Spansh, Inara, EDDN, Galnet RSS, Frontier CG list) | Community services, each with its own terms | Cached, rate-limited, identified by `User-Agent: EDCD-OpenEliteDangerous-<version>`. |

## What the app never does

- Read the game's memory, hook its process, inject code, or read its render output.
- Send input to the game or automate any in-game action.
- Modify game files or the journal folder.
- Feed the game itself to an AI tool. Frontier's EULA bars using the game with AI tools; the optional assistant here receives only the app's own text summaries of journal-derived state, never game files, screenshots or video.
- Collect telemetry or send any player data anywhere by default. Sharing switches (EDDN, Inara, EDSM, cAPI) are explained in the Settings page and in Data and sync, and each can be turned off.

## Media and naming

- No Frontier logos or trademarks in the app, icon or repository artwork. Ship and module names are used as plain text to refer to game content.
- Non-commercial, free and open source.
- Required notice: see below. It appears in the README and in the app's About section.

> OpenEliteDangerous was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it.

## Third-party data and code

- EDCD coriolis-data: code MIT; game data is Frontier's, used under the fan content rules. Vendored at a pinned commit (`kb/vendor/SOURCES.md`).
- EDCD FDevIDs: ID tables, vendored at a pinned commit.
- EDSY data (CC BY-NC 4.0) is referenced, not vendored.
- Fandom wiki content was used as research for the YAML knowledge base and is cited per file; the knowledge base is written in our own words.

## Player privacy

- The commander name, Frontier ID, friends list, credits and location never leave the PC unless a sharing switch is on; the EDDN uploader strips personal fields as its schemas require.
- The assistant (off by default) sends the summary parts the player leaves ticked on the Ask page, and the question, to the provider picked in Settings. It never sends the commander name, Frontier ID, ship names, friends, chat, journal files or screenshots, and the page shows the exact text that went out. With a local server (Ollama, LM Studio) nothing leaves the PC.
- API keys and tokens live in `secrets.json`, separate from settings, in the user's local app data folder.
- The repository contains no journals, no commander data and no keys. The Frontier developer client ID the owner registered is entered in Settings, not committed.
