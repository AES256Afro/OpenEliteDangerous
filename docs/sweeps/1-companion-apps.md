# Sweep 1: companion apps

What the other desktop companions for Elite Dangerous do that OpenEliteDangerous does not, measured against [PLAN.md](../PLAN.md) as of 2026-12-17 (game 4.5). Sources are the tools' own READMEs, wikis, release notes and, where the docs were thin, their source files; every URL is listed at the end. Reddit was not read.

How to read the tables:

- **We have** uses the PLAN.md status words: *done*, *partial*, *planned* (with the section number) or *missing*. Where the code does something PLAN.md does not state, the cell says so.
- **Worth adding?** is *yes* (fits the app's purpose and rules), *later* (fits, but after the current milestones or after an owner decision) or *no* (does not fit, or breaks rule 1 or section 6 of the plan). The scope rules applied throughout: the app reads only the journal folder, the companion JSON files and the official cAPI; it never sends keystrokes, never reads the screen, never edits game or binds files, and does not run a hosted service. A separate always-on-top window does not touch the game process, so it is treated as an owner decision, not a rule break.
- Journal event names are given as they appear in the journal. "The two state bitfields in Status.json" means the fields the journal manual documents as the ship and on-foot status bits.
- "unverified" marks anything a page did not confirm.

Three items from the brief could not be located as named: an EDMC plugin called "ExplorationLogger", an EDMC plugin called "EDMC-Materials" and a desktop app called "Cmdr's Toolbox". Each has a short section saying what was found instead.

## 1. EDMarketConnector (core)

EDCD, https://github.com/EDCD/EDMarketConnector. Latest stable 6.1.2 (2026-01-29), beta 6.1.3 (2026-05-30). Maintained. Windows first; Python 3.13.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Journal tail plus companion files | Reads Cargo, ShipLocker, Backpack, ModulesInfo, NavRoute, FCMaterials and Status.json, each on its matching journal event | done 3.1, except FCMaterials.json | later: FCMaterials only matters for carrier bartender stock | Live state |
| Frontier cAPI | OAuth2 PKCE login, `/profile`, `/market`, `/shipyard`, `/fleetcarrier`, Live and Legacy hosts, auto query on `Docked` | planned 3.10.4 | yes, already planned | Data and sync |
| EDDN upload | commodity, outfitting, shipyard, journal (`Location`, `FSDJump`, `Docked`, `Scan`, `SAASignalsFound`, `CarrierJump`), fssdiscoveryscan, navbeaconscan, codexentry, scanbarycentre, navroute, approachsettlement, fssallbodiesfound, fssbodysignals, fsssignaldiscovered, dockingdenied, dockinggranted, fcmaterials; SQLite replay queue, "delay until docked" | planned 3.10.1 lists commodity, outfitting, shipyard, journal, FSS and navroute | yes: add the eight smaller schemas to 3.10.1 and the replay queue | Data and sync |
| EDSM upload | `api-journal-v1` with the discard list, Live only, "new to EDSM" marker on the system link | planned 3.10.3 | yes, planned; the new/known marker is a cheap extra | Data and sync, next-jump card |
| Inara upload | 35 s batches, full event mapping (ranks, loadout, travel, cargo, materials, missions, combat, suits, CGs, friends) | planned 3.10.2 | yes, planned; EDMC's `plugins/inara.py` is the reference mapping | Data and sync |
| EDAstro upload | Core plugin (6.0.0): `CarrierStats`, `CarrierJumpRequest`, `ScanOrganic` to `https://edastro.com/api/journal`, default on | missing | later: one POST, opt-in switch like the others | Data and sync |
| Ship build export | EDSY and Coriolis import URLs, Inara SLEF from `Loadout`, E:D Shipyard text file | planned 3.8 | yes, planned | Loadouts |
| Service links | Ship, system and station names link to EDSM, Inara or Spansh (user's choice) | partial: 3.10 has settings links; per-system deep links not stated | yes, small | This system header, fleet list |
| Market CSV and Trade Dangerous export | Files per station from cAPI market data | missing | no: Trade Dangerous users already run EDMC for this | n/a |
| Status dialog | Ranks and statistics from `Statistics` and cAPI | done 3.1 | n/a | n/a |
| Hotkey to refresh cAPI | Windows hotkey, optional "only when the game is active" | missing | no: a global hotkey listens to the keyboard, which section 6 rules out; the app refreshes on `Docked` anyway | n/a |
| Plugin system | `plugin_start3`, `journal_entry`, `dashboard_entry`, `cmdr_data`, URL providers; Plugin Browser with a registry (6.1.0) | missing | no: the local API with SSE is the integration point; document it for plugin authors instead | Local API docs |
| Fleet carrier cAPI queries | Optional `/fleetcarrier` after `CarrierBuy` and `CarrierStats`, 15 min cooldown | planned 3.10.4; the state stores `CarrierStats` as a raw dict with no view | yes, see Top 15 item 8 | Live state, carrier card |
| Window options | Dark and transparent themes, always on top, tray icon, UI scale | partial: three looks (rule 4); no tray, no always-on-top | later: tray belongs to packaging 3.12; always on top is the compact alert window decision | Packaging, Alerts |
| Live vs Legacy | Detected from `gameversion`; Inara and EDSM Live only | unverified in ours | later: needed before uploads go live | Data and sync |
| Multiple commanders | Per-commander API keys and state | unverified: the state records `FID`; PLAN.md does not mention a commander switcher | later: one switch in settings before sync ships | Settings |

## 2. EDMC-Canonn

Canonn, https://github.com/canonn-science/EDMC-Canonn. 7.8.2 (2026-11-28). Maintained.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Destination codex panel | On `StartJump` looks up the target system: per-category icons (biology, geology, Guardian, Thargoid, Tourist, Jumponium, Tritium hotspots, Green system), counts of bio and geo sites not yet logged, bodies unscanned per EDSM; data from Spansh `api/dump/{id64}`, EDSM `api-system-v1/stations`, Canonn `query/getSystemPoi` | missing; 3.6 plans knowledge-base markers on the map | yes, Top 15 item 14 | Next-jump card (Alerts, This system) |
| Nearest patrol and POI | Canonn patrols, Thargoid and Guardian sites, BGS systems, GMP and GEC POIs (`edastro.com/gec/json/all`), nearest by `StarPos`, copy to clipboard | missing | later: map markers in 3.6 cover the site lists; a "nearest" row is a small addition once the map exists | Galaxy map |
| Organic sample distance | After `ScanOrganic`, distance to the previous sample of the same genus from Status.json latitude, longitude and `PlanetRadius`, green when far enough | missing (3.9 lists sample distances as a tip) | yes, Top 15 item 1 | Live panel, Alerts |
| Hyperdiction banner | State machine on `StartJump`, `FSDJump` misjump and `Music` tracks `Unknown_Encounter`, `Combat_Unknown` | missing (no `Music` handler) | yes, small alert rule | Alerts |
| Target system scan state | `FSDTarget` colored red (not in Spansh), orange (partly scanned), green (fully scanned) | missing | later, part of the next-jump card | Next-jump card |
| `nearest` chat commands | Nearest station by service, economy, allegiance, commodity bought or sold; results from Canonn's cloud functions and Spansh service lists | missing | yes as a search box, not a chat command, Top 15 item 9 | Galaxy map search |
| Science reporting | Whitelisted journal events, codex entries, FSS signals, NHSS, Thargoid and Guardian kills, hyperdictions to the Canonn API | missing | later: one more opt-in sharing switch after EDDN, Inara and EDSM | Data and sync |
| Bearing tool | `canonn dest <lat> <lon>` shows bearing and distance from Status.json | missing | yes, Top 15 item 10 | Live panel |
| Canonn news row | `science.canonn.tech/feed.json` headlines | missing | no: Galnet is already in This system; a second feed adds noise | n/a |
| Guardian ruin and Architect forms | Pre-filled Google Forms | missing | no | n/a |
| Overlay output | Text to EDMCOverlay or edmcoverlay2 | missing | no (see section 5) | n/a |

## 3. EDMC-BioScan

Silarn, https://github.com/Silarn/EDMC-BioScan. 2.12.2 (2026-01-10). Maintained. Needs the ExploData plugin (shared SQLAlchemy database).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Species prediction | Genus, species and variant candidates with value ranges from `Scan` body properties, galactic region, nearby stars and nebulae; narrows on `SAASignalsFound` and `ScanOrganic` | missing | yes, Top 15 item 1 | Exobiology panel |
| Sample distance tracking | Required distance per genus and live minimum distance to earlier samples from Status.json; shown per genus on mapped planets even when not scanning | missing | yes, Top 15 item 1 | Live panel |
| Values | Per sample, system total, first-find bonus, codex markers (new to region, new to galaxy), bonus estimate from `WasFootfalled` and `WasLogged`, unsold value since the last sale or death | partial: exobiology state in 3.1, "unsold data" chore in 3.2 without an amount | yes, Top 15 items 1 and 2 | Exobiology panel, Tonight |
| Body list | Body type shorthand, signal count, gravity markers at 1 g and 2.7 g (no on-foot) | missing | yes, same panel | Exobiology panel |
| Waypoints | Compass heading and turn to incomplete species logged with the composition scanner | missing | later: surface navigation (item 10) makes this a follow-up | Live panel |
| Overlay and radar | Predictions, progress and a radar of samples drawn over the game | missing | no (see section 5) | n/a |
| Journal import | Background import of past journals into a database | done 3.1 (full replay) | n/a | n/a |

## 4. EDMC-Pioneer (and ExploData)

Silarn, https://github.com/Silarn/EDMC-Pioneer. 2.4.2 (2026-01-10). Maintained.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Body value estimate | Current and maximum value by scan state, first-discovered and first-mapped bonuses, efficiency bonus, terraform range, honk bonus on the main star; formulas from MattG's forum data | missing (3.5 alerts on valuable bodies without an amount) | yes, Top 15 item 2 | Exploration panel |
| System markers | Honked, fully scanned, fully mapped, nav beacon scanned, "none previously scanned" | partial: `Totals` counts bodies and first discoveries | yes, same panel | Exploration panel |
| Valuable body list | Bodies above a minimum, terraformable and previously scanned or mapped marks, bio signals | partial (alert only) | yes, same panel | Exploration panel |
| Unsold data | Value since the last sale, cleared on `Died`, lost and sold marks | partial ("unsold data" chore) | yes, Top 15 item 2 | Tonight |
| Footfall mark | `WasFootfalled` from `Scan` (2.3.0) | missing | yes, small, feeds exobiology bonus | Exploration panel |
| Text export per system | `pioneer_exports/<system>.txt` | missing | no | n/a |
| Overlay | Main star and targeted body values over the game | missing | no | n/a |

## 5. Overlays: EDMCOverlay and EDMC Modern Overlay

inorton/EDMCOverlay (1.0.6, 2022, unmaintained) and SweetJonnySauce/EDMCModernOverlay (0.9.2, 2026-09-09, maintained). Both draw a transparent topmost window over the game and take JSON over local TCP.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Text and shapes over the game window | Legacy 1280x960 canvas scaled to the game window, groups per plugin, profiles by vehicle, controller UI, chat commands | missing; section 6 as written excludes anything that touches the game screen | later, owner decision: a small always-on-top window that shows the current alert does not touch the game process or read the screen, but it is a departure from the plain-window product; if adopted, keep it to one line of text | Alerts |
| SteamVR standalone mode | Overlay as a VR window | missing | no | n/a |
| Plugin API | `send_message`, `send_shape`, `send_raw` | missing | no | n/a |

## 6. EDMC-ExplorationLogger (not found) and EDMC-ExplorerLite

No repository named ExplorationLogger or Exploration Logger exists on GitHub, in the EDCD plugin wiki list or in the EDMC Plugin Registry (34 entries). The closest maintained equivalent is dwomble/EDMC-ExplorerLite (2.0.1, 2026-10-19).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Honk recommendation | Says whether a system is worth the discovery scan | missing | later: folds into item 14 once EDSM or Spansh body counts are shown for the target | Next-jump card |
| FSS and DSS worth marks | Cartography and biology value per body | missing | yes, Top 15 item 2 | Exploration panel |
| History with sold and pending totals | Browsable exploration history | partial (`Totals`) | yes, item 12 | Session ledger |
| Surface mining predictions | Optional (events not named) | missing | later | Mining |

## 7. EDMC-Massacres

CMDR-WDX, https://github.com/CMDR-WDX/EDMC-Massacres. 2.0.5 (2023-04-15), pushed 2026-11 without a release. Works, little maintenance.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Stacking table | Kills required per mission giver, summed over that faction's massacre missions (`MissionAccepted` with `Name` starting `Mission_Massacre`, `TargetFaction`, `KillCount`) | missing; 3.1 keeps missions, 3.5 warns on expiry | yes, Top 15 item 7 | Missions view, Tonight fight card |
| Reward and wing share | Reward per giver, wing-shareable part from `Wing` | missing | yes | Missions view |
| Delta to the top stack | Kills a lower giver still needs to match the highest | missing | yes | Missions view |
| Mission count N/20 | Active massacre missions against the cap | missing | yes, small | Missions view |
| Mixed-target warning | Missions across more than one target faction, type or system | missing | yes | Missions view |
| Backfill from `Missions` | Reads recent journals for `MissionAccepted` | done 3.1 | n/a | n/a |
| Actual kills | Not counted (open TODO) | missing | yes: count `Bounty` with `VictimFaction` equal to the target faction | Missions view |

## 8. BGS-Tally

aussig, https://github.com/aussig/BGS-Tally. 5.6.1 (2026-09-12), 5.7.0-a1 (2026-11-19). Maintained.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Per-tick faction tally | Influence from `MissionCompleted` FactionEffects by level, trade purchase and profit by stock and demand (`MarketBuy`, `MarketSell`), bounty vouchers and combat bonds (`RedeemVoucher`, `Bounty`, `FactionKillBond`), exploration and organic data sold, mission fails, murders (`CommitCrime`), ground and space CZ wins with side objectives, megaship scenarios, search and rescue | missing; 3.4 tells the faction story but not what you did for it | yes, Top 15 item 15 | This system ("your work here"), BGS view |
| Tick detection | CMDR Zoy's Tick Detector, overlay warnings for predicted and passed ticks | missing | yes, with the tally | This system |
| Thargoid war tally | Evacuations, reactivations, kills by vessel type, S&R items | missing | no for now: no active war front to tally in game 4.5 (whether Frontier reopens one is unverified); keep Thargoid systems as a danger tip (3.9) | n/a |
| Powerplay merits per tick | `PowerplayMerits` per tick, reset on power change | partial: state keeps `TotalMerits` only | yes, Top 15 item 13 | Powerplay card |
| Colonisation plan and progress | Builds per system with tier, cost, pad, economy; required, delivered and remaining per commodity from `ColonisationConstructionDepot`; carrier cargo from cAPI `/fleetcarrier`; Raven Colonial sync; Inara commodity links; a markets finder (5.7.0-a1) | missing; 3.7 lists colonisation only as a guide | yes, Top 15 item 5 (Raven Colonial sync later) | Projects view, Tonight |
| CMDR target tracking | Records other players from `ShipTargeted`, `Friends`, `Interdicted`, `ReceiveText`, `WingInvite`, `Died`; Inara lookup; Discord posting | missing | no: other players' data, hosted lookups, and Solo is the baseline (section 6) | n/a |
| Fleet carrier window | Finances, capacity, services, cargo orders, locker, itinerary, stored ships and modules, Spansh carrier router with next system to clipboard | partial: `CarrierStats` stored, no view | yes, Top 15 item 8 | Carrier card |
| Discord webhooks | BGS, TW, carrier market, carrier jumps, CMDR and Powerplay posts; edit in place within a tick | missing | later: a user's own webhook is a sharing switch like the others; after sync (3.10) | Data and sync |
| API to BGS servers | OpenAPI `discovery`, `activities`, `events`, `objectives` for squadron servers | missing | no: squadron tooling | n/a |
| Overlay | Tick, activity panel, TW bar, CZ mis-target warning, colonisation needs at the docked market | missing | no (section 5) | n/a |

## 9. Materials plugins (none widely used)

No EDMC plugin named EDMC-Materials or EDMC-MaterialHelper exists; the registry has no materials entry. What exists: WaferMouse/L3-37 (materials helper view, abandoned 2023), factabulous/matgrindr (2019), kitlaan/edmc-mats-farming (2025-10-05), majorxp00/EDMC-Engineering (0.7.0, 2026-10-09, uploads to an invite-only planner).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Farming site yields | Material types and counts collected at known sites (Jameson crash site, Dav's Hope, crystal shards, brain trees, HGE) | partial: 3.3 has material sources with coordinates | later: show what you picked up at a site last time (`MaterialCollected` while at a known coordinate) | Engineering sources |
| Blueprint cost simulation with trades | Pick blueprints, simulate trader swaps | planned 3.3.1 | yes, planned | Engineering wishlist |
| Upload to a remote planner | Engineering events to ed.golegend.com | missing | no: hosted service | n/a |

## 10. EDMC-Screenshot

NoFoolLikeOne, https://github.com/NoFoolLikeOne/EDMC-Screenshot. 7.1.0 (2026-01-06). Maintained. Windows.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Convert and rename | `Screenshot` event (`Filename`, `System`, `Body`, `Width`, `Height`): BMP to PNG, masks with SYSTEM, BODY, CMDR, sequence and DATE tokens, folder per system, `HighRes_` prefix, delete original after 60 s | missing; section 6 as written excludes files outside the journal folder | later, owner decision: the screenshot folder is the player's own Pictures folder, the write is a new file and the original can be kept; if rule 6 is amended, this is a day of work | Settings, Screenshots |
| Timer mode | Sends F10 every second while the game is in front | missing | no: keystroke injection | n/a |
| Crop by panel | Crop presets by `GuiFocus`, Thargoid scan crop on `MaterialCollected` or `Music` | missing | no | n/a |

## 11. ED Recon (EDR)

lekeno, https://github.com/lekeno/edr, https://edrecon.com. 3.4.2 (2026-06-13). Maintained. Uses its own server, Inara, EDSM and Spansh; no cAPI.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Commander intel | Karma, outlaw warnings, sitreps and NOTAMs per system, CmdrDex tags, squadron dex | missing | no: other players' data on a hosted server; Solo baseline | n/a |
| Service search | `!if`, `!raw`, `!enc`, `!man`, `!htb`, `!gtb`, `!staging`, `!offbeat`, `!rrr`, `!parking` with results to the clipboard | missing | yes, Top 15 item 9 (Spansh stations search instead of the EDR server) | Galaxy map search |
| Material likelihood on arrival | HGE material odds from the system's BGS states; `!search <material>` best farming spot | partial: 3.3 has the HGE faction-state table and sources | yes, small: say on arrival which HGE materials the current states favor | This system, Alerts |
| Raw materials on body approach | Materials above the galactic median density, profile-driven (`!materials fsd`) | partial: `Scan` materials are stored | later: "this body has Polonium at 2x median" on `ApproachBody` | Alerts |
| Odyssey material assessment | B/U/X/E scores for blueprints, upgrades, trade value, unlocks; `!eval backpack` | partial: suits and locker in 3.1, on-foot engineers in 3.3 | later | On foot view |
| Planet POI navigation and pad location | `!nav <lat> <lon>`, docking pad position for Coriolis, Orbis and carriers | missing | yes, Top 15 items 10 and 11 | Live panel, Alerts |
| Limpet restock reminder | On leaving a station without limpets for the fitted controllers | missing | yes, small rule inside item 6 | Alerts |
| Mining stats | `ProspectedAsteroid`, `MiningRefined` guidance | partial: `mined_tons` total | yes, Top 15 item 6 | Mining card |
| Exobiology | System suitability on jump, per-planet genera, species tracker with distance and heading | missing | yes, item 1 | Exobiology panel |
| Route HUD and Spansh journey | `NavRoute`: scoopable stars, dangerous star prefixes, jumps and distance left, ETA; `!journey` Spansh routes with auto-advance and clipboard | partial: NavRoute.json read, dangerous-star alert; 3.6 plans the route on the map | yes, Top 15 item 4 | Journey card |
| Ship locations | `!ship <name>` with transfer ETA | done 3.1 (fleet with stored positions) | n/a | n/a |
| Power priority check | `!eval power` from `Loadout` | missing | later, with the loadout builder (3.8) | Loadouts |
| Carrier flight plan posts | Discord embed on `CarrierJumpRequest` | missing | later (Discord switch) | Data and sync |
| Discord chat relay | In-game chat channels to webhooks and back | missing | no: wing and group features are out (section 6) | n/a |
| Audio cues | Per-event-type sounds instead of speech | partial: spoken alerts | later: a short cue per severity as the quiet alternative to speech | Alerts settings |

## 12. Spansh routing plugins

CMDR-Kiel42/EDMC_SpanshRouter (archived 2025-03), norohind fork (pushed 2026-03), dwomble/EDMC-NeutronDancer (4.0.0, 2026-12-04), wuuthradd/EDMC-SpanshTools (1.1.2, 2026-07-16), Silarn/EDMC-NavRoute (1.3.0, 2025-12-24), Fenris159/EDMC_GalaxyGPS (1.5.3, 2026-02-19), inutt Route Scoop (7.4.0, 2026-10-12).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Import or plot a Spansh route | CSV import ("System Name" column) or plot through the Spansh API with the current ship's range; neutron, galaxy, Road to Riches, Exomastery, trade, tourist, carrier and engineering routers | missing | yes, Top 15 item 4 | Journey card, Galaxy map |
| Next waypoint to clipboard | On `FSDJump` reaching a waypoint, copy the next system | missing | yes (a clipboard write is not input automation) | Journey card |
| Remaining jumps, distance, LY per hour | Progress tooltip | missing | yes | Journey card |
| Fuel and supercharge warnings | Refuel and restock warnings, scoop stars along the route (Route Scoop) | partial: low fuel alert | yes | Journey card, Alerts |
| Off-route detection | NavRoute vs plotted route | missing | later | Journey card |
| Carrier routing through cAPI | GalaxyGPS: carrier location, fuel, cargo via cAPI, CSV export | partial (cAPI planned) | later, with item 8 | Carrier card |

## 13. Other maintained EDMC plugins

One line each; details in the sources.

| Plugin | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| bgol/LandingPad (2.6.0, 2026-10-11) | Assigned pad drawn on a station or carrier layout from `DockingGranted` | partial: alert names the pad number | yes, Top 15 item 11 | Alerts, Live panel |
| R4m8o/HabZone-edmc6 | Habitable zone ranges after scanning the main star | missing | no: the FSS shows the zone in game | n/a |
| Thurion/DistanceCalc (2025-12-16) | Distance to up to three fixed systems after each jump | missing | later: bookmarks on the map (3.6) | Galaxy map |
| alby666/EDMC-PowerPlayProgress (0.9.17, 2026-10-16) | Merits by system and activity between docks, commodity collections and deliveries | partial (total merits) | yes, Top 15 item 13 | Powerplay card |
| Fumlop/EDRhinoSpotter (7.2.0, 2026-12-04) | Surface mining rig helper for the Rhino: deposit bookmarks, SRV minimap, tons mined | missing | later: surface mining arrived in 4.4; a rig timer and deposit list is a mining follow-up | Mining card |
| SweetJonnySauce/EDMC-Mining-Analytics (1.2.0, 2026-05-02) | Tons per hour, refinements per minute, limpets, prospecting histograms, Discord run summaries | partial | yes, item 6 | Mining card |
| Balvald/ArtemisScannerTracker (0.3.4, 2026-07-03) | Exobiology progress, sold and unsold values, range and bearing to earlier samples | missing | yes, item 1 | Exobiology panel |
| SayakMukhopadhyay/EDMC-Discord-Presence | Discord Rich Presence of the current location | missing | no | n/a |
| Thurion/EDSM-RSE-for-EDMC (2024-06) | Nearby EDSM systems without coordinates | missing | no: explorer-specialist | n/a |
| anthonylangsworth/FCMS (2025-12-24) | Carrier jumps to fleetcarrier.space and a squadron Discord | missing | later (Discord switch) | Data and sync |
| VAKazakov/EDMC-Triumvirate (2026-12) | Squadron science and SOS reporting, Discord presence | missing | no: squadron tooling | n/a |
| SweetJonnySauce/EDMC-LogEventMiner (1.5.0, 2026-02-21) | Writes filtered journal events to files | missing | later: a "save these events to a file" debug export for bug reports | Settings |
| Registry: EDMC-ServerStatus | Frontier server status from cAPI | missing | later, small, with cAPI (3.10.4) | Data and sync |
| DlljsCodes/exploration-progress (2024-08) | Percent travelled from origin to destination | missing | yes, inside item 4 | Journey card |

## 14. EDDiscovery

EDDiscovery, https://github.com/EDDiscovery/EDDiscovery. 20.1.1 (2026-12-17), roughly monthly releases. Maintained. The README notes (dated 26/11/26) that core parts are now private; the top-level repo, wiki and releases stay public. Windows, C# WinForms; Linux under Mono with gaps.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| History and journal grids | Every event with search prefixes (`system:`, `body:`, `station:`), event filters, notes, bookmarks, marks, CSV export, raw JSON | partial: full replay into state; no browsable event timeline stated in PLAN.md | later: a searchable timeline is useful for "when did I last visit X" | History view (new) |
| Local star database | Spansh or EDSM galaxy dumps in SQLite, region selection | planned 3.6 (later: CI-built bubble dataset) | yes, planned | Galaxy map |
| 3D map, local 3D map, 2D maps | Travel history, bookmarks, routes, GEC and nebulae lists, EDAstro overlays, saved cameras | planned 3.6 | yes, planned | Galaxy map |
| Route panel, Spansh routers, Expedition lists, Route Tracker | Own direct-line router over the local DB, Spansh API routers, ordered waypoint lists with per-leg distances, import CSV/JSON | partial: 3.6 plans distance and jumps from here | yes: Spansh routes now (item 4); an own router after the local dataset exists | Journey card, Galaxy map |
| Scan panel | Graphical system view: stars, planets, moons, rings, barycentres, habitable zone, body status icons, materials, FSS signals, value threshold | partial: scanned bodies stored (3.1), no system drawing | yes: a body list with icons in This system; a drawn orbit view is later | This system |
| Estimated Values panel | Per-body current, mapped, first-mapped values from Spansh or EDSM | missing | yes, item 2 | Exploration panel |
| Surveyor panel | Bodies worth scanning with saved searches, FSS signal matching, route steps, voice announcements | missing | yes, items 2 and 3 | Exploration panel, Alerts |
| Search Scans, Discoveries, Search Stars, Search Materials | Expression queries over scan history; distance searches; where a material was found | missing | no (expression language); the material search is covered by item 9 and 3.3 sources | n/a |
| Organics panel | Exobiology in progress and history with estimated total | partial | yes, item 1 | Exobiology panel |
| Mining Overlay | Session detection, limpets, prospectors, asteroids cracked, per-material refined counts, content histograms, CSV | missing | yes, item 6 | Mining card |
| Materials, Commodities, Micro Resources with Wanted list; Material Trader planner | Shopping list from Engineering and Synthesis, trader swap planning with negative warnings | planned 3.3.1 | yes, planned | Engineering wishlist |
| Engineering and Engineers panels | All recipes with Wanted, Max, Available, shopping list; engineer-centric view with unlocks | done 3.3 (engineers, costs, coverage); wishlist planned | yes, planned | Engineering |
| Synthesis panel | Synthesis recipes with Wanted and Available | missing | later: synthesis table in `kb/` and a row in the wishlist (FSD injection, limpets, AFMU refills are the ones players need) | Engineering |
| Ships/Load Out panel | Owned ships, module grid with engineering, power distributor and priorities with usage bars, EDSY and Coriolis export, SLEF read and write | planned 3.8 | yes, planned | Loadouts |
| Shipyard and Outfitting panels | Ships and modules seen at every visited station, with distance | partial: Outfitting.json and Shipyard.json are read; keeping a per-station history is not stated | yes, small: remember what each visited station stocked so "where did I see a 6A fuel scoop" has an answer | Loadouts, Galaxy map |
| Market Data panel | Prices at any stored station, two-station profit compare | missing | later: trade guide (3.7) | Activities |
| Spansh Stations panel | Station search by type, commodities, services, economy, ships, modules | missing | yes, item 9 | Galaxy map search |
| Suits and Weapons | Owned suits, mods, loadouts | done 3.1 | n/a | n/a |
| Missions panel and overlay | Current and past missions with factions, expiry, cargo, totals | done 3.1 (current); past missions unverified | later | Missions view |
| Ledger panel | Credits and debits per event, filters, Excel | partial: `Totals` has bounties, bonds, exploration sold, traded profit | yes, item 12 | Session ledger |
| Statistics panel | Travel, scans, per-ship distance, in-game statistics | done 3.1 | n/a | n/a |
| Combat panel | Campaign windows (since dock, today, 7 days): kills, rewards, crimes, deaths, faction kills | partial | yes, item 12 | Session ledger |
| Factions panel | Every faction you interacted with: missions, trades, bounties and bonds, systems | partial (3.4 story) | yes, item 15 | BGS view |
| Powerplay Merits panel | Merits by cycle, session or system | partial | yes, item 13 | Powerplay card |
| Carrier and Squadron panels | Carrier state from journal plus cAPI; squadron carrier and member tabs | partial | yes, item 8 (squadron later) | Carrier card |
| Colonisation panel | Colonised systems visited, per-station required, provided, deposited, remaining, percent | missing | yes, item 5 | Projects view |
| System Information panel | Selected system, credits, notes, counts, target, ship, mode; EDSM, Inara and Spansh buttons | done 3.4 | n/a | n/a |
| Bookmarks, Notes, Captain's Log | System, region and planet bookmarks with lat/lon, tags, notes, diary | missing | later: bookmarks and notes on the map (3.6) | Galaxy map |
| Screenshots | Watch folder, convert, rename, crop, two outputs | missing | later (section 10 decision) | Settings |
| Compass, Travel and Docking overlays | Lat/lon navigation with glide slope; destination strip; assigned pad on a layout | missing | yes, items 10 and 11 | Live panel |
| EDSM, Spansh, Inara, EDDN, IGAU, EDAstro, Canonn | Uploads and lookups; embedded web panels | planned 3.10 | yes, planned; IGAU's function moved into EDMC core and Canonn is an opt-in | Data and sync |
| Actions language and add-on packs | Scripts on journal events; voice output pack; voice control (speech recognition sending keys); key pack; OBS text files; sound per event | partial: spoken alerts (3.5) | no for scripting and voice control (keyboard); later for "write the last alert to a text file" for OBS users | Alerts settings |
| EDD Web Server | Browser pages for history, scan image, status buttons, missions, chat; sends keys to the game | partial: local API and browser fallback (3.1) | later: an opt-in LAN mode with a token for a tablet view; never the key-sending part | Settings |
| DLL and Python plugins | Panels and callbacks from external code | missing | no: local API | n/a |
| Bindings panel | Editor for `.binds` files | missing | no: game config files | n/a |
| Themes, grids, splitters, profiles | Fully custom layouts and colors | missing | no: rule 4 (plain interface) | n/a |
| Trilateration | Compute positions from map distances | missing | no | n/a |

## 15. EDDLite

EDDiscovery, https://github.com/EDDiscovery/EDDLite. 3.3.0 (2025-05-01), code pushed 2026-11 without a release. The EDD journal reader and uploaders without the database, maps or panels.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Uploads only | Inara, EDSM, EDDN, IGAU, EDAstro; per-commander keys | planned 3.10 | yes, planned | Data and sync |
| Quick links | EDSM, Inara, Spansh for the current system; Coriolis and EDSY for the ship | partial | yes, small | This system |
| Screenshot converter | Same as EDD | missing | later (section 10) | Settings |
| Minimal footprint | Under 1 MB on disk, under 50 MB RAM, no local history | n/a | no: our value is the remembered history | n/a |

## 16. EDHM and EDHM_UI

psychicEgg/EDHM and BlueMystical/EDHM_UI. 3.0.76 (2026-12-15), a fix within days of each game update. Maintained.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| HUD recoloring | 3Dmigoto shader interception installed into the game folder, `GraphicsConfiguration.xml` color matrix, theme library | missing | no: edits game files and intercepts rendering (rule 1, section 6) | n/a |
| Theme sharing | Import and export zips | missing | no | n/a |

## 17. Cmdr's Toolbox (shut down) and Wanderer's Toolbox

Cmdr's Toolbox was a website (cmdrs-toolbox.com, now HTTP 404), not a desktop app, and read no journal. Archived HTML lives at MortenHectorDalhoff/CMDRs-Toolbox. Wanderer's Toolbox (wanderer-toolbox.com) restores and extends it.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Multi-stop route optimizer | Up to seven systems ordered exhaustively, presets for engineers and material sites, EDSM coordinates | missing | yes, small: order a tour of the engineers or sources a wishlist needs (EDOMH has the same, section 24) | Engineering, Galaxy map |
| Carrier fuel finder | Hard-coded tritium hotspot list sorted by distance (purpose inferred from file names, unverified) | missing | later, with item 8 | Carrier card |
| Carrier upkeep calculator | Upfront cost, weekly upkeep by service state, projections | missing | later, with item 8 | Carrier card |
| Material "where to get" table | Static table with YouTube guides | done 3.3 | n/a | n/a |
| Guides | Rank grinds, engineering unlock order, Guardian unlocks, mining, exploration | planned 3.7 | yes, planned | Activities |

## 18. Elite Observatory Core

Xjph, https://github.com/Xjph/ObservatoryCore, https://observatory.xjph.net. 1.5.2 (2026-10-01); 2.0 with native Linux announced. Maintained. Windows, .NET 8.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Journal, Status.json and Cargo.json watchers; other companion files on their events; Read All; pre-read of the last two journals | Core | done 3.1 | n/a | n/a |
| Notification popup | Separate popup window: monitor and corner choice, scale, duration, transparency, test button; does not steal game focus | partial: toasts inside the app window | yes: a popup that can sit on a second monitor or a corner of the game monitor is the plain-window answer to overlays | Alerts settings |
| Native voice and chime | Windows TTS with rate and voice; chime as the quiet option; duplicate suppression | partial: voice with threshold and speed (3.5) | yes, small: chime option and duplicate suppression | Alerts settings |
| Notification routing | Each plugin chooses popup, voice, notifier plugins or any mix; persistent notifications updated in place | partial: three severities | yes: per-rule switches are already planned (3.5); add "update in place" for live values such as sample distance | Alerts |
| Export | Current grid to CSV or XLSX | missing | later, small | Views |
| Plugin host and `.eop` packages | Worker and notifier plugins, settings UI, inter-plugin messages | missing | no (local API) | n/a |
| Themes | Light, dark, `.eot` files | partial (three looks) | n/a | n/a |
| Herald (Patreon) | Azure or OpenAI-compatible neural voices with SSML and a local cache | partial (Windows voice) | later: an optional free neural voice (Microsoft Edge TTS, as EDCoPilot uses) with a cache; cloud keys stay opt-in | Alerts settings |
| Photographer | `Screenshot` event plus Status.json tokens, resize, caption, watermark, EXIF | missing | later (section 10) | Settings |
| Communicator | Chat log from `ReceiveText` and `SendText` with per-channel notify | missing | no | n/a |

## 19. Observatory Explorer (bundled)

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Default criteria on `Scan`, `ScanBaryCentre`, `FSSBodySignals`, `CodexEntry` | Landable and terraformable, ringed landable, landable with atmosphere, landable over 3 g, landable over 18,000 km radius, high-value body (ELW, WW, AW, terraformable, with undiscovered and unmapped prefixes), close orbit, shepherd moon, close ring or belt proximity, diverse life (over 7 bio signals), wide ring, small object under 300 km, eccentric orbit over 0.9, nested moon, fast rotation under 8 h, fast orbit, close and colliding binaries, 5 of 6 or all premium boost materials, all surface materials, uncommon secondary star, new codex entry | partial: "valuable bodies" and codex alerts in 3.5 | yes, Top 15 item 3 | Alerts rules in `kb/` |
| Custom criteria | Lua file with per-event blocks and helpers | missing | later: alert rules as user-editable YAML with journal conditions (3.9 already describes condition-driven cards) | `kb/` rules |
| Only current system | Clears the grid on jump | n/a | n/a | n/a |

## 20. Observatory Botanist (bundled)

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Sampler status | `SAASignalsFound` bio count per body, `ScanOrganic` Log, Sample and Analyse, haversine distance to samples 1 and 2 using Status.json `PlanetRadius`, colony range per genus (100 m default), persistent notification updated live | missing | yes, item 1 | Live panel |
| Grid | Body, bio total, species, analysed, colony distance | missing | yes, item 1 | Exobiology panel |

## 21. Evaluator, BioInsights, GeoPredictor, Signal Monitor (MattG and mcmuttons)

Evaluator 1.3.444 and BioInsights 1.3.444 (2026-09-22, no public repo, downloads at edjp.colacube.net); GeoPredictor 2.3.0 (2025-06-16).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Evaluator | Current and potential value per body, which bodies to map, mapping order, efficient in-system route, system total, notifications (formulas unverified) | missing | yes, item 2 | Exploration panel |
| BioInsights | Genus, species and variant prediction at FSS, confirmed on DSS and sampling, base values, body range narrowing, new-codex marks | missing | yes, item 1 | Exobiology panel |
| GeoPredictor | Predicted geological signal types per body, new-to-codex marks per region | missing | later: geology pays little; codex completionists only | Exploration panel |
| Signal Monitor | Notable stellar phenomena, unregistered comms beacons, listening posts from `FSSSignalDiscovered` | missing | yes, small rule inside item 3 | Alerts |
| Telegram notifier | Notifications to a Telegram bot | missing | no | n/a |

## 22. fredjk-gh suite: Aggregator, Archivist, Fleet Commander, Helm, Prospector, Stat Scanner

https://github.com/fredjk-gh/ObservatoryPlugins. 1.5.1 (2026-11-28). Maintained.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Aggregator | All plugins' notifications grouped per body with icons (undiscovered, all scanned, scoopable, high value, landable, bio and geo counts) and an interest checklist auto-completed on DSS or landing | missing | later: once items 1 to 3 exist, a per-body summary row is the natural view | Exploration panel |
| Archivist | Own exploration history per commander, search, resend; Spansh system fetch for unvisited systems; revisit notice on arrival | partial: 3.4 uses EDSM for other systems; visited systems stored | later: "you were here on <date>, scanned 8 of 12 bodies" on arrival is small and good | This system |
| Fleet Commander | Tritium, capacity and balance from `CarrierStats`; countdown from `CarrierJumpRequest` `DepartureTime`; cooldown; new-jump-possible notice with next route system to clipboard; Spansh carrier router; EDAstro fuel estimate; funds warning at about 30 days of upkeep; pop-out timer | partial | yes, item 8 | Carrier card |
| Helm | Cards: commander, system, planet, route, ship, cargo, prospectors; low fuel with scoopable stars; neutron refuel stars within a distance; high gravity icon on approach and warning on landing; limpet reminder on undock; commodity watch with ring candidates at FSS and hotspots at DSS; incomplete undiscovered-system warning; Spansh and Inara links | partial: fuel and high-gravity items are in 3.5 and 3.9 | yes: the limpet, ring candidate and hotspot rules go into item 6; refuel stars into item 4 | Mining card, Journey card |
| Prospector (now in Helm) | Commodity watch list, `ProspectedAsteroid` results, core alerts, cargo and limpets from Cargo.json, session stats | missing | yes, item 6 | Mining card |
| Stat Scanner | Scans compared with EDAstro galactic record files and personal bests | missing | no: explorer-specialist; the data download is large | n/a |

## 23. EDEngineer

msarilar, https://github.com/msarilar/EDEngineer. 1.1.6.26 (2023-03-18); repository archived 2025-07-04. Not maintained; data stops at 2023.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Inventory and blueprint grid | Materials, data and cargo from `Materials`, `MaterialCollected`, `EngineerCraft`, `MaterialTrade`, `TechnologyBroker`, `Synthesis`, `ShipLocker`, `BackpackChange` and others; "can craft" count per blueprint (minimum over ingredients), progress percent, filters | partial: 3.3 has costs and coverage; counts per blueprint not stated | yes, small: show "you can roll this N times" next to each blueprint | Engineering |
| Favorites with a toast when craftable | Windows toast, optional voice | missing | yes, small alert rule once the wishlist (3.3.1) exists | Alerts |
| Shopping list | Blueprint counts summed, editable through the API | planned 3.3.1 | yes, planned | Engineering wishlist |
| Thresholds | Per-material warning levels | partial: full-store alert (3.5) | later: per-material "below N" for the ones a wishlist needs | Engineering |
| Transparent overlay with hotkey | Window over the game, Ctrl+F10 | missing | no (overlay); hotkey later only if section 6 is amended | n/a |
| Local API | Suave server on 44405: inventory, blueprints, shopping list in JSON, XML or CSV | done 3.1 (local API) | n/a | n/a |
| Multi-commander | Per-commander state | unverified in ours | later | Settings |

## 24. ED Odyssey Materials Helper (EDOMH)

jixxed, https://github.com/jixxed/ed-odyssey-materials-helper, https://edomh.nl. 3.17.1 (2026-12-17), near-weekly releases. Maintained. Java, Windows, Linux and macOS. The most feature-rich tool in this sweep.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Odyssey materials overview | Goods, assets and data with relevance colors (used in a blueprint, unlock only, unused), backpack plus ship totals, Solo mode, "most recently found in" | partial: locker and backpack in 3.1 | yes, small: relevance per item from the suit and weapon blueprint tables | On foot view |
| Horizons materials with nearest trader, broker and spawn sites | Distances in ly and ls, daily data, brain trees, crystal shards, crashed ships, sensor sites | done 3.3 (sources with coordinates); trader rates planned 3.3.1 | n/a | n/a |
| HGE log | Personal log of scanned and visited high grade emissions with despawn timers, faction states, expected vs collected materials | partial: HGE alert and faction-state table | yes, small: show `TimeRemaining` and the expected materials for the system's states when an HGE is found | Alerts, This system |
| Engineers with pin planner and shortest path | Unlock prerequisites, pinned blueprint, distance, Colonia filter; "shortest travel path" through the engineers a wishlist needs | done 3.3 (engineers); path ordering missing | yes, small addition to 3.3.2 "finish this ship": order the engineer visits | Engineering |
| Wishlists | Multiple lists, priorities, experimental effects, craftable, trade and missing states, trade suggestions, synthesis entries | planned 3.3.1 | yes, planned | Engineering wishlist |
| Import and export | EDSY, Coriolis, SLEF, clipboard paste preview, `edomh://` links, shortlinks | planned 3.8 (SLEF) | yes, planned; shortlinks no (hosted) | Loadouts |
| Suit and weapon loadout editor | Current and target grades, modifications, stats | missing; 3.3 covers on-foot engineers, not suit builds | later: on-foot wishlist entries (suit grade 5 with two mods) | Engineering |
| Ship editor | Full build stats including SCO profile, validation, pre-engineered modules | planned 3.8 | yes, planned | Loadouts |
| Trade tab | Player-to-player material exchange with offers, bids and chat (operator unverified) | missing | no: hosted service (section 6) | n/a |
| Bartender calculator | Odyssey material barter math | missing | later | On foot view |
| Powerplay tab | Modules by rank with reward percent, perks, merits progress, barter prices | planned 3.3.4 | yes, planned; add merits progress (item 13) | Powerplay card |
| Colonisation tab | Projects from colonisation events after docking at a depot: required, delivered, to collect, to deliver; carrier stock; search and sort | missing | yes, item 5 | Projects view |
| Permits tab | Permits held, requirements, locations; traders and brokers respect permits | missing | later, small: record `PermitsAwarded` from `MissionCompleted` and use them in nearest searches | Commander state |
| Community goals tab | Current and past CGs, personal progress, band prediction, nearby sellers | planned 3.4 (CG cards) | yes, planned; band prediction later | This system |
| Commander stats | Credits, ARX, ranks, reputations | done 3.1 | n/a | n/a |
| Fleet carrier via cAPI | Stock, orders, fuel, debt, decommission | planned 3.10.4 | yes, item 8 | Carrier card |
| Augmented reality overlay | OCR of dataports and bartender screens with Tesseract, colors entries by relevance | missing | no: reads the game screen (rule 1) | n/a |
| EDDN sharing | Powerplay, outfitting V3, ScanOrganic schemas, signed messages | planned 3.10.1 | yes, planned | Data and sync |
| cAPI through a URL scheme | `edomh://` callback, endpoint health indicators, auto-disable on errors | planned 3.10.4 (relay page) | yes: copy the endpoint health indicator idea | Data and sync |
| Notifications and sounds | Per-notification enable, custom files | partial | later | Alerts settings |

## 25. Elite Log Agent

DarkWanderer, https://github.com/DarkWanderer/Elite-Log-Agent. 2.0.0 (2021-10-03), archived 2022-03-20, "PROJECT SUSPENDED".

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Uploads | Inara (33 events), EDSM (everything minus the discard list, batches of 100 per minute), EDDN (journal, commodity, shipyard, outfitting from the companion files, events older than 10 minutes dropped) | planned 3.10 | yes, planned; the 10-minute staleness rule is worth copying | Data and sync |
| Tray and autostart | HKCU Run key, tray icon, error toasts | missing | later, packaging (3.12) | Packaging |
| Multiple accounts | Detects the commander per journal | unverified in ours | later | Settings |

## 26. SrvSurvey

njthomson, https://github.com/njthomson/SrvSurvey. 2.0.95.75 (2026-12-12), weekly releases. Maintained. Windows, .NET 10. Almost every feature is an overlay window anchored to the game window and hidden when the game loses focus.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Exobiology | Predictions with reward bars at FSS, per-body markers for never-scanned species, sample distance and direction, exclusion circles, Canonn prior scans, flight guidance in orbital cruise, chat trackers | missing | yes, item 1 (as a panel, not an overlay) | Exobiology panel |
| Guardian sites | Survey tools, aiming grid, item and relic tower recording, "All Guardian Sites" table by distance, Ram Tah logs | missing | sites table yes, small, for the tech broker path (3.3.3: nearest site for Guardian materials); survey tooling no | Engineering, Galaxy map |
| Human settlement maps | Building and POI maps for all settlement types, foot CZ check-points, massacre kill tracking | missing | no for maps (large asset set, overlay use); kill tracking yes, item 7 | Missions view |
| Exploration | Extended FSS info, Galaxy Map Preview and FSD Jump Info from EDSM (discovery, traffic, body count, scoopable, neutron), gravity warning, Green Gas Giant detector | partial: dangerous star and high-gravity alerts | yes, items 2 and 14 | Exploration panel, next-jump card |
| Route following | Spansh ship and carrier routes, next system copied by key chord, journey tracking | missing | yes, item 4 (clipboard button, no key chords) | Journey card |
| Searching space | Spherical and boxel searches | missing | no | n/a |
| Codex Bingo | Every scanned item by region, import from Canonn Challenge | missing | later | Exploration panel |
| Colonisation | Projects pushed to Raven Colonial, shopping overlay in markets with Need, carrier and ship columns, linked carriers (journals do not expose carrier cargo), Colonisation System Update Tool | missing | yes, item 5; Raven Colonial sync later | Projects view |
| Rhino rig tracker and carrier jump timer | Six rig positions with ready and too-close colors; carrier jump status | missing | later (rigs), yes (timer, item 8) | Mining card, Carrier card |
| Ground target tracking | Distance and heading arrow to a lat/lon, glide fill cue | missing | yes, item 10 | Live panel |
| Old Journal Processor | Rescans all journals | done 3.1 | n/a | n/a |
| Inara uploads | Opt-in (2026-08) | planned 3.10.2 | yes, planned | Data and sync |
| Multi-boxing, VR overlays, key chords on controllers | Overlay plumbing | missing | no | n/a |

## 27. Other Odyssey companion apps: EDEXO, Elite Nexus, EDLD, ICARUS Terminal

No project named "Odyssey Companion" exists. These four are the credible standalone desktop companions found: bahuckel/EDEXO (1.4.7, 2026-12-16), uruskan/EliteNexus (0.9.0-beta.7, 2026-12-09, Rust), indevlin/EDLD (2026-12-14, Python), iaincollins/icarus (0.23.0 hotfix 2026-04-07, light maintenance).

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| EDEXO exobiology with calibrated per-species chance, "worth the trip" ranking, encyclopedia | From FSS data; own API, Spansh, EDSM, Canonn | missing | yes, item 1 | Exobiology panel |
| EDEXO Boxels screen (predict unflown systems) | Own API | missing | no | n/a |
| EDEXO colonisation hauling planner across journal, Spansh and Inara markets | Finds where to buy depot needs | missing | yes, inside item 5 | Projects view |
| EDEXO click-through HUD panels | Overlay | missing | no | n/a |
| Elite Nexus market database fed by an EDDN listener | Live prices from the EDDN relay | missing | no: Spansh covers prices without running a relay client | n/a |
| Elite Nexus AI co-pilot (Gemini, Claude, local) | Opt-in | planned 3.11 | yes, planned | Assistant |
| Elite Nexus HUD color editor | Writes `GraphicsConfigurationOverride.xml` | missing | no: game files | n/a |
| EDLD session statistics tabs, Odyssey tab, headless and terminal modes, Android viewer, Discord webhooks | Reads Status.json, Cargo.json, Market.json | partial (`Totals`) | yes for the session view (item 12); the LAN viewer later | Session ledger, Settings |
| ICARUS second-screen window that also runs in a remote browser | Ship status, system map, blueprints, navigation | partial: browser fallback on 127.0.0.1 | later: opt-in LAN mode | Settings |

## 28. EDCoPilot

Razzafrag Technology, https://www.razzafrag.com, wiki at razzserver.com. 1.11.795 (2026-12-15), releases every one to three weeks. Maintained. Free with Patreon early access. Python core plus Kivy windows; not an in-game overlay.

| Feature | They have | We have | Worth adding? | Where it would go |
|---|---|---|---|---|
| Route and jump callouts | Destination, scoopable stars left on the route, jumps or ly remaining, "supercharge here" at neutron and white dwarf stars, FSD repair reminder after N supercharges | partial: dangerous star and fuel alerts | yes, item 4 | Journey card, Alerts |
| Arrival callouts | Last visit date and count, HGE candidate, POIs, Thargoid control, wanted and warrant state, illegal cargo for the jurisdiction, compromised nav beacon, undiscovered system, Powerplay state, your notes read aloud | partial: 3.4 has the data; 3.5 plans wanted-here and cargo-law checks | yes: one spoken arrival summary built from what This system already knows | Alerts |
| Station callouts | Pad directions, material trader presence with your levels, first visit, limpet and crew reminders with per-ship thresholds, cargo reminder on undock, mission cargo, trade recommendation when the market opens | partial: pad number, fuel | yes, items 6 and 11 plus "sell these here" when Market.json opens against cargo | Alerts |
| Exploration and exobiology callouts | FSS callouts for terraformable, atmospheric, landable, ELW, no-footfall; sample progress and distance; value and 1x or 5x payout; next body suggestion | partial | yes, items 1 to 3 | Alerts |
| Mining | Prospector read-outs by chosen minerals and minimum percent, core and hotspot announcements | missing | yes, item 6 | Mining card |
| Combat memory | Kill totals by ship type, faction and system; recognizes pilots seen before | partial (`Bounty` counted) | later | Session ledger |
| Personality and chatter | Names, moods, profanity, crew chatter, space chatter, deep space chatter, carrier greetings | missing | no: not this product; rule 5 (plain language) | n/a |
| Voice providers and effects | Edge neural TTS (free, default), SAPI, Google, Polly, Azure, ElevenLabs; radio effect; translation | partial (Windows voice) | later: optional Edge neural voice | Alerts settings |
| Custom phrase files | `@tag` phrase lists with tokens and filters | missing | later: alert texts as YAML templates in `kb/` | `kb/` |
| Bookmarks with notes and filters; System Commands | Unlimited bookmarks, visit counts, notes, Powerplay tags, auto-bookmark of destinations | missing | later: bookmarks and notes on the map (3.6) | Galaxy map |
| System Info, Stations, Bodies, Body Data, Biologicals, Discovery Estimator | Data panels | partial: 3.4 covers factions and stations; bodies and values missing | yes, items 1 and 2 | This system, Exploration panel |
| Session Progress layouts | Combat, mining, surface prospecting, on foot, colonisation | partial | yes, item 12 | Session ledger |
| Inventory panels | Ships, stored modules, materials in trader layout, blueprints, locker, suits, weapons, permits | done 3.1 except permits | n/a | n/a |
| Trade route, mining prices, commodities, Trading Mode | Spansh trade planner, best sell prices nearby, RARES search | planned 3.7 (trade guide) | later: the Spansh trade planner API after item 9 | Activities |
| Location Search | Commodity buyers and sellers, traders, brokers, modules, ships, hotspots, megaships, Vista Genomics, Universal Cartographics; ranked by travel time with SCO vs non-SCO drive | missing | yes, item 9 (travel-time ranking is a good detail) | Galaxy map search |
| Automatic course plotting | Keystrokes into the galaxy map | missing | no: input automation | n/a |
| Spansh routes with auto-advance | Neutron, Road to Riches, Exo Mastery, carrier, trade, galaxy plotter CSV | missing | yes, item 4 | Journey card |
| Exo Mastery | Known biologicals per system from Spansh and Canonn on jump, best body, closest known sample | missing | yes, items 1 and 14 | Exobiology panel |
| First footfall detection by screen capture | Pixel counting on the in-game banner | missing | no: screen reading; the journal's `WasFootfalled` covers it now | n/a |
| Faction Systems Reporting | Your faction's systems with influence, rivals, data age, systems to visit, Discord posts | missing | later, after item 15 | BGS view |
| Colonisation Progress Tracker | Depot remaining, carrier stock, cargo, clickable searches | missing | yes, item 5 | Projects view |
| Odyssey auto-shields and Nomad hardpoint retract | Keystrokes | missing | no | n/a |
| Time Trials | Community racing with leaderboards, F10 telemetry | missing | no | n/a |
| Music player and internet radio | Event-driven themes, VLC streams | missing | no | n/a |
| Screenshots | Display, convert, rename, post to Discord | missing | later (section 10) | Settings |
| MiniBar and Subtitles | Small always-on-top strips | missing | later: the compact window decision (section 5) | Alerts |
| Remote UI, multi-panel instances | Second PC over LAN, up to ten windows | partial (browser fallback) | later: LAN mode | Settings |
| Hotkeys | AutoHotkey or built-in | missing | no (keyboard) | n/a |
| VoiceAttack and HCS | File-based request interface, dynamic variables | missing | later: document how VoiceAttack can call the local API; no profile of our own | Local API docs |
| COVAS:NEXT and ChatGPT | Two-way speech hand-off, panel events to the LLM | planned 3.11 | yes, planned; COVAS interop later | Assistant |
| Keybind backups | Copies every `.binds` change | missing | no: game config files | n/a |
| Telemetry | Commander name and version at startup | missing | no (rule 3) | n/a |

## Top 15 additions

Ranked by how much they add for the inattentive commander the plan describes, against the cost and the plan's rules. Each item names the journal events and outside data it needs and how the player sees it.

1. **Exobiology companion.** A panel and live card that predicts which genera and species a body can carry, tracks sample spacing, and prices the result. Prediction needs `Scan` (planet class, atmosphere, gravity, temperature, volcanism, distance from the star, star class of the parent), `FSSBodySignals` and `SAASignalsFound` (bio counts and genera), and a criteria table in `kb/` derived from the community sheets BioScan and BioInsights use (Canonn biosheet, galactic region map). Sampling needs `ScanOrganic` (`ScanType` Log, Sample, Analyse; `Genus`, `Species`, `Variant`), Status.json latitude, longitude, heading and `PlanetRadius` for a haversine distance to the earlier samples, and a per-genus colony range table (100 m to 1500 m). Values need a species value table, `WasFootfalled` on `Scan` and `WasLogged` on `ScanOrganic` (both added to the journal in late 2025) for the 5x first-footfall bonus, `CodexEntry` `IsNewEntry` for region firsts, and `SellOrganicData` and `Died` for the unsold total. The player sees: on arrival a list of bodies with bio counts, gravity marks and a value range; on the surface a live line "Sample 2 of 3, 340 m of 500 m, keep going" that updates in place and speaks once when far enough; on Tonight the exobiology card quotes "14.2 M unsold, nearest Vista Genomics 2 jumps". No overlay: the live card is in the app window or the popup of item 3.

2. **Body value estimator and worth-mapping list.** Per-body current and maximum cartography value, first-discovery and first-mapping bonuses, the efficiency bonus, the honk bonus on the main star, and a system total, using the formulas Pioneer and Evaluator took from MattG's data (store them in `kb/` with the source). Events: `FSSDiscoveryScan` (`BodyCount`, `Progress`), `Scan` (`PlanetClass`, `TerraformState`, `MassEM`, `StellarMass`, `WasDiscovered`, `WasMapped`, `WasFootfalled`), `SAAScanComplete` (`ProbesUsed`, `EfficiencyTarget`), `FSSAllBodiesFound`, `SellExplorationData` and `MultiSellExplorationData` (clears the unsold total), `Died` (loses it). The player sees a list sorted by value with "map this" marks above a threshold, a system total with "fully scanned" and "fully mapped" marks, and the unsold total on Tonight so the existing "unsold data" chore carries an amount and the rebuy-risk chore can say what a death costs.

3. **Interesting-body alert rules and a detached popup.** Port Observatory Explorer's default criteria into alert rules in `kb/` with their thresholds: landable with atmosphere, landable and terraformable, ringed landable, landable over 3 g, landable over 18,000 km, close orbit (parent radius x 3 greater than the semi-major axis), shepherd moon, ring and belt proximity, wide ring, small object under 300 km, eccentricity over 0.9, nested moon, fast rotation under 8 h, close and colliding binaries, 5 of 6 premium boost materials on one body, uncommon secondary star types, and the Signal Monitor set from `FSSSignalDiscovered` (notable stellar phenomena, listening posts, unregistered comms beacons). Events: `Scan`, `ScanBaryCentre` (for binaries), `FSSBodySignals`, `FSSSignalDiscovered`, `CodexEntry`. Add a Canonn-style hyperdiction rule on `Music` `Unknown_Encounter` after `StartJump`. Deliver them through the per-rule switches already planned in 3.5 and, new, an optional small popup window that can be placed on a chosen monitor or corner (Observatory's model) so the player sees alerts without alt-tabbing. Rules stay YAML so the community can add their own; Lua is not needed.

4. **Journey card: Spansh routes and in-game route reading.** Read NavRoute.json (`Route[]` with `StarSystem`, `StarPos`, `StarClass`) and the `Loadout` fuel figures (`FuelCapacity`, `MaxJumpRange`) to show jumps and distance left, which stars are scoopable (classes O, B, A, F, G, K, M), where the neutron and white dwarf stars are, and where fuel runs short at the current scoop rate; speak "next star is not scoopable, two more before fuel" and "supercharge here". Import a Spansh route from a CSV or a results URL, or plot one from the app with the ship's range through the Spansh router API (neutron, galaxy, Road to Riches, Exomastery, carrier; endpoint paths to confirm against spansh.co.uk before implementing), advance the waypoint on `FSDJump`, and offer a "copy next system" button (a clipboard write, not a keystroke). Show LY per hour and ETA from the jump cadence and a percent travelled bar. The card lives on the map (3.6) and in the live panel; the route draws on the map when it exists.

5. **Colonisation projects.** Track every construction depot the player docks at from `ColonisationConstructionDepot` (`MarketID`, `ConstructionProgress`, `ResourcesRequired[]` with `Name`, `RequiredAmount`, `ProvidedAmount`, `Payment`), `ColonisationContribution`, `ColonisationSystemClaim`, `ColonisationBeaconDeployed` and `Docked`. Combine with Cargo.json (what is aboard), Market.json (what the current market sells of the remaining list, and at what price), the Spansh stations search (item 9) for the nearest sellers of each shortfall, and later the cAPI `/fleetcarrier` stock (3.10.4). The player sees a Projects view with remaining tonnes per commodity, ship loads left, and "buy 320 t Steel at <station>, 11 ly" lines; Tonight's trade-and-haul card quotes the nearest open project; the colonisation activity guide (3.7) links to it. Raven Colonial sync is a later sharing switch.

6. **Mining session card and limpet rules.** Detect a session from `Undocked`, `SupercruiseExit` at a ring and the first `LaunchDrone`; read `ProspectedAsteroid` (`Materials[]` with `Proportion`, `Content`, `MotherlodeMaterial`, `Remaining`), `MiningRefined`, Cargo.json (cargo and `drones` count), `Loadout` (limpet controllers, refinery), `SAASignalsFound` on rings (hotspots) and `FSSBodySignals`. Show tons per hour, refined by commodity, limpets left, prospector hit rate, and speak a prospector read-out when a watched mineral exceeds a chosen percent or a core is found (EDCoPilot's model). Price the hold against Market.json when docked and against the Spansh stations search for the best nearby price. Two small rules ride along: "undocking with limpet controllers and no limpets" on `Undocked`, and "cargo nearly full" from Cargo.json. The mining activity guide (3.7) opens this card.

7. **Massacre stacking tracker.** From `Missions`, `MissionAccepted` (names starting `Mission_Massacre`, `TargetFaction`, `KillCount`, `Reward`, `Wing`, `DestinationSystem`, `Expiry`), `MissionRedirected`, `MissionCompleted`, `MissionFailed` and `MissionAbandoned`, build the table EDMC-Massacres shows: kills required per mission giver, reward and wing share, the gap to the top stack, the N/20 count, and a warning when missions span more than one target faction or system. Add what that plugin lacks: count actual kills from `Bounty` where `VictimFaction` matches the target faction, so the table shows kills left, not kills required. The player sees it in the missions view and the Tonight fight card quotes "12 kills left for 48 M, 4 M per kill, expires in 3 h".

8. **Fleet carrier card.** From `CarrierStats` (`FuelLevel`, `JumpRangeCurr`, `SpaceUsage`, `Finance` with `CarrierBalance`, `ReserveBalance`, `AvailableBalance`, crew services), `CarrierJumpRequest` (`SystemName`, `Body`, `DepartureTime`), `CarrierJumpCancelled`, `CarrierJump`, `CarrierLocation`, `CarrierDepositFuel`, `CarrierFinance`, `CarrierTradeOrder` and `CarrierDockingPermission`, show tritium and jumps left on it, a jump countdown and the cooldown after arrival, upkeep runway in weeks at the current services, and buy and sell orders; the cAPI `/fleetcarrier` call planned in 3.10.4 fills the cargo manifest journals never expose. Add a Spansh carrier route (the same import as item 4) with "copy next system", and a worth-doing line when tritium or balance falls below a month of use. Squadron carriers can come later.

9. **Nearest service and commodity search.** A search box and a set of buttons that answer "nearest station that sells X, buys X, has a material trader, a technology broker, interstellar factors, Vista Genomics, Universal Cartographics, a large pad with shipyard and outfitting, or a carrier with repair and restock", ranked from the current `StarPos` with the Spansh stations search API (`spansh.co.uk/api/stations/search`, filters by reference system, services, market items; service names from `api/stations/field_values/services`), and ranked by travel time with the ship's SCO state as EDCoPilot does. Results carry a "copy system name" button and open the system story. Items 1, 5, 6 and the engineering wishlist (3.3.1) all call it, which is why it ranks here.

10. **Surface navigation card.** Bearing, distance and turn direction from Status.json latitude, longitude, heading, altitude and `PlanetRadius` to a target point, with a haversine on the planet radius. Targets come from the material source coordinates already in 3.3 (Dav's Hope, crashed ships, crystal shards), from exobiology sample points (item 1), from `Touchdown` positions saved as pins, and from a typed lat/lon. The card updates every Status.json write, speaks "turn right 20 degrees, 4.2 km" on request, and clears on `LeaveBody`. EDD's Compass, EDR's `!nav`, Canonn's bearing tool and SrvSurvey's target tracking all do this; none of them draw on the plan's existing coordinate data, which is the opening.

11. **Landing pad locator.** On `DockingGranted` (`LandingPad`, `StationType`, `MarketID`) show where the pad is on the station layout: Coriolis, Orbis and Ocellus share the 45-pad ring layout, asteroid bases and fleet carriers have their own tables (bgol/LandingPad and EDD's Docking panel hold the layouts; squadron carriers unverified). The existing docking alert gains a diagram and a spoken "pad 24, large, right side after the slot, far end". Outposts and surface ports have no fixed layout and keep the number only.

12. **Session ledger.** Income and spend for tonight (from the first `LoadGame` of the day to `Shutdown`) by category: `Bounty` and `FactionKillBond` earned, `RedeemVoucher` cashed, `MissionCompleted` rewards, `MarketSell` minus `MarketBuy`, `SellExplorationData`, `MultiSellExplorationData`, `SellOrganicData`, `MiningRefined` valued at sale, and the costs `RepairAll`, `Repair`, `Refuel`, `BuyDrones`, `ModuleBuy`, `ShipyardBuy`, `PayFines`, `PayBounties`, `CarrierBankTransfer`; merits from `PowerplayMerits`; the opening balance from `LoadGame` `Credits`. The `Totals` model already counts half of these. The player sees a strip at the top of Tonight ("tonight: +32 M, bounties 20, bonds 8, trade 4; 14 M still unsold") and a short summary when the game closes, which gives the payoff rule 5 asks for.

13. **Powerplay merits tracker.** `PowerplayMerits` (`Power`, `MeritsGained`, `TotalMerits`), `PowerplayRank`, `Powerplay` (`Rank`, `Merits`, `TimePledged`), and the per-jump fields on `FSDJump`, `Location` and `CarrierJump` (`ControllingPower`, `Powers`, `PowerplayState`, `PowerplayStateControlProgress`, `PowerplayStateReinforcement`, `PowerplayStateUndermining`), plus `PowerplayCollect` and `PowerplayDeliver` for cargo. Reset the cycle on Thursday 07:00 UTC. Show merits this cycle by system and by the activity that preceded each gain (bounty, bond, mission, trade, exploration sale, delivery), rank progress and the merits to the next rank, and feed the fight card ("Mattias is undermining here: 220 merits per hour last time"). This complements the module matrix planned in 3.3.4.

14. **Next-jump card.** On `FSDTarget` and `StartJump`, fetch the destination once: star class and whether it scoops, EDSM `api-v1/system` (known, coordinates, information) and `api-system-v1/bodies` (body count, what others have scanned), Spansh `api/dump/{id64}` (rings, bio and geo signal counts, stations, Powerplay), Canonn `query/getSystemPoi` for sites, and the player's own history (visited before, bodies scanned, notes). Show one card during the jump: "Visited 2024-03-12, 8 of 12 bodies scanned, 3 bio signals on body 4, unknown to EDSM (first discovery), M-class star, no scoop". The planned "wanted here" check (3.5) and the "dangerous star" alert attach to the same card. Canonn's codex panel, SrvSurvey's FSD Jump Info and EDMC's new/known marker are the models.

15. **BGS tally since the last tick.** For each faction in the current system, what the player did since the tick: influence from `MissionCompleted` `FactionEffects[].Influence[].Influence` ("+" per level) and `MissionFailed`, bounties from `RedeemVoucher` type bounty with `Factions[]`, bonds from type CombatBond, trade from `MarketSell` and `MarketBuy` at the station's controlling faction (`Docked` `StationFaction`), exploration from `SellExplorationData`, `MultiSellExplorationData` and `SellOrganicData`, murders from `CommitCrime`, CZ wins inferred from `FactionKillBond` runs, `SearchAndRescue` hand-ins. Tick time comes from the tick detector BGS-Tally uses (CMDR Zoy's; URL unverified) or EliteBGS's tick endpoint (unverified availability). The player sees "your work here since 14:03 UTC" under the This system story, which already explains who is at war with whom, and later an account-wide view. Discord posting is a separate, later switch.

Small rules that ride along with the above and need no separate item: HGE despawn time and expected materials by faction state when an HGE is found (`FSSSignalDiscovered` `USSType` `$USS_Type_VeryValuable;`, `TimeRemaining`, plus the 3.3 faction-state table); "favorite blueprint is now craftable" once the wishlist exists; "sell these here" when Market.json opens with buyers for cargo aboard; "you were here on <date>" on arrival from visited systems; `PermitsAwarded` from `MissionCompleted` recorded for the nearest searches; per-visited-station outfitting memory from Outfitting.json and Shipyard.json.

## Not worth copying

- **Overlays drawn over the game window** (EDMCOverlay, Modern Overlay, SrvSurvey, EDEngineer, BioScan radar, EDEXO HUD, Elite Nexus island): section 6 rules out touching the game screen; a one-line always-on-top window is the most to consider, and item 3's detached popup covers the need.
- **Keystroke injection**: EDCoPilot's course plotting, auto-shields, AutoHonk and Nomad hardpoint retract; EDMC-Screenshot's F10 timer; EDD's voice control and web grid buttons; SrvSurvey's key chords. Rule 1.
- **Screen reading**: EDOMH's OCR overlay, EDCoPilot's first-footfall pixel detection and Time Trial telemetry by screenshot. Rule 1; the journal's `WasFootfalled` field made the footfall case moot.
- **Game and config file edits**: EDHM shaders and `GraphicsConfiguration.xml`, Elite Nexus's HUD color editor, EDD's Bindings panel, EDCoPilot's `.binds` backups. Rule 1 and section 6.
- **Other players' data**: EDR karma and sitreps, BGS-Tally's commander tracking with Inara lookups, EDR's Discord chat relay, Observatory Communicator's chat log. Hosted lookups, privacy, and Solo is the baseline.
- **Personality and ambience**: EDCoPilot's chatter, space chatter, crew voices, moods, music player and radio. A different product; rule 5 wants plain language and a payoff.
- **Plugin hosts** (EDMC, Observatory, EDD DLL and Python): the local API with SSE is the extension point; document it instead.
- **Hosted services of our own**: EDOMH's player-to-player trade, shortlinks, EDCoPilot's backend, BGS-Tally's squadron API, Triumvirate and FCMS squadron reporting. Section 6.
- **Explorer-specialist tooling**: Stat Scanner's galactic records, Trilateration, boxel and spherical search, Codex Bingo, EDSM-RSE, EDEXO boxel prediction, GeoPredictor. Low payoff for the target player; large data downloads.
- **Guardian survey tools, Ram Tah tracking, settlement maps, Time Trials** (SrvSurvey, EDCoPilot): niche loops with large asset sets and overlay-centric designs. The Guardian sites table by distance is the one piece worth keeping (section 26).
- **Habitable zone display** (HabZone): the FSS shows it in game.
- **Market CSV and Trade Dangerous exports** (EDMC): that audience already runs EDMC.
- **Layout engines and theming** (EDD grids, splitters, profiles, custom themes; Observatory `.eot`; EDMC transparency and scale): rule 4 fixes a plain interface with three looks.
- **EDDN listener for a live market database** (Elite Nexus): Spansh already aggregates it; running a relay client is weight without payoff.
- **Telemetry and supporter gating** (EDCoPilot, Herald): rule 3.
- **Thargoid war tallies** (BGS-Tally, Canonn kill reports): no active war front to count in 4.5; keep the danger tips.

## Sources

All pages read on 2026-12-17.

EDMarketConnector:
https://github.com/EDCD/EDMarketConnector , https://github.com/EDCD/EDMarketConnector/wiki , https://github.com/EDCD/EDMarketConnector/wiki/Plugins , https://github.com/EDCD/EDMarketConnector/wiki/New-user-guide , https://github.com/EDCD/EDMarketConnector/wiki/Installation-&-Setup , https://github.com/EDCD/EDMarketConnector/releases , https://github.com/EDCD/EDMarketConnector/releases?page=2 , https://api.github.com/repos/EDCD/EDMarketConnector/releases?per_page=20 , https://api.github.com/repos/EDCD/EDMarketConnector/releases?per_page=12&page=2 , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/ChangeLog.md , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/PLUGINS.md , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/L10n/en.template , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/docs/PRIVACY.md , https://github.com/EDCD/EDMarketConnector/tree/main/docs , https://github.com/EDCD/EDMarketConnector/tree/main/plugins , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/eddn.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/edsm.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/inara.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/edastro_core.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/spansh_core.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/coriolis.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/edsy.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/prefs.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/monitor.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/dashboard.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/companion.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/EDMarketConnector.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/EDMC.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/edshipyard.py , https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/commodity.py , https://github.com/EDCD/EDMC-Plugin-Registry , https://raw.githubusercontent.com/EDCD/EDMC-Plugin-Registry/main/master_plugin_list.json , https://github.com/topics/edmc-plugin

EDMC-Canonn:
https://github.com/canonn-science/EDMC-Canonn , https://raw.githubusercontent.com/canonn-science/EDMC-Canonn/master/README.md , https://github.com/canonn-science/EDMC-Canonn/wiki , https://github.com/canonn-science/EDMC-Canonn/wiki/Features , https://github.com/canonn-science/EDMC-Canonn/releases , https://api.github.com/repos/canonn-science/EDMC-Canonn/releases?per_page=6 , https://github.com/canonn-science/EDMC-Canonn/tree/master/canonn , https://raw.githubusercontent.com/canonn-science/EDMC-Canonn/master/load.py , and under https://raw.githubusercontent.com/canonn-science/EDMC-Canonn/master/canonn/ the files whitelist.py, emitter.py, organic_scanner.py, hdreport.py, nhss.py, factionkill.py, codex.py, guardian.py, fssreports.py, clientreport.py, target.py, architect.py, patrol.py, news.py, release.py, extool.py

EDMC-BioScan, EDMC-Pioneer, ExploData:
https://github.com/Silarn/EDMC-BioScan , https://github.com/Silarn/EDMC-BioScan/releases , https://api.github.com/repos/Silarn/EDMC-BioScan/releases?per_page=4 , https://raw.githubusercontent.com/Silarn/EDMC-BioScan/master/README.md , https://github.com/Silarn/EDMC-BioScan/tree/master/src , https://raw.githubusercontent.com/Silarn/EDMC-BioScan/master/src/load.py , https://raw.githubusercontent.com/Silarn/EDMC-BioScan/master/src/bio_scan/settings.py , https://github.com/Silarn/EDMC-Pioneer , https://github.com/Silarn/EDMC-Pioneer/releases , https://api.github.com/repos/Silarn/EDMC-Pioneer/releases?per_page=4 , https://raw.githubusercontent.com/Silarn/EDMC-Pioneer/main/README.md , https://github.com/Silarn/EDMC-Pioneer/tree/main/src , https://raw.githubusercontent.com/Silarn/EDMC-Pioneer/main/src/load.py , https://github.com/Silarn/EDMC-ExploData , https://github.com/Silarn/EDMC-NavRoute

Overlays:
https://github.com/inorton/EDMCOverlay , https://github.com/inorton/EDMCOverlay/tree/master , https://github.com/inorton/EDMCOverlay/releases , https://api.github.com/repos/inorton/EDMCOverlay/releases?per_page=4 , https://api.github.com/repos/inorton/EDMCOverlay/commits?per_page=3 , https://raw.githubusercontent.com/inorton/EDMCOverlay/master/edmcoverlay.py , https://github.com/pan-mroku/edmcoverlay2 , https://api.github.com/repos/pan-mroku/edmcoverlay2/commits?per_page=3 , https://github.com/SweetJonnySauce/EDMCModernOverlay , https://github.com/SweetJonnySauce/EDMCModernOverlay/releases , https://api.github.com/repos/SweetJonnySauce/EDMCModernOverlay/releases?per_page=4 , https://github.com/SweetJonnySauce/EDMCModernOverlay/wiki and its pages send_message-API, send_shape-API, send_raw-API, define_plugin_group-API, APIs, Developer-FAQs, Getting-Started, Project-Layout, Installation, Overlay-Controller, Profiles, Chat-Command, Overlay-Actions, Network-Connections-Disclosure, Concepts, Usage, Changing-Fonts, Physical-Clamping

EDMC-Massacres:
https://github.com/CMDR-WDX/EDMC-Massacres , https://github.com/CMDR-WDX/EDMC-Massacres/releases , https://api.github.com/repos/CMDR-WDX/EDMC-Massacres , https://api.github.com/repos/CMDR-WDX/EDMC-Massacres/releases/latest , https://api.github.com/repos/CMDR-WDX/EDMC-Massacres/git/trees/master?recursive=1 , and under https://raw.githubusercontent.com/CMDR-WDX/EDMC-Massacres/master/ the files load.py, massacre/massacre_mission_state.py, massacre/mission_repository.py, massacre/mission_aggregation_helper.py, massacre/ui.py

BGS-Tally:
https://github.com/aussig/BGS-Tally , https://github.com/aussig/BGS-Tally/wiki , https://github.com/aussig/BGS-Tally/wiki/Usage-%E2%80%90-BGS-and-TW-Tracking , https://github.com/aussig/BGS-Tally/wiki/Usage-%E2%80%90-Commander-Tracking , https://github.com/aussig/BGS-Tally/wiki/Usage-%E2%80%90-Fleet-Carrier-Tracking , https://github.com/aussig/BGS-Tally/wiki/Usage-%E2%80%90-Colonisation-Tracking , https://github.com/aussig/BGS-Tally/wiki/Overlay , https://github.com/aussig/BGS-Tally/wiki/API , https://github.com/aussig/BGS-Tally/wiki/Discord-Server-Setup , https://github.com/aussig/BGS-Tally/wiki/Basic-Setup , https://github.com/aussig/BGS-Tally/releases , https://api.github.com/repos/aussig/BGS-Tally/releases/latest , https://raw.githubusercontent.com/aussig/BGS-Tally/develop/bgstally/activity.py , https://raw.githubusercontent.com/aussig/BGS-Tally/develop/bgstally/bgstally.py

Materials plugins:
https://github.com/WaferMouse/L3-37 , https://github.com/factabulous/matgrindr , https://github.com/factabulous/matrecorder , https://github.com/kitlaan/edmc-mats-farming , https://github.com/majorxp00/EDMC-Engineering

Screenshot plugins:
https://github.com/NoFoolLikeOne/EDMC-Screenshot , https://api.github.com/repos/NoFoolLikeOne/EDMC-Screenshot , https://api.github.com/repos/NoFoolLikeOne/EDMC-Screenshot/releases/latest , https://raw.githubusercontent.com/NoFoolLikeOne/EDMC-Screenshot/master/load.py , https://github.com/dylanfrankcom/EDMC-Steamshot

ED Recon:
https://github.com/lekeno/edr , https://raw.githubusercontent.com/lekeno/edr/master/README.md , https://github.com/lekeno/edr/wiki , https://github.com/lekeno/edr/wiki/3.-Usage , https://github.com/lekeno/edr/releases (pages 1 to 3), https://github.com/lekeno/edr/releases/tag/v3.3.0 , https://github.com/lekeno/edr/releases/tag/v3.2.0 , https://github.com/lekeno/edr/releases/tag/v3.1.0 , https://github.com/lekeno/edr/releases/tag/v3.0.0 , https://api.github.com/repos/lekeno/edr , https://api.github.com/repos/lekeno/edr/releases/latest , https://api.github.com/repos/lekeno/edr/contents/edr , https://api.github.com/repos/lekeno/edr/git/trees/master?recursive=1 , https://raw.githubusercontent.com/lekeno/edr/master/edr/load.py , and under https://raw.githubusercontent.com/lekeno/edr/master/edr/src/edr/controllers/ the files edrjournalhandler.py, edreventdispatcher.py, edrdashboardhandler.py, edrcommands.py, edrdiscord.py, edrcarrier.py , https://edrecon.com/ , https://edrecon.com/edmc-plugin , https://edrecon.com/discord-bot , https://edrecon.com/manual (redirects to https://raw.githubusercontent.com/lekeno/lekeno.github.io/master/ED%20Recon%20-%20The%20Missing%20Manual.pdf)

Routing plugins:
https://github.com/CMDR-Kiel42/EDMC_SpanshRouter , https://api.github.com/repos/CMDR-Kiel42/EDMC_SpanshRouter/releases/latest , https://github.com/norohind/EDMC_SpanshRouter , https://api.github.com/repos/norohind/EDMC_SpanshRouter , https://github.com/dwomble/EDMC-NeutronDancer , https://github.com/wuuthradd/EDMC-SpanshTools , https://github.com/Fenris159/EDMC_GalaxyGPS , https://gitlab.com/inutt/edmc-jump-fuel-plugin

Other EDMC plugins:
https://github.com/VAKazakov/EDMC-Triumvirate , https://github.com/Marginal/HabZone , https://github.com/R4m8o/HabZone-edmc6 , https://github.com/Intergalactic-Astronomical-Union/ATEL-EDMC , https://github.com/bgol/LandingPad , https://github.com/Balvald/ArtemisScannerTracker , https://github.com/SayakMukhopadhyay/EDMC-Discord-Presence , https://github.com/anthonylangsworth/FCMS , https://github.com/Thurion/EDSM-RSE-for-EDMC , https://github.com/iancclark/EDMC_DORA , https://github.com/dwomble/EDMC-ExplorerLite , https://github.com/DlljsCodes/exploration-progress , https://github.com/Thurion/DistanceCalc , https://github.com/alby666/EDMC-PowerPlayProgress , https://github.com/Fumlop/EDRhinoSpotter , https://github.com/SweetJonnySauce/EDMC-Mining-Analytics

EDDiscovery:
https://github.com/EDDiscovery/EDDiscovery , https://github.com/EDDiscovery/EDDiscovery/blob/master/README.md , https://github.com/EDDiscovery/EDDiscovery/tree/master , https://github.com/EDDiscovery/EDDiscovery/releases (pages 1 to 5), https://api.github.com/repos/EDDiscovery/EDDiscovery , https://api.github.com/repos/EDDiscovery/EDDiscovery/releases/latest , https://api.github.com/repos/EDDiscovery/EDDiscovery/releases?per_page=100&page=1 , https://api.github.com/repos/EDDiscovery/EDDiscovery/releases?per_page=100&page=2 , https://api.github.com/repos/EDDiscovery/EDDiscovery/releases/tags/Release_18.0.0 , Release_18.1.0 , Release_18.1.7 , Release_18.1.8 , Release_18.1.9 , Release_19.0.0 , Release_19.1.0 , https://github.com/EDDiscovery/EDDiscovery/wiki , and under https://github.com/EDDiscovery/EDDiscovery/wiki/ the pages 1-How-EDDiscovery-Works, 1.1-Panels, 1.2-Settings-Panel, 1.2.1-Configuring-the-look-of-EDDiscovery, 1.2.2-Screen-Shots, 1.3-Menu-Options, 1.4-Profiles, 1.6-History-Tab, 1.9-FAQ, 2-Add-Ons, 2.0.1-Manage-Add-Ons, 2.1-Voice-Output-Pack, 2.2-Free-Voice-Control, 2.3-Key-Pack, 2.4-Joystick-Mouse-Keyboard-Pack, 2.5-Chat, 2.6-OBS-Pack, 2.7-SoundBlaster-Pack, 2.8-EDD-Web-Server-(Roccat-Style-Grid), 3.1-EDDN-Integration, 3.2-Spansh-Integration, 3.3-ED-Shipyard-integration, 3.4-Coriolis-integration, 3.5-EDSM-Integration, 3.6-IGAU-integration, 3.7-Inara-integration, 4.-Bindings-Panel, 4.-Bookmark-Manager-Panel, 4.-Captains-Log-Panel, 4.-Carrier-Panel, 4.-Colonisation-panel, 4.-Combat-Panel, 4.-Commodities-Panel, 4.-Compass-Panel, 4.-Discoveries-Panel, 4.-Docking-Panel, 4.-EDSM-Panel, 4.-Engineering-panel, 4.-Engineers-Panel, 4.-Estimated-Values-Panel, 4.-Expedition-Panel, 4.-Factions-Panel, 4.-Grid-Panel, 4.-History-Grid-Panel, 4.-Inara-Panel, 4.-Journal-Panel, 4.-Ledger-Panel, 4.-Local-Map-3D-Panel, 4.-Log-Panel, 4.-Map-2D-Panel, 4.-Map-3D-Panel, 4.-Market-Data-Panel, 4.-Material-Trader-Panel, 4.-Materials-Panel, 4.-Micro-Resources-Panel, 4.-Mining-Overlay-Panel, 4.-Mission-Overlay-Panel, 4.-Missions-Panel, 4.-Nearest-Stars-Panel, 4.-Note-Panel, 4.-Organics-Panel, 4.-Outfitting-Panel, 4.-Powerplay-Merits-Panel, 4.-Resources-Panel, 4.-Route-Panel, 4.-Route-Tracker-Panel, 4.-Scan-Grid-Panel, 4.-Scan-Panel, 4.-Screen-Shot-Panel, 4.-Search-Materials-Commodities-Panel, 4.-Search-Panel, 4.-Search-Scans-Panel, 4.-Search-Stars-Panel, 4.-Ship-Yard-Panel, 4.-Ships-Load-Out-Panel, 4.-Shopping-List-Panel, 4.-Spansh-Panel, 4.-Spansh-Stations-Panel, 4.-Splitter-Control-Panel, 4.-Squadrons-Panel, 4.-Star-List-Panel, 4.-Statistics-Panel, 4.-Suits-Weapons-Panel, 4.-Summary-Panel, 4.-Surveyor-Panel, 4.-Synthesis-Panel, 4.-System-Information-Panel, 4.-Travel-Panel, 4.-Trilateration-Panel, 5.1-Extending-EDD-with-DLLs, 5.2-Python-Plugins, 5.3-Actions-Language, 6.2-Linux-and-EDD

EDDLite:
https://github.com/EDDiscovery/EDDLite , https://github.com/EDDiscovery/EDDLite/wiki , https://github.com/EDDiscovery/EDDLite/wiki/Commanders-Settings , https://github.com/EDDiscovery/EDDLite/wiki/Screenshots , https://github.com/EDDiscovery/EDDLite/releases , https://api.github.com/repos/EDDiscovery/EDDLite , https://api.github.com/repos/EDDiscovery/EDDLite/releases/latest

EDHM:
https://github.com/BlueMystical/EDHM_UI , https://github.com/BlueMystical/EDHM_UI/tree/master , https://github.com/BlueMystical/EDHM_UI/tree/main/source_v3 , https://raw.githubusercontent.com/BlueMystical/EDHM_UI/master/README.md , https://raw.githubusercontent.com/BlueMystical/EDHM_UI/main/CHANGELOG.md , https://github.com/BlueMystical/EDHM_UI/wiki , https://github.com/BlueMystical/EDHM_UI/wiki/Frequently-Asked-Questions , https://github.com/BlueMystical/EDHM_UI/wiki/XML-Color-Profiler , https://github.com/BlueMystical/EDHM_UI/releases , https://api.github.com/repos/BlueMystical/EDHM_UI , https://api.github.com/repos/BlueMystical/EDHM_UI/releases/latest , https://github.com/psychicEgg/EDHM , https://bluemystical.github.io/edhm-api/

Cmdr's Toolbox and successors:
https://github.com/MortenHectorDalhoff/CMDRs-Toolbox , https://github.com/MortenHectorDalhoff/CMDRs-Toolbox/tree/main/Multistop%20route%20plannet , https://github.com/MortenHectorDalhoff/CMDRs-Toolbox/tree/main/Carrier_Fuel_Finder , https://github.com/MortenHectorDalhoff/CMDRs-Toolbox/tree/main/Material_finder , https://github.com/MortenHectorDalhoff/CMDRs-Toolbox/tree/main/fleet_carrier_calculator , https://raw.githubusercontent.com/MortenHectorDalhoff/CMDRs-Toolbox/main/Multistop%20route%20plannet/multi-stop-planner.html , https://raw.githubusercontent.com/MortenHectorDalhoff/CMDRs-Toolbox/main/Carrier_Fuel_Finder/Carrier_Fuel_Finder.html , https://raw.githubusercontent.com/MortenHectorDalhoff/CMDRs-Toolbox/main/Material_finder/Eng_materials.html , https://api.github.com/repos/MortenHectorDalhoff/CMDRs-Toolbox , https://probablyretep.com/elite-dangerous-stuff/ , https://probablyretep.com/other-ed-tools/ , https://probablyretep.com/road-to-riches/ , https://probablyretep.com/exploration/ , https://probablyretep.com/mining/ , https://probablyretep.com/quick-engineering/ , https://probablyretep.com/guardian-info/ , https://wanderer-toolbox.com/ , https://wanderer-toolbox.com/about , https://wanderer-toolbox.com/useful-tools/multi-waypoint , https://wanderer-toolbox.com/useful-tools/fleet-carrier-calculator , https://wanderer-toolbox.com/useful-tools/plasma-slug-calculator , https://onyxblades.com/tools/

Elite Observatory and plugins:
https://github.com/Xjph/ObservatoryCore , https://github.com/Xjph/ObservatoryCore/releases , https://api.github.com/repos/Xjph/ObservatoryCore/releases?per_page=30 (two pages), https://api.github.com/repos/Xjph/ObservatoryCore/commits?per_page=3 , https://github.com/Xjph/ObservatoryCore/wiki , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryExplorer , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryCore , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryCore/Utils , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryCore/PluginManagement , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryFramework , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryFramework/Files , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryFramework/Files/Journal , https://github.com/Xjph/ObservatoryCore/tree/master/ObservatoryCommunicator , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryExplorer/DefaultCriteria.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryExplorer/ExplorerSettings.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryExplorer/Explorer.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryExplorer/Worker.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryBotanist/Botanist.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryBotanist/BotanistSettings.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryCommunicator/Communicator.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryCommunicator/CommunicatorSettings.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryCore/Utils/LogMonitor.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryFramework/EventArgs.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryFramework/PluginUI.cs , https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryFramework/Files/Status.cs , https://observatory.xjph.net/ , https://observatory.xjph.net/about , https://observatory.xjph.net/release , https://observatory.xjph.net/release/previous , https://observatory.xjph.net/release/herald , https://observatory.xjph.net/release/photographer , https://observatory.xjph.net/usage , https://observatory.xjph.net/usage/settings , https://observatory.xjph.net/usage/plugins , https://observatory.xjph.net/usage/themes , https://observatory.xjph.net/framework , https://observatory.xjph.net/framework/interfaces , https://observatory.xjph.net/usage/plugins/explorer , https://observatory.xjph.net/usage/plugins/explorer/customcriteria , https://observatory.xjph.net/usage/plugins/botanist , https://observatory.xjph.net/usage/plugins/herald , https://observatory.xjph.net/usage/plugins/photographer , https://observatory.xjph.net/usage/plugins/communicator , https://observatory.xjph.net/usage/plugins/thirdparty/bioinsights , https://observatory.xjph.net/usage/plugins/thirdparty/evaluator , https://observatory.xjph.net/usage/plugins/thirdparty/geopredictor , https://observatory.xjph.net/usage/plugins/thirdparty/signalmonitor , https://observatory.xjph.net/usage/plugins/thirdparty/telegram , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/fredjk-autoupdater , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/aggregator , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/archivist , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/fleetcommander , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/helm , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/prospector , https://observatory.xjph.net/usage/plugins/thirdparty/fredjk-gh/statscanner , https://github.com/fredjk-gh/ObservatoryPlugins , https://github.com/fredjk-gh/ObservatoryPlugins/wiki , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Helm , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Fleet-Commander , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Archivist , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Stat-Scanner , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Prospector , https://github.com/fredjk-gh/ObservatoryPlugins/wiki/Plugin:-Aggregator , https://api.github.com/repos/fredjk-gh/ObservatoryPlugins/releases?per_page=6 , https://github.com/mcmuttons/GeoPredictor , https://github.com/mcmuttons/GeoPredictor/releases , https://api.github.com/repos/mcmuttons/GeoPredictor/releases?per_page=5 , https://api.github.com/repos/Xjph/ObservatoryHerald/releases?per_page=5 , https://api.github.com/repos/Xjph/ObservatoryPhotographer/releases?per_page=5 , https://edjp.colacube.net/observatory , https://edjp.colacube.net/ , https://github.com/SpaceTrash67/ObservatoryCore_Criteria , https://github.com/poeticbulldozer/CCFE , https://github.com/topics/elite-observatory

EDEngineer:
https://github.com/msarilar/EDEngineer , https://github.com/msarilar/EDEngineer/releases , https://github.com/msarilar/EDEngineer/wiki , https://github.com/msarilar/EDEngineer/wiki/_pages , https://raw.githubusercontent.com/msarilar/EDEngineer/master/README.md , https://api.github.com/repos/msarilar/EDEngineer/releases?per_page=15 , https://api.github.com/repos/msarilar/EDEngineer/commits?per_page=3 , https://github.com/msarilar/EDEngineer/tree/master/EDEngineer.Server , https://raw.githubusercontent.com/msarilar/EDEngineer/master/EDEngineer.Server/Server.fs , https://raw.githubusercontent.com/msarilar/EDEngineer/master/EDEngineer.Models/Blueprint.cs , https://raw.githubusercontent.com/msarilar/EDEngineer/master/EDEngineer.Models/JournalEvent.cs , https://raw.githubusercontent.com/msarilar/EDEngineer/master/EDEngineer/Properties/Settings.settings , https://raw.githubusercontent.com/msarilar/EDEngineer/master/EDEngineer/Utils/System/ServerBridge.cs , https://api.github.com/repos/msarilar/EDEngineer/contents/EDEngineer.Models , https://api.github.com/repos/msarilar/EDEngineer/contents/EDEngineer.Models/Utils , https://api.github.com/repos/msarilar/EDEngineer/contents/EDEngineer/Utils , https://api.github.com/repos/msarilar/EDEngineer/contents/EDEngineer/Utils/System

ED Odyssey Materials Helper:
https://github.com/jixxed/ed-odyssey-materials-helper , https://github.com/jixxed/ed-odyssey-materials-helper/wiki , https://github.com/jixxed/ed-odyssey-materials-helper/releases (pages 1 to 26), https://raw.githubusercontent.com/jixxed/ed-odyssey-materials-helper/master/README.MD , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/releases?per_page=100 , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/releases/tags/3.1.10 , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/releases/tags/2.200 , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/releases/tags/3.3.0 , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/commits?per_page=3 , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/contents/ , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/contents/application/src/main/resources , https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/contents/application/src/main/resources/locale , https://edomh.nl/ , and under https://raw.githubusercontent.com/jixxed/ed-odyssey-materials-helper/master/application/src/main/resources/locale/ the files tab.hge.csv, tab.trade.csv, tab.bartender.csv, tab.overview.csv, tab.powerplay.csv, tab.colonisation.csv, tab.settings.csv, tab.wishlist.csv, tab.loadout.csv, tab.engineer.csv, menu.csv

Elite Log Agent:
https://github.com/DarkWanderer/Elite-Log-Agent , https://github.com/DarkWanderer/Elite-Log-Agent/releases , https://raw.githubusercontent.com/DarkWanderer/Elite-Log-Agent/master/README.md , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/releases?per_page=12 , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/ , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/EliteLogAgent , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/EliteLogAgent/Autorun , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/Plugin.Inara , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/Plugin.EDSM , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/DW.ELA.Plugin.EDDN , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/Controller , https://api.github.com/repos/DarkWanderer/Elite-Log-Agent/contents/Controller/Journal , and under https://raw.githubusercontent.com/DarkWanderer/Elite-Log-Agent/master/ the files EliteLogAgent/Autorun/ClickOnceAutorunManager.cs, Plugin.Inara/InaraEventConverter.cs, Plugin.EDSM/EdsmEventConverter.cs, Plugin.EDSM/EdsmPlugin.cs, DW.ELA.Plugin.EDDN/EddnEventConverter.cs, DW.ELA.Plugin.EDDN/EddnPlugin.cs, Controller/Journal/JournalMonitor.cs

SrvSurvey:
https://github.com/njthomson/SrvSurvey , https://github.com/njthomson/SrvSurvey/releases , https://raw.githubusercontent.com/njthomson/SrvSurvey/main/README.md , https://api.github.com/repos/njthomson/SrvSurvey/releases?per_page=100 , https://api.github.com/repos/njthomson/SrvSurvey/releases?per_page=100&page=2 , https://api.github.com/repos/njthomson/SrvSurvey/commits?per_page=3 , https://njthomson.github.io/SrvSurvey , https://github.com/njthomson/SrvSurvey/wiki , and under https://github.com/njthomson/SrvSurvey/wiki/ the pages About-SrvSurvey, Organic-Scanning, Surveying-Guardian-Sites, Human-Settlement-maps, Colonization, Colonisation-System-Update-Tool, Exploration, Searching-Space, Codex-Bingo, FAQ, Custom-overlay-positioning, Ram-Tah-Missions, Old-Journal-Processor, Adding-POI-to-a-Guardian-site

Other Odyssey companions:
https://github.com/bahuckel/EDEXO , https://api.github.com/repos/bahuckel/EDEXO/releases?per_page=3 , https://github.com/uruskan/EliteNexus , https://api.github.com/repos/uruskan/EliteNexus/releases?per_page=3 , https://alternativeto.net/software/elite-nexus/about/ , https://github.com/indevlin/EDLD , https://api.github.com/repos/indevlin/EDLD/releases?per_page=3 , https://github.com/iaincollins/icarus , https://api.github.com/repos/iaincollins/icarus/releases?per_page=3 , https://github.com/chrisbruford/knight-companion , https://github.com/corenting/EDCompanion , https://github.com/vovchisko/ed-void

EDCoPilot:
https://www.razzafrag.com/ , https://www.razzafrag.com/featurelist , https://www.razzafrag.com/blog , https://www.razzafrag.com/voice-commands , https://www.razzafrag.com/members , https://www.razzafrag.com/about , https://www.razzafrag.com/blank-page-1 , https://www.razzafrag.com/blank-page , https://www.razzafrag.com/general-5 , https://www.razzafrag.com/event-based-music-player , https://www.razzafrag.com/eula , https://www.razzafrag.com/sitemap.xml , https://www.razzafrag.com/pages-sitemap.xml , https://www.razzafrag.com/blog-posts-sitemap.xml , and under https://www.razzafrag.com/post/ the posts new-chit-chat-feature-with-user-customisation-option, how-to-make-custom-fleet-carrier-greetings, how-to-assign-specific-voices-to-spacechatter-characters, vr-overlay-for-oculus-using-openkneeboard, how-to-create-test-and-publish-an-edcopilot-time-trial-video-tutorial, hot-keys, edcopilot-voice-integration-with-open-ai-chatgpt, new-exo-mastery-features-patreon-exclusive-preview-period, new-trading-features, running-the-edcopilot-ui-on-a-separate-windows-device, using-the-new-multi-panel-feature, road-to-riches-now-enhanced, new-features-for-exobiologists, new-feature-faction-systems-reporting, space-chatter-new-feature-for-cloud-voice-users, user-customisation-space-chatter, changing-badly-pronounced-words, free-to-use-donate-if-you-like-it, automatic-course-plotting-troubleshooting, srv-time-trials-now-available, bookmark-notes-and-search-enhancements-imminent-release, new-features-in-the-last-30-days, ui-replacement-completed-some-music-and-sound-enhancements ; https://github.com/Razzafrag/EDCoPilot-Installer , https://github.com/Razzafrag/EDCoPilot-Installer/releases (pages 1 to 5), https://github.com/Razzafrag/EDCoPilot-Installer/releases/tag/v1.11.795 , https://api.github.com/repos/Razzafrag/EDCoPilot-Installer/releases?per_page=100 ; wiki pages under https://razzserver.com/dokuwiki/doku.php?id= : start, getting_started, release_notes, features, panels, settings, customization_options, faqs, troubleshooting, steam_deck_users, mining, time_trials, system_colonisation, power_play_2_enhancements, colonisation_progress_tracker, cargo_reminders, importing_a_route_from_the_spansh_galaxy_plotter, covasnext, set_up_remote_ui, vr_overlays, voice_attack_set_up, voice_attack, basic_installation_process, adding_cloud-based_tts_voice_providers, how_to_guide, fails_to_plot_course, third_party_app_integrations, feature_overviews, activity_checklists, system_info_panel, system_commands_panel, bookmarks_-_using_filters, system_colonisation_customisations, first_footfall_detection_doesn_t_work, can_t_find_game_journal_folder, automatic_binds_file_backups_and_how_to_restore_them, deepl_translation_-_setting_up, translation_services, panel_navigation_commands, ui_colors, time_trial_enhancements_-_nov_2026, custom_speech_extensions, auto-shields_when_on_foot, eddi_voice_integration, external_status_file, radio_player, saving_and_retrieving_surface_location_coordinates, surface_mining, user_interface_configurations, using_the_neutron_highway_plotter ; https://ratherrude.github.io/Elite-Dangerous-AI-Integration/50_EDCoPilot ; https://www.patreon.com/EDCoPilot

Pages that refused or failed: forums.frontier.co.uk threads (HTTP 403), cmdrs-toolbox.com (404), web.archive.org (blocked), https://github.com/EDDiscovery/EliteDangerousCore (404, matches the private-core notice), MattG's per-plugin pages on edjp.colacube.net (404, only download endpoints exist), https://www.razzafrag.com/faq (404), the EDCoPilot Command Reference PDF (not read).
