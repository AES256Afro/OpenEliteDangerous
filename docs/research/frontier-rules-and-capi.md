# Frontier rules, Player Journal, cAPI and community services

Research notes for OpenEliteDangerous. All sources were read on 2026-12-17 unless a line says otherwise. Quotes are kept short; everything else is a summary. This is engineering research, not legal advice.

Reachability notes for this session: reddit.com was skipped on request. frontier.co.uk, forums.frontier.co.uk and customersupport.frontier.co.uk block plain HTTP fetchers but open in a normal browser. www.edsm.net sat behind a Cloudflare bot check and inara.cz behind its own "access check", so their API pages were not read directly; their facts below come from EDMC source code and wiki pages that embed the same URLs, and are marked as such. The Frontier developer portal (user.frontierstore.net/developer) is behind a login, so its form fields were not inspected.

## 1. Frontier's rules for third-party tools

### 1.1 Elite Dangerous EULA

Source: https://www.frontier.co.uk/legal/eula ("Last updated on: October 21st 2025"). One EULA covers all Frontier games; the Elite Dangerous store pages link to it.

The EULA incorporates by reference the Privacy Policy, the Terms and Conditions (https://www.frontier.co.uk/legal/terms-and-conditions), the Code of Conduct (https://www.frontier.co.uk/legal/frontier-code-of-conduct) and, "if applicable for the Game", the Mod Policy (https://workshop.frontierstore.net/mod-policy).

Clause 3, "Licence Restrictions", is the part that matters for a companion app. It says you shall not (abridged, one bullet per sub-clause):

- rent, copy, modify, create derivative works from, "reverse engineer, decompile, disassemble" the Game or any part of it;
- "use cheats, automation software, hacks, mods, or any other unauthorised software designed to modify or defeat the purpose or experience of the Game" or to disable or circumvent security, anti-tamper or anti-cheat features;
- "use any unauthorised software that harvests or otherwise collects information about others or the Game or any Online Features, including about a character or the Game environment";
- sell or trade accounts, in-game currency or items for real money;
- "use any text or data mining, robot, spider, scraper, or other automated or manual means to access the Game or any Online Features" or copy and compile content or information from them;
- use the Game or Online Features "in any machine learning or artificial intelligence ("AI") tool for any purpose", including training LLMs and generative AI (this clause is new relative to older EULA versions);
- "probe, scan, test the vulnerability of or breach the authentication measures of the Game or any Online Features".

Clause 4 (Acceptable Use) adds hacking and inserting malicious code. Clause 7.3 (User Generated Content) says screenshots and videos you post are "UGC" and grants Frontier a broad license to them. Clause 9 (Termination) says Frontier "may terminate this EULA immediately without notice if you fail to comply", with no refund.

What the EULA does not say: it never names the Player Journal, the Companion API, overlays or input tools, and it contains no explicit permission for third-party software. The word that does the work is "unauthorised". Frontier publishes the Journal manual for "tools developers" (section 2) and runs an OAuth2 developer program for the Companion API (section 3), so those two channels are the authorized ones. Read literally, the "harvests or otherwise collects information about ... the Game" and "data mining ... manual means to access ... any Online Features" clauses could cover almost any tool, including EDMC and Inara. In practice Frontier's enforcement statements (1.2 to 1.4) target client hooking, memory editing, automation and exploits, and the Journal and cAPI exist so that tools do not need any of those. The safe reading for this project: use only the two published interfaces, never touch the game process, files or network traffic, and never automate input.

### 1.2 Frontier Code of Conduct

Source: https://www.frontier.co.uk/legal/frontier-code-of-conduct (no date shown on the page). The "Cheating" section is the operative text:

- Frontier does "not tolerate cheating of any kind in our online multiplayer games", which "includes, but is not limited to, the use of automated scripts, programs or services offered outside of the game to generate a player advantage, altering game code or memory, sharing or trading account access with others or using cheat codes."
- Exploiting bugs "to generate a significant player advantage" is treated the same way.
- Sanctions "can involve the alteration or removal of in-game assets, a gameplay suspension or ban, or the termination of their Frontier account", and "can be applied to active, historical, and promoters of cheating or exploiting."

That last sentence matters for an open-source project: publishing a tool that enables cheating counts as promoting it.

### 1.3 Frontier Support: Moderation Support Guide

Source: https://customersupport.frontier.co.uk/hc/en-us/articles/25580652532764-Moderation-Support-Guide (page says "9 months ago Updated" on the read date). Section "What we moderate and why", subsection "Cheating", lists the common reasons an account is restricted:

- "Client Manipulation or Automation": the account "has been detected having another program running alongside Elite Dangerous capable of hooking in, or the account was detected doing things that are not possible in-game via normal game actions."
- Real World Trading and account sharing (quotes EULA clause 2.1: one device at a time, under your custody and control).
- Exploiting: "the use of any in game Bugs or unintended interactions, in order to generate a significant player advantage."

Sanction ladder from the same page ("Information on account actions and appeals"): warning; temporary restriction from Open and Private Group play, "typically ... between 3 days to 30 days"; permanent Open and Private restriction (also removes fleet carrier and community goal access); permanent account closure, which can happen "without prior warning when users are found to be, creating or promoting cheats, sharing their accounts or taking part in Real World Trading." Ban evasion with a new account leads to that account "being permanently banned."

Note the detection wording: "another program running alongside Elite Dangerous capable of hooking in". A companion app that only reads files in Saved Games and talks to Frontier's own web API does not hook into anything. A DLL-injecting or DirectX-hooking overlay would match that description.

### 1.4 Frontier's statement on cheating (2019)

Source: https://forums.frontier.co.uk/threads/a-statement-on-cheating-in-elite-dangerous.513912/ , posted 2019-06-05 by Paige Harvey (Frontier Community Manager at the time). Key sentences:

- "Using a cheat engine, mod, hack etc. is in direct violation of the Terms and Service and EULA".
- "We strongly advise that no player runs Elite Dangerous using a cheat client, hack, software mod etc as this will put your account at risk now, and in the future."
- "We also advise against promoting or publicising of any programs which claim to mod/hack or cheat for Elite Dangerous."

### 1.5 What is allowed, what is forbidden, what is unstated

Explicitly provided by Frontier (therefore allowed):

- Reading the Player Journal and its companion JSON files. The official manual's introduction: "The new Player Journal provides a stream of information about gameplay events which can be used by tools developers to provide richer, more detailed tools to enhance the player experience." (Journal Manual v38, section 1, https://hosting.zaonce.net/community/journal/v38/Journal_Manual_v38.pdf). New manual versions are announced on the Frontier forum by Frontier staff (section 2.1).
- The Companion API through Frontier's OAuth2 service, with a registered client (section 3). Frontier's own developer page (https://hosting.zaonce.net/docs/oauth2/instructions.html, updated 2019-01-22) describes the Frontier Auth Service as an OAuth2 provider for third-party developers and requires that "you will have to notify players what information you will be using and why."

Forbidden by the EULA, Code of Conduct or support guide: memory reading or writing, patching or hooking the game process, modifying game files, automation and bots ("automated scripts, programs or services ... to generate a player advantage"), exploits, account sharing, RWT, scraping Frontier web services outside the documented APIs, probing authentication, and any AI or ML training use of game content.

Not addressed by any Frontier text found:

- Overlays. No statement either way. Tools such as EDMCOverlay draw a separate transparent always-on-top window and do not touch the game process; that is the only overlay design compatible with the "capable of hooking in" wording. Note that the game must run in borderless or windowed mode for such an overlay to be visible, which is a user choice, not a modification.
- Voice control and macro tools (VoiceAttack). Forum thread "What's Frontier's Position on Voice Attack?" (https://forums.frontier.co.uk/threads/whats-frontiers-position-on-voice-attack.619301 , opened 2023-08-16) asks whether it falls under a "Bots and Third Party" policy; no Frontier staff reply was found on the first page (the thread has five pages and the rest were not read). Decision for this app: never send keyboard, mouse or gamepad input to the game.
- The Mod Policy at workshop.frontierstore.net/mod-policy could not be fetched (HTTP 403). Elite Dangerous has no official mod support, so the EULA's "if applicable for the Game" qualifier most likely excludes it; treat it as not applicable but do not rely on it.

### 1.6 Fan content, the project name, logos and screenshots

Frontier's "Elite Dangerous Media Usage Rules" were a forum post (thread id 5349) that did not survive the forum migration. The full text is preserved in a user repost (Tom2, 2018-01-03) in https://forums.frontier.co.uk/threads/fan-films-legalese.397952/ . Its rules:

- Scope: "anyone that wishes to create media relating to Elite Dangerous for non-commercial purposes", listing fan pages, community sites, news pieces, articles, fan art and fan videos. Anything else: email community@frontier.co.uk.
- "We do not allow the use of any of our assets or content for commercial purposes, unless permission is expressly given by Frontier".
- "You must not knowingly use Frontier game content to mislead or impersonate Frontier."
- Attribution to "Frontier Developments plc" must be "communicated clearly and in a location that is easily located by others." Short form: "Assets borrowed from Elite Dangerous, with permission of Frontier Developments plc". Long form: "[Name of your project] was created using assets and imagery from Elite Dangerous, with the permission of Frontier Developments plc, for non-commercial purposes. It is not endorsed by nor reflects the views or opinions of Frontier Developments and no employee of Frontier Developments was involved in the making of it."
- Frontier "reserve the right to revoke the use of our assets for any project or creation that we deem misrepresents or damages our brand identity."
- Linking back to official Elite Dangerous channels is preferred but not required.

How this applies to a tool called "OpenEliteDangerous":

- The rules cover assets (images, audio, footage), not names. Using the trademark "Elite Dangerous" inside a project name is not covered by any permission found. It is, however, long-standing practice in this community: "Elite Dangerous Market Connector", "Elite Dangerous Star Map", "Elite Dangerous Data Network" and "Elite Dangerous Community Developers" have used the name for years. The risk is implying endorsement; the long-form disclaimer above is written to cancel exactly that implication.
- Do not use Frontier's logos, the Elite Dangerous logotype, the Pilots Federation or faction insignia, or any UI textures ripped from the game as app icons or branding. Design original iconography.
- In-game screenshots in the README or on a site are fine under these rules with the attribution line, as long as the project stays non-commercial. Anything commercial (paid features, sponsorship beyond donations, commercial website) needs written permission from community@frontier.co.uk first.
- Put the long-form disclaimer in the README, the About dialog and any website footer, and state plainly that the project is not affiliated with Frontier Developments plc.

The Frontier Terms and Conditions (https://www.frontier.co.uk/legal/terms-and-conditions , "Last updated: 25th September 2023") govern the website and store, not the game; clause 3.4.7 forbids using website content "as input training data into any artificial intelligence technology or for data mining, robots, or similar data gathering and extraction tools", which rules out scraping frontierstore.net or elitedangerous.com pages from the app.

## 2. The Player Journal

### 2.1 Where the official manual lives

- Frontier announces each new manual version in the forum thread "Journal docs for Odyssey release": https://forums.frontier.co.uk/threads/journal-docs-for-odyssey-release.575010/ . The most recent announcement (page 8) is by Paul_Crowther (Senior Community Manager), 2026-04-28: "We've just released new versions of the Journal docs", linking https://hosting.zaonce.net/community/journal/v38/Journal_Manual_v38.doc and https://hosting.zaonce.net/community/journal/v38/Journal_Manual_v38.pdf , featured change "Updated Statistics event to include all types of passengers delivered and ejected".
- Current version: v38. Its changelog reads "Version 38, Changes for Odyssey up to update26 (May 2026)". Previous entries: v37 (Odyssey Update 14, May 2023), v36 (Nov 2022), v35 (Update 13, July 2022), v34 (Update 12, May 2022), v33 (Update 11, March 2022), v32 (Update 5, July 2021), v31 (Odyssey release, May 2021). The hosting pattern is https://hosting.zaonce.net/community/journal/v<N>/Journal_Manual_v<N>.pdf ; v39 and above returned 404 on the read date. zaonce.net is Frontier's own domain (Frontier's CMS and the EULA translations are served from cms.zaonce.net), so these PDFs are first-party.
- The manual lags the game. Powerplay 2.0 (Update 19, late 2024), System Colonisation (Trailblazers, Update 20, February 2025) and the "Law and Disorder" update (released 2026-12-09, per https://massivelyop.com/2026/12/10/elite-dangerous-law-and-disorder-update-brings-sweeping-changes-to-crime-punishment-and-piracy/) added events and fields that v38 does not document. In the same forum thread (2026-04-28) the maintainer of the community schema set wrote that he keeps "an up to date public version ... which has more details and missing fields that are not documented in the journal manual."
- Community references that fill the gaps:
  - jixxed/ed-journal-schemas, JSON Schema per event, Apache-2.0: https://github.com/jixxed/ed-journal-schemas , browsable at http://schemas.edomh.nl/ . Covers every event seen since Odyssey v31, including Colonisation*, PowerplayMerits, PowerplayRank, CrimeBountyPayoff, GameModeChange, CarrierLocation, ShipRedeemed, ShipyardRedeem.
  - kayahr/ed-journal, TypeScript types: https://kayahr.github.io/ed-journal/ .
  - elite-journal.readthedocs.io (older, stops around v3.x; useful for the Status file history only).
  - Community wish list "Desired journal changes" (Google Doc, https://docs.google.com/document/d/1m0V_o_oDoRFvYXzxSMN-5PtLv8jgu8kt9Tk4qB5o9Vg ) records observed quirks, for example that ColonisationConstructionDepot is written every 15 seconds while docked and that PowerplayMerits can carry an empty Power.

### 2.2 Default folder, file naming and reading rules

From Journal Manual v38 section 2.1: "The journal files are written into the user's Saved Games folder, eg, for Windows: C:\Users\User Name\Saved Games\Frontier Developments\Elite Dangerous\" and "The filename is of the form Journal.<datestamp>.<part>.log".

Implementation notes:

- Resolve the folder through the Windows known folder FOLDERID_SavedGames (SHGetKnownFolderPath), not by concatenating %USERPROFILE%\Saved Games; users can relocate Saved Games. Steam and Epic installs write to the same place. Legacy (3.8) and Live (4.x) clients share the folder; tell them apart by the Fileheader gameversion.
- Two datestamp formats exist. EDMC's matcher (monitor.py, https://github.com/EDCD/EDMarketConnector/blob/main/monitor.py): `^Journal(Alpha|Beta)?\.[0-9]{2,4}(-)?[0-9]{2}(-)?[0-9]{2}(T)?[0-9]{2}[0-9]{2}[0-9]{2}\.[0-9]{2}\.log$`, with examples `Journal.220315152335.01.log` (old, up to Horizons Update 11) and `Journal.2022-03-15T152503.01.log` (current). Beta and alpha builds prefix the name with JournalBeta or JournalAlpha. Pick the newest file by creation time, not by sorting names.
- One JSON object per line, UTF-8, appended while the game runs. The game keeps the file open; open it with read sharing and poll or watch for size changes. When a file gets large the game closes it, writes a "Continued" event and opens a new file with part+1; the Fileheader is repeated at the top of every part.
- Fileheader fields: timestamp, part, language, Odyssey (bool), gameversion, build. Treat gameversion >= 4.0.0 as the Live galaxy and anything lower as Legacy (EDMC uses exactly this threshold); community services only accept Live data.
- Localised values: internal symbols look like "$symbol;" and come with a sibling key ending in "_Localised". Strip "_Localised" keys before sending anything to EDDN (section 4).

### 2.3 macOS

Frontier ended the Mac client. Edward Lewis (Frontier), 2018-04-26, https://forums.frontier.co.uk/threads/important-mac-announcement.424243/ : "With the release of the Q4 update, coming towards the end of the year, you will no longer be able to play Elite Dangerous on Mac." No native 4.x client exists, so a Mac never has a Saved Games journal of its own. For the macOS build of this app the realistic sources are:

- a synced copy of the Windows folder (iCloud Drive, Syncthing, SMB share). EDMC's monitor code already contains workarounds for this case: it seeks to end of file before reading "for macOS to notice log change over SMB" and polls instead of using inotify because "inotify doesn't work over CIFS or NFS". Status.json freshness over sync is poor; treat it as advisory on a Mac.
- the game running inside CrossOver, Whisky or Parallels on the Mac, in which case the journal lives inside that Windows prefix at the usual Windows path. Make the journal directory a user setting and do not assume it exists.

### 2.4 Companion JSON files

All are written to the same folder as the journal, each is a single JSON object replaced whole, and each carries its own timestamp and event name. Sources: manual v38 sections 2.1, 3.1, 4.18, 8.17, 8.31, 8.46, 12.1, 12.18, 12.27, 13.28 and 14.

| File | Written when | Contents (field names) |
| --- | --- | --- |
| Status.json | "updated every few seconds" when data changes | see below |
| Cargo.json | on the Cargo event (startup, and whenever cargo changes) | Vessel ("Ship" or "SRV"), Inventory[] of Name, Count, Stolen, MissionID |
| Market.json | opening the commodity market | MarketID, StationName, StarSystem, Items[] of id, Name, Category, BuyPrice, SellPrice, MeanPrice, StockBracket, DemandBracket, Stock, Demand, Consumer, Producer, Rare |
| Outfitting.json | opening outfitting | MarketID, StationName, StarSystem, Horizons, Items[] of id, Name, BuyPrice |
| Shipyard.json | opening the shipyard | MarketID, StationName, StarSystem, Horizons, AllowCobraMkIV, PriceList[] of id, ShipType, ShipPrice |
| ModulesInfo.json | viewing the right-hand Modules panel, if changed | Modules[] of Slot, Item, Power, Priority |
| NavRoute.json | plotting a multi-jump route | Route[] of StarSystem, SystemAddress, StarPos, StarClass; cleared on NavRouteClear |
| Backpack.json | on-foot backpack changes (Backpack event) | Items[], Components[], Consumables[], Data[]; entries have Name, OwnerID, MissionID, Count |
| ShipLocker.json | ship locker contents change | same four arrays as Backpack |
| FCMaterials.json | trading with a fleet carrier bartender | MarketID, CarrierName, CarrierID, Items[] of Id, Name, Price, Stock, Demand |

Status.json (manual section 14): Flags, Flags2, Pips [sys, eng, wep] in half-pips, FireGroup, GuiFocus, Fuel {FuelMain, FuelReservoir}, Cargo (tons), LegalState (Clean, IllegalCargo, Speeding, Wanted, Hostile, PassengerWanted, Warrant), Latitude, Longitude, Altitude, Heading, BodyName, PlanetRadius, Balance, Destination {System, Body, Name}; on foot also Oxygen, Health (0..1), Temperature (K), SelectedWeapon, Gravity. Latitude and longitude update after a change of 0.02 degrees in a ship or 0.0005 degrees in an SRV. GuiFocus: 0 NoFocus, 1 InternalPanel, 2 ExternalPanel, 3 CommsPanel, 4 RolePanel, 5 StationServices, 6 GalaxyMap, 7 SystemMap, 8 Orrery, 9 FSS mode, 10 SAA mode, 11 Codex.

Flags bits (manual v38 section 14; value = 1 << bit):
0 Docked, 1 Landed, 2 Landing Gear Down, 3 Shields Up, 4 Supercruise, 5 FlightAssist Off, 6 Hardpoints Deployed, 7 In Wing, 8 LightsOn, 9 Cargo Scoop Deployed, 10 Silent Running, 11 Scooping Fuel, 12 Srv Handbrake, 13 Srv using Turret view, 14 Srv Turret retracted, 15 Srv DriveAssist, 16 Fsd MassLocked, 17 Fsd Charging, 18 Fsd Cooldown, 19 Low Fuel (< 25%), 20 Over Heating (> 100%), 21 Has Lat Long, 22 IsInDanger, 23 Being Interdicted, 24 In MainShip, 25 In Fighter, 26 In SRV, 27 Hud in Analysis mode, 28 Night Vision, 29 Altitude from Average radius, 30 fsdJump, 31 srvHighBeam.

Flags2 bits (manual v38 section 14):
0 OnFoot, 1 InTaxi (or dropship/shuttle), 2 InMulticrew, 3 OnFootInStation, 4 OnFootOnPlanet, 5 AimDownSight, 6 LowOxygen, 7 LowHealth, 8 Cold, 9 Hot, 10 VeryCold, 11 VeryHot, 12 Glide Mode, 13 OnFootInHangar, 14 OnFootSocialSpace, 15 OnFootExterior, 16 BreathableAtmosphere, 17 Telepresence Multicrew, 18 Physical Multicrew, 19 Fsd hyperdrive charging.
Bits 20 to 22 (Supercruise Overcharge, Supercruise Assist, NPC Crew Active) are reported by players in the journal docs forum thread but are not in v38; verify against a live file before relying on them.

### 2.5 Events by purpose, with key field names

Field lists come from Journal Manual v38 unless marked "(community schema)", which means jixxed/ed-journal-schemas or kayahr/ed-journal because the manual does not cover the event.

Commander identity (startup block, written in this order: Fileheader, Commander, Materials, Rank, Progress, Reputation, EngineerProgress, SquadronStartup, LoadGame, Statistics, Powerplay, Location, Missions, Loadout, Cargo, ShipLocker, Passengers; order observed by tools, not stated by the manual):
- Commander: Name, FID ("player id", a string like "F44396"; the cAPI customer_id is this number without the F).
- LoadGame: Commander, FID, Horizons, Odyssey, Ship, ShipID, StartLanded, StartDead, GameMode ("Open, Solo or Group"), Group, Credits, Loan, ShipName, ShipIdent, FuelLevel, FuelCapacity, language, gameversion, build.
- NewCommander: Name, FID, Package. ClearSavedGame: Name, FID.
- GameModeChange (community schema, new): GameMode with observed values "MainGame", "Operation", "ProvingGrounds".

Location:
- Location: StarSystem, SystemAddress, StarPos [x,y,z] ly, Body, BodyID, BodyType, DistFromStarLS, Docked, Latitude, Longitude, StationName, StationType, MarketID, SystemFaction {Name, FactionState}, SystemAllegiance, SystemEconomy, SystemSecondEconomy, SystemGovernment, SystemSecurity, Population, Wanted, Factions[], Conflicts[], Powers[], PowerplayState, ThargoidWar{}, StationFaction, StationGovernment, StationAllegiance, StationServices, StationEconomies; Odyssey adds Taxi, Multicrew, InSRV, OnFoot.
- FSDJump: StarSystem, SystemAddress, StarPos, Body, JumpDist, FuelUsed, FuelLevel, BoostUsed, SystemFaction, SystemAllegiance, SystemEconomy, SystemSecondEconomy, SystemGovernment, SystemSecurity, Population, Wanted, Factions[] (Name, FactionState, Government, Influence, Happiness, MyReputation, PendingStates, RecoveringStates, ActiveStates, SquadronFaction, HappiestSystem, HomeSystem), Conflicts[] (WarType, Status, Faction1, Faction2), Powers, PowerplayState (InPrepareRadius, Prepared, Exploited, Contested, Controlled, Turmoil, HomeSystem), ThargoidWar. Live journals carry extra Powerplay 2.0 fields (ControllingPower, PowerplayConflictProgress, PowerplayStateControlProgress and similar); take them from the community schema.
- Also: CarrierJump (same shape as FSDJump plus carrier fields), Docked, Undocked, SupercruiseEntry, SupercruiseExit, SupercruiseDestinationDrop, StartJump, FSDTarget, ApproachBody, LeaveBody, Touchdown, Liftoff, NavRoute, NavRouteClear.

Ship loadout:
- Loadout: Ship, ShipID, ShipName, ShipIdent, HullValue, ModulesValue, HullHealth, UnladenMass, FuelCapacity {Main, Reserve}, CargoCapacity, MaxJumpRange, Rebuy, Hot, Modules[] of Slot, Item, On, Priority, Health, Value, AmmoInClip, AmmoInHopper, Engineering {EngineerID, Engineer, BlueprintID, BlueprintName, Level, Quality, ExperimentalEffect, Modifications[] of Label, Value, OriginalValue, LessIsGood}. Written at startup, on ship switch, after outfitting, and when docking an SRV.
- Also: ModuleInfo (plus ModulesInfo.json), StoredShips, StoredModules, ShipyardSwap, ShipyardNew, ShipyardBuy, ShipyardSell, ShipyardTransfer, SetUserShipName, ModuleBuy, ModuleSell, ModuleStore, ModuleRetrieve.

Materials inventory:
- Materials: Raw[], Manufactured[], Encoded[], each an array of {Name, Count}. Written at startup only; track changes through MaterialCollected, MaterialDiscarded, MaterialTrade, EngineerCraft (Ingredients), Synthesis, TechnologyBroker, MissionCompleted (MaterialsReward).
- On foot: ShipLocker, Backpack, BackpackChange (Added[] or Removed[] of Name, OwnerID, MissionID, Count, Type), BuyMicroResources, SellMicroResources, TradeMicroResources, TransferMicroResources, CollectItems, DropItems, UseConsumable.

Cargo: Cargo (Vessel, Inventory[] of Name, Count, Stolen, MissionID; the first Cargo event in a file carries the full inventory, later ones only signal that Cargo.json was rewritten), MarketBuy, MarketSell, CollectCargo, EjectCargo, CargoTransfer, MiningRefined, CargoDepot.

Engineering progress:
- EngineerProgress at startup: Engineers[] of Engineer, EngineerID, Rank, Progress ("Invited/Acquainted/Unlocked/Barred"; the manual's own example also shows "Known"), RankProgress. Single-engineer update: Engineer, EngineerID, Rank, Progress, RankProgress.
- EngineerCraft: Engineer, EngineerID, BlueprintName, BlueprintID, Level, Quality, ApplyExperimentalEffect, Ingredients[] of Name, Count, Modifiers[] of Label, Value, OriginalValue, LessIsGood (or ValueStr), Slot, Module. EngineerContribution, EngineerApply (legacy).
- Engineer IDs and names are in manual appendix 15.10 and in EDCD FDevIDs engineers.csv.

Ranks and reputation:
- Rank: Combat, Trade, Explore, Empire, Federation, CQC (0 to 8, Empire and Federation 0 to 14). Live Odyssey journals also include Soldier and Exobiologist; manual section 3.12 does not list them, but appendix 15.1 defines "Military Ranks" (Defenceless to Elite) and "Exobiologist Ranks" (Directionless to Elite).
- Progress: same keys, percent to next rank.
- Reputation: Empire, Federation, Independent, Alliance, each -100..+100; bands: hostile below -90, unfriendly to -35, neutral to +4, cordial to +35, friendly to +90, allied above.
- Promotion: one key per rank gained.

Statistics (startup, mirrors the in-game panel). Top-level sections: Bank_Account, Combat, Crime, Smuggling, Trading, Mining, Exploration, Passengers, Search_And_Rescue, Crafting, Crew, Multicrew, Material_Trader_Stats, CQC, and in Odyssey also Exobiology, FLEETCARRIER, plus TG_ENCOUNTERS and Thargoid data. Field names are Snake_Case, for example Bank_Account.Current_Wealth, Exploration.Systems_Visited, Exploration.Total_Hyperspace_Jumps, Exploration.Time_Played, Mining.Materials_Collected, Crafting.Recipes_Applied. v38 added the Passengers_Missions_<Type>_<vip|bulk>_<delivered|ejected> set.

Missions: Missions (Active[], Failed[], Complete[] of MissionID, Name, PassengerMission, Expires seconds), MissionAccepted (Name, LocalisedName, Faction, MissionID, Influence, Reputation, Reward, Wing, and type-dependent Commodity, Count, Donation, Donated, Target, TargetType, TargetFaction, KillCount, Expiry ISO 8601, DestinationSystem, DestinationStation, DestinationSettlement, NewDestinationSystem, NewDestinationStation, PassengerCount, PassengerVIPs, PassengerWanted, PassengerType), MissionCompleted, MissionFailed, MissionAbandoned, MissionRedirected, CargoDepot.

Exobiology: ScanOrganic (ScanType "Log", "Sample" or "Analyse", Genus, Species, Variant, SystemAddress, Body; Genus/Species/Variant come as "$Codex_Ent_..." symbols with _Localised siblings), SellOrganicData (MarketID, BioData[] of Genus, Species, Variant, Value, Bonus), FSSBodySignals and SAASignalsFound (Genuses[] on a body), CodexEntry. Sample spacing needs Status.json Latitude, Longitude and PlanetRadius (haversine), as discussed in the journal docs thread.

Mining: ProspectedAsteroid (Materials[] of Name, Proportion; Content "High/Medium/Low" string; MotherlodeMaterial; Remaining percent), MiningRefined (Type), AsteroidCracked, LaunchDrone, Cargo and Cargo.json for refined totals.

Powerplay: Powerplay at startup (Power, Rank, Merits, Votes, TimePledged seconds), PowerplayJoin, PowerplayLeave, PowerplayDefect (FromPower, ToPower), PowerplayCollect and PowerplayDeliver (Power, Type, Count), PowerplaySalary (Power, Amount), PowerplayVote, PowerplayVoucher, PowerplayFastTrack. Powerplay 2.0 (community schema): PowerplayMerits (Power, MeritsGained, TotalMerits), PowerplayRank (Power, Rank), DeliverPowerMicroResources, RequestPowerMicroResources; the Law and Disorder update added a PowerID field per the schema maintainer (2026-12-06).

Colonisation (all community schema; none in v38): ColonisationSystemClaim, ColonisationSystemClaimRelease, ColonisationBeaconDeployed, ColonisationConstructionDepot (MarketID, ConstructionProgress 0..1, ConstructionComplete, ConstructionFailed, ResourcesRequired[] of Name, Name_Localised, RequiredAmount, ProvidedAmount, Payment), ColonisationContribution (MarketID, Contributions[] of Name, Name_Localised, Amount). ColonisationConstructionDepot repeats about every 15 seconds while docked at a construction site, so deduplicate on content.

Fleet carrier: CarrierStats (CarrierID, Callsign, Name, DockingAccess, AllowNotorious, FuelLevel, JumpRangeCurr, JumpRangeMax, PendingDecommission, SpaceUsage {TotalCapacity, Crew, Cargo, CargoSpaceReserved, ShipPacks, ModulePacks, FreeSpace}, Finance {CarrierBalance, ReserveBalance, AvailableBalance, ReservePercent, TaxRate}, Crew[], ShipPacks[], ModulePacks[]), CarrierJumpRequest (SystemName, Body, BodyID, DepartureTime), CarrierJump, CarrierJumpCancelled, CarrierBuy, CarrierFinance, CarrierBankTransfer, CarrierDepositFuel, CarrierCrewServices, CarrierTradeOrder, CarrierDockingPermission, CarrierNameChange, CarrierDecommission, CarrierCancelDecommission, CarrierLocation (community schema), FCMaterials and FCMaterials.json.

On foot (Odyssey): SuitLoadout and SwitchSuitLoadout (SuitID, SuitName, SuitMods, LoadoutID, LoadoutName, Modules[] of SlotName, SuitModuleID, ModuleName, Class, WeaponMods), CreateSuitLoadout, DeleteSuitLoadout, RenameSuitLoadout, LoadoutEquipModule, LoadoutRemoveModule, Embark and Disembark (SRV, Taxi, Multicrew, ID, StarSystem, SystemAddress, Body, BodyID, OnStation, OnPlanet, StationName, StationType, MarketID), BookTaxi, BookDropship, CancelTaxi, DropshipDeploy, BuySuit, BuyWeapon, SellSuit, SellWeapon, UpgradeSuit, UpgradeWeapon, Backpack, BackpackChange, ShipLocker, CollectItems, DropItems, UseConsumable, ScanOrganic, SellOrganicData, plus Status.json Flags2 and the on-foot Status fields.

## 3. The Companion API (cAPI)

### 3.1 History and status

The cAPI is the web API behind Frontier's discontinued iOS companion app; EDMC's README (https://github.com/EDCD/EDMarketConnector/blob/main/README.md) describes it as "the "Companion" web API that Frontier originally supplied for their Elite Dangerous iOS app." Frontier moved it to OAuth2 with the Chapter Four update (late 2018) and published a developer registration flow. The EDCD-maintained reference documentation (https://github.com/EDCD/FDevIDs/tree/master/Frontier%20API , files FrontierDevelopments-oAuth2-notes.md, FrontierDevelopments-CAPI-endpoints.md, FrontierDevelopments-other-APIs.md, README.md) is the most complete public description; Frontier's own developer docs are behind the portal login at https://user.frontierstore.net/developer/docs .

### 3.2 Getting developer access in 2026

- Portal: https://user.frontierstore.net/developer (log in with a Frontier account). The EDCD notes: apply at user.frontierstore.net; approval "will _not_ be instant"; once approved, the "Developer Zone" lists your Clients with AUTH and CAPI scopes, "View" shows the Client ID and Shared Key, and "Regenerate key" replaces the key. A 2018 walkthrough (https://gist.github.com/shilga/ca58dac6f86a71bf27600b88605dd06c) describes it as the "developer apps" link at the bottom of auth.frontierstore.net, then "Register an App", then "put in some information". The exact form fields (application name, description, redirect URI) could not be verified because the page is behind a login; expect at least an application name and one or more redirect URIs, since the token exchange requires an exact redirect_uri match.
- Approval is a human step with no SLA. Forum thread https://forums.frontier.co.uk/threads/capi-shared-key-is-inactive.520830 (2019-08-31 onward): a client "created ... circa 2 weeks ago, but shared key is still inactive"; Frontier support "don't provide dedicated support to third party developers"; relayed Frontier statement (2019-09-18): "we will be revising the existing system to better account for new and upcoming community developers". No newer public statement on approval times was found. Register early and expect weeks.
- Frontier's own rules for the key (https://hosting.zaonce.net/docs/oauth2/instructions.html , updated 2019-01-22): "your API key SHOULD NOT be included in your open source code"; anyone else running an instance of your project must obtain their own key; "you will have to notify players what information you will be using and why"; PII includes real names, email addresses and in-game identities such as Commander names.
- Practical path for an open-source desktop app: register one client for the project and use the PKCE flow, which needs only the Client ID (no Shared Key). EDMC ships its Client ID as a plain constant in companion.py and reads an override from the CLIENT_ID environment variable; a PKCE public client's ID is not a secret in the OAuth2 sense, but Frontier's text above still asks that it not sit in the public repository. A reasonable compromise: keep the project's Client ID out of git (inject at build time), and let a user who builds from source register their own client and paste its Client ID into a setting. Never reuse EDMC's or any other tool's Client ID; Frontier tracks issues per client.
- User-Agent rule (EDCD FDevIDs Frontier API README): every request to the auth service and the cAPI must carry a User-Agent matching `EDCD-[A-Za-z]+-[.0-9]+`, for example `EDCD-YourApp-0.0.1`, where the middle part is the application name you registered, "so they can more easily track down anyone causing issues".

Steps a user would follow to register their own client (from the sources above, with the caveat that field names are unverified): sign in at https://user.frontierstore.net/ ; open the Developer section (https://user.frontierstore.net/developer); apply for developer access and wait for approval; then "Create Client" / "Register an App", give the app name and redirect URI(s) (for a desktop app either a custom scheme such as `openelite://auth` or `http://localhost:<port>/auth`); open "View" to copy the Client ID (a UUID). The Shared Key is not needed for PKCE. Users can revoke a client later under "Authorized Applications" in their user information page.

### 3.3 OAuth2 flow (authorization code with PKCE)

Sources: Frontier's instructions page above; EDCD oAuth2 notes; EDMC companion.py (https://github.com/EDCD/EDMarketConnector/blob/main/companion.py) and protocol.py.

- Authorization server: https://auth.frontierstore.net . Endpoints: `/auth` (authorize), `/token` (token), `/decode` (returns the decrypted JWT with iat and exp), `/me` (same without expiry data).
- Authorize request: `GET https://auth.frontierstore.net/auth?response_type=code&audience=frontier,steam,epic&scope=auth%20capi&client_id=<id>&code_challenge=<S256 challenge>&code_challenge_method=S256&state=<random>&redirect_uri=<encoded uri>`. `audience` selects the login providers shown (documented values: frontier, steam, xbox, psn, all; EDMC adds epic). `scope` must include `auth` as well as `capi`: with `capi` alone the token lacks fields and the cAPI answers 401 "Authentication token incomplete" (FDevIDs README and Athanasius/fd-api).
- PKCE: verifier = 32 random bytes, base64url; challenge = base64url(SHA-256(verifier bytes)) without padding; state = 32 random bytes base64url (EDMC). Frontier's page warns that the challenge must hash the raw bytes, not a hex string.
- Redirect URI: must be registered and must match exactly in the token request. EDMC uses the custom scheme `edmc://auth` on Windows (delivered to the running app via DDE) and `http://localhost:<ephemeral port>/auth` on Linux, macOS and when running from source. The EDCD notes give `myapp://fd-auth-redirect` as the example. Verify `state` on return.
- Token request: `POST https://auth.frontierstore.net/token`, `Content-Type: application/x-www-form-urlencoded`, body `grant_type=authorization_code&code=...&code_verifier=...&client_id=...&redirect_uri=...`. Response: access_token, refresh_token, token_type ("Bearer"), expires_in. Slow exchanges can return 401.
- Lifetimes: access token 4 hours (expires_in 14400; an older sample shows 14376). Refresh tokens rotate on every refresh and the chain is "usable for at most 25 days after the initial Authorization"; after that the user must log in again (they do not have to re-approve the client). EDMC's Troubleshooting wiki (https://github.com/EDCD/EDMarketConnector/wiki/Troubleshooting) phrases it as a forced re-authorization "25 days after you approved this application". Refresh: `POST /token` with `grant_type=refresh_token&client_id=...&refresh_token=...` (client_secret only for non-PKCE clients). A refresh returns 401 if the user revoked the client. Revoking does not invalidate access tokens that have not yet expired, because Frontier verifies them cryptographically rather than storing them.
- Account matching: the decoded token contains customer_id; EDMC refuses to proceed if `"F" + customer_id` differs from the FID in the journal ("customer_id doesn't match!"), which prevents mixing one commander's journal with another account's cAPI data. Do the same.
- One authorization at a time: "For a single game account combined with a single 'Client Id' only one authorisation can be active at a time" (EDMC Troubleshooting). Authorizing on a second PC invalidates the first PC's token. Tell users this when they run the app on two machines.
- Steam and Epic accounts: the Frontier account must be linked to the platform account. Frontier Support, "Elite Dangerous: Account Management and Troubleshooting" (https://customersupport.frontier.co.uk/hc/en-us/articles/25577997772956-Elite-Dangerous-Account-Management-and-Troubleshooting , "5 months ago Updated"): log in at https://user.frontierstore.net/user/info , click "Link Accounts", choose Steam, Epic Games or Xbox, follow the steps; unlink from the bottom right of "User Information". EDMC's wiki lists "Error: User not found" with "Your Steam account may not be linked to your Frontier account", and notes that entering Steam credentials where Frontier credentials are expected makes the auth site loop. Frontier accounts now use an emailed 2FA code at login (same support article), which the app's embedded flow must tolerate (use the system browser, never an embedded webview). Console accounts have no cAPI or journal access; EDMC: "It won't work with PS4 or Xbox accounts."

### 3.4 Endpoints and servers

Source: EDCD FrontierDevelopments-CAPI-endpoints.md, EDMC companion.py.

- Hosts: Live galaxy `https://companion.orerve.net` (since Odyssey Update 14 "this only returns data for the Live galaxy"); Legacy galaxy `https://legacy-companion.orerve.net`; beta/PTS `https://pts-companion.orerve.net` (used during public betas; existence during a future beta is not guaranteed). Pick the host from the journal's gameversion (>= 4.0.0 Live, else Legacy).
- Header: `Authorization: Bearer <access_token>` (use the token_type you were given). Plus the EDCD User-Agent.
- Paths: `/` (lists available endpoints), `/profile` (commander, credits, ranks, lastStarport, lastSystem, current ship with modules and engineering, owned ships), `/market` and `/shipyard` (the "last docked" station's market, services, outfitting and ships), `/fleetcarrier` (204 when the player owns none), `/journal` and `/journal/YYYY/MM/DD` (server-side copy of that day's journal; 204 if not played that day, 206 while the session is incomplete, keep retrying until 200), `/squadron`, `/communitygoals`, `/visitedstars` (may answer 102 while a file is generated). EDMC uses only profile, market, shipyard and fleetcarrier.
- Status codes: 401 invalid or expired token (since September 2019; before that 422), 418 "I'm a teapot" signals maintenance, 429 and 5xx should be retried with backoff (EDMC: 3 retries, backoff 0.5 s on the auth session; 5 on the cAPI session).
- Rate limits: no published numbers. EDCD notes: "In general try not to issue more than one query a minute", and Frontier has said throttling "might kick in if you perform more than 2 queries per second". EDMC enforces a 60 second minimum between query sets and 15 minutes between /fleetcarrier queries, with 10 second request timeouts (60 for fleetcarrier).
- Data freshness: "The CAPI's data itself can lag behind what the relevant game client is seeing." /market and /shipyard describe the last docked station, which can be stale after undocking or jumping. EDDN requires checking that the cAPI station and system names match the latest journal Docked event and aborting otherwise. /journal "should not" be expected to update in real time; query it after a session. No documented rule requires the game to be running or to have been played recently for /profile; the practical effects are that /journal returns 204 for days without play and that profile data reflects the last server-side state. EDMC greys out its cAPI "Update" button until the journal shows the commander in game, but that is EDMC's own design, not a Frontier restriction.

### 3.5 Other Frontier endpoints (no auth, general data)

Source: EDCD FrontierDevelopments-other-APIs.md (dated 2021-05-27). Community goals: `https://api.orerve.net/2.0/website/initiatives/list?lang=en` (JSON with `Accept: */*`, XML with `Accept: text/xml`; lang de, en, fr, es, pt, ru). GalNet: `https://cms.zaonce.net/en-GB/jsonapi/node/galnet_article` (JSON:API) and the RSS feed `https://community.elitedangerous.com/galnet-rss`. No public Frontier API exists for galaxy-wide station or market data; that is what EDDN and the community sites are for.

### 3.6 How EDMC documents it

EDMC (https://github.com/EDCD/EDMarketConnector) is the reference implementation: companion.py (auth, PKCE, endpoints, cooldowns), protocol.py (redirect handling), monitor.py (journal tailing), plugins/eddn.py, plugins/edsm.py, plugins/inara.py (upload rules), docs/Killswitches.md (remote feature kill switches used to stop a buggy release from polluting community services), PRIVACY.md, and the wiki pages Installation & Setup and Troubleshooting (the latter has the "Problems with Frontier Authentication" section quoted above).

## 4. Frontier's position on tools, and the EDCD community

Statements of support:

- Journal Manual v38 section 1: "There is a clear demand from players for third-party tools, and from tools developers for more information from the game and/or server api. The new Player Journal provides a stream of information about gameplay events which can be used by tools developers". Frontier staff (Paul Crowther, Senior Community Manager) post each new version to the forum thread in 2.1.
- Frontier's OAuth2 page (2019) is written for third-party developers and sets conditions (own API key, notify players).
- A Frontier developer also participates in the journal docs thread; community posters note that undocumented fields get fixed via "the EDCD discord server" and that details sometimes arrive "through the release notes or a forum post".

EDCD (Elite Dangerous Community Developers):

- Site: https://edcd.github.io/ : "EDCD is a group of developers that create and maintain 3rd party tools and sites for Elite:Dangerous." Member projects listed there: Captain's Log, Coriolis, EDDN, EDDI, EDDiscovery, E:D Market Connector, E:D Shipyard (edsy.org), EDSM, EDTS, Inara, Spansh.
- Discord: invite on the EDCD site https://discord.gg/0uwCh6R62aQ0eeAX ; the EDDN README gives https://discord.gg/DdqJ8nWVGc (channel #eddn for upload questions). Both were listed on the read date; invites can expire.
- GitHub organization https://github.com/EDCD , repositories worth knowing:
  - EDDN (https://github.com/EDCD/EDDN): the relay. Upload endpoint `https://eddn.edcd.io:4430/upload/` (trailing slash required; HTTP is rejected with 400); listener relay `tcp://eddn.edcd.io:9500`; status page https://eddn.edcd.io/ . Developer rules in docs/Developers.md: header fields uploaderID (commander name; the gateway hashes it), softwareName (unique and constant), softwareVersion (increment when output changes), gameversion and gamebuild (from Fileheader or LoadGame; send an empty string if unknown, never omit); add `horizons` and `odyssey` booleans from LoadGame only (never null); strip every `_Localised` key; messages "must not include Commander-specific data" beyond those headers; use `/test` schemas for anything that is not live production data and for all testing; do not send Legacy galaxy data to the live schemas; for cAPI-sourced data confirm the commander is docked and the station matches the latest journal event; wait at least one minute before retrying a failed upload and never retry 400 or 426 without fixing the message. Schemas (schemas/ on the live branch): commodity v3, outfitting v2, shipyard v2, journal v1 (events Docked, FSDJump, Scan, Location, SAASignalsFound, CarrierJump), codexentry, approachsettlement, blackmarket, dockingdenied, dockinggranted, fcmaterials_capi, fcmaterials_journal, fssallbodiesfound, fssbodysignals, fssdiscoveryscan, fsssignaldiscovered, navbeaconscan, navroute, scanbarycentre. The journal schema README requires removing Wanted, ActiveFine, CockpitBreach from Docked; Wanted, BoostUsed, FuelLevel, FuelUsed, JumpDist and the faction keys HappiestSystem, HomeSystem, MyReputation, SquadronFaction from FSDJump; Wanted, Latitude, Longitude and the same faction keys from Location; and adding StarSystem and StarPos from the last FSDJump/CarrierJump/Location where missing, with a location cross-check.
  - FDevIDs (https://github.com/EDCD/FDevIDs): CSV lookup tables keyed by Frontier's internal IDs: commodity.csv, rare_commodity.csv, outfitting.csv, shipyard.csv, material.csv, microresources.csv, engineers.csv, economy.csv, government.csv, security.csv, systemallegiance.csv, factionstate.csv, happiness.csv, rank CSVs (combat, trade, exploration, Empire, Federation, CQC), crimes.csv, passengers.csv, rings.csv, sku.csv, bundles.csv, terraformingstate.csv, dockingdeniedreasons.csv, plus the "Frontier API" documentation folder used in section 3.
  - EDMarketConnector (reference client, see 3.6), EDMC-Plugin-Registry, EDDI (companion app with voice responder), EDDP, coriolis and coriolis-data (ship builds and the data model many tools reuse), TickDetector (BGS tick), EliteCustomButtonNames.
- Outside the EDCD org but part of the same ecosystem: jixxed/ed-journal-schemas (section 2.1), kayahr/ed-journal, EDDiscovery/EDDiscovery, Spansh (https://spansh.co.uk/ , data dumps at https://spansh.co.uk/dumps ; the API is used by many tools but has no official public documentation as of the read date; issues go to https://github.com/spansh/elite-dangerous-issues per the Spansh forum thread), Ardent (https://github.com/iaincollins/ardent-api , a documented open REST API over EDDN data).

## 5. Does playing in Solo change anything?

- Journals: identical in every mode. LoadGame carries `GameMode` ("Open", "Solo" or "Group") and `Group`; the new GameModeChange event (community schema) reports switches between "MainGame", "Operation" and "ProvingGrounds" (CQC). The server-side state the journal reflects (BGS, markets, Powerplay, colonisation) is shared across all modes.
- cAPI: no mode dependency is documented anywhere; EDMC and the EDCD notes make no distinction.
- EDDN: docs/Developers.md and the schema READMEs contain no game-mode rule. EDMC uploads from Solo exactly as from Open; it only withholds journal messages while the player is crew on someone else's ship ("not when on a crew"), during betas (they go to /test schemas), and for the Legacy galaxy. Solo market and system data is identical to Open data and is wanted.
- EDSM and Inara: EDMC's plugins send regardless of mode; both services accept Live galaxy data only since Update 14 (EDMC Installation & Setup wiki).
- Enforcement: the sanction ladder in 1.3 starts with removing Open and Private Group access, which a Solo player would not notice, but the EULA applies in every mode and permanent account closure is total. Solo is not a safe harbor for a rule-breaking tool; it only means that other players cannot be affected by it.

## Checklist for the app

1. Read only files Frontier writes for tools: the Journal.*.log files and the companion JSON files in the Saved Games folder. Open them read-only with sharing. Never write to, lock, move or delete anything in that folder.
2. Never read, write or inspect the game's process memory, inject code, hook DirectX or input, patch binaries, edit game files, or intercept the game's network traffic. This is the "Client Manipulation" category that gets accounts closed.
3. Never send input to the game (keystrokes, mouse, gamepad), never automate gameplay, never schedule actions that happen while the player is away. Not even "convenience" macros.
4. Overlay, if ever built: a separate transparent top-most window only, drawn by the app, no process injection. Make it optional and default off.
5. Use the cAPI only through Frontier's OAuth2 with the project's own registered Client ID and the PKCE flow. No shared or borrowed client IDs. Open the login in the system browser, verify `state`, check that the token's customer_id matches the journal FID.
6. Send the EDCD User-Agent `EDCD-OpenEliteDangerous-<version>` on every auth and cAPI request, and register the same application name with Frontier.
7. Respect the cAPI load guidance: at most one query set per minute, /fleetcarrier at most every 15 minutes, 10 second timeouts, exponential backoff on 429 and 5xx, stop on 418 (maintenance), re-authenticate on 401. Query /market and /shipyard only right after a Docked event and verify the station name before using the data.
8. Store tokens in the OS credential store (Windows Credential Manager, macOS Keychain), never in plain config files or logs. Expect 4 hour access tokens, rotating refresh tokens and a forced re-login after 25 days. Warn users that authorizing on a second computer invalidates the first.
9. Tell the user, before the first login, which data the app reads from the cAPI and why (Frontier requires this), and provide a way to log out and a link to revoke the app at https://user.frontierstore.net/ .
10. Community uploads (EDDN, EDSM, Inara) are opt-in per service, default off. For EDDN follow docs/Developers.md: correct header fields, `horizons` and `odyssey` from LoadGame, strip `_Localised` keys and the personal fields listed in section 4, send Live galaxy data only, use `/test` schemas during development, never retry 400 or 426 blindly, back off one minute after failures.
11. Do not scrape frontierstore.net, elitedangerous.com or the forums; use only the documented JSON endpoints (community goals, GalNet) if that content is wanted.
12. No AI or ML training on game content inside or around the app (EULA clause 3). Client-side parsing and statistics are fine; feeding journal text or screenshots to an LLM feature would need a careful look at the clause.
13. Keep the project non-commercial. Donations are fine; paid features, sponsorships or a commercial site need written permission from community@frontier.co.uk.
14. Branding: no Frontier or Elite Dangerous logos, insignia or game textures. Original icons. Put the long-form Media Usage disclaimer in the README, About dialog and website, with "Frontier Developments plc" spelled out, and say the project is unaffiliated.
15. Do not add features that reveal information the game hides from the player in that moment (for example, data about other commanders in the instance). Stick to the player's own journal and account data plus public community data.
16. Keep the app's Client ID out of the public repository (build-time injection) and offer a settings field for users who want to use their own registered client.
17. Watch the Frontier forum thread "Journal docs for Odyssey release" and the EDCD Discord for format changes; version the parser by Fileheader gameversion.

## Setup breadcrumbs

Frontier account
- Create or manage: https://user.frontierstore.net/ (login now sends a verification code by email from no-reply@frontierstore.net).
- Link Steam, Epic Games or Xbox: https://user.frontierstore.net/user/info , button "Link Accounts". Unlink from the bottom right of the same page. Needed before cAPI login works for Steam and Epic players.
- Revoke apps: "Authorized Applications" on the user information page.

cAPI application (developer)
- Portal: https://user.frontierstore.net/developer ; developer docs (login required): https://user.frontierstore.net/developer/docs . Apply for developer access, wait for approval (days to weeks, no SLA), then create a client with the app name and redirect URI(s).
- What you get: a Client ID (a UUID, for example `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`) and a Shared Key (long random string; only needed for confidential clients, not for PKCE). The key can be regenerated in the portal.
- Public documentation: https://hosting.zaonce.net/docs/oauth2/instructions.html (Frontier), https://github.com/EDCD/FDevIDs/tree/master/Frontier%20API (EDCD), https://github.com/EDCD/EDMarketConnector/blob/main/companion.py (working code).

EDSM (Elite Dangerous Star Map)
- Account: https://www.edsm.net/ (register with the commander name used in game).
- API key: https://www.edsm.net/settings/api (this is the "Elite Dangerous Star Map credentials" link EDMC shows; the user menu under the commander picture, top right, also leads there). The key is a single alphanumeric string; exact length not verified in this session because edsm.net sat behind a bot check.
- Journal upload endpoint: https://www.edsm.net/api-journal-v1 (POST with commanderName, apiKey, fromSoftware, fromSoftwareVersion, fromGameVersion, fromGameBuild, message). EDSM publishes a discard list at https://www.edsm.net/api-journal-v1/discard of events it does not want; honor the X-Rate-Limit-Remaining and X-Rate-Limit-Reset headers. Other docs: https://www.edsm.net/en/api-v1 , https://www.edsm.net/en/api-system-v1 .

Inara
- Account: https://inara.cz/ .
- API key: https://inara.cz/settings-api/ (menu path reported by users: Settings, then "Inara API"). Alphanumeric string; format not verified in this session because inara.cz required a bot check.
- Endpoint: https://inara.cz/inapi/v1/ with a header object carrying appName, appVersion, isBeingDeveloped, APIkey, commanderName, commanderFrontierID. Inara asks application developers to register the application name (see https://inara.cz/elite/inara-api-devguide/ and https://inara.cz/elite/inara-api-docs/ ; not read directly). Keys from EDSM and Inara are not interchangeable. EDMC batches events and sends at most once every 35 seconds.

EDDN
- No account or key. Upload URL https://eddn.edcd.io:4430/upload/ , docs https://github.com/EDCD/EDDN/blob/live/docs/Developers.md , schemas https://github.com/EDCD/EDDN/tree/live/schemas , status https://eddn.edcd.io/ . Pick a softwareName and keep it forever.

Spansh
- No key found and no official API documentation as of the read date (the site owner's Patreon lists documentation as a funding goal). Data dumps: https://spansh.co.uk/dumps . Issues: https://github.com/spansh/elite-dangerous-issues . Treat the API as undocumented and ask on the EDCD Discord before relying on it.

EDCD
- Discord: https://discord.gg/0uwCh6R62aQ0eeAX (from https://edcd.github.io/) or https://discord.gg/DdqJ8nWVGc (from the EDDN README). GitHub: https://github.com/EDCD .

Open points not verified in this session
- The exact fields on Frontier's developer client registration form and the current approval wait time (portal behind login; last public reports are from 2019).
- Whether Frontier has any written position on overlays or voice control tools (none found).
- Current status of the Mod Policy page (HTTP 403) and whether it is considered applicable to Elite Dangerous.
- Status.json Flags2 bits 20 to 22 and the Powerplay 2.0 fields in FSDJump/Location (community reports only; check against a live journal).
- EDSM and Inara API pages (bot checks); facts above come from EDMC source and wiki.
- Whether https://pts-companion.orerve.net is still provisioned for future betas.
