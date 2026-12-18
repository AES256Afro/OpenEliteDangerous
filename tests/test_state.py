"""State replay on a small synthetic journal. No real commander data."""

from __future__ import annotations

from openelite.advisor.alerts import AlertEngine
from openelite.advisor.engineering import engineers
from openelite.advisor.system_story import from_journal, story
from openelite.advisor.tonight import tonight
from openelite.advisor.wishlist import Wishlist, ship_plan, wishlist_plan
from openelite.advisor.worth_doing import worth_doing
from openelite.journal.state import CommanderState

EVENTS = [
    {"timestamp": "2026-12-17T10:00:00Z", "event": "Fileheader", "gameversion": "4.5.0.2", "build": "r999", "Odyssey": True},
    {"timestamp": "2026-12-17T10:00:01Z", "event": "Commander", "FID": "F0000001", "Name": "Test Pilot"},
    {"timestamp": "2026-12-17T10:00:02Z", "event": "LoadGame", "Commander": "Test Pilot", "FID": "F0000001", "Ship": "mandalay",
     "ShipID": 3, "ShipName": "Wander", "ShipIdent": "WA-01", "GameMode": "Solo", "Credits": 50_000_000, "Loan": 0,
     "FuelLevel": 10.0, "FuelCapacity": 32.0, "Odyssey": True, "Horizons": True},
    {"timestamp": "2026-12-17T10:00:03Z", "event": "Rank", "Combat": 3, "Trade": 7, "Explore": 5, "Soldier": 2,
     "Exobiologist": 0, "Empire": 2, "Federation": 10, "CQC": 0},
    {"timestamp": "2026-12-17T10:00:03Z", "event": "Progress", "Combat": 12, "Trade": 87, "Explore": 31, "Soldier": 13,
     "Exobiologist": 0, "Empire": 100, "Federation": 19, "CQC": 0},
    {"timestamp": "2026-12-17T10:00:04Z", "event": "Reputation", "Empire": 75.0, "Federation": 75.0, "Alliance": 20.0},
    {"timestamp": "2026-12-17T10:00:05Z", "event": "EngineerProgress", "Engineers": [
        {"Engineer": "Felicity Farseer", "EngineerID": 300100, "Progress": "Unlocked", "RankProgress": 40, "Rank": 3},
        {"Engineer": "Domino Green", "EngineerID": 400002, "Progress": "Invited"},
        {"Engineer": "Petra Olmanova", "EngineerID": 300130, "Progress": "Known"},
    ]},
    {"timestamp": "2026-12-17T10:00:06Z", "event": "Materials",
     "Raw": [{"Name": "carbon", "Count": 300}, {"Name": "yttrium", "Count": 12}],
     "Manufactured": [{"Name": "chemicalprocessors", "Name_Localised": "Chemical Processors", "Count": 5}],
     "Encoded": [{"Name": "dataminedwake", "Name_Localised": "Datamined Wake Exceptions", "Count": 6}]},
    {"timestamp": "2026-12-17T10:00:07Z", "event": "Location", "StarSystem": "Testland", "SystemAddress": 42,
     "StarPos": [1.0, 2.0, 3.0], "Docked": True, "StationName": "Test Port", "StationType": "Coriolis", "MarketID": 7,
     "SystemAllegiance": "Independent", "SystemEconomy": "$economy_HighTech;", "SystemEconomy_Localised": "High Tech",
     "SystemGovernment": "$government_Corporate;", "SystemGovernment_Localised": "Corporate",
     "SystemSecurity": "$SYSTEM_SECURITY_high;", "SystemSecurity_Localised": "High Security", "Population": 2_000_000,
     "SystemFaction": {"Name": "Test Corp", "FactionState": "Boom"},
     "Factions": [
         {"Name": "Test Corp", "FactionState": "Boom", "Government": "Corporate", "Influence": 0.55, "Allegiance": "Independent",
          "Happiness_Localised": "Happy", "MyReputation": 40.0, "ActiveStates": [{"State": "Boom"}]},
         {"Name": "Test Reds", "FactionState": "CivilWar", "Government": "Communism", "Influence": 0.25, "Allegiance": "Independent",
          "Happiness_Localised": "Happy", "MyReputation": 0.0, "ActiveStates": [{"State": "CivilWar"}]},
         {"Name": "Test Blues", "FactionState": "CivilWar", "Government": "Democracy", "Influence": 0.20, "Allegiance": "Federation",
          "Happiness_Localised": "Happy", "MyReputation": -50.0, "ActiveStates": [{"State": "CivilWar"}]},
     ],
     "Conflicts": [{"WarType": "civilwar", "Status": "active",
                    "Faction1": {"Name": "Test Reds", "Stake": "Red Hub", "WonDays": 2},
                    "Faction2": {"Name": "Test Blues", "Stake": "Blue Dock", "WonDays": 1}}],
     "StationServices": ["dock", "materialtrader", "techBroker", "outfitting"], "StationEconomy_Localised": "High Tech"},
    {"timestamp": "2026-12-17T10:00:08Z", "event": "Loadout", "Ship": "mandalay", "ShipID": 3, "ShipName": "Wander",
     "ShipIdent": "WA-01", "HullValue": 20_000_000, "ModulesValue": 30_000_000, "Rebuy": 2_500_000, "MaxJumpRange": 70.5,
     "CargoCapacity": 16, "UnladenMass": 300.0, "FuelCapacity": {"Main": 32.0, "Reserve": 0.5},
     "Modules": [
         {"Slot": "FrameShiftDrive", "Item": "int_hyperdrive_overcharge_size5_class5", "On": True, "Priority": 0, "Health": 1.0,
          "Engineering": {"Engineer": "Felicity Farseer", "EngineerID": 300100, "BlueprintName": "FSD_LongRange",
                          "BlueprintID": 128673694, "Level": 3, "Quality": 1.0, "Modifiers": []}},
         {"Slot": "Slot01_Size5", "Item": "int_fuelscoop_size5_class5", "On": True, "Priority": 0, "Health": 1.0},
     ]},
    {"timestamp": "2026-12-17T10:00:09Z", "event": "Bounty", "Rewards": [{"Faction": "Test Corp", "Reward": 120_000}],
     "Target": "anaconda", "TotalReward": 120_000, "VictimFaction": "Test Reds"},
]


def make_state() -> CommanderState:
    st = CommanderState()
    for ev in EVENTS:
        st.apply(ev)
    return st


def test_replay_basics():
    st = make_state()
    assert st.commander == "Test Pilot"
    assert st.credits == 50_000_000
    assert st.location.system == "Testland" and st.location.docked and st.location.station == "Test Port"
    assert st.current_ship is not None and st.current_ship.max_jump_range == 70.5
    assert st.ranks["Trade"] == 7 and st.progress["Empire"] == 100
    assert st.materials.raw["carbon"] == 300
    assert st.unclaimed_bounties["Test Corp"] == 120_000
    assert len(st.location.conflicts) == 1


def test_worth_doing_finds_the_obvious():
    items = worth_doing(make_state(), comfort_mode=True)
    keys = {i["key"] for i in items}
    assert any(k.startswith("bounties") or "bount" in k for k in keys)
    assert any(k.startswith("promo-") for k in keys)


def test_tonight_cards_render():
    cards = tonight(make_state())
    assert len(cards) == 8
    relax = next(c for c in cards if c["key"] == "relax")
    assert any("Wander" in line or "Mandalay" in line for line in relax["lines"])


def test_engineers_join_kb_and_journal():
    r = engineers(make_state())
    by_name = {e["name"]: e for e in r["ship"] + r["odyssey"]}
    assert by_name["Felicity Farseer"]["status"] == "Unlocked" and by_name["Felicity Farseer"]["rank"] == 3
    assert by_name["Domino Green"]["status"] == "Invited"
    # Petra needs Combat Expert (4); the pilot is Competent (3).
    assert by_name["Petra Olmanova"]["invite_met"] is False
    # Farseer needs Explore Scout (2); the pilot is rank 5.
    assert by_name["Felicity Farseer"]["invite_met"] is True
    assert r["summary"]["total"] == 38
    # Material unlock items carry the trader type, so the page can link the nearest trader.
    ram = by_name["Ram Tah"]["unlock_items"][0]
    assert (ram["type"], ram["tradeable"]) == ("encoded", True)
    chloe = by_name["Chloe Sedesi"]["unlock_items"][0]
    assert (chloe["type"], chloe["tradeable"]) == ("manufactured", False)


def test_system_story_reads_conflicts_and_states():
    st = make_state()
    s = story(from_journal(st), st)
    text = " ".join(s["paragraphs"])
    assert "Test Corp" in text and "civil war" in text
    kinds = {o["kind"] for o in s["options"]}
    assert "fight" in kinds and "trade" in kinds
    assert any("Boom" == x["state"] for x in s["states"])
    assert any("Material trader (Encoded)" == sv for sv in s["services"])
    assert any(w.startswith("System security") for w in s["warnings"])


def test_alerts_fire_on_live_events_only_once_per_cooldown():
    st = make_state()
    eng = AlertEngine()
    first = eng.on_event({"event": "HeatWarning"}, st)
    second = eng.on_event({"event": "HeatWarning"}, st)
    assert len(first) == 1 and first[0].severity == "warn"
    assert second == []
    eng.on_status({"Flags": 1 << 24}, st)
    alerts = eng.on_status({"Flags": (1 << 24) | (1 << 23)}, st)
    assert any(a.key == "interdiction" for a in alerts)
    # On foot: aiming down sights (Flags2 bit 5) is not low oxygen (bit 6).
    eng2 = AlertEngine()
    eng2.on_status({"Flags": 0, "Flags2": 1}, st)
    assert eng2.on_status({"Flags": 0, "Flags2": 1 | (1 << 5)}, st) == []
    assert any(a.key == "oxygen" for a in eng2.on_status({"Flags": 0, "Flags2": 1 | (1 << 6)}, st))


def test_ship_plan_and_wishlist(tmp_path):
    st = make_state()
    ship = st.current_ship
    assert ship is not None
    plan = ship_plan(st, ship, {})
    fsd = next(r for r in plan["modules"] if r["group"] == "fsd")
    assert fsd["grade"] == 3 and fsd["blueprint"] == "FSD_LongRange"
    # Farseer is unlocked at access 3 and does FSD to grade 5, so grade 3 is the best today.
    assert fsd["best_now"] == 3
    assert fsd["finish"] is not None and fsd["finish"]["need"]
    scoop = next(r for r in plan["modules"] if r["group"] == "fs")
    assert scoop["picks"][0]["optional"] is True

    wl = Wishlist(tmp_path / "wishlist.json")
    wl.add({"ship_id": ship.ship_id, "slot": fsd["slot"], "item": fsd["item"], "group": "fsd",
            "blueprint": "FSD_LongRange", "target_grade": 5, "experimental": "special_fsd_heavy"})
    wp = wishlist_plan(st, wl, {})
    assert wp["summary"]["entries"] == 1
    e = wp["entries"][0]
    assert e["current_grade"] == 3 and e["rolls_left"] == 9 and e["present"] is True
    arsenic = next(s for s in wp["shopping"] if s["symbol"] == "arsenic")
    # Increased Range only asks for Arsenic at grade 5: five rolls, one each; the test pilot has none.
    assert arsenic["count"] == 5 and arsenic["short"] == 5
    assert any(src["specific"] for src in arsenic["sources"])
    # Adding the same slot again replaces the entry instead of doubling it.
    wl.add({"ship_id": ship.ship_id, "slot": fsd["slot"], "item": fsd["item"], "group": "fsd",
            "blueprint": "FSD_LongRange", "target_grade": 4, "experimental": ""})
    assert len(wl.entries) == 1 and wl.entries[0]["target_grade"] == 4
    wl.remove(wl.entries[0]["id"])
    assert wl.entries == []


def test_map_data_marks_places_and_route():
    from openelite.galaxy.map import map_data

    class FakeLookup:
        def sphere(self, name, radius):
            return [
                {"name": "Testland", "coords": {"x": 1, "y": 2, "z": 3}, "information": {"allegiance": "Independent", "population": 2000000},
                 "primaryStar": {"type": "K (Yellow-Orange) Star", "isScoopable": True}},
                {"name": "Nextdoor", "coords": {"x": 4, "y": 6, "z": 3}, "information": {}, "primaryStar": {"type": "L (Brown dwarf) Star", "isScoopable": False}},
            ]

        def coords(self, names):
            return {n.lower(): [100.0, 0.0, 0.0] for n in names}

    st = make_state()
    st.apply({"timestamp": "2026-12-17T10:00:10Z", "event": "NavRoute", "Route": [
        {"StarSystem": "Testland", "StarPos": [1, 2, 3], "StarClass": "K"},
        {"StarSystem": "Nextdoor", "StarPos": [4, 6, 3], "StarClass": "L"},
    ]})
    d = map_data(st, FakeLookup(), None, 50)
    assert d["center"]["name"] == "Testland" and d["center"]["is_here"]
    by = {s["name"]: s for s in d["systems"]}
    assert by["Nextdoor"]["distance"] == 5.0 and by["Nextdoor"]["star"] == "L"
    assert by["Testland"]["scoopable"] and by["Testland"]["visits"] == 1
    kinds = {m["kind"] for m in d["markers"]}
    assert {"engineer", "material", "here"} <= kinds
    assert len(d["route"]) == 2
    assert map_data(st, FakeLookup(), "Nowhere", 50)["center"]["name"] == "Nowhere"


def test_material_reaching_the_wishlist_need(tmp_path):
    from openelite.advisor.alerts import AlertEngine
    from openelite.advisor.wishlist import Wishlist, material_targets

    st = make_state()
    ship = st.current_ship
    fsd = next(m for m in ship.modules if m.slot == "FrameShiftDrive")
    wl = Wishlist(tmp_path / "wishlist.json")
    wl.add({"ship_id": ship.ship_id, "slot": fsd.slot, "item": fsd.item, "group": "fsd", "blueprint": "FSD_LongRange", "target_grade": 5, "experimental": ""})
    targets = material_targets(st, wl)
    assert targets["arsenic"]["count"] == 5 and targets["arsenic"]["for"][0].startswith("Frame Shift Drive on")
    eng = AlertEngine()
    eng.material_targets = lambda s: material_targets(s, wl)

    def collect(n, ts):
        ev = {"timestamp": ts, "event": "MaterialCollected", "Category": "Raw", "Name": "arsenic", "Count": n}
        st.apply(ev)
        return [a for a in eng.on_event(ev, st) if a.key.startswith("mat-target")]

    assert collect(3, "2026-12-18T10:00:00Z") == []
    got = collect(3, "2026-12-18T10:01:00Z")
    assert [(a.key, a.title) for a in got] == [("mat-target:arsenic", "Arsenic: 6 of 5, enough for the wishlist")]
    assert collect(1, "2026-12-18T10:02:00Z") == []  # already past the line
