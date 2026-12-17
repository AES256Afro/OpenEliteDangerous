# Elite Dangerous third-party ecosystem and APIs

Research for OpenEliteDangerous, a desktop companion for Elite Dangerous 4.x (Odyssey). Written 2026-12-17. All sources were read on 2026-12-17 unless noted. Game version at time of writing: 4.5 ("Copperhead" update per the EDDiscovery 20.1.1 release notes).

Access notes. The following sites return HTTP 403 or 503 to the automated page fetcher used for this research: www.edsm.net (documentation pages), inara.cz, spansh.co.uk (the site is a JavaScript app and renders no text), downloads.spansh.co.uk (listing), www.elitedangerous.com (most pages), forums.frontier.co.uk, elite-dangerous.fandom.com. Where a documentation page could not be read, the facts below come from (a) the public API itself, called once with plain `curl` and the response recorded, (b) client code that uses the API (EDMC, EDDI, EDMC plugins), and (c) search-engine snippets of the page. Each such case is marked.

Conventions: "Y" has the feature, "P" partial or via plugin, "N" no. Sizes are the HTTP `Content-Length` of the gzip file on 2026-12-17.

---

## Part A. Tools

### A.1 EDMC (Elite Dangerous Market Connector)

- What: reads the player journal and the Frontier Companion API (cAPI), and sends market, shipyard, outfitting and journal data to EDDN, EDSM and Inara. Small tkinter window; the plugin ecosystem does most user-facing work.
- Platform and tech: Windows installers (x64, x86). Linux from source (documented). macOS only from source with python.org CPython; the wiki warns about Homebrew's broken `tk`. Python 3.13 per `.python-version`. GPL-2.0-or-later.
- Version: Release/6.1.2, published 2026-01-29. 6.x added a Plugin Browser.
- Data: journal files, cAPI (OAuth2 PKCE via `edmc://` protocol handler), ships.json and modules.json generated from EDCD/coriolis-data by `coriolis-update-files.py` (hull mass, FSD constants, module masses). Core plugins: `edsm.py` (journal upload to `api-journal-v1`), `inara.py` (event batching to `inapi/v1`), EDDN, Coriolis and EDSY export links.
- Worth adopting: the killswitch mechanism, the EDSM discarded-events list, the Inara batching model (one request per 35 s per commander), rate-limit header handling.
- Weaknesses: no built-in analysis or UI beyond status; depends on plugins; no native macOS build; the old plugin list on the wiki is unmaintained (the Plugin Browser is the current channel).
- Sources: https://github.com/EDCD/EDMarketConnector ; https://api.github.com/repos/EDCD/EDMarketConnector/releases/latest ; https://github.com/EDCD/EDMarketConnector/wiki/Running-from-source ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/.python-version ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/edsm.py ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/inara.py ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/coriolis-update-files.py

### A.2 EDMC plugins worth knowing

All are Python modules loaded into EDMC. Status read from each repo on 2026-12-17.

| Plugin | What it does | Status, license | Source |
|---|---|---|---|
| BGS-Tally (aussig) | Tallies BGS, Colonisation, Powerplay merits and Thargoid War activity per faction and system; conflict zones, carrier activity, CMDR interactions; posts Discord-ready text or auto-posts via webhooks. Uses Inara (CMDR lookups), EDSM (systems, bodies, stations for colonisation), a tick detector. | Active. MIT | https://github.com/aussig/BGS-Tally |
| EDMC-Canonn | Passive science collector: codex entries, FSS signals, AX zones, hyperdictions, NHSS levels, carrier positions. Also POI overlay (Canonn patrols, Guardian and Thargoid sites, GMP), nearest-station and commodity search commands, Canonn news feed, surface bearing (`canonn dest`). Talks to Canonn cloud functions. | Active. GPL-3.0 | https://github.com/canonn-science/EDMC-Canonn |
| EDMCOverlay (inorton) | Windows-only helper process that draws text and rectangles over the game window. Listens on 127.0.0.1:5010 for newline-delimited JSON (`id,text,size,color,x,y,ttl`, plus `rect`). Windowed and borderless only. | Old but still the de facto protocol. MIT | https://github.com/inorton/EDMCOverlay |
| edmcoverlay2 | Linux reimplementation of the same TCP protocol. | | https://github.com/pan-mroku/edmcoverlay2 |
| EDMC Modern Overlay (SweetJonnySauce) | Cross-platform (Windows, Linux incl. Flatpak) replacement; fullscreen, borderless and windowed; per-plugin placement UI; backwards compatible with EDMCOverlay. This is the current "click-through overlay" project; the README does not state the rendering method. | v0.9.2. GPL-3.0 | https://github.com/SweetJonnySauce/EDMCModernOverlay |
| HabZone (Marginal) | Shows the habitable zone (ELW, WW, AW, MR bands) after scanning the primary star. | Unmaintained; fork R4m8o/HabZone-edmc6 keeps it working. GPL-2.0+ | https://github.com/Marginal/HabZone |
| EDMC-Massacres | Table of accepted massacre missions, kills required per faction and stack ratio; reads two weeks of logs on start. | Low activity. No license file. | https://github.com/CMDR-WDX/EDMC-Massacres |
| EDMC-Pioneer (Silarn) | Exploration value estimates (terraforming, first scan and map bonuses), per-body breakdown, overlay, EDSM import once per system. Needs ExploData for its SQLite store. | Active. GPL-2.0+ | https://github.com/Silarn/EDMC-Pioneer |
| EDMC-BioScan (Silarn) | Predicts genus and species per body from body properties and galactic region, with value ranges; tracks sample distance in real time; radar in overlay. Sources: Canonn Biosheet, Codex NSP spreadsheet, klightspeed's region map, EDSM for nebula stars. | Active (v2.7+). GPL-2.0+ | https://github.com/Silarn/EDMC-BioScan |
| EDR, ED Recon (lekeno) | CMDR intel and danger warnings, bounty and Powerplay hunting, trading and exploration guidance, overlay; uses Inara API. | Active. Apache-2.0 | https://github.com/lekeno/edr |
| EDMC_SpanshRouter (norohind fork) | Copies the next Spansh neutron waypoint to the clipboard; calls `POST /api/route` and polls `/api/results/{job}`. | Personal fork, minimal maintenance. | https://github.com/norohind/EDMC_SpanshRouter |
| EDSM and Inara plugins | Built into EDMC core (`plugins/edsm.py`, `plugins/inara.py`), not separate downloads. | | see A.1 |
| Others on the wiki list | EDAstro uploader (Silarn), FCMS (fleet carrier sync), Hutton Helper, LandingPad, Discord Presence, StreamSource, Telemetry, Mineral Magpie, Triumvirate. | Mixed | https://github.com/EDCD/EDMarketConnector/wiki/Plugins |

The wiki page itself says its list is unmaintained and last verified around the Python 3.7 move (2020).

### A.3 EDDiscovery

- What: "captain's log" and 2D/3D map. Travel history, ship history and loadouts (power management), materials and commodities, missions, expedition planning, Scan and Surveyor panels, Docking and Travel overlay panels, Bindings panel, engineering recipes, action-language scripting, voice output and voice control add-ons, DLL and Python plugins, OBS overlays.
- Platform and tech: Windows (C#, .NET, Visual Studio solution). Linux via Mono with limits. No macOS.
- Data: EDSM, Spansh (3D map data and lookups), Inara, EDDN, IGAU, EDAstro, Coriolis, EDSY, Canonn plugin. Reads journals locally or downloads them from Frontier for console commanders.
- Version: Release_20.1.1, published 2026-12-17 (Copperhead modules, Elite 4.5 crime events, ring scans in planet summary).
- License and status: Apache-2.0 for the public parts only. The README states that from 26/11/26 the core parts are private and no longer on GitHub because of AI scraping concerns. Treat it as source-available at best from now on.
- Worth adopting: the panel model (dockable, pop-out), expedition planning, estimated scan values, the Docking panel, bindings display.
- Weaknesses: Windows-only WinForms UI, dense and dated interface, core now closed.
- Sources: https://github.com/EDDiscovery/EDDiscovery ; https://api.github.com/repos/EDDiscovery/EDDiscovery/releases/latest

### A.4 Elite Observatory (Core and plugins)

- What: journal reader that forwards events to worker plugins and notifier plugins. "Read All" replays all journals; "Start Monitor" tails the folder and `Status.json`.
- Platform and tech: Windows (.NET 8, C# 9), installer and portable builds. Linux via Wine 10+. Native Linux planned for v2.0. MIT.
- Version: Core v1.5.2 (2026-10-01), aligned with journal changes of Odyssey 4.4.1. 1.2.9 added Trailblazers and Powerplay 2.0 journal support, 1.2.10 colonisation events, 1.5.1 `ControllingPower`.
- Core plugins: Explorer (interesting bodies, codex criteria, Lua custom criteria), Botanist (genetic sampling tracker), Herald (voice notifications; Azure or OpenAI TTS for Patreon patrons or with your own Azure key), Photographer, Communicator (chat).
- fredjk's plugins (MIT, repo fredjk-gh/ObservatoryPlugins): Aggregator (combined notification log), Archivist (exploration journals to a database), Fleet Commander (carrier jump timer; beta adds Spansh carrier routing), Helm (flight dashboard: fuel, gravity warnings, route tracking, prospector and cargo), Stat Scanner (compares discoveries with records). Prospector (mineable rings and hotspots, cargo) is deprecated and folded into Helm. AutoUpdater deprecated. Plugins ship as `.eop` bundles.
- MattG's plugins (closed, forum-distributed): BioInsights (species prediction and value), Evaluator (system value breakdown, map thresholds, auto-routing of high-value bodies), GeoPredictor, Signal Monitor, Telegram.
- Worth adopting: `.eop` plugin bundles with in-place updates, Lua custom criteria, persistent notifications, Herald's TTS design.
- Weaknesses: exploration-centric, no engineering, no map, Windows-first.
- Sources: https://observatory.xjph.net/ ; https://observatory.xjph.net/release ; https://github.com/Xjph/ObservatoryCore ; https://api.github.com/repos/Xjph/ObservatoryCore/releases/latest ; https://github.com/fredjk-gh/ObservatoryPlugins ; https://github.com/Xjph/ObservatoryCore/wiki/Botanist ; https://github.com/Xjph/ObservatoryCore/wiki/Explorer ; MattG plugin thread (forum, 403 at read time; facts from search snippets): https://forums.frontier.co.uk/threads/mattgs-observatory-plugins.589466/

### A.5 Elite Dangerous Odyssey Materials Helper (EDOMH, jixxed)

- What: material tracker for Odyssey (on-foot) and ship engineering. Flags materials worth picking up, shows what each blueprint, suit or weapon upgrade and engineer unlock needs, wishlists (importable from EDSY, Coriolis or its own ship editor), loadout designer with upgrade previews, fleet carrier stock and order tracking, AR overlay that highlights data-port relevance, Bartender overlay, community goals view.
- Platform and tech: Java (Gradle), JavaFX UI. Installers for Windows (MSI), Linux (deb, rpm, zip) and macOS arm64 (dmg, unsigned). Auto-updater builds and portable builds.
- Version: 3.17.1, published 2026-12-17 (419 stars, 3,123 commits, Crowdin translations, 6+ languages).
- Data: journals, Frontier API, EDSY and Coriolis imports.
- License: source MIT; official binaries contain proprietary components and are covered by a EULA (no reverse engineering or redistribution).
- Worth adopting: wishlist model with per-blueprint grade tracking, import of builds to derive a shopping list, the Bartender trade overlay, native macOS build.
- Weaknesses: Java runtime footprint, no map or routing, exploration not covered.
- Sources: https://github.com/jixxed/ed-odyssey-materials-helper ; https://api.github.com/repos/jixxed/ed-odyssey-materials-helper/releases/latest ; https://edomh.nl/

### A.6 EDEngineer (msarilar)

- What: Windows overlay tracking blueprint progress in real time from logs; shopping list, thresholds, favorites, toast when a favorite becomes craftable, multi-commander.
- Status: archived by the owner on 2025-07-04, read-only. MIT. C#. Horizons-era; no Odyssey on-foot materials.
- Source: https://github.com/msarilar/EDEngineer

### A.7 EDDI (EDCD)

- What: event-to-speech companion. Speech Responder with editable Cottle scripts and personalities; monitors for Journal, Status, Commander, Ship, Cargo, Material, Mission, Crime, Navigation, Fleet Carrier and Galnet; VoiceAttack plugin exposing variables; TTS via Windows voices, Amazon Polly or Azure.
- Platform and tech: Windows, C# WPF. Apache-2.0. Version Release/5.0.5 (2026-08-03). VoiceAttack 2 required for the plugin.
- Data: journals, Status.json, Frontier API, EDSM, Spansh, EDDN, Inara (has a built-in read-only Inara key for lookups), Galnet.
- Worth adopting: its service layer is the best open reference for Spansh and EDSM clients (see Part B), the Navigation Monitor route model, the mission monitor.
- Weaknesses: Windows-only, speech-first, no map, cloud voices cost money.
- Sources: https://github.com/EDCD/EDDI ; https://api.github.com/repos/EDCD/EDDI/releases/latest ; https://raw.githubusercontent.com/EDCD/EDDI/develop/LICENSE.md

### A.8 EDCoPilot (razzafrag)

- What: free voice assistant with 40+ information panels (bodies and stations, inventories, blueprint requirements, statistics), course plotting by click or voice, where-to-buy and where-to-sell lookups, mined-materials prices, Voice Log, multiple UI instances for simpits, VR via overlay apps, tablet via SpaceDesk. TTS: Edge by default; Polly, Google, Azure, ElevenLabs optional. Works with VoiceAttack and HCS packs. Collects startup, crash and external-call telemetry (14-day retention).
- Platform: Windows (MSI). Closed source, donation funded. Version 1.11.795 (installer filename at read time).
- Weaknesses: closed, Windows-only, no public API.
- Source: https://www.razzafrag.com/

### A.9 Inara (web)

- What: commander profile with fleet, inventory, missions, ranks and credits synced from EDMC, EDDI and other clients; engineer blueprints with crafting lists and "missing components"; galaxy and station search; market and trade data; community goals; squadrons; BGS faction history; Powerplay; Galnet archive; SLEF loadout import and export. The site is a reference for most players.
- Status: active; the maintainer (Artie) has said he has no plans to stop (forum, 2023). Only accepts Live-galaxy data since Update 14 (2022-11-29).
- Access note: inara.cz returned HTTP 503 (Retry-After 3600) to the fetcher on 2026-12-17; the site pages were not read. API details in Part B come from client code and search snippets.
- Sources: https://inara.cz/elite/inara-api-docs/ ; https://inara.cz/elite/inara-api-devguide ; https://inara.cz/elite/inara-impexp-slef (snippet) ; https://forums.frontier.co.uk/threads/moment-of-silence-for-eddb-io.615957 (snippet)

### A.10 EDSM (web)

- What: star map and flight log site. Commander flight logs (uploaded by EDMC, EDDI, EDDiscovery), 3D galaxy map, system and body pages, estimated values, stations with market, shipyard and outfitting, factions and traffic, Powerplay dump, codex dump, nightly dumps and a documented JSON API with a personal API key for commander data. Database around 83 million systems (search snippet).
- Access note: documentation pages returned HTTP 403 to the fetcher; the API itself answers plain requests and was exercised directly (Part B).
- Sources: https://www.edsm.net/en/api-v1 ; https://www.edsm.net/en/api-system-v1 ; https://www.edsm.net/en/nightly-dumps (all 403 at read time) ; live calls recorded in Part B.

### A.11 Spansh (web)

- What: route plotters (neutron, galaxy plotter with fuel and supercharge model, exact plotter, tourist, riches / road to riches, exobiology, trade, fleet carrier), system, station and body search with rich filters, nearest-system lookup, system dumps by id64, nightly galaxy dumps. Patreon funded. The site is a single-page app; no written API documentation exists (a Reddit thread from late 2026 asks for it and gets "read the network tab").
- Access note: spansh.co.uk renders no text to the fetcher; downloads.spansh.co.uk returns 403 to it. Endpoints in Part B were confirmed by EDDI's source and by direct calls.
- Sources: https://spansh.co.uk/ ; https://www.patreon.com/spansh (snippet) ; https://lr.eu.psf.lt/r/EliteDangerous/comments/1josg7t/where_can_i_find_a_good_documentation_for_spansh (snippet)

### A.12 Coriolis (EDCD edition)

- What: ship outfitting tool, React app; data from EDCD/coriolis-data; export links from EDMC, EDDI, EDDiscovery; SLEF import added later (Inara forum snippet). Hosted at coriolis.io (also coriolis.edcd.io).
- Status: EDCD/coriolis last commits 2026-04-24 (merges from Brighter-Applications, which now does most maintenance). coriolis-data last commits 2026-04-24. Ships directory includes Python Mk II (`python_nx`), Type-8, Mandalay, Cobra Mk V, Corsair (`imperial_corsair`), Panther Clipper, Kestrel, Type-11 Prospector, Caspian Explorer (`explorer_nx`). The Copperhead (game 4.5, Dec 2026) is not in the April 2026 data.
- License: MIT for code (JS, CSS, HTML, SVG) only; the game data JSON is Frontier IP under Frontier's terms.
- Sources: https://github.com/EDCD/coriolis ; https://api.github.com/repos/EDCD/coriolis/commits?per_page=3 ; https://github.com/EDCD/coriolis-data ; https://api.github.com/repos/EDCD/coriolis-data/contents/ships ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/LICENSE.md

### A.13 EDSY (taleden)

- What: ship outfitting simulator in plain JavaScript (`edsy.js`, `eddb.js` data, pako for compression). Imports journal `Loadout` events and SLEF, exports SLEF and to Inara; build and retrofit tools, insurance and discount settings, experimental mode, 12 UI languages.
- Status: repo pushed 2026-12-11, so current. No license file in the repo (GitHub reports license null): all rights reserved by default; the page states Frontier assets are used with permission for non-commercial purposes.
- Sources: https://github.com/taleden/EDSY ; https://api.github.com/repos/taleden/EDSY ; https://edsy.org/ ; https://forums.frontier.co.uk/threads/edsy-the-ship-outfitting-tool-formerly-known-as-e-d-shipyard-reimagined-redesigned-reborn.518673/ (snippet)

### A.14 SLEF (Ship Loadout Exchange Format)

- JSON envelope: `header` (`appName`, `appVersion`, optional `appURL` and custom properties) and `data`, where `data` is the journal `Loadout` event verbatim; an array can carry several loadouts. Supported by Inara (import and export; POST `externalslefimport` to the `appURL` to push back), EDSY, Coriolis (import), EDOMH (wishlists from EDSY and Coriolis). This is the format we should import and export.
- Source: https://inara.cz/elite/inara-impexp-slef (snippet; page 503 at read time)

### A.15 edtools.cc

- What: mining and utility pages: Rares, Distances matrix, Sphere (populated systems within a radius), List tool with visiting route, Road to Riches, Massacre mission sources, Miner's Tool, Hotspots (Bubble, Pleiades, Colonia), Mining Missions, Multiple minerals prices, predefined hotspot lists. Selenium tool marked obsolete in Odyssey, RES search unmaintained. No API or export. No exobiology page (`/exo` returns 404).
- Source: https://edtools.cc/

### A.16 ED Astrometrics (EDAstro, CMDR Orvidius)

- What: galaxy maps, charts and graphs, interactive galaxy map (ELW, stellar phenomena and organics pins, local travel path from journals), sector viewer, galactic records, GEC (Galactic Exploration Catalog) POIs, travel video creator, ship name generator. Database about 209 million systems. Data from EDDN, EDSM and its own uploader API (EDDiscovery, EDMC plugin). Not for profit, Patreon.
- API: see Part B.
- Sources: https://edastro.com/ ; https://edastro.com/api-info.html ; https://edastro.com/api-details.html ; https://edastro.com/galmap

### A.17 Canonn and Bioforge

- Canonn Research Group runs: Canonn API v2 (Strapi) at https://api.canonn.tech with staging on :2053; a set of Google Cloud Functions at `us-central1-canonn-api-236217.cloudfunctions.net` (query, postEvent, postStatus, submitKills, submitNHSS, gec, nearest, linkDecode, whitelist); EDMC-Canonn; CanonnED3D-Map (all-sites 3D map); Bioforge; colony finder and colony operations trackers; Guardian ruins map.
- Bioforge: static site (BSD-3-Clause) built from `data/samples.json`, which a Python script rebuilds from the Canonn biostats API (`query/biostats/{genus}` for 21 genera). Shows per species and variant: counts, reward, must-have and codex materials, dominant body type and atmosphere, region shares, temperature, gravity, pressure and distance percentiles, 48-bin density ridges.
- Sources: https://github.com/canonn-science ; https://github.com/canonn-science/bioforge ; https://raw.githubusercontent.com/canonn-science/bioforge/main/tools/build_samples_data.py ; https://github.com/canonn-science/Canonn-GCloud ; https://raw.githubusercontent.com/canonn-science/Canonn-GCloud/master/query/function/main.py ; https://raw.githubusercontent.com/canonn-science/CAPIv2-Docs/master/docs/api/environments.md ; https://canonn.science/ (timed out at read time)

### A.18 EDCodex

- Community directory of third-party tools, threads, videos and sites; entry IDs up to 675; RSS feeds; "an API exists and export is planned". Useful for a tools list, not as a data source.
- Source: https://edcodex.info/

### A.19 VoiceAttack and HCS Voicepacks

- VoiceAttack: Windows voice command software, $10 registration key, v2.2 (64-bit). HCS Voicepacks: paid voice packs built on VoiceAttack (individual packs around 17 GBP, Odyssey premium bundle 49.99 GBP, Commander Pass 119.99 GBP per year); GRAVITY adds Odyssey on-foot commands, Exobiology add-on requires GRAVITY. Both current. EDDI and EDCoPilot integrate with VoiceAttack.
- Sources: https://voiceattack.com/ ; https://voiceattack.com/purchase.aspx ; https://hcsvoicepacks.com/products/ad-astra-subscription ; https://www.hcsvoicepacks.com/products/elite-dangerous-space-odyssey-starter-pack (snippets)

### A.20 Mobile companion apps

- Frontier's official iOS companion app (2015) was never updated and is gone; no dated shutdown notice was found.
- EVA (iOS, also macOS on Apple silicon): third-party, cAPI-based with EDSM flight log sync and EDDN market updates; last compatibility note is game 3.3 (2019) and a 2020 forum thread says "no longer working". Treat as dead.
- ED Agent (iOS, EDSM data, not affiliated) and TradePad Pro (Android, listing dated 2026) exist; neither reads journals (phones cannot).
- Sources: https://apps.apple.com/gb/app/eva/id1098763533 ; https://forums.frontier.co.uk/goto/post?id=6880515 (snippet) ; https://apps.apple.com/ee/app/ed-agent/id1475378812 ; https://apkpure.com/elite-dangerous-tradepad-pro/com.phantomapps.edtradepadpro/amp (snippets)

### A.21 ED-IBE and Trade Computer Extension

- ED-IBE (Duke-Jones): Windows C# .NET 4.6 trading tool with local MySQL, EDDB-based system data, EDSM and cAPI links. Last push 2018-10-21. Abandoned.
- Trade Computer Extension Mk.II (Eventure): Windows overlay trading assistant; Mk.I retired; latest version seen 1.9.6.8; forum thread active in 2024; current status unclear. Thread returned 403 at read time.
- Sources: https://github.com/Duke-Jones/ED-IBE ; https://api.github.com/repos/Duke-Jones/ED-IBE ; https://forums.frontier.co.uk/threads/trade-computer-extension-mk-ii.223056/ (snippet)

### A.22 EDRefCard

- Web app that renders printable reference cards from a `.binds` file (13 control categories, QWERTY/QWERTZ/AZERTY, 101 controllers, public card catalog, bindings migration tool). Original Python repo (richardbuckle/EDRefCard, MIT) archived 2024-09-17 and superseded by brammmers/edrefcard2 (v2.1.0 on the site).
- Sources: https://edrefcard.info/ ; https://github.com/richardbuckle/EDRefCard

### A.23 ED Tutorials

- No site named "ED Tutorials" or "edtutorials" was found. Guide sources that exist: Frontier's help and video tutorials (https://www.elitedangerous.com/help), the player-run Galactic Academy (https://community.elitedangerous.com/en/thegalacticacademy), the Fandom wiki, and Inara's guides. Search results only, pages not read.

### A.24 Frontier official pages and feeds

- Galnet: https://www.elitedangerous.com/news/galnet (403 to the fetcher). RSS feed works: https://www.elitedangerous.com/news/galnet/feed.xml (the old https://community.elitedangerous.com/galnet-rss redirects there with 301), `Cache-Control: max-age=900`. JSON:API backing the site: `https://cms.zaonce.net/{lang}/jsonapi/node/galnet_article` (Drupal JSON:API; `sort=-published_at`, `page[limit]`, `page[offset]`); a live call on 2026-12-17 returned an article published 2026-12-17T12:00:46Z. Images at `https://hosting.zaonce.net/elite-dangerous/galnet/{field_galnet_image}.png`.
- Community goals: official list at https://www.elitedangerous.com/community/goals (403 to the fetcher). Undocumented JSON used by the site: `https://api.orerve.net/2.0/website/initiatives/list?lang=en` with `Accept: application/json`; live call returned `{"activeInitiatives":[]}` (no CG running at read time). Inara also lists CGs and exposes them to EDMC via `setCommunityGoal` events.
- Trailblazers stats page: https://www.elitedangerous.com/en-US/news/trailblazers-journey-so-far (403 at read time; snippet: 23,423 systems colonised, 42,226 claims, undated).
- Sources: https://gist.github.com/neilser/64a32a1afc8d4e659fb9d03a299789a3 ; live calls above.

### A.25 EDDB (closed)

- EDDB (eddb.io) shut down in April 2023 after the maintainer found no successor; EDMC removed its EDDB plugin; the EDPN "new EDDB" project did not replace it. Inara, Spansh and EDSM took over system, station and market lookups; they never depended on EDDB (they consume EDDN directly).
- Sources: https://forums.frontier.co.uk/threads/closed-eddb-a-site-about-systems-stations-commodities-and-trade-routes-in-elite-dangerous.97059/post-10123554 ; https://forums.frontier.co.uk/threads/any-news-on-edpn.621851 (snippets)

### A.26 Abandoned or not updated for Odyssey / 4.x

- EDEngineer (archived 2025), ED-IBE (2018), EVA (2019), HabZone original (fork lives), EDMCOverlay original (works but Windows-only and old; Modern Overlay replaces it), ATEL-EDMC (deprecated, replaced by Silarn's EDAstro plugin), L3-37, CGThresholds, edstats, EDRefCard v1 (replaced by v2), edtools Selenium and RES tools, Frontier's own mobile app, EDDB. Observatory's Prospector and AutoUpdater plugins are deprecated in favor of Helm and built-in updates.

---

## Part B. APIs and data sets

### B.1 EDSM API

- Base: `https://www.edsm.net/`. All responses JSON. GET for reads; POST accepted. Documentation pages returned 403 to the fetcher on 2026-12-17, so the endpoint list below is from EDMC and EDDI client code, the kayahr/edsm client (22 functions), and direct calls.
- `api-v1`: `system` (params `systemName` or `systemId`/`systemId64`, flags `showId`, `showCoordinates`, `showPermit`, `showInformation`, `showPrimaryStar`, `includeHidden`), `systems` (several names), `sphere-systems` (`systemName` or `x,y,z`, `radius` up to 100 ly, `minRadius`, same show flags), `cube-systems` (`size` up to 200 ly). Live call `api-v1/system?systemName=Sol&showCoordinates=1&showInformation=1&showPrimaryStar=1&showId=1` returned `{"name":"Sol","id":27,"id64":10477373803,"coords":{...},"information":{allegiance, government, faction, factionState, population, security, economy, secondEconomy, reserve},"primaryStar":{type,name,isScoopable}}`. `sphere-systems?systemName=Sol&radius=10&showCoordinates=1` returned an array with `distance`, `bodyCount`, `name`, `coords`, `coordsLocked`.
- `api-system-v1`: `bodies`, `estimated-value`, `stations`, `stations/market`, `stations/shipyard`, `stations/outfitting` (by `systemName`+`stationName` or `marketId`), `factions`, `traffic`, `deaths`. Live `bodies?systemName=Sol` returned `bodyCount: 40` and bodies with `discovery` data, types and sub types.
- `api-logs-v1` (needs `commanderName` and `apiKey`): `get-logs` (`systemName`, `systemId64`, `startDateTime`, `endDateTime`, `showId`; EDDI also sends `fullSync=1`, undocumented), `get-position`, `set-log` (legacy), `get-comment`, `set-comment`, `get-comments`.
- `api-commander-v1` (needs `commanderName` and `apiKey`): `get-ranks`, `get-credits`, `get-materials` (`type=materials|data|cargo`), inventory. EDSM API keys are personal and come from https://www.edsm.net/settings/api; a commander can keep the profile private, in which case these calls need the key.
- `api-journal-v1` (POST): the upload path EDMC uses. Form fields `commanderName`, `apiKey`, `fromSoftware`, `fromSoftwareVersion`, `fromGameVersion`, `fromGameBuild`, `message` (JSON array of journal events). `GET api-journal-v1/discard` returns the list of event names EDSM does not want. Response `msgnum`: 1xx OK, 2xx fatal, 5xx retry later. Test uploads go to `https://beta.edsm.net/`.
- `api-status-v1/elite-server`: game server status.
- Rate limits: not published on a page that could be read. EDMC and EDDI read `X-Rate-Limit-Remaining` and `X-Rate-Limit-Reset` and sleep until reset when remaining hits 0 (EDDI pauses below 5). My live calls did not include those headers; read responses carry `Cache-Control: max-age=86400`, so cache system lookups for a day. A forum thread exists on the question (403 at read time).
- Terms: none found beyond the API key being personal. Attribution to EDSM is customary.
- Sources: https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/edsm.py ; https://raw.githubusercontent.com/EDCD/EDDI/develop/StarMapService/StarMapService.cs ; https://raw.githubusercontent.com/EDCD/EDDI/develop/StarMapService/EdsmStarMapLog.cs ; https://kayahr.github.io/edsm/ ; https://forums.frontier.co.uk/threads/edsm-api-how-many-queries-per-min-allowed.517364 (403) ; live calls 2026-12-17.

### B.2 EDSM nightly dumps

Base `https://www.edsm.net/dump/`. Sizes from `Content-Length` on 2026-12-17 (gzip):

| File | Size | Modified | Content |
|---|---|---|---|
| systemsPopulated.json.gz | 546 MB | 2026-12-17 06:03 | populated systems with coords, information block, factions |
| systemsWithCoordinates.json.gz | 3.73 GB | 2026-12-17 06:39 | every system with coords |
| systemsWithCoordinates7days.json.gz | 5.1 MB | 2026-12-17 06:40 | systems updated in the last 7 days |
| stations.json.gz | 3.03 GB | 2026-12-17 03:09 | stations with services, market, shipyard, outfitting |
| powerPlay.json.gz | 3.8 MB | 2026-12-17 03:21 | Powerplay system states |
| bodies7days.json.gz | 196 MB | 2026-12-17 08:38 | bodies updated in the last 7 days (no full bodies dump) |
| codex.json.gz | 383 MB | 2026-12-17 08:20 | codex entries |

EDSM also lists systemsWithoutCoordinates.json.gz (not measured). The dumps page itself was 403. Format is one JSON array per file (EDSM), not JSON Lines.

### B.3 Spansh API

- Base: `https://spansh.co.uk/api/`. No documentation, no key, no stated limits or terms. Identify your app with a `User-Agent` (EDDI sends `EDDI/{version}`, SpanshRouter sends `EDMC_SpanshRouter 1.0`). Spansh is one volunteer's Patreon-funded service; ask on the Spansh Discord before heavy automated use. Endpoint facts below are from EDDI's `EddiSpanshService`, the SpanshRouter plugin and direct calls on 2026-12-17.
- Route jobs: every plotter returns `202` and `{"job": "<id>"}`; poll `GET results/{job}` every 0.5 to 1 s until `state` is no longer `"started"`, then read `result`. `error` key on failure.
  - Neutron: `POST route?efficiency=60&range=50&from=A&to=B&supercharge_multiplier=4|6`; result `system_jumps[]` with `system`, `jumps`, `distance_jumped`, `distance_left`.
  - Galaxy plotter: `GET generic/route?source&destination&is_supercharged&use_supercharge&use_injections&exclude_secondary&fuel_power&fuel_multiplier&optimal_mass&base_mass&tank_size&internal_tank_size&max_fuel_per_jump&range_boost&supercharge_multiplier[&cargo]`; result `jumps[]` with `name`, `id64`, `x,y,z`, `has_neutron`, `is_scoopable`, `must_refuel`.
  - Fleet carrier: `GET fleetcarrier/route?source&capacity_used&calculate_starting_fuel&destinations=...(repeated)[&refuel_destinations=...]`; result `jumps[]` with `fuel_used`, `has_icy_ring`, `is_system_pristine`, `is_desired_destination`.
  - Also on the site (paths not verified by code; observe in the browser network tab before use): exact plotter, tourist, riches, exobiology, trade routes.
- Search: `POST systems/search`, `stations/search`, `bodies/search` with JSON body `{"filters": {...}, "sort": [{"distance": {"direction": "asc"}}], "size": N, "page": 0, "reference_system": "Sol"}` or `"reference_coords": {x,y,z}`. Response `{count, from, reference, results[], search{...}, search_reference, size}`. `count` caps at 10000. Filter shapes seen live: `{"population": {"comparison": "<=>", "value": [1, 1e14]}}`, `{"controlling_power": {"value": ["Aisling Duval"]}}` (3,331 systems), `{"services": {"value": ["Material Trader"]}}`, `{"ring_signals": {"name": "Platinum", "value": [1, 100]}}`.
  - systems/search result fields: `name, id64, x, y, z, allegiance, government, security, population, primary_economy, secondary_economy, region, controlling_minor_faction(+state), minor_faction_presences[], controlling_power, power[], power_state, power_state_control_progress, power_state_reinforcement, power_state_undermining, thargoid_war_state(+success/failure), is_colonised, is_being_colonised, needs_permit, known_permit, body_count, bodies[] (with estimated scan and mapping values), stations[], estimated_scan_value, estimated_mapping_value, landmark_value, synthesis_recipes, updated_at`.
  - stations/search result fields: station `id` (market id), `name`, `type`, system coords and name, `distance`, `distance_to_arrival`, `has_large_pad`, `large_pads`, `has_market|outfitting|shipyard`, `is_planetary`, `latitude/longitude`, `economies[]`, `export_commodities`, `import_commodities`, `market[]` (`commodity, category, buy_price, sell_price, demand, supply`), controlling faction, body details.
  - bodies/search result fields: full orbital and physical data, `rings[]` with `signals[]` (`name`, `count`), `signal_count`, `signals_updated_at`, body `signals[]` (Human, Biological, Geological counts), `system_controlling_power`, `system_power_state`, `system_region`, `estimated_*_value`, `updated_at`.
- Lookups: `GET systems?q=Shin` returns a JSON array of matching system names (type-ahead). `GET nearest?x=&y=&z=` returns `{"system": {name, id64, x, y, z, distance}}`. `GET dump/{id64}` returns the full system record (`system` with `bodies[]` incl. `rings`/`belts`, `stations[]` with `market`, `outfitting`, `shipyard`, `services`, `landingPads`, `updateTime`; Powerplay fields as above). `GET station/{marketId}` returns `record` with system and station identity.
- Market data: both `stations/search` (`market[]`) and `dump/{id64}` (`stations[].market.commodities[]` with `updateTime`) carry EDDN-sourced prices. This is the practical market API since EDDB closed.
- Sources: https://raw.githubusercontent.com/EDCD/EDDI/develop/EddiSpanshService/SpanshService.cs ; .../GalaxyPlotter.cs ; .../CarrierRouter.cs ; .../SpanshQuery.cs ; .../SpanshQuickStation.cs ; .../SpanshDumpSystem.cs ; .../SpanshTypeAhead.cs ; https://raw.githubusercontent.com/norohind/EDMC_SpanshRouter/master/SpanshRouter/SpanshRouter.py ; https://github.com/Numerlor/Auto_Neutron ; live calls 2026-12-17.

### B.4 Spansh nightly dumps

Base `https://downloads.spansh.co.uk/`. JSON (one array, pretty printed, one system per line in practice). Sizes from `Content-Length` on 2026-12-17:

| File | Size (gzip) | Modified | Content |
|---|---|---|---|
| galaxy.json.gz | 125.5 GB | 2026-12-17 03:04 | everything: all systems with bodies and stations |
| galaxy_1day.json.gz | 1.16 GB | 2026-12-17 03:04 | systems updated in the last 24 h |
| galaxy_7days.json.gz | 3.34 GB | 2026-12-17 03:04 | systems updated in the last 7 days |
| galaxy_populated.json.gz | 4.82 GB | 2026-12-17 03:04 | populated systems with bodies and stations |
| galaxy_stations.json.gz | 4.79 GB | 2026-12-17 20:04 | systems that have stations (incl. carriers) |
| systems.json.gz | 6.59 GB | 2026-12-17 03:39 | all systems, coordinates and ids only |

`systems.csv.gz` is 404 (no CSV variant). Record format matches `dump/{id64}` (see B.3). No license is stated; the dumps are offered for reuse and are what edbubbles.com, ED_LRR and others build on. Spansh's index page was unreadable (JS), so file descriptions are from the file names and known content.

### B.5 Inara API

- Endpoint: `POST https://inara.cz/inapi/v1/` (JSON in and out). Request `header`: `appName`, `appVersion`, `isBeingDeveloped` (bool; the old name `isDeveloped` still works), `APIkey`, `commanderName`, `commanderFrontierID` (added so Inara can reject updates from the wrong account). `events[]`: each `{eventName, eventTimestamp, eventData, eventCustomID}`. Response `header.eventStatus` (200 ok, 202 or 204 with text as warning, 400 error) and `events[].eventStatus`; "Invalid API key" and "access to API was temporarily revoked" are the two header texts clients watch for. `get*` events return data immediately and cannot be batched with delays.
- Auth: the end user's personal API key (from their Inara account settings). Tools register by announcing on Inara's API forum thread; the maintainer assigns application-level keys where needed. EDDI ships a read-only key for lookups and notes it can be revoked by over-use. Inara only accepts Live-galaxy data since Update 14 (2022-11-29).
- Rate: batch events; the maintainer asks for at most two requests per minute per application (forum, 2020). EDMC sends one batch per commander every 35 s; EDDI syncs every 5 minutes (60 minutes after a "revoked" response).
- Events used by EDMC (verified in code): `getCommanderProfile`, `setCommanderCredits`, `setCommanderGameStatistics`, `setCommanderRankPilot`, `setCommanderRankEngineer`, `setCommanderRankPower`, `setCommanderReputationMajorFaction`, `setCommanderReputationMinorFaction`, `addCommanderFriend`, `delCommanderFriend`, `addCommanderTravelDock`, `addCommanderTravelFSDJump`, `addCommanderTravelCarrierJump`, `addCommanderTravelLand`, `setCommanderTravelLocation`, `addCommanderShip`, `setCommanderShip`, `delCommanderShip`, `setCommanderShipLoadout`, `setCommanderShipTransfer`, `setCommanderStorageModules`, `setCommanderSuitLoadout`, `updateCommanderSuitLoadout`, `delCommanderSuitLoadout`, `setCommanderInventoryCargo`, `setCommanderInventoryMaterials`, `setCommanderInventory`, `resetCommanderInventory`, `addCommanderMission`, `setCommanderMissionAbandoned|Completed|Failed`, `addCommanderPermit`, `addCommanderCombat*`, `setCommunityGoal`, `setCommanderCommunityGoalProgress`. `getStarSystem` and `getCommunityGoalsRecent` appear in the official docs from memory but could not be verified (docs 503 at read time); neither EDMC nor EDDI uses them.
- Terms: the docs page (unreadable at read time) governs; known rules are the two-per-minute ceiling, batching, Live data only, and no scraping of the website.
- Sources: https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/plugins/inara.py ; https://raw.githubusercontent.com/EDCD/EDDI/develop/EddiInaraService/InaraService.cs ; https://inara.cz/elite/inara-api-devguide (snippet) ; https://inara.cz/elite/board-thread/7049/166668?page=22 (snippet) ; https://inara.cz/elite/inara-api-docs/ (503)

### B.6 EDDN (Elite Dangerous Data Network)

- Gateway (upload): `https://eddn.edcd.io:4430/upload/` (trailing slash, HTTP/1.1 only, POST, optional `Content-Encoding: gzip`, 1 MiB body limit). Relay (listen): ZeroMQ `tcp://eddn.edcd.io:9500`, zlib-compressed JSON, subscribe to `""`. Beta `:4431/:9510`, dev `:4432/:9520` (not public). BSD-3-Clause.
- Envelope: `{"$schemaRef": "https://eddn.edcd.io/schemas/<name>/<ver>", "header": {"uploaderID", "softwareName", "softwareVersion", "gameversion", "gamebuild"}, "message": {...}}`. Append `/test` to the schema ref for tests. `softwareName` must be unique and stable; `softwareVersion` semver. `gameversion` and `gamebuild` from `Fileheader`/`LoadGame` (use `CAPI-Live-market` style strings for cAPI-sourced data).
- uploaderID: send the commander name or any stable id; the Relay obfuscates it to prevent long-term tracking. Hashing method and salt rotation are not described in the current docs.
- Schemas (live branch, 2026-12-17): approachsettlement v1, blackmarket v1, codexentry v1, commodity v3, dockingdenied v1, dockinggranted v1, fcmaterials_capi v1, fcmaterials_journal v1, fssallbodiesfound v1, fssbodysignals v1, fssdiscoveryscan v1, fsssignaldiscovered v1, journal v1 (Docked, FSDJump, Scan, Location, SAASignalsFound, CarrierJump), navbeaconscan v1, navroute v1, outfitting v2, scanbarycentre v1, shipyard v2.
- Rules: strip every `*_Localised` key; strip personal fields (`Wanted`, `ActiveFine`, `CockpitBreach`, `BoostUsed`, `FuelLevel`, `FuelUsed`, `JumpDist`, lat/long, and `HappiestSystem`, `HomeSystem`, `MyReputation`, `SquadronFaction` inside `Factions`); add `StarSystem`, `StarPos`, `SystemAddress` from the last Location/FSDJump/CarrierJump after a cross-check; set `horizons` and `odyssey` from `LoadGame` and omit when unknown; for cAPI market data confirm the docked station matches the journal. Retry after at least 1 minute; never retry 400 or 426.
- Game modes: the docs do not restrict by mode. Data from Solo, Private Group and Open is identical and all three are accepted; EDMC sends in all modes. What matters is Live (4.x) versus Legacy (3.8), carried in `gameversion` so listeners can filter.
- For our app: a sender must implement commodity, outfitting and shipyard (from cAPI or journal Market/Outfitting/Shipyard files) and the journal, fss*, navroute, codexentry and approachsettlement schemas; a listener gets a free real-time feed of everything the community sees (this is how Spansh, EDSM and Inara stay current).
- Sources: https://github.com/EDCD/EDDN ; https://github.com/EDCD/EDDN/blob/live/docs/Developers.md ; https://api.github.com/repos/EDCD/EDDN/contents/schemas?ref=live ; https://raw.githubusercontent.com/EDCD/EDDN/live/schemas/journal-README.md

### B.7 EDCD FDevIDs

- CSV lookup tables for ids the cAPI and journals return: commodity.csv, rare_commodity.csv, outfitting.csv (incomplete for Powerplay items; cosmetic items omitted), shipyard.csv, material.csv, microresources.csv, engineers.csv, economy.csv, government.csv, security.csv, factionstate.csv, happiness.csv, systemallegiance.csv, terraformingstate.csv, rings.csv, crimes.csv, dockingdeniedreasons.csv, passengers.csv, sku.csv, bundles.csv, factionids.csv, rank CSVs (combat, trade, exploration, CQC, Empire, Federation). `name` columns are in-game English names and can differ from cAPI or EDDN text.
- Last push 2026-12-12 (added Copperhead-era modules). No license file in the repo. The README also carries cAPI notes (request `scope=auth capi`; `capi` alone yields tokens the CAPI rejects with 401 "Authentication token incomplete").
- Sources: https://github.com/EDCD/FDevIDs ; https://raw.githubusercontent.com/EDCD/FDevIDs/master/README.md ; https://api.github.com/repos/EDCD/FDevIDs ; https://api.github.com/repos/EDCD/FDevIDs/commits?per_page=3

### B.8 EDCD coriolis-data

- Directories: `ships/` (one JSON per ship: `edID`, `properties` incl. name and manufacturer, `retailCost`, `bulkheads`, `slots`, `defaults`), `modules/` (`standard`, `internal`, `hardpoints`), `modifications/` (`blueprints.json` with grade ranges per blueprint, `modifications.json`, `modifierActions.json`, `modules.json`, `specials.json` for experimental effects), `spec/`. `npm start` builds `dist/index.json`, which EDMC consumes.
- Coverage: 47 ships including the 2024 to 2026 additions (Python Mk II, Type-8, Mandalay, Cobra Mk V, Corsair, Panther Clipper, Kestrel, Type-11 Prospector, Caspian Explorer). Last commit 2026-04-24; Copperhead (Dec 2026) missing at read time.
- License: MIT applies to code only; "game data and associated JSON files" are Frontier IP under Frontier's terms. Practically everyone redistributes them for non-commercial tools, as Coriolis and EDMC do.
- Sources: https://github.com/EDCD/coriolis-data ; https://api.github.com/repos/EDCD/coriolis-data/contents/ships ; .../contents/modules ; .../contents/modifications ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/ships/explorer_nx.json ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/LICENSE.md ; https://api.github.com/repos/EDCD/coriolis-data/commits?per_page=3

### B.9 EDSY data

- Ship and module data live inside the EDSY repo (`eddb.js` and the app itself) with no separate license; the repo has no LICENSE file. Current (pushed 2026-12-11). Not a redistributable data set; use coriolis-data for bundled data and treat EDSY as an import/export partner via SLEF.
- Source: https://github.com/taleden/EDSY ; https://api.github.com/repos/taleden/EDSY

### B.10 EDMC data files

- `ships.json`: per ship symbol `hullMass`, `reserveFuelCapacity`. `modules.json`: per lowercase module symbol `mass`; FSDs add `optmass`, `maxfuel`, `fuelmul`, `fuelpower`; Guardian FSD boosters add `jumpboost`; armour entries per ship bulkhead. Generated from coriolis-data by `coriolis-update-files.py`, GPL-2.0 with the rest of EDMC. Enough for jump-range math without the full coriolis-data tree.
- Sources: https://api.github.com/repos/EDCD/EDMarketConnector/contents/ ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/coriolis-update-files.py

### B.11 Canonn APIs

- Cloud Functions base `https://us-central1-canonn-api-236217.cloudfunctions.net/` (GPL-3.0 source in Canonn-GCloud). The `query` function exposes, among others: `/biostats` and `/biostats/{entryid or name}` (species statistics), `/codex/biostats`, `/codex/ref`, `/codex/prices`, `/codex/systems`, `/codex/bodies[/{id64}]`, `/codex/odyssey/subclass`, `/codex/dump`, `/poiListSignals`, `/getSystemPoi`, `/get_cmdr_status`, `/nearest/codex`, `/missing/codex`, `/fleetCarriers[...]` and `/fleetCarriers/nearest?x&y&z`, `/thargoid/nhss/systems`, `/thargoid/nhss/reports`, `/thargoid/hyperdiction/reports`, `/bgs/systems`, `/bgs/systems/{address}[/history|/conflicts]`, `/bgs/events`, `/bgs/activity`, `/canonnbgs/...`, `/gnosis/schedule`, `/settlement/{id64}`, `/raw`, `/simbad`, `/typeahead?q=` (proxies Spansh). Bioforge pulls `query/biostats/{Genus}`.
- Canonn API v2 (Strapi, REST and GraphQL) at `https://api.canonn.tech` (staging `:2053`, dev `:2083`); Strapi 3 filter syntax; docs repo has placeholder README; sections Systems, Bodies, Sites, Reports.
- Auth: none for reads. No stated limits. Attribution to Canonn expected. Write endpoints (postEvent, postStatus, submitKills, submitNHSS) are for the EDMC-Canonn plugin.
- Sources: https://raw.githubusercontent.com/canonn-science/Canonn-GCloud/master/query/function/main.py ; https://raw.githubusercontent.com/canonn-science/CAPIv2-Docs/master/docs/api/environments.md ; https://raw.githubusercontent.com/canonn-science/CAPIv2-Docs/master/docs/api/filters.md

### B.12 EDAstro APIs

- Data API: `GET https://edastro.com/api/starsystem?q={name or id64}` (up to 10 comma-separated) returns system objects with contents. Limit: 100 requests per 15 minutes, counter in headers.
- GEC POI API: `https://edastro.com/gec/json/all`, `/combined` (GEC plus EDSM GMP, combine `id` with `source`), `/rare`, `/single/{POI-ID}`, `/id64/{id64}`, `/nearest/{x}/{y}/{z}[/{minrating}]`, `/favorites/{user}`, `/categories`, `/stats`. GMP-JSON format.
- Submission API: EDAstro accepts low-volume journal events EDDN and EDSM do not cover (carrier `CarrierStats`, Codex, organic scans), sent by EDDiscovery and the EDMC EDAstro plugin; manual upload at `/api/eddn-upload`. No PII collected. No formal terms; unofficial-tool disclaimer; Patreon.
- Sources: https://edastro.com/api-details.html ; https://edastro.com/api-info.html

### B.13 Frontier Companion API (cAPI) and auth

- OAuth2 at `https://auth.frontierstore.net/auth` and `/token`, PKCE (S256), `scope=auth capi`, `audience=frontier,steam,epic` (also `xbox`, `psn`, `all`), `/decode` or `/me` for identity. Access tokens are short-lived JWTs (sample 4 h), refresh tokens rotate and can expire. Client registration on Frontier's developer portal (user.frontierstore.net/developer); approval by Frontier is required and keys have stayed inactive for weeks in reported cases; no client secret is issued, so use PKCE only. Do not ship your client id in open source (EDMC reads `CLIENT_ID` from the environment with a fallback).
- Servers: live `https://companion.orerve.net`, legacy `https://legacy-companion.orerve.net`, beta `https://pts-companion.orerve.net`. Endpoints EDMC uses: `/profile`, `/market`, `/shipyard`, `/fleetcarrier`. Also documented by the community: `/journal/{YYYY}/{MM}/{DD}` (used for console commanders by EDDiscovery), `/communitygoals` (listed in fd-api's TODO; output format undocumented), `/squadron` (EDDI). Frontier's PHP sample is MIT; the OAuth page asks for a separate player consent step and states that journal files on disk are the player's own data.
- Sources: https://hosting.zaonce.net/docs/oauth2/instructions.html ; https://raw.githubusercontent.com/EDCD/EDMarketConnector/main/companion.py ; https://raw.githubusercontent.com/EDCD/FDevIDs/master/README.md ; https://github.com/Athanasius/fd-api ; https://edtoolsweb.pages.dev/resources/apis/capi ; https://forums.frontier.co.uk/threads/capi-shared-key-is-inactive.520830 (snippet)

### B.14 Galnet and community goal feeds

See A.24: RSS `https://www.elitedangerous.com/news/galnet/feed.xml`; JSON:API `https://cms.zaonce.net/{lang}/jsonapi/node/galnet_article`; CG list `https://api.orerve.net/2.0/website/initiatives/list?lang=en`. All unauthenticated, undocumented, verified live on 2026-12-17. Inara mirrors both. EDDI's Galnet monitor reads the RSS.

### B.15 EDDB

Closed April 2023; nothing to build on. Replacements: Spansh (search, dumps, market), Inara (market, site), EDSM (API, dumps). See A.25.

### B.16 Market data

- Spansh: `stations/search` returns `market[]` per station and `dump/{id64}` returns `stations[].market.commodities[]` with `updateTime`; trade route plotter on the site.
- EDSM: `api-system-v1/stations/market` by `marketId` or system plus station name; `stations.json.gz` dump (3 GB).
- Inara: website only; no public market read API.
- EDDN relay: live `commodity/3` messages if we run our own aggregator later.
- EDCAS (edcas.de, Legion LXVI): a newer EDDN-fed database site (5.98M systems, 323K stations, 279K markets, updated 2026-12-17) with in-game naming; no API stated. Source: https://edcas.de/

---

## Part C. Galaxy map data

### C.1 Coordinates

- Populated set: Spansh `galaxy_populated.json.gz` (4.82 GB gz, includes bodies and stations) or EDSM `systemsPopulated.json.gz` (546 MB gz, systems only). Both daily.
- Whole galaxy coordinates: Spansh `systems.json.gz` (6.59 GB gz, coords and ids only) or EDSM `systemsWithCoordinates.json.gz` (3.73 GB gz). Only needed for a full-galaxy point cloud; a desktop app does not need to ship this.
- Incremental: Spansh `galaxy_1day` (1.16 GB) and `galaxy_7days` (3.34 GB); EDSM `systemsWithCoordinates7days` (5 MB) and `bodies7days` (196 MB).
- On demand: Spansh `systems/search` (results carry `x,y,z`), `nearest`, `dump/{id64}`; EDSM `api-v1/system`, `sphere-systems` (radius up to 100 ly), `cube-systems` (size up to 200 ly). Player's own visited systems come from journal `FSDJump`/`Location`/`CarrierJump` `StarPos`, so visited systems need no network.

### C.2 Size of the bubble in late 2026

- Pre-Trailblazers baseline: about 20,000 inhabited systems with about 66,000 stations and outposts (Fandom "Galaxy" snippet).
- Colonisation: 13,165 systems colonised by March 2025, 75,984 by October 2025, 101,862 by February 2026 (Fandom System Colonisation table, snippet; page returned 402 at read time). Frontier's executive producer spoke of "another 80,000 populated systems in a few months" (Epic Games Store article, January 2026).
- December 2026 indicator: ED Bubble Tracker (Spansh data) reports 87 community bubbles, 217,994 systems, 166,171 populated systems, 77,675 factions, 1,883 architects (site updates dated 2026-12-10 and 2026-11-27). Spansh `systems/search` caps `count` at 10,000, so an exact total needs a dump pass.
- Working estimate: 170,000 to 200,000 populated systems, roughly ten times the 2024 bubble, spread over many disjoint bubbles. EDSM's populated dump growing to 546 MB reflects this. Any "populated systems" table must be designed for a few hundred thousand rows, not twenty thousand.
- Sources: https://edbubbles.com/ ; https://elite-dangerous.fandom.com/wiki/System_Colonisation (snippet) ; https://elite-dangerous.fandom.com/wiki/Galaxy (snippet) ; https://store.epicgames.com/news/2025-was-huge-for-elite-dangerous-here-s-what-2026-has-to-offer (snippet)

### C.3 How existing maps render

- EDSM's galaxy map descends from the ED3D Galaxy Map, a Three.js (WebGL) component by the same author: a volumetric particle cloud for the galaxy background, systems as point sprites from a JSON list, routes and categories as colored layers. The GitHub repo under EDSM-NET could not be fetched (404); the Frontier forum thread and a mirror (gbiobob/ED3D-Galaxy-Map) describe it. Canonn's all-sites map (CanonnED3D-Map) is the same component.
- EDAstro's interactive galaxy map: 2D top-down heat map tiles with marker pins (ELWs, stellar phenomena, organics) and client-side journal parsing for the travel path; the rendering library is not named in the page text. Its static "mapcharts" are pre-rendered images of EDDN and EDSM data.
- Spansh has no galaxy map; it is search and routing only. Other open references: patrickrb/edGalaxyMap (Next.js plus Three.js, MIT), simonamdev/hubble (BabylonJS), ED-Map.eu (Three.js, forum).
- Sources: https://forums.frontier.co.uk/threads/tool-ed3d-galaxy-map.202071 (snippet) ; https://edastro.com/galmap ; https://gh.r-mj.com/patrickrb/elite-dangerous-galaxy-map (snippet) ; https://github.com/simonamdev/hubble (snippet)

### C.4 Practical approach for the desktop app

1. Build step (CI, not on the user's machine): stream `galaxy_populated.json.gz` once a day, emit a compact SQLite (or a flat binary) with one row per populated system: `id64, name, x, y, z, allegiance, government, security, population, primary_economy, controlling_faction, controlling_power, power_state, is_colonised, updated_at`, plus a `stations` table with `market_id, name, type, services, pad sizes, economies, updateTime` and an `engineers`/`traders`/`brokers`/`factors` view derived from `services`. Expect a few hundred thousand systems and under 100 MB; ship it with the app and publish deltas.
2. Runtime: load the populated table into a point cloud (one draw call, instanced points; 200k points is trivial for WebGL or wgpu). Add the player's visited systems from journals as a second layer, and the current route (journal `NavRoute.json`) as a line.
3. On demand: when the user opens a system, call Spansh `dump/{id64}` (bodies, rings, signals, stations, market) and cache it locally with its `updateTime`; fall back to EDSM `api-system-v1/bodies`. For "what is around me", use Spansh `systems/search` with `reference_system` and a radius filter, or EDSM `sphere-systems`.
4. Background galaxy: a static image or a precomputed low-resolution density cloud (EDAstro and ED3D use a screenshot-derived particle cloud). Do not ship all-galaxy coordinates.
5. Keep EDSM as the second source for everything and cache for 24 h to match its `Cache-Control`.

### C.5 Bodies, rings, hotspots, services, Powerplay

- Bodies and rings: Spansh `bodies/search` (filter `ring_signals` by mineral name and count range; results include `rings[].signals[]`, `signals_updated_at`, body `signals[]` for biological and geological counts, `estimated_scan_value`, `estimated_mapping_value`, `reserve_level`, `is_landable`, atmosphere, gravity, temperature) and `dump/{id64}`; EDSM `bodies` and `bodies7days` dump. Observatory and BioScan read the same body attributes from journal `Scan` events for the current system without any network.
- Stations with services: Spansh `stations/search` with `services` filter (verified: `"Material Trader"`; the site also exposes Technology Broker, Interstellar Factors, engineers via their stations, Fleet Carrier administration, Black Market, Universal Cartographics, Vista Genomics, Pioneer Supplies, Bartender, shipyard, outfitting, market). Results carry `has_large_pad`, `distance_to_arrival`, economies and commodities. EDSM `api-system-v1/stations` returns `haveMarket`, `haveShipyard`, `haveOutfitting`, `otherServices`. Engineer bases are static and best bundled (FDevIDs `engineers.csv` plus coriolis-data blueprints).
- Mining: ring signals from Spansh plus `reserve_level`; edtools.cc hotspot lists for cross-checking. Live prices from Spansh `stations/search` `market[]` sorted by `sell_price`.
- Powerplay 2.0: Spansh system records carry `controlling_power`, `power[]`, `power_state` (Stronghold, Fortified, Exploited, Unoccupied, Contested), `power_state_control_progress`, `power_state_reinforcement`, `power_state_undermining`, `power_conflict_progress[]`; filter `controlling_power` works in `systems/search` (3,331 systems for Aisling Duval on 2026-12-17). EDSM publishes `powerPlay.json.gz` (3.8 MB) daily. Journal `FSDJump`/`Location` carry `Powers`, `ControllingPower`, `PowerplayState` and progress fields for the current system.
- Colonisation: Spansh `is_colonised`, `is_being_colonised`; edbubbles.com for bubbles and architects; BGS-Tally tracks the player's own contributions; Observatory 1.2.10 handles the colonisation journal events.

---

## Part D. Feature matrix

Columns: EDMC with common plugins, EDDiscovery, Elite Observatory with plugins, EDOMH, EDDI, EDCoPilot, Inara (web), Spansh (web). Y has it, P partial or via plugin, N no. Cells marked ? were not verifiable from the pages read.

| Feature | EDMC | EDDiscovery | Observatory | EDOMH | EDDI | EDCoPilot | Inara | Spansh |
|---|---|---|---|---|---|---|---|---|
| Journal reading | Y | Y | Y | Y | Y | Y | N (needs a client) | N |
| Engineering tracker with wishlist | N | Y (recipes, shopping list) | N | Y | P (material thresholds) | P (blueprint panel) | Y (crafting lists) | N |
| Material locations | P (EDR) | P | N | Y | N | P (lookups) | Y | P (traders in station search) |
| Loadout builder | N (exports) | P (loadout panel, power) | N | Y (suits, weapons, ships) | N (exports) | N | P (display) | N |
| Imports from Coriolis/EDSY/Inara | N | P (export links) | N | Y (EDSY, Coriolis) | N | N | Y (SLEF) | P (ship build for plotter) |
| Galaxy map | N | Y (3D) | N | N | N | N | P (2D search) | N |
| Route plotting | P (SpanshRouter) | Y | P (carrier, Fleet Commander) | N | Y (Navigation monitor) | Y | N | Y |
| Mining helper | P (Mineral Magpie) | Y (prospector panel) | P (Helm) | N | N | Y | N | Y (ring signals) |
| Exobiology helper | P (BioScan) | P (Surveyor organics) | Y (Botanist, BioInsights) | N | P (speech) | ? | P (codex) | Y (bio route, body search) |
| Exploration assistant | P (Pioneer, HabZone) | Y | Y (Explorer, Evaluator) | N | P | Y | P | Y (riches, tourist) |
| Mission tracker | P (Massacres) | Y | N | N | Y | P | Y | N |
| BGS | P (BGS-Tally) | P | N | N | N | N | Y | P (faction search) |
| Powerplay | P (BGS-Tally, EDR) | P | P (events) | N | N | N | Y | Y (filters) |
| Colonization | P (BGS-Tally) | ? | P (events) | ? | N | N | P | Y (flags) |
| Fleet carrier | P (FCMS) | Y | P (Fleet Commander) | Y (stock, orders) | Y | P | Y | Y (carrier plotter) |
| Trade finder | P (Trade Dangerous export) | P (market panel) | N | P (player material trade) | N | P (buy/sell lookups) | Y | Y |
| Tips and guides | N | N | N | N | N | P (chatter) | Y | N |
| Voice | N | Y (packs) | Y (Herald) | N | Y | Y | N | N |
| Overlay | P (EDMCOverlay, Modern Overlay) | P (overlay panels) | P (popups) | Y (AR, Bartender) | N | P (VR overlay apps) | N | N |
| macOS support | P (from source) | N | N | Y (arm64 build) | N | N | Y (web) | Y (web) |
| Offline use | P | Y (local DB) | Y | P | P | P | N | P (dumps) |

### Gaps no tool fills

1. One desktop app that combines map, route, engineering, materials, loadout and activity guidance. Today a player runs EDMC plus Observatory plus EDOMH and keeps Inara, Spansh and EDSM in a browser.
2. A built-in 3D map at the scale of the 2026 bubble (170k to 200k populated systems) with the player's data on it. EDDiscovery's map is the only desktop 3D map and its core is now closed.
3. Native macOS and Linux. Only EDOMH ships a macOS build; nothing with a map or voice does. Frontier dropped macOS years ago, but Mac owners play on Windows PCs and want a companion on the Mac next to them.
4. "What should I do tonight" planning: no tool turns the player's state (ranks, materials, credits, ships, location, active CGs, Powerplay cycle) into a ranked list of activities with routes.
5. A material-location planner for ship engineering that produces an actual route (trader, HGE systems, Guardian sites, mission rewards) rather than a static list; EDOMH does it for Odyssey materials, nobody for ship materials end to end.
6. Loadout import plus wishlist plus "where to get it" in one place; EDOMH has import and wishlist but no map or routing.
7. Mining end to end: hotspot search, ring reserve, live prices and a route exist across Spansh and edtools, not in one desktop view with the player's cargo.
8. Offline-first design with bundled data and deltas; everything except EDDiscovery hits the network for lookups.
9. An open, documented Spansh-like API; the ecosystem depends on an undocumented single-maintainer service. Our own data build from the dumps reduces that risk.

### Features worth adopting and how they did it

- Journal tailing and replay (Observatory): watch the journal folder plus `Status.json`, `NavRoute.json`, `Cargo.json`, `Market.json`, `Outfitting.json`, `Shipyard.json`, `Backpack.json`; offer "read all" for history; forward events to plugins.
- Plugin bundles with in-place updates (Observatory `.eop`, EDMC Plugin Browser).
- Lua custom criteria for "interesting body" rules (Observatory Explorer).
- Wishlist model and import (EDOMH): a wishlist is a set of blueprint grade targets; import a SLEF or Coriolis build, diff against the current ship, derive material needs by grade with expected roll counts.
- Loadout exchange via SLEF (Inara, EDSY, Coriolis, EDOMH): wrap the journal `Loadout` event; support paste and file import and export.
- Jump range math from EDMC's `ships.json` and `modules.json` plus the Spansh galaxy plotter parameters (`fuel_power`, `fuel_multiplier`, `optimal_mass`, `base_mass`, `tank_size`, `max_fuel_per_jump`, `range_boost`).
- Route jobs (Spansh): submit, poll `results/{job}`, keep waypoints with `id64` and coords; copy next waypoint to clipboard (SpanshRouter, Auto_Neutron) and detect arrival from `FSDJump`.
- Overlay protocol (EDMCOverlay): a tiny TCP JSON protocol on localhost that any plugin can target; Modern Overlay shows it can be done cross-platform.
- Exploration value and species prediction (Pioneer, BioScan, BioInsights, Evaluator): body-attribute rules plus region tables from the Canonn biostats data.
- BGS and Powerplay tally with Discord posting (BGS-Tally): tally per faction and system from journal events, render Discord text, webhook post.
- Rate-limit discipline (EDMC, EDDI): batch Inara events per commander, respect EDSM `X-Rate-Limit-*`, back off on 429, never retry EDDN 400/426.
- Speech personalities as editable templates (EDDI Cottle scripts) and cloud TTS as an opt-in (Herald, EDDI).
- Native Mac packaging (EDOMH): unsigned dmg with a documented quarantine workaround; we should sign and notarize instead.
