# Inara feature and API inventory

Date of sweep: 2026-12-17. Target: Elite Dangerous 4.5 companion app gap analysis.

## How this was gathered

Live inara.cz returned HTTP 503 to every automated path today (WebFetch, curl with a browser user agent, and the desktop app's built-in browser, which received an "ACCESS CHECK REQUIRED ... Confirm and continue" bot page that was not clicked). Everything below comes from:

- Wayback Machine snapshots of inara.cz pages (most Oct to Dec 2026; API docs 2025-05-23; dev guide 2026-03-08), fetched with the raw `id_` endpoint.
- The Wayback CDX index of archived `inara.cz/elite/*` paths (used to enumerate URL families).
- Client source on GitHub that uses the Inara API: EDMC `plugins/inara.py` and ChangeLog, EDDI `EddiInaraService/InaraService.cs` and `InaraResponder/InaraResponder.cs`, BGS-Tally `targetmanager.py`, corenting/ED-API, EDLD, ed-mcp, EliteNexus, ed-ring-colony notes.
- Eight WebSearch queries (budget then exhausted).

Confidence in the table applies to the Inara feature and URL. Third-party sources in column 4 (EDSM, Spansh, EDDN, cAPI, EliteBGS, journal) are from working knowledge of those projects and were not re-verified in this sweep.

## Feature inventory

| Feature | What it does | URL pattern or how reached | Data source a third-party app could use | Confidence |
|---|---|---|---|---|
| Commander profile overview | Role, registered ship, credits, overall assets, rank, squadron, allegiance, power, avatar | `/elite/cmdr/{inaraUserID}/`; search `/elite/cmdrs/?search={name}` | API `getCommanderProfile` (eventData.searchName; works with generic key; returns ranks, squadron, main ship, inaraURL, otherNamesFound) | confirmed |
| Profile: ranks and awards | Pilots Federation, Navy, Powerplay rank, engineer ranks, reputation | `/elite/cmdr-ranks/{id}/`, `/elite/cmdr-reputation/{id}/`, `/elite/cmdr-reputation-engineers/{id}/` | Own: journal Rank/Progress/Reputation/EngineerProgress, cAPI profile. Others: `getCommanderProfile` (pilot ranks only) | confirmed |
| Profile: fleet | Ship list, ship modules, personal equipment, systems where ships are stored; per-ship loadout page | `/elite/cmdr-fleet/{id}/`, `/elite/cmdr-fleet-ship/{id}/{shipInaraID}/`, `/elite/cmdr-fleet-list/{id}/`, `/elite/cmdr-fleetcarrier/{id}/{carrierID}/`, `/elite/cmdr-modules/{id}/` (stored modules) | Write: `addCommanderShip`, `setCommanderShip`, `setCommanderShipLoadout`, `setCommanderShipTransfer`, `delCommanderShip`, `setCommanderStorageModules`. Read: own journal Loadout/StoredShips/StoredModules, cAPI profile and shipyard. No read API for fleets | confirmed |
| Profile: inventory | Materials, cargo, ship locker items | `/elite/cmdr-inventory/{id}/` | Write: `setCommanderInventory`, `setCommanderInventoryCargo`, `setCommanderInventoryMaterials`, item add/del/set variants, `resetCommanderInventory`. Read: journal Materials/Cargo/ShipLocker, cAPI. No read API | confirmed |
| Profile: missions log | Accepted, completed, failed, abandoned missions | `/elite/cmdr-missionlog/{id}/` | Write: `addCommanderMission`, `setCommanderMissionCompleted/Failed/Abandoned`. Read: journal MissionAccepted/Completed/Failed/Abandoned. No read API | confirmed |
| Profile: credits | Balance, assets, loan, credits log, assets breakdown, transactions | `/elite/cmdr-credits/{id}/`, `/elite/cmdr-credits-assets/{id}/`, `/elite/cmdr-credits-transactions/{id}/` | Write: `setCommanderCredits`. Read: journal LoadGame/Statistics, cAPI profile. No read API | confirmed |
| Profile: flight log | FSD jumps, carrier jumps, dockings, landings | `/elite/cmdr-flightlog/{id}/` (`?page=N`) | Write: `addCommanderTravelFSDJump/Dock/CarrierJump/Land`, `setCommanderTravelLocation`. Read: journal, EDSM api-logs-v1 (own). No read API | confirmed |
| Profile: combat log | Deaths, interdictions, escapes, PvP kills | `/elite/cmdr-combatlog/{id}/` | Write: `addCommanderCombatDeath/Interdicted/Interdiction/InterdictionEscape/Kill` (header commanderName required). Read: journal Died/Interdicted/Interdiction/PVPKill | confirmed |
| Profile: statistics | In-game Statistics block | `/elite/cmdr-gamestats/{id}/` | Write: `setCommanderGameStatistics` (journal Statistics passed as is). Read: journal Statistics | confirmed |
| Profile: friends | Inara friends list and requests | Login-only page (archived path `/elite/user-friends/`, not readable) | Write: `addCommanderFriend`, `delCommanderFriend` (commanderName, gamePlatform). Read: journal Friends event (status changes only). No read API | URL unverified, API confirmed |
| Profile: logs, logbook, notes, favorites, biography, gallery, personal content, architect, suit loadouts | Achievement log, logbook entries, notes, favorites, colonisation architect page, Odyssey loadouts | `/elite/cmdr-logs/{id}/`, `/elite/cmdr-logbook/{id}/`, `/elite/cmdr-logbook-entry/{id}/{entry}/`, `/elite/cmdr-notes/{id}/`, `/elite/cmdr-favorites/{id}/`, `/elite/cmdr-biography/{id}/`, `/elite/cmdr-gallery/{id}/`, `/elite/cmdr-personalcontent/{id}/`, `/elite/cmdr-architect/{id}/`, `/elite/cmdr-equipment-loadouts/{id}/` | Suit loadouts: `setCommanderSuitLoadout`, `updateCommanderSuitLoadout`, `delCommanderSuitLoadout`. Permits: `addCommanderPermit`. Rest is Inara-only | confirmed (paths from CDX) |
| Frontier account import | Imports commander data via Frontier login (cAPI) | `/elite/frontierconnect/`, `/elite/cmdr-gameimportfaq/` | cAPI directly | confirmed (path only) |
| Nearest stations by service | Nearest stations from a reference system with service, pad, distance and faction filters | `/elite/nearest-stations/?ps1={refSystem}&pa1[]={serviceID}&formbrief=1`; hub `/elite/nearest/`. Params: pi17 surface (0 yes, 2 yes without Odyssey, 1 no), pi18 pad (1 S, 2 M, 3 L), pi19 max Ls, pi2=1 ignore carriers, pi16 station type, pa5[] economy, pi13/pi14 owner allegiance/government, pa2[] states, pi3/pi4/pi5/pi6/pi7/pi23/pi20/pa4[] system allegiance/government/economy/security/power/population/claimed/powerplay state, ps2+pi25 owner faction, ps3+pi24 faction present | Spansh station search (services filter), EDSM api-system-v1/stations (otherServices), EDDN or journal Docked StationServices | confirmed |
| Nearest material trader | Material trader search, optionally by type | `pa1[]=25` all, `25-10` Raw, `25-11` Manufactured, `25-12` Encoded. Menu link: `/elite/nearest-stations/?pi17=1&pi18=3&pi19=5000&pa1[]=25&formbrief=1` | Spansh/EDSM station services "Material Trader"; trader subtype is not in journals, Inara infers it from economy | confirmed |
| Nearest technology broker | Tech broker by type | `pa1[]=26` all, `26-10` Human, `26-20` Sirius, `26-30` Guardian | Spansh/EDSM station services "Technology Broker" | confirmed |
| Nearest interstellar factors | Interstellar factors contact | `pa1[]=18` | Spansh/EDSM services "Interstellar Factors Contact" | confirmed |
| Nearest shipyard / outfitting / other services | Any station service | `pa1[]=14` shipyard, `9` outfitting, `4` commodity market, `3` black market, `6` Universal Cartographics, `23` power contact, `24` search and rescue, `33` redemption office, `38` Vista Genomics, `39` Pioneer Supplies, `41` Frontline Solutions, `42` system colonisation, `43` construction services, `44` refinery contact, `45` record cleaner, `37` bartender, `35` concourse, `28/29/32` carrier vendor/services/administration, `8` missions, `5` contacts, `10` crew lounge, `11` rearm, `12` refuel, `13` repair, `15` tuning, `16` workshop, `34` vendors | Spansh/EDSM station services; EDDN | confirmed |
| Nearest engineer | No service ID; use Engineers page, or economy filter `pa5[]=17` (Engineer) in nearest-stations | `/elite/engineers/`; `/elite/nearest-stations/?ps1={sys}&pa5[]=17` | Static engineer location data; journal EngineerProgress for own unlocks | economy filter unverified |
| Nearest outfitting (ships, modules, suits, weapons) | Nearest vendors of a ship, module or Odyssey equipment by name | `/elite/nearest-outfitting/?ps1={refSystem}&pa3[]={itemID}`; IDs `xship{N}` for ships (xship15 Adder), numeric for modules (70021 = 1A AFMU), `equip{N}` for suits/weapons (equip12 Artemis G1); pi21=1 discounted only, pi14 power filter, pi2 ignore carriers, pi18/pi19/pi17 as above | EDDN outfitting/shipyard, Spansh station search by module/ship, EDSM stations/outfitting and /shipyard | confirmed |
| Nearest star systems / minor factions / bodies / signals / misc | System filters; faction filters; bodies by ring type, reserves, materials pa4[], star class; signals pi30 (beacons, RES tiers, Titan); misc pi20 (1 wars, 6 restore, 7 mining, 9 massacre missions, 10 multistate factions) | `/elite/nearest-starsystems/`, `/elite/nearest-minorfactions/`, `/elite/nearest-bodies/`, `/elite/nearest-signals/`, `/elite/nearest-misc/` with `ps1={refSystem}` | Spansh systems/bodies search, EDSM, EliteBGS (states), EDDN FSSSignalDiscovered | confirmed |
| Star system page | Economy, government, allegiance, population, controlling faction, Inara traffic, security, state, star type, coords, permit, factions with influence, powerplay block, main stations | `/elite/starsystem/?search={name}` or `?search={systemAddress}` (dev guide), `/elite/starsystem/{id}/`; list `/elite/starsystems/?search=`; tabs `/elite/starsystem-stations/{id}/`, `-bodies`, `-expansions`, `-exploited` (frontline), `-powerplay` | EDSM api-system-v1 (system, bodies, stations, factions), Spansh, EDDN FSDJump/Location. Inara API: none | confirmed |
| Station page | Services, economy, pad, distance, type, faction, update times; carrier docking access; tabs Shipyard & Outfitting, Market, Material trader / Bartender, Construction | `/elite/station/?search={station} [{system}]` or `?search={carrierCallsign}` (dev guide), `/elite/station/{id}/`; `/elite/station-outfitting/{id}/`, `/elite/station-market/{id}/`, `/elite/station-trader/{id}/`, `/elite/station-depot/{id}/`; list `/elite/stations/?search=` | EDSM/Spansh station data, EDDN commodity/outfitting/shipyard, cAPI market and shipyard for the docked station. Inara API: none (travel events return stationInaraURL and marketInaraURL only) | confirmed |
| Minor faction page | Government, allegiance, origin, residents, presence, controlled assets, player faction yes/no, supporters, happiness and state overview, 30-day influence history graph; tabs Star systems, States, Conflicts, Assets | `/elite/minorfaction/?search={name}` (dev guide), `/elite/minorfaction/{id}/`, `/elite/minorfaction-presence/{id}/`, `-states`, `-conflicts`, `-assets`; list `/elite/minorfactions/?search=` | EDSM api-system-v1/factions (showHistory), EliteBGS API (history, conflicts), EDDN FSDJump factions. Inara API: none | confirmed |
| BGS reports | Most presence, most controlled systems; security report; traffic report | `/elite/reports-factions/`, `/elite/reports-security/`, `/elite/reports-traffic/` | EDSM traffic/deaths per system; no galaxy-wide equivalent | confirmed |
| Player factions list | List of player minor factions | `/elite/playerfactions/` | No authoritative public source (EDDB closed) | content unverified |
| Faction search and "my faction" | Faction search by name; squadron can support a faction (Supporters count, squadron faction activity page) | `/elite/minorfactions/?search=`; `/elite/squadron-faction-activity/{squadronID}/` (member page) | App-side feature; EliteBGS faction lookup | "my faction" page unverified |
| Commodity search (best buy/sell) | Best prices to buy or sell a commodity near a reference system | `/elite/commodities/?pi1=1` (buy) or `pi1=2` (sell) `&pa1[]={commodityID}&ps1={refSystem}`; pi10 order (1 price, 3 distance, 2 supply/demand, 4 last update), pi11 max Ly, pi3 pad, pi9 max Ls, pi4 surface, pi8 carriers, pi13 stronghold carriers, pi5 max age hours, pi12 price condition, pi7 min supply/demand, pi14 power, pa4[] powerplay state, ps3 faction | EDDN commodity schema, Spansh market data and dumps, EDSM stations/market. Inara API: none | confirmed |
| Commodity page | Averages, min/max, producers/consumers, top buy and sell locations | `/elite/commodity/{id}/`; full list `/elite/commodities-list/` | As above; static list from EDCD FDevIDs | confirmed |
| Rare commodities | Rare goods with seller, supply, buy price, estimated profit vs reference system | `/elite/commodities-rare/` | Static rare list (EDCD rare_commodity.csv) plus EDDN prices | confirmed |
| Trade routes finder | Most profitable routes from a system | `/elite/market-traderoutes/?ps1={refSystem}&pi2={maxRouteLy: 10..80,500,1000}&pi10={cargoCapacity, default 720}&pi5={maxPriceAgeHours: 8,16,24,48,72}&pi3={pad}&pi9={maxLs}&pi4={surface}&pi7={minSupply}&pi12={minDemand}&pi8=1 (round trips)&pi14/pa4[] (source power/state)&pi15/pa5[] (target power/state)&pi1={order: 0 profit, 4 profit per hour, 1 last update, 2 route distance, 3 distance}` | Spansh trade route planner API, or compute from EDDN/Spansh market data | confirmed |
| Components trading (Odyssey items buy/sell) | Where bartenders buy or sell Odyssey goods, data, assets | `/elite/market-materials/?pi1=1 or 2&ps1={refSystem}&pa1[]={type%7CitemID}` (e.g. 7%7C10297 Accident Logs) | No public aggregated source known (bartender stock is not in EDDN) | confirmed; source: none |
| Engineers | Engineer list and page: location, discovery, meeting and unlock requirements, reputation gain, blueprint grades | `/elite/engineers/` (`?param1=` filter), `/elite/engineer/{id}` | Static data; journal EngineerProgress; API write `setCommanderRankEngineer` | confirmed |
| Blueprints and upgrades | Grades, modifiers, crafting cost per roll, engineers; Odyssey equipment upgrades; experimental effects; synthesis | `/elite/blueprints/`, `/elite/blueprint/{id}/`, `/elite/equipment-blueprint/{id}/`, `/elite/experimentaleffects/`, `/elite/synthesis/` | Static data (Coriolis/EDSY, EDCD) | confirmed |
| Components database | Materials and components list; Odyssey "Goods and data" tab; item page with Need/Have/Missing and "Find trade offer" | `/elite/components/`, `/elite/component/{id}/`, `/elite/componentitem/{id}/` | Static item data; own counts from journal | confirmed |
| Technology broker unlocks | Unlock costs for Human, Guardian modules, Guardian weapons | `/elite/techbroker/` | Static data; journal TechnologyBroker | confirmed |
| Crafting list (wishlist) and missing components | Wanted blueprints, tech broker items, equipment, synthesis with Need/Have/Missing against uploaded inventory | `/elite/cmdr-craftinglist/{id}/`, `-techbroker`, `-components`, `-equipment`, `-synthesis`, item pages `-item/`, `-techbroker-item/`, `-equipment-item/`, `-synthesis-item/` | Inara-only; compute locally from journal inventory plus static blueprint data | confirmed |
| Ships database | Ship stats, comparison, shipyard pages | `/elite/ships/`, `/elite/ship/{id}/`, `/elite/ships-comparison/`, `/elite/shipyard/`, `/elite/shipyard-ship/`, `/elite/shipyard-comparison/` | Static data (Coriolis, EDCD shipyard.csv) | list and ship page confirmed; comparison paths from CDX only |
| Modules and equipment lookup | Module and Odyssey equipment list linking to nearest vendor search | `/elite/outfitting/` | Static outfitting data (EDCD), EDDN | confirmed |
| Powerplay 2.0 overview | Per power: strongholds, fortified, exploited, controlled, lost, downgraded, upgraded, gained, % of CMDRs; Priorities; History | `/elite/powerplay/`, `/elite/powerplay-priorities/`, `/elite/powerplay-history/` | Journal/EDDN FSDJump powerplay fields, Spansh systems dump | overview and priorities confirmed; history content unverified |
| Powerplay cycle | "Powerplay cycle ends in" countdown | `/elite/galaxy/` | Compute locally; journal Powerplay event | confirmed |
| Power pages | HQ, allegiance, strongholds, fortified, exploited, totals, population; tabs Controlled, Exploited, Contested, Rankings, History | `/elite/powers/`, `/elite/power/{id}/`, `/elite/power-controlled/{id}/`, `-exploited`, `-contested`, `-rankings`, `-history` | Journal/EDDN; rankings Inara-only (from `setCommanderRankPower` uploads) | confirmed |
| System control (Powerplay) | Per-system state, controlling power, control progress %, reinforcement and undermining, decay, predicted control, frontline systems | `/elite/starsystem-powerplay/{id}/`; also on `/elite/starsystem/{id}/` | Journal/EDDN FSDJump PowerplayStateControlProgress/Reinforcement/Undermining | confirmed |
| Powerplay rankings | Commander rankings by power | `/elite/rankings-powerplay/` | Inara-only | confirmed |
| Community goals | Location, objective, tier progress, contributors, contributions, end, status, tier reward bands, description | `/elite/communitygoals/` (`?page=N`); summary on `/elite/galaxy/` | API `getCommunityGoalsRecent` (generic key); journal CommunityGoal; writes `setCommunityGoal`, `setCommanderCommunityGoalProgress` | confirmed |
| Galnet archive | Full archive, paginated, topic tags | `/elite/galnet/` (`?page=N`), `/elite/galnet/{tagID}/` (1 Federation, 2 Empire, 14 Thargoids, 20 Independent); no per-article Inara permalink seen | Frontier Galnet JSON (cms.zaonce.net galnet_article, as used by corenting/ED-API), elitedangerous.com/news/galnet | archive confirmed; permalink unverified |
| Thargoid war | Status, kills, rescues, supplies, war hero, active conflicts; Conflicts and Damaged stations tabs | `/elite/thargoidwar/`, `/elite/thargoidwar-conflicts/`, `/elite/thargoidwar-locations/`, `/elite/thargoidwar-conflict/{id}/` | Journal/EDDN FSDJump ThargoidWar block; DCoH watch API | confirmed |
| Galaxy overview | Galactic time, cycle countdown, CGs, conflicts, powerplay deltas, Thargoid war, security report | `/elite/galaxy/` | Combination of the above | confirmed |
| Rankings and statistics | Overall rankings, CQC rankings, top tens, galaxy statistics | `/elite/rankings/`, `/elite/rankings-cqc/`, `/elite/rankings-tops/`, `/elite/galaxy-statistics/` | Inara-only | confirmed |
| Squadrons | List (members, active, language, timezone), search (name, ps1 language, pi8 timezone, pi2 allegiance, pi3 power, pa1[] tags, pi4..pi7 minimum counts), squadron page with About, Roster, Documents, Missions; member/admin pages | `/elite/squadrons/`, `/elite/squadrons-search/`, `/elite/squadron/{id}/`, `/elite/squadron-about/{id}/`, `-roster`, `-documents`, `/elite/squadron-document/{id}/{doc}/`, `-missions`; member pages `squadron-join`, `-recruits`, `-officers`, `-assets`, `-coalitions`, `-supporters`, `-faction-activity`, `-fleet-carrier`, `-history-actions`, `-mission`, `-board-latest`, `-rankings-cqc`, `-settings-details` | `getCommanderProfile` returns commanderSquadron (ID, name, members, member rank, inaraURL). Journal SquadronStartup. No squadron read API; in-game leaderboards have no public source | confirmed (public tabs); member pages from CDX only |
| Squadron applications | Join/apply flow | `/elite/squadron-join/{id}/` | Inara-only | path confirmed, content unverified |
| Bulletin board, forum, logbooks, gallery | Recruitment ads, discussion board, player logbooks, screenshots | `/elite/bulletinboard/`, `/elite/board/`, `/elite/board-thread/{id}/`, `/elite/logbooks/`, `/elite/logbook/{id}/`, `/elite/gallery/` | Inara-only | confirmed |
| Data hub and site search | Entry page for data tools; global search | `/elite/database/`, `/elite/search/?search={text}` | n/a | confirmed |
| SLEF export/import | Ship Loadout Exchange Format; export from a fleet ship page; import by POSTing SLEF JSON in field `externalslefimport` to the ship's `appURL` while the owner is logged in | Docs `/elite/inara-impexp-slef/`; export from `/elite/cmdr-fleet-ship/{id}/{ship}/` (button not visible in archived copy) | Open JSON format (header appName/appVersion/appURL; data Ship/Modules with Slot/Item/Engineering) | docs confirmed; export button location unverified |
| Inara API, settings, app registration | Personal API key in user settings; approved app list; dev guide; docs | `https://inara.cz/settings-api` (link used by EDMC, login redirect), `/elite/cmdr-settings-api/` (third-party docs), `/elite/inara-api/`, `/elite/inara-api-devguide/`, `/elite/inara-api-docs/`; endpoint `POST https://inara.cz/inapi/v1/` | API itself | endpoint and docs confirmed; settings path unverified |
| Discord or other integrations | None found in archived pages; only API, SLEF and Frontier account import | n/a | n/a | unverified (absence) |
| "Elite Dangerous Live" server status | Not found on archived home, galaxy or news pages | n/a | Frontier server status endpoint (ed-server-status.orerve.net, not verified today) | unverified (not found) |

## API endpoint and payload shapes (confirmed from archived docs 2025-05-23)

Endpoint: `POST https://inara.cz/inapi/v1/`, body `application/json`, uncompressed. Single endpoint for all events. Responses come back in request order.

Request envelope:

```json
{
  "header": {
    "appName": "MyInaraApp",
    "appVersion": "1.01",
    "isBeingDeveloped": true,
    "APIkey": "user personal key or generic application key",
    "commanderName": "Artie",
    "commanderFrontierID": "F123456"
  },
  "events": [
    {
      "eventName": "getCommanderProfile",
      "eventTimestamp": "2017-05-02T17:30:49Z",
      "eventCustomID": 1234,
      "eventData": { "searchName": "artie" }
    }
  ]
}
```

Header fields: `appName` (required), `appVersion` (required, "1.2.4" style), `isBeingDeveloped` (boolean; skips global events such as setCommunityGoal), `APIkey` (required), `commanderName` (recommended whenever a personal key is used; required for combat events), `commanderFrontierID` ("F123456" or "123456").

Event fields: `eventName` (required), `eventTimestamp` (required, ISO 8601, not older than 30 days, should be the journal time of the event), `eventCustomID` (optional, echoed back), `eventData` (required, object or array; `getCommunityGoalsRecent` takes `[]`).

Response envelope: `header.eventStatus`, `header.eventStatusText` (errors only), `header.eventData` (userID, userName when a personal key authorised), then `events[]` each with `eventStatus`, optional `eventStatusText`, optional `eventCustomID`, optional `eventData`.

Status codes: 200 OK; 202 warning (for example multiple matches); 204 soft error (no results); 400 error (bad properties; event skipped, or whole batch cancelled on failed authorization). Clients also observe 400 with text "Too much requests, slow down, cowboy. ;) ..." (EDMC ChangeLog) and "access to API was temporarily revoked" (EDDI).

Read events (the only two):

- `getCommanderProfile` with `eventData.searchName`. Exact in-game name match first, then Inara user name search. Returns `userID`, `userName`, `commanderName` (only on exact match), `commanderRanksPilot[]` (rankName, rankValue, rankProgress; live responses send rankValue as a string per ed-mcp notes), `preferredAllegianceName`, `preferredPowerName`, `commanderMainShip` (shipType, shipName, shipIdent, shipRole), `commanderSquadron` (SquadronID, SquadronName, SquadronMembersCount, SquadronMemberRank, inaraURL), `preferredGameRole`, `avatarImageURL`, `inaraURL`, `otherNamesFound[]` (up to 20). Generic key allowed. With a personal key and no searchName, returns the key owner's profile.
- `getCommunityGoalsRecent` with `eventData: []`. Returns an array of goals: `communitygoalName`, `starsystemName`, `stationName`, `goalExpiry`, `tierReached`, `tierMax`, `contributorsNum`, `contributionsTotal`, `isCompleted`, `lastUpdate`, `goalObjectiveText`, `goalRewardText`, `goalDescriptionText`, `inaraURL`; third-party clients also read `communitygoalGameID`. Generic key allowed.

Write events (48): addCommanderFriend, delCommanderFriend, addCommanderPermit, setCommanderCredits, setCommanderGameStatistics, setCommanderRankEngineer, setCommanderRankPilot, setCommanderRankPower, setCommanderReputationMajorFaction, setCommanderReputationMinorFaction, addCommanderInventoryItem, delCommanderInventoryItem, resetCommanderInventory, setCommanderInventory, setCommanderInventoryItem, addCommanderInventoryCargoItem, addCommanderInventoryMaterialsItem, delCommanderInventoryCargoItem, delCommanderInventoryMaterialsItem, setCommanderInventoryCargo, setCommanderInventoryCargoItem, setCommanderInventoryMaterials, setCommanderInventoryMaterialsItem, setCommanderStorageModules, addCommanderShip, delCommanderShip, setCommanderShip, setCommanderShipLoadout, setCommanderShipTransfer, delCommanderSuitLoadout, setCommanderSuitLoadout, updateCommanderSuitLoadout, addCommanderTravelCarrierJump, addCommanderTravelDock, addCommanderTravelFSDJump, addCommanderTravelLand, setCommanderTravelLocation, addCommanderMission, setCommanderMissionAbandoned, setCommanderMissionCompleted, setCommanderMissionFailed, addCommanderCombatDeath, addCommanderCombatInterdicted, addCommanderCombatInterdiction, addCommanderCombatInterdictionEscape, addCommanderCombatKill, setCommanderCommunityGoalProgress, setCommunityGoal.

Useful write-side return values: ship events return `shipInaraID` and `shipInaraURL` (`https://inara.cz/cmdr-fleet/{user}/{ship}/`); travel events return `starsystemInaraID`, `starsystemInaraURL` (`/galaxy-starsystem/{id}/`), `stationInaraID`, `stationInaraURL` (`/galaxy-station/{id}/`), `marketInaraURL` (`/market/{system}/{station}/`). These are the old root-level URL scheme, which still appears in the docs.

No event returns market, system, station, faction, powerplay or squadron data.

## App registration steps (dev guide 2026-03-08)

1. Build and test against your own additional Inara account; never send game beta data, never send Legacy (Horizons 3.8) data.
2. Send Artie (Inara admin, profile `/elite/cmdr/1/`) a message with: the exact `appName` the requests will carry; what the application does; a short description for the public application list; the homepage or download URL.
3. Wait for the app name to be white-listed. Third-party notes report days to a week (unverified). Until then requests are refused; ed-ring-colony notes quote the response text "This application has no access allowed." (wording unverified).
4. Newly accepted apps default to `isBeingDeveloped: true` on the server side; set it explicitly anyway.
5. Users generate a personal API key in their Inara settings and paste it into the app. The generic (application) key for the two read events is issued by Artie; the process is not documented.
6. Approved apps are listed at `/elite/inara-api/` (EDMC 5.6.0+, EDDI 4.0.2-b2+, EDDiscovery 16.0+, EDDLite 2.5.0+ in the 2026-09 snapshot).

## Inara API rules

- Rate: "please ensure your apps are doing TWO requests per minute AT MAXIMUM ... For bots and other similar non-demanding apps are requests rates set same as before. If do you need another requests rate limit, please send me a PM." (Artie, forum thread `/elite/board-thread/7049/`, archived 2022-08-30.) Docs and dev guide give no number; dev guide: "excessive amount of requests in a short time may lead to the API key invalidation". Client practice: EDMC one POST per 35 s per key; EDDI one batch per 5 min with 60 min backoff after a throttle response; EDLD 30 s. Lockout after "Too much requests" is about one hour per EDMC changelog and EDLD comments (duration unverified). Whether the 2022 figure is still current is unverified.
- Scope: "It does not include markets, minor faction influences, star systems, stations, or similar outputs!" The API is "not to provide a general 'data relay' for all Elite stuff" (dev guide).
- Do: send Live data only; batch events (session start/end, Docked, FSDJump); cache on your side; send correct, current data; keep up with journal changes.
- Do not: send Legacy or beta data; send events one by one; resend unchanged data (applies to reads too); misuse the API "against its spirit and intention or against the fair use (like mass data scraping of commanders information, attempts to 'spy' on others, etc.)". Apps or keys with constantly high error rates can be disallowed.
- Timestamps must be real and no older than 30 days.
- Link-back formats (URL encoded): `/elite/starsystem/?search={name or systemAddress}`, `/elite/station/?search={station} [{system}]`, `/elite/station/?search={carrierCallsign}`, `/elite/minorfaction/?search={name}`.
- Website scraping or mirroring policy: not covered by the dev guide; the policies page was not read. The live site serves a bot check to automated fetches, so page scraping is actively blocked in practice.

## Unconfirmed items

- Any live inara.cz behaviour on 2026-12-17 (all evidence is archival).
- Settings page path (`/elite/cmdr-settings-api/` from third-party docs; EDMC links `https://inara.cz/settings-api`).
- Current numeric rate limit (2022 forum figure) and exact lockout duration.
- Generic application key issuing process.
- Galnet per-article permalink on Inara.
- SLEF export button location on the fleet ship page (documented, not seen in archive).
- Content of `/elite/powerplay-history/`, `/elite/playerfactions/`, squadron member-only pages, `/elite/squadron-join/`.
- "My faction" user feature and Discord integration (none found).
- Server status widget (none found).
- Engineer search via economy filter `pa5[]=17`.

## URLs read

Live inara.cz, all HTTP 503: `https://inara.cz/`, `https://inara.cz/inara-api-docs/`, `https://inara.cz/elite/inara-api-docs/` (WebFetch; curl with browser user agent; built-in browser showed the bot check page). The archived copy of `/` from 2026 is itself a 503 page.

Archived inara.cz pages loaded (snapshot date):

- `/elite/inara-api-docs/` 2025-05-23 (2026-03-08 and 2025-11-15 snapshots returned 403 from the archive); `/elite/inara-api-devguide/` 2026-03-08; `/elite/inara-api/` 2026-09-16; `/elite/inara-impexp-slef/` 2026-03-08
- `/elite/` 2026; `/elite/news/` 2026-12-09; `/elite/galaxy/` 2026-12-09
- `/elite/nearest/` 2026-12-11; `/elite/nearest-stations/` 2025-11-11; `/elite/nearest-outfitting/` 2026-12-01; `/elite/nearest-minorfactions/`, `/elite/nearest-starsystems/`, `/elite/nearest-misc/`, `/elite/nearest-signals/`, `/elite/nearest-bodies/` 2026-12-08
- `/elite/market-traderoutes/` 2026-12-15; `/elite/commodities/` 2026-12-08; `/elite/commodity/1/` 2025-04-01; `/elite/commodity/99/` 2025-02-04; `/elite/commodities-rare/` 2026-11-29; `/elite/market-materials/` 2026-12-08
- `/elite/minorfactions/` 2026-08-24; `/elite/minorfaction/9931/` 2025-01-18; `/elite/minorfaction-assets/9846/` 2025-05-25; `/elite/reports-factions/` 2026-11-15
- `/elite/starsystems/` 2026-10-30; `/elite/starsystem/?prm1=9338` 2026-05-14; `/elite/starsystem-bodies/9904/` 2024-12-24; `/elite/starsystem-powerplay/?param1=488060` 2025-04-16
- `/elite/stations/` 2026-11-15; `/elite/station/9988/` 2024-03-10; `/elite/station-outfitting/9988/` 2024-03-10; `/elite/station-market/?search=...` 2026-06-20; `/elite/station-trader/953029/` 2026-03-31
- `/elite/powerplay/` 2026-11-01; `/elite/powerplay-priorities/` 2026-03-25; `/elite/powers/` 2026-07-20; `/elite/power/1/` 2025-04-09; `/elite/power-history/9/` 2026-02-19
- `/elite/squadrons/` 2026-10-30; `/elite/squadrons-search/` 2026-09-04; `/elite/squadron/5/` 2023-03-20
- `/elite/engineers/` 2026-10-24; `/elite/engineer/1` 2026-09-29; `/elite/engineer/9/` 2026-10-31; `/elite/blueprints/` 2026-10-25; `/elite/blueprint/99/` 2025-04-16; `/elite/components/` 2026-12-08; `/elite/componentitem/10482/` 2025-01-08; `/elite/techbroker/` 2026-12-02; `/elite/synthesis/` 2026-09-16; `/elite/experimentaleffects/` 2026-10-23; `/elite/outfitting/` 2026-12-10; `/elite/ships/` 2026-11-30; `/elite/ship/85/` 2026-06-05
- `/elite/communitygoals/` 2026-11-21; `/elite/galnet/` 2026-09-25; `/elite/thargoidwar/` 2026-10-23; `/elite/thargoidwar-conflicts/` 2026-09-08; `/elite/rankings/` 2026-10-25; `/elite/bulletinboard/` 2026-11-15
- `/elite/cmdr/1/` 2025-09-18; `/elite/cmdr-flightlog/91776/` 2026-02-28; `/elite/cmdr-inventory/94157/` 2024-11-27; `/elite/cmdr-gamestats/521742/` 2026-03-25; `/elite/cmdr-missionlog/87945/` 2026-04-08; `/elite/cmdr-craftinglist/94157/` 2024-12-11; `/elite/cmdr-fleetcarrier/94157/184604/` 2024-11-12; `/elite/cmdr-fleet/99060/` 2026-04-18; `/elite/cmdr-fleet-ship/99621/384062/` 2025-03-10
- `/elite/board-thread/7049/` 2022-08-30
- Wayback CDX index queries for `inara.cz/elite/*` (path enumeration)
- No archived snapshot: `/elite/cmdr-settings-api/`, `/settings-api`, `/elite/powerplay-history/`, squadron pages newer than 2023, Galnet article permalink, friends page

GitHub sources loaded: EDCD/EDMarketConnector `plugins/inara.py`, `ChangeLog.md`; EDCD/EDDI `EddiInaraService/InaraService.cs`, `InaraResponder/InaraResponder.cs`; aussig/BGS-Tally `bgstally/targetmanager.py`, `bgstally/requestmanager.py`; corenting/ED-API `app/services/community_goals.py`, `app/services/galnet.py`; uruskan/EliteNexus `docs/research/inara.md`; pilotso11/ed-mcp `docs/research/inara.md`, `src/inara/client.ts`; NooboGreenD/ed-ring-colony `INARA-WHITELIST.md`; indevlin/EDLD `components/inara.py`. 404: EDDI `InaraEventFactory.cs`, BGS-Tally `bgstally/inara.py`, lekeno/edr `edr/edrinara.py` (EDR tree has no Inara file), irongut/EDlib docfx page.

Snippet only (WebSearch): `inara.cz/elite/board-thread/7049` pages (later read from archive), `inara.cz/elite/market-traderoutes-search/`, old-scheme `inara.cz/galaxy-nearest/25/` and `inara.cz/nearest-stations/?ps1=Sol...`, `inara.cz/elite/commodities-rare/`, `inara.cz/elite/minorfaction/76539/`, `inara.cz/elite/station/{id}` examples.
