# OpenEliteDangerous: plan

A desktop companion for Elite Dangerous (4.5, Odyssey) that reads the player's own journal, knows the game, and answers one question well: what should I do tonight, and how? Windows first, Mac later. Everything works without an account and without AI; sharing and the assistant are opt-in.

Status words used below: **done** (works against the live journal), **partial** (exists, missing pieces named), **next** (planned, ordered).

## 1. Who it is for

An experienced but inattentive commander: hundreds of hours, 15 ships, engineers half-unlocked, materials nobody remembers collecting, and no appetite for reading three wikis before a session. The app does the remembering and the reading, then hands over a short list with the first step on it.

## 2. Rules that shape everything

1. Read only what Frontier allows: the Player Journal and companion files on disk, and the Companion API through the official OAuth flow. Never memory, never hooks, never input automation, never game files. See [LEGAL.md](LEGAL.md).
2. Anything the player must fetch from elsewhere (API key, developer client, file) is asked for next to a direct link and an example. The harder it is to get, the more breadcrumbs.
3. The player's data stays on the PC unless a sharing switch is on, and each switch says in plain words what leaves and why.
4. Plain interface: flat panels, hairline borders, one accent, three switchable looks (cockpit, chart, paper). No decorative gradients or rounded pills.
5. Plain language in the app: US English, short sentences, a payoff on every suggestion.
6. Knowledge lives in YAML under `kb/` with the source and date per table, not in code, so the community can correct it with a pull request.

## 3. Feature map

### 3.1 Live state (done)

- Journal folder detection (Windows Saved Games, macOS, Linux and Proton), full replay then 1 s tail, companion files (Status, Cargo, NavRoute, ShipLocker, Backpack, Market, Outfitting, Shipyard, ModulesInfo).
- Commander state: credits, ranks and progress, reputation, location and station, current ship and loadout with engineering, fleet with stored positions, 271 stored modules, materials with caps, cargo, missions, engineers with access grades, visited systems, scanned bodies, exobiology, Odyssey suits and locker, Powerplay, statistics.
- Local API on 127.0.0.1 with a Host and Origin guard; live updates over server-sent events; a pywebview window, or the system browser as fallback.

### 3.2 Tonight (done, grows with the knowledge base)

Eight cards (relax, mine, exobiology, fight, engineer, trade and haul, on foot, missions), each written from the player's own ships, ranks and materials, each leading to a guide. A "worth doing" list of account-wide chores with a reason and a next step: unclaimed vouchers, unsold data, promotions waiting, invitations, engineers below grade 5, rebuy risk, missing SCO drive, comfort modules, fuel, hot ships, stolen cargo, loans, expiring missions, ships in transit, engineered modules in storage.

### 3.3 Engineering (done)

Done: every ship and on-foot engineer with location, discovery path, invite requirement evaluated from the journal where it can be, unlock hand-in against what is on board, access grade, the one next action; a coverage table of the best grade per module now versus anywhere; blueprint and experimental costs from the vendored coriolis-data, normalised to journal symbols; material sources with coordinates and the HGE faction table.

Also done: the wishlist (module and target grade, materials summed for the rolls left against the inventory, each shortfall linked to the material finder), "Finish this ship", and Technology brokers (Engineering, `#/engineering/brokers`): every Guardian, human and rescue megaship broker item from `kb/brokers.yaml` with each variant's cost against materials and cargo, unlocked when the journal's TechnologyBroker event or an owned module (fitted or stored) proves it, and the pre-engineered V1 SCO drive per ship (from the journal loadout, or the hull's FSD slot size for ships not boarded since the oldest journal). Every ingredient links to the material finder or a commodity buy search. Powerplay modules (Engineering, `#/engineering/powerplay`): the rank at which each of the twelve Powers unlocks each of the twelve Power modules (`kb/powerplay.yaml`, from the community matrix), the pledged commander's rank, merits to the next rank and next module and rebuy discount from the journal, and a picker that ranks the Powers by merits to the chosen modules, with switching advice that counts the merit reset and the pledge cooldown. Above it, This cycle: a countdown to the weekly turn (Thursday's server maintenance, which Frontier starts at about 07:00 UTC; the time lives in `kb/powerplay.yaml`), merits this cycle and last cycle summed from the journal's PowerplayMerits gains (the state keeps 35 days of them; a defection clears them), progress to the next rank with the cycles it takes at the better of the two paces, and the current system's control state, reinforcement against undermining, or acquisition race from the last arrival. A pledged commander also gets a Powerplay card on Tonight, which says when a system of your Power that you are in is being undermined harder than it is reinforced.

Remote workshop advice: every job on Finish this ship and the wishlist says whether the Remote Workshop (Outfitting at any station) covers it, how far it gets within the commander's rank with an unlocked engineer, or which workshop to visit and how far it is; the wishlist groups the trips by engineer, nearest first. Pinned blueprints are set on the wishlist tab (the journal has no pin event) and count as remote. Engineer systems carry coordinates in `kb/engineers.yaml` so distances work offline.

### 3.4 This system (done for the current system, EDSM for any other)

The story of a system in prose: who rules, who is close behind, who is at war with whom and over what, what each state means and what it offers, Powerplay standing, security and crime notes, station services. Options with payoffs: which side to fight for, where bounties pay, what trade or relief goods move influence, which faction's standing an engineer needs. Galnet items that mention the system float to the top. BGS history (`advisor/bgs.py`): each faction's influence over 30 days from EDSM's history as a sparkline with the week's change, the week's biggest movers in the story, the last tick from EDCD's tick detector (tick.edcd.io) and a warning when the figures shown predate it, and the day of each war or election. The day is worked out from EDSM's state log (the last time a side was seen pending, the first time active, and its current states, since the log lags) against the tick list: conflicts last up to seven days (wiki, Influence page), so a side whose record implies more is left out, and a pending sighting within four hours of a tick does not count as after it because the tick reaches systems over hours. An exact day comes with the days won in a row that settle the conflict for each side (from the journal's days won); otherwise the story gives a range or a lower bound. A new tick also raises an alert (3.5) and refreshes open pages. Next: fed from the map selection.

### 3.4.2 Community goals (done)

A Community goals page (`advisor/community.py`) lists every goal running now from Frontier's own list (`api.orerve.net/2.0/website/initiatives/list`, undocumented; field names from two public readers that agree: DrinkyBird/birdnet and uruskan/EliteNexus), checked once an hour: where, distance, time left, progress against the target, what it wants, the objective and bulletin. The journal's CommunityGoal event adds your part once you sign up: contribution, percentile band, tier reached of the top tier, reward so far. A goal joined in game still shows when the list fails. Tonight gains a card while any goal runs, first when you have joined one. Tier reward bands are crowd-sourced on Inara and linked, not copied.

### 3.5 Alerts (done, rules grow)

Journal and Status.json watched for interdictions, attacks, shields, heat, hull, fuel, legal state, crimes, pirates, docking, dangerous stars on the next jump, expiring missions, full material stores, invitations, promotions, codex entries, valuable bodies, high grade emissions and biological signals, colonisation (a market stocking what a site still needs, construction complete, the beacon deadline after a claim); the daily BGS tick comes from EDCD's tick detector, polled once a minute while the game runs and every ten minutes otherwise (`app/tickwatch.py`), and raises an info alert while you play (Settings can turn it off). Three severities, toasts in the app, optional spoken alerts through the Windows voice with a threshold and speed. Every rule (48, `RULES` in `advisor/alerts.py`, a test keeps the list complete) has its own switch on the Alerts page, saved as `alerts.off`. Law on arrival: the journal's bounties are kept per faction and ship until PayBounties clears them (the wiki's Bounty page: they attach to the ship, never expire; its Detention Centre page: death pays only the killing jurisdiction's), and a jump into a system where one of those factions is present warns; stolen cargo into high or medium security warns; jumping into an anarchy says nobody answers there. Illegal cargo is covered by Status.json's LegalState. Next: NPC intent from comms (sweep 3, item 2).

### 3.4.1 Open in another site (done)

Every system, station and faction the app names carries an "open in" menu (`OpenIn` in `web/src/ui.tsx`) next to its plot-route link: the station on Inara and on Spansh (by market id), the faction on Inara, the system on Inara, EDSM, Spansh (by id64 when the journal gave one, else Spansh's search page) and Canonn Signals, and a button that copies the name for the in-game galaxy map search. The menu is portalled to the page body so table cells cannot clip it. Spansh's system, station and search pages and Canonn Signals were checked in a browser on 2026-12-18; Inara's search links come from its developer guide (its pages refuse automated readers). Ship hand-off to Coriolis and EDSY is on the Loadouts page (3.8). Not linked: EDSM and Elite BGS faction pages and Inara commodity pages, which need ids the app does not have.

### 3.6 Galaxy map (done; offline bubble dataset later)

Three.js scene of the systems around the player (EDSM sphere, Spansh for stations), visited systems from the journal and EDSM, the in-game plotted route and the route plotted in the app (Route page), markers for engineers, traders, brokers and knowledge-base sites, search by name, distance and jumps from here. Clicking a system opens its story. Later: a compact populated-bubble dataset built in CI from Spansh dumps so the map does not depend on a connection.

### 3.6.1 Routes (done)

The Route page plots with Spansh from the current system: the neutron plotter (range and the x4 or x6 boost from the ship, up to any number of via systems) or the galaxy plotter (jump by jump from the drive's optimal mass, fuel curve, tanks, unladen mass and Guardian booster, with cargo, algorithm, neutron boosts, injections and refuelling choices). The job is polled no faster than every two seconds while the page is open, an identical request within a day reuses its job, and the route is kept in `route.json` in the data folder. Each FSDJump onto a path system moves the route on; the page shows the next system to plot to with a copy button, neutron and scoop stops, permit-locked stops from EDSM, the fuel warning for neutron routes, and the Spansh results page. The map draws the route with the jumps made dimmed. "Plot route" links sit next to every destination the app names: mission destinations on Tonight, worth-doing items, engineer workshops and trips, finder results, stored modules, activity stations, the system story and the map's side panel.

### 3.6.2 Exobiology (done)

The Exobiology page reads the journal's Scan, FSSBodySignals, SAASignalsFound and ScanOrganic events by symbol, so a localised client reads the same. For each body with biological signals in the current system it lists the species whose habitats fit the scan (planet class, atmosphere type, sulphur dioxide share, gravity, temperature and pressure ranges, volcanism kind, main and parent star class, and the regions some species are bound to), grouped by genus with how often the genus was found on such bodies, limited to the genera the surface scanner found once the body is mapped, and the value range they span with the x5 first-logged bonus where the scan says nobody has landed. Species other commanders found there come from Spansh's system record and set the value. The genetic sampler panel shows the species in progress, its colony range, and the distance from each earlier sample, from Status.json positions recorded at the moment of each sample (a replay records none). Unsold samples are priced, the Exobiologist rank shows the credits to the next rank, and a loop of bio-rich systems is plotted with Spansh's exobiology router into the Route page, which lists the bodies and species at each stop. A species catalogue (117 species, value, colony range, conditions) closes the page. Data: the edcas-client habitats and values (Apache-2.0, `kb/vendor/edcas`, 99.55% recall and 69% precision against 802,809 bodies, see `kb/vendor/SOURCES.md`), colony ranges, rank thresholds and name fixes in `kb/exobiology.yaml` from the wiki. Tonight's exobiology card, worth doing, the mapped-body alert and This system carry the values.

Species not analysed yet (sweep 2 item 13): the state keeps every species analysed (ScanOrganic Analyse) or seen (a biology CodexEntry) by its base codex symbol, every codex entry once per region, and the time of the first journal event. The page lists the catalogue species these journals never show analysed, dearest first, with a "seen, not analysed" mark and "Nearest known": Spansh's body search on `landmarks` subtype (checked live 2026-12-18) gives the closest bodies where commanders logged the species and shared it, with the variant colours and coordinates. The mapped-body alert names the candidate species in the confirmed genera that are not analysed yet, and the Tonight card says how many species are done and the dearest one left. This uses Spansh rather than Canonn's codex functions, which need a formal request first. Limit: "never" means "not in the journals on this PC"; older journals copied into the folder fill it in. Geology and astronomical gaps need a reference list the app does not have; their codex entries are counted per region.

### 3.6.3 Exploration earnings (done)

The Exploration page prices every body scanned since the last sale with the community value formula (MattG's constants as EDSM's server and the Canonn EDMC plugin implement them, plus the Odyssey mapping bonus of 30% with a 555 Cr floor, left out for a 3.x journal); it matches Spansh's body estimates to the credit and the fandom wiki's 3.3 payout table (`tests/test_exploration.py`). The state keeps one record per body across systems (class, mass, terraform state, discovered and mapped before, mapped by you within the probe target) until the system is sold or the ship is lost; navigation beacon scans and belt clusters are not kept. The page shows the data aboard per system with what it would pay if every planet were mapped, the part from the current system that the 20 ly rule keeps from selling here, this system's bodies with what each pays now and mapped and a "worth it" mark where mapping adds 100,000 Cr or more, EDSM's whole-system estimate with the valuable bodies not yet scanned (its figures predate the Odyssey bonus), and the Explorer rank with the credits to the next (thresholds in `kb/exploration.yaml` from the wiki). A Road to Riches loop from Spansh's riches router opens on the Route page with scan and mapped values per body. Worth doing, the Tonight relax card, the valuable-body alert and This system carry the values.

### 3.6.4 Colonisation (done)

The Colonisation page (`advisor/colonisation.py`) lists every construction site and Colonisation Ship you have docked at, from ColonisationConstructionDepot (the game writes it every 15 seconds while you are docked there) and ColonisationContribution: progress, tonnes left of each commodity, what is in your hold for it, what you delivered, and the trips left in the current ship. "Find markets that stock it" runs one Spansh station search per large need (Spansh's market filter with several goods means all of them) and scores every station found against the whole list from its full market, nearest first among stations that cover about the same share; each commodity also links to Find a station centred on the site. A claim shows the 24-hour beacon window and the four-week primary port deadline (wiki; Frontier's guide says only "a fixed period"); finished sites say when the weekly tick opens them. Alerts: a market you open stocks goods a site you deliver to still needs (from Market.json), construction complete, and the beacon reminder on a claim. Tonight gets a Colonisation card. Find a station has the System Colonisation contact. Spansh's construction depot station types stay on finished sites, so the app does not search for open sites; it links to Raven Colonial for those. Carrier cargo: when the companion API has read the fleet carrier (`capi/fleetcarrier.json`, saved at each Pull), each site's table gets a Carrier column with the tonnes aboard that the hold does not already cover, and a line with the read time; the journal logs transfers but never the whole carrier hold, so it is not rebuilt from events. Each site has hide and unhide; hidden sites stay one click away at the bottom (`colonisation_hidden.json`).

### 3.6.5 Trade (done)

The Trade page (`advisor/trade.py`) runs Spansh's trade planner (`/api/trade/route`: the most profitable chain of trades from a station for the credits and hold given, up to ten hops) and its loop finder (`/api/trade/loops`: round trips of two to five stations near a station, each stop stocking a full hold) as polled jobs, like the route plotters; an identical request within 30 minutes reuses its job. It starts from the station you are docked at, the last station with a market (kept from Docked, Embark, Market and an on-foot Location), or the nearest market to a system, with the current ship's hold, pad and credits; arrival distance, price age, hop length and planetary ports are choices, fleet carriers, permit systems and illegal goods stay out. Each hop shows what to buy, how much, the buy and sell price, profit, the jumps at the ship's laden range and a plot-route link; each loop shows the credits a round trip makes with a full hold, the load each stop allows, and the credits needed to fill the hold. When the market open in the game (Market.json) is the start, the first hop is checked against its prices and stock. The Tonight trade card opens the page and quotes the last plan. A profit-per-hour figure is left out: it needs a supercruise time model with a source.

### 3.6.6 Mining (done)

The Mining page (`advisor/mining.py`) finds the nearest rings with hotspots of a chosen mineral (the 30 ring signals Spansh knows) with Spansh's body search on `ring_signals`, filtered by reserve level and range; Spansh ignores a count range on that filter, so "two or more hotspots in the ring" is checked per ring in the app. Each ring shows its type, reserves, distance from arrival, the other hotspots it holds and when the scan was shared, with a plot-route link. Beside it, the best sell prices within range for a hold's worth of demand (the Find a station sell search), the rings scanned in the current system from the journal (SAASignalsFound on a ring), and minerals in the hold with a where-to-sell link. The Tonight mining card opens the page. Not done: overlap lists (EDTools keeps them; no open data source to vendor).

### 3.6.7 Sights (done)

The Sights page (`advisor/sights.py`, `sources/edastro.py`) lists the nearest points of interest in EDAstro's Galactic Exploration Catalog to the commander's position: name linked to the write-up, kind, system, region, rating and votes, the summary, distance and a plot-route link, filtered by kind, rating and range. EDAstro's `nearest` endpoint returns one entry, so the whole catalog (`/gec/json/all`, 664 entries, 2.3 MB) is fetched at most once a day and sorted here, far inside its 100 requests per 15 minutes. Systems that need a permit carry a badge (EDSM's permit field, cached a month). The Tonight relax card names the nearest sight rated 4 or more that needs no permit, from the copy on disk, with a plot-route link. GEC text is CC BY-NC-SA 3.0, shown with attribution and never shipped in the repository. Not done: GEC markers on the galaxy map.

### 3.7 Activities (done, 16 guides)

One guide per activity: core and laser mining, exobiology, exploration, bounty hunting, conflict zones, AX, trading, smuggling, passengers, on-foot missions, Powerplay, colonisation, Operations. Each guide says what you need, which of your ships fits, the loadout at four tiers (budget, mid, meta, comfort), the first three steps from where you are, what it pays, and the dangers. Guides are YAML with journal conditions so the Tonight cards can quote them.

### 3.8 Loadouts (done)

Builder on the module database (coriolis-data plus FDevIDs names): start from one of the commander's ships (engineering kept, modifiers applied by Value / OriginalValue), a stock hull or a saved build; every slot offers only what fits it; jump range (empty, laden, one tank), mass, fuel, cargo, power with and without hardpoints, shield, armour, speed and boost, price new and rebuy, recomputed on every change with Coriolis' formulas. A ship started from the journal is calibrated to the journal's UnladenMass, so changes move from the game's own figure (the Caspian Explorer's tables add up 110 t heavier than the game). Warnings for empty core slots, power over budget, no boost, duplicates, wrong slot class, military-slot rules and rebuy over credits; the comfort kit with one-click add for supercruise assist and the docking computer. Export to Coriolis, EDSY and SLEF, save, compare with any ship. Import from Coriolis, EDSY and Inara through SLEF with a slot-by-slot compare; suggested fits per activity at the four tiers, priced against credits, each with a builder link.

The module picker marks modules sold at the docked station and modules in storage ("sold here", "stored", "stored, engineered"), and under each fitted module says the price here and where stored copies are, with their engineering; the stock-hull list marks hulls the docked shipyard sells. Weapon damage and resistances stay with Coriolis and EDSY.

### 3.9 Tips and dangers (done, rules grow)

Short cards that surface when they apply, driven by journal conditions: neutron and white dwarf cones, black holes, high-gravity landings, heat while scooping, Thargoid systems, notoriety and fines, how to scan special bodies for the mapping and first-footfall bonuses, exobiology sample distances.

### 3.10 Data and sync (done)

Done: journal status; EDDN uploader (default on, first-run notice, live schemas, personal fields stripped); Inara sync (one batch every 35 s, only changes, startup snapshot of ranks, reputation, engineers, ship, loadout and credits, never the friends list, never beta or Legacy data; `sources/inara.py`); EDSM flight-log upload (EDSM's own discard list fetched daily with a vendored fallback, transient system, coordinates, station and ship fields, msgnum handling; `sources/edsm_sync.py`); Frontier cAPI (PKCE sign-in through the GitHub Pages relay `docs/auth/index.html`, state and customer-id checks against the journal FID, refresh-token rotation, one query set a minute, profile, market, shipyard and fleet carrier saved as JSON under the data folder; `sources/capi.py`). Settings has Connect, Pull, Disconnect and a paste-the-link fallback for the sign-in, plus "Check the key" for Inara and EDSM; Data and sync shows what left the PC for each service.

Left:
1. Done: EDSM travel-history import (`sources/edsm_history.py`, Data and sync). `api-logs-v1/get-logs` one week a request, walking back from the first journal event to the game's launch on 2014-12-16, one request every 11 s (EDSM allows 360 an hour), then coordinates from `api-v1/systems` 25 names a request; saved after each request so it resumes; read-only. The map marks the imported systems and adds their visits.
2. Done: journals from Frontier (`sources/capi_journals.py`, Data and sync under the companion API). For each of the last 25 days with no local journal file, `/journal/YYYY/MM/DD` once a minute (the pace shared with Pull); 204 is recorded as no play, 206 (day still open) is asked again on the next run; files are saved under `capi/journals/` in the data folder and replayed in time order, skipping events at or before the last timestamp already read so a local session that ran past midnight is not counted twice.
3. Done: station data from the companion API. After a Pull, and after each replay, `capi/market.json` and `capi/shipyard.json` fill the market, outfitting and shipyard of the station the journal says we are docked at, when the journal's own Market.json, Outfitting.json or Shipyard.json have nothing for it (the journal files win: they come from the game directly). The market feeds the trade live check and the colonisation market alert; outfitting and shipyard feed the builder (3.8).

### 3.11 Assistant (later, opt-in)

Claude, ChatGPT, Gemini or a local OpenAI-compatible server. The app sends only its own summaries (never game files or screenshots, in line with Frontier's EULA clause on AI tools) and shows the reply next to the data it came from.

### 3.12 Packaging and release

Built: PyInstaller one-folder build (`packaging/openelite.spec`, a windowed `OpenEliteDangerous.exe` and a console `openelite-cli.exe` sharing it, about 49 MB), Inno Setup installer (`installer/openelite.iss`, per user, no admin prompt, WebView2 check, data folder kept on uninstall), a release workflow on `v*` tags (`.github/workflows/release.yml`) that builds the web bundle before `uv sync`, tests, smoke-tests the build and the installer, and publishes the setup exe, a zip and SHA256SUMS, and `openelite doctor` to check an install. Data folder `%LOCALAPPDATA%\OpenEliteDangerous` with an `OPENELITE_HOME` override. Details in `docs/ARCHITECTURE.md`.

Left: code signing (SmartScreen warns on first run; the README walks through it); an in-app update check; a browser fallback when WebView2 is missing (pywebview falls back to MSHTML, which shows a blank window); macOS app bundle after the Windows release is stable.

## 4. Milestones

| Milestone | Contents | Status |
|---|---|---|
| M0 Foundation | Journal, state, API, shell, eight views, materials, engineers, worth doing | done |
| M1 Story and alerts | This system, Galnet, alert engine, voice | done |
| M2 Knowledge | Activities, tips, loadout tiers, Powerplay and broker tables from the research reports | done |
| M3 Map | Three.js map, EDSM and Spansh lookups, markers, system selection into the story, Spansh routes on the map | done |
| M4 Engineering depth | Wishlist, finish-this-ship, broker unlocks, material target finder, Powerplay matrix, remote-workshop advice | done |
| M5 Sync | EDDN, Inara, EDSM, cAPI | done |
| M6 Loadouts | Builder, SLEF import and export, suggested fits | done |
| M7 Release | Installer, CI, first tagged release | done: installer, release workflow, `doctor`, v0.1.0 |
| M8 Assistant and Mac | Opt-in assistant, macOS bundle | later |

## 5. Gap sweeps

Three passes against the field, each a short report in `docs/sweeps/` with "they have, we lack, do we want it, where it goes":
1. Companion apps: EDMC and its plugins, EDDiscovery, EDEngineer, Elite Observatory, EDCoPilot, ED Odyssey Materials Helper, EDO Materials Helper, Elite Log Agent.
2. Websites: Inara, EDSM, Spansh, Coriolis, EDSY, EDDB successors, Canonn, EDAstro, Elite Dangerous Star Map, bgs tools (Elite BGS, Sector Watch).
3. Voice and overlays: EDCoPilot, HCS VoicePacks, VoiceAttack profiles, Elite Dangerous overlay tools; what alerts and spoken help they give that we do not.

All three reports are in. What they changed, and what is queued from them:

- Sweep 1 (companion apps) gave the alert rules for on-foot and ship status bits, the EDDN message set and the first-run notice.
- Sweep 3 (voice, overlays) found two on-foot status bugs (fixed) and set the spoken-alert wording.
- Sweep 2 (websites, `docs/sweeps/2-websites.md`, "Top 15 additions") ranks what is worth building against the sites. Already done from that list: 5 (material target finder: Find a station, A material: trades from what is held, nearest systems with a faction whose allegiance or state fills High Grade Emissions with the material (Spansh system search on `minor_faction_presences`), the landable bodies richest in a raw material (Spansh body search sorted by share), and the knowledge-base sites with their distance from you), 1 and 2 (Find a station: nearest service of 17 kinds, sell and buy a commodity, buy a module, buy a ship, all on the Spansh station search with pad, range, arrival, price age and carrier filters, each answer linked to the same search on Spansh and, where Inara has a code, on Inara; entry links from Materials, the Tonight cargo line and every builder slot), 4 (build import and retrofit diff: Loadouts), 15 (Coriolis and EDSY hand-off; deep links partly). 3 (routes inside the app: 3.6.1), 6 (exobiology values and prediction: 3.6.2, from the edcas-client data rather than Canonn's, whose functions need a formal request before an app may call them), 7 (exploration earnings and Road to Riches: 3.6.3), 8 (BGS history and the tick: 3.4), 9 (Powerplay cycle card: 3.3), 10 (colonisation depot tracker: 3.6.4), 11 (trade routes and loops: 3.6.5), 12 (mining hotspots: 3.6.6), 13 (species not analysed and the nearest known find: 3.6.2), 14 (sights near you: 3.6.7), 15 (deep links: 3.4). Every Top 15 item is in. Its "Link out instead of rebuilding" section is the source for the "open in" menu, and "Not worth copying" is the list we hold to.
- Inara inventory (`docs/research/inara-inventory.md`): confirmed the two read events, the 48 write events, the two-requests-a-minute figure and the registration steps (message Artie with the exact appName, purpose, description and URL). The sender runs with `isBeingDeveloped: true` until the name is accepted.

## 6. Not planned

- Anything that touches the game process, screen, keyboard or files other than the journal folder.
- Private group or wing coordination features; Solo play is the baseline and loses nothing (journals, cAPI, EDDN, Inara and EDSM behave the same in Solo).
- A hosted service: the app is local; sharing goes to the existing community services.

## 7. Open points for the owner

1. Older journals from a previous PC: copying them into the journal folder fills visited systems and history; EDSM import is the alternative once connected.
2. The cAPI redirect endpoint registered on the Frontier client must be exactly `https://aes256afro.github.io/OpenEliteDangerous/auth/` (GitHub Pages serves `docs/`; the page is in `docs/auth/index.html`).
3. Inara app name registration: message Artie on Inara with the appName `OpenEliteDangerous`, what it does, a short description for the public list and the repository URL. Until the name is accepted Inara refuses the batches, and the Data and sync page shows the refusal.
4. Canonn asks for a word on their Discord before an app uses their query functions. Item 13 now runs on Spansh, so nothing waits on this; it matters only if Canonn data (codex rewards, geology sites) is wanted later.
