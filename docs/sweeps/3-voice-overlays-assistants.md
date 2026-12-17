# Sweep 3: voice, overlay, alert and assistant tools

What the spoken-alert, overlay, notification and AI-assistant tools around Elite Dangerous (game 4.5, December 2026) do that OpenEliteDangerous does not, and which of it belongs in the plan. Written 2026-12-17 against `docs/PLAN.md` (sections 3.5 Alerts and 3.11 Assistant matter most), `src/openelite/advisor/alerts.py` (the rules that exist today) and the pages in the sources list. Where a page could not be read, or a claim rests on a search snippet, the cell says "unverified".

Conventions in this report:

- Status.json carries two 32-bit bit fields. This report calls them B1 and B2 and writes a bit as `B1:23` (bit 23 of the first field) or `B2:6`. Bit numbers are from the community journal reference and from EDMC's `edmc_data.py`, which agree.
- "We have" cites the PLAN section. "done" means the rule is in `alerts.py` today; "planned" names the PLAN item; "missing" means neither.
- Severities use the app's own words: info, warn, danger.

## Correction found during the sweep

`alerts.py` defines the on-foot B2 bits one position too low: `F2_LOW_OXYGEN = 1 << 5`, `F2_LOW_HEALTH = 1 << 6`, `F2_COLD = 1 << 7`, `F2_HOT = 1 << 8`, `F2_VERY_COLD = 1 << 9`, `F2_VERY_HOT = 1 << 10`. Both the journal reference and EDMC put AimDownSight at B2:5, LowOxygen at B2:6, LowHealth at B2:7, Cold at B2:8, Hot at B2:9, VeryCold at B2:10, VeryHot at B2:11, GlideMode at B2:12. As written, "Suit oxygen low" fires when the player aims down sights, "Suit health low" fires on low oxygen, and "Suit temperature critical" fires on Hot or VeryCold. Fix before adding any rule that reads B2. Also useful and unused: B2:20 Supercruise Overdrive active, B2:21 Supercruise Assist active, B2:19 hyperdrive charging.

## Tool tables

### EDCoPilot (razzafrag, free, Windows)

Source: razzafrag.com home and feature list. TTS: Edge neural voices by default; Polly, Google, Azure, ElevenLabs optional. The only AI feature on the page is writing custom chatter lines "using ChatGPT"; no LLM talks to the game state. The feature list does not mention fuel or heat warnings.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Jump announcements | Scoopable or non-scoopable star ahead, undiscovered system, last visit and visit count | done for dangerous stars and non-scoopable with low fuel (3.5); visit history exists in state (3.1) but is not spoken | yes: add "first visit" and "last here N days ago" to the StartJump rule, one line | StartJump.StarClass, FSDJump.StarSystem, visited systems table |
| Docking reminders | Buy limpets and add crew with a per-ship minimum and "Nag Mode"; material trader full or empty | missing | yes: part of a pre-flight and docking checklist (Top 15, item 9) | Docked, Cargo.json limpet count, Loadout (collector or prospector limpet controllers), materials versus caps |
| Landing pad directions | Spoken pad direction and EDMC Overlay drawing of the pad | pad number spoken only (3.5) | yes: pad position words ("pad 32, green side, back row") from a pad table per station type; no overlay | DockingGranted.LandingPad, Docked.StationType, station pad layout table in `kb/` |
| Pirate scan and interdiction warnings | "warnings when a pirate scans you, attempts to warn of interdiction messages" | partial: `$Pirate_` NPC text and Interdicted event (3.5) | yes: extend the NPC text rule to scan and interdiction intents and to police scans (Top 15, item 2) | ReceiveText Channel npc, Message key prefixes; Interdicted.IsPlayer, Faction, Power |
| Other ship status | Past encounters and kill counts for a targeted ship | missing | no: PvP intelligence; Solo is the baseline (PLAN 6) | ShipTargeted |
| Road To Riches and exploration tasks | Bodies remaining in a Spansh route, biological scan progress, distance to next colony, colony perimeter warning | missing; exobiology distances are planned as tips (3.9) | yes: colony distance and progress (Top 15, item 11); route body lists belong with the map (3.6) | ScanOrganic (ScanType Log, Sample, Analyse; Genus), Status.json Latitude, Longitude, PlanetRadius, SAASignalsFound.Genuses |
| BGS tick announcement | Spoken when the tick is detected | missing | yes (Top 15, item 13) | tick.edcd.io/api/tick |
| High grade emissions candidates | Which systems nearby should have HGE for a state | HGE in this system is announced (3.5); HGE faction table exists in the KB (3.3) | later: a "where to farm G5" lookup on the engineering page, not an alert | Factions and states from FSDJump, KB HGE table |
| Prospector results | Spoken content of prospected asteroids | missing | later: when the mining guide lands (3.7) | ProspectedAsteroid.Materials, Content, MotherlodeMaterial |
| Wedding barge, funeral ship | Spoken when seen | missing | no | FSSSignalDiscovered |
| Chat readout and friends | Local, wing and squadron messages read aloud; friends online and offline; wing changes | missing | no: Solo baseline; a chat reader is a different product | ReceiveText, Friends, WingJoin |
| GalNet new since last session | Announced at start; "GalNet chatter" around stations | Galnet items mentioning the current system float up in This system (3.4); nothing spoken, no "new since last time" | yes (Top 15, item 14) | Galnet RSS, last-read timestamp in settings |
| Mission List | Warns about expiring and hand-in-ready missions | expiring within an hour, spoken (3.5); hand-in-ready missing | yes (Top 15, item 7) | MissionAccepted.Expiry, MissionRedirected, Missions, CargoDepot |
| Trade Route follow-up | Reminds at the target station and checks the market against the route's buy list | missing | later: with the trade guide and Spansh routes (3.7, 3.6) | Market.json, Docked, route from Spansh |
| Station Facts | Inara Galpedia text when approaching a station | Station services in This system (3.4) | no: Galpedia text is Inara's content | ApproachBody or SupercruiseExit, Inara |
| Faction Systems | Background check of influence and ranking | prose story of the current system (3.4) | later: other systems once Spansh station data is in (3.4 next) | EDSM or Spansh factions |
| Location finder, course plotting, bookmarks | Finds traders, brokers, sellers, hotspots; plots the galaxy map by voice; 120 recent destinations | material sources and trader coordinates exist (3.3); no plotting | no for plotting (needs keypresses, PLAN 6); bookmarks later with the map (3.6) | none |
| Panels (40 plus) | Voice Log, Session Progress, Blueprints, Mining Stats, Guidance Computer, Discovery Estimator, and more | eight views plus This system (3.1, 3.2) | later: Guidance Computer (bearing to a surface target) is the one most players miss; the rest is covered | Status.json Latitude, Longitude, Heading, PlanetRadius |
| Sound notifications | Encoded material collected, mission target scanned, hull below 40 percent, pirate threat | toast plus voice (3.5) | later: optional short sound per severity | none |
| Space Chatter, Crew Chatter, SRV Time Trials, music player, screenshot tools, translation | Immersion features | missing | no | none |
| EDMC Overlay integration | Pad and Guidance Computer drawn over the game | none; a separate top-most window was judged acceptable in `research/frontier-rules-and-capi.md`, default off | later: only as a text-only top-most window, after 3.5 per-rule switches | none |
| Telemetry | Startup, crash and external-call notices to its backend, kept 14 days | nothing leaves the PC by default (PLAN rule 3) | no | none |

### HCS VoicePacks (paid, Windows, built on VoiceAttack)

Sources: hcsvoicepacks.com home and "What's a voice pack". A pack is "Hundreds of commands and replies for flight, combat and navigation" with VoiceAttack as "the engine" that "hears you and presses the keys". The site says ASTRA "calls out what's happening in game, from missions to exploration" under the Singularity Plus membership (15 GBP a year). Which journal events the packs react to is not listed on any page that could be read; HCS packs commonly use EDDI for event reactions (unverified: the product pages returned 429). Prices: packs 21.99 GBP, Commander Pass 119.99 GBP a year.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Voice commands that press keys | Core product | out of scope (PLAN 6: no input to the game) | no | none |
| In-character replies to each command | Actor-recorded lines | none | no | none |
| Event callouts ("from missions to exploration") | Via Singularity Plus; exact event list unverified | journal and Status alerts, Windows voice (3.5) | no new rules identifiable from the pages; the lesson is tone: short, in-character lines and a mute switch | none |
| Hologram presence | Lip-synced hologram in the cockpit | none | no | none |
| HCS Hub | Installer and updater, sign-in with purchase email | installer planned (3.12) | no | none |

### VoiceAttack (paid, Windows)

Source: voiceattack.com. Version 2.2, 64-bit. "Add your voice as an extra controller with voice commands that YOU create"; macros from single key presses to "full virtual conversations using text-to-speech"; "Loops, control statements, variables, tokens and even a plugin interface".

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Voice to keypress | Core product | out of scope (PLAN 6) | no | none |
| Plugin interface | EDDI and EDCoPilot expose variables and commands to it | local API on 127.0.0.1 (3.1) | later: document the local API so a VoiceAttack or EDDI user can read our state; no work beyond docs | existing API |
| Dynamic TTS responses | Response sections with variables | speak field per alert (3.5) | no | none |

### EDDI (EDCD, free, Windows; standalone or VoiceAttack plugin)

Sources: EDDI wiki (home, event pages, Material Monitor, Galnet Monitor, Monitors, VoiceAttack Integration) and the default personality `eddi.json`. Around 260 events, each a Cottle script in an editable personality; in the default personality only "Friends status" and "Next destination" are disabled. Monitors: Cargo, Crime, EDDP, Galnet, Material, Mission, Ship. TTS: Windows voices, Amazon Polly, Azure. VoiceAttack plugin exposes typed variables such as `{BOOL:Status docked}` and `{TXT:Status legal status}` and runs `((EDDI <event>))` commands.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Per-event scripts with an on and off switch, editable text, personalities | Every event is a script the player can edit or disable; personalities are JSON files | fixed rules, global threshold and speed (3.5); per-rule switches planned (3.5 next) | yes: per-rule switch plus editable spoken line in YAML (Top 15, item 1) | none |
| Low fuel | "Triggered when your fuel level falls below 25% and in 5% increments thereafter" | once on B1:19 (3.5) | yes: repeat at 5 percent steps and add route awareness (Top 15, item 3) | Status.json Fuel.FuelMain, Loadout.FuelCapacity.Main, NavRoute.json StarClass |
| Fuel check, Insurance check, Limpet check, Crew check, Corrosive cargo check, Swapout check | Helper scripts run at docking or undocking that compare state against needs | rebuy risk and loans in "worth doing" (3.2) | yes: a pre-flight checklist spoken once at Undocked or Liftoff (Top 15, item 9) | Undocked, LoadGame.Credits, Loadout.Rebuy, Cargo.json, Loadout modules |
| Heat warning, Heat damage, Hull damaged, Shields down and up, Under attack, Cockpit breached | Journal events spoken | all done except shields up and cockpit breach (3.5) | later: "Shields restored" (ShieldState true) and "Cockpit breached, limited oxygen" are cheap | ShieldState.ShieldsUp, CockpitBreached |
| NPC attack commenced, NPC cargo scan commenced, NPC interdiction commenced | Derived from NPC comms before the event lands; "by" gives Pirate, Military, Bounty hunter, Cargo hunter | `$Pirate_` prefix only (3.5) | yes (Top 15, item 2) | ReceiveText Channel npc Message keys |
| Hyperdicted | Pulled out of hyperspace by Thargoids | Interdicted with IsThargoid gets the generic line (3.5) | yes: part of Thargoid awareness (Top 15, item 5) | StartJump then Interdicted.IsThargoid, Music.MusicTrack Unknown_Encounter |
| Near surface, Glide, Landing gear, Touchdown, Liftoff | Status-derived; the default Glide script says "Danger!" when gravity is above 4 g | none; high-gravity landings planned as a tip (3.9) | yes (Top 15, item 4) | ApproachBody, B2:12, Scan.SurfaceGravity of the body, B1:2 landing gear |
| Jet cone boost and Jet cone damage | Spoken with the boost value and damaged module | neutron warning before the jump (3.5) | later: "Boost applied, 300 percent" after JetConeBoost; low value | JetConeBoost.BoostValue, JetConeDamage.Module |
| Material threshold | Minimum, desired and maximum per material; "Material threshold" event with level and limit; "Material required report" from blueprints | caps only, at collection time (3.5); wishlist planned (3.3 next 1) | yes (Top 15, item 8) | MaterialCollected, Materials, wishlist shortfalls |
| Mission warning, Mission expired, Mission faction state, Mission check system and station | Warning "based on a set threshold" in minutes; checks when arriving whether a mission can be handed in here | expiry under an hour (3.5) | yes (Top 15, item 7) | MissionAccepted.Expiry, Missions.Active.Expires, Docked, FSDJump |
| Crime check system and station, Crime report, Security presence report | On arrival: are you wanted here, is there a bounty on you with this faction, security level of the system | LegalState words and FSDJump.Wanted (3.5); "wanted here" from the faction list planned (3.5 next) | yes: already planned; add "security: anarchy" line on arrival | FSDJump.Wanted, SystemSecurity, Factions with MyReputation, bounties from CommitCrime history |
| Signal detected | Type, source, faction, state, power, threat level, seconds remaining, unique in system | HGE only (3.5) | yes (Top 15, item 12) | FSSSignalDiscovered.SignalName, USSType, ThreatLevel, TimeRemaining, SpawningState, SpawningFaction, IsStation |
| Carrier jump request, engaged, jumped, cooldown, pads locked | Spoken with destination | missing | yes (Top 15, item 6) | CarrierJumpRequest.DepartureTime, CarrierJump, CarrierJumpCancelled |
| Galnet news published, Galnet latest news, unread report | Monitor polls the feed; categories; English, French, German; Powerplay templates discarded | Galnet in This system (3.4) | yes (Top 15, item 14) | Galnet RSS |
| Body report, Star report, System report, Star habitable zone, Report last scan value | Spoken scan summaries with value and terraforming notes | valuable bodies spoken (3.5) | later: value estimate per body (needs the exploration value formula in `kb/`) | Scan, SAAScanComplete, FSSDiscoveryScan |
| Scan organic distance | Says when you are far enough for the next sample | missing | yes (Top 15, item 11) | ScanOrganic, Status.json position, colony distance table |
| Ring hotspots detected, Asteroid prospected, Asteroid cracked | Mining callouts | missing | later with the mining guide (3.7) | SAASignalsFound.Signals, ProspectedAsteroid |
| Ship targeted | Pilot, rank, legal status, bounty, subsystem, power | wanted target with bounty (3.5) | no further | ShipTargeted |
| Entered CQC, Squadron events, Crew events, Powerplay merits and rank, Colonisation events, Community goal | Spoken | Powerplay in state (3.1); CGs planned as cards (3.4) | later: "Merits this session" is a one-liner once PP cycle time is tracked | PowerplayMerits, PowerplayRank (fields unverified here), Powerplay.TimePledged |
| VoiceAttack variables for everything | Typed variables and plugin contexts (say, speech, shutup, volume, setstate, jumpdetails, route) | local API (3.1) | no (see VoiceAttack table) | none |
| Lexicons | Pronunciation fixes for body names and sector names | none | yes, small: a pronunciation map for body designations ("AB 1" read letter by letter) before adding more spoken lines | none |

### Elite Observatory Core and bundled plugins (Xjph, free, Windows and Linux)

Sources: observatory.xjph.net (home, plugins, Explorer, custom criteria, Botanist, Herald, settings, Signal Monitor), `DefaultCriteria.cs`. Core: journal reader and Status.json monitor, "Read All", notifications to popup and basic Windows voice, plugins replace either. Explorer: 22 default criteria plus Lua custom criteria. Botanist: biological signal table with colony distance. Herald: Azure voices through the Observatory API (Patreon), own Azure key, or an OpenAI-compatible speech endpoint; v2.1.3. Signal Monitor (MattG): notable stellar phenomena, unregistered comms signals, listening posts. MattG also publishes Stellar Overlay and a notifications plugin (forum snippets only, unverified).

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Explorer default criteria (22) | LandableTerraformable, LandableRing, LandableAtmosphere, LandableHighG (over 29.4 m/s2, about 3 g), LandableLarge (radius over 18,000 km), HighValueMappable (ELW, AW, WW, terraformable; detail says Undiscovered, Unmapped, Terraformable), CloseOrbit, ShepherdMoon, CloseRing, DiverseLife (more than 7 bio signals), WideRing, SmallObject (under 300 km), HighEccentricity (over 0.9), Nested, FastRotation (under 8 h, not locked), FastOrbit (under 8 h), CloseBinary, CollidingBinary, GoodFSDBody (5 of 6 premium boost materials), GreenSystem, GoldSystem, UncommonSecondary | valuable planets and terraformables only (3.5) | yes: port the list as YAML rules with thresholds (Top 15, item 10) | Scan (Landable, SurfaceGravity, Radius, Rings, SemiMajorAxis, Eccentricity, RotationPeriod, OrbitalPeriod, TidalLock, Parents, Materials, AtmosphereType), FSSBodySignals, FSSAllBodiesFound |
| Custom criteria in Lua | `scan`, `parents`, `system`, `biosignals`, `geosignals`; Simple and Complex forms; `notify(title, detail, extendedDetail)`; handlers for jump, all bodies, body signals, discovery | knowledge in YAML (PLAN rule 6) | later: a YAML condition language is enough for the app; a scripting hook is a plugin feature, not a core one | same |
| Botanist | Per body: bio total, species scanned, analyzed, "Colony Distance" from the Codex | exobiology state (3.1) | yes (Top 15, item 11) | SAASignalsFound.Genuses, ScanOrganic, codex colony distance table |
| Signal Monitor | Notable Stellar Phenomena, unregistered comms signals, listening posts, configurable notification | HGE only (3.5) | yes (Top 15, item 12) | FSSSignalDiscovered.SignalName |
| Popup notifications | Display, corner, font, scale, duration, transparency, color | toasts in the app window (3.5) | later: desktop popups outside the app window (Windows toast) once the app is packaged (3.12) | none |
| Voice notifications | Windows voice, speed, voice selection, test button | Windows voice with threshold and speed (3.5) | no further | none |
| Herald | Azure or OpenAI-compatible speech, local cache of lines, voice and rate | none | later: optional cloud TTS with the player's own key, cache lines on disk; Edge neural voices (EDCoPilot's free default) are the first candidate | none |
| Read All | Replay of every journal file | full replay then tail (3.1) | no | none |
| Plugin bundles with built-in update | `.eop` files, auto-update per plugin | none | no for now | none |

### fredjk-gh Observatory plugins (free)

Source: github.com/fredjk-gh/ObservatoryPlugins. Aggregator (combined notification log), Archivist (exploration journals to a database), Fleet Commander (carrier companion; "jump cooldown timer" named as the favorite feature; Spansh carrier routing in beta), Helm (flight dashboard), Stat Scanner (records). Prospector and AutoUpdater deprecated.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Helm: low fuel warnings and scoopable-star advice along the neutron highway | Route-aware fuel | B1:19 once (3.5) | yes (Top 15, item 3) | NavRoute.json, Status.json Fuel, FSDJump.FuelUsed |
| Helm: high-gravity heads-up when approaching a high-gravity planet | Threshold not stated | planned tip (3.9) | yes (Top 15, item 4) | ApproachBody plus Scan.SurfaceGravity |
| Helm: route progress and session stats | Jumps left, distance | NavRoute read (3.1) | later: a route strip in the map (3.6) | NavRoute.json |
| Helm: limpet reminders, prospector and cargo info | Configurable | missing | yes (Top 15, item 9) | Cargo.json, Docked |
| Fleet Commander: jump countdown and cooldown | Timer from the request | missing | yes (Top 15, item 6) | CarrierJumpRequest.DepartureTime, CarrierJump |
| Aggregator | One log of every notification | recent alerts list in the API (3.5) | no further | none |
| Stat Scanner | Compares a scan with galactic records and personal bests | none | no: EDAstro records are a web lookup, not a session feature | Scan |

### Overlays: EDMCOverlay, EDMC Modern Overlay, LandingPad, EDR overlay, EDVRHUD, Stellar Overlay

Sources: Modern Overlay README (v0.9.2; fullscreen, borderless and windowed; Windows and Linux; "Backwards compatibility with EDMCOverlay"; standalone mode for SteamVR; an Overlay Controller for X and Y, anchor, justification and background per plugin), LandingPad README (pad position at starports and carriers, drawn in EDMC or through EDMCOverlay, green side setting), ED Recon manual (overlay standalone window with always-on-top toggles, SteamVR desktop placement), EDVRHUD README (SteamVR panels: jumps remaining, star type, warning panel for black hole, white dwarf and neutron, travel history, scan panel with values). The earlier research note already records the EDMCOverlay TCP protocol on 127.0.0.1:5010.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Text drawn over the game window | Separate top-most window, click-through; protocol shared by plugins | none; `research/frontier-rules-and-capi.md` allows a separate top-most window, default off | later: a single "last alert" text line in a top-most window, after per-rule switches; never a hook into the game | the alert stream |
| Landing pad diagram | Pad position by station type | pad number (3.5) | yes, in the app window and spoken; the overlay form later | DockingGranted.LandingPad, Docked.StationType |
| Dangerous star warning panel (EDVRHUD) | Visual warning for black hole, white dwarf, neutron | spoken and toast (3.5) | no further | StartJump.StarClass |
| Scan value panel (EDVRHUD, EDR "Current system") | Estimated values per body after honk, FSS and DSS | valuable bodies (3.5) | later: value estimate in the exploration guide (3.7) | Scan, FSSDiscoveryScan |
| Guidance to surface coordinates (EDR navigation, EDCoPilot Guidance Computer) | Heading, distance, altitude and pitch to a target | none | later: when the map can set a surface target (3.6) | Status.json Latitude, Longitude, Heading, Altitude, PlanetRadius |
| SteamVR placement | Standalone window placed as a desktop in the SteamVR dash | none | no: a windowed app already works that way; document it | none |

### COVAS:NEXT (RatherRude, Elite Dangerous AI Integration, MIT, free app, paid or local models)

Sources: docs index, Getting Started, Detailed overview, Event reactions, Actions, FAQ, LLM Internals, free setup, plugins, EDCoPilot integration, GitHub README. Feed to the model: an OpenAI-style chat with a system instruction describing game state, journal events as messages, and function calling in three categories (game, web, UI). Every journal event can be set to React, No react (known), or Hidden from the LLM, per character, with sub-options for InDanger (off while mining, on foot, or in supercruise with a route), ProspectedAsteroid (only chosen materials), ReceiveText (local, system, squadron, NPC), and Idle. Providers: OpenAI (recommended, "around $0.10 per hour"), Google AI Studio (free tier now "effectively unusable"), OpenRouter including `openrouter/free`, any OpenAI-compatible endpoint (Ollama at `http://localhost:11434/v1`, LM Studio at `http://localhost:1234/v1`), local AIServer; Anthropic and Mistral only through OpenRouter or LiteLLM. STT: OpenAI Whisper API, local whisper-medium, Parakeet plugin. TTS: OpenAI, Edge-TTS (free default), OS voices, Supertonic, Pocket-TTS, Kokoro, Phonon, ElevenLabs. Vision: screenshots to a vision model (optional). Read-only tools: Galnet news, system, station and body finder (Spansh), engineer, blueprint and material finder, stored ships and modules, fleet carriers, commander data; the rest press keys through bindings. No page mentions Frontier's EULA.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Three-state event visibility per event, per character | React, known, hidden; category toggles; search; import from another character | none; assistant planned (3.11) | yes: the same three states for what the assistant sees and for what is spoken (Top 15, items 1 and 15) | all journal events |
| Context-aware quiet | InDanger off while mining, on foot, or on a plotted route | fixed cooldowns (3.5) | yes (Top 15, item 1) | B1:22, B1:9 cargo scoop, B2:0, NavRoute.json |
| Keypress actions | Ship, SRV, on foot, galaxy map, docking, send message | out of scope (PLAN 6) | no | none |
| Read-only lookups | Spansh system, station and body finder; Galnet; internal finders for engineers, blueprints, materials, ships, modules, carriers, commander | the app has these as views (3.1 to 3.4) | yes: expose the same read-only functions to the assistant (Top 15, item 15) | existing state and KB |
| Vision | Screenshots sent to a vision model | excluded by LEGAL.md | no | none |
| Memory | "Remember Memories" tool, Gemma embedding plugin | none | later: per-session summary only, stored locally | none |
| Local and free providers | Ollama, LM Studio, OpenRouter free, local STT and TTS plugins | "local OpenAI-compatible server" named in 3.11 | yes: ship the two local endpoints as presets with the model name shown (3.11) | none |
| EDCoPilot integration | Dialogue shown in EDCoPilot; EDCoPilot as TTS; UI awareness summary | none | no | none |
| Generative UI, Quests | Model edits overlay components; scripted quests | none | no | none |
| Cost note in the FAQ | "$0.10 per hour" | none | yes: a cost line next to the provider picker (3.11) | none |

### EliteIntel (stone-alex, GPL-3.0, Windows and Linux)

Source: GitHub README. Voice assistant for ship systems, routes, trade, exploration, exobiology, colonization and pirate massacre missions; analysis such as a loadout breakdown or a reading of system signals; BindForge controls editor; HUD overlay; jukebox. LLM: LM Studio locally (the app installs and configures it), or Anthropic, OpenAI, xAI, Gemini, DeepSeek with the user's key. STT: Parakeet offline or Google cloud. TTS: Supertonic-3, one voice per ship. Data: "what the game journal reports" plus Spansh, EDSM and EDDN; "never reads game memory and never injects into the game process". No EULA mention.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Local-first model with guided install | Installs LM Studio on a capable GPU | 3.11 names a local server | later: link and example text for LM Studio and Ollama rather than installing them (PLAN rule 2) | none |
| Five cloud providers | Anthropic, OpenAI, xAI, Gemini, DeepSeek | 3.11 names Claude, ChatGPT, Gemini | yes: add any OpenAI-compatible base URL, which covers xAI, DeepSeek, OpenRouter | none |
| Per-ship voice and personality | Voice per ship in the fleet | one Windows voice (3.5) | no | Loadout.ShipID |
| Signal reading, loadout breakdown | Model explains system signals and the current build | This system prose (3.4), coverage table (3.3) | yes: these are exactly the summaries 3.11 should send | existing summaries |
| BindForge, jukebox, HUD overlay | Controls editor, music, overlay | none | no | none |

### Elite Dangerous Local AI Tie-In MCP (GWLlosa, MIT)

Source: glama.ai listing. A Model Context Protocol server that watches the journal, loads the last 24 hours at start, searches history by date, and exposes 43 plus tools and 17 plus resources (such as `elite://status/ship`) to Claude Desktop and other MCP clients; also generates EDCoPilot chatter.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| MCP server over the journal | Tools and resources for an external AI client | local HTTP API (3.1) | later: an MCP wrapper over the existing API is small and lets a player use their own desktop assistant without the app sending anything itself; keep the same summaries-only rule | existing API |
| 24-hour preload and date search | History queries | full replay (3.1) | no further | none |

### Stream Deck: streamdeck-elite (mhwlng, archived March 2025)

Source: GitHub README. Toggle buttons whose images follow game state (flight assist, gear, hardpoints, scoop, lights, night vision), pip buttons, alarm buttons (heat sink, chaff, SCB), FSD buttons with engaged, enabled and disabled images and a block reason (Docked, Landed, FsdCooldown), "Remaining Jumps In Route", limpet count, firegroup dial. Reads the bindings files and presses keys; the repository is read-only since 2025-03-07. No maintained successor was found in the pages read (unverified).

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| State-following button images | From Status bits and journal | state in the API (3.1) | no: the pressing half is out of scope and the showing half is the app window | B1 bits, NavRoute.json, Cargo.json |
| Profile switching on game state | Ship, SRV, on foot, menu | three looks, manual (PLAN rule 4) | later: auto-switch the app view on embark, disembark and docking is a cheap nicety | B2:0, B1:0, B1:26 |

### ED Recon, EDR (lekeno, Apache-2.0, EDMC plugin; manual v2.6.0.0)

Sources: README and the manual PDF. Sitreps on arrival (NOTAM, recently sighted outlaws, commanders who interdicted or killed others), real-time outlaw alerts with minimum bounty and maximum distance, known signals overview when the system map opens, destination services, exploration values on honk, FSS and DSS, points of interest with heading, distance, altitude and pitch, noteworthy materials on approach, service finders (`!if`, `!raw`, `!enc`, `!man`, `!staging`, `!htb`, `!gtb`, `!offbeat`), parking slots for carriers, landing pad location, squadron tags, Powerplay enemies, mining stats and a limpet restock reminder, exobiology biome insights with expected species, progress and the minimum distance for gene diversity, Spansh journey following with automatic waypoint advance, Discord webhooks (chat forwarding per channel with regex and karma filters, carrier flight plans, carrier buy and sell orders), overlay (EDMCOverlay, standalone window, SteamVR), sound effects per event type. The manual states that "Frontier also reviewed and praised EDR, confirming that its use of the player journal API is within their rules" (EDR's own claim). Commander profiles and karma come from reports sent to the EDR server; an account is needed to contribute.

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Commander intel, karma, outlaw alerts, squadron tags | Crowd-sourced PvP intelligence | none | no: PvP intel, Solo baseline, and it needs a server (PLAN 6) | ShipTargeted, Interdicted.IsPlayer |
| Sitrep on arrival | NOTAM plus recent activity | This system prose (3.4) | later: a "notable" line from Galnet and CGs is already planned | FSDJump |
| Known signals overview | When the system map opens | HGE only | yes (Top 15, item 12) | FSSSignalDiscovered, GuiFocus 7 |
| Destination services | Services at the next station | station services in This system (3.4) | yes, small: speak "destination has no shipyard" when the player sets a destination that lacks a service the Tonight card needs | Status.json Destination, Spansh or EDSM station services |
| Exploration value on honk, FSS and DSS | Per body estimates | valuable bodies (3.5) | later (3.7 exploration guide) | Scan |
| Points of interest with navigation | Heading, distance, altitude, pitch to a POI | KB sites planned as map markers (3.6) | later: Guidance to a surface target (see overlays) | Status.json position fields |
| Noteworthy materials on approach | Above-typical material densities | material sources table (3.3) | yes, small: "this body has Polonium at 1.2 percent" when a wishlist material is on the approached body | ApproachBody, Scan.Materials, wishlist |
| Limpet restock reminder | Before leaving the station | missing | yes (Top 15, item 9) | Undocked, Cargo.json |
| Exobiology biome insights and progress | Expected species, progress, minimum distance | planned tips (3.9) | yes (Top 15, item 11) | SAASignalsFound, ScanOrganic |
| Spansh journey following | Auto-advance waypoints, bodies to check, resume next session | none | later with the map (3.6) | FSDJump, Spansh route |
| Discord: carrier flight plan and market orders | Webhook posts, direct or through EDR | none | later: carrier flight plan to a webhook is the one squadron-friendly item; off by default | CarrierJumpRequest, CarrierTradeOrder (field names unverified) |
| Discord: chat forwarding | Per channel, regex and karma filters, AFK direct messages | none | no (Solo baseline; chat is out of scope) | ReceiveText |
| Service finders | Nearest IF, traders, brokers, staging station | material traders and brokers in KB (3.3) | yes: "nearest interstellar factors" belongs on the wanted alert's next step | KB stations, Spansh |

### BGS-Tally (aussig, EDMC plugin)

Source: README. Counts BGS, colonization, Powerplay and Thargoid War work per faction and system; automatic in-space and on-foot conflict zone tracking; carrier contents, orders and jumps; Discord-ready text, manual or "fully automatically" through webhooks; CMDR target logging with anonymous Inara lookups; tick time from "CMDR Zoy's Tick Detector".

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| BGS activity tally per tick | Missions, bounties, bonds, trade, CZs by faction and system | none | later: a "what I did for whom since the tick" panel fits This system (3.4) and needs the tick time first | MissionCompleted.FactionEffects, RedeemVoucher, MarketSell, Bounty, FactionKillBond, tick time |
| Tick detection | External service | none | yes (Top 15, item 13) | tick.edcd.io/api/tick |
| Discord posting | Webhooks, automatic | none | no by default; later as an opt-in post of the tally text | none |
| CMDR targeting and Inara lookup | Logs other players | none | no (Solo baseline, privacy) | ShipTargeted |

### Remote notification tools: ED AFK Notifier, Yo7, Observatory Telegram Notifier ("EDAlert" style)

No tool named "EDAlert" was found in any search; the closest are these. ED AFK Notifier (Go): watches the journal and sends Telegram or Gotify messages for shields down or up, hull damage, ship destroyed, all missions completed, optional fighter damage and kill counts. Yo7 (Python, MIT): Discord webhook or sound when a commander chats, per channel. Observatory Telegram Notifier: forwards Observatory notifications to Telegram (page not read; listed on the plugins page).

| Feature | They have | We have | Worth adding? | Journal event or data it needs |
|---|---|---|---|---|
| Push a subset of alerts to a phone | Telegram, Gotify, Discord webhook | none | later: a single webhook URL field, off by default, with the sentence "these alert titles leave the PC" (PLAN rule 3); danger severity only by default | the alert stream |
| AFK combat watch | Shields, hull, destroyed, missions complete | hull and shields spoken (3.5) | later: covered by the push option above | HullDamage, ShieldState, Died, MissionCompleted |
| Commander chat alert | Discord or sound per channel | none | no | ReceiveText |

### "Kai" style assistants

No Elite Dangerous tool or persona named "Kai" was found in the searches run for this sweep (unverified: the name may be a personality name inside one of the tools above). COVAS:NEXT and EliteIntel are the two active representatives of the category and are covered above.

## Frontier's EULA and AI tools

- The current EULA on frontier.co.uk (updated 23 July 2024) adds a clause that bars using the game or its online features "in any machine learning or artificial intelligence ("AI") tool for any purpose", including training LLMs, developing AI tools or systems, and generating AI images, text, video or synthetic voice. The English page returned 403 and 404 to the fetcher; the wording here is from `docs/research/frontier-rules-and-capi.md` (read earlier) and a search snippet of the Korean copy, so the exact English text is unverified in this sweep.
- The copy served on Steam (`store.steampowered.com/eula/359320_eula_0`) is older and has no AI clause; it has 3(c) "use cheats, automation software, hacks, mods, or any other unauthorized software", 3(d) "use any unauthorized software that harvests or otherwise collections information about others or the Game", 3(e) "use any robot, spider, scraper, or other automated or manual means to access the Game", and 4.5 "You may not collect or harvest any information or data from the Game".
- None of COVAS:NEXT (docs, FAQ, README), EliteIntel, the MCP tie-in or EDCoPilot mentions the clause. EDCoPilot's own EULA only disclaims affiliation with Frontier. ED Recon's manual claims a Frontier review of its journal use (its own statement, pre-dating the AI clause).
- Consequence for 3.11, unchanged: the assistant receives the app's text summaries only; no journal files, no screenshots, no vision provider, no keypresses, and the Settings page says so in one sentence. The two things the field does that the app must not copy are screenshots to a vision model and the model pressing keys.

## Alert rules worth having

Rules already in `alerts.py` are listed with "(done)" so the table is complete. B1 and B2 are the two Status.json bit fields.

| Condition | Trigger (exact journal event and field, or Status bit) | Severity | Spoken line (short) |
|---|---|---|---|
| Interdiction in progress (done) | B1:23 rising | danger | "Interdiction. Submit or fight." |
| Pulled out of supercruise (done) | Interdicted, Submitted true or false, Interdictor, IsPlayer, IsThargoid | warn | "Interdicted by {name}." |
| Thargoid hyperdiction | Interdicted.IsThargoid true after StartJump.JumpType Hyperspace; Music.MusicTrack Unknown_Encounter as a marker | danger | "Hyperdicted. Thargoids. Boost away, do not fire." |
| Pirate announces a cargo scan | ReceiveText Channel npc, Message key starting `$Pirate_` and containing scan wording (EDDI maps these to "NPC cargo scan commenced") | warn | "Pirate scanning your cargo." |
| Pirate announces attack or interdiction | ReceiveText Channel npc, `$Pirate_` keys with attack or interdiction wording | danger | "Pirate attack incoming." |
| Police or bounty hunter scan | ReceiveText Channel npc, `$Police_` and `$BountyHunter_` keys (key names unverified; confirm against live logs) | info or warn when wanted | "Security scan." |
| Being scanned (done) | Scanned.ScanType Cargo, Crime, Cabin, Data | info | "Cargo scan." |
| Cargo scan with stolen goods (done) | Scanned.ScanType Cargo and Cargo.json Stolen count above 0 | danger | "Cargo scan, you carry stolen goods." |
| Cargo illegal at destination | Cargo.json names against the destination system's government and the KB legality table; fire at NavRoute set or FSDJump arrival | warn | "{commodity} is illegal here." |
| Wanted on arrival (done) | FSDJump.Wanted or Location.Wanted true; Docked.Wanted true | warn | "You are wanted in this system." |
| Legal state change (done) | Status.json LegalState in Wanted, Hostile, IllegalCargo, Speeding, PassengerWanted, Warrant | warn or danger | "You are wanted here." |
| Bounty with a faction you are about to dock with | Docked.StationFaction.Name matches a faction with an unpaid bounty from CommitCrime history | warn | "This station's faction holds a bounty on you. Dock elsewhere or pay at Interstellar Factors." |
| Crime committed (done) | CommitCrime.CrimeType, Fine, Bounty, Faction | warn | "Crime recorded, {type}." |
| Notoriety rising | Statistics.Crime.Notoriety at login; between logins count CommitCrime with CrimeType murder and related types (live notoriety is not in Status.json; unverified) | warn | "Notoriety {n}. Rebuy costs more and Interstellar Factors may refuse you." |
| Under attack (done) | UnderAttack.Target You, Fighter, Mothership | danger | "Under attack." |
| Hostile contact (done) | B1:22 rising while in main ship | warn | "Hostile contact." |
| Shields down (done) | ShieldState.ShieldsUp false; B1:3 falling while B1:22 | danger | "Shields down." |
| Shields restored | ShieldState.ShieldsUp true | info | "Shields up." |
| Hull low (done) | HullDamage.Health under 0.5, PlayerPilot true, Fighter false | warn or danger | "Hull {pct} percent." |
| Cockpit breached | CockpitBreached | danger | "Canopy breached. Oxygen timer running." |
| Heat warning (done) | HeatWarning; B1:20 rising | warn or danger | "Heat warning." |
| Heat while scooping | B1:11 and B1:20 both set | danger | "Overheating while scooping. Pull away from the star." |
| Heat damage (done) | HeatDamage | danger | "Taking heat damage." |
| Fuel low (done) | B1:19 rising | warn | "Fuel low." |
| Fuel steps | Status.json Fuel.FuelMain divided by Loadout.FuelCapacity.Main crossing 20, 15, 10, 5 percent | warn then danger | "Fuel {pct} percent." |
| No scoopable star before the tank runs dry | NavRoute.json StarClass per hop versus average FSDJump.FuelUsed and Fuel.FuelMain | warn | "No scoopable star for {n} jumps. Fuel lasts {m}." |
| Next star not scoopable with low fuel (done) | StartJump.StarClass not in K G B F O A M and fuel under 50 percent | info | "Next star cannot be scooped." |
| SCO burning fuel | B2:20 set for more than a few seconds with Fuel.FuelMain under 25 percent | warn | "Overdrive is burning fuel." |
| Neutron, white dwarf or black hole ahead (done) | StartJump.StarClass N, D classes, H | warn | "Neutron star ahead. Throttle down." |
| Jet cone boost applied | JetConeBoost.BoostValue | info | "Boost applied, {value} times." |
| Jet cone damage | JetConeDamage.Module | warn | "Cone damaged {module}." |
| High gravity approach | ApproachBody.Body with Scan.SurfaceGravity above 14.7 m/s2 (1.5 g); say the figure | warn | "High gravity, {g} g. Approach shallow and slow." |
| High gravity glide | B2:12 rising on a body above 1.5 g | danger | "Gliding into {g} g. Do not go below the glide path." |
| Landing gear not down near surface | Status.json Altitude under 2 km, B1:21 set, B1:2 clear, speed from Status not available: use Altitude trend | warn | "Gear up." |
| Thargoid war system | FSDJump.ThargoidWar or Location.ThargoidWar present: CurrentState, WarProgress, RemainingPorts, EstimatedRemainingTime | warn | "Thargoid war system, state {state}." |
| Thargoid presence in system | FSSSignalDiscovered with USSType `$USS_Type_NonHuman;` and ThreatLevel; AX conflict zone SignalName (exact `$Warzone_TG` strings unverified); Status.json LegalState Thargoid (meaning unverified) | warn | "Non-human signal, threat {n}." |
| Thargoid pulse (done) | SystemsShutdown | danger | "Systems shut down." |
| Signal sources worth a stop | FSSSignalDiscovered SignalName for listening posts, unregistered comms, notable stellar phenomena, installations; TimeRemaining for expiring USS | info | "Listening post in system." |
| High grade emissions (done) | FSSSignalDiscovered.USSType `$USS_Type_VeryValuableSalvage;`, ThreatLevel, SpawningState, SpawningFaction | info | "High grade emissions." |
| Conflict zone present | FSSSignalDiscovered SignalName `$Warzone_PointRace_*` variants (exact strings unverified) with SpawningFaction | info | "Conflict zone here, {faction} versus {faction}." |
| Mission expiring (done) | MissionAccepted.Expiry minus now under 60 minutes | warn | "Mission expires in {m} minutes." |
| Mission expiring, escalation | Same, at 30 and 10 minutes, and when a jump is started away from the destination | warn then danger | "Ten minutes left on {mission}." |
| Mission ready to hand in here | Docked.StationName equals DestinationStation of a mission whose objectives are complete (MissionRedirected, CargoDepot, Missions) | info | "{n} missions can be handed in here." |
| All missions complete | MissionCompleted leaves no active mission with incomplete objectives | info | "All missions complete." |
| Material at cap (done) | MaterialCollected.Name count equals the KB cap | info | "{material} full." |
| Material threshold (wishlist) | MaterialCollected or MaterialTrade changes a material to or past a wishlist target | info | "{material} reached {n}, enough for {blueprint}." |
| Invitation, promotion, codex, valuable body, bio signals (done) | EngineerProgress.Progress Invited; Promotion; CodexEntry.IsNewEntry; Scan.PlanetClass in ELW, WW, AW or TerraformState Terraformable; SAASignalsFound.Genuses | info | "New codex entry." |
| Exploration criteria (new) | Scan fields per the Observatory list: Landable and SurfaceGravity above 29.4; Radius above 18,000 km; Eccentricity above 0.9; RotationPeriod under 28,800 s and TidalLock false; Parents nesting; Rings versus SemiMajorAxis; FSSBodySignals count above 7 | info | "Landable, three g." |
| Exobiology distance | ScanOrganic ScanType Sample at position P1; Status.json Latitude and Longitude with PlanetRadius give distance; threshold from the genus colony table | info | "Far enough for the next sample." |
| Docking granted or denied (done) | DockingGranted.LandingPad; DockingDenied.Reason NoSpace, TooLarge, Hostile, Offences, Distance, ActiveFighter, NoReason, RestrictedAccess | info or warn | "Pad {n}." |
| Pad direction | DockingGranted.LandingPad with Docked.StationType pad table | info | "Pad {n}, green side, far end." |
| Pre-flight: rebuy | Undocked when LoadGame.Credits is under Loadout.Rebuy | warn | "You cannot afford the rebuy." |
| Pre-flight: limpets | Undocked with a limpet controller in Loadout and Cargo.json limpets 0 | info | "No limpets on board." |
| Pre-flight: crew and SLF | Undocked with a fighter hangar and no active crew (Loadout plus CrewHire or CrewAssign state) | info | "Fighter bay but no pilot." |
| Pre-flight: corrosive cargo | Cargo.json contains a corrosive commodity and Loadout has no corrosion-resistant rack | warn | "Corrosive cargo without a resistant rack." |
| Carrier jump scheduled | CarrierJumpRequest.DepartureTime; count down at 10, 5 and 1 minutes | info then warn | "Carrier jumps in {m} minutes." |
| Carrier jump done and cooldown | CarrierJump; cooldown length from the game, stated in Settings (unverified) | info | "Carrier arrived. Cooldown {m} minutes." |
| Carrier jump cancelled | CarrierJumpCancelled | info | "Carrier jump cancelled." |
| Powerplay cycle ending | Clock: Thursday 07:00 UTC; Powerplay.TimePledged at login | info | "Cycle ends in {h} hours." |
| BGS tick | tick.edcd.io/api/tick changes (poll every 10 minutes) | info | "BGS tick detected." |
| Server status | ed-server-status.orerve.net status not "Good" (live response today: `{"status": "Good", "message": "", "code": 1}`) | warn | "Frontier reports server trouble: {message}." |
| Pirate nearby (done) | ReceiveText `$Pirate_` keys | warn or danger | "Pirate nearby." |
| Ship destroyed (done) | Died.KillerName, KillerShip or Killers | info | "Ship destroyed." |
| Friends online, wing changes | Friends.Status, WingJoin | not worth a rule | none |

## Top 15 additions

1. **Per-rule switches with three states and context quiet.** Every alert rule gets an id, a default state (spoken, shown only, off), an editable spoken line, and a cooldown, stored in a YAML file under `kb/alerts/` with the thresholds in the table above. Add COVAS:NEXT's context rules: hostile-contact and interdiction rules stay quiet while mining (B1:9 cargo scoop out in a ring), while on foot (B2:0), and in a station; exploration rules stay quiet in the bubble if the player wants. Settings shows the rules as a plain table with a test button per rule. This is the PLAN 3.5 "per-rule switches" item made concrete, and it is a prerequisite for everything below, since each addition increases the number of spoken lines.

2. **NPC intent from comms.** EDDI turns `ReceiveText` NPC messages into "NPC cargo scan commenced", "NPC interdiction commenced" and "NPC attack commenced" with the source (pirate, military, bounty hunter, cargo hunter) a few seconds before the `Scanned` or `Interdicted` event. The app has the `$Pirate_` prefix check; extend it with a table of message keys to intent and source, learned from the player's own journals (log unknown `$` keys to a file so the table grows). Spoken lines: "Pirate scanning your cargo", "Pirate attack incoming", "Security scan". Severity rises to danger if Cargo.json has stolen or illegal goods.

3. **Route-aware fuel check.** Helm and EDDI's "Fuel check" both compute whether the plotted route has a scoopable star before the tank runs dry. Read NavRoute.json star classes, the average `FSDJump.FuelUsed` of the last jumps, `Status.json Fuel.FuelMain` and `Loadout.FuelCapacity.Main`; at NavRoute write time and after each jump say how many jumps remain before fuel and whether a scoopable star comes first. Repeat the low fuel line at 20, 15, 10 and 5 percent (EDDI does 25 then every 5). Add the B2:20 Supercruise Overdrive marker so a long SCO burn with a low tank gets one warning.

4. **High-gravity approach and glide.** Observatory marks landable bodies above 29.4 m/s2 for explorers; Helm warns on approach; EDDI's Glide script says "Danger!" above 4 g. On `ApproachBody` look up the body's `Scan.SurfaceGravity` from the scanned-bodies table (fall back to EDSM for an unscanned body) and speak the g figure above 1.5 g with the standard advice (shallow approach, gear early, no boosting). On B2:12 glide entry over such a body, danger severity. On `Touchdown` on a body above 2 g, say "Lift off straight up, full thrust" once. This is PLAN 3.9's high-gravity tip delivered as an alert.

5. **Thargoid awareness.** `FSDJump.ThargoidWar` and `Location.ThargoidWar` carry CurrentState, WarProgress, RemainingPorts and EstimatedRemainingTime; say the state on arrival and show it in This system (3.4). Treat `Interdicted.IsThargoid` after a hyperspace `StartJump` as a hyperdiction with its own line, and use `Music.MusicTrack` Unknown_Encounter as a marker for an encounter when no event has fired. Report non-human signal sources with threat level from `FSSSignalDiscovered`. Confirm the exact AX conflict zone SignalName strings against live journals before shipping that part.

6. **Carrier jump countdown and cooldown.** `CarrierJumpRequest.DepartureTime` gives the departure; count down at 10, 5 and 1 minutes, say "lockdown" when the pads lock (the game locks pads a few minutes before departure; the exact minutes should come from the carrier KB table, unverified), announce `CarrierJump` and start the post-jump cooldown timer, cancel on `CarrierJumpCancelled`. Fleet Commander's author names the cooldown timer as the plugin's favorite feature. Show the timer on the Tonight page header while a jump is scheduled.

7. **Mission timers done properly.** Keep the one-hour warning, add 30 and 10 minute steps, and a line when the player jumps away from a mission destination with under 30 minutes left. Add "ready to hand in here" at `Docked` by matching destination station and objective state (MissionRedirected, CargoDepot, Missions), and "all missions complete" after the last `MissionCompleted` (ED AFK Notifier's one useful trigger). Mission names come from the `_Localised` field; strip the mission type prefix for speech.

8. **Material thresholds tied to the wishlist.** EDDI's Material Monitor has minimum, desired and maximum per material and a "Material required report" from blueprints. The app already has caps; once the wishlist exists (3.3 next 1), each wishlist shortfall becomes a desired level, and `MaterialCollected` or `MaterialTrade` reaching it speaks "{material} reached {n}, enough for {blueprint}". Keep the cap line. Show the same levels on the materials view as a thin marker, no new page.

9. **Pre-flight and docking checklist.** One spoken summary at `Undocked` (and `Liftoff` on a planet) built from EDDI's helper scripts: rebuy versus credits (LoadGame.Credits, Loadout.Rebuy), limpets versus controllers (Cargo.json, Loadout), fighter bay without crew, corrosive cargo without a resistant rack, SCO drive heat note on first undock in a new ship. At `Docked`: material trader full-or-empty line when the station has a trader and a material is at cap or on the wishlist (EDCoPilot), pad position words from `DockingGranted.LandingPad` and `Docked.StationType` with a small pad layout table in `kb/` (LandingPad plugin, EDR landing). Each item is a rule under item 1, so a player can keep the pad line and drop the rest.

10. **Exploration callouts from Observatory's 22 default criteria.** Port the criteria and their thresholds (listed in the Observatory table) into `kb/alerts/exploration.yaml` as conditions over `Scan`, `FSSBodySignals` and `FSSAllBodiesFound`, including the system-wide GreenSystem and GoldSystem checks and the "5 of 6 premium boost materials" body. Keep the existing ELW, WW, AW and terraformable rule as the HighValueMappable entry with "undiscovered" and "unmapped" in the detail. These feed both alerts (3.5) and the exploration guide (3.7). A Lua hook is not needed; a YAML condition set with the same fields covers the published custom criteria that matter.

11. **Exobiology colony distance and progress.** Botanist shows the Codex colony range per genus; EDDI's "Scan organic distance" and EDR's progress line say when the player is far enough. Add a genus-to-distance table in `kb/` (Codex values), record the position at each `ScanOrganic` ScanType Sample from Status.json Latitude, Longitude and PlanetRadius, and speak "far enough" once the great-circle distance passes the table value, plus "{species} complete, {value} credits" on ScanType Analyse. Show per body: signals found (`SAASignalsFound.Genuses`), sampled, analyzed. This is PLAN 3.9's sample distance tip as a live rule.

12. **Signal monitor.** One rule set over `FSSSignalDiscovered`: non-human signal sources with threat level, conflict zones with the two factions (from SpawningFaction and the system's Conflicts list), listening posts, unregistered comms signals, notable stellar phenomena, installations and megaships, and a "USS expires in {s} seconds" detail from TimeRemaining. Mark the first of each type in a system (EDDI's `unique`). Show the list in This system as "signals here" so the player does not need the system map.

13. **Clock awareness: BGS tick, Powerplay cycle, server status.** Poll `https://tick.edcd.io/api/tick` every ten minutes (ISO 8601 string); speak "BGS tick" once and show "tick {n} hours ago" where This system shows influence. Compute the Powerplay cycle end (Thursday 07:00 UTC, a fixed schedule, not in the journal) and show "cycle ends in {h} h" on the Powerplay panel with a one-hour spoken warning if the player is pledged (Powerplay event at login). Poll `https://ed-server-status.orerve.net/` (verified today: `{"status": "Good", "message": "", "code": 1}`) every five minutes and raise a warn alert with the message when status is not "Good". All three are tiny requests to public endpoints with no player data; list them in Data and sync.

14. **GalNet new-since-last-session digest.** EDCoPilot announces new entries since the last session; EDDI's Galnet monitor polls the feed, keeps read state, offers categories and discards the Powerplay template items. Store the last-read timestamp, at session start speak "{n} new GalNet articles" with the titles on request, mark read, and keep the existing This system behavior of floating items that mention the current system. Reading a whole article aloud is a button, not an alert.

15. **Assistant feed design for 3.11, taken from COVAS:NEXT and EliteIntel.** Build the assistant on the same three-state visibility as item 1: for each journal event category the player chooses sent, summarized, or hidden; the default sends summaries only (ship, location, fuel, legal state, missions, the Tonight cards) and hides chat, friends and commander names. Give the model read-only functions that mirror the app's views (system and station lookup through the existing EDSM and Spansh clients, engineer, blueprint and material finders, stored ships and modules, carrier state, Galnet), and no action that presses keys or reads the screen. Provider picker: Claude, OpenAI, Gemini, plus "OpenAI-compatible base URL" with Ollama (`http://localhost:11434/v1`) and LM Studio (`http://localhost:1234/v1`) presets, which also covers OpenRouter, xAI and DeepSeek; show COVAS:NEXT's cost note ("around $0.10 per hour" on OpenAI) next to the picker. Show each reply next to the summary that produced it, and keep the EULA sentence from LEGAL.md on the same page.

## Not worth copying

- **Anything that presses keys or reads the screen**: VoiceAttack and HCS commands, COVAS:NEXT and EliteIntel game actions, Stream Deck buttons, COVAS:NEXT vision, EDCoPilot course plotting and "Auto Jump". Excluded by PLAN 6 and LEGAL.md; the AI clause makes screenshots to a model a hard no.
- **Commander intelligence**: EDR karma, outlaw alerts, sitrep commander lists, BGS-Tally CMDR logging with Inara lookups, EDCoPilot "past encounters and kill counts". PvP-oriented, needs a server or a third-party lookup of other players, and Solo is the baseline.
- **Chat forwarding and chat readout**: EDR Discord forwarding, Yo7, EDCoPilot message readout, friends online and wing changes. Different product; privacy cost for no Tonight value.
- **Immersion layers**: EDCoPilot Space Chatter, Crew Chatter, Deep Space Chatter, music player, sound sample packs, SRV Time Trials; HCS holograms and actor voices; EliteIntel jukebox and per-ship voices; COVAS:NEXT generative UI and quests. Not what this app is for.
- **Cloud TTS as a Patreon perk** (Herald via the Observatory API): the voice itself is fine as an opt-in with the player's own key, but the app will not run a paid relay.
- **Generic screenshot tools** (EDCoPilot rename, convert, post to Discord): out of scope.
- **Lua scripting for criteria** (Observatory): a YAML condition set covers the app's needs and matches PLAN rule 6; scripting belongs in a plugin system, which is not planned.
- **Stat Scanner record comparisons**: EDAstro records are a website lookup, and the app has no exploration-record feature planned.
- **Spansh "journey" following with clipboard waypoints** (EDR, EDCoPilot "next carrier jump"): clipboard-driven plotting is a workaround for not being allowed to plot; revisit only if the map (3.6) wants a "copy next system" button.
- **Telemetry and crash reporting to a backend** (EDCoPilot): PLAN rule 3.

## Sources

All read on 2026-12-17.

Read successfully:

- https://www.razzafrag.com/
- https://www.razzafrag.com/featurelist
- https://www.razzafrag.com/eula
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/30_description/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/25_reactions/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/20_actions/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/10_faq/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/advanced/llmInternals/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/advanced/freeSetup/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/plugins/
- https://ratherrude.github.io/Elite-Dangerous-AI-Integration/50_EDCoPilot/
- https://github.com/RatherRude/Elite-Dangerous-AI-Integration
- https://github.com/EDCD/EDDI/wiki
- https://github.com/EDCD/EDDI/wiki/Carrier-jump-request-event
- https://github.com/EDCD/EDDI/wiki/Material-threshold-event
- https://github.com/EDCD/EDDI/wiki/Near-surface-event
- https://github.com/EDCD/EDDI/wiki/Mission-warning-event
- https://github.com/EDCD/EDDI/wiki/Low-fuel-event
- https://github.com/EDCD/EDDI/wiki/Galnet-news-published-event
- https://github.com/EDCD/EDDI/wiki/NPC-cargo-scan-commenced-event
- https://github.com/EDCD/EDDI/wiki/Signal-detected-event
- https://github.com/EDCD/EDDI/wiki/Glide-event
- https://github.com/EDCD/EDDI/wiki/Material-Monitor
- https://github.com/EDCD/EDDI/wiki/Galnet-Monitor
- https://github.com/EDCD/EDDI/wiki/Monitors
- https://github.com/EDCD/EDDI/wiki/VoiceAttack-Integration
- https://raw.githubusercontent.com/EDCD/EDDI/develop/SpeechResponder/eddi.json (default personality, read in five parts)
- https://observatory.xjph.net/
- https://observatory.xjph.net/usage/plugins
- https://observatory.xjph.net/usage/plugins/explorer
- https://observatory.xjph.net/usage/plugins/explorer/customcriteria
- https://observatory.xjph.net/usage/plugins/botanist
- https://observatory.xjph.net/usage/plugins/herald
- https://observatory.xjph.net/release/herald
- https://observatory.xjph.net/usage/settings
- https://observatory.xjph.net/usage/plugins/thirdparty/signalmonitor
- https://raw.githubusercontent.com/Xjph/ObservatoryCore/master/ObservatoryExplorer/DefaultCriteria.cs
- https://github.com/fredjk-gh/ObservatoryPlugins
- https://www.hcsvoicepacks.com/
- https://hcsvoicepacks.com/pages/whats-a-voice-pack
- https://voiceattack.com/
- https://github.com/mhwlng/streamdeck-elite
- https://github.com/lekeno/edr
- https://raw.githubusercontent.com/lekeno/lekeno.github.io/master/ED%20Recon%20-%20The%20Missing%20Manual.pdf (v2.6.0.0; text extracted locally with pypdf)
- https://github.com/aussig/BGS-Tally
- https://github.com/EDCD/TickDetector
- https://github.com/superkeefo/Yo7
- https://github.com/tommyblue/ED-AFK-Notifier
- https://github.com/bgol/LandingPad
- https://github.com/SweetJonnySauce/EDMCModernOverlay
- https://github.com/sencercoltu/EDVRHUD
- https://github.com/stone-alex/eliteintel
- https://glama.ai/mcp/servers/bnrkhmvp3c
- https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/edmc_data.py
- https://elite-journal.readthedocs.io/en/latest/Status%20File.html
- https://elite-journal.readthedocs.io/en/latest/Travel.html
- https://elite-journal.readthedocs.io/en/latest/Combat.html
- https://elite-journal.readthedocs.io/en/latest/Station%20Services.html
- https://elite-journal.readthedocs.io/en/latest/Exploration.html
- https://elite-journal.readthedocs.io/en/latest/Other%20Events.html
- https://elite-journal.readthedocs.io/en/latest/Fleet%20Carriers.html
- https://elite-journal.readthedocs.io/en/latest/Startup.html
- https://store.steampowered.com/eula/359320_eula_0
- https://ed-server-status.orerve.net/ (live call)

Attempted, not readable:

- https://www.frontier.co.uk/legal/eula (404), https://www.frontier.co.uk/legal/eula/en (403), https://frontier.co.uk/legal/eula (403), https://frontier.co.uk/legal/eula/ko (403; the AI clause was seen only in a search snippet of this page)
- https://www.hcsvoicepacks.com/products/astra and https://www.hcsvoicepacks.com/products/singularity-plus (429 on three attempts)
- https://www.nexusmods.com/elitedangerous/mods/8 (403)
- https://observatory.xjph.net/usage/notifications (404)
- https://github.com/EDCD/EDDI/wiki/Speech-Responder, /Status-Monitor, /Mission-Monitor, /Crime-Monitor (the wiki served its home page; these pages do not exist under those names)
- forums.frontier.co.uk threads (MattG's Observatory plugins, Elite Observatory, "What's Frontier's Position on Voice Attack?") were seen as search snippets only; reddit.com was not used.

Local files: `docs/PLAN.md`, `docs/LEGAL.md`, `docs/research/ecosystem-and-apis.md`, `docs/research/frontier-rules-and-capi.md`, `src/openelite/advisor/alerts.py`.
