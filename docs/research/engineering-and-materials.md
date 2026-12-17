# Elite Dangerous engineering and materials: research notes

Research date: 2026-12-17. Game build at time of writing: 4.5.0.2 (Odyssey, "Live" 4.x branch). All tables use one row per item and a fixed column order so they can be converted to YAML. Every source is listed in section 9 with its URL and the date it was read. Material names and module names are quoted as the game spells them (British spelling such as "Armour" and "Sulphur"), prose is US English.

Verification status is marked inline. "Verified" means read from an official page, a Fandom wiki page, or a data file during this research. "Unverified" means taken from community guides or earlier knowledge and not re-checked; treat those cells as provisional.

## 1. Game state (December 2026)

### 1.1 Current version

| Field | Value |
|---|---|
| Live build | 4.5.0.2, released 2026-12-17 (hotfix to 4.5.0.0 "Law & Disorder", released 2026-12-09) |
| Branch | Odyssey 4.x ("Live"). Horizons 3.8 ("Legacy") is frozen and receives no content. |
| Platforms | PC only (console development ended 2022-03-10). |
| Expansion status | Odyssey is required for on-foot content; all 4.x ship content (SCO drives, new ships, Powerplay 2.0, colonisation, Operations) is available to Horizons-on-4.0 players as well. |

### 1.2 Updates 2024 to 2026 and what each changed

| Date | Version | Name | Content relevant to engineering, materials or ships |
|---|---|---|---|
| 2024-02-26 | 4.0.18.0 | Update 18 | Thargoid Titans become attackable; Guardian Nanite Torpedo Pylon added. |
| 2024-04-09 | 4.0.18.02 | SCO update | Frame Shift Drive (SCO) introduced (Supercruise Overcharge). |
| 2024-05-07 | 4.0.18.04 | Python Mk II | First ship sold early for ARX (pre-built "Stellar" and "Standard" packs); SCO drives in all sizes 2 to 7. |
| 2024-08-06 | 4.0.18.08 | Type-8 update | Engineering rebalance (section 1.3). Type-8 Transporter. |
| 2024-10-22 | 4.0.19.0 | Ascendancy | Powerplay 2.0: merits, ranks 1 to 100+, every Power eventually unlocks all 12 Powerplay modules (section 1.4). Mandalay. |
| 2024-12-13 | 4.0.19.x | Cobra Mk V | 10th anniversary. Titan Cocijo destroyed at Sol on 2024-12-18; the Second Thargoid War ended. Participants received one pre-engineered V1 SCO FSD of each class 2A to 7A. |
| 2025-02-26 | 4.1.0.0 | Trailblazers | System Colonisation, Refinery Contact. |
| 2025-04-08 | 4.1.x | Corsair | Corsair ship. |
| 2025-07-22 | 4.1.x | Panther Clipper Mk II | Panther Clipper Mk II, Mk II Cargo Rack. |
| 2025-08-19 | 4.2.0.0 | Vanguards | Squadron overhaul, Squadron (Javelin-class) carrier, squadron sharing of credits, ships, cargo and on-foot materials. |
| 2025-09-29 | 4.2.1.0 | | Type-11 Prospector, Mk II Mining Volley Repeater, Mk II Mining Multi-Limpet Controller. |
| 2025-11-11 | 4.2.2.0 | | Dodec T3 starport with Technology Broker; Powerplay care packages open automatically after 30 days (converted to credits if the material store is full). |
| 2025-12-02 | 4.3.0.0 | Caspian Explorer | Class 8 FSD (SCO) and Mk II Supercharge Optimised FSD (SCO) (Caspian Explorer only), Mk II Ablative Armour, Mk II Gravity Optimised Thrusters. Powerplay activity markers. |
| 2026-02-24 | 4.3.1.0 | | Kestrel Mk II, Mk II Agile Boost Thrusters, Mk II Plasma Shock Accelerator. |
| 2026-04-28 | 4.3.3.0 | | Lynx Highliner, Mk II Business and Economy Passenger Cabins. |
| 2026-06-30 | 4.4.0.0 | Operations | Operations (4-player co-op missions), Merc Coin currency, Merc Gear (pre-engineered modules and new blueprints bought with Merc Coin), SLV Nomad with Mk I and Mk II Vessel Bay, Mk II Biological Scanner. |
| 2026-09-02 | 4.4.1.0 | Rhino | Rhino SRV, planetary mining (Mining Rig Deployment Module, Planetary Mining Deposit Scanner), 13 new mineral commodities. |
| 2026-10-20 | 4.4.2.0 | Anaconda Mk II | Anaconda Mk II, ship rebalance pass. |
| 2026-12-09 | 4.5.0.0 | Law & Disorder | Crime and punishment overhaul, Copperhead ship, Kill Warrant Scanner removed from the game, new modules (section 1.5). |
| 2026-12-17 | 4.5.0.2 | | Hotfix. |

Source for dates: official update notes index and the Fandom "Content update history" page (section 9).

### 1.3 The 18.08 engineering rebalance (2024-08-06)

This is the single biggest change to how engineering works since material traders were added in 2018. Everything an older guide says about "rolling" is out of date.

1. Rolls are deterministic. Each roll adds a fixed percentage of progress toward the next grade, depending on the module grade being applied and the pilot's access level with that engineer. Once the bar is full the grade is complete. There is no random variance.

| Module grade | Access 1 | Access 2 | Access 3 | Access 4 | Access 5 |
|---|---|---|---|---|---|
| Grade 1 | 20% | 25% | 34% | 50% | 100% |
| Grade 2 | not allowed | 20% | 25% | 34% | 50% |
| Grade 3 | not allowed | not allowed | 20% | 25% | 34% |
| Grade 4 | not allowed | not allowed | not allowed | 20% | 25% |
| Grade 5 | not allowed | not allowed | not allowed | not allowed | 20% |

   Consequence: at access 5, a full G1 to G5 modification costs 1 + 2 + 3 + 4 + 5 = 15 rolls (34% rounds to 3 rolls). Each roll consumes one set of the grade's materials.

2. Material yields at the known Grade 4 and Grade 5 farming sites were raised (more sources per site and, in some cases, more units per source).
3. Mission rewards of materials were raised to as many as 24 units per mission.
4. Odyssey engineer unlock costs were reduced: Hero Ferrari's referral now needs 5 Settlement Defence Plans, Kit Fowler's invite 5 Opinion Polls, Wellington Beck's invite 15 media items in total, Yarden Bond's invite 5 Smear Campaign Plans.
5. Power Regulators were removed from all on-foot engineering recipes.
6. Suit backpack capacities were increased.
7. Completing a Thargoid-attacked system awarded materials (120, 60 or 18 units by tier) while the war was running; this is historical now.

### 1.4 Powerplay 2.0 and Powerplay modules

Powerplay modules are not engineered at an engineer, but they are "the other unlock tree" an engineering tracker has to know about, because they are bought with rank and then engineered normally.

Rank thresholds (same for every Power): rank 1 after the first five weekly assignments, rank 2 at 2,000 merits, 3 at 5,000, 4 at 9,000, 5 at 15,000, then +8,000 merits per rank (rank 10 at 55,000, rank 50 at 375,000, rank 100 at 775,000). Defecting resets merit progress. Care packages (materials and credits) are awarded at ranks that do not grant a module or a Power-specific reward.

Each Power unlocks all 12 modules, in a different order. The Power's own historic module always comes first at rank 34. Rank at which each module becomes available:

| Module | Aisling Duval | Archon Delaine | Arissa Lavigny-Duval | Denton Patreus | Edmund Mahon | Felicia Winters | Jerome Archer | Li Yong-Rui | Nakato Kaine | Pranav Antal | Yuri Grom | Zemina Torval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Advanced Plasma Accelerator | 44 | 57 | 39 | 34 | 76 | 83 | 70 | 97 | 83 | 97 | 44 | 39 |
| Concord Cannon | 63 | 88 | 76 | 83 | 39 | 50 | 63 | 50 | 34 | 70 | 88 | 97 |
| Containment Missile | 76 | 39 | 83 | 63 | 63 | 70 | 44 | 70 | 63 | 44 | 34 | 57 |
| Cytoscrambler | 97 | 34 | 88 | 97 | 97 | 97 | 76 | 88 | 91 | 76 | 97 | 88 |
| Enforcer Cannon | 83 | 76 | 57 | 76 | 50 | 76 | 50 | 39 | 57 | 34 | 50 | 70 |
| Imperial Hammer | 39 | 91 | 34 | 44 | 88 | 88 | 88 | 76 | 76 | 91 | 76 | 44 |
| Mining Lance | 50 | 70 | 44 | 39 | 83 | 91 | 97 | 83 | 97 | 57 | 91 | 34 |
| Pacifier Frag-Cannon | 91 | 44 | 97 | 88 | 91 | 39 | 34 | 91 | 88 | 83 | 57 | 76 |
| Pack-Hound Missile Rack | 70 | 63 | 63 | 57 | 44 | 63 | 57 | 34 | 44 | 39 | 39 | 63 |
| Prismatic Shield Generator | 34 | 83 | 50 | 50 | 57 | 57 | 83 | 63 | 70 | 88 | 70 | 50 |
| Pulse Disruptor | 88 | 50 | 91 | 91 | 70 | 34 | 39 | 57 | 50 | 50 | 63 | 91 |
| Retributor | 57 | 97 | 70 | 70 | 34 | 44 | 91 | 44 | 39 | 63 | 83 | 83 |

Source: Fandom "Powerplay" page, section "Power Module Unlock Matrix" (community-collected; verified against the page on 2026-12-17, not against the game).

### 1.5 Law & Disorder (4.5.0.0) changes that touch engineering data

1. The Kill Warrant Scanner was removed from the game. Any blueprint dataset still has KWS blueprints (Fast Scan, Long Range, Wide Angle, Lightweight, Reinforced, Shielded) and five engineers listed as offering it: Tiana Fortune (G5), Etienne Dorn (G5), Juri Ishmaak (G3), Bill Turner (G3), Lori Jameson (G3). Mark those as legacy. The 18.08 rebalance notes and the Fandom engineer table were written before the removal and still list KWS; the engineer tables in this document omit it and say so.
2. New modules: Scanner Scrambler, FSD Destabiliser Mine Launcher, plus two Copperhead-exclusive modules, Manifest Scan Neutraliser and Emissions Sink Stabiliser. No engineering blueprints for these were found in any dataset (section 6).
3. Interstellar Factors were removed (bounty and fine clearing moved into the new crime system). "Anarchy" government was renamed "Criminal". Material trader availability rules on the Fandom page still say "anarchy"; read it as "Criminal".
4. Copperhead pre-built packs: Standard 16,520 ARX, Stellar 33,000 ARX, Galactic 60,000 ARX.

### 1.6 Other engineering-adjacent changes since 2024

1. SCO drives are engineered by the same FSD engineers with the same FSD blueprints (Increased Range, Faster Boot Sequence, Shielded) and experimentals (Mass Manager, Deep Charge, Thermal Spread, Stripped Down, Double Braced). G5 FSD engineers: Felicity Farseer, Elvira Martuuk, Mel Brandon. G3: Professor Palin, Colonel Bris Dekker, Chloe Sedesi. The class 8 SCO and the Mk II SCO (Caspian Explorer only) follow the same rule.
2. Pre-engineered V1 SCO drives ("PESCO") are sold by human Technology Brokers in every class 2A to 7A (8A listed as to be determined). They carry both Increased Range and Faster Boot Sequence, which cannot be combined by normal engineering, and accept an experimental effect at an FSD engineer. Costs per class are in section 7.3.
3. Operations (4.4.0.0) introduced Merc Coin (cap 9,999 held, soft weekly earning limit 1,000) spent on Merc Gear: pre-engineered hardpoints, core and optional modules, and two new blueprints seen in the EDSY data (Thermal Plasma Conversion for plasma accelerators, Scoop Rate Enhanced for fuel scoops). EDSY tags these with a `merccoin` cost field. Synthesis is free inside an Operation and material stocks are restored afterwards.
4. Vanguards (4.2.0.0) allows squadron members to share on-foot materials through the squadron carrier (Fandom content history; mechanics not verified here).
5. Community Goal rewards remain the only source of several pre-engineered modules (section 7.4).

## 2. Ship engineers (25)

Rules that apply to every ship engineer:

1. Discovery: eight are known from the start ("public"). The rest are revealed by a referral from another engineer once the player reaches access grade 3 with the referrer plus roughly a third to a half of the grade 4 bar. A game restart is sometimes needed for the referral message to arrive.
2. Invite: a career requirement (rank, reputation, distance travelled, or an activity count). Progress toward it shows in the right-hand panel Engineers tab.
3. Unlock: hand over the invitation item at the workshop (or pay credits or hand in vouchers). Grade 1 access opens at that point.
4. Access grade 2 to 5: raised by crafting (each roll adds reputation) and, at most workshops, by selling exploration data, commodities, bounty vouchers or combat bonds there. Fandom's credit thresholds for selling: grade 2 at 500,000 cr net profit, grade 3 at 2,000,000, grade 4 at 8,000,000, grade 5 at 16,000,000. Crafting alone reaches grade 5 in roughly 15 to 25 rolls.
5. An engineer never offers every grade of every module they take; the "max grade" per module below is the hard ceiling at that workshop.
6. Remote workshop: once unlocked, any blueprint already applied can be re-rolled and experimental effects applied from any station's Outfitting "Remote Workshop" for an extra fee, using the same materials. New blueprints and pins require a visit. Pinned blueprint: one per engineer, usable remotely.
7. Permit systems: Sirius (Marco Qwent), Sol (Colonel Bris Dekker), Alioth (Bill Turner), Achenar (Tiana Fortune), Shinrarta Dezhra (Lori Jameson, needs any Elite rank).
8. Colonia engineers (Etienne Dorn, Marsha Hicks, Mel Brandon, Petra Olmanova) are about 22,000 ly from the bubble. Chloe Sedesi is in the Witch Head Nebula (~900 ly).

Inara URLs follow `https://inara.cz/elite/engineer/<id>/`. Inara refused automated reads during this research (bot check), so only the IDs confirmed from search results are given; the rest are marked unverified. The FDev engineer ID is the `EngineerID` field written in the journal `EngineerProgress` and `EngineerCraft` events, which is the key an app should store.

Column key: Max grade list uses the game's module names; "DSS" is Detailed Surface Scanner, "AFMU" is Auto Field-Maintenance Unit. Kill Warrant Scanner entries are omitted (removed 4.5.0.0).

| # | Engineer | Workshop | System | Body | Permit | Discovered via | Invite requirement | Unlock (hand over at workshop) | Extra ways to raise access | Modules (max grade) | FDev EngineerID | Inara ID |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Felicity Farseer | Farseer Inc | Deciat | 6 a | no | public | Exploration rank Scout or higher | 1 Meta-Alloys | sell exploration data | Frame Shift Drive G5; Detailed Surface Scanner G3; Sensors G3; Thrusters G3; FSD Interdictor G1; Power Plant G1; Shield Booster G1 | 300100 | 1 (verified) |
| 2 | Elvira Martuuk | Long Sight Base | Khun | 5 | no | public | Travel at least 300 ly from the starting system | 3 Soontill Relics | sell exploration data | Frame Shift Drive G5; Shield Generator G3; Thrusters G2; Shield Cell Bank G1 | 300160 | unverified |
| 3 | Tod "The Blaster" McQuinn | Trophy Camp | Wolf 397 | Trus Madi | no | public | Earn 15 bounty vouchers | 100,000 cr of bounty vouchers | hand in bounty vouchers | Multi-cannon G5; Rail Gun G5; Fragment Cannon G3; Cannon G2 | 300260 | unverified |
| 4 | Liz Ryder | Demolition Unlimited | Eurybia | Makalu | no | public | Cordial or higher with Eurybia Blue Mafia | 200 Landmines | sell commodities | Missile Rack G5; Seeker Missile Rack G5; Torpedo Pylon G5; Mine Launcher G3; Hull Reinforcement Package G1; Armour G1 | 300080 | unverified |
| 5 | The Dweller | Black Hide | Wyrd | A 2 | no | public | Deal with 5 black markets | 500,000 cr | sell commodities | Power Distributor G5; Pulse Laser G4; Burst Laser G3; Beam Laser G3 | 300180 | 4 (verified) |
| 6 | Lei Cheung | Trader's Rest | Laksak | A 1 | no | referral: The Dweller | Trade with at least 50 markets | 200 Gold | none | Shield Generator G5; Detailed Surface Scanner G5; Sensors G5; Shield Booster G3 | 300120 | unverified |
| 7 | Selene Jean | Prospector's Rest | Kuk | B 3 | no | referral: Tod McQuinn | Mine at least 500 t of ore | 10 Painite | sell commodities or exploration data | Armour G5; Hull Reinforcement Package G5 | 300210 | unverified |
| 8 | Hera Tani | The Jet's Hole | Kuwemaki | A 3 a | no | referral: Liz Ryder | Imperial Navy rank Outsider or higher | 50 Kamitra Cigars | sell commodities | Power Plant G5; Detailed Surface Scanner G5; Power Distributor G3; Sensors G3 | 300090 | unverified |
| 9 | Broo Tarquin | Broo's Legacy | Muang | 5 a | no | referral: Hera Tani | Combat rank Competent or higher | 50 Fujin Tea | hand in bounty vouchers | Beam Laser G5; Burst Laser G5; Pulse Laser G5 | 300030 | unverified |
| 10 | Marco Qwent | Qwent Research Base | Sirius | Lucifer | Sirius permit (Sirius Corporation reputation) | referral: Elvira Martuuk | Allied with Sirius Corporation | 25 Modular Terminals | sell commodities | Power Plant G4; Power Distributor G3 | 300200 | 7 (verified) |
| 11 | Zacariah Nemo | Nemo Cyber Party Base | Yoru | 4 | no | referral: Elvira Martuuk | Friendly or higher with Party of Yoru | 25 Xihe Biomorphic Companions | sell commodities | Fragment Cannon G5; Multi-cannon G3; Plasma Accelerator G2 | 300050 | unverified |
| 12 | Didi Vatermann | Vatermann LLC | Leesti | 1 a | no | referral: Selene Jean | Trade rank Merchant or higher | 50 Lavian Brandy | none | Shield Booster G5; Shield Generator G3 | 300000 | unverified |
| 13 | Colonel Bris Dekker | Dekker's Yard | Sol | Iapetus | Sol permit (Federal Navy rank Petty Officer) | referral: Juri Ishmaak | Friendly or higher with the Federation | 1,000,000 cr of combat bonds | none | FSD Interdictor G4; Frame Shift Drive G3 | 300140 | unverified |
| 14 | Juri Ishmaak | Pater's Memorial | Giryak | 2 a | no | referral: Felicity Farseer | Earn at least 50 combat bonds | 100,000 cr of combat bonds | hand in combat bonds | Detailed Surface Scanner G5; Mine Launcher G5; Sensors G5; Frame Shift Wake Scanner G3; Manifest Scanner G3; Missile Rack G3; Seeker Missile Rack G3; Torpedo Pylon G3 | 300250 | unverified |
| 15 | Professor Palin | Abel Laboratory | Arque | 4 e | no | referral: Marco Qwent | Travel at least 5,000 ly from the starting system | 25 Sensor Fragments | sell exploration data | Thrusters G5; Frame Shift Drive G3 | 300220 | unverified |
| 16 | Chloe Sedesi | Cinder Dock | Shenve | A 6 | no | referral: Marco Qwent | Travel at least 5,000 ly from the starting system | 25 Sensor Fragments | sell exploration data | Thrusters G5; Frame Shift Drive G3 | 300300 | 25 (verified) |
| 17 | Bill Turner | Turner Metallics Inc | Alioth | 4 a | Alioth permit (Alliance reputation) | referral: Selene Jean | Friendly or higher with the Alliance | 50 Bromellite | none | Sensors G5; Plasma Accelerator G5; Detailed Surface Scanner G5; AFMU G3; Frame Shift Wake Scanner G3; Fuel Scoop G3; Life Support G3; Manifest Scanner G3; Refinery G3 | 300010 | unverified |
| 18 | Lori Jameson | Jameson Base | Shinrarta Dezhra | A 1 | Founders World permit (any Elite rank) | referral: Marco Qwent | Combat rank Dangerous or higher | 25 Kongga Ale | sell exploration data | Detailed Surface Scanner G5; Sensors G5; AFMU G4; Fuel Scoop G4; Life Support G4; Refinery G4; Frame Shift Wake Scanner G3; Manifest Scanner G3; Shield Cell Bank G3 | 300230 | unverified |
| 19 | Ram Tah | Phoenix Base | Meene | AB 5 d | no | referral: Lei Cheung | Exploration rank Surveyor or higher | 50 Classified Scan Databanks | sell exploration data | Chaff Launcher G5; Electronic Countermeasure G5; Heat Sink Launcher G5; Point Defence G5; Collector Limpet Controller G4; Fuel Transfer Limpet Controller G4; Prospector Limpet Controller G4; Hatch Breaker Limpet Controller G3 | 300110 | unverified |
| 20 | Tiana Fortune | Fortune's Loss | Achenar | 4 a | Achenar permit (Imperial Navy rank Squire) | referral: Hera Tani | Friendly or higher with the Empire | 50 Decoded Emission Data | sell commodities | Sensors G5; Manifest Scanner G5; Frame Shift Wake Scanner G5; Collector Limpet Controller G5; Fuel Transfer Limpet Controller G5; Hatch Breaker Limpet Controller G5; Prospector Limpet Controller G5; Detailed Surface Scanner G3; FSD Interdictor G3 | 300270 | unverified |
| 21 | The Sarge | The Beach | Beta-3 Tucani | 2 b a | no | referral: Juri Ishmaak | Federal Navy rank Midshipman or higher | 50 Aberrant Shield Pattern Analysis | sell exploration data | Cannon G5; Collector Limpet Controller G5; Fuel Transfer Limpet Controller G5; Hatch Breaker Limpet Controller G5; Prospector Limpet Controller G5; Rail Gun G3 | 300040 | unverified |
| 22 | Etienne Dorn | Kraken's Retreat | Los (Colonia) | A 2 b | no | referral: Liz Ryder | Trade rank Dealer or higher | 25 Occupied Escape Pods | none | Detailed Surface Scanner G5; Frame Shift Wake Scanner G5; Life Support G5; Manifest Scanner G5; Plasma Accelerator G5; Power Distributor G5; Power Plant G5; Sensors G5; Rail Gun G5 | 300290 | unverified |
| 23 | Marsha Hicks | The Watchtower | Tir (Colonia) | A 2 | no | referral: The Dweller | Exploration rank Surveyor or higher | 10 Osmium | none | Cannon G5; Collector Limpet Controller G5; Fragment Cannon G5; Fuel Scoop G5; Fuel Transfer Limpet Controller G5; Hatch Breaker Limpet Controller G5; Multi-cannon G5; Prospector Limpet Controller G5; Refinery G5 | 300150 | unverified |
| 24 | Mel Brandon | The Brig | Luchtaine (Colonia) | A 1 c | no | referral: Elvira Martuuk | Friendly or higher with Colonia Council | 100,000 cr of bounty vouchers | none | Beam Laser G5; Burst Laser G5; Pulse Laser G5; Shield Generator G5; Thrusters G5; Shield Booster G5; Frame Shift Drive G5; FSD Interdictor G5; Shield Cell Bank G4 | 300280 | unverified |
| 25 | Petra Olmanova | Sanctuary | Asura (Colonia) | 1 a | no | referral: Tod McQuinn | Combat rank Expert or higher | 200 Progenitor Cells | none | Armour G5; AFMU G5; Chaff Launcher G5; Electronic Countermeasure G5; Heat Sink Launcher G5; Hull Reinforcement Package G5; Mine Launcher G5; Missile Rack G5; Point Defence G5; Seeker Missile Rack G5; Torpedo Pylon G5 | 300130 | unverified |

Notes on individual rows:

1. Engineers whose module list previously included Kill Warrant Scanner: Tiana Fortune G5, Etienne Dorn G5, Juri Ishmaak G3, Bill Turner G3, Lori Jameson G3. Removed from the table because the module no longer exists (4.5.0.0).
2. Referral tree (who reveals whom): Elvira Martuuk reveals Marco Qwent, Zacariah Nemo and Mel Brandon. Marco Qwent reveals Professor Palin, Chloe Sedesi and Lori Jameson. Felicity Farseer reveals Juri Ishmaak. Juri Ishmaak reveals Colonel Bris Dekker and The Sarge. Liz Ryder reveals Hera Tani and Etienne Dorn. Hera Tani reveals Broo Tarquin and Tiana Fortune. The Dweller reveals Lei Cheung and Marsha Hicks. Lei Cheung reveals Ram Tah. Tod McQuinn reveals Selene Jean and Petra Olmanova. Selene Jean reveals Bill Turner and Didi Vatermann.
3. "Sell exploration data" raises access fastest when the data is sold at the workshop itself (Universal Cartographics contact inside the engineer base). Felicity Farseer and Lori Jameson are the usual targets for this.
4. The workshop system address and market ID for every engineer are in EDCD FDevIDs `engineers.csv` (section 9), which lets an app match `Docked` events to an engineer base.
5. Chloe Sedesi mirrors Professor Palin's offer (Thrusters G5, FSD G3) and the same unlock, so a player who did Palin does not need her and vice versa.

## 3. Odyssey (on-foot) engineers (13)

Odyssey engineers have no access grades. Once the invite requirement is met and the engineer is unlocked, every modification they offer is available at once. Modifications are applied to a suit or hand weapon in exchange for Odyssey micro-resources (Assets, Goods, Data) plus credits; each item has a fixed number of modification slots (four at grade 5, fewer at lower grades, and the suit or weapon must be upgraded to grade 5 at Pioneer Supplies to open all slots). Unlock costs shown are the post-18.08 values.

| # | Engineer | Base | System | Body | Discovered via | Invite requirement | Referral item (unlocks the next engineer) | Suit modifications | Weapon modifications | FDev EngineerID | Inara ID |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Domino Green | The Jackrabbit | Orishis | 4 | public | Travel 100 ly in Apex Interstellar Transport shuttles | 5 Push (reveals Kit Fowler) | Enhanced Tracking; Extra Backpack Capacity; Reduced Tool Battery Consumption | Greater Range; Stability | 400002 | 27 (verified) |
| 2 | Hero Ferrari | Nevermore Terrace | Siris | 5 c | public | Complete 10 on-foot conflict zones | 5 Settlement Defence Plans (reveals Wellington Beck) | Improved Jump Assist; Increased Air Reserves; Increased Sprint Duration | Faster Handling; Noise Suppressor | 400003 | 28 (verified) |
| 3 | Jude Navarro | Marshall's Drift | Aurai | 1 a | public | Complete 10 Restore or Reactivation missions | 5 Genetic Repair Meds (reveals Terra Velasquez) | Added Melee Damage; Damage Resistance; Extra Ammo Capacity | Magazine Size; Reload Speed | 400001 | unverified |
| 4 | Kit Fowler | The Last Call | Capoya | 2 | referral: Domino Green | Sell 5 Opinion Polls to bartenders | 5 Surveillance Equipment (reveals Yarden Bond) | Added Melee Damage; Extra Ammo Capacity; Faster Shield Regen | Magazine Size; Stowed Reloading | 400004 | unverified |
| 5 | Wellington Beck | Beck Facility | Jolapa | 6 a | referral: Hero Ferrari | Sell 15 in total of Classic Entertainment, Multimedia Entertainment or Cat Media to bartenders | 5 InSight Entertainment Suites (reveals Uma Laszlo) | Extra Backpack Capacity; Improved Battery Capacity; Reduced Tool Battery Consumption | Greater Range; Scope | 400005 | 30 (verified) |
| 6 | Terra Velasquez | Rascal's Choice | Shou Xing | 1 | referral: Jude Navarro | Complete 6 Covert Heist or Covert Theft missions | 15 Financial Projections (reveals Oden Geiger) | Combat Movement Speed; Increased Air Reserves; Increased Sprint Duration | Improved Hip Fire Accuracy; Noise Suppressor | 400006 | unverified |
| 7 | Yarden Bond | Salamander Bank | Bayan | 7 b | referral: Kit Fowler | Sell 5 Smear Campaign Plans to bartenders | none (end of chain) | Combat Movement Speed; Improved Jump Assist; Quieter Footsteps | Audio Masking; Faster Handling; Improved Hip Fire Accuracy | 400009 | 33 (verified) |
| 8 | Uma Laszlo | Laszlo's Resolve | Xuane | A 3 | referral: Wellington Beck | Reputation with Sirius Corporation at Unfriendly or lower | none (end of chain) | Damage Resistance; Faster Shield Regen | Headshot Damage; Reload Speed; Stowed Reloading | 400007 | 32 (verified) |
| 9 | Oden Geiger | Ankh's Promise | Candiaei | 9 c | referral: Terra Velasquez | Sell 20 in total of Biological Sample, Employee Genetic Data or Genetic Research to bartenders | none (end of chain) | Enhanced Tracking; Improved Battery Capacity; Night Vision | Scope; Stability | 400008 | unverified |
| 10 | Baltanos | The Divine Apparatus | Deriso (Colonia) | 3 a | public | Friendly reputation with Colonia Council | 10 Faction Associates (one of three for Yi Shen) | Combat Movement Speed; Improved Jump Assist; Increased Air Reserves; Increased Sprint Duration | Faster Handling; Improved Hip Fire Accuracy; Noise Suppressor | 400010 | 35 (verified) |
| 11 | Eleanor Bresa | Bresa Modifications | Desy (Colonia) | 7 a | public | Visit 5 settlements in the Colonia region | 10 Digital Designs (one of three for Yi Shen) | Added Melee Damage; Damage Resistance; Extra Ammo Capacity; Faster Shield Regen | Magazine Size; Reload Speed; Stowed Reloading | 400011 | unverified |
| 12 | Rosa Dayette | Rosa's Shop | Kojeara (Colonia) | 4 b | public | Sell 10 in total of Culinary Recipes or Cocktail Recipes to bartenders in Colonia | 10 Manufacturing Instructions (one of three for Yi Shen) | Enhanced Tracking; Extra Backpack Capacity; Improved Battery Capacity; Reduced Tool Battery Consumption | Greater Range; Scope; Stability | 400012 | unverified |
| 13 | Yi Shen | Eidolon Hold | Einheriar (Colonia) | 1 a | referral: Baltanos, Eleanor Bresa and Rosa Dayette together | Complete all three Colonia referral hand-ins | none | Night Vision; Quieter Footsteps | Audio Masking; Headshot Damage | 400013 | unverified |

Notes:

1. The three bubble chains are independent: Domino Green to Kit Fowler to Yarden Bond; Hero Ferrari to Wellington Beck to Uma Laszlo; Jude Navarro to Terra Velasquez to Oden Geiger. Only Yi Shen requires three referrals.
2. Uma Laszlo's requirement is the only negative-reputation unlock in the game; players who have Allied Sirius Corporation reputation (needed for Marco Qwent's permit) have to lose it, usually by attacking Sirius Corporation ships or completing missions against it.
3. All modification names above are the names the journal writes in `SuitUpgrade`/`UpgradeWeapon` and the `Modifiers` array (lower snake case variants such as `suit_increasedsprintduration`, `weapon_stability`). The FDev IDs come from `engineers.csv`.
4. The Odyssey item lists (which Asset, Good or Data each modification consumes) are present in EDEngineer's `blueprints.json` entries with `Type` "Suit" and "Weapon" (section 6.3); Fandom has them on each modification's page.

## 4. Materials

### 4.1 Storage rules

| Rule | Value |
|---|---|
| Three stores | Raw, Manufactured, Encoded. Each store is capped per material, not in total. Odyssey micro-resources are a separate store (section 4.7). |
| Cap per material by grade | Grade 1: 300. Grade 2: 250. Grade 3: 200. Grade 4: 150. Grade 5: 100. |
| Raw grades | Raw materials only go to grade 4 (cap 150). The raw trader has seven categories of four materials each. |
| Guardian and Thargoid materials | Same caps by grade, cannot be traded at material traders, consumed by technology brokers and a few blueprints. |
| Journal events | `Materials` (full inventory at login), `MaterialCollected`, `MaterialDiscarded`, `MaterialTrade`, `EngineerCraft` (`Ingredients`), `Synthesis` (`Materials`), `TechnologyBroker` (`Materials`, `Commodities`), `MissionCompleted` (`MaterialsReward`). All of them use the journal symbol column below, not the display name. |

The symbol and FDev ID columns come from EDCD FDevIDs `material.csv` (137 rows, read 2026-12-17); grade is the `rarity` column; the trader category is the `category` column. Material display names are as the game shows them.

### 4.2 Raw materials (28; grades 1 to 4; trader category numbers match the raw trader's rows)

| Category | Grade | In-game name | Journal symbol | Cap | FDev ID |
|---|---|---|---|---|---|
| Raw category 1 | 1 | Carbon | Carbon | 300 | 128672322 |
| Raw category 1 | 2 | Vanadium | Vanadium | 250 | 128672328 |
| Raw category 1 | 3 | Niobium | Niobium | 200 | 128672334 |
| Raw category 1 | 4 | Yttrium | Yttrium | 150 | 128672337 |
| Raw category 2 | 1 | Phosphorus | Phosphorus | 300 | 128672324 |
| Raw category 2 | 2 | Chromium | Chromium | 250 | 128672327 |
| Raw category 2 | 3 | Molybdenum | Molybdenum | 200 | 128672333 |
| Raw category 2 | 4 | Technetium | Technetium | 150 | 128672340 |
| Raw category 3 | 1 | Sulphur | Sulphur | 300 | 128672323 |
| Raw category 3 | 2 | Manganese | Manganese | 250 | 128672325 |
| Raw category 3 | 3 | Cadmium | Cadmium | 200 | 128672330 |
| Raw category 3 | 4 | Ruthenium | Ruthenium | 150 | 128672341 |
| Raw category 4 | 1 | Iron | Iron | 300 | 128672318 |
| Raw category 4 | 2 | Zinc | Zinc | 250 | 128672321 |
| Raw category 4 | 3 | Tin | Tin | 200 | 128672320 |
| Raw category 4 | 4 | Selenium | Selenium | 150 | 128672326 |
| Raw category 5 | 1 | Nickel | Nickel | 300 | 128672319 |
| Raw category 5 | 2 | Germanium | Germanium | 250 | 128672329 |
| Raw category 5 | 3 | Tungsten | Tungsten | 200 | 128672331 |
| Raw category 5 | 4 | Tellurium | Tellurium | 150 | 128672338 |
| Raw category 6 | 1 | Rhenium | Rhenium | 300 | 128837857 |
| Raw category 6 | 2 | Arsenic | Arsenic | 250 | 128672332 |
| Raw category 6 | 3 | Mercury | Mercury | 200 | 128672336 |
| Raw category 6 | 4 | Polonium | Polonium | 150 | 128672339 |
| Raw category 7 | 1 | Lead | Lead | 300 | 128850245 |
| Raw category 7 | 2 | Zirconium | Zirconium | 250 | 128672335 |
| Raw category 7 | 3 | Boron | Boron | 200 | 128850246 |
| Raw category 7 | 4 | Antimony | Antimony | 150 | 128672342 |

### 4.3 Manufactured materials (50 standard)

| Category | Grade | In-game name | Journal symbol | Cap | FDev ID |
|---|---|---|---|---|---|
| Alloys | 1 | Salvaged Alloys | SalvagedAlloys | 300 | 128673885 |
| Alloys | 2 | Galvanising Alloys | GalvanisingAlloys | 250 | 128673895 |
| Alloys | 3 | Phase Alloys | PhaseAlloys | 200 | 128673905 |
| Alloys | 4 | Proto Light Alloys | ProtoLightAlloys | 150 | 128673915 |
| Alloys | 5 | Proto Radiolic Alloys | ProtoRadiolicAlloys | 100 | 128673925 |
| Capacitors | 1 | Grid Resistors | GridResistors | 300 | 128673877 |
| Capacitors | 2 | Hybrid Capacitors | HybridCapacitors | 250 | 128673887 |
| Capacitors | 3 | Electrochemical Arrays | ElectrochemicalArrays | 200 | 128673897 |
| Capacitors | 4 | Polymer Capacitors | PolymerCapacitors | 150 | 128673907 |
| Capacitors | 5 | Military Supercapacitors | MilitarySupercapacitors | 100 | 128673917 |
| Chemical | 1 | Chemical Storage Units | ChemicalStorageUnits | 300 | 128673886 |
| Chemical | 2 | Chemical Processors | ChemicalProcessors | 250 | 128673896 |
| Chemical | 3 | Chemical Distillery | ChemicalDistillery | 200 | 128673906 |
| Chemical | 4 | Chemical Manipulators | ChemicalManipulators | 150 | 128673916 |
| Chemical | 5 | Pharmaceutical Isolators | PharmaceuticalIsolators | 100 | 128673926 |
| Composite | 1 | Compact Composites | CompactComposites | 300 | 128673884 |
| Composite | 2 | Filament Composites | FilamentComposites | 250 | 128673894 |
| Composite | 3 | High Density Composites | HighDensityComposites | 200 | 128673904 |
| Composite | 4 | Proprietary Composites | FedProprietaryComposites | 150 | 128673914 |
| Composite | 5 | Core Dynamics Composites | FedCoreComposites | 100 | 128673924 |
| Conductive | 1 | Basic Conductors | BasicConductors | 300 | 128673880 |
| Conductive | 2 | Conductive Components | ConductiveComponents | 250 | 128673890 |
| Conductive | 3 | Conductive Ceramics | ConductiveCeramics | 200 | 128673900 |
| Conductive | 4 | Conductive Polymers | ConductivePolymers | 150 | 128673910 |
| Conductive | 5 | Biotech Conductors | BiotechConductors | 100 | 128673920 |
| Crystals | 1 | Crystal Shards | CrystalShards | 300 | 128673878 |
| Crystals | 2 | Flawed Focus Crystals | UncutFocusCrystals | 250 | 128673888 |
| Crystals | 3 | Focus Crystals | FocusCrystals | 200 | 128673898 |
| Crystals | 4 | Refined Focus Crystals | RefinedFocusCrystals | 150 | 128673908 |
| Crystals | 5 | Exquisite Focus Crystals | ExquisiteFocusCrystals | 100 | 128673918 |
| Heat | 1 | Heat Conduction Wiring | HeatConductionWiring | 300 | 128673882 |
| Heat | 2 | Heat Dispersion Plate | HeatDispersionPlate | 250 | 128673892 |
| Heat | 3 | Heat Exchangers | HeatExchangers | 200 | 128673902 |
| Heat | 4 | Heat Vanes | HeatVanes | 150 | 128673912 |
| Heat | 5 | Proto Heat Radiators | ProtoHeatRadiators | 100 | 128673922 |
| Mechanical Components | 1 | Mechanical Scrap | MechanicalScrap | 300 | 128673881 |
| Mechanical Components | 2 | Mechanical Equipment | MechanicalEquipment | 250 | 128673891 |
| Mechanical Components | 3 | Mechanical Components | MechanicalComponents | 200 | 128673901 |
| Mechanical Components | 4 | Configurable Components | ConfigurableComponents | 150 | 128673911 |
| Mechanical Components | 5 | Improvised Components | ImprovisedComponents | 100 | 128673921 |
| Shielding | 1 | Worn Shield Emitters | WornShieldEmitters | 300 | 128673883 |
| Shielding | 2 | Shield Emitters | ShieldEmitters | 250 | 128673893 |
| Shielding | 3 | Shielding Sensors | ShieldingSensors | 200 | 128673903 |
| Shielding | 4 | Compound Shielding | CompoundShielding | 150 | 128673913 |
| Shielding | 5 | Imperial Shielding | ImperialShielding | 100 | 128673923 |
| Thermic | 1 | Tempered Alloys | TemperedAlloys | 300 | 128673879 |
| Thermic | 2 | Heat Resistant Ceramics | HeatResistantCeramics | 250 | 128673889 |
| Thermic | 3 | Precipitated Alloys | PrecipitatedAlloys | 200 | 128673899 |
| Thermic | 4 | Thermic Alloys | ThermicAlloys | 150 | 128673909 |
| Thermic | 5 | Military Grade Alloys | MilitaryGradeAlloys | 100 | 128673919 |

### 4.4 Encoded materials (30 standard)

| Category | Grade | In-game name | Journal symbol | Cap | FDev ID |
|---|---|---|---|---|---|
| Data Archives | 1 | Anomalous Bulk Scan Data | BulkScanData | 300 | 128681612 |
| Data Archives | 2 | Unidentified Scan Archives | ScanArchives | 250 | 128681618 |
| Data Archives | 3 | Classified Scan Databanks | ScanDatabanks | 200 | 128681624 |
| Data Archives | 4 | Divergent Scan Data | EncodedScanData | 150 | 128681630 |
| Data Archives | 5 | Classified Scan Fragment | ClassifiedScanData | 100 | 128681636 |
| Emission Data | 1 | Exceptional Scrambled Emission Data | ScrambledEmissionData | 300 | 128681614 |
| Emission Data | 2 | Irregular Emission Data | ArchivedEmissionData | 250 | 128681620 |
| Emission Data | 3 | Unexpected Emission Data | EmissionData | 200 | 128681626 |
| Emission Data | 4 | Decoded Emission Data | DecodedEmissionData | 150 | 128681632 |
| Emission Data | 5 | Abnormal Compact Emissions Data | CompactEmissionsData | 100 | 128681638 |
| Encoded Firmware | 1 | Specialised Legacy Firmware | LegacyFirmware | 300 | 128681610 |
| Encoded Firmware | 2 | Modified Consumer Firmware | ConsumerFirmware | 250 | 128681616 |
| Encoded Firmware | 3 | Cracked Industrial Firmware | IndustrialFirmware | 200 | 128681622 |
| Encoded Firmware | 4 | Security Firmware Patch | SecurityFirmware | 150 | 128681628 |
| Encoded Firmware | 5 | Modified Embedded Firmware | EmbeddedFirmware | 100 | 128681634 |
| Encryption Files | 1 | Unusual Encrypted Files | EncryptedFiles | 300 | 128681611 |
| Encryption Files | 2 | Tagged Encryption Codes | EncryptionCodes | 250 | 128681617 |
| Encryption Files | 3 | Open Symmetric Keys | SymmetricKeys | 200 | 128681623 |
| Encryption Files | 4 | Atypical Encryption Archives | EncryptionArchives | 150 | 128681629 |
| Encryption Files | 5 | Adaptive Encryptors Capture | AdaptiveEncryptors | 100 | 128681635 |
| Shield Data | 1 | Distorted Shield Cycle Recordings | ShieldCycleRecordings | 300 | 128681615 |
| Shield Data | 2 | Inconsistent Shield Soak Analysis | ShieldSoakAnalysis | 250 | 128681621 |
| Shield Data | 3 | Untypical Shield Scans | ShieldDensityReports | 200 | 128681627 |
| Shield Data | 4 | Aberrant Shield Pattern Analysis | ShieldPatternAnalysis | 150 | 128681633 |
| Shield Data | 5 | Peculiar Shield Frequency Data | ShieldFrequencyData | 100 | 128681639 |
| Wake Scans | 1 | Atypical Disrupted Wake Echoes | DisruptedWakeEchoes | 300 | 128681613 |
| Wake Scans | 2 | Anomalous FSD Telemetry | FSDTelemetry | 250 | 128681619 |
| Wake Scans | 3 | Strange Wake Solutions | WakeSolutions | 200 | 128681625 |
| Wake Scans | 4 | Eccentric Hyperspace Trajectories | HyperspaceTrajectories | 150 | 128681631 |
| Wake Scans | 5 | Datamined Wake Exceptions | DataminedWake | 100 | 128681637 |

### 4.5 Guardian and Thargoid materials (29; not tradeable at material traders)

| Origin | Type | Grade | In-game name | Journal symbol | Cap | FDev ID |
|---|---|---|---|---|---|---|
| Guardian | Encoded | 4 | Guardian Module Blueprint Segment | Guardian_ModuleBlueprint | 150 | 128815029 |
| Guardian | Encoded | 4 | Guardian Weapon Blueprint Segment | Guardian_WeaponBlueprint | 150 | 128815028 |
| Guardian | Encoded | 4 | Pattern Alpha Obelisk Data | AncientBiologicalData | 150 | 128732198 |
| Guardian | Encoded | 4 | Pattern Beta Obelisk Data | AncientCulturalData | 150 | 128732199 |
| Guardian | Encoded | 4 | Pattern Delta Obelisk Data | AncientLanguageData | 150 | 128732197 |
| Guardian | Encoded | 4 | Pattern Epsilon Obelisk Data | AncientTechnologicalData | 150 | 128732201 |
| Guardian | Encoded | 4 | Pattern Gamma Obelisk Data | AncientHistoricalData | 150 | 128732200 |
| Guardian | Encoded | 5 | Guardian Vessel Blueprint Segment | Guardian_VesselBlueprint | 100 | 128815030 |
| Guardian | Manufactured | 1 | Guardian Power Cell | Guardian_PowerCell | 300 | 128815023 |
| Guardian | Manufactured | 1 | Guardian Sentinel Wreckage Components | Guardian_Sentinel_WreckageComponents | 300 | 128815027 |
| Guardian | Manufactured | 2 | Guardian Power Conduit | Guardian_PowerConduit | 250 | 128815024 |
| Guardian | Manufactured | 3 | Guardian Sentinel Weapon Parts | Guardian_Sentinel_WeaponParts | 200 | 128815026 |
| Guardian | Manufactured | 3 | Guardian Technology Component | Guardian_TechComponent | 200 | 128815025 |
| Thargoid | Encoded | 2 | Thargoid Structural Data | TG_StructuralData | 250 | 128737282 |
| Thargoid | Encoded | 3 | Ship Flight Data | TG_ShipFlightData | 200 | 128793135 |
| Thargoid | Encoded | 3 | Thargoid Material Composition Data | TG_CompositionData | 200 | 128737280 |
| Thargoid | Encoded | 3 | Thargoid Ship Signature | UnknownShipSignature | 200 | 128731669 |
| Thargoid | Encoded | 4 | Ship Systems Data | TG_ShipSystemsData | 150 | 128793136 |
| Thargoid | Encoded | 4 | Thargoid Residue Data | TG_ResidueData | 150 | 128737281 |
| Thargoid | Encoded | 4 | Thargoid Wake Data | UnknownWakeData | 150 | 128731670 |
| Thargoid | Manufactured | 2 | Thargoid Carapace | UnknownCarapace | 250 | 128737283 |
| Thargoid | Manufactured | 3 | Bio-Mechanical Conduits | TG_BioMechanicalConduits | 200 | 128737287 |
| Thargoid | Manufactured | 3 | Thargoid Energy Cell | UnknownEnergyCell | 200 | 128737284 |
| Thargoid | Manufactured | 3 | Wreckage Components | TG_WreckageComponents | 200 | 128793134 |
| Thargoid | Manufactured | 4 | Thargoid Technological Components | UnknownTechnologyComponents | 150 | 128737286 |
| Thargoid | Manufactured | 4 | Weapon Parts | TG_WeaponParts | 150 | 128793133 |
| Thargoid | Manufactured | 5 | Propulsion Elements | TG_PropulsionElement | 100 | 128793132 |
| Thargoid | Manufactured | 5 | Sensor Fragment | UnknownEnergySource | 100 | 128681640 |
| Thargoid | Manufactured | 5 | Thargoid Organic Circuitry | UnknownOrganicCircuitry | 100 | 128737285 |

### 4.6 Material trader exchange rates

Rules (Fandom "Material Trader", verified 2026-12-17):

1. One grade down inside the same category: 1 unit in, 3 units out.
2. One grade up inside the same category: 6 units in, 1 unit out.
3. Changing category at the same grade: 6 units in, 1 unit out.
4. Changing both grade and category, or more than one grade, multiplies the factors.
5. Raw traders have only four grades, so the grade 5 rows do not apply to them.

Same category (input grade across, output grade down; "a to b" means a units in give b units out):

| Output grade | Input G1 | Input G2 | Input G3 | Input G4 | Input G5 |
|---|---|---|---|---|---|
| 1 | same | 1 to 3 | 1 to 9 | 1 to 27 | 1 to 81 |
| 2 | 6 to 1 | same | 1 to 3 | 1 to 9 | 1 to 27 |
| 3 | 36 to 1 | 6 to 1 | same | 1 to 3 | 1 to 9 |
| 4 | 216 to 1 | 36 to 1 | 6 to 1 | same | 1 to 3 |
| 5 | 1296 to 1 (exceeds cap) | 216 to 1 | 36 to 1 | 6 to 1 | same |

Different category:

| Output grade | Input G1 | Input G2 | Input G3 | Input G4 | Input G5 |
|---|---|---|---|---|---|
| 1 | 6 to 1 | 2 to 1 | 2 to 3 | 2 to 9 | 2 to 27 |
| 2 | 36 to 1 | 6 to 1 | 2 to 1 | 2 to 3 | 2 to 9 |
| 3 | 216 to 1 | 36 to 1 | 6 to 1 | 2 to 1 | 2 to 3 |
| 4 | 1296 to 1 (exceeds cap) | 216 to 1 | 36 to 1 | 6 to 1 | 2 to 1 |
| 5 | 7776 to 1 (exceeds cap) | 1296 to 1 (exceeds cap) | 216 to 1 (exceeds cap) | 36 to 1 | 6 to 1 |

Practical reading: farming one grade 5 material to its cap of 100 and trading down yields 300 of any grade 4 in the same category, or 50 of any other grade 5. Trading up is only worth it from grade 4 to grade 5 (6 to 1) and from grade 3 to grade 4.

Which trader a station has (EDCD FDevIDs rule, confirmed by the Fandom page):

| Station economy (primary or secondary) | Material trader | Technology broker |
|---|---|---|
| High Tech | Encoded | Guardian |
| Military | Encoded | Human |
| Extraction | Raw | Human |
| Refinery | Raw | Human |
| Industrial | Manufactured | Human |
| Other economies | none | Human if a broker is present |

Further restrictions from the Fandom page: traders appear only in systems of medium or high security with population between 1,000,000 and 22,000,000, never in systems or stations controlled by an anarchy (now "Criminal") faction, and never at stations that are damaged, repairing or under lockdown. In the journal, `Docked` lists `"MaterialTrader"` and `"TechBroker"` in `StationServices`, and the station economy in `StationEconomies`, which is enough to classify a trader without an external list.

### 4.7 Odyssey micro-resources used by engineers

Only the items that engineering consumes or that unlock an engineer are listed (the game has about 200 micro-resources in total; the full list with symbols is EDCD FDevIDs `microresources.csv`). Journal events: `BackpackChange`, `ShipLocker`, `CollectItems`, `TradeMicroResources`, `UpgradeSuit`, `UpgradeWeapon`. Storage: 1,000 Assets, 1,000 Goods and 1,000 Data per commander in the ship locker.

| Class | Sub-class | Use | In-game name | Journal symbol | FDev ID |
|---|---|---|---|---|---|
| Assets | Chemicals | suit and weapon modifications | Aerogel | aerogel | 128961524 |
| Assets | Chemicals | suit and weapon modifications | Chemical Catalyst | chemicalcatalyst | 128961527 |
| Assets | Chemicals | suit and weapon modifications | Chemical Superbase | chemicalsuperbase | 128961528 |
| Assets | Chemicals | suit and weapon modifications | Epinephrine | epinephrine | 128962575 |
| Assets | Chemicals | suit and weapon modifications | Epoxy Adhesive | epoxyadhesive | 128961534 |
| Assets | Chemicals | suit and weapon modifications | Graphene | graphene | 128064021 |
| Assets | Chemicals | suit and weapon modifications | Oxygenic Bacteria | oxygenicbacteria | 128962574 |
| Assets | Chemicals | suit and weapon modifications | RDX | rdx | 128962572 |
| Assets | Chemicals | suit and weapon modifications | Viscoelastic Polymer | viscoelasticpolymer | 128961552 |
| Assets | Chemicals | suit and weapon modifications | pH Neutraliser | phneutraliser | 128962576 |
| Assets | Circuits | suit and weapon modifications | Circuit Board | circuitboard | 128961529 |
| Assets | Circuits | suit and weapon modifications | Circuit Switch | circuitswitch | 128961530 |
| Assets | Circuits | suit and weapon modifications | Electrical Fuse | electricalfuse | 128961531 |
| Assets | Circuits | suit and weapon modifications | Electrical Wiring | electricalwiring | 128961532 |
| Assets | Circuits | suit and weapon modifications | Electromagnet | electromagnet | 128962573 |
| Assets | Circuits | suit and weapon modifications | Ion Battery | ionbattery | 128965844 |
| Assets | Circuits | suit and weapon modifications | Metal Coil | metalcoil | 128961538 |
| Assets | Circuits | suit and weapon modifications | Micro Supercapacitor | microsupercapacitor | 128961540 |
| Assets | Circuits | suit and weapon modifications | Micro Transformer | microtransformer | 128961542 |
| Assets | Circuits | suit and weapon modifications | Microelectrode | microelectrode | 128964025 |
| Assets | Circuits | suit and weapon modifications | Motor | motor | 128961543 |
| Assets | Circuits | suit and weapon modifications | Optical Fibre | opticalfibre | 128961544 |
| Assets | Tech | suit and weapon modifications | Carbon Fibre Plating | carbonfibreplating | 128961526 |
| Assets | Tech | suit and weapon modifications | Encrypted Memory Chip | encryptedmemorychip | 128961533 |
| Assets | Tech | suit and weapon modifications | Memory Chip | memorychip | 128961537 |
| Assets | Tech | suit and weapon modifications | Micro Hydraulics | microhydraulics | 128961539 |
| Assets | Tech | suit and weapon modifications | Micro Thrusters | microthrusters | 128961541 |
| Assets | Tech | suit and weapon modifications | Optical Lens | opticallens | 128961545 |
| Assets | Tech | suit and weapon modifications | Scrambler | scrambler | 128961547 |
| Assets | Tech | suit and weapon modifications | Titanium Plating | titaniumplating | 128961549 |
| Assets | Tech | suit and weapon modifications | Transmitter | transmitter | 128961550 |
| Assets | Tech | suit and weapon modifications | Tungsten Carbide | tungstencarbide | 128961551 |
| Assets | Tech | suit and weapon modifications | Weapon Component | weaponcomponent | 128965845 |
| Goods |  | engineer referral | Biological Sample | geneticsample | 128961564 |
| Goods |  | suit and weapon modifications | Compression-Liquefied Gas | compressionliquefiedgas | 128965840 |
| Goods |  | suit and weapon modifications | G-Meds | gmeds | 128961565 |
| Goods |  | engineer referral | Genetic Repair Meds | geneticrepairmeds | 128962315 |
| Goods |  | suit and weapon modifications | Health Monitor | healthmonitor | 128961566 |
| Goods |  | suit and weapon modifications | Ionised Gas | ionisedgas | 128961570 |
| Goods |  | engineer referral | Push | push | 128962607 |
| Goods |  | suit and weapon modifications | Suit Schematic | suitschematic | 128962609 |
| Goods |  | suit and weapon modifications and engineer referral | Surveillance Equipment | surveillanceequipment | 128962610 |
| Goods |  | suit and weapon modifications | Weapon Schematic | weaponschematic | 128962614 |
| Data |  | suit and weapon modifications | Air Quality Reports | airqualityreports | 128972283 |
| Data |  | suit and weapon modifications | Atmospheric Data | atmosphericdata | 128972284 |
| Data |  | suit and weapon modifications | Audio Logs | audiologs | 128972285 |
| Data |  | suit and weapon modifications | Ballistics Data | ballisticsdata | 128972286 |
| Data |  | suit and weapon modifications | Biometric Data | biometricdata | 128964034 |
| Data |  | suit and weapon modifications | Blood Test Results | bloodtestresults | 128972289 |
| Data |  | engineer invite or referral | Cat Media | catmedia | 128972291 |
| Data |  | suit and weapon modifications | Chemical Experiment Data | chemicalexperimentdata | 128972293 |
| Data |  | suit and weapon modifications | Chemical Formulae | chemicalformulae | 128972294 |
| Data |  | suit and weapon modifications | Chemical Inventory | chemicalinventory | 128972295 |
| Data |  | suit and weapon modifications | Chemical Patents | chemicalpatents | 128972296 |
| Data |  | engineer invite or referral | Classic Entertainment | classicentertainment | 128972298 |
| Data |  | suit and weapon modifications | Clinical Trial Records | medicaltrialrecords | 128972333 |
| Data |  | engineer invite or referral | Cocktail Recipes | cocktailrecipes | 128972299 |
| Data |  | suit and weapon modifications | Combat Training Material | combattrainingmaterial | 128972300 |
| Data |  | suit and weapon modifications | Combatant Performance | combatantperformance | 128972301 |
| Data |  | engineer invite or referral | Culinary Recipes | culinaryrecipes | 128972304 |
| Data |  | suit and weapon modifications and engineer invite or referral | Digital Designs | digitaldesigns | 128972305 |
| Data |  | engineer invite or referral | Employee Genetic Data | employeegeneticdata | 128972309 |
| Data |  | suit and weapon modifications | Evacuation Protocols | evacuationprotocols | 128972313 |
| Data |  | suit and weapon modifications | Extraction Yield Data | extractionyielddata | 128972315 |
| Data |  | engineer invite or referral | Faction Associates | factionassociates | 128972316 |
| Data |  | engineer invite or referral | Financial Projections | financialprojections | 128972317 |
| Data |  | suit and weapon modifications | Gene Sequencing Data | genesequencingdata | 128972320 |
| Data |  | suit and weapon modifications and engineer invite or referral | Genetic Research | geneticresearch | 128972321 |
| Data |  | suit and weapon modifications | Maintenance Logs | maintenancelogs | 128972330 |
| Data |  | suit and weapon modifications and engineer invite or referral | Manufacturing Instructions | manufacturinginstructions | 128972331 |
| Data |  | suit and weapon modifications | Medical Records | medicalrecords | 128972332 |
| Data |  | suit and weapon modifications | Mineral Survey | mineralsurvey | 128972335 |
| Data |  | suit and weapon modifications | Mining Analytics | mininganalytics | 128972336 |
| Data |  | engineer invite or referral | Multimedia Entertainment | multimediaentertainment | 128972337 |
| Data |  | suit and weapon modifications | NOC Data | nocdata | 128972280 |
| Data |  | suit and weapon modifications | Operational Manual | operationalmanual | 128972341 |
| Data |  | engineer invite or referral | Opinion Polls | opinionpolls | 128972342 |
| Data |  | suit and weapon modifications | Patrol Routes | patrolroutes | 128972344 |
| Data |  | suit and weapon modifications | Pharmaceutical Patents | pharmaceuticalpatents | 128972390 |
| Data |  | suit and weapon modifications | Production Reports | productionreports | 128972350 |
| Data |  | suit and weapon modifications | Production Schedule | productionschedule | 128972351 |
| Data |  | suit and weapon modifications | Radioactivity Data | radioactivitydata | 128972355 |
| Data |  | suit and weapon modifications | Reactor Output Review | reactoroutputreview | 128972356 |
| Data |  | suit and weapon modifications | Recycling Logs | recyclinglogs | 128972357 |
| Data |  | suit and weapon modifications | Risk Assessments | riskassessments | 128972359 |
| Data |  | suit and weapon modifications | Security Expenses | securityexpenses | 128972361 |
| Data |  | suit and weapon modifications | Settlement Assault Plans | settlementassaultplans | 128972363 |
| Data |  | engineer invite or referral | Settlement Defence Plans | settlementdefenceplans | 128972364 |
| Data |  | engineer invite or referral | Smear Campaign Plans | smearcampaignplans | 128972367 |
| Data |  | suit and weapon modifications | Spectral Analysis Data | spectralanalysisdata | 128972368 |
| Data |  | suit and weapon modifications | Stellar Activity Logs | stellaractivitylogs | 128972369 |
| Data |  | suit and weapon modifications | Surveillance Logs | surveilleancelogs | 128972370 |
| Data |  | suit and weapon modifications | Tactical Plans | tacticalplans | 128972371 |
| Data |  | suit and weapon modifications | Topographical Surveys | topographicalsurveys | 128972373 |
| Data |  | suit and weapon modifications | Troop Deployment Records | troopdeploymentrecords | 128972375 |
| Data |  | suit and weapon modifications | Weapon Inventory | weaponinventory | 128972383 |
| Data |  | suit and weapon modifications | Weapon Test Data | weapontestdata | 128972384 |

## 5. Where to get materials

Everything in this section applies to the 4.x Live build after the 18.08 rebalance. Coordinates are Live (4.x) surface coordinates where a Legacy value differs. "Relog" means exit to the main menu and log back in, which rebuilds the instance and respawns ground materials, signal source contents and scan points.

### 5.1 Raw materials

| Source | What it gives | How it works | Notes |
|---|---|---|---|
| Crystalline Shards (bio sites) | Grade 4 raw: Antimony, Polonium, Ruthenium, Technetium, Tellurium, Yttrium. One material per body, matching the body's composition. | Shoot the Crystalline Clusters growing at the base of the shards with SRV weapons; collect the fragments. Clusters respawn on relog, so one landing can fill the cap. | Shards grow only on airless volcanic bodies at least 12,000 ls from the primary star; nearest sites are about 1,500 ly from Sol in the Sanguineous Rim. Selenium is never a shard material. |
| HIP 36601 (verified Fandom list) | C 1 a: Polonium. C 1 d: Ruthenium. C 3 b: Tellurium. C 5 a: Technetium. | Coordinates (Fandom): C 1 a 2.328, 12.939; C 1 d -1.467, 94.522; C 3 b -18.585, -74.903; C 5 a -14.363, 131.972. | The standard one-stop shard system. Bodies are far from the star (long supercruise). |
| Outotz LS-K d8-3 (verified Fandom list) | B 5 a: Yttrium. B 5 c: Antimony. B 7 b: Ruthenium. | Coordinates (Fandom): B 5 a 28.729, -108.560; B 5 c 17.451, -147.965. | About 150 ly from HIP 36601; the two systems together cover all six shard materials. |
| Brain Trees (bio sites) | Raw up to grade 4 including Selenium and the shard set; also Polonium, Yttrium. | Shoot the brain-shaped bulbs with SRV weapons. Respawn on relog. | Found on volcanic airless bodies, mostly near Guardian ruins. Verified site list (Fandom): Pro Eurl MS-U d2-132 3 A (several fields, e.g. -11.4705, -158.6886), Pro Eurl MS-U d2-125 1 C (e.g. 45.7145, 137.9279), Synuefe XO-P c22-17 D 3 (15.9644, -58.3246), Skaudai JP-A c29-5 3 A (51.6873, 78.0507). Which raw materials a given field drops depends on the body; Selenium is commonly reported at the Synuefe and Pro Eurl fields (unverified). |
| Geological sites | Raw by body composition: fumaroles and geysers yield grade 1 to 4 depending on volcanism type. | Detailed Surface Scanner probe the body, pick a "Geological" signal, land, shoot the vents or collect the surface pieces. | The system map's composition panel lists which materials a body can give; nothing outside that list ever spawns there. |
| SRV prospecting | Outcrops, Metallic Meteorites, Mesosiderites, Bronzite Chondrites. | Wave scanner on the SRV; shoot and scoop. Bronzite Chondrites and Mesosiderites skew to higher grades. | Slowest method; useful on the way to something else. |
| Asteroid mining | Raw fragments from mined rocks (collected directly as materials, not refined). | Any mining laser; fragments show as materials in the contacts panel. | Mostly grade 1 to 3. |
| Mission rewards | Any raw, up to 24 units per mission since 18.08. | Filter the mission board on material rewards. | Good for Selenium and other awkward grade 4 raw. |
| Material trader (Raw) | Any raw at the rates in 4.6. | Needs an Extraction or Refinery economy station. | 6 Tin give 1 Selenium (same category, one grade up). |

### 5.2 Manufactured materials

| Source | What it gives | How it works | Notes |
|---|---|---|---|
| High Grade Emissions (HGE) signal sources | Grade 5 manufactured, by the controlling faction's allegiance and state (table below). Only source for several grade 5 items. | Drop in, scoop the floating canisters (collector limpets speed it up). Relog while inside the instance to respawn the contents; the signal has a timer and eventually expires. | Spawn in deep space in populated systems, most often with population over 1,000,000. Scanning the Nav Beacon can make one appear. Use Inara's "nearest" search with state filters, or the galaxy map state filter, to pick the system. |
| Dav's Hope, Hyades Sector DR-V c2-23 A 5 | Manufactured grade 1 to 4 across all ten categories (including Chemical Manipulators, Conductive Polymers, Heat Vanes, Polymer Capacitors, Configurable Components, Refined Focus Crystals). | Land at the abandoned settlement, drive the loop of collection points in the SRV, relog, repeat. | Live coordinates 50.5426, 137.4150 (Legacy 44.8180, -31.3893). No grade 5 here. |
| Crashed Anaconda sites | Manufactured grade 1 to 5 from the three cargo racks at each wreck; grade 5 is a low-probability drop. | Shoot the cargo racks, scoop, relog. | Verified sites (Fandom): Orrere 2 b at 43.812, -173.972 (rough terrain), Koli Discii C 6 a at 28.577, 7.219 (flat, far from star), Renet B 1 at 135, 14, Leucos A 5 a (low grade only). The "Bug Killer" Anaconda at HIP 16613 1 A (about -11.0, -95.7) is the community favorite; its coordinates were not re-verified here. |
| Destroyed ships | Manufactured by ship size: Anaconda, Type-9, Cutter and Corvette drop the highest grades regardless of their faction. | Combat zones, Resource Extraction Sites, Degraded and Encoded Emissions. | Grade 5 from NPC wrecks is rare; HGE is more efficient. |
| Mission rewards | Any manufactured, up to 24 units since 18.08; wing and massacre missions often offer grade 5 (Proto Radiolic Alloys, Pharmaceutical Isolators). | Mission board filter. | The most reliable grade 5 source outside HGEs. |
| Material trader (Manufactured) | Any manufactured at the rates in 4.6. | Industrial economy stations. | Farm one grade 5 to 100, trade down. |
| Titan graveyards (Thargoid) | Titan Drive Component (grade 5), Thargoid Organic Circuitry (grade 5), Wreckage Components (grade 3), Thargoid Carapace (grade 2) float around the dead Titans. | Fly through the debris field and scoop; caustic clouds at the graveyards have dissipated. | All eight Titans are dead; the graveyards are the only post-war source of Titan Drive Components, which every pre-engineered V1 SCO purchase needs. |
| Thargoid ships and sites | Sensor Fragment (grade 5), Thargoid Energy Cell, Thargoid Technological Components, Bio-Mechanical Conduits, Propulsion Elements, Weapon Parts. | Interceptor and Scout wrecks in Non-Human Signal Sources and the Pleiades or Witch Head nebulae; Thargoid Surface Sites; the crashed Interceptor at HIP 17403 A 4 a (-34.9890, -141.4022) for Sensor Fragments and Thargoid Sensors. | 25 Sensor Fragments unlock Professor Palin or Chloe Sedesi. |
| Guardian structures | Guardian Power Cell (grade 1), Guardian Power Conduit (grade 2), Guardian Technology Component (grade 3), Guardian Sentinel Weapon Parts (grade 3), Guardian Sentinel Wreckage Components (grade 1). | Destroy the pylons' panels and the Sentinels at any Guardian structure; relog to reset. | Any structure works for these; the blueprint fragments depend on the site type (section 7.2). |

HGE contents by faction (Fandom "High Grade Emissions", verified 2026-12-17). The signal belongs to a faction; allegiance wins over state, and the states are ranked in this order when a faction has several:

| Faction allegiance or state | Grade 5 materials in the HGE |
|---|---|
| Federation (any state) | Core Dynamics Composites, Proprietary Composites |
| Empire (any state) | Imperial Shielding |
| Civil Unrest | Improvised Components |
| War or Civil War | Military Grade Alloys, Military Supercapacitors |
| Boom or Expansion | Proto Heat Radiators, Proto Light Alloys, Proto Radiolic Alloys |
| Outbreak, system population over 1,000,000 | Pharmaceutical Isolators |

Independent or Alliance factions are the ones that follow the state rows; a Federal or Imperial faction gives its allegiance material no matter what state it is in.

### 5.3 Encoded materials

| Source | What it gives | How it works | Notes |
|---|---|---|---|
| Jameson crash site, HIP 12099 1 B | Adaptive Encryptors Capture (grade 5), Modified Embedded Firmware (grade 5), Atypical Encryption Archives (grade 4), Cracked Industrial Firmware (grade 3). | Land next to the Cobra Mk III wreck, scan the comms beacons with the SRV data link scanner (four beacons originally; community reports say 18.08 added scan points), relog, repeat. | Coordinates -54.3, -50.3 (verified Fandom). The grade 5 items trade 6 to 1 at an Encoded trader into Datamined Wake Exceptions, Abnormal Compact Emissions Data, Peculiar Shield Frequency Data and Classified Scan Fragment, so this one site covers all encoded grade 5 needs. |
| Ship scans | Shield data and emission data (Distorted Shield Cycle Recordings up to Peculiar Shield Frequency Data; Exceptional Scrambled Emission Data up to Abnormal Compact Emissions Data). | Target a ship and hold it in view; the passive scan completes and may award data. | Larger and engineered ships give higher grades; busy Nav Beacons and RES are the usual spots. |
| Wake scans | Wake data: Atypical Disrupted Wake Echoes up to Datamined Wake Exceptions (grade 5). | Frame Shift Wake Scanner on a high wake left by a departing ship. | High-traffic stations with many large NPCs jumping out; Datamined Wake Exceptions also come from HGE-style "Encoded Emissions". |
| Degraded and Encoded Emissions | Firmware and encryption data from the debris; Encoded Emissions also carry Datamined Wake Exceptions and Classified Scan Databanks. | Drop in and scan the wreck or the satellite. | Common in populated space. |
| Settlement and installation data points | Encryption files, data archives, firmware, including grade 5 Classified Scan Fragment at surface scan missions. | Scan the data point or comms array; surface scan missions target settlements not listed in the nav panel and pay rare data. | Also awards Security Firmware Patch and Divergent Scan Data. |
| Mission rewards | Any encoded, up to 24 units since 18.08. | Mission board filter. | |
| Ancient Ruins (Guardian) | Pattern Alpha, Beta, Gamma, Delta and Epsilon Obelisk Data (grade 4). | Scan the active obelisks at a ruin with the SRV; which pattern an obelisk gives is fixed per obelisk. Carrying the matching artifact pair (Casket, Orb, Relic, Tablet, Totem, Urn) in cargo makes the scan also produce Ram Tah's log entries. | The Synuefe XR-H d11-102 main ruin ("Guardian Ruins", unverified here) is the usual farm; any ruin with many obelisks works. |
| Guardian structures | Guardian Module, Weapon and Vessel Blueprint Segments (grades 4, 4, 5). | Charge the six pylons, drop an Ancient Relic on the Ancient Data Terminal's plinth, scan the terminal. | Section 7.2 for which site gives which segment. |
| Thargoid scans | Thargoid Ship Signature, Thargoid Wake Data, Thargoid Structural, Material Composition and Residue Data, Ship Flight Data, Ship Systems Data. | Scan Interceptors and Scouts, their wakes, Thargoid structures and the Rescue megaship brokers' target wrecks. | Needed only for Thargoid-tech broker items. |

### 5.4 Material traders: finding them

1. Inara: https://inara.cz/elite/nearest/ with the "Material trader" service and a reference system; it lists the trader type.
2. Spansh: https://spansh.co.uk/stations, Services filter, values "Material Trader" and "Technology Broker" (the API's service value list at https://spansh.co.uk/api/stations/field_values/services also includes "Pioneer Supplies" and "Record Cleaner", the 4.5 service that replaced Interstellar Factors). The POST search endpoint `https://spansh.co.uk/api/stations/search` ignored the `services` filter in the shape tried during this research, so the UI should be used until the payload format is confirmed.
3. EDSM: https://www.edsm.net/en/search/stations with the Material Trader service filter.
4. Offline rule: station economy to trader type, section 4.6. An app can classify a trader from the `Docked` journal event alone.
5. Well-known stops (unverified in this session, widely used by the community): Diaguandri, Ray Gateway (Encoded trader, large pads, close to the starter area). No raw or manufactured trader is named here because the Spansh API query could not be made to filter; use the three finders above.

### 5.5 Relog and cycle tips

1. Ground sites (Dav's Hope, crash sites, shards, brain trees, Guardian structures, Jameson beacons): "Exit to main menu" and log back in at the same spot. Everything respawns. Switching between Open, Private and Solo does the same.
2. Signal sources (HGE): relog while inside the instance; the contents respawn in the same signal. Leaving supercruise and re-entering the signal does not help once the signal has expired.
3. Caps: check the right-hand panel before farming. A full store silently discards new pickups and the journal writes nothing for them.
4. Collector limpets: one or two class 1 collector limpet controllers turn HGE and wreck collection into a wait rather than a chase; limpets collect materials without cargo space.
5. Trade down, not up: fill a grade 5 to 100 and trade for grade 4 and lower; never spend grade 5 rolling grade 1 blueprints (at access 5 a grade 1 roll is a single roll anyway).
6. Grade 4 raw: one trip to HIP 36601 and Outotz LS-K d8-3 fills all six shard materials; brain trees cover Selenium; trade down for grade 1 to 3 raw.
7. Encoded: Jameson site to cap, then trade sideways for the other grade 5 data.
8. Mission boards: since 18.08 the material rewards (up to 24 units) are competitive with farming; board-flipping by relog refreshes the offers.
9. Operations (4.4.0.0): synthesis is free inside an Operation and the material stock is restored afterwards, so AFMU, ammo and FSD injection synthesis cost nothing there; Operations also pay ship and on-foot materials and Merc Coin.

## 6. Blueprint data sources

### 6.1 EDCD coriolis-data (github.com/EDCD/coriolis-data)

Last commit at the time of reading: 2026-04-24. Files were read from the `master` branch raw URLs on 2026-12-17.

| File | Shape | Content |
|---|---|---|
| `modifications/blueprints.json` | Object keyed by FDev blueprint name, e.g. `FSD_LongRange`. Each value: `{ "fdname": str, "grades": { "1".."5": { "components": { "<material display name>": count }, "features": { "<property>": [min, max] }, "uuid": str } } }` | 81 blueprints with per-grade material costs and modifier ranges. No engineer names in this file. Material keys are display names ("Worn Shield Emitters"), so a lookup table to journal symbols is needed (section 4). |
| `modifications/modules.json` | Object keyed by Coriolis module group code (`fsd`, `pp`, `mc`, `sg`, ... 87 groups). Each value: `{ "blueprints": { "<FdName>": { "grades": { "1".."5": { "engineers": [names] } } } }, "modifications": [...], "specials": [...] }` | Which blueprints and experimentals apply to which module group, and which engineers offer each grade. This is where the engineer-to-blueprint-grade map lives. |
| `modifications/specials.json` | Object keyed by `special_*` edname. Each value: `{ "id", "edname", "name", "description", "uuid", "components": { "<material display name>": count } }` | 91 experimental effects with material costs (e.g. Mass Manager: 5 Atypical Disrupted Wake Echoes, 3 Galvanising Alloys, 1 Eccentric Hyperspace Trajectories). |
| `modifications/modifications.json` | Object keyed by property name with type and method (additive or multiplicative). | Modifier definitions for computing stats. |
| `modules/standard/frame_shift_drive.json` | Object `{ "fsd": [ ... ] }` with 74 drives. | Includes 42 SCO variants from `Int_Hyperdrive_Overcharge_Size2_Class1` to `Int_Hyperdrive_Overcharge_Size8_Class5` and `Int_Hyperdrive_Overcharge_Size8_Class5_Overchargebooster_MkII`, all in group `fsd`, so SCO drives inherit the FSD blueprint set automatically. |
| `ships/*.json` | One file per ship. | Includes cobra_mk_v, imperial_corsair, kestrel, mandalay, panther_clipper, python_nx, explorer_nx, type_8_transport, type_11_prospector. Missing: Lynx Highliner, Anaconda Mk II, Copperhead; no Nomad SLV or Rhino SRV. |

Verdict: coriolis-data covers the full set of standard ship blueprints with grade costs and experimental costs in clean JSON, and the engineer map in `modules.json`. It does not cover: Guardian module "Anti-Guardian Zone Resistance" (`GuardianModule_Sturdy`), the Merc Gear blueprints from 4.4.0.0 (Thermal Plasma Conversion, Scoop Rate Enhanced), the Law & Disorder modules, the Mk II modules introduced with the 2025 to 2026 ships, Odyssey suit and weapon modifications, engineer unlock requirements and locations, or technology broker unlock costs. It still carries the Kill Warrant Scanner group (`kw`) and its blueprints, which are now dead content. The blueprint costs themselves did not change in 18.08 (only the roll mechanics did), so the 2024 to 2026 costs in this file remain valid.

### 6.2 EDSY (github.com/taleden/EDSY, edsy.org)

Last commit 2026-12-11 ("fixed Guardian PP, PD, and MRP accepting new special blueprints"); the data version string tracks game 4.25, i.e. it is current for 4.5. The data file is `eddb.js` (about 580 KB), a JavaScript object literal rather than JSON. Relevant tables inside it: `blueprint` (per blueprint: `name`, `maxgrade`, `fdname`, per-grade modifier arrays, `mats` as an array of per-grade objects keyed by short material codes such as `{saal:1, man:1}`), `material` (short code to `name`, `mattype`, `matgrp`, `rarity`, `fdid`, `fdname`), `expeffect` (experimental effects with `mats`), ships including Anaconda Mk II, Copperhead, Lynx Highliner, Kestrel Mk II and Caspian Explorer, and Merc Gear items carrying a `merccoin` cost (23 occurrences). Entries without a confirmed FDev name are marked `fdname:null` with a TODO comment (e.g. the "Exposing Seeker" Merc blueprint had only grade 1 data). EDSY does not carry an engineer-to-blueprint map. License: CC BY-NC 4.0, which permits non-commercial reuse with attribution only.

### 6.3 EDEngineer (github.com/msarilar/EDEngineer)

`EDEngineer/Resources/Data/blueprints.json`: a flat list of 1,172 entries `{ "Type", "Name", "Engineers": [names], "Ingredients": [ { "Name", "Size" } ], "Effects": [], "Grade", "CoriolisGuid" }`. Covers ship blueprints with engineers per grade, experimental effects, synthesis recipes, technology broker unlocks (Type "Guardian" 29 entries, "Human" 21), engineer unlock items (Type "Unlock", 26), and Odyssey suit (26) and weapon (64) modifications with their micro-resource costs. Last commit 2024-03-22, so it predates 18.08, SCO and everything after; it includes Kill Warrant Scanner and uses pre-2024 broker costs for some Guardian items (its Modified Gauss, Shard and Plasma Charger rows show smaller numbers than the Fandom table in section 7.2). Useful mainly for the Odyssey modification costs and the `CoriolisGuid` cross-reference to coriolis-data.

### 6.4 EDCD FDevIDs (github.com/EDCD/FDevIDs)

Last commit 2026-12-12. `material.csv` (137 rows: id, symbol, rarity, type, category, name), `microresources.csv` (196 rows: id, symbol, category, English name), `engineers.csv` (38 rows: id, system_address, market_id, name). Also hosts the material trader and tech broker economy rule used in section 4.6. These are the canonical journal symbol lists; everything else should key on them.

### 6.5 Inara

Inara has a page per engineer (`https://inara.cz/elite/engineer/<id>/`) and per blueprint, plus the nearest-service search. It has no public blueprint API (its API is for commander data sync) and it blocks automated page reads with an access check, so it can only be a manual reference or a link target.

### 6.6 What the game itself provides

The journal `EngineerCraft` event records `BlueprintName`, `Level`, `Quality`, `Ingredients` (symbol and count), `Modifiers` and `ExperimentalEffect`; `EngineerProgress` at login lists every engineer with `EngineerID`, `Progress` (Known, Invited, Unlocked), `Rank` and `RankProgress`; `Loadout` lists each module's `Engineering` block. Together with `Materials` and `MaterialTrade` an app can track inventory, access grades and applied modifications without external data. External data is needed only for costs of blueprints not yet crafted, engineer locations and unlock requirements, and broker unlock costs.

## 7. Technology brokers

### 7.1 Finding them and how they work

1. Guardian brokers sit at High Tech economy stations; Human brokers at Industrial (and other) economies (section 4.6 rule). Since 4.2.2.0 the colonisation Dodec T3 starport also hosts a broker. The journal `Docked` event lists `"TechBroker"` in `StationServices`.
2. Unlocking is a one-time hand-in of materials, data and commodities; the module then appears in Outfitting at any station with a broker of that type for credits. Exceptions are the "pre-engineered" purchases (Engineered FSD V1, V1 SCO drives, Engineered DSS V1, Engineered Seeker Missile Rack V1, Modified Mining Laser): each purchase consumes the materials again and the module is delivered to the station's storage.
3. Guardian structure data: 6 Guardian Module Blueprint Fragments unlock every Guardian module; 18 Guardian Weapon Blueprint Fragments unlock every Guardian weapon; 3 Guardian Vessel Blueprint Fragments unlock the three fighters.
4. Rescue megaship brokers (Thargoid war era) still exist on the rescue ships and sell the AX items listed in 7.5.

### 7.2 Guardian broker unlocks (Fandom "Technology Broker", verified 2026-12-17)

| Item | Cost |
|---|---|
| Guardian Frame Shift Drive Booster | 1 Guardian Module Blueprint Fragment; 21 Guardian Power Cell; 21 Guardian Technology Component; 24 Focus Crystals; 8 HN Shock Mount |
| Guardian Hull Reinforcement Package | 1 Guardian Module Blueprint Fragment; 21 Guardian Wreckage Components; 16 Pattern Beta Obelisk Data; 16 Pattern Gamma Obelisk Data; 12 Reinforced Mounting Plate |
| Guardian Hybrid Power Distributor | 1 Guardian Module Blueprint Fragment; 20 Pattern Alpha Obelisk Data; 24 Guardian Power Cell; 18 Phase Alloys; 6 Heatsink Interlink |
| Guardian Hybrid Power Plant | 1 Guardian Module Blueprint Fragment; 18 Guardian Power Conduit; 21 Pattern Epsilon Obelisk Data; 15 Heat Resistant Ceramics; 10 Energy Grid Assembly |
| Guardian Module Reinforcement Package | 1 Guardian Module Blueprint Fragment; 18 Guardian Wreckage Components; 15 Pattern Epsilon Obelisk Data; 20 Guardian Power Conduit; 9 Reinforced Mounting Plate |
| Guardian Shield Reinforcement Package | 1 Guardian Module Blueprint Fragment; 17 Guardian Power Cell; 20 Guardian Technology Component; 24 Pattern Delta Obelisk Data; 8 Hardware Diagnostic Sensor |
| Guardian Gauss Cannon (Fixed, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Conduit; 12 Guardian Wreckage Components; 15 Guardian Sentinel Weapon Parts |
| Guardian Gauss Cannon (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 18 Guardian Power Cell; 20 Guardian Technology Component; 15 Manganese; 6 Magnetic Emitter Coil |
| Guardian Plasma Charger (Fixed, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Cell; 12 Guardian Sentinel Weapon Parts; 15 Guardian Technology Component |
| Guardian Plasma Charger (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 19 Guardian Power Conduit; 16 Guardian Sentinel Weapon Parts; 14 Chromium; 8 Micro-Weave Cooling Hoses |
| Guardian Plasma Charger (Fixed, Class 3) | 1 Guardian Weapon Blueprint Fragment; 28 Guardian Power Conduit; 20 Guardian Sentinel Weapon Parts; 28 Chromium; 10 Micro-Weave Cooling Hoses |
| Guardian Plasma Charger (Turreted, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Cell; 12 Guardian Technology Component; 15 Guardian Sentinel Weapon Parts |
| Guardian Plasma Charger (Turreted, Class 2) | 2 Guardian Weapon Blueprint Fragment; 21 Guardian Power Conduit; 20 Guardian Sentinel Weapon Parts; 16 Chromium; 8 Articulation Motors |
| Guardian Plasma Charger (Turreted, Class 3) | 2 Guardian Weapon Blueprint Fragment; 26 Guardian Power Conduit; 24 Guardian Sentinel Weapon Parts; 26 Chromium; 10 Articulation Motors |
| Guardian Shard Cannon (Fixed, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Conduit; 12 Guardian Technology Component; 15 Guardian Sentinel Weapon Parts |
| Guardian Shard Cannon (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 20 Guardian Wreckage Components; 18 Guardian Technology Component; 14 Carbon; 12 Power Transfer Bus |
| Guardian Shard Cannon (Fixed, Class 3) | 1 Guardian Weapon Blueprint Fragment; 20 Guardian Wreckage Components; 28 Guardian Technology Component; 20 Carbon; 18 Micro Controllers |
| Guardian Shard Cannon (Turreted, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Conduit; 15 Guardian Technology Component; 12 Guardian Sentinel Weapon Parts |
| Guardian Shard Cannon (Turreted, Class 2) | 2 Guardian Weapon Blueprint Fragment; 16 Guardian Wreckage Components; 20 Guardian Technology Component; 15 Carbon; 12 Micro Controllers |
| Guardian Shard Cannon (Turreted, Class 3) | 2 Guardian Weapon Blueprint Fragment; 20 Guardian Wreckage Components; 28 Guardian Technology Component; 28 Carbon; 12 Micro Controllers |
| XG7 Trident (fighter) | 1 Guardian Vessel Blueprint Fragment; 25 Guardian Power Cell; 26 Pattern Epsilon Obelisk Data; 18 Pattern Beta Obelisk Data; 25 Guardian Technology Component |
| XG8 Javelin (fighter) | 1 Guardian Vessel Blueprint Fragment; 25 Guardian Power Cell; 26 Pattern Epsilon Obelisk Data; 18 Guardian Wreckage Components; 25 Guardian Technology Component |
| XG9 Lance (fighter) | 1 Guardian Vessel Blueprint Fragment; 25 Guardian Power Cell; 26 Pattern Epsilon Obelisk Data; 18 Guardian Sentinel Weapon Parts; 25 Guardian Technology Component |
| Modified Gauss Cannon (Fixed, Class 1) (Salvation variant) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Conduit; 12 Guardian Wreckage Components; 15 Guardian Sentinel Weapon Parts; 9 Niobium |
| Modified Gauss Cannon (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 18 Guardian Power Cell; 20 Guardian Technology Component; 15 Niobium; 6 Thermal Cooling Units |
| Modified Plasma Charger (Fixed, Class 1) | 1 Guardian Weapon Blueprint Fragment; 3 Guardian Power Cell; 3 Guardian Sentinel Weapon Parts; 4 Guardian Technology Component; 2 Arsenic |
| Modified Plasma Charger (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 5 Guardian Power Conduit; 5 Guardian Sentinel Weapon Parts; 4 Arsenic; 2 Power Transfer Bus |
| Modified Shard Cannon (Fixed, Class 1) | 1 Guardian Weapon Blueprint Fragment; 12 Guardian Power Conduit; 12 Guardian Wreckage Components; 15 Guardian Sentinel Weapon Parts; 6 Germanium |
| Modified Shard Cannon (Fixed, Class 2) | 1 Guardian Weapon Blueprint Fragment; 18 Guardian Technology Component; 20 Guardian Wreckage Components; 14 Germanium; 2 Power Converter |

"Guardian Wreckage Components" in the Fandom table is the material the journal calls `Guardian_Sentinel_WreckageComponents` (display name "Guardian Sentinel Wreckage Components").

Where the fragments come from (Fandom "Guardian Structure", "Guardian Module Blueprint Fragment", "Guardian Weapon Blueprint Fragment", "Guardian Vessel Blueprint Fragment", "Guardian Beacon"):

| Fragment | Site type | How | Verified sites |
|---|---|---|---|
| Guardian Module Blueprint Fragment | Small Guardian Structure with a module terminal | Charge all six pylons (shoot them in order while Sentinels attack), place an Ancient Relic on the terminal plinth, scan the terminal. One fragment per activation; relog to repeat (needs another Relic each time; relics come from the ruin's towers and Sentinel wreckage). | Nearest to Sol: Synuefe PX-J c25-8 7 a (662 ly), Synuefe LQ-T b50-1 B 2 (745 ly), Synuefe GT-H b43-1 C 4 (777 ly), NGC 2451A Sector DL-Y d61 A 2 (798 ly), Pencil Sector YJ-A c12 B 3 (812 ly), Wregoe IM-Z b41-2 B 2 (839 ly), Synuefe NL-N c23-4 B 3 (871 ly), HD 63154 B 3 a (1,010 ly) and others. |
| Guardian Weapon Blueprint Fragment | Small Guardian Structure with a weapon terminal | Same procedure. | The Fandom page does not keep a separate site list; community guides use Synuefe EU-Q c21-10 A 3 and Vela Dark Region FL-Y d63 (unverified). The "Active" structure table on the Fandom Guardian Structure page lists which sites have active terminals. |
| Guardian Vessel Blueprint Fragment | Large Guardian Structure, found only via Guardian Beacons | Scan a Guardian Beacon in space (unlock its core by shooting the three nodes, collect the Ancient Key), fly to the linked large structure, use the Ancient Key on its terminal. | Beacon systems are listed on the Fandom Guardian Beacon page; each links to one structure. |

### 7.3 Human broker: pre-engineered V1 SCO drives (Fandom "Frame Shift Drive (SCO)", verified 2026-12-17)

Repeat purchases, not unlocks. Each has Increased Range and Faster Boot Sequence pre-applied and accepts an experimental at any FSD engineer.

| Class | Datamined Wake Exceptions | Tellurium | Electrochemical Arrays | Chemical Processors | Propulsion Elements | Titan Drive Component |
|---|---|---|---|---|---|---|
| 2A | 10 | 14 | 6 | 9 | 4 | 1 |
| 3A | 12 | 16 | 9 | 11 | 5 | 1 |
| 4A | 13 | 20 | 9 | 13 | 6 | 1 |
| 5A | 15 | 24 | 12 | 14 | 7 | 1 |
| 6A | 15 | 28 | 12 | 16 | 8 | 1 |
| 7A | 16 | 28 | 14 | 18 | 12 | 1 |
| 8A | not yet documented | | | | | |

### 7.4 Human broker: other items (Fandom "Technology Broker", verified 2026-12-17)

| Item | Kind | Cost |
|---|---|---|
| Corrosion Resistant Cargo Rack (Class 4) | unlock | 16 Meta-Alloys; 26 Iron; 18 Chemical Manipulators; 22 Radiation Baffle; 12 Neofabric Insulation |
| Enzyme Missile Rack (Fixed, Class 2) | unlock | 15 Tungsten; 16 Thargoid Energy Cell; 18 Thargoid Organic Circuitry; 16 Molybdenum; 6 Radiation Baffle |
| Meta Alloy Hull Reinforcement | unlock | 16 Meta-Alloys; 25 Focus Crystals; 22 Aberrant Shield Pattern Analysis; 20 Configurable Components; 12 Reinforced Mounting Plate |
| Remote Release Flechette Launcher (Fixed, Class 2) | unlock | 22 Rhenium; 30 Iron; 24 Molybdenum; 26 Germanium; 8 CMM Composite |
| Remote Release Flechette Launcher (Turreted, Class 2) | unlock | 20 Rhenium; 28 Iron; 28 Molybdenum; 24 Germanium; 10 Articulation Motors |
| Shock Cannon (Fixed, Class 1) | unlock | 8 Vanadium; 10 Tungsten; 8 Rhenium; 12 Technetium; 4 Power Converter |
| Shock Cannon (Fixed, Class 2) | unlock | 24 Vanadium; 22 Tungsten; 20 Rhenium; 28 Technetium; 6 Ion Distributor |
| Shock Cannon (Fixed, Class 3) | unlock | 28 Vanadium; 26 Tungsten; 24 Rhenium; 26 Technetium; 8 Power Converter |
| Shock Cannon (Gimballed, Class 1) | unlock | 10 Vanadium; 11 Tungsten; 8 Rhenium; 10 Technetium; 4 Power Transfer Bus |
| Shock Cannon (Gimballed, Class 2) | unlock | 22 Tungsten; 20 Rhenium; 28 Technetium; 24 Vanadium; 10 Power Converter |
| Shock Cannon (Gimballed, Class 3) | unlock | 28 Vanadium; 24 Tungsten; 24 Rhenium; 22 Technetium; 12 Power Transfer Bus |
| Shock Cannon (Turreted, Class 1) | unlock | 8 Vanadium; 12 Tungsten; 10 Rhenium; 10 Technetium; 4 Ion Distributor |
| Shock Cannon (Turreted, Class 2) | unlock | 24 Vanadium; 22 Tungsten; 20 Rhenium; 28 Technetium; 8 Power Transfer Bus |
| Shock Cannon (Turreted, Class 3) | unlock | 26 Vanadium; 28 Tungsten; 22 Rhenium; 24 Technetium; 10 Ion Distributor |
| Engineered Detailed Surface Scanner V1 | repeat purchase | 24 Niobium; 28 Mechanical Components; 22 Germanium; 26 Mechanical Scrap |
| Engineered FSD V1 (Class 5, non-SCO) | repeat purchase | 18 Datamined Wake Exceptions; 26 Tellurium; 26 Electrochemical Arrays; 28 Chemical Processors |
| Engineered Seeker Missile Rack V1 (Fixed, Class 2) | repeat purchase | 16 Proto Radiolic Alloys; 24 Conductive Ceramics; 26 Hybrid Capacitors; 28 Phosphorus; 10 Osmium |
| Modified Mining Laser (Fixed, Class 1) | repeat purchase | 20 Arsenic; 24 Rhenium; 28 Phosphorus; 16 Osmium |
| Thargoid Bobblehead | cosmetic | 10 Meta-Alloys; 1 Thargoid Heart |

### 7.5 Rescue megaship brokers (Thargoid war items, still available)

| Item | Cost |
|---|---|
| Azimuth Enhanced AX Multi-cannon (Gimbal, Class 2) | 9 Iron; 11 Zirconium; 6 Bio-Mechanical Conduits; 7 Wreckage Components; 14 Weapon Parts |
| Azimuth Enhanced AX Multi-cannon (Gimbal, Class 3) | 11 Iron; 16 Zirconium; 6 Ship Systems Data; 9 Bio-Mechanical Conduits; 12 Wreckage Components; 17 Weapon Parts |
| TG Pulse Neutraliser | 1 Unclassified Relic; 5 Massive Energy Surge Analytics; 5 Propulsion Elements; 5 Sensor Fragment |
| Caustic Sink Launcher | 5 Caustic Tissue Sample; 10 Galvanising Alloys; 10 Corrosive Mechanisms; 15 Chemical Storage Units; 20 Caustic Shard |

EDEngineer additionally lists "Sirius Modified Heat Sink Launcher" and "Sirius Modified AX Missile Rack (Medium, Large)" as Human broker items (2024 data, not re-verified).

### 7.6 Pre-engineered modules from Community Goals (Fandom "Engineers", section "Pre-Engineered modules")

These cannot be bought anywhere unless the "Tech Broker" column says yes; an app should list them as owned-or-not, never as craftable. Items marked broker-available: Detailed Surface Scanner (Expanded Probe Scanning Radius x2), Frame Shift Drive class 5 (Increased Range plus Faster Boot Sequence), Frame Shift Drive (SCO) classes 2 to 7 (Increased Range, from the Battle for Sol CG, now the V1 SCO above), Guardian Gauss Cannon (High Capacity plus Burst Fire), Guardian Plasma Charger (Focused plus Overcharged), Guardian Shard Cannon (Focused plus Long Range with Penetrator Munitions), Mining Laser (Long Range), Seeker Missile Rack class 2 (High Capacity plus Lightweight with Thermal Cascade). CG-only examples: Abrasion Blaster (Long Range), Cargo Rack classes 5 and 6 (Expanded), Electronic Countermeasure (Lightweight plus Shielded), Enzyme Missile Rack (High Capacity plus Increased Caustic Damage), Fragment Cannon (Double Shot plus High Capacity with Screening Shell), Multi-cannon class 2 (Rapid Fire with Overcharged and Phasing Sequence), Point Defence (Focused plus Lightweight), Power Distributor classes 3, 4 and 6 (System Focused plus Engine Focused), Power Plant class 3 (Armoured plus Overcharged) and classes 3 to 5 (Overcharged), Railgun class 2 (Long Range plus High Capacity with Feedback Cascade), Seeker Missile Rack class 2 (High Capacity plus Rapid Fire with Drag Munitions) and classes 2 and 3 (High Capacity plus Sturdy with FSD Interrupt), Shield Generator class 3 (Kinetic Resistant plus Thermal Resistant), Kill Warrant Scanner (Fast Scan plus Long Range; dead content since 4.5.0.0). Merc Gear (4.4.0.0) adds a further set of pre-engineered hardpoints, core and optional modules bought with Merc Coin; the Fandom Operations page lists them without costs.

## 8. What an experienced but inattentive player usually misses

Ranked by how much time or material it wastes, highest first.

1. Rolls are deterministic since 18.08. At access grade 5 a grade 1 modification is one roll, grade 5 is five rolls. Anyone still "rolling for a good one" is burning materials for nothing; the result is fixed at the top of the range when the bar fills.
2. Access grade is per engineer and caps what they will do, and selling exploration data at the workshop is the fastest way up: about 16,000,000 cr of net data sold to Felicity Farseer or Lori Jameson opens grade 5 in one visit. Crafting alone takes 15 to 25 rolls.
3. Caps per grade (300, 250, 200, 150, 100). Collecting past the cap is wasted and the journal does not even record it. Farm grade 5 to 100 and trade down: one grade 5 unit is 3 of grade 4, 9 of grade 3, 27 of grade 2, 81 of grade 1 in the same category.
4. HGE contents depend on the signal's faction allegiance and state, and allegiance wins: an Imperial faction's HGE only ever holds Imperial Shielding, a Federal one only Core Dynamics or Proprietary Composites. Pharmaceutical Isolators need an Outbreak faction in a system of more than 1,000,000 population; Military Grade Alloys and Supercapacitors need War or Civil War; the Proto set needs Boom or Expansion in a non-superpower faction.
5. One encoded site covers all encoded grade 5: the Jameson crash site (HIP 12099 1 B) fills Adaptive Encryptors Capture and Modified Embedded Firmware, which trade 6 to 1 at an Encoded trader into Datamined Wake Exceptions, Abnormal Compact Emissions Data, Peculiar Shield Frequency Data and Classified Scan Fragment. Wake scanning for Datamined Wake Exceptions is far slower.
6. Crystalline shards never give Selenium. Selenium comes from brain trees, geological sites, missions, or 6 Tin at a Raw trader. Players fly 1,500 ly to the shards and come back short on the one grade 4 raw they needed for Dirty Drives grade 5.
7. The pre-engineered V1 SCO drive from a Human technology broker beats any player-engineered SCO (both Increased Range and Faster Boot Sequence) and still takes Mass Manager. Each class costs one Titan Drive Component, which now only exists at Titan graveyards, plus a few dozen common materials.
8. Remote Workshop: once an engineer is unlocked, every blueprint they offer that is already on a module can be re-rolled and experimentals applied from any station's Outfitting for a credit fee. Only new blueprints, grade jumps on a module that never had that blueprint, and pinning require the trip. One pinned blueprint per engineer can be applied fresh from anywhere.
9. Powerplay 2.0 gives every Power all 12 modules eventually, in a different order; the historic exclusives (Prismatic Shield Generator, Pack-Hound, Imperial Hammer) no longer require pledging to that Power, only reaching the rank in the matrix (section 1.4). Rank 34 is the earliest module for any Power.
10. Material traders have hard location rules (population 1,000,000 to 22,000,000, medium or high security, not Criminal-controlled, economy decides the type). Searching Outfitting at random stations wastes jumps; use the nearest-service finders or the `Docked` services list.
11. Mission rewards since 18.08 offer up to 24 units per mission and often grade 5 manufactured items; stacking massacre or wing missions for Proto Radiolic Alloys or Pharmaceutical Isolators is competitive with HGE hunting.
12. Dav's Hope tops out at grade 4; it fills the mid-grade manufactured categories quickly but gives no grade 5. HGEs and missions are the grade 5 sources.
13. Odyssey engineers were cheapened in 18.08 (Kit Fowler 5 Opinion Polls, Wellington Beck 15 media, Yarden Bond 5 Smear Campaign Plans, Hero Ferrari's referral 5 Settlement Defence Plans) and Power Regulators are no longer an ingredient in any on-foot modification. Hoarding Power Regulators for engineering is pointless; they only power dead settlements.
14. Guardian unlocks need exactly 6 module fragments, 18 weapon fragments and 3 vessel fragments in total; the terminal eats one Ancient Relic per activation and Sentinels respawn on relog, so bring several relics and a corrosion-resistant rack if hauling relics. Vessel fragments exist only at the large beacon-linked structures.
15. Kill Warrant Scanner no longer exists (4.5.0.0). Saved builds in Coriolis or EDSY that carry one will not load correctly in game; the utility slot should become a Scanner Scrambler, Shield Booster or heat sink.
16. Synthesis inside an Operation is free and the material stock is restored afterwards; players still ration AFMU refills and FSD injections there.
17. Engineer referrals need grade 3 access plus roughly half of grade 4 with the referrer, and sometimes a game restart, before the invitation arrives; players sit at grade 3 waiting for a message that will not come.

## 9. Sources

All read on 2026-12-17.

Official (Frontier):

1. Update notes index: https://www.elitedangerous.com/news/updates
2. Update 18.08 (engineering rebalance): https://www.elitedangerous.com/update-notes/4-0-18-08
3. Ascendancy 4.0.19.0 (Powerplay 2.0): https://www.elitedangerous.com/update-notes/4-0-19-0
4. Vanguards 4.2.0.0: https://www.elitedangerous.com/update-notes/4-2-0-0
5. Caspian Explorer 4.3.0.0: https://www.elitedangerous.com/update-notes/4-3-0-0
6. Rhino 4.4.1.0: https://www.elitedangerous.com/news/updates/4-4-1-0
7. Anaconda Mk II 4.4.2.0: https://www.elitedangerous.com/news/updates/4-4-2-0
8. Law & Disorder 4.5.0.0: https://www.elitedangerous.com/news/updates/4-5-0-0
9. Operations update notes (Frontier forums): https://forums.frontier.co.uk/threads/elite-dangerous-operations-update-notes.648012/

Fandom wiki (https://elite-dangerous.fandom.com/wiki/...), read through the MediaWiki API `api.php?action=parse&prop=wikitext`:

10. Engineers: https://elite-dangerous.fandom.com/wiki/Engineers
11. Individual Odyssey engineer pages: Domino_Green, Hero_Ferrari, Jude_Navarro, Kit_Fowler, Terra_Velasquez, Oden_Geiger, Wellington_Beck, Uma_Laszlo, Yarden_Bond, Baltanos, Eleanor_Bresa, Rosa_Dayette, Yi_Shen (same URL prefix)
12. Materials, Raw_Materials, Manufactured_Materials, Encoded_Materials: https://elite-dangerous.fandom.com/wiki/Materials
13. Material Trader: https://elite-dangerous.fandom.com/wiki/Material_Trader
14. Technology Broker: https://elite-dangerous.fandom.com/wiki/Technology_Broker
15. High Grade Emissions: https://elite-dangerous.fandom.com/wiki/High_Grade_Emissions
16. Crystalline Shard: https://elite-dangerous.fandom.com/wiki/Crystalline_Shard
17. Brain Tree: https://elite-dangerous.fandom.com/wiki/Brain_Tree
18. Dav's Hope: https://elite-dangerous.fandom.com/wiki/Dav%27s_Hope
19. Shipwreck (crash site list): https://elite-dangerous.fandom.com/wiki/Shipwreck
20. John Jameson: https://elite-dangerous.fandom.com/wiki/John_Jameson
21. Guardian Structure, Guardian Beacon, Guardian Module/Weapon/Vessel Blueprint Fragment, Ancient Ruins: https://elite-dangerous.fandom.com/wiki/Guardian_Structure and sibling pages
22. Frame Shift Drive (SCO): https://elite-dangerous.fandom.com/wiki/Frame_Shift_Drive_(SCO)
23. Powerplay (ranks and module matrix): https://elite-dangerous.fandom.com/wiki/Powerplay
24. Content update history: https://elite-dangerous.fandom.com/wiki/Content_update_history
25. Pre-Built Ships: https://elite-dangerous.fandom.com/wiki/Pre-Built_Ships
26. Operations, Mercenary, Nomad, Copperhead, Kill Warrant Scanner, Thargoid Titan (Titan Graveyard section), Sensor Fragment, Thargoid Surface Site, Assets, Goods, Data: same URL prefix with the page title

Data repositories:

27. EDCD coriolis-data: https://github.com/EDCD/coriolis-data (files `modifications/blueprints.json`, `modifications/modules.json`, `modifications/specials.json`, `modifications/modifications.json`, `modules/standard/frame_shift_drive.json`, `ships/`), read from raw.githubusercontent.com on the master branch
28. EDSY: https://github.com/taleden/EDSY (`eddb.js`), live site https://edsy.org
29. EDEngineer: https://github.com/msarilar/EDEngineer (`EDEngineer/Resources/Data/blueprints.json`)
30. EDCD FDevIDs: https://github.com/EDCD/FDevIDs (`material.csv`, `microresources.csv`, `engineers.csv`, material trader and tech broker economy rule)

Finders and other references:

31. Spansh station search: https://spansh.co.uk/stations and https://spansh.co.uk/api/stations/field_values/services
32. Inara engineers list and pages: https://inara.cz/elite/engineers/ and https://inara.cz/elite/engineer/1/ (Felicity Farseer), /4/ (The Dweller), /7/ (Marco Qwent), /25/ (Chloe Sedesi), /27/ (Domino Green), /28/ (Hero Ferrari), /30/ (Wellington Beck), /32/ (Uma Laszlo), /33/ (Yarden Bond), /35/ (Baltanos). Inara's nearest-service search: https://inara.cz/elite/nearest/
33. newp.io engineers summary: https://newp.io/engineers

Not reachable during this research: reddit.com (skipped by instruction), canonn.science (connection timed out), forums.frontier.co.uk direct fetches (403; one thread URL is cited from the Fandom reference list), inara.cz page content (access check; not bypassed).
