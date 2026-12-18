"""The "how to get there" paths: a suit and a navy rank, filled from the journal, with the station
searches faked."""

from __future__ import annotations

from openelite.advisor import howto
from openelite.advisor.activities import activity_detail
from openelite.advisor.tonight import tonight
from openelite.advisor.worth_doing import worth_doing
from tests.test_state import make_state

PIONEER = [{"station": "Shop Port", "system": "Nearby", "distance_ly": 12.5, "distance_ls": 300, "type": "Coriolis Starport",
            "large_pads": 4, "medium_pads": 4, "small_pads": 4, "planetary": False}]


def _steps(path):
    return [s for sec in path["sections"] for s in sec["steps"]]


def test_artemis_path_from_a_station_without_pioneer_supplies():
    st = make_state()
    st.session.odyssey = True
    asked = []
    path = howto.suit_path(st, "explorationsuit", lambda svc: asked.append(svc) or PIONEER)
    assert asked == ["Pioneer Supplies"] and path["title"] == "Artemis suit" and not path["have"]
    steps = _steps(path)
    texts = [s["text"] for s in steps]
    assert texts[0] == "Play with Odyssey on." and steps[0]["status"] == "done"
    assert texts[1] == "150,000 Cr for a grade 1 Artemis." and steps[1]["status"] == "done" and "50.0M Cr" in steps[1]["detail"]
    assert "Test Port has no Pioneer Supplies." in texts
    near = next(s for s in steps if s["text"].startswith("Nearest Pioneer Supplies from Testland"))
    assert near["status"] == "next" and near["stations"] == PIONEER and near["links"][0]["view"] == "finders/service/pioneer"
    full = next(s for s in steps if "full range" in s["text"])
    assert {lk["plot"] for lk in full["links"]} == {"Brestla", "Shinrarta Dezhra"}
    assert any("Genetic Sampler" in s["detail"] for s in steps if s["text"].startswith("Buy it"))
    # The upgrade section counts what the ship locker holds.
    up = path["sections"][1]
    assert up["steps"][0]["text"] == "Grade 2: 600,000 Cr plus 1 Suit Schematic, 1 Health Monitor, 1 Manufacturing Instructions, 2 Aerogel, 2 Graphene."
    st.odyssey.locker_components["graphene"] = 3
    graphene = next(s for s in _steps(howto.suit_path(st, "explorationsuit")) if s["text"].startswith("Graphene"))
    assert graphene["text"] == "Graphene (assets): you have 3." and graphene["status"] == "done"


def test_artemis_path_when_docked_at_a_store_short_of_credits_and_offline():
    st = make_state()
    st.credits = 100_000
    st.session.odyssey = False
    st.location.station_services.append("shop")

    def down(_svc):
        raise OSError("no network")

    steps = _steps(howto.suit_path(st, "explorationsuit", down))
    assert steps[0]["status"] == "todo"
    assert steps[1]["status"] == "todo" and "50,000 Cr short" in steps[1]["detail"] and steps[1]["links"][0]["view"] == "trade"
    assert steps[2]["text"] == "Test Port has Pioneer Supplies: you can buy it here." and steps[2]["status"] == "next"
    assert "Spansh did not answer" in steps[3]["detail"] and steps[3]["status"] == "info"


def test_owned_suit_and_unknown_suit():
    st = make_state()
    st.odyssey.suits_owned[1] = "$ExplorationSuit_Class1_Name;"
    path = howto.suit_path(st, "explorationsuit")
    assert path["have"] and _steps(path)[0]["status"] == "done"
    assert howto.suit_path(st, "nosuchsuit") is None


def test_corvette_rank_path():
    st = make_state()
    assert howto.next_ship_rank("Federation", st.ranks["Federation"]) == 12
    seen = {}
    yards = [{**PIONEER[0], "price": 187_000_000}]
    path = howto.rank_path(st, "Federation", 12,
                           aligned=lambda side: seen.setdefault("side", side) and [{**PIONEER[0], "faction": "Fed Group"}],
                           shipyards=lambda name: seen.setdefault("ship", name) and yards)
    assert seen == {"side": "Federation", "ship": "Federal Corvette"}
    assert path["title"] == "Federal Navy: Rear Admiral" and path["goal"] == "Rear Admiral opens Federal Corvette."
    steps = _steps(path)
    assert steps[0]["text"].startswith("You are Post Commander (rank 10), 19% toward Post Captain. Rear Admiral is rank 12: 2 promotions to go.")
    assert steps[1]["text"] == "The ranks on the way: Post Captain; Rear Admiral (opens Federal Corvette)."
    fill = steps[2]
    assert fill["status"] == "next" and "donation missions" in fill["detail"]
    here = next(s for s in steps if s["text"].startswith("Here in Testland"))
    assert "Test Blues (your reputation with them -50" in here["text"] and "Test Corp" not in here["text"]
    near = next(s for s in steps if s["text"].startswith("Nearest stations run by a Federation-aligned faction"))
    assert near["stations"][0]["faction"] == "Fed Group"
    ship = steps[-1]
    assert ship["text"] == "Buy the Federal Corvette." and ship["stations"] == yards and ship["links"][0]["view"] == "finders/ship/federation_corvette"


def test_promotion_waiting_and_rank_held():
    st = make_state()
    path = howto.rank_path(st, "Empire", 3)
    steps = _steps(path)
    assert steps[2]["text"] == "Your bar is at 100%: take a promotion mission now." and "Imperial Navy" in steps[2]["detail"]
    assert "No Empire-aligned faction in Testland." in [s["text"] for s in steps]
    held = howto.rank_path(st, "Federation", 4)
    assert held["have"] and _steps(held)[0]["status"] == "done"
    assert howto.rank_path(st, "Alliance", 3) is None


def test_pages_link_to_the_paths():
    st = make_state()
    st.session.odyssey = True
    exo = next(c for c in tonight(st) if c["key"] == "exobio")
    assert exo["links"] == [{"label": "Where to buy one and what it costs", "view": "path/suit/explorationsuit"}]
    promo = next(i for i in worth_doing(st) if i["key"] == "promo-empire")
    assert promo["view"] == "path/rank/Empire/3"
    combat = activity_detail("combat", st)
    corvette = next(t for t in combat["tiers"] if t["symbol"] == "federation_corvette")
    assert corvette["rank"]["path"] == "path/rank/Federation/12"
    exobio = activity_detail("exobiology", st)
    artemis = next(r for r in exobio["requirements"] if r.get("kind") == "suit")
    assert artemis["path"] == "path/suit/explorationsuit" and artemis["met"] is None


def test_module_pick_sizes_to_the_free_slots():
    st = make_state()
    ship = st.current_ship
    # A Mandalay with its FSD and a size 5 internal fitted: the largest free optional slot is size 6.
    assert howto.free_slots(ship)["internal"][0] == 6
    assert howto.module_pick(ship, "int_fuelscoop") == {"symbol": "int_fuelscoop_size6_class5", "name": "Fuel Scoop 6A"}
    # Collector controllers come in odd sizes only, so a size 6 slot takes the 5A.
    assert howto.module_pick(ship, "int_dronecontrol_collection")["symbol"] == "int_dronecontrol_collection_size5_class5"
    assert howto.module_pick(ship, "int_detailedsurfacescanner")["symbol"] == "int_detailedsurfacescanner_tiny"
    assert howto.module_pick(ship, "hpt_shieldbooster")["symbol"] == "hpt_shieldbooster_size0_class5"
    assert howto.module_pick(ship, "hpt_multicannon") is None
    # Families named without a class: the largest that fits, and the better rating when there are two.
    assert howto.module_pick(ship, "int_guardianfsdbooster")["symbol"] == "int_guardianfsdbooster_size5"
    assert howto.module_pick(ship, "int_buggybay")["symbol"] == "int_buggybay_size6_class2"
    assert howto.module_pick(None, "int_fuelscoop") is None
    link = howto.module_link(st, ship, "int_fuelscoop")
    assert link == {"label": "Fuel Scoop 6A: nearest sellers", "view": "finders/module/int_fuelscoop_size6_class5"}
    st.outfitting_here = {"market_id": st.location.market_id, "items": {"int_fuelscoop_size6_class5": 28_763_610}}
    assert howto.module_link(st, ship, "int_fuelscoop")["label"] == "Fuel Scoop 6A: sold here for 28,763,610 Cr"
    # Every optional slot taken: the link goes to the builder to plan a swap.
    from openelite.advisor.builder import layout
    from openelite.journal.state import ShipModule

    ship.modules += [ShipModule(slot=s["slot"], item="int_cargorack_size1_class1") for s in layout("mandalay") if s["section"] == "internal"]
    assert howto.module_link(st, ship, "int_fuelscoop") == {"label": "No free slot for it: plan a swap in Loadouts", "view": "loadouts"}
    # A hull with no layout in the module data: sized to the slots the loadout shows, never "no free slot".
    ship.ship_type = "nosuchhull"
    ship.modules = [ShipModule(slot="Slot01_Size8", item="int_cargorack_size8_class1"), ShipModule(slot="Slot02_Size4", item="int_cargorack_size4_class1")]
    assert howto.free_slots(ship) == {"internal": [8, 4], "utility": [], "known": False}
    assert howto.module_pick(ship, "int_fuelscoop")["symbol"] == "int_fuelscoop_size8_class5"
    assert howto.module_pick(ship, "hpt_shieldbooster") is None


def test_tonight_links_modules_and_hulls():
    cards = {c["key"]: c for c in tonight(make_state())}
    assert cards["relax"]["links"] == [{"label": "Detailed Surface Scanner 1I: nearest sellers", "view": "finders/module/int_detailedsurfacescanner_tiny"}]
    assert [lk["view"] for lk in cards["fight"]["links"]] == ["finders/ship/vulture", "finders/ship/krait_mkii"]


def test_pilot_rank_path_and_invite_links():
    st = make_state()
    path = howto.rank_path(st, "Combat", 4)
    steps = _steps(path)
    assert path["title"] == "Combat rank: Expert"
    assert [s["label"] for s in path["sources"]] == ["Pilots Federation ranks (wiki)"]
    assert steps[0]["text"].startswith("You are Competent (rank 3), 12% toward Expert.")
    assert "targets ranked above you" in steps[1]["detail"] and steps[1]["links"][0]["view"] == "activities/combat"
    assert howto.invite_help({"type": "rank", "rank": "Combat", "min": 4}) == {"label": "How to reach Expert", "view": "path/rank/Combat/4"}
    assert howto.invite_help({"type": "stat", "path": "Combat.Bounties_Claimed", "min": 15})["view"] == "activities/combat"
    assert howto.invite_help({"type": "stat", "path": "Combat.Combat_Bonds", "min": 1})["view"] == "activities/conflict"
    assert howto.invite_help({"type": "minor_faction_reputation", "faction": "X", "min": "cordial"})["view"] == "activities/missions"
    assert howto.invite_help({"type": "none"}) is None
    from openelite.advisor.engineering import engineers

    petra = next(e for e in engineers(st)["ship"] if e["name"] == "Petra Olmanova")
    assert petra["invite_help"]["view"].startswith("path/rank/Combat/")
    farseer = next(e for e in engineers(st)["ship"] if e["name"] == "Felicity Farseer")
    assert farseer["invite_help"] is None
    # An unlocked engineer whose requirement the journal cannot confirm (here a rank below it) gets no link.
    st.ranks["Explore"] = 1
    farseer = next(e for e in engineers(st)["ship"] if e["name"] == "Felicity Farseer")
    assert farseer["status"] == "Unlocked" and farseer["invite_met"] is False and farseer["invite_help"] is None
