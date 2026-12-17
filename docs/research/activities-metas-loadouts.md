# Elite Dangerous activities, metas and loadouts (game 4.5.0.2, December 2026)

Research notes for the OpenEliteDangerous "what do you want to do tonight?" advisor. Read date for every source: 2026-12-17 unless a line says otherwise. Prices are in credits (Cr) as listed by the cited pages on that date. Module and ship names are kept as the game spells them (British spelling such as "Armour", "Neutraliser"); the prose is US English.

## 0. Scope, method and conventions

### 0.1 How this was gathered

- Web search plus page fetches. reddit.com was not used. inara.cz answered 503 to the fetcher and showed a bot-verification gate in the browser, which was not clicked; nothing below comes from Inara content, only from pages that name Inara as a tool. canonn.science timed out; Canonn's exobiology values arrived through ED-DSN, which republishes Canonn's list with permission. spansh.co.uk pages are script-only and could not be read; Spansh is referenced as a tool, not as a data source.
- elitedangerous.com and elite-dangerous.fandom.com refused the plain fetcher (403 and 402) but loaded in the browser pane; the official update notes and the wiki tables were read there in full.
- Every number carries its source at the end of its section. Numbers that could only be found in search-result snippets or in single player posts are marked "unverified" or "player figure".
- Four parallel research passes fed this document (mining and trade, exploration and exobiology, combat and Thargoids, Powerplay and on-foot). Their findings were merged and cross-checked against the official 4.5 notes.

### 0.2 Tier definitions used in every ship table

| tier | meaning |
|---|---|
| budget | cheapest hull that does the job without constant frustration, A-rated only where it matters |
| mid | the common "second ship" for the role, 20 to 90 million Cr fitted |
| meta | what experienced players fly for the role in 2026, cost not a concern |
| comfort | the owner's "bougie" tier: Supercruise Assist, Advanced Docking Computer, the largest fuel scoop the hull takes, a Frame Shift Drive (SCO), a real shield generator, usually a heat sink and an AFMU, no stress; may trade some role capacity for calm |

"hull_cost" is the shipyard price with stock modules. "typical_build" is a fitted estimate built from the module prices in the EDCD coriolis-data files and the fandom module pages; it is an estimate, rounded, and marked as such. Engineering is not costed (it is paid in materials).

### 0.3 Game state on 2026-12-17

Version 4.5.0.2 (17 December 2026). The 4.x line in 2025 and 2026, from the official update notes list:

| version | date | name or content |
|---|---|---|
| 4.1 | 26 Feb 2025 | Trailblazers: System Colonisation (date from the ARX pricing news of 1 Jul 2025 which calls Trailblazers "the start of the year"; exact day unverified here) |
| 4.2.0.0 | Aug 2025 | Vanguards: squadron rework, Squadron Carrier |
| 4.3.3.0 | 28 Apr 2026 | Lynx Highliner update (ship released for credits on day one as compensation for the Operations delay) |
| 4.4.0.0 | 30 Jun 2026 | Operations: co-op scenario missions, Merc Coins and Merc Gear, Nomad SLV |
| 4.4.1.0 and 4.4.1.1 | 2 and 3 Sep 2026 | patches |
| 4.4.2.0 | 20 Oct 2026 | Anaconda Mk II update: ship, "Found Adrift" Operation, rebalance of Mandalay, Caspian, Asp Scout, Sidewinder, Eagle, Viper Mk IV, Type-6, Type-7, Imperial Clipper, Federal Dropship |
| 4.4.2.1 | 23 Oct 2026 | patch |
| 4.5.0.0 | 9 Dec 2026 | Law & Disorder: crime and punishment rework, Copperhead |
| 4.5.0.1 | 15 Dec 2026 | Power pledge cooldown (3 days first, then 1 week), block from death screen |
| 4.5.0.2 | 17 Dec 2026 | fixes; illegal commodity sale prices raised in higher security markets |

Ships released 2025 to 2026 and their credit availability (fandom ship pages, official notes):

| ship | manufacturer | ARX early access | credits from |
|---|---|---|---|
| Corsair | Gutamaya | Apr 2025 | yes (in shipyard table at 79,304,750 Cr; date unverified) |
| Panther Clipper Mk II | Zorgon Peterson | 22 Jul 2025 | 30 Oct 2025 |
| Type-11 Prospector | Lakon Spaceways | 29 Sep 2025 | 22 Jan 2026 |
| Caspian Explorer | Zorgon Peterson | 2 Dec 2025 | 23 Mar 2026 |
| Kestrel Mk II | Core Dynamics | 24 Feb 2026 | 25 Jun 2026 |
| Lynx Highliner | Zorgon Peterson | none (0 ARX pre-built) | 28 Apr 2026 |
| Nomad (ship-launched vessel) | Faulcon DeLacy | 30 Jun 2026 | 5 Nov 2026 |
| Anaconda Mk II | Faulcon DeLacy | 20 Oct 2026 | not yet (wiki lists a 384,958,850 Cr price for when it arrives) |
| Copperhead | Faulcon DeLacy | 9 Dec 2026 | not yet (wiki lists 73,249,729 Cr) |

ARX early-access pricing since 22 July 2025 (official news, 1 Jul 2025): small and medium ships 16,520 ARX standard and 33,000 ARX Stellar; large ships 19,020 ARX standard and 38,000 ARX Stellar. Galactic bundles observed at 60,000 ARX (medium) and 69,000 ARX (large). New ships "continue to launch in ARX Early Access before arriving for in-game credits at a later date"; the observed gap in 2025 to 2026 was 3 to 4 months.

### 0.4 Law & Disorder (4.5.0.0) in one page, because it touches most activities

Read from the official notes at https://www.elitedangerous.com/news/updates/4-5-0-0 (browser, 2026-12-17).

- Crime Tiers 0 to 5: Tier 0 Clean; Tier 1 fines (pay on the spot when scanned); Tier 2 Low (must pay bounty and fines immediately when scanned, running adds a "fleeing authority" crime); Tier 3 Medium (surrender and prison, or be attacked); Tier 4 High (immediate combat); Tier 5 Extreme (combat plus reinforcements).
- Unconfirmed Bounties (UCB): a ship crime creates a UCB and a mayday to system security. Leave the scene without being scanned by an authority vessel and the UCB clears. An authority scan confirms it; confirmed crimes add Notoriety to the ship. Other ships may legally attack a UCB holder without scanning. UCBs confirm automatically on destruction, in a No Fire Zone, and for crimes against police.
- Notoriety now belongs to the ship, not the Commander. It rises with bounty value, raises scan probability, and is removed only by paying a Record Cleaner (or slowly with a squadron "Crime Decay" perk). Hot modules no longer exist; ships and modules can be sold or transferred.
- Interstellar Factors are removed. Fines and Tier 1 to 2 bounties: Administrative Contact (any station or carrier, any faction). Tier 3: surrender to authority or at a contact and go to prison. Tier 4 and 5: Record Cleaner in a Medium or High Criminal system (security level -2 or -3). Paying a higher tier pays all lower ones. You pay unmodified bounty value when paying voluntarily; if killed you pay full value.
- Prison: surrendering sends you to a prison ship with your active ship and no rebuy. Being killed by security or bounty hunters sends you to prison with a rebuy to pay; a loan of up to 10,000,000 Cr is offered if needed. No impound fee.
- Anonymous Access is removed; stations identify you before deciding. Criminals who avoid detection may still dock.
- Kill Warrant Scanner removed and refunded. Bounties redeem at any Administrative Contact, no bonus for the issuing system. All bounty vouchers are awarded on destruction whether or not the target was scanned. Ships passively scan each other within a radius for name, ID, faction, Power, UCBs and notoriety; a full target scan adds pilot name and legal status.
- Anarchy systems are now Criminal systems (Criminal Government). Security scale: High, Medium, Low, Un-policed, Low Criminal, Medium Criminal, High Criminal. Enforcers replace police in criminal systems; they demand illegal cargo and may pirate valuable cargo unless you are reputable with them.
- Piracy: "Demand Cargo" option (low, medium, high) on NPC targets; a manifest scan first yields better goods. Black markets exist in lawful systems depending on security level and criminal faction presence (table in the notes). Criminal Markets sell illegal commodities for smuggling into lawful black markets.
- New modules: Scanner Scrambler (utility, lengthens scans against you), FSD Destabiliser Mine Launcher (S/M/L hardpoint, area mass lock), Rapid Plasma Accelerator (large hardpoint, Merc Gear), Super Low Emissions Powerplant (core, Merc Gear). Copperhead-only: Manifest Scan Neutraliser (utility, cargo appears empty to a completed manifest scan) and Emissions Sink Stabiliser (optional internal, silent running keeps shields at reduced strength).
- PvP crime is a Pilots' Federation Bounty handled by Pilots' Federation ATR; the old ATR is renamed Omnipol. Not relevant in Solo.
- Cockpit now shows Crime Tier per Power, Pilots' Federation and Faction, ship notoriety, and whether illegal cargo or passengers are aboard. Galaxy map filters: Wanted level, Criminal systems, Criminal Commodities Market, Record Cleaner.
- Accidental crime softened: landing pad loitering relaxed, friendly fire and minor collisions rebalanced, more warnings. Legal Massacre and Assassination missions suppress crimes.
- 4.5.0.1 added a Power pledge change cooldown (3 days, then 1 week). 4.5.0.2 raised the sale price of illegal commodities in higher security markets.

Journal and Status.json have not yet been documented for these changes in any page read here; the fields that exist today are listed in section A.
### 0.5 Quick reference: picks per activity

| activity | meta_pick | comfort_pick | relaxed_fit | progress_fit |
|---|---|---|---|---|
| laser mining (platinum) | Type-11 Prospector (medium pad); Anaconda Mk II with two Mk II Volley Repeaters once it sells for credits | Type-11 Prospector or Python with Supercruise Assist and docking computer | high | high |
| core mining | Python Mk II or Krait Mk II | Python Mk II | medium | low in 2026 |
| subsurface mining | same hull as laser mining | same | medium | low (top-up only) |
| exploration | Mandalay; Caspian Explorer for neutron jumping (large pad only) | Mandalay | high | medium (Explorer rank) |
| exobiology | Mandalay; Caspian Explorer with a Nomad for rough terrain | Mandalay or Dolphin | high | high (best Cr/h outside hauling) |
| bounty hunting | Python Mk II or Corsair (medium); Federal Corvette (large, Rear Admiral) | Python Mk II or Corsair, shields, Supercruise Assist | high at Low and High RES | medium |
| conflict zones, ship | as bounty hunting | as bounty hunting | medium (Low intensity) | medium |
| conflict zones, on foot | Dominator G3 or better, Executioner plus Aphelion or AR-50 | Frontline Solutions dropship (free respawns) | medium | high at High intensity |
| AX combat | shieldless Alliance Chieftain with 4 Gauss (AXI standard); Corsair | shielded Corsair or Krait Mk II with Enhanced AX multi-cannons, Scouts only | low | high, skill gated |
| trading | Panther Clipper Mk II (1,238 t) | Type-8 (medium pad, SCO) or Type-9 | high | high with colonization demand |
| colonization hauling | Panther Clipper Mk II | Panther Clipper Mk II or Type-9 with Advanced Docking Computer | high | very high |
| smuggling | Copperhead (ARX only until 2027) | Krait Mk II with two heat sinks; Copperhead | medium | low Cr/h |
| passenger missions | Beluga Liner (capacity), Python (Robigo, medium pad) | Dolphin or Orca | high | low in 2026 |
| Powerplay 2.0 | Type-8 or Panther for rares and commodities; Python Mk II for Power CZs | Type-8 | medium | high (modules at rank 34 and up) |
| mission running | Corsair or Python Mk II for massacre stacks; Type-10 for AFK turrets; Mandalay for couriers | Corsair | high (couriers) | high (stacks) |
| piracy (NPC) | Copperhead; Krait Mk II | Krait Mk II | low | low Cr/h |
| on-foot Odyssey | Mandalay as taxi; Maverick for theft, Dominator for fights | Mandalay with planetary approach suite and SRV bay | medium | medium |
| fleet carrier ownership | not a ship; 5 billion Cr base | park it near a Refinery market with a tritium buy order | low (weekly bill) | enabler for everything |
| community goals | Panther Clipper Mk II or Type-9 for hauling CGs | Type-8 | high (one tonne locks the bottom band) | high |
| Thargoid content 2026 | see AX combat; war is over, NHSS hunting only | see AX comfort | low | medium |
| relaxed jump-and-listen | Mandalay | Mandalay or DBX | very high | incidental |

## 1. Activities

### 1.1 Laser mining (platinum, osmium, painite, gold)

**What it is.** Fly into a metallic ring hotspot, prospect asteroids, cut fragments with mining lasers, let collector limpets scoop them, refine to cargo and sell at a high-demand station. The steadiest income loop in the game in 2026.

**Who it suits.** Relaxed solo players (no timers, no combat once the shield is up) and progress players (funds a Type-9, Cutter or Panther in a few sessions).

**Prerequisites.** None. No ranks, permits or Odyssey. Engineering optional (Charge Enhanced power distributor is the one that helps).

**State of mining in 2026 (mining research pass, pages read 2026-12-17).**
- Platinum: no live 2026 price could be fetched (Inara gated). Data points: 250,000 to 280,000 Cr/t near GCRV 1568 (Steam, May 2025); "the current meta" at about 250,000 at Power-controlled stations (Steam, Jan 2025); 260,000 to 285,000 at carrier-fed stations, 280,000 at Bacon City in Carnoeck (Oct 2024); an r/EliteMiners wiki snippet (revised 2026-04-02) says top laser minerals sell near 300,000, snippet only. Galactic averages (fandom, lower bound): Platinum 58,263; Painite 53,016; Osmium 45,198; Gold 47,610; Low Temperature Diamonds 106,353; Void Opals 135,284. App assumption: platinum 230,000 to 300,000 at good stations; show live data from a tool, never a constant.
- Painite: no 2025 or 2026 page recommends it over platinum. Fallback when platinum demand near you is saturated.
- Laser versus core: laser platinum is the consistent recommendation in every 2025 to 2026 page read (Steam Jan 2025, May 2025, Jan 2026; boostroom Sep 2026; newp.io Oct 2026). Core yields 15 to 25 t per cracked asteroid at Void Opal or LTD prices but the hunt time per core makes the hourly rate lower for most players.
- September 2026 rebalance (4.4.1.0, 2 Sep 2026): Rhino SRV surface mining (Planetary Mining Deposit Scanner, Refinery, Mining Rig Deployment, DSS finds Planetary Mining Locations; new surface-only commodities Bastnäsite, Deuterium, Diamond, Helium, Helium-3, Iridium, Magnesite, Olivine, Periclase dunite, Quartz pyroxenite, Ruby, Sapphire, Thortveitite) plus adjustments to mining time, yield, density, recharge rate and commodity percentage per unit (massivelyop, 3 Sep 2026). Exact multipliers unpublished.
- Mining Volley Repeater (Type-11 Prospector, Anaconda Mk II): about 46 fragments a minute versus 25.1 for a medium mining laser, plus a bonus 10 t of Deposit Fragments per asteroid split by the rock's mineral percentages (fandom). Mixing it with mining lasers removes the bonus. The Anaconda Mk II fits two.

**Ships by tier.**

| tier | ship | hull_cost | cargo_t | key_modules | key_engineering | typical_build |
|---|---|---|---|---|---|---|
| budget | Cobra Mk III | 379,718 | about 40 | 2 mining lasers 2D (22,576 each), 1 collector, 1 prospector, 2A refinery | none | 1 to 2 million (estimate) |
| budget | Type-6 | 1,045,945 | about 114 plus the class 6 slot added in 4.4.2.0 | 2 lasers, 3A collector, 1A prospector, 3A refinery | none | 3 to 5 million (estimate) |
| mid | Krait Mk II | 45,814,205 | about 230 | 3 medium 2D lasers, 2 to 3 collector controllers, 4A refinery, PWA | power distributor Charge Enhanced | 65 to 80 million (estimate) |
| mid | Python | 56,978,179 | about 294 | the classic medium-pad miner | distributor Charge Enhanced | 80 to 90 million (estimate) |
| meta (medium pad) | Type-11 Prospector | 67,861,850 | 288 max | 4 mining-only hardpoints (1L 2M 1S) plus 3S 1M, 12 internals, class 7 distributor, Mining Volley Repeater, reserved slot for the Mk II Mining Multi-Limpet Controller | none required | 95 to 110 million (estimate) |
| meta (large) | Anaconda Mk II | 384,958,850 listed, ARX only on 2026-12-17 | 750 max | two Mk II Mining Volley Repeaters | none required | not estimable yet |
| comfort | Type-11 Prospector or Python | as above | | Supercruise Assist (9,121), Advanced Docking Computer (13,509), class 5 or 6 shield, SCO drive; Type-11 and Python Mk II are SCO-optimised | distributor Charge Enhanced | as above plus about 25,000 |

Avoid the Type-9 for laser mining (fandom Miner page ranks it the worst laser miner because of the weak distributor).

**Key module rules.** Collector controllers: class 1 = 1 active limpet, class 3 = 2, class 5 = 3, class 7 = 4. Prospector rating sets the fragment multiplier (A 3.5x, B 3.0x, C 2.5x, D 2.0x, E 1.5x); class does not change yield. Only one refinery per ship (2A has 6 bins, 3A has 8). Pulse Wave Analyser A has 24 km range. Distributor rule from the 2021 community guide: 4A supports 2 lasers, 6A supports 3, 8A supports 4; about 4 collectors per laser. The pre-engineered Modified Mining Laser (Long Range, lower distributor draw) is sold by the Human Technology Broker at The House Ascendant in 21 Eridani for 20 Arsenic, 24 Rhenium, 28 Phosphorus, 16 Osmium (fandom). Module prices (fandom tables): Refinery 2A 1,020,600, 3A 2,143,260, 4A 4,500,846; Collector controller 3A 86,400, 5A 777,600, 7A 6,998,400; Prospector controller 1A 9,600, 3A 86,400, 5A 777,600; PWA 0A 1,097,100, 0D 40,630; Mining Volley Repeater 3C 149,905.

**What to bring.** Limpets at 101 Cr each: 1 prospector per asteroid plus 2 to 4 collectors per laser, so 60 to 120 limpets for a medium ship; 200 to 300 t cargo; no SRV; heat sinks only if you SCO a lot.

**Where to go and which tool answers it.**

| question | answer or tool |
|---|---|
| ring type | Metallic rings only for laser platinum (not Metal Rich); Steam May 2025 stresses the difference |
| reserve level | multipliers (fandom guide): Depleted 25%, Low 50%, Common 70%, Major 85%, Pristine 100% |
| hotspot value | chance a prospected rock holds the target mineral (2021 guide): about 10% outside, 26% single, 52% double, 96% triple hotspot; a Hazardous RES inside the ring adds about 5% more fragments but spawns pirates |
| nearest good hotspot | edtools.cc/miner (hotspots by distance, price, demand; version 1.5 dated 2025-10-11); edtools List tool presets Double Platinum, Platinum High Yield, Platinum+RES; edtools Hotspots tool (pristine rings, minimum hotspot count) |
| where to sell | Inara Commodities (gated this session), edtools multi-mineral prices, Spansh Bodies and Stations search |
| named spots in fetched threads | GCRV 1568 AB 1 (Steam, May 2025), Omicron Capricorni B B 1 double platinum (Steam, Oct 2022); verify with a tool first |

**Tips.**
1. Drop into the ring between two overlapping platinum hotspots, not at the center of one.
2. Fire the PWA, look for bright rocks, prospect only promising ones; chip one fragment first to test before spending limpets.
3. Mine every asteroid at 20% platinum or better; expert runs chain pre-mapped rocks above 60% in a Haz RES (586 t in under 30 minutes, forum Dec 2022).
4. Buy the biggest refinery you can; there is only one.
5. Keep collectors untargeted (60 m/s, autonomous) while lasering; target a canister only for single pickups (200 m/s).
6. Sell no more than about 25% of a station's demand per visit.
7. Rocks refresh about 2 hours after you leave the instance; cores refresh with the Thursday tick.
8. With a carrier, park at the ring and sell in bulk later.
9. Fit a shield; pirates in Haz RES interdict any ship carrying cargo.
10. Comfort build: Supercruise Assist plus docking computer removes the two stressful legs of every trip.

**Dangers and what to do.** NPC pirates in Haz RES and on the sell run (they hail, then interdict any ship with cargo, scaled to your ship; under Law & Disorder they use Demand Cargo): shields, submit, boost, high-wake. Overheating under SCO in old hulls: short bursts, heat sink. Accidental stolen cargo from pirate wrecks: do not scoop unknown canisters. Mail slot bumps at busy stations (fines softened in 4.5).

**Credits per hour (2025 to 2026 reports, unverified).** Casual medium ship 40 to 80 million/h (Steam May 2025: a Type-7 fills about 310 t in 1.5 h at 250,000 to 280,000). Optimised Python or Type-11 about 100 million/h (claims). Expert mapped Haz RES run 164 million in under 30 minutes (forum Dec 2022). boostroom (Sep 2026) gives no guaranteed figure. ricardosgaming (2026) says 100 to 400 million/h; its own title says 200 to 500; treat as marketing.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Miner ; https://elite-dangerous.fandom.com/wiki/Hotspot ; https://elite-dangerous.fandom.com/wiki/Pulse_Wave_Analyser ; https://elite-dangerous.fandom.com/wiki/Mining_Laser ; https://elite-dangerous.fandom.com/wiki/Mining_Volley_Repeater ; https://elite-dangerous.fandom.com/wiki/Refinery ; https://elite-dangerous.fandom.com/wiki/Collector_Limpet_Controller ; https://elite-dangerous.fandom.com/wiki/Prospector_Limpet_Controller ; https://elite-dangerous.fandom.com/wiki/Type-11_Prospector ; https://elite-dangerous.fandom.com/wiki/Platinum ; https://www.newp.io/mining (4 Oct 2026) ; https://forums.frontier.co.uk/threads/586-tons-of-platinum-in-under-30-minutes-expert-mining-for-elite-dangerous-odyssey-2022-2023.612618/ ; https://massivelyop.com/2026/09/03/elite-dangerous-launches-mining-updates-surface-mining-and-the-rhino-mining-vehicle/ ; https://www.elitedangerous.com/news/updates/4-4-1-0 ; https://edtools.cc/miner ; Steam platinum threads Oct 2022, Jan 2025, May 2025, Jan 2026 (steamcommunity.com/app/359320/discussions, including id 690873479687373720) ; https://boostroom.com/blog/elite-dangerous-credits-guide-best-ways-to-make-money-fast (2 Sep 2026)

### 1.2 Core (deep core) mining

**What it is.** Find a motherlode asteroid with the Pulse Wave Analyser, place seismic charges on its fissures, detonate, then abrasion-blast and collect the exposed deposits. One rock yields 15 to 25 t of a high-value mineral (fandom Miner page).

**Who it suits.** Players who find laser mining dull; each rock is a small puzzle. Weak for pure credits per hour in 2026.

**Prerequisites.** None. No Odyssey, no engineering.

**Ships by tier.**

| tier | ship | hull_cost | key_modules | typical_build |
|---|---|---|---|---|
| budget | Asp Explorer | 6,661,153 | Seismic Charge Launcher, Abrasion Blaster, PWA, about 130 t | 10 to 15 million (estimate) |
| mid | Krait Phantom | 37,472,254 | fast, long jump | 55 to 65 million (estimate) |
| mid | Krait Mk II | 45,814,205 | five hardpoints: 2 SCL, 1 abrasion blaster, spares | 65 to 80 million (estimate) |
| meta | Python Mk II | 67,527,361 | SCO-optimised, medium pad | 90 to 100 million (estimate) |
| comfort | Python Mk II or Type-11 Prospector | as above | docking computer, Supercruise Assist; Type-11 mining hardpoints accept SCL and SSDM (4.2.2.0 fix) | as above |

**Key modules.** Seismic Charge Launcher 2B fixed 170,123 Cr (48 charges); Abrasion Blaster 1D 9,700 Cr; PWA; prospector and collector controllers; refinery; Detailed Surface Scanner (probe the ring to reveal hotspots and their mineral).

**Where to go.** Icy rings for Void Opals and Low Temperature Diamonds (LTD only from icy rings); Metal Rich rings for platinum and painite cores; also Alexandrite, Monazite, Musgravite, Benitoite, Serendibite, Rhodplumsite, Grandidierite (fandom Miner table). Hotspots are persistent and deplete temporarily when heavily mined. Tools: edtools List tool (Triple LTD), edtools Hotspots, Spansh Bodies.

**Procedure.** Prospect to confirm a core. Fissures are Low, Medium or High; match charge yield (tap for low, about 1 s for medium, 2 s hold for high). 120 s timer; retreat beyond 2 km. Aim for the optimal gauge band. After the split, abrasion-blast the surface deposits and collect.

**Tips.**
1. Bright opaque PWA glow means a core; dull translucent glow means surface deposits only.
2. Core rocks have recognisable shapes per ring type (fandom PWA gallery).
3. Cores do not respawn until the Thursday tick; popular hotspots are empty by the weekend.
4. Carry a mining laser too; rocks around a core often have 20% or more surface content.
5. LTD and Void Opal demand is "typically very low" (fandom); check several stations before filling the hold.
6. Do not pick up pirate loot in a Haz RES.

**Dangers.** Misplaced charges destroy the yield; staying inside 2 km at detonation; pirates.

**Credits per hour.** No fetched 2025 to 2026 figure. Per rock 15 to 25 t at galactic averages is 2 to 3 million, more at good markets (newp.io 2022 to 2023 reference 400,000 to 800,000 for opals). Consensus in fetched pages: laser platinum beats it.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Miner ; https://elite-dangerous.fandom.com/wiki/Seismic_Charge_Launcher ; https://elite-dangerous.fandom.com/wiki/Abrasion_Blaster ; https://elite-dangerous.fandom.com/wiki/Pulse_Wave_Analyser ; https://elite-dangerous.fandom.com/wiki/Void_Opals ; https://elite-dangerous.fandom.com/wiki/Low_Temperature_Diamonds ; https://www.newp.io/mining

### 1.3 Subsurface deposit mining

**What it is.** Fire a Sub-surface Displacement Missile into a deposit revealed by a prospector limpet, stop the drilling gauge in the highlighted band, collect the 2 to 6 t it releases (8 to 15 t for LTD deposits) (fandom SSDM page).

**Who it suits.** A timing minigame layered on a laser or core run.

**Prerequisites.** None.

**Ships.** Same hulls as laser mining; the SSDM is a class 1 or 2 hardpoint weapon (Class 1B 12,601 Cr, 32 rounds; Class 2B 381,750 Cr, 96 rounds). Type-11 mining hardpoints take it since 4.2.2.0.

**What to bring.** More prospector limpets than for laser mining; refinery and collectors as usual.

**Where to go.** Any ring matching the mineral; yields are higher inside hotspots; deposits showing 1 or 2 gauge bars release the most.

**Tips.** Stop the missile in the band (early or late wastes the deposit); combine with laser mining of the same rock; Class 1B is enough for opportunistic use; only bother inside hotspots.

**Dangers.** As for laser mining.

**Credits per hour.** No fetched 2025 to 2026 figure; treat as a 10 to 20% top-up on a laser run (estimate).

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Sub-surface_Displacement_Missile ; https://elite-dangerous.fandom.com/wiki/Miner
### 1.4 Exploration (long range)

**What it is.** Jump from system to system, honk the Discovery Scanner, resolve bodies with the Full Spectrum System scanner (FSS), map the valuable ones with the Detailed Surface Scanner (DSS), and sell the data at Universal Cartographics for credits and "First Discovered" and "First Mapped" tags. Range comes from a light hull, an engineered A-rated FSD and a fuel scoop; the neutron highway multiplies single jumps.

**Who it suits.** Relaxed solo players (no NPC threat outside the bubble, no timers). Progress players use it for Explorer rank (Elite at 320,000,000 Cr of sold data) and as the carrier activity for exobiology, which pays far more per hour.

**Prerequisites.** No rank or permit for the open galaxy (a few permit-locked regions exist). Horizons is enough for ship exploration; Odyssey is needed for First Footfall and exobiology. Engineering: FSD "Increased Range" grade 5 with the "Mass Manager" experimental is the one modification that matters; Felicity Farseer does it. A Guardian FSD Booster from a Technology Broker adds 4.0 to 10.5 ly flat.

**Payout structure** (fandom Explorer page, table "as of 3.3", from the forum "Exploration value formulae" thread). Honk alone pays about 500 Cr per body. The FSS scan sets the base value, the DSS multiplies it, an efficiency bonus applies when you use no more than the body's probe target, first-mapped adds 50 percent. Tags go to the first to sell, not the first to scan. Data cannot be sold within 20 ly of its source and is lost if the ship is destroyed.

| body | terraformable | fss_only | fss_first_discovered | fss_dss_efficient | all_firsts |
|---|---|---|---|---|---|
| Ammonia World | no | 143,463 | 373,004 | 597,762 | 1,724,965 |
| Earth-like World | no | 270,290 | 702,753 | 1,126,206 | 3,249,900 |
| Water World | no | 99,747 | 259,343 | 415,613 | 1,199,337 |
| Water World | yes | 268,616 | 698,400 | 1,119,231 | 3,229,773 |
| High Metal Content | no | 14,070 | 36,581 | 58,624 | 169,171 |
| High Metal Content | yes | 163,948 | 426,264 | 683,116 | 1,971,272 |
| Metal Rich | no | 31,632 | 82,244 | 131,802 | 380,341 |
| Rocky | yes | 129,504 | 336,711 | 539,601 | 1,557,130 |
| Rocky, Icy, Rocky Ice | no | 500 | 1,300 | 1,476 to 1,752 | 4,260 to 5,057 |
| Class II Gas Giant | no | 28,405 | 73,853 | 118,354 | 341,536 |
| Class I Gas Giant | no | 3,845 | 9,997 | 16,021 | 46,233 |
| other gas giants, water giants | no | 667 to 1,119 | 1,734 to 2,910 | 2,779 to 4,663 | 8,019 to 13,457 |

**Neutron highway and jet cone boost** (fandom FSD Supercharging page). Fly through the jet of a neutron star or white dwarf in supercruise with a fuel scoop fitted: the FSD takes a small amount of damage and the next jump is boosted, +50 percent (1.5x) at a white dwarf, +300 percent (4x) at a neutron star. The charge persists until used; FSD injection synthesis only overrides it if its percentage is higher. Dropping out of supercruise inside a jet is "almost always lethal". White dwarf exclusion zones are much larger and the cones shorter, so white dwarfs are not recommended. The Caspian Explorer's Class 8 "Mk II Supercharge Optimised" SCO drive raises the bonuses to +500 percent (neutron) and +200 percent (white dwarf) and the wiki says it takes no extra damage from supercharging. The commonly quoted "1 percent FSD damage per boost" appeared only in snippets: unverified. Plan routes with the Spansh neutron router or the edtoolsweb neutron router (fastest, safest, balanced modes; it warns to carry repair materials).

**Fuel scooping.** Only main-sequence O, B, A, F, G, K and M stars are scoopable, mnemonic "KGB FOAM" (fandom Explorer page). Scoop rate depends on the scoop module only, not on the star class; hotter classes heat you faster. Rates (EDCD coriolis-data fuel_scoop.json, kg/s, price Cr): 4A 342 (2,862,364), 5A 577 (9,073,694), 6A 878 (28,763,610), 7A 1,245 (91,180,644), 8A 1,680 (289,042,641); C-rated: 4C 245, 5C 412, 6C 627, 7C 890; 6E 376 for 107,864 Cr. Full table in section B.

**Fuel Rats** (fuelrats.com, "I need fuel"; knowledge base updated 2026-04-14). If you see an "OXYGEN DEPLETED IN" timer, quit to the main menu immediately; request fuel through qms.fuelrats.com or Kiwi IRC; the service is free. Do not sit under NPC attack, log out if the rats have not arrived; a 2026 note warns that respawning loses unsold exobiology data, so a "taxi ride" to a carrier to sell first is preferred.

**Ships by tier.**

| tier | ship | hull_cost | stock_unladen_jump_ly | key_modules | key_engineering | typical_build |
|---|---|---|---|---|---|---|
| budget | Diamondback Explorer | 1,894,760 | 17.03 (41.6 with A modules, about 70 engineered) | 5A FSD (SCO) 6,124,743; 4A scoop 2,862,364; DSS 250,000; 2G SRV bay 21,600; 1A AFMU 810,000; small shield | FSD G5 range + Mass Manager; lightweight utilities | 12 to 15 million (estimate) |
| budget | Hauler or Dolphin | 52,720 or 1,337,330 | 11.6 or 11.4 | Dolphin takes a class 5 scoop and class 4 Guardian booster | FSD range | under 10 million (estimate) |
| mid | Asp Explorer | 6,661,153 | 14.10 (about 65 engineered) | 5A FSD (SCO), 6A scoop or 6C 1,797,726, DSS, SRV bay, AFMU, class 5 Guardian booster 6,483,101 | FSD range; low emissions or overcharged power plant for scooping heat | 20 to 50 million depending on scoop rating (estimate) |
| mid | Krait Phantom | 37,472,254 | 9.78 | class 6 scoop, better internals than the Asp | FSD range, lightweight | 60 to 90 million (estimate) |
| meta | Mandalay | 17,639,220 | 22.26 (official 4.4.2.0 note: "about 95 ly" fully engineered with moderate downsizing) | 5A FSD (SCO), 6A scoop, class 5 Guardian booster, DSS, 2G SRV bay, AFMU, shield | FSD range + Mass Manager; everything else lightweight | 60 to 70 million (estimate) |
| meta (neutron, large pad only) | Caspian Explorer | 194,861,290 | 21.83 (official note: "about 90 ly" engineered; 544 to 556 ly single neutron jumps) | 8A Mk II SCO FSD 82,042,060; 7A scoop 91,180,644; Mk II Vessel Bay for a Nomad; Mk II Ablative bulkheads (75 degree entries, 3,500 m/s glide) | FSD range; Gravity Optimised Thrusters are a core module, no engineering needed | 350 million and up (estimate) |
| comfort | Mandalay (or Krait Phantom for a bigger scoop slot) | 17,639,220 | as above | Supercruise Assist 9,121; Advanced Docking Computer 13,509; 6A scoop; shield; SCO drive; heat sink; AFMU | FSD range; reinforced shield | meta build plus about 25,000 |
| legacy large | Anaconda | 146,969,451 | 9.66 (about 80 engineered) | class 7 scoop, 14 internals; cannot use outposts | FSD range | 250 million and up (estimate) |

**What to bring.** DSS, fuel scoop, one AFMU (keep it powered down until needed), one heat sink launcher on a fire group, SRV bay with a Scarab for materials and synthesis, shield generator for landings, Guardian FSD Booster, optional repair limpet controller for hull, Artemis suit if you will sample, synthesis materials for FSD injection and AFMU refills.

**Where to go and which tool answers it.**

| question | tool |
|---|---|
| nearest unvisited valuable bodies | edtools.cc "Road to Riches" (lists ELW, WW, HMC within a radius of a start system); Spansh Road to Riches |
| long route with neutron boosts | Spansh neutron router; edtoolsweb.pages.dev neutron router |
| deep space services | DSSA carrier network (one carrier per galactic region, fandom Explorer page); Colonia; Stuemeae FG-Y d7561 at the core |
| live body values while flying | Elite Observatory Core with the Explorer plugin; EDMC ExplorerLite; EDDiscovery estimated values |
| scoopable route | galaxy map route filter by star class F, G, K (also raises ELW and terraformable odds) |
| black holes and neutron fields | galaxy map with all star types off, dark dots remain; Realistic mode |

**Tips.**
1. Honk every system while scooping; honk data alone covers repairs.
2. Map only ELW, WW, AW, terraformables, and black holes or neutron stars; skip rocky, icy and rocky ice bodies and most gas giants (Class II is the exception).
3. Use no more probes than the efficiency target; the bonus is lost otherwise.
4. Sell at least 20 ly from where you scanned; DSSA carriers and nebula asteroid bases accept data (carrier Universal Cartographics takes a 25 percent cut).
5. Power down sensors, cargo hatch, AFMU and heat sinks in supercruise to run cooler and lighter.
6. Approach stars at a shallow angle and leave when heat passes about 70 percent; F and hotter classes punish sloppy approaches.
7. On the neutron highway repair the FSD with the AFMU before it drops below roughly 80 percent integrity (player figure).
8. Never drop out of supercruise inside a jet cone; never approach a white dwarf cone in a small or fragile ship.
9. Mandalay and Caspian pilots: keep SCO bursts short unless you carry the Caspian's 128 t tank.
10. Avoid the famous straight-line corridors if you want first-discovery tags (boostroom 2026 guide).

**Dangers and what to do.** Overheating at stars: heat sink, throttle down, pitch away. Running dry: Fuel Rats; plot "fastest" only with a scoop fitted and the fuel star filter on. FSD integrity on neutron routes: AFMU. High gravity landings: shields up, slow vertical descent, see section A. Death loses all unsold data: sell at carriers or DSSA stations en route, fly Solo near the bubble. Caspian single jumps of 500 ly and more can strand the ship if the destination has no neutron star.

**Credits per hour (2025 to 2026).** No fetched page gives a cartography-only hourly rate for the current patch. The September 2026 boostroom expedition log reports about 8.6 million Cr from cartography against 873 million from exobiology on one trip. Snippet claims of 10 to 50 million per hour for cartography are older and unverified. Treat pure cartography as a few million per hour and exobiology as the money.

**Sources (read 2026-12-17).**
- https://elite-dangerous.fandom.com/wiki/Explorer
- https://elite-dangerous.fandom.com/wiki/FSD_Supercharging
- https://elite-dangerous.fandom.com/wiki/Mandalay
- https://elite-dangerous.fandom.com/wiki/Caspian_Explorer
- https://www.elitedangerous.com/en-US/news/updates/4-4-2-0 (Mandalay and Caspian range rebalance)
- https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/internal/fuel_scoop.json
- https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/standard/frame_shift_drive.json
- https://edtoolsweb.pages.dev/tools/exploration/neutron-router
- https://edtools.cc/expl.php?ap=on&d=200&n=300&s=Sol
- https://fuelrats.com/i-need-fuel and https://confluence.fuelrats.com/x/FYA3
- https://boostroom.com/blog/elite-dangerous-exploration-guide-exobiology-route-planning-and-profitable-expeditions (2 Sep 2026)
- https://github.com/dwomble/EDMC-ExplorerLite and https://github.com/Xjph/ObservatoryCore
- https://steamcommunity.com/app/359320/discussions/0/604148672905701970 (Mandalay vs Anaconda, Feb 2025)
### 1.5 Exobiology

**What it is.** Find landable thin-atmosphere (or airless) bodies with Biological signals, map them with the DSS to see where each genus grows, land, walk out in the Artemis suit and take three Genetic Sampler readings of one species separated by the genus' clonal colony range, then sell at a Vista Genomics contact. Payouts were raised massively on 28 November 3308 (Update 14), and the first Commander to sell a species from a body gets five times base.

**Who it suits.** Both. Relaxed: no combat, no timer, scenery. Progress: the highest sustained credits per hour outside hauling events; Exobiologist Elite at 8,425,000,000 Cr of profit.

**Prerequisites.** Odyssey. Artemis suit (the only suit with the Genetic Sampler; from Pioneer Supplies). DSS on the ship. No permits or ranks. Engineering: none needed for the activity; the "Night Vision" suit modification is the one that helps. Ship engineering is the normal explorer set.

**Core rules** (fandom Exobiologist page; Marx's guide on the Frontier forums, last edited 14 Oct 2026).
- Values are fixed per species; color variants pay the same; the same species on two bodies in one system pays twice.
- First Logged (first to sell that species from that body) pays base plus 400 percent, so 5x: Stratum Tectonicas 19,010,800 becomes 95,054,000. A First Footfall on the body guarantees nobody sampled there before.
- Three samples per species; the sampler holds one incomplete species, starting another discards it.
- Vista Genomics on fleet carriers pays the seller full value (no carrier cut, a long-standing behavior).
- Pranav Antal pledge: +30 percent on Organics Data sales in Antal territory (fandom Powerplay power benefits table).
- Rank thresholds (profit): Mostly Directionless 22.5M; Compiler 83.475M; Collector 210.56M; Cataloguer 532.8M; Taxonomist 1.144B; Ecologist 2.2626B; Geneticist 3.996B; Elite 8.425B.

**Genus colony range (distance between samples).** Source: fandom "Exobiology Sample Values and Details"; Canonn snippets agree where seen (Bacterium 500 m, Concha 150 m, Tubus 800 m).

| genus | colony_range_m | where it grows |
|---|---|---|
| Aleoida | 150 | Rocky or HMC, gravity up to 0.27 g |
| Amphora Plant | 100 | airless, A-class star, needs ELW or life-bearing gas giant or water giant in system |
| Anemone | 100 | mostly airless, O or B class stars |
| Bacterium | 500 | any planet type, flat ground outside craters, spot from height |
| Bark Mound | 100 | airless, within 150 ly of a nebula center |
| Brain Tree | 100 | system with an ELW or water-life gas giant |
| Cactoida | 300 | hilly terrain, HMC and Rocky |
| Clypeus | 150 | Rocky or HMC, above 190 K, water or CO2 atmosphere, gravity up to 0.27 g |
| Concha | 150 | rocky or hilly terrain |
| Crystalline Shard | 100 | airless, A/F/G/K/M/S star, over 12,000 ls from the star |
| Electricae | 1,000 | icy, helium, neon or argon atmosphere, gravity up to 0.27 g, plains |
| Fonticulua | 500 | flat ground near craters, rocky terrain |
| Frutexa | 150 | mountains, flat or hilly areas, fly low, night vision |
| Fumerola | 100 | on fumaroles, needs volcanism |
| Fungoida | 300 | flatter parts of mountainous areas, near Frutexa |
| Osseus | 800 | growing out of rock on plains |
| Recepta | 150 | sulphur dioxide atmosphere, gravity under 0.27 g |
| Sinuous Tuber | 100 | volcanism, no atmosphere, commoner toward the core |
| Stratum | 500 | rocky (Tectonicas on HMC), seen as bulges |
| Tubus | 800 | plains |
| Tussock | 200 | rocky planets, plains and mountains |
| Thargoid Spires, Mega Barnacles, Coral Tree, Coral Root | 100 | Thargoid spire sites |

**Species values.** Column A: fandom "Exobiology Sample Values and Details". Column B: ED-DSN "Valeurs Vista Genomics" (Canonn's list, republished with permission). Where they agree a single value is shown. Base values; multiply by 5 for first logged.

| genus | species | value_cr | note | conditions (fandom) |
|---|---|---|---|---|
| Aleoida | Arcus | 7,252,500 | | CO2 or CO2-rich, 175 to 180 K |
| Aleoida | Coronamus | 6,284,600 | | CO2, 180 to 190 K |
| Aleoida | Gravis | 12,934,900 | | CO2, 190 to 195 K |
| Aleoida | Laminiae | 3,385,200 | | Ammonia |
| Aleoida | Spica | 3,385,200 | | Ammonia |
| Amphora Plant | | 3,626,400 (A) or 1,628,800 (B) | differs | airless, A star |
| Anemone | Blatteum, Luteolum, Prasinum, Puniceum, Roseum, Roseum Bioluminescent, Rubeum Bioluminescent | 1,499,900 | | B or O stars by variant |
| Anemone | Croceum | 3,399,800 (A) or 1,499,900 (B) | differs | B VI, A III, Rocky |
| Bacterium | Nebulus | 9,116,600 (A) or 5,289,900 (B) | differs | Helium |
| Bacterium | Acies | 1,000,000 | | Neon |
| Bacterium | Omentum | 4,638,900 | | Neon, nitrogen or ammonia volcanism |
| Bacterium | Scopulum | 8,633,800 (A) or 4,934,500 (B) | differs | Neon, carbon or methane volcanism |
| Bacterium | Verrata | 3,897,000 | | Neon, water volcanism |
| Bacterium | Bullaris | 1,152,500 | | Methane |
| Bacterium | Vesicula | 1,000,000 | | Argon |
| Bacterium | Informem | 8,418,000 | | Nitrogen |
| Bacterium | Volu | 7,774,700 | | Oxygen |
| Bacterium | Alcyoneum | 1,658,500 | | Ammonia |
| Bacterium | Aurasus | 1,000,000 | | CO2 |
| Bacterium | Cerbrus | 1,689,800 | | Water or SO2 |
| Bacterium | Tela | 1,949,000 | | any atmosphere, helium, iron or silicate volcanism |
| Bark Mound | | 1,471,900 | | airless, nebula |
| Brain Tree | Aureum, Gypseeum, Lindigoticum, Ostrinum, Puniceum | 3,565,100 (A) or 1,593,700 (B) | differs | various |
| Brain Tree | Lividum, Roseum, Viride | 1,593,700 | | |
| Cactoida | Cortexum | 3,667,600 | | CO2 |
| Cactoida | Lapis | 2,483,600 | | Ammonia |
| Cactoida | Peperatis | 2,483,600 | | Ammonia |
| Cactoida | Pullulanta | 3,667,600 | | CO2, 180 to 195 K |
| Cactoida | Vermis | 16,202,800 | | Water |
| Clypeus | Lacrimam | 8,418,000 | | water or CO2, above 190 K |
| Clypeus | Margaritus | 11,873,200 | | |
| Clypeus | Speculumi | 16,202,800 | | over 2,500 ls from the star |
| Concha | Aureolas | 7,774,700 | | Ammonia |
| Concha | Biconcavis | 16,777,215 (A) or 19,010,800 (B) | differs; 16,777,215 is 2^24 minus 1 and looks like a display cap | Nitrogen |
| Concha | Labiata | 2,352,400 | | CO2, under 190 K |
| Concha | Renibus | 4,572,400 | | Water or CO2, 180 to 195 K |
| Crystalline Shard | | 3,626,400 (A) or 1,628,800 (B) | differs | airless, over 12,000 ls |
| Electricae | Pluma | 6,284,600 | | A V or hotter star, or white dwarf |
| Electricae | Radialem | 6,284,600 | | near nebulae |
| Fonticulua | Campestris | 1,000,000 | | Argon |
| Fonticulua | Digitos | 1,804,100 | | Methane |
| Fonticulua | Fluctus | 16,777,215 (A) or 20,000,000 (B) | differs | Oxygen |
| Fonticulua | Lapida | 3,111,000 | | Nitrogen |
| Fonticulua | Segmentatus | 19,010,800 | | Neon |
| Fonticulua | Upupam | 5,727,600 | | Argon-rich |
| Frutexa | Acus | 7,774,700 | | Rocky, CO2, under 195 K |
| Frutexa | Collum | 1,639,800 | | Rocky, SO2 |
| Frutexa | Fera | 1,632,500 | | Rocky, CO2 |
| Frutexa | Flabellum | 1,808,900 | | Rocky, Ammonia |
| Frutexa | Flammasis | 10,326,000 | | Rocky, Ammonia |
| Frutexa | Metallicum | 1,632,500 | | HMC, Ammonia or CO2 |
| Frutexa | Sponsae | 5,988,000 | | Rocky, Water |
| Fumerola | Aquatis | 6,284,600 | | Icy or Rocky Ice, water volcanism |
| Fumerola | Carbosis | 6,284,600 | | methane or CO2 volcanism |
| Fumerola | Extremus | 16,202,800 | | Rocky or HMC, silicate, iron or rocky volcanism |
| Fumerola | Nitris | 7,500,900 | | nitrogen or ammonia volcanism |
| Fungoida | Bullarum | 3,703,200 | | Argon |
| Fungoida | Gelata | 3,330,300 | | CO2 or Water, 180 to 195 K |
| Fungoida | Setisis | 1,670,100 | | Ammonia or Methane |
| Fungoida | Stabitis | 2,680,300 | | CO2 or Water |
| Osseus | Cornibus | 1,483,000 | | CO2, 180 to 195 K |
| Osseus | Discus | 12,934,900 | | Water |
| Osseus | Fractus | 4,027,800 | | CO2, 180 to 190 K |
| Osseus | Pellebantus | 9,739,000 | | CO2, 190 to 195 K |
| Osseus | Pumice | 3,156,300 | | Rocky Ice, methane, argon or nitrogen |
| Osseus | Spiralis | 2,404,700 | | Ammonia |
| Recepta | Conditivus | 14,313,700 | | Icy or Rocky Ice, SO2 |
| Recepta | Deltahedronix | 16,202,800 | | Rocky or HMC, SO2 |
| Recepta | Umbrux | 12,934,900 | | any of the four body types, SO2 |
| Sinuous Tuber | Albidum | 3,425,600 (A) or 1,514,500 (B) | differs | Rocky |
| Sinuous Tuber | other seven species | 1,514,500 | | |
| Stratum | Araneamus | 2,448,900 | | Rocky, SO2, above 165 K |
| Stratum | Cucumisis | 16,202,800 | | Rocky, SO2 or CO2, above 190 K |
| Stratum | Excutitus | 2,448,900 | | 165 to 190 K |
| Stratum | Frigus | 2,637,500 | | above 190 K |
| Stratum | Laminamus | 2,788,300 | | Ammonia, above 165 K |
| Stratum | Limaxus | 1,362,000 | | 165 to 190 K |
| Stratum | Paleas | 1,362,000 | | Ammonia or Water |
| Stratum | Tectonicas | 19,010,800 | | HMC, any thin atmosphere, above 165 K |
| Tubus | Cavas | 11,873,200 | | Rocky, CO2, 160 to 190 K |
| Tubus | Compagibus | 7,774,700 | | Rocky, CO2 |
| Tubus | Conifer | 2,415,500 | | Rocky, CO2 |
| Tubus | Rosarium | 2,637,500 | | Rocky, Ammonia, above 160 K |
| Tubus | Sororibus | 5,727,600 | | HMC, Ammonia or CO2 |
| Tussock | Albata | 3,252,500 | | CO2, 175 to 180 K |
| Tussock | Capillum | 7,025,800 | | Methane or Argon |
| Tussock | Caputus | 3,472,400 | | CO2, 180 to 190 K |
| Tussock | Catena, Cultro, Divisa | 1,766,600 | | Ammonia |
| Tussock | Ignis | 1,849,000 | | CO2, 160 to 170 K |
| Tussock | Pennata | 5,853,800 | | CO2, 145 to 155 K |
| Tussock | Pennatis, Propagito | 1,000,000 | | CO2, under 195 K |
| Tussock | Serrati | 4,447,100 | | CO2, 170 to 175 K |
| Tussock | Stigmasis | 19,010,800 | | Sulphur dioxide |
| Tussock | Triticum | 7,774,700 | | CO2, 190 to 195 K |
| Tussock | Ventusa | 3,277,700 (A) or 3,227,700 (B) | one digit differs | CO2, 155 to 160 K |
| Tussock | Virgam | 14,313,700 | | Water |
| Thargoid | Spires 2,247,100; Mega Barnacles 2,313,500; Coral Tree 1,896,800; Coral Root 1,924,600 | | fandom only | Thargoid spire sites |

Value leaders (both lists agree): Stratum Tectonicas 19,010,800; Tussock Stigmasis 19,010,800; Fonticulua Segmentatus 19,010,800; Clypeus Speculumi, Cactoida Vermis, Fumerola Extremus, Recepta Deltahedronix, Stratum Cucumisis 16,202,800; Recepta Conditivus and Tussock Virgam 14,313,700; Aleoida Gravis, Osseus Discus, Recepta Umbrux 12,934,900. Concha Biconcavis (19,010,800 per Canonn list) and Fonticulua Fluctus (20,000,000 per Canonn list) belong at the top but the two lists disagree.

**Finding bio signals from orbit.** After the honk, the FSS shows a body's signal count; the system map "Features" tab lists Biological signals and the Organics tab shows distinct species. Map with the DSS (probes at the four quadrants and one on the far side cover a body); in Analysis mode choose a genus in the DSS filter and the blue areas appear. The blue is binary (present or absent), not a heat map; shading differences come from terrain. Pick the signal with the smallest footprint, land in a flat blue patch on the sunlit side, fly at 50 to 100 m and slow. Night vision helps for Bacterium (dark puddles about 200 m across) and Fungoida; Osseus look like round flat mushrooms. Bodies more than about 4,000 ls from the star are dim.

**Best planet and atmosphere types.** Thin water atmospheres have the highest average payout per species (Osseus Discus, Cactoida Vermis, Tussock Virgam, Frutexa Sponsae, Concha Renibus, Clypeus). Sulphur dioxide atmospheres carry Tussock Stigmasis, Recepta and the top Stratum. Nitrogen: Bacterium Informem, Concha Biconcavis, Fonticulua Lapida. Neon: Fonticulua Segmentatus, Bacterium Scopulum. Stratum Tectonicas is an HMC body with any thin atmosphere above 165 K; Marx: set the galaxy map star filter to F and K (Tectonicas does not appear around A and G main stars) and it is far more common than its price suggests. CO2 species cluster in 145 to 195 K; low gravity genera (Aleoida, Clypeus, Electricae, Recepta) need up to 0.27 g. Thin-water worlds are about ten times rarer than ELWs. Maximum known Odyssey bio count on one body is 12.

**Ships by tier.**

| tier | ship | hull_cost | why | key_modules | typical_build |
|---|---|---|---|---|---|
| budget | Diamondback Explorer or Dolphin or Hauler | 1,894,760 or 1,337,330 or 52,720 | small footprint lands anywhere; DBX runs cool; Dolphin takes a class 5 scoop and class 4 Guardian booster | 5A FSD (SCO), 4A scoop, DSS, SRV bay, class 4 shield | 8 to 15 million (estimate) |
| mid | Asp Explorer or Cobra Mk V | 6,661,153 or 1,989,461 | AspX view and internals; Cobra Mk V compact and SCO-optimised | 5A FSD (SCO), 5A or 6A scoop, DSS, SRV bay | 20 to 40 million (estimate) |
| meta | Mandalay | 17,639,220 | glass floor, SCO-optimised, 70 to 95 ly fits, medium pad | 5A FSD (SCO), 6A scoop, class 5 Guardian booster, DSS, SRV bay, AFMU | 60 to 70 million (estimate) |
| meta (large) | Caspian Explorer with a Nomad SLV | 194,861,290 plus Nomad | the Nomad lands on summits and rough ground and its Mk II Biological Scanner detects bio signals from the cockpit (it cannot take samples; you still walk) | 8A Mk II SCO FSD, 7A scoop, Mk II Vessel Bay, Gravity Optimised Thrusters | 350 million and up (estimate) |
| comfort | Mandalay or Dolphin | as above | | Supercruise Assist, Advanced Docking Computer, 6A or 5A scoop, shield, SCO drive, heat sink, AFMU, no weapons | meta build plus about 25,000 |

Nomad notes (fandom Nomad page): deploys from a Mk I or Mk II Vessel Bay on a medium or large ship (Alliance Crusader, Anaconda, Anaconda Mk II, Beluga, Caspian, Corvette, Gunship, Cutter, Keelback, Krait Mk II, Panther Clipper Mk II, Type-9, Type-10, Type-11); minimum altitude 500 m to launch or dock; cannot dock while the mothership is landed; if the Nomad is destroyed with you aboard all exobiology data is lost; the credits version has 6 redeploys before restock, the ARX version unlimited. Credits since 5 Nov 2026.

**What to bring.** Artemis suit with Energy Cells, DSS, SRV (Bacterium hunting with the composition scanner, camera raised), shields, AFMU, heat sink, fuel scoop, Guardian booster. A fleet carrier or a DSSA carrier with Vista Genomics to cash in before the trip home.

**Where to go and which tool answers it.**

| question | tool |
|---|---|
| which species a body will have, from the FSS scan | EDEXO (predicts from FSS data, Windows and Linux); EDMC BioScan (species prediction, required sample distance, live minimum distance to prior samples, flags 1 g and 2.7 g bodies); Elite Observatory BioInsights |
| route of bio-rich bodies | Spansh exobiology route planner (script-only page, behavior unverified here); Canonn Bioforge and biosheet (canonn.fyi/biosheet via the Canonn EDMC plugin) |
| conditions per species | ED-DSN species and condition tables; fandom "Exobiology Sample Values and Details" |
| sample tracking on foot | SrvSurvey (records sample positions and the distance needed); EDMC ExplorerLite (progress and first-logged bonus) |
| Tectonicas hunting | galaxy map star filter F and K, HMC bodies with thin atmosphere above 165 K |
| was anyone here before | system map "First Footfall" indicator |

**Tips.**
1. Take all three samples of one species before touching another; the sampler drops incomplete sets.
2. Pick a heading and go straight; the colony range is a radius from each prior sample, so straight lines reach it fastest.
3. Wait for the sample to register before scanning the next (Observatory Botanist shows it faster).
4. Land in the flattest blue area; Osseus and Concha need rocky ground, Tussock and Tubus want plains, Frutexa and Fungoida hide in mountains.
5. Skip plants in unreachable spots; another body is faster.
6. The DSS filter hides multiple species of one genus; check the Organics tab.
7. Bookmark sectors that produce bios; neighbors repeat the pattern.
8. Sell often; a carrier Vista Genomics pays full value.
9. Switch to Solo or a private group for the trip home; destruction wipes all unsold data.
10. Tectonicas farming on known bodies is the fastest steady money; the 5x first-logged bonus needs untouched bodies, and First Footfall is the guarantee.

**Dangers and what to do.** High gravity landings (BioScan flags 1 g and 2.7 g bodies); heat and fuel while SCO-hopping; losing data on death; deep-space stranding (ask the Fuel Rats for a taxi to a carrier to sell first); long walks (jetpack, SRV). No hostile plants.

**Credits per hour (2024 to 2026 player reports).** Steam, May 2025: 200 to 300 million per hour for first-footfall bios 500 to 1,000 ly out with a carrier to sell at; "just under a billion" in a night or two; Steam, Nov 2024: about 1.5 billion in one week; Frontier forum, 1 Mar 2026: "100m sites are common"; Steam, Mar 2024: an untouched planet averages about 100 million and takes 10 minutes to an hour. Range to quote: 50 to 300 million per hour depending on first-logged bonuses and travel.

**Sources (read 2026-12-17).**
- https://elite-dangerous.fandom.com/wiki/Exobiologist
- https://elite-dangerous.fandom.com/wiki/Exobiology_Sample_Values_and_Details
- https://elite-dangerous.fandom.com/wiki/Nomad
- https://forums.frontier.co.uk/threads/marxs-guide-to-exobiology.583445/ (last edited 14 Oct 2026)
- https://forums.frontier.co.uk/threads/exobiology-and-exploration-rebalance.645863/ (1 Mar 2026)
- https://www.elitedangerous.com/news/galnet/vista-genomics-boosts-biodata-payouts (28 Nov 3308)
- https://ed-dsn.net/fr/valeurs-vista-genomics/ and https://ed-dsn.net/fr/conditions-dapparition-des-especes-exobiologiques-sur-les-planetes-a-atmosphere-fine/
- https://github.com/Silarn/EDMC-BioScan , https://github.com/bahuckel/EDEXO , https://github.com/njthomson/SrvSurvey , https://github.com/canonn-science/EDMC-Canonn
- https://steamcommunity.com/app/359320/discussions/0/595150321338034029/ (May 2025)
- https://steamcommunity.com/app/359320/discussions/0/4638239892706528505/ (Nov 2024)
- https://steamcommunity.com/app/359320/discussions/0/4290314417251044183/ (Mar 2024)
- https://boostroom.com/blog/elite-dangerous-credits-guide-best-ways-to-make-money-fast (2 Sep 2026)
### 1.6 Bounty hunting (Resource Extraction Sites, Compromised Nav Beacons)

**What it is.** Destroy wanted NPC ships at Resource Extraction Sites (RES, persistent sites in planetary rings) or at Compromised Nav Beacons, then redeem the vouchers. Since 4.5.0.0 every voucher on a destroyed ship pays out whether or not you scanned it, and you redeem at any Administrative Contact in any system with no local bonus.

**Who it suits.** Relaxed solo: Low, normal or High RES in a high security system, where the police do most of the killing and assists pay full vouchers. Progress: Hazardous RES and Compromised Nav Beacons for combat rank and bigger bounties, usually combined with massacre missions (1.14).

**Prerequisites.** No ranks, permits or Odyssey. Engineering optional at Low and High RES, strongly advised at HazRES and CNBs. The Kill Warrant Scanner is gone (removed and refunded in 4.5.0.0).

**RES types (fandom Resource Extraction Site).**

| type | spawn_rate | security_present | notes |
|---|---|---|---|
| RES [Low] | low | yes | Harmless to Competent pilots; best for new players |
| RES | medium | yes | |
| RES [High] | high | yes, fewer police than Low | best wanted-ship spawn is a High RES in a high security system |
| RES [Hazardous] | very high | none | not lawless: shooting a clean ship still gives a fine and a 6 to 9 minute wanted timer, killing it a murder bounty; wings of large ships with escorts; pilots Expert and above |

RES appear in the nav panel only within about 1,000 ls; spawns are seeded on entry and can be rerolled by relogging; spawn rate degrades over time and big targets drift away from the waypoint; asteroids kill in planet shadow. A system can hold up to 3 RES (roguey). Instances with only Sidewinders, Adders, Vipers, Eagles and Cobras are poor; relog.

**Compromised Nav Beacons (fandom Nav Beacon).** A hacked beacon shows "System Link Error: Security response unavailable" on entry; no security responds; many high-bounty wanted ships (the same ships you meet at a HazRES). Steam snippets place them in systems in Lockdown or Civil War: unverified.

**Scanning after 4.5.** Ships passively scan each other within a radius (name, ID, faction, Power, Unconfirmed Bounties, notoriety); a targeted basic scan adds pilot name and legal status. You still need WANTED on the HUD before you fire. Ships with Unconfirmed Bounties may be attacked legally without a scan (fandom Law and Crime).

**Ships by tier.**

| tier | ship | hull_cost | hardpoints | why | key_engineering | typical_build |
|---|---|---|---|---|---|---|
| budget | Vulture | 4,925,615 | 2L, 4 utility | cheap, agile, two large guns | dirty drives, overcharged guns | 15 to 25 million (estimate) |
| budget plus | Alliance Chieftain | 19,382,250 | 3S 1M 2L | newp.io's step up to a medium; AXI calls it the best platform for learning combat | dirty drives, shields | 40 to 60 million (estimate) |
| mid | Krait Mk II | 45,814,205 | 2M 3L, fighter hangar | three large hardpoints, NPC fighter, room for a scoop and limpets | dirty drives, reinforced bi-weave | 90 to 130 million (estimate) |
| mid | Fer-de-Lance or Mamba | 51,567,040 or 55,867,041 | FDL 4M 1H; Mamba 2S 2L 1H | huge hardpoint plus 6 utility mounts | dirty drives, overcharged multi-cannons | 110 to 150 million (estimate) |
| meta (medium) | Python Mk II or Corsair | 67,527,361 or 79,304,750 | Python Mk II 2M 4L, 6 utility; Corsair 3M 3L, 4 utility | newest combat mediums, both SCO-optimised so travel is painless | dirty drives, overcharged weapons, reinforced shields | 150 to 220 million (estimate) |
| meta (large) | Anaconda or Federal Corvette | 146,969,451 or 180,327,022 (needs Rear Admiral) | Anaconda 2S 2M 3L 1H; Corvette 2S 2M 1L 2H, 8 utility, two class 5 military slots | Corvette page: "one of the best vessels in the game for piracy and bounty hunting" | as above | 400 to 700 million (estimate) |
| comfort | Python Mk II or Corsair | as above | | Supercruise Assist, Advanced Docking Computer, SCO drive, A-rated shield, 4A scoop in a spare slot; SCO cuts a 182,000 ls leg from 11.5 to 5.5 minutes (fandom SCO page) | dirty drives, shields | as meta plus about 25,000 |

**Engineering that matters (newp.io Engineering Guide, updated 5 Nov 2026).** Multi-cannons Overcharged (Tod McQuinn), beam lasers Efficient (Broo Tarquin), distributor Charge Enhanced (The Dweller), power plant Overcharged (Hera Tani) or Low Emissions (Marco Qwent), thrusters Dirty Drive (Palin) or Clean Drive (Sedesi), shield generator Reinforced or Thermal Resistant (Lei Cheung), boosters Heavy Duty (Didi Vatermann), hull reinforcement Heavy Duty (Selene Jean). Unlock order: Farseer, Tod McQuinn (kill 15 wanted ships, deliver 100,000 Cr of Alliance bounty vouchers), The Dweller (sell at five black markets), Lei Cheung, Selene Jean. Starter weapon combo: pulse lasers for shields plus multi-cannons for hull.

**What to bring.** Multi-cannon ammo synthesis materials, a heat sink launcher if you use SCO, shield cell banks or an AFMU for long sessions, the rebuy in the bank. No limpets, no KWS.

**Where to go and which tool answers it.**

| question | tool |
|---|---|
| ringed bodies with reserves in a high security system | galaxy map security filter plus system map reserve labels (Common, Major, Pristine); Spansh Bodies search (rings and reserves) |
| nearest HazRES or CNB | Elite Dangerous Utilities "Bounty Hunting Systems" (elitedangerousutilities.azurewebsites.net; timed out on 2026-12-17); Inara nearest-systems (gated) |
| where my own crimes bite | galaxy map wanted-level view (new in 4.5) |
| old named lists (unverified today) | HazRES: Asegezites (Zewail Gateway), Delkar, Akandi, LFT 133, LHS 20, LHS 215, Ling Deti, UBV 15076, Wolf 1241; High/Low RES in Pemoeri and LTT 2667 at 1 to 3 ls from a station (elitedangerous.net) |

**Tips.**
1. Scan first, every time; a clean kill at a HazRES is a murder bounty.
2. Pick a RES within a few light seconds of a station to rearm and cash in fast.
3. Relog to reroll a small-ship instance.
4. Let security soften the target and finish it; assists pay full vouchers.
5. Carry no cargo and most pirates ignore you while you recharge.
6. Use long range sensors to find big bounties drifting away from the waypoint.
7. Mission threat 4 to 6 means Master to Dangerous pilots in engineered wings; 7 to 9 Dangerous to Elite, sometimes with a capital ship (fandom Mission Board, newp.io).
8. Pledged to a Power: bounty vouchers in systems your Power can Acquire or Reinforce earn merits (about 1 merit per 15,620 Cr, fandom Merits) without handing them in.
9. Arissa Lavigny-Duval and Jerome Archer pledges pay +100% bounties in their territory; Patreus +80%, Grom +60% (fandom Powerplay benefits).

**Dangers and what to do.** Wings of three Anacondas (high wake out); asteroid collisions in shadow; shooting police or clean ships (pay the Tier 1 fine when scanned); nobody helps at a CNB. Submit to interdictions on the way home with vouchers; vouchers die with the ship.

**Credits per hour (unverified for 2026).** Dec 2020 forum: 25 to 35 million/h base at a HazRES in a G5 Corvette (plus the now-removed KWS bonus). Snippets 1 to 10 million/h for casual play, 15 to 30 million/h solo HazRES (Inara logbook, undated). App range 10 to 40 million/h, flagged unverified.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Resource_Extraction_Site ; https://elite-dangerous.fandom.com/wiki/Nav_Beacon ; https://elite-dangerous.fandom.com/wiki/Bounty ; https://elite-dangerous.fandom.com/wiki/Federal_Corvette ; https://elite-dangerous.fandom.com/wiki/Mission_Board ; https://elite-dangerous.fandom.com/wiki/Merits ; https://roguey.co.uk/elite-dangerous/help/res/ ; https://www.elitedangerous.net/resource-extraction-sites.php ; https://newp.io/pve ; https://newp.io/engineeringguide ; https://forums.frontier.co.uk/threads/how-to-make-60-80m-credits-hour-bounty-hunting-without-missions.561484/ ; https://www.elitedangerous.com/news/updates/4-5-0-0

### 1.7 Conflict zones (ship and on foot)

#### 1.7.1 Ship conflict zones

**What it is.** Temporary signal sources in systems where two minor factions are at War or Civil War. Pick a side in the comms panel, earn Combat Bond vouchers per kill and assist.

**Who it suits.** Relaxed: Low intensity, flying with the friendly NPC ball. Progress: High intensity for Spec Ops wings, Captains and capital ships, combined with a wartime massacre mission.

**Mechanics (fandom Conflict Zone (Signal Source)).** Intensities Low, Medium, High. Kills drop no materials. Winning raises reputation with the allied faction. Objectives: Captains (large engineered ships), Spec Ops (medium engineered wings), War Correspondents (protect), Propagandists (destroy); capital ships only in High. Spec Ops kills do not count for massacre missions. Known bug: all enemies sometimes switch to the player.

**Bond values (fandom Bonds, fixed per hull, Cr).** F63 Condor 20,000; Gu-97 23,000; Eagle 40,000; Cobra Mk III and Imperial Courier 80,000; Viper Mk III and IV 100,000; Asp Scout 120,000; Asp Explorer 140,000; Vulture 180,000; Imperial Clipper, Federal Dropship and Assault Ship 220,000; Python 260,000; Anaconda 360,000; Federal Corvette 400,000; Imperial Cutter 505,000; capital ship 750,000. Redeem at the Combat Bond contact of the issuing faction (War Profiteer contact in Criminal systems). Power CZ bonds redeem at that Power's Stronghold Carrier; since 2 Dec 2025 Power CZs are visible system-wide in marked systems.

**Checkpoints (fandom).** Signal sources in systems in Civil War, Lockdown, Outbreak or War where security scans passing ships for stolen or illegal goods; non-hostile unless attacked. Whether the old combat-rank farm still works under Criminal-system rules is unverified.

**Ships.** Same tiers as 1.6. Fandom Mercenary lists Cobra Mk III, Vulture, Viper, FDL, Mamba, Python, Python Mk II, Federal Gunship, Type-10, Anaconda, Corvette, Cutter. Comfort: SCO-optimised medium with Supercruise Assist and docking computer; CZs sit within 1,000 ls of the contested station.

**What to bring.** Ammo synthesis, shield cell banks or AFMU, heat sinks. No limpets.

**Where to go.** Galaxy map faction state filter War or Civil War; any station marked War or Civil War on the system map has CZs. Inara nearest-systems by state (gated on 2026-12-17).

**Tips.** Target Corvettes, Cutters, Anacondas and Pythons first, or "select highest threat" so allies gang up with you; stay with the friendly ball; let allies charge fresh spawns; stack a wartime massacre mission against the enemy faction; leave and re-enter to reset a dead zone.

**Dangers.** Six or more enemies focusing you; engineered Captains and Spec Ops; capital ships in High. Crimes against the chosen enemy are not crimes.

**Credits per hour.** Unverified. A 13 Mar 2026 forum thread calls High CZ payouts "pretty silly in how low it is compared to all other forms of combat". From the bond table, low tens of millions per hour at best.

#### 1.7.2 Odyssey ground conflict zones

**What it is.** 12 versus 12 battle for a settlement, joined via Frontline Solutions (dropship, free respawns, nothing lost on death) or by landing your own ship. Bonds per kill plus 3,000 Cr per captured control point.

**Who it suits.** Relaxed: yes if you like shooters, via Frontline Solutions. Progress: High intensity with G3 or better gear for 10 to 15 million per zone (Steam, Dec 2024).

**Prerequisites.** Odyssey. Dominator suit and two upgraded weapons; G3 gear for High (GameRant, Jun 2025).

**Mechanics (fandom Conflict Zone (On Foot)).** Sign up at the Frontline Solutions desk (only place that shows intensity), pick planet, settlement, faction. Both teams start at 1,000 points; each death costs 5; six control points, at most three active; each capture costs the enemy 50 and pays 3,000 Cr. NPC types: Scouts (C-44, Eclipse), Strikers (Intimidator, one or two shots indoors), Commandos (AR-50, Aphelion, Oppressor), Sharpshooters (Executioner), Enforcers (L-6 rockets; counter SRVs and ships). Arriving by ship removes the free redeploy and base turrets can kill the parked ship. Dec 2025 (Caspian update): NPCs got haste, cover use, grenades, no fleeing; weapons stow and draw faster; Executioner, Tormentor and Oppressor projectiles faster; AR-50 and Eclipse ammo up, C-44 down, L-6 reload slower.

**Suit.** Dominator 150,000 Cr; 2 primary plus 1 secondary; consumables 3 frag, 3 shield disruptor, 2 shield projector, 2 medkit, 2 energy cell, 1 E-breach. Upgrades: G2 600,000; G3 2,250,000; G4 4,500,000; G5 7,500,000 plus Suit Schematics, Health Monitors, Manufacturing Instructions, Titanium Plating, Graphene (1/1/1/2/2 at G2 to 5/5/5/12/12 at G5). Mods: Damage Resistance, Faster Shield Regen, Extra Ammo Capacity, Improved Battery Capacity, Combat Movement Speed, Night Vision.

**Weapons (fandom Handheld Weapon).**

| weapon | slot | damage | cost_cr | role |
|---|---|---|---|---|
| Manticore Executioner | primary | plasma | 175,000 | marksman; two shots low tier, three high tier |
| TK Aphelion | primary | thermal | 100,000 | shield stripper at range |
| Karma AR-50 | primary | kinetic | 100,000 | hull finisher |
| TK Eclipse | primary | thermal | 50,000 | short range shield stripper |
| Manticore Intimidator | primary | plasma | 100,000 | close quarters shotgun |
| Karma L-6 | primary | explosive | 175,000 | rockets; best handheld anti-ship option |
| Manticore Tormentor | secondary | plasma | 50,000 | strong sidearm |
| TK Zenith | secondary | thermal | 75,000 | shield sidearm |
| Karma P-15 | secondary | kinetic | 75,000 | hull sidearm |

Carry one kinetic and one laser weapon (shields weak to laser, armour to kinetic; plasma moderate against both). Weapon grades 1 to 5 each add a mod slot; mods are permanent, so buy a second copy for a different build.

**What to bring.** Energy cells, medkits, shield projectors, grenades; an Energylink for depowered bases.

**Where to go.** Systems in War or Civil War; the Frontline Solutions desk lists every ground CZ with intensity.

**Tips.** Deploy through Frontline Solutions until you know the maps; capture points only with the team near; kill Strikers before they close indoors; Mercenary rank (Soldier at 60 million, Elite at 1.55 billion on-foot profit) is tracked separately.

**Dangers.** High intensity NPCs hit much harder; parked ships die to turrets.

**Credits per hour.** Steam (29 Dec 2024): High CZ about 30,000 per Scout, 40,000 per Sharpshooter or Striker, 50,000 per Commando, 80,000 per Enforcer; 10 to 15 million per zone of about 10 minutes; Low CZ 3,000 to 5,000 per kill. Fandom Bonds: Low about 500,000 per zone, High 5 to 20 million. GameRant (Jun 2025): 20 to 30 million/h with gear. App range 10 to 30 million/h at High with G3 or better.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Conflict_Zone_(Signal_Source) ; https://elite-dangerous.fandom.com/wiki/Conflict_Zone_(On_Foot) ; https://elite-dangerous.fandom.com/wiki/Bonds ; https://elite-dangerous.fandom.com/wiki/Checkpoint ; https://elite-dangerous.fandom.com/wiki/Mercenary ; https://elite-dangerous.fandom.com/wiki/Dominator_Suit ; https://elite-dangerous.fandom.com/wiki/Handheld_Weapon ; https://www.elitedangerous.com/news/updates/4-3-0-0 ; https://forums.frontier.co.uk/threads/high-intensity-conflict-zone-payouts.646140/ ; https://steamcommunity.com/app/359320/discussions/0/595136643598452618/ ; https://gamerant.com/elite-dangerous-best-ways-to-make-money/ ; https://gamerant.com/elite-dangerous-best-personal-weapon-builds/ ; https://newp.io/ody-combat ; https://pilotstradenetwork.com/guides/odyssey-beginners/

### 1.8 Anti-Xeno (AX) combat basics

**What it is.** Fighting Thargoid Scouts and Interceptors with AX or Guardian weapons at Non-Human Signal Sources (NHSS) and the remaining AX Conflict Zones in the California Nebula. newp.io calls it the hardest PvE discipline in the game.

**Who it suits.** Relaxed: Scout hunting in a shielded ship with Enhanced AX multi-cannons. Progress: solo Cyclops to Hydra in a shieldless Guardian build.

**Prerequisites.** Horizons (Technology Brokers). No ranks. Guardian weapon unlocks need a trip of 800 ly or more to the Synuefe Guardian sites. AXI: "Engineering is not optional, and flying without Guardian weapons is not recommended."

**Guardian unlocks (fandom Technology Broker; newp.io Guardian guide, 5 Oct 2026).** Hand all materials to a Guardian Technology Broker once; the module is then buyable for credits at any Guardian broker (Jameson Memorial, Ohm City in LHS 20, Bohr Gateway in Mehuenomici). Modified Gauss, Shard and Plasma Charger are bought per module at Bright Sentinel and Prospect's Deep in Mbooni (permit and Azimuth Biotech standing: snippet, unverified).

| module | materials |
|---|---|
| Guardian Gauss Cannon 1 fixed | 1 Weapon Blueprint Fragment, 12 Power Conduit, 12 Wreckage Components, 15 Sentinel Weapon Parts |
| Guardian Gauss Cannon 2 fixed | 1 Weapon Blueprint Fragment, 18 Power Cell, 20 Technology Component, 15 Manganese, 6 Magnetic Emitter Coil |
| Guardian Plasma Charger 2 fixed | 1 Weapon Blueprint Fragment, 19 Power Conduit, 16 Sentinel Weapon Parts, 14 Chromium, 8 Micro-Weave Cooling Hoses |
| Guardian Shard Cannon 2 fixed | 1 Weapon Blueprint Fragment, 20 Wreckage Components, 18 Technology Component, 14 Carbon, 12 Power Transfer Bus |
| Guardian FSD Booster | 1 Module Blueprint Fragment, 21 Power Cell, 21 Technology Component, 24 Focus Crystals, 8 HN Shock Mount |
| Guardian Hull Reinforcement | 1 Module Blueprint Fragment, 21 Wreckage Components, 16 Pattern Beta Obelisk Data, 16 Pattern Gamma Obelisk Data, 12 Reinforced Mounting Plate |
| Guardian Module Reinforcement | 1 Module Blueprint Fragment, 18 Wreckage Components, 15 Pattern Epsilon Obelisk Data, 20 Power Conduit, 9 Reinforced Mounting Plate |
| Modified Gauss 2 (per module) | 1 Weapon Blueprint Fragment, 18 Power Cell, 20 Technology Component, 15 Niobium, 6 Thermal Cooling Units |
| Caustic Sink Launcher (Rescue Megaship broker) | 5 Caustic Tissue Sample, 10 Galvanising Alloys, 10 Corrosive Mechanisms, 15 Chemical Storage Units, 20 Caustic Shard |

Sites (newp.io): module blueprints at Synuefe NL-N c23-4 B 3; weapon blueprints at Synuefe EU-Q c21-10 A 3; vessel blueprints at Synuefe EU-Q c21-15 A 1 (needs an Ancient Key from the beacon at Synuefe KU-F b44-4). Charge all six pylons, drop the relic at the terminal, scan the orb; one fragment per Commander per instance, relog to repeat. Technology Components at Synuefe NL-N c23-4 or Synuefe HT-F d12-29 C 3; obelisk data at Vela Dark Region KR-W c1-24 7 A and Synuefe TP-F b44-0 CD 1. Bring a small explorer with DSS, point defence, two SRV bays, shields, scoop. Three to five sessions of 10 to 15 resets for a Gauss plus Guardian HRP loadout (ricardosgaming, May 2026).

**Enemies.** Scouts (Marauder, Berserker, Regenerator, Inciter; 3 to 12 per NHSS at threat 3 to 9; 77% resistance to human weapons; kill Berserkers, Regenerators, Inciters, Marauders in that order; bond 80,000 per fandom Bonds, 65,000 to 75,000 per a 2023 dev post, current value unverified). Interceptors:

| variant | hearts | swarm | nhss_threat | bond_cr | shield_after_heart | enrage_min |
|---|---|---|---|---|---|---|
| Cyclops | 4 | 32 | 5 to 6 | 8,000,000 | 2 min | 6 |
| Basilisk | 5 | 64 | 6 to 7 | 24,000,000 | 3 min | 7 |
| Medusa | 6 | 96 | 7 to 8 | 40,000,000 | 4 min | 7 |
| Hydra | 8 | 128 | 8 to 9 | 60,000,000 | 5 min | 8 |
| Orthrus | 0 | 0 | 4 | 15,000,000 | n/a | no longer found since the war ended |

Heart mechanic: exert a heart (3 direct Gauss hits for a Cyclops), destroy it, boost 3 km before the special (lightning after the first heart, caustic missiles later, shutdown field after the second-to-last heart, countered by a Shutdown Field Neutraliser). Enrage after 6 to 8 minutes without a heart kill: "Enrage means you have likely lost" (AXI). Death cloud about 4.5 km for 2 minutes. Stay under 20% heat and beyond 1 km so its shots miss (cold orbiting). Flak the swarm at 4 to 6 km on the audio cue. Mass lock factor 40: high wake out, never low wake.

**Builds (AXI Recommended Builds, about Nov 2026; newp.io).**

| tier | ship | build | cost |
|---|---|---|---|
| starter and meta | Alliance Chieftain, shieldless | 4 Guardian Gauss (2 x 2B, 2 x 1D), Remote Release Flak, thermal vent beam; 4 heat sink launchers, 3 x 4D Hull Reinforcement, Guardian Module Reinforcements, 5D repair limpet controller, 2A AFMU, military composite, 6A plant and thrusters, 5A SCO FSD | 118,603,850 Cr as shown by EDSY for the AXI meta build (read 2026-12-17); hull 19,382,250 |
| alternative starter | Krait Mk II, shieldless | 3 Gauss plus flak, or 4 Gauss; "excellent boost-orbiter" | hull 45,814,205; build unverified |
| recommended medium | Corsair, shieldless | Gauss default; Modified Shards or three Modified Plasma Chargers; "hybrid easy mode" with two Modplasmas plus three gimballed Enhanced AX multi-cannons (no flak, cannot kill swarms) | hull 79,304,750; build unverified |
| sniper | Alliance Challenger, shieldless | Gauss or Modified Shards on the converging bottom mediums | hull 30,472,265 |
| AXCZ | Corsair, Krait Mk II, Challenger, Chieftain | Shutdown Field Neutraliser required, flakless, Caustic Sink Launcher, Enhanced Xeno Scanner, extra AFMU | unverified |
| large | Corvette (shieldless or prismatic), Cutter (prismatic, outruns most Interceptors) | AXI: "a net disadvantage in open-field combat" | unverified |
| comfort (Scouts) | shielded Corsair or Krait Mk II | as many Enhanced AX multi-cannons as possible, Caustic Sink Launchers, Supercruise Assist, docking computer, SCO drive, scoop; threat 3 to 4 NHSS only | unverified |

Type-10 and Python Mk II are not on AXI's list; newp.io has no tested Python Mk II builds. Pre-built AX ships for ARX exist (AX Combat Jumpstart Chieftain).

**What to bring.** Gauss, flak and heat sink synthesis materials; repair limpets and AFMU; Decontamination Limpet controller or Caustic Sink Launcher; Xeno Scanner; Shutdown Field Neutraliser for AXCZs; the rebuy. AXI: "Expect to die while learning."

**Where to go (AXI Finding Thargoids, Feb 2025; newp.io, 19 Nov 2026).** NHSS in the Pleiades (about 175 ly around Merope; Sterope II, Asterope, Merope), Coalsack (about 60 ly around Musca Dark Region PJ-P b6-1; no station, bring a carrier), Witch Head (about 75 ly around Witch Head Sector IR-W c1-9). Threat table (fandom Mission Board): 3 = 2 Scouts; 4 = 4 to 7 Scouts; 5 = 1 Cyclops or 4 to 8 Scouts; 6 = Basilisk or Cyclops plus 4 Scouts; 7 = Medusa or Basilisk plus 4 Scouts; 8 = Hydra or Medusa plus 4 Scouts; 9 = Hydra plus 4 Scouts. AX Conflict Zones only in the California Nebula around HIP 18390 (BA-A e6, HR-W d1-28, JH-V c2-12); AXCZ bonds phase 1 Scouts 100,000, phase 2 Interceptors 5,000,000, phase 3 Hydra 10,000,000 plus the Hydra bond. Hyperdictions in those nebulae (about 20% if you ever carried a Thargoid Sensor). Tools: dcoh.watch is decommissioned; navbeacon.app currently has only builders; Canonn Maps (map.canonn.tech) for sites; SrvSurvey for Guardian site overlays; AXI wiki and Discord.

**Tips (AXI basic guide).** Drop in, let it scan you, reverse slowly to 1.5 km, heat sink, fire Gauss on the 1.6 s reload until the heart glows; after the heart breaks pips 2-4-0 and boost 3 km away; use the HUD timer (Cyclops shield drops at 1:45, about 7 minutes before enrage); clear the swarm, rearm and repair between hearts; after the last heart two Gauss rounds, boost, kite, finish.

**Dangers.** Lightning, enrage, kamikaze swarms, phasing damage, banked second swarms, caustic cloud, mass lock 40.

**Credits per hour.** GameRant (Jun 2025): up to 100 million/h for the best hunters. App range 20 to 100 million/h, unverified, skill gated.

**Sources (read 2026-12-17).** https://wiki.antixenoinitiative.com/en/builds ; https://wiki.antixenoinitiative.com/en/basic-combat-guide ; https://wiki.antixenoinitiative.com/en/interceptors ; https://wiki.antixenoinitiative.com/en/finding-thargoids ; https://newp.io/axcombat ; https://newp.io/guardian_guide ; https://elite-dangerous.fandom.com/wiki/Thargoid_Interceptor ; https://elite-dangerous.fandom.com/wiki/Thargoid_Scout ; https://elite-dangerous.fandom.com/wiki/Technology_Broker ; https://elite-dangerous.fandom.com/wiki/Guardian_Gauss_Cannon ; https://elite-dangerous.fandom.com/wiki/AX_Conflict_Zone ; https://elite-dangerous.fandom.com/wiki/Hyperdiction ; https://edfieldmanual.com/wiki/Thargoid ; https://forums.frontier.co.uk/threads/information-regarding-ax-combat-bond-reward-revisions.613979/ ; https://ricardosgaming.com/blog/elite-dangerous-guardian-blueprint-farming-guide/ ; https://dcoh.watch/ ; https://navbeacon.app/ ; https://edsy.org/
### 1.9 Trading (loops, rares, bulk hauling, fleet carrier trading)

**What it is.** Buy low, sell high between stations. Four sub-loops: trade loops, rare goods, bulk hauling, and fleet carrier buy orders.

**Who it suits.** Relaxed: bulk hauling with a docking computer is the calmest money in the game. Progress: the fastest low-attention credits once you own a large hauler, now mostly pointed at colonization construction sites (1.10).

**Prerequisites.** Imperial Cutter needs Imperial Navy rank Duke; Federal Corvette needs Rear Admiral. No Odyssey. Engineering: FSD Increased Range G5 plus Mass Manager, and a shield for shielded traders.

**Ships by tier.**

| tier | ship | hull_cost | cargo_t_max | pad | notes | typical_build |
|---|---|---|---|---|---|---|
| budget | Hauler | 52,720 | about 22 | S | starter rares runner | under 1 million (estimate) |
| budget | Type-6 | 1,045,945 | about 114 plus the new class 6 slot | M | 4.4.2.0 slot addition | 3 to 5 million (estimate) |
| budget plus | Type-7 | 17,472,252 | about 310 plus new class 7 and 6 slots | L | 4.4.2.0 added slots, mass 350 to 300 | 25 to 35 million (estimate) |
| mid | Type-8 | 38,453,970 | 406 | M | SCO-optimised, 23 ly stock (fandom) | 50 to 60 million (estimate) |
| mid | Python | 56,978,179 | about 294 | M | can fight back | 80 to 90 million (estimate) |
| meta (no rank) | Type-9 Heavy | 76,555,842 | 790 | L | two class 8 plus one class 7; fits a class 5 shield; 64 t fuel | 110 to 170 million (estimate) |
| meta (rank) | Imperial Cutter | 203,745,220 (fandom table; ship page 208,969,451) | 794 | L | Duke; strongest shields; not SCO-optimised | 350 to 600 million by class 8 core rating (estimate) |
| meta | Panther Clipper Mk II | 301,348,586 | 1,238 | L | only ship for Mk II Cargo Racks (7D 192 t, 8D 384 t); SCO-optimised; 128 t fuel; 8A plant and 8A thrusters cost 162,586,486 each | 400 to 700 million (estimate) |
| comfort | Type-8 (outposts) or Type-9 (hold) | as above | | | Advanced Docking Computer, Supercruise Assist, 6A or 7A scoop, class 5 or 6 shield, SCO drive | as above plus 25,000 |

Module prices used for estimates (fandom): Cargo rack 5E 111,566; 6E 362,591; 7E 1,178,420; 8E 3,829,866; Mk II Cargo Rack 7D 1,958,680 (192 t), 8D 4,929,316 (384 t); Power plant 5A 4,323,699, 6A 12,646,820, 7A 37,940,459, 8A 162,586,490; Thrusters 5A 5,103,953, 6A 16,179,531, 7A 51,289,112, 8A 162,586,486, 8D 6,021,722; Shield 5A 5,103,953, 6A 16,179,531, 6C 1,797,726, 7C 5,698,790.

**What to bring.** Cargo space; a shield; fuel awareness under SCO (fandom example: Krait Mk II about 1,800 t/h under SCO against 93 t/h for a Mandalay).

**Where to go and which tool answers it.**

| question | tool |
|---|---|
| profitable loop near me | Spansh Milk Run ("the most profitable trade loops to fly round and round"); Inara Trade Routes (gated) |
| trade on the way to a destination | Spansh Trade Planner |
| is this price current | newp.io/trade (28 Nov 2026): trust demand of 2,000 to 5,000 or more and data under 30 minutes old; EDDB closed in 2023 |
| rare goods list with allocation, legality, permits | edtools.cc/rares.php; fandom List of Rare Commodities |
| black market and criminal market locations | galaxy map Services filter (Black Market) and the 4.5 Criminal Commodities Market filter |

**Rare goods.** 140 rares, each sold only at its home station with a per-player allocation and a 10 minute cooldown; value peaks about 150 to 200 ly from source. Lave cluster loop (Lave, Leesti, Uszaa, Orrere: Lavian Brandy 36 t allocation, Leestian Evil Juice 42 t, Azure Milk 21 t, Uszaian Tree Grub 14 t, Orrerian Vicious Brew 32 t) with old reports of 1 to 1.2 million per loop (dated, unverified). Rares cannot be stored on fleet carriers. Edmund Mahon pledge: +50% trade bond on rares. Rares suit a budget player; they do not scale.

**Fleet carrier trading (fandom Drake-Class Carrier; newp.io/fc 4 Oct 2026).** Buy and sell orders between 5% and 1,000% of galactic average; one order type per commodity; 2 billion profit cap per commodity; tariffs 0 to 100%; no rares. Three uses: mining depot at the ring (sell platinum to your own buy order, then bulk-sell at a 280,000 station, under 25% of demand per visit); player-market buy orders near hotspots; colonization hauling at scale (boostroom, Sep 2026: about 20,000 Cr/t net). 100,000 Cr per jump, about 68 t tritium per 500 ly empty.

**Tips.**
1. Use a loop planner, not a one-way planner, unless you are moving home.
2. Never buy more than destination demand; about 25% of station demand per visit.
3. Sell at large-pad stations in High or Medium security; Low security and Criminal systems now spawn Enforcers who may pirate valuable cargo (4.5.0.0).
4. Fit a shield; pirates hail and interdict any ship with cargo, then Demand Cargo.
5. Submit to interdictions, boost, high-wake.
6. Keep two ships: a medium-pad Type-8 for outposts and a large hauler for starports.
7. Use SCO for long in-system legs (182,000 ls drops from 11:30 to 5:30 in a class 7 drive).
8. Guides for the Type-6 and Type-7 written before 20 Oct 2026 undercount their slots.

**Dangers.** Interdiction with a full hold; mail slot collisions; overheating under SCO; accidental stolen cargo.

**Credits per hour.** Loop trading in a 790 t ship: tens of millions per hour depending on margin (no stable fetched figure). Steam, Jan 2026: 100 million+/h and "70+ million per run of 15 minutes" in a Panther (anecdote). Colonization deliveries at 100,000 Cr/t pay about 124 million per Panther load (1.10).

**Sources (read 2026-12-17).** https://www.newp.io/trade ; https://www.newp.io/fc ; https://www.newp.io/thirdpartytools ; https://elite-dangerous.fandom.com/wiki/List_of_Rare_Commodities ; https://elite-dangerous.fandom.com/wiki/Drake-Class_Carrier ; https://elite-dangerous.fandom.com/wiki/Imperial_Cutter ; https://elite-dangerous.fandom.com/wiki/Type-9_Heavy ; https://elite-dangerous.fandom.com/wiki/Panther_Clipper_Mk_II ; https://elite-dangerous.fandom.com/wiki/Mk_II_Cargo_Rack ; https://elite-dangerous.fandom.com/wiki/Cargo_Rack ; https://elite-dangerous.fandom.com/wiki/Frame_Shift_Drive_(SCO) ; https://www.spansh.co.uk/ ; https://edtools.cc/rares.php ; https://forums.frontier.co.uk/threads/638771 (Panther cargo debate, 25 Jun 2025) ; https://www.elitedangerous.com/news/updates/4-4-2-0

### 1.10 Colonization hauling (Trailblazers)

**What it is.** Deliver construction commodities to a Colonisation Ship or Space Depot so an Architect's primary port or facility completes. Bulk hauling with a captive buyer and a deadline; the community pays haulers for it. Colonization left beta on 11 Nov 2025 (4.2.2.0); the Trailblazer supply megaships were withdrawn the same day.

**Who it suits.** Both. Relaxed players haul for other Architects with no deadline risk; progress players chain claims and collect weekly Architect payments.

**Prerequisites.** To claim: 25,000,000 Cr for the beacon and the System Colonisation Suite (fitted to all ships). To haul for others: nothing. No Odyssey. Engineering: FSD range only.

**Mechanics.**

| item | value | source |
|---|---|---|
| target system | unpopulated, within 15 ly of an inhabited system; first come first served | official guide, fandom, newp.io |
| claim cost | 25,000,000 Cr | fandom, newp.io |
| beacon deadline | deploy within 24 hours or the claim is revoked | official guide |
| primary port deadline | 4 weeks; fail and the claim is revoked, delivered commodities lost, 3 day lockout | fandom, Steam beta thread |
| Colonisation Ship | 32 landing pads | fandom |
| primary port surcharge | 30% (fandom Coriolis), 20% (newp.io), about 16% (fandom Outpost); expect 15 to 30% | three pages disagree |
| per-commodity variance | up to 5% | fandom, newp.io |
| weekly tick | Thursday 07:00 UTC; facilities and services activate after it | fandom, newp.io |
| construction points | Tier 2 ports cost 3, 3, 5, 7, 9, 12 then +2 each; Tier 3 ports cost 6 then +6 each | fandom orbital table |
| payments | weekly Architect payment scaling with facilities; galactic tax above 5,000,000; 10+ facilities give a ship and outfitting discount | official guide, fandom |
| claim lockout after a primary port completes | Architect-only 30 minutes, then squadron 23.5 hours | fandom |
| scale | 101,862 systems colonised by 16 Feb 2026; 7 billion+ units delivered by Oct 2025 | fandom |

Tonnage by port type: Outpost about 21,000 to 22,000 t as primary, about 18,400 t in an established system; Coriolis 69,000 to 75,000 t as primary (53,000 to 58,000 later; Steam beta sample 53,723); Orbis and Ocellus roughly 3.5 to 4x a Coriolis per commodity (CMM Composite 45,044 t vs 11,261; Steel 56,304 vs 14,076); Asteroid Base Tier 2; Dodec Tier 3 (6 points; 50,000 ARX construction right with one instant build credit, rights temporarily removed from the store in 4.5.0.2). Fandom estimates 28 to 35 Cutter trips (728 t) and 8 to 10 hours for a primary outpost.

Coriolis primary port list (fandom, tonnes): Steel 18,200; CMM Composite 14,200; Aluminium 12,500; Titanium 11,500; Liquid Oxygen 5,000; Water 2,100; Ceramic Composites 1,300; Polymers 1,100; Insulating Membrane 800; Copper 730; Superconductors 350; Food Cartridges 230; Semiconductors 210; Computer Components 200; Fruits and Vegetables 140; Water Purifiers 105; Power Generators 60; Non-Lethal Weapons 25; Medical Diagnostic Equipment 25.

CMM Composite is the bottleneck: produced only by Refinery-economy surface markets (build a Civilian planetary outpost or port on a Rocky body, or on an HMC body plus Refinery Hubs; Major or Pristine reserves add a bonus). Since 21 Aug 2025 the top two economies at a market are not cannibalised by others.

**Ships by tier.**

| tier | ship | hull_cost | cargo_t_max | notes | typical_build |
|---|---|---|---|---|---|
| budget | Type-6 | 1,045,945 | about 114 plus class 6 | small facilities only | 3 to 5 million (estimate) |
| budget plus | Type-7 | 17,472,252 | about 310 plus new slots | large pad only; Colonisation Ships and Depots have large pads | 25 to 35 million (estimate) |
| mid | Type-8 | 38,453,970 | 406 | F.R.E.I.G.H.T. recommends a 400 t Type-8 with docking computer and Supercruise Assist as the entry hauler | 50 to 60 million (estimate) |
| meta | Type-9 Heavy | 76,555,842 | 790 | no rank; class 5 shield | 110 to 170 million (estimate) |
| meta | Imperial Cutter | 203,745,220 | 794 | Duke | 350 to 600 million (estimate) |
| meta | Panther Clipper Mk II | 301,348,586 | 1,238 | Mk II racks; GalNet 29 Oct 3311: "exceeding 1,200 tonnes when fully optimised" | 400 to 700 million (estimate) |
| also listed by fandom | Anaconda 470, Federal Corvette 618, Type-10 534, Corsair 318, Beluga 370 | | | lower cargo per credit | |
| comfort | Panther Clipper Mk II or Type-9 | as above | | Advanced Docking Computer (32-pad megaship docking), Supercruise Assist, 7A scoop, shield; Panther is SCO-optimised, Type-9 and Cutter are not | as above |

**What to bring.** Cargo racks only; fuel (Panther 128 t, Type-9 64 t); docking computer. The exact shopping list comes from the construction UI or a tool.

**Where to go and which tool answers it.**

| question | tool |
|---|---|
| what a site still needs and how many trips | Raven Colonial (build planning, haul tracking, projected economies); EDColony (depot tracking, trips remaining from your loadout); ED Colonisation Planner |
| where to buy the goods nearby | Spansh Colonisation Plotter; Inara (gated); EDMC Station Economies plugin |
| who pays haulers | F.R.E.I.G.H.T. Discord (base 100,000 Cr/t, +5% per 500 ly beyond the first 500); Pilots Trade Network, Operation Ida, System Colonisation Contractors, Project Akivili, Raven Colonial Corporation |
| the bubble's new shape | Elite Dangerous Bubble Tracker; Canonn faction map |

**Tips.**
1. FSS the system before claiming: it reveals slot counts and the primary port slot.
2. Start with an outpost (about 21,000 t), not a Coriolis (69,000 to 75,000 t), unless you have a carrier and friends.
3. Buy from player-built supply hubs along the highways; the Trailblazer megaships are gone.
4. Account for the 5% variance and the surcharge; tools quote nominal figures.
5. Do not over-deliver; surplus is wasted.
6. Build an industrial or refinery economy near your port before chasing CMM Composite elsewhere.
7. Finish before Wednesday night; payments and services switch on at the Thursday 07:00 UTC tick.
8. Primary ports cannot be demolished; delivered commodities are never refunded.
9. For long-range hubs the fleet carrier (25,000 t) is the hauler; the ship is the shuttle.
10. 4.2.2.0 gave construction sites their own government type, so required cargo is no longer illegal there; neighboring stations may still flag some goods.

**Dangers.** Deadline loss of all delivered cargo; pirates interdicting a laden Panther; docking queues at a 32-pad Colonisation Ship.

**Credits per hour.** Paid hauling: a Panther at 100,000 Cr/t is about 124 million per load; a Type-8 about 40 million; with a 15 to 30 minute round trip from a nearby hub that is 250 to 500 million/h gross (derived, unverified). Architect income: weekly payments, no fetched numbers.

**Sources (read 2026-12-17).** https://www.elitedangerous.com/news/system-colonisation-guide (28 Feb 2025) ; https://elite-dangerous.fandom.com/wiki/System_Colonisation ; https://elite-dangerous.fandom.com/wiki/Coriolis ; https://elite-dangerous.fandom.com/wiki/Outpost ; https://www.newp.io/colonisation (14 Nov 2026) ; https://www.elitedangerous.com/news/updates/4-2-2-0 ; https://forums.frontier.co.uk/threads/ed-colonisation-summary-and-tips.637311 ; https://forums.frontier.co.uk/threads/requirements-to-produce-cmm-composites.637152/ ; Steam colonisation beta thread (26 Feb 2025) ; OASIS bubble guide (updated 29 Oct 2025) ; F.R.E.I.G.H.T. Discord (hauling rate) ; https://www.elitedangerous.com/news/galnet/panther-clipper-enters-full-production

### 1.11 Smuggling

**What it is.** Carry illegal or stolen goods into a station unscanned and sell at a black market, or since 4.5.0.0 openly at a Criminal-system market. Tension without combat.

**Who it suits.** Players who want the sneaking loop. Not a credits engine: a 1 Nov 2024 forum thread measured smuggling routes at 3,000 to 4,000 Cr/t against 24,000+ Cr/t for legal trade and 10,000 to 20,000 Cr/t for missions. 4.5.0.2 raised illegal commodity prices in higher security markets by an unpublished amount.

**Prerequisites.** None. The Copperhead is ARX-only until "a few months" after 9 Dec 2026 (massivelyop); the wiki lists 73,249,729 Cr. The old "Shadow Delivery" mission type was removed as too profitable (forum thread 629110); "Special Transport" (illegal delivery, 5 to 20 minutes, newp.io) is the current equivalent.

**Rules that matter (4.5.0.0 notes).** Black market presence: Low Security, all non-criminal markets if a criminal faction exists; Medium Security, only where a criminal faction owns an eligible port; High Security, planetary ports only; Low Criminal, none; Medium Criminal, planetary ports owned by non-criminal factions; High Criminal, present if a non-criminal faction owns a market. Criminal Markets sell illegal goods openly. Anonymous Access is gone; Unconfirmed Bounties clear if you leave undetected; ship notoriety raises scan probability. New modules: Manifest Scan Neutraliser (utility, Copperhead only, hold appears empty to a completed scan), Emissions Sink Stabiliser (optional, Copperhead only, silent running keeps reduced-strength shields), Scanner Scrambler (utility, lengthens scans), Super Low Emissions Powerplant (Merc Gear). Fandom government table: black markets tolerated under Anarchy, Communism, Confederacy, Cooperative, Democracy; suppressed under Corporate, Dictatorship, Feudal, Patronage, Prison Colony, Theocracy.

**Ships by tier.**

| tier | ship | hull_cost | cargo | notes | typical_build |
|---|---|---|---|---|---|
| budget | Adder or Cobra Mk III | 87,808 or 379,718 | small | both on fandom's smuggler list | under 2 million (estimate) |
| budget plus | Diamondback Explorer | 1,894,760 | small | runs cold | 5 to 8 million (estimate) |
| mid | Asp Explorer | 6,661,153 | about 130 | jump range | 12 to 18 million (estimate) |
| mid | Krait Mk II or Python | 45,814,205 or 56,978,179 | 230 or 294 | Python fits outposts and planetary ports | 65 to 90 million (estimate) |
| meta | Copperhead | 73,249,729 listed; ARX only on 2026-12-17 | 88 default, 294 max | 4M 2L hardpoints, 4 utility, boost 411 m/s, two exclusive stealth modules, SCO; silent running reaches 100% heat in about 1:10 stock (fandom) | 110 to 130 million (estimate) |
| meta (cargo) | Type-8 | 38,453,970 | 406 | on fandom's smuggler list | 50 to 60 million (estimate) |
| comfort | Copperhead or Krait Mk II | | | Supercruise Assist, docking computer, two heat sink launchers, A-rated power plant; the Stabiliser removes the shields-off stress | as above |

**Key modules and engineering (fandom Smuggler, Silent Running).** A-rated power plant with Low Emissions (Hera Tani, Etienne Dorn G5); Clean Drive Tuning; Shielded FSD; two heat sink launchers; Scanner Scrambler; Copperhead exclusives. Target hull heat under 20%.

**Procedure.** Drop at the station, request docking at about 7.5 km, silent running (vents closed; shields drop unless you have the Stabiliser), heat sink when a scan starts, through the slot at speed; NPCs do not scan inside the bay. Passive scans resolve at about 200 to 300 m, up to about 500 m with better sensors on the scanner's side. Sell at the black market (about 25% below market, fandom) or openly in a Criminal system.

**Tips.** Outposts and planetary ports have long open approaches; one heat sink per approach; carry no bounty into High Security; keep your home dock in a Criminal system; smuggling earns no Powerplay merits (forum Nov 2024).

**Dangers.** Scan, fine, confiscation; Enforcers; overheating in silent running; High Security response. Status.json shows silent running (Flags bit 10) and overheating (bit 20), and LegalState shows IllegalCargo: see section A.

**Credits per hour.** Pre-4.5: 3,000 to 4,000 Cr/t routes, 10,000 to 20,000 Cr/t missions. Post-4.5.0.2: unpublished.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Smuggler ; https://elite-dangerous.fandom.com/wiki/Silent_Running ; https://elite-dangerous.fandom.com/wiki/Black_Market ; https://elite-dangerous.fandom.com/wiki/Copperhead ; https://www.newp.io/missions (10 Nov 2026) ; https://forums.frontier.co.uk/threads/629110 (1 Nov 2024) ; https://www.elitedangerous.com/news/updates/4-5-0-0 ; https://www.elitedangerous.com/news/updates/4-5-0-2 ; https://massivelyop.com/2026/12/10/elite-dangerous-law-and-disorder-update-brings-sweeping-changes-to-crime-punishment-and-piracy/
### 1.12 Passenger missions (sightseeing, bulk, VIP)

**What it is.** Fit passenger cabins, take Bulk (briefcase icon) or VIP and sightseeing (crown icon) contracts from the Passenger Lounge, fly to the destination or tourist beacon, scan the beacon if asked, return. Robigo Mines to the Sirius Atmospherics beacon at Sothis A5 was the classic stacked run.

**Who it suits.** Relaxed players who like scenic routes (tourist beacons double as tours). Progress players mostly moved on: a September 2025 Steam thread calls them "hardly worth it nowadays" outside evacuation events, and keeps them for materials and faction reputation.

**Prerequisites.** No ranks. Allied standing with the local factions unlocks the better Robigo missions (take reputation as payment until allied). Luxury cabins fit only Saud Kruger hulls (Dolphin, Orca, Beluga). Odyssey not required.

**Cabins (EDCD coriolis-data, Cr).**

| class | type | passengers | cost_cr |
|---|---|---|---|
| 2E | Economy | 2 | 4,312 |
| 3E | Economy | 4 | 8,657 |
| 4E | Economy | 8 | 18,954 |
| 5E | Economy | 16 | 34,954 |
| 6E | Economy | 32 | 61,410 |
| 3D | Business | 3 | 26,705 |
| 4D | Business | 6 | 56,862 |
| 5D | Business | 10 | 92,362 |
| 6D | Business | 16 | 184,232 |
| 4C | First | 3 | 170,586 |
| 5C | First | 6 | 340,526 |
| 6C | First | 12 | 552,698 |
| 5B | Luxury (Saud Kruger only) | 4 | 1,658,095 |
| 6B | Luxury (Saud Kruger only) | 8 | 4,974,287 |

A passenger accepts their class or better. Some demand no hull damage, no combat zones, sightseeing stops or luxury. VIPs may ask to change destination near the end; refusing does not change the pay. The Lynx Highliner's Mk II cabins hold 1.5x the passengers per class (fandom Lynx page; no luxury cabins).

**The Robigo run (forum primer, 3 Jan 2022).** Python with an A-rated FSD (Increased Range, Mass Manager), everything else D-rated and light, smallest D shield, no weapons, no cargo racks; business cabins plus one or two small first class cabins (criminal kingpins travel first or business and do not share). Robigo Mines to Sothis must plot as 2 jumps. No scoop: buy fuel first on every landing. Target Sothis A5; within 1,000 ls the Sirius Atmospherics beacon appears; drop, target it, the scan completes, fly back. Hauser's Reach scans, Robigo Mines (outpost) does not; large ships cannot use Robigo Mines. Old payouts: 25 to 30 million per 12 minute trip (2019), 100 to 120 million per hour (Aug 2020), 24 million per 15 minutes from Hauser's Reach in an Anaconda (2018).

**Status in 2025 to 2026.** Colonization added many destination systems, diluting the Robigo pool (Steam, Sep 2025); some players run identical VIP boards from colonised systems near Robigo and Ceos. Evacuation events paid up to 250 million per run for rescue passengers (Nov 2024 anecdote). Law & Disorder changes the risk model: the HUD shows whether illegal passengers are aboard, ships passively scan each other's UCB and notoriety state, anonymous access is gone and stations identify you before docking. How this affects the unscanned outpost loop is not covered by any fetched page.

**Ships by tier.**

| tier | ship | hull_cost | pad | notes | typical_build |
|---|---|---|---|---|---|
| budget | Dolphin | 1,337,330 | S | luxury capable, class 5 scoop, lands anywhere | 5 to 10 million (estimate) |
| mid | Python | 56,978,179 | M | the Robigo standard; internals 6,6,6,5,5,4,3,3,2,1; two-jump Robigo range when engineered | 70 to 90 million with cabins (estimate) |
| mid (luxury) | Orca | 48,539,887 | L | luxury cabins, class 6 scoop, no outposts | about 70 million (estimate) |
| mid (volume) | Lynx Highliner | 69,289,470 (ship page) or 60,801,508 (SCO page) | M | 225 passengers; reserved cabins 2 x class 6 and 1 x class 5 plus internals 6,5,4,4,3,2,1; credits since 28 Apr 2026 | about 90 million (estimate) |
| meta (capacity) | Beluga Liner | 84,532,780 | L | luxury, 12 internals (6,6,6,6,5,5,4,3,3,3,3,1), about 35 ly engineered (roguey) | 120 million and up (estimate) |
| meta (range) | Anaconda | 146,969,451 | L | 14 internals, about 60 ly engineered (roguey) | about 250 million (estimate) |
| comfort | Dolphin or Orca | as above | | Supercruise Assist, Advanced Docking Computer (a pad bump can cancel missions), shields, 5A or 6A scoop, SCO drive for the 9,000 to 25,000 ls Sirius stations | as above plus 25,000 |

**What to bring.** Cabins matched to the board, docking computer, fuel bought on landing, 2 to 3 ECMs for evacuation runs, no weapons. No SRV or suits.

**Where to go and tools.** Robigo Mines to Sothis A5; Ceos and Sothis for Federation rank; any allied Tourism or high-population system for luxury tours. Tourist beacon list: fandom Tourist Beacon page (over 700 beacons, 0001 to 0749 plus series), Canonn Repository of Beacons, EDTools beacon list.

**Tips.**
1. Reach Allied with every Robigo Mines faction first, taking reputation as payment.
2. Plot Robigo to Sothis as exactly two jumps; three means the build is too heavy.
3. Buy fuel before anything else on every landing.
4. Never carry wanted passengers out of a high-security station; outposts do not scan.
5. Carry a docking computer.
6. Sightseeing tours stack; passengers want the beacon scanned, not a landing.
7. Since colonization, check colonised systems near Robigo and Ceos for identical VIP boards.
8. During evacuations the rescue runs out-pay everything else (anecdote).
9. After Law & Disorder, watch the HUD "illegal passengers aboard" flag and ship notoriety before docking anywhere with security.

**Dangers.** Interdictions by bounty hunters when carrying criminals (submit, boost, jump); mission cancellation on scans; Tier 3 means surrender and prison under 4.5; hull damage demands; ring collisions at Robigo Mines.

**Credits per hour.** No fetched 2025 or 2026 Robigo figure. Pre-2021: 20 to 40 million/h unoptimised, 100 to 120 million/h optimised Python. All current numbers unverified.

**Sources (read 2026-12-17).** https://forums.frontier.co.uk/threads/robigo-mines-the-robigo-run-a-beginners-primer-wall-o-text-version.596913/ ; https://steamcommunity.com/app/359320/discussions/0/595158831570596625/ (Sep 2025) ; https://steamcommunity.com/app/359320/discussions/0/3008927444661551958/ ; https://steamcommunity.com/app/359320/discussions/0/2918850377447638989/ ; https://steamcommunity.com/app/359320/discussions/0/4638239892706528505/ (Nov 2024) ; https://roguey.co.uk/elite-dangerous/help/passenger-missions ; coriolis-data economy_passenger_cabin.json, business_passenger_cabin.json, first_passenger_cabin.json, luxury_passenger_cabin.json ; https://elite-dangerous.fandom.com/wiki/Tourist_Beacon ; https://elite-dangerous.fandom.com/wiki/Lynx_Highliner

### 1.13 Powerplay 2.0

**What it is.** Pledge to one of twelve Powers, earn merits through almost any activity in the right systems, climb 100 ranks for modules, credits, material packages and cosmetics, and tilt the weekly control of systems (Reinforcement, Undermining, Acquisition). Relaunched with Ascendancy on 31 Oct 2024 (date from an Inara snippet, unverified); 4.5.0.1 added a pledge-change cooldown (3 days the first time, then 1 week).

**Who it suits.** Both. Relaxed: pledge once and let normal play (mining, bounties, trade, exploration sales) in your Power's systems accumulate merits; no inactivity decay, no spending. Progress: the first Power module at rank 34 and up to twelve modules by rank 97 (fandom unlock matrix).

**Prerequisites.** Any ship. Rank 0 until five weekly assignments are complete, then rank catches up to merits.

**Mechanics (fandom Powerplay; flcsheets guide; justabout guide).**
- Ranks: rank 2 at 2,000 merits, 3 at 5,000, 4 at 9,000, 5 at 15,000, then +8,000 per rank (rank 10 at 55,000, 50 at 375,000, 100 at 775,000). Merits never decay; defecting resets them.
- Weekly tick Thursday (07:00 UTC per forum snippets, unverified).
- System states: Uncontrolled, Expansion (Acquisition race), Contested, Exploited (holds only within 20 ly of a Fortified or 30 ly of a Stronghold system), Fortified, Stronghold (Stronghold Carriers sell Power modules to pledged pilots). Reinforcement raises a system by at most one level per cycle; Undermining lowers it by at most one.
- Merit modifiers (fandom): reinforcement -20% to +30% dynamic, undermining +15% static, acquisition 0%. Control score decays to a 25% floor. Galaxy map markers since 2 Dec 2025: up to 3 per Power, +25% merits for undermining and +35% for reinforcement in marked systems; weekly tiered bonuses of 20,000 / 10,000 / 5,000 merits by undermining percentile; Power Conflict Zones spawn in marked systems and are visible system-wide.
- Rank benefits (fandom): rebuy reduction in your own territory -20% at rank 2, -40% at 8, -60% at 17, -80% at 27, -100% at 36; first Power module at 34, further modules at 39, 44, 50, 57, 63, 70, 76, 83, 88, 91, 97; weekly care packages (expire after 30 days since 11 Nov 2025, excess materials converted to credits).
- Exploits closed: on-foot data merits re-enabled Nov 2025 after a June 2025 exploit; escape pod merits still suspended; rare goods merits re-enabled Apr 2025; trade merits fixed to pay as intended in Dec 2025; PvP kills pay merits since Feb 2026.

**Powers and benefits (fandom Powerplay benefits table, read 2026-12-17; flcsheets agrees except where noted).**

| power | allegiance | hq | benefits in own territory |
|---|---|---|---|
| Aisling Duval | Empire | Cubeo | +100% minor faction reputation gain, +200% search and rescue payout |
| Archon Delaine | Independent | Harma | +30% black market profits, -100% bounty value placed on you in Power territory |
| Arissa Lavigny-Duval | Empire | Kamadhenu | +100% bounty payout, -30% weapon module cost |
| Denton Patreus | Empire | Eotienses | +80% bounty payout, -90% rearm, -40% weapon module cost |
| Edmund Mahon | Alliance | Gateway | +100% reputation gain, +50% trade bond on rare goods, +25% trade bond on sales |
| Felicia Winters | Federation | Rhea | +60% food and medicine profits, +100% reputation gain, +100% salvage profits |
| Jerome Archer | Federation | Nanomam | +100% bounty payout, -30% weapon module cost |
| Li Yong-Rui | Independent | Lembava | +100% exploration data sales, -100% rearm, refuel and repair, +25% trade bond on sales |
| Nakato Kaine | Alliance | Tionisla | +50% mining profits, +150% reputation gain, +120% search and rescue payout |
| Pranav Antal | Independent | Polevnic | +150% reputation gain, +30% organics data sales (flcsheets says +50%), +50% technology profits |
| Yuri Grom | Independent | Clayakarma | +60% bounty payout, +15% exploration data sales, +15% trade bond, -30% weapon module cost |
| Zemina Torval | Empire | Synteini | +45% mining profits, +50% Imperial Slaves profits, +20% trade bond on sales |

Zachary Hudson is no longer a Power. Every Power grants a 100% rebuy reduction when killed in own territory at rank 36 and above.

**Power module unlock rank (fandom Power Module Unlock Matrix, read 2026-12-17).** Every Power unlocks all twelve modules; the rank differs per Power.

| module | Aisling | Delaine | ALD | Patreus | Mahon | Winters | Archer | LYR | Kaine | Antal | Grom | Torval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Advanced Plasma Accelerator | 44 | 57 | 39 | 34 | 76 | 83 | 70 | 97 | 83 | 97 | 44 | 39 |
| Concord Cannon | 63 | 88 | 76 | 83 | 39 | 50 | 63 | 50 | 34 | 70 | 88 | 97 |
| Containment Missile | 76 | 39 | 83 | 63 | 63 | 70 | 44 | 70 | 63 | 44 | 34 | 57 |
| Cytoscrambler | 97 | 34 | 88 | 97 | 97 | 97 | 76 | 88 | 91 | 76 | 97 | 88 |
| Enforcer Cannon | 83 | 76 | 57 | 76 | 50 | 76 | 50 | 39 | 57 | 34 | 50 | 70 |
| Imperial Hammer | 39 | 91 | 34 | 44 | 88 | 88 | 88 | 76 | 76 | 91 | 76 | 44 |
| Mining Lance | 50 | 70 | 44 | 39 | 83 | 91 | 97 | 83 | 97 | 57 | 91 | 34 |
| Pacifier Frag-Cannon | 91 | 44 | 97 | 88 | 91 | 39 | 34 | 91 | 88 | 83 | 57 | 76 |
| Pack-Hound | 70 | 63 | 63 | 57 | 44 | 63 | 57 | 34 | 44 | 39 | 39 | 63 |
| Prismatic Shield | 34 | 83 | 50 | 50 | 57 | 57 | 83 | 63 | 70 | 88 | 70 | 50 |
| Pulse Disruptor | 88 | 50 | 91 | 91 | 70 | 34 | 39 | 57 | 50 | 50 | 63 | 91 |
| Retributor | 57 | 97 | 70 | 70 | 34 | 44 | 91 | 44 | 39 | 63 | 83 | 83 |

Prismatic Shield Generator prices (roguey, coriolis-data): 5A 7,655,930; 6A 24,269,300; 7A 76,933,670; 8A 243,879,730 Cr; about 20% more shielding than a standard A-rated generator at roughly double the mass. Power modules take the ordinary engineer blueprints of their module class per coriolis-data (in-game confirmation not fetched).

**Best merit activities (community figures, late 2024 to 2025, all unverified).**

| activity | where | merit_rate_reported | notes |
|---|---|---|---|
| rare goods and high-value commodities into Acquisition systems | sell at a Power Contact or market in the system being acquired; hand in within 20 or 30 ly of a Fortified or Stronghold system | 6,000 to 20,000+ per hour; about 32 merits per tonne of ordinary commodities (Dec 2024) | the benchmark Frontier balanced others against; Mahon +50% on rares; fixed to pay as intended Dec 2025 |
| platinum mining sold in your own Fortified or Stronghold systems | metallic ring hotspots in own territory | 40,000 to 75,000 per hour claims (Dec 2024, Jan 2025) | calmest merit earner; Torval +45% and Kaine +50% mining profits |
| bounty hunting in own or hostile systems; Power Conflict Zones | High or Haz RES in Power systems; Power CZs in marked systems | 100 to 400 merits per kill at a HazRES, about 8,000 per hour; Power CZ about 10,000 per hour (65 to 150 per kill) | +100% bounties with ALD or Archer; do not shoot unpledged bounty hunters near Stronghold Carriers (notoriety, ATR) |
| exploration data and exobiology sales in Power systems | Universal Cartographics and Vista Genomics in own or target systems | merits per body (WW, ELW, AW weighted); hand in system by system | Li Yong-Rui +100% exploration data; Antal +30% organics |
| weekly assignments | Powerplay panel: deliver Power commodities, hack holoscreens with recon limpets, scan wakes and ships | "a rank or two per week" early; scans 5 to 20 each | five completions required before ranks start |
| on-foot settlement work | data downloads and uploads, Power commodity collection, settlement reboot (1,200 merits Reinforcement, 1,800 Acquisition) | about 400 merits per settlement for four data items | turn alarms off first; prefer anarchy (now Criminal) controlled settlements |
| Operations in Powerplay mode | matchmade co-op scenarios since 1 Jul 2026 | not fetched | undermines a chosen Power |
| undermining Stronghold Carriers | wing activity: capacitors, turrets, pledged ships, escape pods | about 10,000 per hour (Nov 2024, later reduced) | not for relaxed solo |

**Ships.** Rares and commodities: Type-8 (medium pad) or Panther Clipper Mk II, comfort Type-8 with Supercruise Assist and docking computer, heat sinks for Stronghold approaches (you can be scanned and attacked on approach to hostile Stronghold starports). Combat: as 1.6. Mining: as 1.1. Couriers: Mandalay or Cobra Mk V.

**Where to go and tools.** Galaxy map Powerplay overlay (state, markers, Stronghold range circles); the Powerplay panel lists targets; Inara Powerplay pages (gated this session); flcsheets.azurewebsites.net guide.

**Tips.** Pick the Power by perk and module order, not lore; check the 20 and 30 ly ranges before spending a week on an acquisition; sell in the target system, not at home; keep a clean ship for Stronghold visits; Power CZ bonds redeem at that Power's Stronghold Carrier; the pledge cooldown means switching is now a week-long decision.

**Dangers.** Opposing Power NPCs interdict pledged pilots in contested space (submit, boost, jump); Stronghold approach scans; notoriety from shooting unpledged ships.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Powerplay ; https://elite-dangerous.fandom.com/wiki/Merits ; https://flcsheets.azurewebsites.net/Guide ; https://justabout.com/elite-dangerous/37813/an-elite-dangerous-powerplay-20-guide-and-review-created-by-veteran-players ; https://steamcommunity.com/app/359320/discussions/0/592887423803896219 (Jan 2025) ; https://steamcommunity.com/app/359320/discussions/0/4638238788729001592 ; https://steamcommunity.com/app/359320/discussions/0/537714481030034263 ; https://roguey.co.uk/elite-dangerous/equipment/internal/prismatic-shield-generator/ ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/internal/pristmatic_shield_generator.json ; https://joinkult.gg/games/elite-dangerous/patches/elite-dangerous-caspian-explorer-update-11d07c95 ; https://joinkult.gg/games/elite-dangerous/patches/elite-dangerous-dodec-update-3a8ea266 ; https://www.elitedangerous.com/news/updates/4-5-0-1

### 1.14 Mission running (massacre stacking, wing missions, couriers)

**What it is.** Contracts from the station Mission Board and on-foot terminals. The earner is pirate massacre stacking: up to 20 kill missions from several issuing factions that all target the same pirate faction, so one kill advances several missions.

**Who it suits.** Relaxed: courier and data delivery (5 to 10 minutes, no cargo), cargo delivery (5 to 20 minutes), rescue passenger runs (3 to 5 minutes), single massacre missions at threat 2 to 3 signal sources. Progress: 20-mission stacks for hundreds of millions per stack.

**Prerequisites.** None for couriers. High-paying massacre missions need reputation up to Allied with the issuing factions; combat rank raises the pay tier (PTN).

**Mission types and timings (newp.io Missions, 10 Nov 2026; fandom Mission Board).** Pirate Massacre (2 to 81 targets, 8 to 90 minutes); Assassination (specific pirate, often engineered and escorted, 10 to 40 minutes); Courier and data (5 to 10 minutes); Cargo delivery (partial completion at 50% delivered); Salvage and Liberate (10 to 20 minutes); Passenger (rescue 3 to 5 minutes). Three reward packages per mission (credits, or less credits with materials, commodities, reputation or influence). Missions fail on ship destruction except couriers, which survive if you wore an Odyssey suit. Boards refresh every 10 minutes. 4.5.0.1 added a "Wanted In Destination" icon on mission boards.

**Massacre stacking rules (newp.io; edfieldmanual, 4 Oct 2026; forum 20 Jan 2021; PTN).**
- A kill counts for every active mission from a different issuing faction that targets the same target faction; two missions from the same issuer complete one at a time.
- Hold up to 20 missions from 3 or 4 or more factions, ideally from all stations of the systems bordering the target; include a few high-tier missions (about 40 million for 30 kills in 2021) because easy kills complete them too.
- Enter only threat 2 or 3 mission signal sources; test that the first kill moves every counter in the Transactions panel; unwind before the earliest deadline.
- Team (wing) missions must be shared through the Team interface and accepted by each member; every member gets full payment. PTN: sharers must be docked where the missions were gathered; buying or selling massacre missions can lead to a ban.
- 4.5.0.0 adjusted legal Massacre and Assassination missions to suppress crimes; you still need WANTED before firing.

**Payouts (PTN AFK guide, undated).** At full reputation most pirate massacre missions pay about 10 to 25 million below Expert, 15 to 30 million below Dangerous, 20 to 39 million above Dangerous; a 20-mission stack totals 200 to 700 million per Commander; 20 to 40 pirates per hour AFK in a 700 million Type-10 with rebuys of about 36 million. ED PvE wiki: up to about 500,000 per mission per kill, so a perfect stack is up to 10 million per kill. Boostroom (Sep 2026) uses an 80 million mission as an example and says no guaranteed Cr/h exists.

**Systems named by sources (unverified today).** PTN: target Anana Brotherhood, gather at Ahayan, Puneith and HIP 90112, kill at Anana 3 RES [Low]; alternatives Qi Yomisii and HIP 105439. ED PvE wiki: Albardhas and Tjindjin. Forum 2021: Ngalinn and Mainani. PTN's "40% bonus at Laksak" conflicts with the 4.5 rule of no local bounty bonus; outdated.

**Ships.** Courier: Cobra Mk V (1,989,461; 17.87 ly stock; SCO) or Mandalay (17,639,220). Massacre: tiers from 1.6; PTN's AFK method uses a Type-10 (124,755,342) with turreted lasers and a fighter bay, about 700 million fitted. Comfort: Corsair (318 t max cargo doubles as a delivery hauler) with Supercruise Assist and docking computer.

**What to bring.** Ammo synthesis, AFMU, point defence (limpet-firing pirates drain it), a spreadsheet or tracker of issuer and target factions. Couriers: keep an Odyssey suit on so missions survive a rebuy.

**Where to go and tools.** Mission boards in systems adjacent to one with a pirate (now Criminal) faction; galaxy map 4.5 Criminal system filter; BGS state tools (elitebgs.app had no data in Oct 2026); Inara (gated).

**Tips.** Spread 20 missions over as many issuers as possible; include a few high-tier ones; threat 2 to 3 signals only; verify the first kill; scan before firing and check the mission-target marker; never accept more than the earliest timer allows; mercenary ship missions can demand 100+ kills and one big one can beat a stack of same-faction ones; avoid USS detours on mercenary missions (an alternate objective resets the counter).

**Dangers.** Similarly named target factions, clean targets, high-threat wings, deadlines, hostile reputation with the target faction; supply missions can spawn large engineered hunters.

**Credits per hour.** 2021 forum: 100 million/h plus bounties active; PTN 200 to 700 million per stack; app range for active solo stacking 50 to 150 million/h, unverified.

**Sources (read 2026-12-17).** https://newp.io/missions ; https://newp.io/faction ; https://edfieldmanual.com/wiki/Massacre_Missions ; https://forums.frontier.co.uk/threads/massacre-stacking-improved-very-quick-way-to-make-credits.563662/ ; https://pilotstradenetwork.com/guides/afk-laser-disco/ ; https://sites.google.com/view/ed-pve-combat/making-money ; https://elite-dangerous.fandom.com/wiki/Mission_Board ; https://elite-dangerous.fandom.com/wiki/Mercenary ; https://elite-dangerous.fandom.com/wiki/Redeployment ; https://www.elitedangerous.com/news/updates/4-5-0-1

### 1.15 Piracy against NPCs (basics)

**What it is.** Interdict an NPC trader, scan its manifest, make it drop cargo (Demand Cargo since 4.5.0.0, hatch breaker limpets, or shooting the hatch), collect, and sell the stolen goods at a black market or a Criminal-system market.

**Who it suits.** Combat with a purpose, low credits per hour. Fandom rates it Risk Very High, Reward Medium, Time Investment Small.

**Prerequisites.** None. Engineering helps (G5 hatch breakers: Marsha Hicks, The Sarge, Tiana Fortune; G5 manifest scanner: Tiana Fortune, Etienne Dorn; G5 interdictor: Mel Brandon).

**Law & Disorder rules.** Demand Cargo (low, medium, high value) in the contacts panel; success scales with value demanded, threat level, ship notoriety and honour; a manifest scan first yields better goods. Crimes create an Unconfirmed Bounty that clears if you leave unscanned. Notoriety sticks to the ship; Record Cleaners in Medium or High Criminal systems remove it. Enforcers in Criminal systems pursue only crimes against their own faction. Interdicting a clean ship is a fine.

**Ships by tier (fandom Pirate page list plus prices).**

| tier | ship | hull_cost | notes | typical_build |
|---|---|---|---|---|
| budget | Cobra Mk III | 379,718 | catches Type-6 and Hauler NPCs | 2 to 4 million (estimate) |
| budget plus | Asp Explorer | 6,661,153 | internals for interdictor, hatch breaker, collectors, cargo | 10 to 20 million (estimate) |
| mid | Krait Mk II | 45,814,205 | fandom: "good for piracy"; seekers plus lasers to disable drives | 70 to 90 million (estimate) |
| mid | Python or Python Mk II | 56,978,179 or 67,527,361 | cargo and firepower | 85 to 110 million (estimate) |
| meta | Copperhead | 73,249,729 listed; ARX only | fandom: "recommended for piracy and smuggling"; boost 411 m/s; 4M 2L | 110 to 140 million (estimate) |
| meta (large) | Corsair, Anaconda, Cutter, Corvette | 79,304,750; 146,969,451; 203,745,220; 180,327,022 | navy ranks for Cutter and Corvette | 150 to 600 million (estimate) |
| comfort | Krait Mk II | as above | docking computer, bi-weave shield, collectors, Supercruise Assist; NPCs barely resist interdictions | as above |

**Key modules (fandom).** FSD Interdictor (tether 3 to 16 s by class and rating); Manifest Scanner (class 0, 13,544 to 1,097,095 Cr, 2 to 4 km, 10 s); Hatch Breaker controller (limpets 300 m/s, unshielded holds only; 1A 9,600; 3A 86,400; 5A 777,600; 7A 6,998,400; countered by point defence, ECM, or a target above 300 m/s); Collector controllers (targeted collectors ignore point defence; they will not pick up your own lost cargo); cargo racks; fandom now calls the FSD Destabiliser Mine Launcher and Scanner Scrambler "essential"; Wake Scanner to follow targets.

**What to bring.** Hatch breaker and collector limpets (101 Cr each), 100 to 200 t empty cargo, a Criminal-system home dock, heat sinks for the sell run.

**Where to go.** Shipping lanes outside the No Fire Zone of wealthy starports and outposts (NPC cargo reflects the station economy and can include rares); Criminal systems (no security, no bounty for crimes against non-local factions); miners leaving icy rings with LTDs or Void Opals; pirate missions on boards. Tools: Spansh Stations search (economy, government); Inara (gated).

**Procedure.** Interdict from behind within tether range; manifest scan; Demand Cargo; if refused, drop shields then hatch-break or shoot the Cargo Hatch and stop once cargo ejects at about 75 to 80% hatch health; disable drives with seekers if the target runs; collect; sell at a black market (about -25%) or in a Criminal system.

**Tips.** Pick slow small traders; launch hatch breakers when the target's point defence faces away; keep your last dock in a Criminal system; use a Record Cleaner before returning to lawful space; leave unseen so UCBs vanish; rares fence poorly.

**Dangers.** Security above Low; NPC wings (a Sidewinder may be escorted by an Anaconda); accidental illegal salvage; interdiction damage.

**Credits per hour.** Forum Feb 2021: about 9 million/h with ideal markets and a carrier, about 2 million/h average, before the black market cut. Post-4.5: unpublished; expect well below mining.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Pirate ; https://elite-dangerous.fandom.com/wiki/Hatch_Breaker_Limpet_Controller ; https://elite-dangerous.fandom.com/wiki/Manifest_Scanner ; https://elite-dangerous.fandom.com/wiki/Frame_Shift_Drive_Interdictor ; https://elite-dangerous.fandom.com/wiki/Collector_Limpet_Controller ; https://forums.frontier.co.uk/threads/npc-piracy-payouts.565953/ (24 Feb 2021) ; https://steamcommunity.com/app/359320/discussions/0/5311389137856600515 (Sep 2020) ; https://www.elitedangerous.com/news/updates/4-5-0-0
### 1.16 On-foot Odyssey (settlement raids, data theft, covert theft, suits)

**What it is.** Walk into settlements with a suit and handheld weapons: steal data from ports, loot containers, restore power, clear raiders, or fight in ground conflict zones (1.7.2). Mission pay is lower than ship work; the draw is materials, suit and weapon progress, Mercenary and Exobiologist ranks, and faction reputation.

**Who it suits.** Players who like the shooter and stealth loop. Progress players use restore-power missions for Odyssey goods and High intensity ground CZs for credits.

**Prerequisites.** Odyssey. Maverick suit for cutting and looting, Dominator for fights, Artemis for exobiology (1.5). No ranks.

**Suits (fandom; Steam 2021 thread; joinkult notes).**

| suit | tools | strengths | use |
|---|---|---|---|
| Flight Suit | none | default | nothing |
| Maverick | Arc Cutter, Energylink, Profile Analyser | largest backpack | raiding, looting, theft; the one "must have" |
| Artemis | Genetic Sampler, Energylink, Profile Analyser | light; sampler range raised to 750 m (Sep 2025) | exobiology |
| Dominator | Energylink, Profile Analyser | second primary weapon, more grenades, smallest backpack | combat; 150,000 Cr; upgrades G2 600,000, G3 2,250,000, G4 4,500,000, G5 7,500,000 plus materials (1.7.2) |

Suit mods worth having: Improved Battery Capacity (Artemis and Dominator), Night Vision (exobiology), Damage Resistance and Faster Shield Regen (Dominator). Shield regen mods are wasted on an Artemis.

**Weapons (fandom Handheld Weapon; 1.7.2 table).** Eleven weapons in kinetic (Karma P-15, AR-50, C-44, L-6), plasma (Manticore Tormentor, Intimidator, Oppressor, Executioner) and laser (TK Zenith, Aphelion, Eclipse) families. Kinetic for armour, laser for shields, plasma roughly even; the Executioner and the Tormentor one-shot unshielded targets. Suppressed plasma weapons for stealth (Steam, Nov 2024).

**Settlement anatomy (gamepretty; Steam threads).** Buildings: CMD (command; SEC room holds the alarm panel; OPR room disables turrets and anti-air), PWR (power center; the console turns site power off; alarms live here at small and mining sites), IND (alarms at industrial sites), EXT, HAB. Data terminals list facilities and mark mission-critical data ports. Power takes about 2 minutes to go down and the AI tries to restart the reactor. Nine states: active, abandoned, war, damaged, online, online damaged, offline, offline damaged, conflict zone.

**Quiet approach (gamepretty; Steam 2021 and 2023).**
1. Disable alarms first (console authorisation level reports vary from 1 to 3; verify in game).
2. Clone profiles with the Profile Analyser (level 1, then 2, then 3; level 3 opens everything); being scanned while holding a cloned profile makes NPCs react; remove it through the item wheel.
3. E-Breach hacks panels but is illegal if you are scanned carrying it.
4. Energylink in overload mode kills silently at contact range; murder in a lawful settlement.
5. Guards scan every 5 to 20 minutes; stand still, holster often. Being shot usually means contraband, a refused scan, a drawn weapon or an existing bounty.
6. Cut power only when you do not need downloads ("Never turn off power when you need to download data"). If the alarm is on when power drops, a Viper of commandos arrives.
7. Workers go yellow when they see a body.
8. Apex cannot be called during an alarm until you are 400 m away; send your ship to orbit or keep an SRV close.

**Data theft and covert missions.** Downloading at a data port is slow and NPCs register a crime if they see you; covert theft and covert heist fail if the alarm is ever triggered; heists need alarms off because the sample containers trigger them. Six covert missions unlock engineer Terra Velasquez (count disputed, unverified). Powerplay "classified data" sits at data consoles after alarms are off.

**Missions that pay for a solo player (2024 to 2026 reports).**

| mission | pay or benefit | notes |
|---|---|---|
| High intensity ground CZ | 10 to 20 million per fight, about every 15 minutes | needs G3 gear (1.7.2) |
| restore power (Civil Unrest or Infrastructure Failure systems) | low credits; best source of Odyssey goods (suit schematics, power regulators) and materials; level 3 clearance and a regulator given | no guards; abandoning keeps the regulator at a reputation loss and 100,000 Cr fine (unverified) |
| salvage | safest | |
| settlement raid or clear raiders | medium | can be done from the ship or SRV |
| on-foot massacre and safeguard | rank, not credits | |
| sabotage and heist | no fetched figures | |

Reputation: Winters, Kaine, Antal, Aisling and Mahon pledges add +100 to +150% minor faction reputation in their space, the fastest way to turn on-foot missions into standing. Local mission providers can be negotiated with for up to double rewards (fandom Mercenary).

**Materials.** Assets (chemicals, circuits, tech), Goods, Data; mostly from settlements, some from crash and impact sites. Example farming area: Iah Bulu (Arai's Mine, Bhule Engineering Hub, Mitchell Resort). Excess Odyssey materials convert to credits at 2,000 / 4,000 / 8,000 / 16,000 / 32,000 Cr for Grade 1 to 5 (Dodec update). Track needs with ED Odyssey Materials Helper (reads journals, computes upgrade needs, EDSY wishlist import). Ship raw materials are better farmed in Horizons mode at volcanic sites and brain trees.

**Ships.** Budget Cobra Mk V (1,989,461) or Dolphin (1,337,330); mid Mandalay (17,639,220, SCO) or Python; comfort Mandalay or Krait Phantom with docking computer, Supercruise Assist, planetary approach suite, shields and an SRV bay. Apex shuttles work between sites.

**What to bring.** Energy cells, medkits, E-Breaches (manually added to the backpack), a suppressed weapon, Maverick for cutting.

**Where to go.** Galaxy map Powerplay filter for Undermining and Acquisition systems; mission boards in Civil Unrest or Infrastructure Failure systems for restore-power; Criminal-faction settlements for no bounties.

**Dangers.** Fines and bounties at lawful settlements; scans while carrying illegal data; Omnipol response; turrets.

**Credits per hour.** Odyssey missions are widely described as lower than ship activities; ground CZs are the exception (10 to 30 million/h at High).

**Sources (read 2026-12-17).** https://gamepretty.com/elite-dangerous-how-to-raid-stealth-settlements-on-foot-solo-odyssey/ ; https://steamcommunity.com/app/359320/discussions/0/3129415222180429066 ; https://steamcommunity.com/app/359320/discussions/0/3826413307960639736 ; https://steamcommunity.com/app/359320/discussions/0/4638239688793112392 ; https://magicgameworld.com/?p=50135 ; https://www.pcgamesn.com/elite-dangerous/odyssey-settlements ; https://sites.google.com/view/elite-materials/collection/odyssey-loot ; https://github.com/jixxed/ed-odyssey-materials-helper ; https://elite-dangerous.fandom.com/wiki/Dominator_Suit ; https://elite-dangerous.fandom.com/wiki/Handheld_Weapon ; https://elite-dangerous.fandom.com/wiki/Mercenary ; https://joinkult.gg/games/elite-dangerous/patches/elite-dangerous-dodec-update-3a8ea266

### 1.17 Fleet carrier ownership

**What it is.** The Drake-Class Carrier: 5,000,000,000 Cr, 16 pads (8 L, 4 M, 4 S), 25,000 t capacity, 1,000 t tritium tank, 500 ly jumps, persistent in all modes. The Javelin-Class Squadron Carrier (25 billion, squadron-owned, 32 pads, 60,000 t) arrived with Vanguards in Aug 2025.

**Who it suits.** Solo players who want a home that follows them: store every ship, sell exploration and exobiology data in deep space, refuel and repair out there. Not for a relaxed player who dislikes a weekly bill and tritium logistics ("a second job", Steam).

**Prerequisites.** 5 billion plus a reserve (Steam advice: 1 billion in the bank, or 6.5 to 8 billion total for services and a year of upkeep). Buy at a station with a Carrier Construction Dock. Odyssey for the concourse services. One per Commander.

**Costs (fandom Drake-Class Carrier).** Core upkeep 5,000,000 per week (Bridge Crew, Commodity Trading, Tritium Depot); 100,000 Cr per jump; upkeep deducted Thursday 07:00 UTC; debt over 250,000,000 gives one week before automatic decommissioning.

| service | install_cr | weekly_active_cr | weekly_suspended_cr | cargo_used_t |
|---|---|---|---|---|
| Refuel Station | 40,000,000 | 1,500,000 | 750,000 | 500 |
| Repair Crews | 50,000,000 | 1,500,000 | 750,000 | 180 |
| Armoury | 95,000,000 | 1,500,000 | 750,000 | 250 |
| Redemption Office | 150,000,000 | 1,850,000 | 850,000 | 100 |
| Shipyard | 250,000,000 | 6,500,000 | 1,800,000 | 3,000 |
| Outfitting | 250,000,000 | 5,000,000 | 1,500,000 | 1,750 |
| Secure Warehouse | 165,000,000 | 2,000,000 | 1,250,000 | 250 |
| Universal Cartographics | 150,000,000 | 1,850,000 | 700,000 | 120 |
| Concourse Bar | 200,000,000 | 1,750,000 | 1,250,000 | 250 |
| Vista Genomics | 150,000,000 | 1,500,000 | 700,000 | 120 |
| Pioneer Supplies | 250,000,000 | 5,000,000 | 1,500,000 | 200 |

Everything installed and active: about 30 million per week (fandom); Steam owners report 13 to 18 million solo with refuel, repair, rearm, UC and Genomics. UC, Redemption Office and Secure Warehouse take a 25% cut; Vista Genomics pays the owner full value. The owner can always store and transfer own ships and modules without Shipyard or Outfitting.

**Jumps.** 500 ly maximum, no permit-locked systems; 15 minute minimum preparation, lockdown 3:20 before departure, 5 minute cooldown; under heavy traffic preparation stretches past an hour. Tritium about 68 t for a 500 ly jump with no services and an empty hold, more with mass; bought at Refinery markets (about 50,000 Cr/t, player figure) or mined from icy rings. A community formula F = ROUND(10 + D/4 x (1 + (M + T)/25000)) is unverified.

**Decommissioning.** Voluntary from any system; pending until the next Thursday 07:00 UTC, cancellable; carrier and services refunded minus debt and a fee (125 million per fandom, 150 million per a 2021 owners' test); sell services first while docked in a Carrier Administration system; stored ships and modules move free.

**2025 to 2026 changes.** 4.5.0.0: bounty vouchers redeem at Administrative Contacts in Fleet Carrier Services; carrier cosmetics moved into the ARX store; 4.5.0.2 fixed carriers turning hostile to their owners. Snippet-only: Squadron Carriers can install Vista Genomics and Pioneer Supplies (4.2.0.1).

**What a solo player gets.** Mobile garage; 500 ly hops; sell cartography and organic data anywhere; refuel, repair and rearm at a CZ or ring; thousands of tonnes of storage; fewer interdictions when loading cargo; income by listing goods for others or hauling for colonization (about 20,000 Cr/t net, boostroom 2026).

**Tips.** Keep 10 weeks of upkeep in the bank before leaving the bubble; suspend rather than uninstall rarely used services; jump off-peak and schedule hours ahead on Thursdays; plot from the system map to land at a chosen body; empty cargo before a long jump chain; keep 200 t of tritium spare for the return; never jump into a system you cannot leave; set a tritium buy order at 70,000 to 80,000 so others fill it; decommission only after selling services and emptying cargo.

**Dangers.** Debt spiral and automatic scrapping; stranding on fuel; queue delays; losing service costs on decommission.

**Credits per hour.** Not an earner by itself; upkeep to cover is 5 to 35 million per week.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Drake-Class_Carrier ; https://forums.frontier.co.uk/threads/fleet-carrier-decommissioning-demystified-and-the-mistakes-in-the-in-game-codex.565802/ ; https://steamcommunity.com/app/359320/discussions/0/5260782129620903094/ ; https://steamcommunity.com/app/359320/discussions/0/3075377162313640900/ ; https://steamcommunity.com/app/359320/discussions/0/3075377162300133152/ ; https://steamcommunity.com/app/359320/discussions/0/3149682775486853781/ ; https://www.newp.io/fc (4 Oct 2026) ; https://www.elitedangerous.com/news/updates/4-5-0-0 ; https://www.elitedangerous.com/news/updates/4-5-0-2 ; https://elite-dangerous.fandom.com/wiki/Ships (Squadron Carrier row)

### 1.18 Community goals

**What it is.** Time-limited galaxy-wide objectives (haul, scan, bounty hunt, fight) joined from any Mission Board and fed by handing goods, data or vouchers to the named contact at the host station or megaship. Tiers rise with total contribution; your percentile among participants sets the payout.

**Who it suits.** Relaxed: one tonne or one scan secures the bottom band. Progress: hauling CGs were the top 2025 earners (170 to 300 million/h claims) and award pre-engineered modules.

**Prerequisites.** Sign up first at a Mission Board or nothing counts. Combat CGs: pick the matching side in CZs. Rank-free. Odyssey only for ground CZ contributions.

**Mechanics (fandom Community_Goals).** Contribution routes: Trading and Rares at the Commodities Market; Salvage at Authority Contact or Search and Rescue; Smuggling at the Black Market; Exploration at Universal Cartographics (a scan counts 1, a mapping 3); Data and Anti-Xeno at the Research Contact; Bounty Hunting at the Authority Contact; Conflict at the Combat Bond Contact. CGs end when the top tier is reached or time expires. Progress shows in the Transactions tab. Rewards: credits by CG tier and personal percentile, plus discounts, decals, permits, Tech Broker unlocks and pre-engineered modules; unclaimed credits pay automatically after two weeks.

**Percentile bands.** Steam threads refer to top 10%, top 50%, top 75% and the 100% band; an Inara listing seen in a snippet shows Top 10 CMDRs, Top 25%, 50%, 75%, 100% (180 million top vs 30 million bottom in one goal): unverified.

**2025 examples.** Feb 2025 exploration CG: top 25% paid 125 million plus a pre-engineered DSS with half probe usage; the megaship paid 4x for cartography. June 2025 hauling CG: lowest band 65 million plus engineered power distributors, top over 230 million. June 2025 combat CG: lowest band 85 million (Arissa) or 68 million (Delaine). Jan 2022: tier 5 reached in 8 hours; pre-engineered 3A, 4A, 6A FSDs delivered to storage at the host days later.

**Where to see them.** In game: Mission Board "Community Goal" section and the Transactions tab. Web: elitedangerous.com community goals list, GalNet, Inara https://inara.cz/elite/communitygoals/ (gated this session), Frontier forum announcement threads.

**Ships.** Budget Type-6 or Cobra for a token tonne; mid Type-8 (22 to 24 million per two-jump trip in May 2025 reports) or Python; meta Type-9 (43 to 44 million per trip), Cutter (about 300 million/h claim) or Panther Clipper Mk II; comfort any hauler with Supercruise Assist and docking computer, shields on.

**Tips.** Sign up before the first hand-in; check supply at nearby markets; one tonne locks the bottom band; hand in often; claim within two weeks; engineered modules arrive days later in storage at the host; watch for lockdowns at the host system.

**Dangers.** Gankers at the host in Open (play Solo; contributions count in all modes); lockdown or war states blocking the station; losing bonds or cargo on death.

**Credits per hour.** Hauling CGs 170 to 300 million/h claims (2025); combat CGs 10 million+ per ground round plus a 65 to 230 million band payout.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Community_Goals ; https://steamcommunity.com/app/359320/discussions/0/595150691478022752/ ; https://steamcommunity.com/app/359320/discussions/0/563626883365767484/ ; https://steamcommunity.com/app/359320/discussions/0/523083364935224471/ ; https://steamcommunity.com/app/359320/discussions/0/595150321338034029/ ; https://steamcommunity.com/app/359320/discussions/0/3198119216803467633/ ; https://steamcommunity.com/app/359320/discussions/0/2968398851797379756/

### 1.19 Thargoid content as of December 2026

**What it is.** The Second Thargoid War (Sep 3303 to 18 Dec 3310) ended with the destruction of the eighth Titan, Cocijo, over Earth. Thargoids remain as an ambient enemy in four nebulae; all war-state mechanics are gone.

**Titan timeline (edfieldmanual, Canonn times; 3310 = 2024).** Taranis 2 Mar; Leigong 17 Mar; Oya 21 Apr; Hadad 26 May; Indra 9 Jul; Thor 19 Aug; Raijin 24 Oct; Cocijo 18 Dec 3310, 06:46 UTC, in Sol. Frontier's "Thargoid War Epilogue" (19 Dec 2024): "The last Titan, Cocijo, has fallen. The war is over." Commanders who helped received one V1 pre-engineered SCO FSD of every class 2A to 7A.

**Gone.** All eight Maelstroms and Titans; war system states (Alert, Invasion, Controlled, Recovery) and their galaxy map layer; the Orthrus; active Spire sites (all 45 are dormant, visitable, no hostile craft); the DCoH Overwatch tracker (dcoh.watch shows a decommissioning notice pointing to navbeacon.app, which today offers only builders).

**Remains.** Non-Human Signal Sources in the Pleiades, Coalsack and Witch Head nebulae (Scouts at threat 3+, Interceptors at 5+); hyperdictions in the same nebulae; AX Conflict Zones only in the California Nebula around HIP 18390; damaged AX megaships, AX distress calls, barnacle sites, Thargoid surface sites, INRA bases, Far God sites; Titan wrecks as historical sites with salvageable Thargoid materials (all except Cocijo); dormant Spires with Revenants and Banshees; Thargoid spire life as exobiology samples (Spires 2,247,100; Mega Barnacles 2,313,500; Coral Tree 1,896,800; Coral Root 1,924,600 Cr). "Thargoid Wake" as an activity could not be verified; only the old encoded material "Thargoid Wake Data" surfaced.

**2025 to 2026.** No Thargoid content in the Caspian (Dec 2025), Operations (Jun 2026), Anaconda Mk II (Oct 2026) or Law & Disorder (Dec 2026) updates; the official GalNet feed Oct to 17 Dec 3312 carries no Thargoid headline (running stories: the Lady Zi and Fire Lotus Coalition pirate campaign, a Pilots' Federation data breach, the Anaconda Mk II trials, the Copperhead reveal, prison breakouts in Redonesses, the legal overhaul). The Mk II SCO drive lore references Titan drive research.

**Consequences for the app.** Remove or archive Thargoid system lists, Maelstrom distance warnings and war progress. Keep: NHSS threat table, nebula hunting regions, California AXCZ list, hyperdiction warning for the three nebulae, Guardian unlock guide, Titan wreck salvage.

**Sources (read 2026-12-17).** https://edfieldmanual.com/wiki/Thargoid_War_History ; https://edfieldmanual.com/wiki/Thargoid ; https://newp.io/thargoidmaelstrom (5 Nov 2026) ; https://wiki.antixenoinitiative.com/en/finding-thargoids ; https://elite-dangerous.fandom.com/wiki/Second_Thargoid_War ; https://elite-dangerous.fandom.com/wiki/Thargoid_Spire ; https://elite-dangerous.fandom.com/wiki/Hyperdiction ; https://forums.frontier.co.uk/threads/elite-dangerous-thargoid-war-epilogue.631977/ ; https://dcoh.watch/ ; https://navbeacon.app/ ; https://www.elitedangerous.com/news/galnet

### 1.20 Relaxed "listen to music and jump around" sessions

**What it is.** Low-stakes flying: Supercruise Assist to a target, honk, FSS a few bodies, pick nebulae, blue stars and tourist beacons as waypoints, land somewhere pretty, sell data when convenient.

**Who it suits.** The relaxed solo player. The same loop doubles as an exobiology or Road to Riches route for progress.

**Prerequisites.** None. Horizons suffices; Odyssey adds walking and sampling. A stock 30 ly Mandalay or DBX is enough for the bubble, nebulae and neutron fields.

**Where to go (fandom Explorer "Picturesque Views", Tourist Beacon).** Nebulae first; B, A and neutron stars for lighting; binaries for drama; the rim of the core and above or below the plane for backdrops; the orrery view to find moons close to gas giants. Tourist beacons: over 700 (0001 to 0749 plus ER01 to ER12, Experimental Habitats, Colonia Bridge, memorials); Brookes Galactic Tours begins at Freeholm. Deep space stops: nebula asteroid bases, DSSA carriers, Colonia.

**Galaxy map tricks.** Filter by star class for scoopable routes or neutron fields; all star types off and look for dark dots to find black holes; Realistic mode; User Data mode hides visited stars; Economical routing to see more systems.

**Tools.** edastro.com interactive galaxy map, sector viewer, galactic records; Canonn Repository of Beacons; EDSM Galactic Mapping Project POIs (403 for the fetcher); Spansh tourist router (script-only); Elite Observatory to ping interesting bodies while you listen.

**Ships.** Budget DBX (1,894,760) or Dolphin (1,337,330); mid Asp Explorer (6,661,153) or Cobra Mk V (1,989,461, 17.87 ly stock); meta Mandalay (17,639,220); comfort any of them with Supercruise Assist, Advanced Docking Computer, 5A or 6A scoop, shields, SCO drive, heat sink, AFMU, no weapons; 10 to 70 million by hull (estimate).

**What to bring.** Scoop, DSS, SRV for a drive at a beacon, Artemis suit for the odd sample, heat sink, AFMU, shields. Music.

**Tips.** Supercruise Assist to a planet, then DSS it at leisure (it holds orbit); approach the lit side before mapping so landing is easy; use the orrery for photo spots; Solo or private group for zero interruptions; scan every tourist beacon you pass (the text goes to the Codex); ELW and WW have distinct FSS tones; honk data alone pays the repairs; end sessions at a DSSA carrier to sell; respect exclusion zones at white dwarfs and black holes; let SCO rest.

**Dangers.** Heat at stars, white dwarf cones, high-g landings, running dry (Fuel Rats). Thargoid sites are the exception.

**Credits per hour.** Incidental: a few million per session from honk and FSS; one mapped ELW with all firsts about 3.25 million; exobiology samples 1 to 19 million each if you stop.

**Sources (read 2026-12-17).** https://elite-dangerous.fandom.com/wiki/Explorer ; https://elite-dangerous.fandom.com/wiki/Tourist_Beacon ; https://edastro.com/ ; https://elite-dangerous.fandom.com/wiki/Exobiologist ; coriolis-data supercruise_assist.json and docking_computer.json
## A. Danger and etiquette tips with detectable triggers

Each row is one tip the advisor can raise. "trigger" names the Status.json field or Journal event the app can watch. Field names and bit values come from the Status File and Journal references listed at the end of this section; the official Journal Manual v38 PDF exists at https://hosting.zaonce.net/community/journal/v38/Journal_Manual_v38.pdf (downloaded 2026-12-17, 109 pages, not parsed here because no PDF reader was available).

### A.1 Status.json fields the triggers use

Flags (bit, value): Docked 0 (1); Landed 1 (2); Landing Gear Down 2 (4); Shields Up 3 (8); Supercruise 4 (16); FlightAssist Off 5 (32); Hardpoints Deployed 6 (64); In Wing 7 (128); Lights On 8 (256); Cargo Scoop Deployed 9 (512); Silent Running 10 (1024); Scooping Fuel 11 (2048); SRV Handbrake 12 (4096); SRV Turret 13 (8192); SRV Turret Retracted 14 (16384); SRV Drive Assist 15 (32768); FSD Mass Locked 16 (65536); FSD Charging 17 (131072); FSD Cooldown 18 (262144); Low Fuel under 25% 19 (524288); Overheating over 100% 20 (1048576); Has Lat/Long 21 (2097152); Is In Danger 22 (4194304); Being Interdicted 23 (8388608); In Main Ship 24 (16777216); In Fighter 25 (33554432); In SRV 26 (67108864); HUD Analysis Mode 27 (134217728); Night Vision 28 (268435456); Altitude From Average Radius 29 (536870912); FSD Jump 30 (1073741824); SRV High Beam 31 (2147483648).

Flags2 (bit, value): OnFoot 0 (1); InTaxi 1 (2); InMulticrew 2 (4); OnFootInStation 3 (8); OnFootOnPlanet 4 (16); AimDownSight 5 (32); LowOxygen 6 (64); LowHealth 7 (128); Cold 8 (256); Hot 9 (512); VeryCold 10 (1024); VeryHot 11 (2048); GlideMode 12 (4096); OnFootInHangar 13 (8192); OnFootSocialSpace 14 (16384); OnFootExterior 15 (32768); BreathableAtmosphere 16 (65536); TelepresenceMulticrew 17 (131072); PhysicalMulticrew 18 (262144); FsdHyperdriveCharging 19 (524288); SCO active 20 (1048576); Supercruise Assist active 21 (2097152).

Other fields: Pips [sys, eng, wep] in half-pips; FireGroup; GuiFocus (0 NoFocus, 1 InternalPanel, 2 ExternalPanel, 3 CommsPanel, 4 RolePanel, 5 StationServices, 6 GalaxyMap, 7 SystemMap, 8 Orrery, 9 FSS, 10 SAA, 11 Codex); Fuel {FuelMain, FuelReservoir}; Cargo (tonnes); LegalState (Clean, IllegalCargo, Speeding, Wanted, Hostile, PassengerWanted, Warrant, Allied, Thargoid); Latitude, Longitude, Altitude, Heading, BodyName, PlanetRadius when near a body; Balance; Destination {System, Body, Name}; on foot: Oxygen, Health, Temperature, SelectedWeapon, Gravity. Law & Disorder's Crime Tier and ship notoriety are not yet documented as Status fields in any page read; watch the Journal for new events after 4.5.

Journal events used below: FSDTarget (StarClass of the next star, RemainingJumpsInRoute); StartJump (JumpType, StarClass); FSDJump (BoostUsed, FuelUsed, FuelLevel); FuelScoop (Scooped, Total); ReservoirReplenished; Scan (BodyName, Landable, SurfaceGravity in m/s², Atmosphere, AtmosphereType, StarType); ApproachBody and LeaveBody; Touchdown and Liftoff (Latitude, Longitude); LaunchSRV and DockSRV; Interdicted (Submitted, Interdictor, IsPlayer, IsThargoid) and EscapeInterdiction; Scanned (ScanType Cargo, Crime, Cabin, Data, Unknown); CommitCrime (CrimeType, Fine, Bounty); Docked (Wanted, ActiveFine); DockingDenied (Reason NoSpace, TooLarge, Hostile, Offences, Distance, ActiveFighter, NoReason); Loadout (Rebuy, HullValue, ModulesValue); Resurrect (Option, Cost, Bankrupt); HeatWarning and HeatDamage; HullDamage; Music (MusicTrack).

### A.2 Tips

| id | trigger | tip | source |
|---|---|---|---|
| neutron_approach | FSDTarget.StarClass == "N" or StartJump.StarClass == "N" | Arriving at a neutron star. Throttle to zero on arrival, then fly into the jet cone in supercruise with a fuel scoop fitted to supercharge (+300% next jump). Never drop to normal space inside the cone. | fandom FSD_Supercharging |
| white_dwarf_approach | FSDTarget.StarClass in D, DA, DAB, DAO, DAZ, DAV, DB, DBZ, DBV, DO, DOV, DQ, DC, DCV, DX | White dwarf: +50% boost only, much larger exclusion zone and short cones. Avoid boosting here in a small or fragile ship. | fandom FSD_Supercharging |
| neutron_exit | FSDJump.BoostUsed == true, or HeatDamage/HullDamage while Flags Supercruise | Boosted jump done: check FSD integrity in the modules panel; repair with the AFMU before it drops near 80%. | fandom FSD_Supercharging; player figure for 80% |
| black_hole | FSDTarget.StarClass == "H" or Scan.StarType == "H" | Black hole system: the primary is not scoopable, the lensing hides the exclusion zone; throttle down on arrival. Plan fuel for the next scoopable star. | fandom Explorer |
| overheating | Flags bit 20 Overheating, or HeatWarning event | Heat over 100%: throttle down, pitch away from the star, fire a heat sink, retract hardpoints, stop SCO. Modules take damage above 100%, the hull above about 150%. | fandom Silent_Running (heat management), Status File |
| sco_heat | Flags2 bit 20 SCO active for more than about 20 s on a hull not flagged SCO Optimised | Long SCO burst on an older hull: heat and fuel climb fast (Krait Mk II about 1,800 t/h under SCO against 93 t/h for a Mandalay). Pulse it. | fandom Frame_Shift_Drive_(SCO) |
| low_fuel | Flags bit 19 Low Fuel (main tank under 25%), or Fuel.FuelMain below two jumps of FSDJump.FuelUsed | Fuel low. Route only through scoopable stars (K, G, B, F, O, A, M: "KGB FOAM"); set the galaxy map route filter to those classes. | fandom Explorer |
| not_scoopable_route | FSDTarget.StarClass not in KGBFOAM and Fuel.FuelMain under one jump | Next star cannot be scooped and the tank will not cover another jump: stop here, re-plot to a scoopable star. | fandom Stars |
| out_of_fuel | Fuel.FuelMain near 0 and not Flags bit 11 Scooping, life support counting down | Out of fuel: quit to the main menu to stop the oxygen timer, then call the Fuel Rats at https://fuelrats.com/i-need-fuel (free). Do not log back in until told. Unsold exobiology data is lost on respawn; ask for a taxi to a carrier first. | fuelrats.com, Fuel Rats knowledge base |
| interdiction | Flags bit 23 Being Interdicted, then Interdicted event | Interdiction: throttle to zero to submit (short FSD cooldown, no heat damage), then target another system and high-wake jump; do not return to supercruise in mass lock. Winning the minigame needs the escape vector; submitting is the safe default in a trader. Alt-F4 is an exploit; the menu exit with the 15 s timer is allowed. | fandom Interdiction |
| interdiction_thargoid | Interdicted.IsThargoid == true, or Music.MusicTrack contains "Unknown" or Thargoid | Hyperdiction: systems shut down, you are scanned; stay still, jettison any Thargoid commodity; they leave unless you shoot or carry Thargoid items. About 20% chance in the Pleiades, Coalsack and Witch Head if you ever carried a Thargoid Sensor. | fandom Hyperdiction |
| thargoid_region | Destination.System or FSDTarget.Name resolves to a system within the Pleiades (about 175 ly of Merope), Coalsack, Witch Head or California nebula regions; or LegalState == "Thargoid" | Thargoid space: NHSS with Scouts at threat 3+ and Interceptors at 5+; no AX weapons means run. The war is over; there are no Thargoid-controlled systems in 2026. | AXI Finding Thargoids; edfieldmanual |
| smuggling_heat | Flags bit 10 Silent Running and LegalState == "IllegalCargo" | Silent running with illegal cargo: shields are down (unless Emissions Sink Stabiliser), heat climbs; keep hull heat under 20% before the slot, one heat sink per approach, request docking at about 7.5 km, do not scoop fuel on approach. | fandom Smuggler, Silent_Running |
| cargo_scanned | Scanned event with ScanType "Cargo" | A ship is scanning your cargo. Pirates scan, then demand; security scans for illegal and stolen goods. If the hold is clean, nothing happens; if not, boost and jump before the scan completes. | fandom Interdiction |
| caught_illegal | CommitCrime event with CrimeType for illegal cargo, or Docked.ActiveFine true, or LegalState "Wanted" after a scan | Illegal cargo detected: a Tier 1 or 2 crime; pay the fine or bounty when scanned or at any Administrative Contact. Running from the scan adds a "fleeing authority" crime. | official 4.5.0.0 notes |
| wanted_status | LegalState in Wanted, Hostile, Warrant; Docked.Wanted true; DockingDenied.Reason "Hostile" or "Offences" | You are wanted here. Under 4.5: Tier 1 and 2 pay at an Administrative Contact; Tier 3 surrender to a prison ship (no rebuy) or be attacked; Tier 4 and 5 need a Record Cleaner in a Medium or High Criminal system. Notoriety stays with this ship; switch to a clean ship to lose the scrutiny. The galaxy map wanted-level filter shows where you are safe. | official 4.5.0.0 notes |
| unconfirmed_bounty | CommitCrime event without a confirming Scanned event (ScanType "Crime") in the same instance | Unconfirmed Bounty: leave the instance before an authority scan and it clears; other ships may attack you legally while it stands. | official 4.5.0.0 notes |
| rebuy_check | Balance below Loadout.Rebuy, or Balance below 2 x Loadout.Rebuy before undocking | Credits below the rebuy: dying means losing the ship (or a loan). Rebuy is 5% of ship plus modules; keep at least one rebuy, two for combat. Pre-built ARX ships have 0 rebuy until the loadout changes. | newp.io gettingstarted; fandom Redeployment; fandom Ships |
| rebuy_after_death | Resurrect event | Rebuy paid; all cargo, unsold exploration and exobiology data and bonds are gone. Courier missions survived if you wore an Odyssey suit. | fandom Redeployment |
| high_gravity | ApproachBody then Scan.SurfaceGravity above 9.81 m/s² (1 g) for that body | High gravity body: your thrusters fight the planet; descend slowly with the ship level, gear down early, never boost toward the ground; above about 2 g only with strong thrusters. BioScan flags 1 g and 2.7 g bodies. | fandom Planetary_Landing; EDMC-BioScan |
| landing_glide | Flags2 bit 12 GlideMode | In glide at 2.5 km/s: keep the descent angle out of the red zone; too shallow drops you back to supercruise, too steep hits the ground. Glide ends at 3 km altitude. | fandom Planetary_Landing |
| low_altitude | Altitude under 500 m with Flags bit 21 Has Lat/Long and not Flags bit 1 Landed, speed high | Low and fast over terrain: pull up or slow down; ridges hide in shadow; use night vision (Flags bit 28). | fandom Planetary_Landing |
| atmosphere_type | Scan.Atmosphere / AtmosphereType of the target body: "None" versus a thin atmosphere; Landable true only up to 0.1 atm | Airless body: no exobiology; thin atmosphere: bio signals possible, glide and landing behave the same; nothing above 0.1 atm is landable. | fandom Planetary_Landing; fandom Exobiologist |
| nomad_altitude | Flags bit 24 In Main Ship, Altitude under 500 m, vessel hangar fitted | Nomad SLV launches and docks only above 500 m altitude and not while the mothership is landed. | fandom Nomad |
| srv_range | Flags bit 26 In SRV and great-circle distance from Touchdown.Latitude/Longitude to Status Latitude/Longitude above about 5 km, or time since LaunchSRV above 30 minutes | Far from the ship in the SRV: fuel and hull are finite; recall the ship (if the terrain allows) or turn back; synthesis refuel needs Sulphur and Phosphorus. | Status File; fandom Explorer |
| onfoot_oxygen | Flags2 bit 6 LowOxygen or bit 7 LowHealth, or Flags2 bits 10 and 11 VeryCold and VeryHot | Suit oxygen or health low, or temperature extreme: get back to the ship or SRV, use a medkit or energy cell. | Status File |
| scooping | Flags bit 11 Scooping Fuel and heat above about 70% | Scooping too deep: pull away from the star; approach at a shallow angle; F and hotter classes heat you fastest. | fandom Explorer; fandom Stars |
| docking_denied | DockingDenied.Reason | NoSpace: wait or pick another pad class; TooLarge: outposts have no large pads; Hostile or Offences: you are wanted here (see wanted_status); Distance: get within 7.5 km. | Journal Travel events |
| pad_loiter | Flags bit 0 Docked, long dwell on the pad after services | Loitering on a pad no longer gets you shot; traffic control flies you out automatically (4.5.0.0). | official 4.5.0.0 notes |
| data_unsold | sum of unsold cartography and exobiology since the last SellExplorationData or SellOrganicData event exceeds, say, 50 million | Large unsold data aboard: sell at a station, DSSA carrier or your carrier before risky flying; it is lost on death. Data cannot be sold within 20 ly of its source. | fandom Explorer; fandom Exobiologist |
| open_mode | LoadGame.GameMode == "Open" with cargo or data aboard | Open play: other Commanders can interdict you. Solo or a private group has the same NPCs and the same rewards. | general; Journal LoadGame |
| cz_side | Music.MusicTrack combat tracks after a conflict zone drop with no side chosen | In a conflict zone you must pick a side in the comms panel before fighting, or kills count for nothing and may be crimes. | fandom Conflict_Zone_(Signal_Source) |
| scan_before_fire | Hardpoints deployed (Flags bit 6) at a RES with a target whose legal status is not yet Wanted | Scan before you shoot: a clean kill at a HazRES is a murder bounty; a hit on a clean ship is a fine. | fandom Resource_Extraction_Site |
| power_pledge_cooldown | Journal Powerplay events: pledge changed recently | Pledge changes now carry a cooldown (3 days first, then 1 week). | official 4.5.0.1 notes |

### A.3 Sources for section A (read 2026-12-17)

- https://elite-journal.readthedocs.io/en/latest/Status%20File.html (Flags, Flags2, GuiFocus, LegalState; the .html suffix is required)
- https://elite-journal.readthedocs.io/en/latest/Travel.html and https://elite-journal.readthedocs.io/en/latest/Other%20Events.html
- https://gist.github.com/iaincollins/6dfce5a6fac78a69e7ce8211a7abf1f7 (Status flags list)
- https://kayahr.github.io/ed-journal/ (Status interface and LegalState type)
- https://hosting.zaonce.net/community/journal/v38/Journal_Manual_v38.pdf (official manual, downloaded, not parsed)
- https://elite-dangerous.fandom.com/wiki/Interdiction ; https://elite-dangerous.fandom.com/wiki/Hyperdiction ; https://elite-dangerous.fandom.com/wiki/Silent_Running ; https://elite-dangerous.fandom.com/wiki/Planetary_Landing ; https://elite-dangerous.fandom.com/wiki/Stars ; https://elite-dangerous.fandom.com/wiki/FSD_Supercharging ; https://elite-dangerous.fandom.com/wiki/Explorer ; https://elite-dangerous.fandom.com/wiki/Redeployment ; https://elite-dangerous.fandom.com/wiki/Nomad
- https://www.elitedangerous.com/news/updates/4-5-0-0 and https://www.elitedangerous.com/news/updates/4-5-0-1
- https://fuelrats.com/i-need-fuel
- https://newp.io/gettingstarted (rebuy 5%)
## B. Comfort ("bougie") modules

The comfort tier adds calm, not capability. The kit below removes the four stressful legs of a session: the supercruise approach, the docking, the fuel stop and the "will the shield hold" moment.

### B.1 The kit

| module | slot | class_rating | mass_t | power_mw | cost_cr | what it does | source |
|---|---|---|---|---|---|---|---|
| Supercruise Assist | optional internal, class 1 only | 1E | 0 | 0.30 | 9,121 | flies you to a targeted body, station or signal in supercruise and drops you out at the right distance; holds orbit around a planet; cannot be engineered; fitted by default on new ships | fandom Supercruise_Assist; coriolis-data |
| Advanced Docking Computer | optional internal, class 1 only | 1E | 0 | 0.45 | 13,509 | docks and launches for you after you request docking; stops pad bumps that cancel passenger missions | fandom Advanced_Docking_Computer; coriolis-data |
| Standard Docking Computer | optional internal, class 1 | 1E | 0 | not captured | not captured | cheaper, docking only, no auto-launch | fandom Standard_Docking_Computer |
| Frame Shift Drive (SCO) | core | 2A to 8A, plus 8A Mk II | by class | by class | table B.2 | Supercruise Overcharge: 10x plus supercruise speed in bursts at a heat and fuel cost; on SCO-optimised hulls the burst is stable and cheap; same jump range as the old A-rated drive | fandom Frame_Shift_Drive_(SCO); coriolis-data |
| Fuel scoop | optional internal | 1 to 8, E to A | 0 | by class | table B.3 | refuels from KGB FOAM stars; rate depends only on the module | coriolis-data fuel_scoop.json |
| Shield generator | optional internal | 1 to 8, E to A | by class | by class | table B.4 | the comfort rule: fit the largest class the hull's mass sits inside, A-rated if money allows, else C (half the mass of A at 15% less strength) | fandom Shield_Generator |
| Auto Field-Maintenance Unit | optional internal | 1 to 8, E to A | 0 | by class | table B.5 | repairs modules (not itself, not the power plant) from stored material; refill 2,625 Cr; keep it powered off until needed | fandom Auto_Field-Maintenance_Unit |
| Heat Sink Launcher | utility | 0I | 1.3 | 0.20 | low (not captured) | dumps heat; the comfort safety valve for stars, SCO and smuggling | fandom Silent_Running |
| Guardian FSD Booster | optional internal, class 1 to 5 | H | 1.3 to 1.3 | | 1 to 6.5 million by class (5H 6,483,101) | flat +4.0 (class 1) to +10.5 ly (class 5); unlock at a Guardian Technology Broker (table in 1.8) | fandom Technology_Broker; coriolis-data |
| Dirty Drive Tuning | engineering on thrusters | G1 to G5 | | | materials only | more speed and agility at more heat and power; Grade 5 from Ishmael Palin, Chloe Sedesi, Mel Brandon; Grade 3 Felicity Farseer; Grade 2 Elvira Martuuk; experimentals Drag Drives (more speed, more heat) or Drive Distributors; numeric effect not fetched (the fandom "Dirty Drive Tuning" page is missing) | fandom Thrusters |

### B.2 Frame Shift Drive (SCO), A-rated (coriolis-data frame_shift_drive.json, read 2026-12-17)

| class | cost_cr | optimal_mass_t | max_fuel_per_jump_t | notes |
|---|---|---|---|---|
| 2A | 192,269 | 100 | 1.0 | |
| 3A | 609,494 | 167 | 1.9 | |
| 4A | 1,932,096 | 585 | 3.2 | |
| 5A | 6,124,743 | 1,175 | 5.2 | non-SCO 5A: 5,103,953 Cr, 1,050 t, 5.0 t |
| 6A | 19,415,437 | 2,000 | 8.3 | |
| 7A | 61,546,935 | 3,000 | 13.1 | |
| 8A | 61,546,940 | 4,670 | 20.7 | |
| 8A Mk II | 82,042,060 | 4,670 | 6.8 | Caspian Explorer only; +500% neutron and +200% white dwarf boost |

B, C and D-rated SCO drives share the A-rated optimal mass; E is lower. The V1 pre-engineered SCO drives (classes 2A to 7A) were a Cocijo reward and are not sold.

SCO-optimised hulls on 2026-12-17 (fandom Ships table and ship pages): Anaconda Mk II, Caspian Explorer, Cobra Mk V, Copperhead, Corsair, Kestrel Mk II, Lynx Highliner, Mandalay, Panther Clipper Mk II, Python Mk II, Type-8, Type-11 Prospector. Everything else overheats and drinks fuel under sustained SCO (fandom example: Krait Mk II about 1,800 t/h against 93 t/h for a Mandalay).

### B.3 Fuel scoop (coriolis-data fuel_scoop.json; kg/s and Cr)

| class | A_rate | A_cost | C_rate | C_cost | E_rate | E_cost |
|---|---|---|---|---|---|---|
| 1 | 42 | 82,270 | | | | |
| 2 | 75 | 284,844 | | | | |
| 3 | 176 | 902,954 | | | | |
| 4 | 342 | 2,862,364 | 245 | 178,898 | | |
| 5 | 577 | 9,073,694 | 412 | 567,106 | | |
| 6 | 878 | 28,763,610 | 627 | 1,797,726 | 376 | 107,864 |
| 7 | 1,245 | 91,180,644 | 890 | 5,698,790 | | |
| 8 | 1,680 | 289,042,641 | | | | |

Rule of thumb: a scoop that refills the tank in the time it takes to honk and FSS the system (about 60 to 90 s) is "comfortable". For a 32 t Mandalay tank that is a 6A (878 kg/s, 36 s) or a 6C (627 kg/s, 51 s); for a Caspian's 128 t it is the 7A (103 s). Rates do not depend on the star class; only heat does.

### B.4 Shield generator (fandom Shield_Generator, read 2026-12-17)

| class | optimal_hull_mass_t | max_hull_mass_t | A_cost_cr | A_mass_t | C_cost_cr | C_mass_t | D_cost_cr | D_mass_t |
|---|---|---|---|---|---|---|---|---|
| 2 | 55 | 138 | 160,224 | 2.5 | 17,803 | 2.5 | 5,934 | 1.0 |
| 3 | 165 | 413 | 507,912 | 5 | 56,435 | 5 | 18,812 | 2.0 |
| 4 | 285 | 713 | 1,610,080 | 10 | 178,898 | 10 | 59,633 | 4.0 |
| 5 | 405 | 1,013 | 5,103,953 | 20 | 567,106 | 20 | 189,035 | 8.0 |
| 6 | 540 | 1,350 | 16,179,531 | 20 | 1,797,726 | 40 | 599,242 | 16.0 |
| 7 | 1,060 | 2,650 | 51,289,112 | 80 | 5,698,790 | 80 | 1,852,108 | 32.0 |
| 8 | 1,800 | 4,500 | 162,586,486 | 160 | 18,065,165 | 160 | 6,021,722 | 64.0 |

Rating adds about 7.5% strength per step (A about 30% over E). Strength scales with the ship's hull mass against the optimal mass; above the maximum mass no field forms. Base resistances: explosive 50%, kinetic 40%, thermal -20%; 4 SYS pips add up to +60% resistance. Bi-weave regenerates faster at lower strength; Prismatic (Powerplay) is stronger and heavier. Engineering: Reinforced (Lei Cheung G5) with Hi-Cap or Fast Charge is the comfort choice.

### B.5 Auto Field-Maintenance Unit (fandom, read 2026-12-17)

| class | A_cost_cr | notes |
|---|---|---|
| 1 | 810,000 | 1E is 10,000 Cr with 1,000 units of material |
| 2 | 1,458,000 | the usual explorer size |
| 3 | 2,624,400 | |
| 5 | 8,503,056 | |

Engineers: Petra Olmanova G5, Lori Jameson G4, Bill Turner G3; modification Shielded. Cannot repair itself or the power plant; two AFMUs can repair each other.

### B.6 What comfort costs on top of a meta build

| hull | comfort items | extra_cost_cr | note |
|---|---|---|---|
| Mandalay (explorer) | Supercruise Assist 9,121 + Advanced Docking Computer 13,509 + 6A scoop 28,763,610 instead of 6C 1,797,726 + 4A shield 1,610,080 + 2A AFMU 1,458,000 + heat sink | about 30 million with the 6A scoop, about 3.1 million with the 6C | SCO drive is already in the meta build |
| Type-8 (hauler) | SCA + ADC + 5A scoop 9,073,694 + 5A shield 5,103,953 | about 14.2 million | one class 5 slot lost to the scoop (about 32 t cargo) |
| Python Mk II or Corsair (combat) | SCA + ADC + 4A scoop 2,862,364 + heat sink | about 2.9 million | shield already in the meta build; two class 1 slots needed |
| Type-11 Prospector (miner) | SCA + ADC + 5A shield 5,103,953 | about 5.1 million | |
| Panther Clipper Mk II (hauler) | SCA + ADC + 7A scoop 91,180,644 (or 7C 5,698,790) + 6A shield 16,179,531 | about 107 million with the 7A, about 22 million with the 7C | |

### B.7 Which hulls have the slots

Supercruise Assist and the docking computer each need one class 1 (or larger) optional slot; the scoop wants the largest slot you can spare; the shield wants a slot of the right class. Optional slot counts (fandom Ships table, restricted military slots in brackets) and class 1 slot availability from the ship pages read:

| hull | optional_slots | class_1_slots | comfort_fit |
|---|---|---|---|
| Mandalay | 10 | 2 (internals include two class 1) | SCA + ADC + 6 scoop + 4 shield + 2 AFMU + SRV bay fit with room for a Guardian booster |
| Krait Phantom | 9 | 2 | same as Mandalay with a class 6 scoop slot |
| Asp Explorer | 8 | 2 | SCA + ADC + 6 scoop (loses cargo) |
| Diamondback Explorer | 8 | 2 | SCA + ADC + 4 scoop + 3 shield; tight |
| Dolphin | 9 | 1 | one of SCA or ADC unless a class 2 is spent |
| Cobra Mk V | 9 | 1 plus small slots | SCA + ADC with a class 2 spent |
| Python | 10 (6,6,6,5,5,4,3,3,2,1) | 1 | ADC in the class 1, SCA in the class 2 |
| Python Mk II | 6 | 1 | SCA and ADC cost a class 2; shield and scoop take two of the four remaining |
| Corsair | 10 | 1 | as Python |
| Krait Mk II | 9 | 1 | as Python |
| Type-8 | 9 | 1 plus small slots | SCA + ADC + 5 scoop + 5 shield still leaves about 350 t |
| Type-9 | 11 | 1 | SCA + ADC + 6 scoop + 5 shield |
| Type-11 Prospector | 12 (2) | 1 | ADC in the class 1, SCA in a class 2 |
| Panther Clipper Mk II | 12 (2); internals 8c, 7c, 7, 6, 6, 6, 5, 5, 4, 2, 1 | 1 | ADC in the 1, SCA in the 2, scoop in a 6 or 7, shield in a 6 |
| Caspian Explorer | 14; internals 7,6,6,5,5,5,5,4,4,3,2,1,1,1 | 3 | everything fits plus a Nomad bay |
| Beluga Liner | 12; internals 6,6,6,6,5,5,4,3,3,3,3,1 | 1 | ADC in the 1, SCA in a 3 |
| Kestrel Mk II | 8; internals 5,4,4(mil),3,2,2,2,1 | 1 | ADC in the 1, SCA in a 2 |
| Lynx Highliner | 7 plus 3 reserved cabins; internals 6,5,4,4,3,2,1 | 1 | ADC in the 1, SCA in the 2 |
| Copperhead | 8 plus reserved cargo 5 and 6; internals 6,5,5,5,4,4,2,1 | 1 | ADC in the 1, SCA in the 2 |
| Anaconda | 13 (1) | 1 | plenty of room |
| Fer-de-Lance, Mamba | 6 | 0 or 1 | comfort kit costs combat internals; not recommended |
| Vulture, Eagle, Viper Mk III, Imperial Eagle | 7 to 8 (1) with few small slots | 0 to 1 | pick one of SCA or ADC |

The app should read exact slot lists from the vendored coriolis-data ship files rather than this table.

### B.8 Sources for section B (read 2026-12-17)

- https://elite-dangerous.fandom.com/wiki/Supercruise_Assist ; https://elite-dangerous.fandom.com/wiki/Advanced_Docking_Computer ; https://elite-dangerous.fandom.com/wiki/Standard_Docking_Computer
- https://elite-dangerous.fandom.com/wiki/Frame_Shift_Drive_(SCO) ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/standard/frame_shift_drive.json
- https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/internal/fuel_scoop.json ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/internal/supercruise_assist.json ; https://raw.githubusercontent.com/EDCD/coriolis-data/master/modules/internal/docking_computer.json
- https://elite-dangerous.fandom.com/wiki/Shield_Generator ; https://elite-dangerous.fandom.com/wiki/Auto_Field-Maintenance_Unit ; https://elite-dangerous.fandom.com/wiki/Thrusters ; https://elite-dangerous.fandom.com/wiki/Technology_Broker
- https://elite-dangerous.fandom.com/wiki/Ships (slot counts) and the ship pages listed in section C
## C. Ship catalog (every flyable ship on 2026-12-17)

Source for the main table: fandom "Ships" specification table read 2026-12-17 (stock values: jump range unladen with laden in brackets, cargo default with maximum in brackets, pad size, optional module count with restricted military slots in brackets, Vessel Hangar capable, SCO Optimised), plus the individual fandom pages for the five ships the table does not yet list (Kestrel Mk II, Lynx Highliner, Copperhead, Caspian Explorer, Anaconda Mk II). Manufacturer is from the ship pages. "availability" is credits unless noted; "ARX only" means early access on 2026-12-17 with the credit price the wiki lists in advance. Navy rank requirements marked (rank) are from memory and should be verified in the app's data.

### C.1 Flyable ships

| ship | manufacturer | size | hull_cost_cr | role | optional_slots | stock_jump_ly | cargo_max_t | sco_optimised | vessel_hangar | availability | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Sidewinder Mk I | Faulcon DeLacy | S | 32,000 | multirole starter | 6 | 8.15 [7.25] | 12 | no | no | credits (free starter) | 4.4.2.0 shield buff |
| Eagle Mk II | Core Dynamics | S | 44,800 | light fighter | 7 (1) | 9.15 [8.62] | 16 | no | no | credits | 4.4.2.0 shield buff |
| Hauler | Zorgon Peterson | S | 52,720 | light freighter, cheap explorer | 6 | 11.62 [8.46] | 22 | no | no | credits | |
| Adder | Zorgon Peterson | S | 87,808 | multirole, smuggler | 7 | 10.28 [8.67] | 26 | no | no | credits | |
| Imperial Eagle | Gutamaya | S | 110,830 | fast light fighter | 7 (1) | 8.22 [8.03] | 16 | no | no | credits | |
| Viper Mk III | Faulcon DeLacy | S | 142,931 | interceptor | 7 (1) | 8.09 [7.51] | 22 | no | no | credits | |
| Cobra Mk III | Faulcon DeLacy | S | 379,718 | multirole | 8 | 11.16 [9.85] | 60 | no | no | credits | |
| Viper Mk IV | Faulcon DeLacy | S | 426,990 | heavy fighter | 9 (1) | 11.04 [9.76] | 50 | no | no | credits | 4.4.2.0 shield buff |
| Diamondback Scout | Lakon Spaceways | S | 564,330 | combat explorer | 6 | 12.17 [11.44] | 28 | no | no | credits | |
| Cobra Mk IV | Faulcon DeLacy | S | 745,610 | multirole | 10 | 9.92 [8.43] | 88 | no | no | credits, account-restricted (early Horizons owners; not re-verified) | |
| Type-6 Transporter | Lakon Spaceways | M | 1,045,945 | freighter | 8 | 13.38 [10.15] | 112 plus the class 6 slot added 20 Oct 2026 | no | no | credits | |
| Dolphin | Saud Kruger | S | 1,337,330 | passenger, luxury capable | 9 | 11.39 [10.19] | 84 | no | no | credits | |
| Diamondback Explorer | Lakon Spaceways | S | 1,894,760 | explorer | 8 | 17.03 [15.20] | 56 | no | no | credits | |
| Cobra Mk V | Faulcon DeLacy | S | 1,989,461 | multirole | 9 | 17.87 [15.95] | 110 | yes | no | credits (ARX Dec 2024, credits 2025) | SCO page lists 1,993,861 |
| Imperial Courier | Gutamaya | S | 2,542,931 | fast multirole | 8 | 8.83 [7.69] | 30 | no | no | credits (rank Master, from memory) | |
| Keelback | Lakon Spaceways | M | 3,048,000 | combat freighter | 7 | 11.70 [9.41] | 88 | no | yes | credits | |
| Asp Scout | Lakon Spaceways | M | 3,862,130 | combat explorer | 7 | 12.45 [10.93] | 72 | no | no | credits | 4.4.2.0 buffs |
| Vulture | Core Dynamics | S | 4,925,615 | heavy fighter | 8 (1) | 8.12 [7.79] | 56 | no | no | credits | |
| Asp Explorer | Lakon Spaceways | M | 6,661,153 | explorer, multirole | 8 | 14.10 [12.12] | 128 | no | no | credits | |
| Kestrel Mk II | Core Dynamics | S | 12,525,276 (fandom) or 14,273,820 (coriolis-data) | combat | 8 (internals 5,4,4 mil,3,2,2,2,1) | not captured | not captured | yes | no | credits since 25 Jun 2026 (ARX 24 Feb 2026) | 2S 3L hardpoints |
| Federal Dropship | Core Dynamics | M | 14,314,210 | combat freighter | 10 (2) | 7.25 [6.77] | 164 | no | no | credits (rank Midshipman, from memory) | 4.4.2.0: +class 6 slot, mass 580 to 500, speed 100 to 160 |
| Type-7 Transporter | Lakon Spaceways | L | 17,472,252 | freighter | 10 | 13.14 [9.67] | 304 plus new class 7 and 6 slots | no | no | credits | 4.4.2.0: mass 350 to 300 |
| Mandalay | Zorgon Peterson | M | 17,639,220 | explorer | 10 | 22.26 [18.76] | 154 | yes | no | credits since 26 Feb 2025 (ARX Oct 2024) | about 95 ly engineered (official 4.4.2.0) |
| Alliance Chieftain | Lakon Spaceways | M | 19,382,250 | combat, AX standard | 9 (3) | 9.62 [8.84] | 120 | no | no | credits | |
| Federal Assault Ship | Core Dynamics | M | 19,814,205 | combat | 9 (2) | 8.33 [7.69] | 96 | no | no | credits (rank Chief Petty Officer, from memory) | |
| Imperial Clipper | Gutamaya | L | 22,295,860 | fast multirole | 9 | 8.98 [8.05] | 248 | no | no | credits (rank Baron, from memory) | 4.4.2.0: +class 7 slot, tank 4 to 5, mass 400 to 350 |
| Alliance Crusader | Lakon Spaceways | M | 25,367,279 | combat with fighter bay | 10 (3) | 8.24 [7.66] | 122 | no | yes | credits | |
| Alliance Challenger | Lakon Spaceways | M | 30,472,265 | combat | 10 (3) | 8.61 [7.98] | 152 | no | no | credits | |
| Federal Gunship | Core Dynamics | M | 35,814,210 | combat with fighter bay | 9 (3) | 6.66 [6.54] | 168 | no | yes | credits (rank Ensign, from memory) | |
| Krait Phantom | Faulcon DeLacy | M | 37,472,254 | explorer, multirole | 9 | 9.78 [8.23] | 190 | no | no | credits | |
| Type-8 Transporter | Lakon Spaceways | M | 38,453,970 | freighter | 9 | 24.68 [17.55] | 406 | yes | no | credits since 2024 | |
| Krait Mk II | Faulcon DeLacy | M | 45,814,205 | multirole with fighter bay | 9 | 9.01 [7.68] | 228 | no | yes | credits | |
| Orca | Saud Kruger | L | 48,539,887 | passenger, luxury | 9 | 11.10 [10.08] | 192 | no | no | credits | |
| Fer-de-Lance | Zorgon Peterson | M | 51,567,040 | combat | 6 | 6.79 [6.31] | 70 | no | no | credits | |
| Mamba | Zorgon Peterson | M | 55,867,041 | fast combat | 6 | 6.79 [6.37] | 66 | no | no | credits | |
| Python | Faulcon DeLacy | M | 56,978,179 | multirole | 10 | 8.61 [7.38] | 292 | no | no | credits | |
| Python Mk II | Faulcon DeLacy | M | 67,527,361 | combat | 6 | 18.41 [17.85] | 96 | yes | no | credits since 7 Aug 2024 | roguey lists 79,007,011 |
| Type-11 Prospector | Lakon Spaceways | M | 67,861,850 | miner | 12 (2) | 15.81 [13.41] | 288 | yes | yes | credits since 22 Jan 2026 (ARX 29 Sep 2025) | 4 mining-only hardpoints |
| Lynx Highliner | Zorgon Peterson | M | 69,289,470 (ship page) or 60,801,508 (SCO page) | passenger (225) | 7 plus 3 reserved cabins | not captured | not captured | yes | no | credits since 28 Apr 2026 (0 ARX pre-built) | 1L 4M hardpoints; no luxury cabins |
| Copperhead | Faulcon DeLacy | M | 73,249,729 (listed) | smuggler, pirate | 8 plus reserved cargo 5 and 6 | 14.67 default, 37.55 upgraded (fandom) | 294 | yes | no | ARX only since 9 Dec 2026 | Manifest Scan Neutraliser, Emissions Sink Stabiliser |
| Type-9 Heavy | Lakon Spaceways | L | 76,555,842 | bulk freighter | 11 | 9.15 [6.73] | 788 | no | yes | credits | |
| Corsair | Gutamaya | M | 79,304,750 | combat multirole | 10 | 13.58 [12.04] | 318 | yes | no | credits (ARX Apr 2025) | 3M 3L hardpoints |
| Beluga Liner | Saud Kruger | L | 84,532,780 | passenger, luxury | 12 | 10.62 [9.59] | 368 | no | yes | credits | |
| Type-10 Defender | Lakon Spaceways | L | 124,755,342 | heavy combat, AFK turrets | 12 (2) | 6.98 [5.88] | 532 | no | yes | credits | |
| Anaconda | Faulcon DeLacy | L | 146,969,451 | multirole, legacy explorer | 13 (1) | 9.66 [8.54] | 468 | no | yes | credits | about 80 ly engineered (community) |
| Federal Corvette | Core Dynamics | L | 180,327,022 (table) or 187,969,450 (ship page) | combat | 13 (2) | 6.31 [6.03] | 616 | no | yes | credits (rank Rear Admiral) | |
| Caspian Explorer | Zorgon Peterson | L | 194,861,290 (ship page) or 201,699,840 (SCO page) | long-range explorer | 14 | 21.83 default, 44.68 upgraded (fandom) | not captured | yes | yes (Mk II bay) | credits since 23 Mar 2026 (ARX 2 Dec 2025) | about 90 ly engineered (official); 544 to 556 ly neutron jumps |
| Imperial Cutter | Gutamaya | L | 203,745,220 (table) or 208,969,451 (ship page) | bulk freighter, tank | 12 (2) | 8.21 [7.57] | 792 | no | yes | credits (rank Duke) | |
| Panther Clipper Mk II | Zorgon Peterson | L | 301,348,586 (table and ship page) or 301,388,902 (SCO page) | bulk freighter | 12 (2) | 12.52 [10.68] | 1,238 | yes | yes | credits since 30 Oct 2025 (ARX 22 Jul 2025) | Mk II cargo racks |
| Anaconda Mk II | Faulcon DeLacy | L | 384,958,850 (ship page) or 337,801,391 (SCO page) | heavy multirole | 17 incl. 2 x class 5 military and 1 x class 6 cargo reserved | 20.48 default, 49.01 upgraded (fandom) | 750 | yes | yes (Mk II bay) | ARX only since 20 Oct 2026 | 2S 4L 1 huge, 8 utility |

### C.2 Ship-launched vessels and capital hulls

| vessel | manufacturer | cost | notes |
|---|---|---|---|
| F63 Condor, Gu-97, Taipan, XG7, XG8, XG9 | Core Dynamics, Gutamaya, Faulcon DeLacy, Guardian hybrids | fighter bay plus per-fighter rebuild cost | ship-launched fighters; Guardian types need Technology Broker unlocks |
| Nomad SLV | Faulcon DeLacy | credits since 5 Nov 2026 (ARX 16,520 from 30 Jun 2026) | ship-launched vessel for Mk I or Mk II Vessel Bays; Mk II Biological Scanner; 500 m minimum launch altitude; credits version 6 redeploys before restock |
| Drake-Class Carrier | Brewer Corporation | 5,000,000,000 | 16 pads, 500 ly, 25,000 t (section 1.17) |
| Javelin-Class Squadron Carrier | Brewer Corporation | 25,000,000,000 | 32 pads, 60,000 t, squadron-owned (Vanguards, Aug 2025) |
| Colonisation Ship | | n/a | 32 pads, primary port construction (section 1.10) |

### C.3 Engineered jump range figures found (for the "max range potential" column)

| ship | engineered_range_ly | source |
|---|---|---|
| Mandalay | about 95 | official 4.4.2.0 note (fully engineered, standard SCO FSD, full fuel, moderate downsizing) |
| Caspian Explorer | about 90; 544 to 556 ly single neutron jumps | official 4.4.2.0 note; fandom Caspian page |
| Anaconda | about 80 | roguey, Steam (community) |
| Diamondback Explorer | about 70 (41.6 with A-rated modules) | roguey (community) |
| Asp Explorer | about 65 | roguey, Steam (community) |
| Beluga Liner | about 35 | roguey |
| Orca | about 25 | roguey |
| Anaconda Mk II | 49.01 upgraded, unengineered | fandom |
| Copperhead | 37.55 upgraded, unengineered | fandom |

For every other hull the app should compute range from the vendored coriolis-data: range = (optimal_mass / total_mass) x (fuel_per_jump / fuelmul) ^ (1 / fuelpower), with optimal_mass, fuelmul and fuelpower from the FSD entry, Increased Range G5 multiplying optimal mass, Mass Manager adding to it, and the Guardian booster adding a flat 4.0 to 10.5 ly. This is Coriolis's published formula (EDCD/coriolis Calculations.js); it was not re-fetched on 2026-12-17.

### C.4 Sources for section C (read 2026-12-17)

- https://elite-dangerous.fandom.com/wiki/Ships (specification and hardpoint tables)
- https://elite-dangerous.fandom.com/wiki/Kestrel_Mk_II ; https://elite-dangerous.fandom.com/wiki/Lynx_Highliner ; https://elite-dangerous.fandom.com/wiki/Copperhead ; https://elite-dangerous.fandom.com/wiki/Caspian_Explorer ; https://elite-dangerous.fandom.com/wiki/Anaconda_Mk_II ; https://elite-dangerous.fandom.com/wiki/Panther_Clipper_Mk_II ; https://elite-dangerous.fandom.com/wiki/Type-11_Prospector ; https://elite-dangerous.fandom.com/wiki/Mandalay ; https://elite-dangerous.fandom.com/wiki/Nomad ; https://elite-dangerous.fandom.com/wiki/Frame_Shift_Drive_(SCO) (SCO-optimised list and alternate prices) ; https://elite-dangerous.fandom.com/wiki/Federal_Corvette ; https://elite-dangerous.fandom.com/wiki/Imperial_Cutter ; https://elite-dangerous.fandom.com/wiki/Drake-Class_Carrier
- https://www.elitedangerous.com/news/updates/4-4-2-0 (rebalance and range clarification) ; https://www.elitedangerous.com/news/updates/4-5-0-0 (Copperhead) ; https://www.elitedangerous.com/news (ARX pricing news of 1 Jul 2025)
- https://roguey.co.uk/elite-dangerous/ships/ ; https://www.newp.io/ships ; coriolis-data ship JSON files under https://raw.githubusercontent.com/EDCD/coriolis-data/master/ships/
## D. Verification status and open items

### D.1 Hosts that could not be read on 2026-12-17

| host | result | effect |
|---|---|---|
| inara.cz | 503 to the fetcher; bot-verification gate in the browser (not clicked) | no Inara content used; Inara named only as a tool |
| canonn.science | timeouts | exobiology values via ED-DSN's republication of Canonn's list |
| spansh.co.uk tool pages | script-only, no text | Spansh named as a tool, behavior unverified |
| reddit.com | not used | |
| edsm.net Galactic Mapping | 403 | |
| elitedangerousutilities.azurewebsites.net | timeouts | nearest RES/CNB tool unverified |
| steamcommunity.com | 429 after many fetches | some threads read in the browser instead |
| elitedangerous.com, fandom, massivelyop, frontier forums | refused the fetcher (403, 402) but loaded in the browser pane | read in full |

### D.2 Price and spec discrepancies between pages (keep both until the app checks the live shipyard)

| item | value_a | value_b |
|---|---|---|
| Panther Clipper Mk II hull | 301,348,586 (Ships table, ship page) | 301,388,902 (SCO page) |
| Anaconda Mk II hull | 384,958,850 (ship page) | 337,801,391 (SCO page; a test-server price "just over 337 million at Shinrarta Dezhra with the Elite discount" was also reported) |
| Caspian Explorer hull | 194,861,290 (ship page) | 201,699,840 (SCO page) |
| Lynx Highliner hull | 69,289,470 (ship page) | 60,801,508 (SCO page) |
| Cobra Mk V hull | 1,989,461 (table) | 1,993,861 (SCO page) |
| Kestrel Mk II hull | 12,525,276 (fandom) | 14,273,820 (coriolis-data) |
| Python Mk II hull | 67,527,361 (fandom) | 79,007,011 (roguey) |
| Imperial Cutter hull | 203,745,220 (table) | 208,969,451 (ship page) |
| Federal Corvette hull | 180,327,022 (table) | 187,969,450 (ship page) |
| Concha Biconcavis value | 16,777,215 (fandom; equals 2^24 - 1, likely a display cap) | 19,010,800 (Canonn list via ED-DSN) |
| Fonticulua Fluctus value | 16,777,215 (fandom) | 20,000,000 (Canonn list) |
| Bacterium Nebulus value | 9,116,600 (fandom) | 5,289,900 (Canonn list) |
| Bacterium Scopulum value | 8,633,800 (fandom) | 4,934,500 (Canonn list) |
| Amphora Plant, Crystalline Shard | 3,626,400 (fandom) | 1,628,800 (Canonn list) |
| Anemone Croceum | 3,399,800 (fandom) | 1,499,900 (Canonn list) |
| Sinuous Tuber Albidum | 3,425,600 (fandom) | 1,514,500 (Canonn list) |
| Brain Tree Aureum, Gypseeum, Lindigoticum, Ostrinum, Puniceum | 3,565,100 (fandom) | 1,593,700 (Canonn list) |
| Tussock Ventusa | 3,277,700 (fandom) | 3,227,700 (Canonn list) |
| Pranav Antal organics bonus | +30% (fandom) | +50% (flcsheets) |
| Colonisation primary port surcharge | 30% (fandom Coriolis) | 20% (newp.io), about 16% (fandom Outpost) |
| Thargoid Scout bond | 80,000 (fandom Bonds) | 65,000 to 75,000 (Frontier dev post, Feb 2023) |
| Carrier decommission fee | 125,000,000 (fandom) | 150,000,000 (owners' test, 2021) |

### D.3 Not verified from a fetched page (state as unverified in the app)

1. Every credits-per-hour and merits-per-hour figure: all are player reports from 2020 to 2026; the one 2026 guide on the subject (boostroom, 2 Sep 2026) says no guaranteed figure exists.
2. Every "typical_build" total: derived from fetched hull and module prices; no page publishes fitted totals except EDSY's 118,603,850 Cr for the AXI meta Chieftain and PTN's "about 700 million" AFK Type-10.
3. Live 2026 commodity prices (platinum 230,000 to 300,000 assumed), the amount of the 4.5.0.2 illegal-commodity price increase, and the September 2026 mining rebalance multipliers.
4. Powerplay: the 07:00 UTC Thursday tick, the 31 Oct 2024 launch day, whether Power modules accept engineer blueprints in game (coriolis-data says yes), and merit rates.
5. Exobiology species with two published values (D.2), Canonn's own pages, the "1% FSD damage per neutron boost" figure and the 80% repair threshold, fuel scoop rate by star class (no source gives one).
6. Passenger payouts for 2025 to 2026 and the effect of Law & Disorder's passive scanning on the Robigo loop.
7. Fleet carrier: tritium formula, refund varying with ownership time, Squadron Carrier service list, layout ARX price.
8. On foot: settlement theme list and count, the alarm panel's authorisation level (1, 2 or 3 in different sources), suit grade stock at Pioneer Supplies, consumable carry counts, the Terra Velasquez covert mission count.
9. Combat: Checkpoints under Criminal-system rules, Omnipol response times (15 s / 90 s / 2 min from a YouTube digest), the number of ship notoriety levels (4, fandom only), whether the 10,000,000 Cr prison loan replaces the rank-scaled loan table, named RES and massacre systems (faction states change).
10. Thargoids: "Thargoid Wake" as an activity (only the old material "Thargoid Wake Data" surfaced); the state of barnacle matrix sites beyond "evolved into dormant Spires".
11. Ships: credits-release dates for Cobra Mk V and Corsair; the live credit prices of Anaconda Mk II and Copperhead; Kestrel Mk II and Lynx Highliner stock jump and cargo; navy rank names for Courier, Clipper, Dropship, Assault Ship and Gunship (from memory); engineered ranges other than the sourced rows in C.3.
12. Journal and Status.json: no page read documents new fields for Crime Tiers, ship notoriety or Unconfirmed Bounties after 4.5.0.0; the v38 manual PDF was downloaded but not parsed (no PDF reader available); v39 and v40 URLs returned 404.
13. Dirty Drive Tuning numbers (the fandom page is missing; only the engineer list from the Thrusters page was read).

### D.4 What the app should pull live rather than hard-code

- Commodity prices and demand (platinum, colonization goods, rares): Spansh or Inara APIs, with the data age shown.
- Hotspots and ring reserves: edtools.cc or Spansh bodies data.
- Faction states, war and civil war systems, Criminal systems, Record Cleaner and Criminal Market locations: galaxy map filters exist in game; EDDN-fed sources for the app.
- Community goals: Inara community goals page or the official list.
- Powerplay system states and markers: weekly, Thursday tick.
- Ship and module prices: the vendored coriolis-data, checked against the live shipyard when the player docks (Journal Shipyard and Market events).
- Everything in D.3 should carry an "unverified" badge until a player report or a fetched page confirms it.
