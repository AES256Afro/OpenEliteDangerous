"""Remote workshop advice: when a trip to the engineer is needed and when any station will do."""

from __future__ import annotations

from openelite.advisor.wishlist import Wishlist, ship_plan, wishlist_plan
from openelite.advisor.workshop import Pins, advise, engineer_blueprints, trips
from openelite.kb.loader import load
from tests.test_state import make_state

DECIAT = [122.625, -0.8125, -47.2812]  # Felicity Farseer's system


def eng(eid: int, name: str, system: str, max_grade: int, status: str = "Unlocked", rank: int = 5) -> dict:
    now = min(max_grade, max(rank, 1)) if status == "Unlocked" else 0
    return {"id": eid, "name": name, "system": system, "max_grade": max_grade, "status": status, "rank": rank, "now": now}


FARSEER = eng(300100, "Felicity Farseer", "Deciat", 5, rank=3)
MARTUUK = eng(300160, "Elvira Martuuk", "Khun", 5, rank=5)
PALIN_LOCKED = eng(300220, "Professor Palin", "Arque", 5, status="Invited", rank=0)


def test_every_engineer_has_coordinates():
    kb = load("engineers")
    for e in kb["ship_engineers"] + kb["odyssey_engineers"]:
        assert len(e["coords"]) == 3 and all(isinstance(x, (int, float)) for x in e["coords"]), e["name"]


def test_existing_blueprint_goes_remote_within_rank():
    w = advise([FARSEER, MARTUUK], DECIAT, current_bp="FSD_LongRange", current_grade=2, target_bp="FSD_LongRange", target_grade=5)
    assert w["where"] == "remote" and w["engineer"] == "Elvira Martuuk"
    assert w["text"] == "No trip needed: open the Remote Workshop in Outfitting at any station and pick Elvira Martuuk: G3 to G5."

    w = advise([FARSEER], DECIAT, current_bp="FSD_LongRange", current_grade=2, target_bp="FSD_LongRange", target_grade=5)
    assert w["where"] == "rank" and w["upto"] == 3
    assert w["text"].startswith("The Remote Workshop takes it to G3 with Felicity Farseer from any station; G4 and up need a higher rank")

    w = advise([FARSEER], DECIAT, current_bp="FSD_LongRange", current_grade=3, target_bp="FSD_LongRange", target_grade=5)
    assert w["where"] == "rank" and w["upto"] is None and w["text"].startswith("Your rank with Felicity Farseer stops at G3")


def test_experimental_only_and_done():
    w = advise([FARSEER], DECIAT, current_bp="FSD_LongRange", current_grade=5, target_bp="FSD_LongRange", target_grade=5, experimental="special_fsd_heavy")
    assert w["where"] == "remote" and w["text"].endswith("pick Felicity Farseer: Mass Manager.")
    w = advise([FARSEER], DECIAT, current_bp="FSD_LongRange", current_grade=5, target_bp="FSD_LongRange", target_grade=5,
               experimental="special_fsd_heavy", experimental_done=True)
    assert w["where"] == "done" and w["text"] == ""


def test_new_blueprint_needs_the_nearest_workshop_unless_pinned():
    w = advise([MARTUUK, FARSEER], DECIAT, current_bp="", current_grade=0, target_bp="FSD_LongRange", target_grade=3)
    # Both reach grade 3; Farseer's workshop is in the system the commander is in.
    assert w["where"] == "trip" and w["engineer"] == "Felicity Farseer" and w["distance_ly"] == 0.0
    assert w["text"] == ("Trip needed to start a new blueprint: Felicity Farseer, Deciat (0.0 ly). "
                         "After the first roll there, the rest can be done from any station's Remote Workshop.")
    # Only Martuuk reaches grade 5 today, so the farther workshop wins.
    w = advise([MARTUUK, FARSEER], DECIAT, current_bp="FSD_FastBoot", current_grade=5, target_bp="FSD_LongRange", target_grade=5)
    assert w["where"] == "trip" and w["engineer"] == "Elvira Martuuk" and w["distance_ly"] > 50

    w = advise([MARTUUK, FARSEER], DECIAT, current_bp="", current_grade=0, target_bp="FSD_LongRange", target_grade=5, pins={"300100": "FSD_LongRange"})
    assert w["where"] == "pinned" and "pinned this blueprint at Felicity Farseer" in w["text"]

    low = eng(300100, "Felicity Farseer", "Deciat", 1, rank=5)
    w = advise([low], DECIAT, current_bp="", current_grade=0, target_bp="PowerPlant_Armoured", target_grade=5)
    assert w["text"].endswith("up to G1, the most Felicity Farseer offers on this module.")


def test_nothing_unlocked_points_at_the_nearest_engineer_to_unlock():
    w = advise([PALIN_LOCKED], DECIAT, current_bp="", current_grade=0, target_bp="Engine_Dirty", target_grade=5)
    assert w["where"] == "unlock" and w["engineer"] == "Professor Palin" and "invited, not unlocked yet" in w["text"]
    assert advise([], None, current_bp="", current_grade=0, target_bp="X", target_grade=5)["where"] == "none"


def test_trips_group_jobs_by_engineer():
    jobs = [
        {"label": "Thrusters on Wander", "workshop": {"where": "trip", "engineer": "B", "engineer_id": 2, "system": "s", "distance_ly": 90.0}},
        {"label": "Power Plant on Wander", "workshop": {"where": "trip", "engineer": "A", "engineer_id": 1, "system": "s", "distance_ly": 10.0}},
        {"label": "Sensors on Wander", "workshop": {"where": "trip", "engineer": "A", "engineer_id": 1, "system": "s", "distance_ly": 10.0}},
        {"label": "FSD on Wander", "workshop": {"where": "remote", "engineer": "A", "engineer_id": 1, "system": "s", "distance_ly": 10.0}},
    ]
    t = trips(jobs)
    assert [x["engineer"] for x in t] == ["A", "B"] and t[0]["jobs"] == ["Power Plant on Wander", "Sensors on Wander"]


def test_pins_persist_and_engineer_blueprints(tmp_path):
    p = Pins(tmp_path / "pins.json")
    p.set(300100, "FSD_LongRange")
    assert Pins(tmp_path / "pins.json").pins == {"300100": "FSD_LongRange"}
    p.set(300100, "")
    assert Pins(tmp_path / "pins.json").pins == {}
    opts = engineer_blueprints(300100)
    assert {"blueprint": "FSD_LongRange", "module": "Frame Shift Drive"} in opts
    assert engineer_blueprints(1) == []


def test_ship_plan_and_wishlist_carry_the_advice(tmp_path):
    st = make_state()
    ship = st.current_ship
    plan = ship_plan(st, ship, {})
    fsd = next(r for r in plan["modules"] if r["group"] == "fsd")
    # The test pilot's FSD is Increased Range G3 and Farseer, the only unlocked engineer, is at rank 3.
    assert fsd["workshop"]["where"] == "rank" and fsd["workshop"]["engineer"] == "Felicity Farseer"
    assert all("workshop" in p for p in fsd["picks"])

    wl = Wishlist(tmp_path / "wishlist.json")
    wl.add({"ship_id": ship.ship_id, "slot": fsd["slot"], "item": fsd["item"], "group": "fsd",
            "blueprint": "FSD_LongRange", "target_grade": 5, "experimental": ""})
    wp = wishlist_plan(st, wl, {}, {"300100": "FSD_LongRange"})
    e = wp["entries"][0]
    assert e["workshop"]["where"] == "rank" and e["label"] == "Frame Shift Drive on Wander"
    assert wp["summary"]["remote"] == 0 and wp["summary"]["trips"] == 0 and wp["trips"] == []
