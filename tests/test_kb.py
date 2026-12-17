"""The knowledge base must load, be internally consistent, and match the vendored EDCD tables."""

from __future__ import annotations

import csv

from openelite.kb import blueprints as bp
from openelite.kb.loader import kb_dir, load, materials_by_symbol, outfitting_names


def test_materials_match_fdevids():
    ours = materials_by_symbol()
    assert len(ours) >= 137
    with (kb_dir() / "vendor" / "fdevids" / "material.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    theirs = {r["symbol"].lower(): r for r in rows}
    missing = sorted(set(theirs) - set(ours))
    assert missing == [], f"materials missing from kb/materials.yaml: {missing}"
    for sym, row in theirs.items():
        assert ours[sym].grade == int(row["rarity"]), (sym, ours[sym].grade, row["rarity"])
    for info in ours.values():
        assert info.cap > 0, info.symbol


def test_engineers_unique_and_complete():
    kb = load("engineers")
    ship, ody = kb["ship_engineers"], kb["odyssey_engineers"]
    assert len(ship) == 25 and len(ody) == 13
    ids = [e["id"] for e in ship + ody]
    assert len(ids) == len(set(ids))
    with (kb_dir() / "vendor" / "fdevids" / "engineers.csv").open(encoding="utf-8", newline="") as f:
        fdev = {int(r["id"]): r["name"] for r in csv.DictReader(f)}
    for e in ship + ody:
        assert e["id"] in fdev, e["name"]
    for e in ship:
        assert e["modules"], e["name"]
        for item in e.get("unlock_items", []):
            assert item["kind"] in {"commodity", "material", "credits", "vouchers"}
    names = {e["name"] for e in ship}
    for e in ship:
        for r in e.get("reveals", []):
            assert r in names, (e["name"], r)


def test_material_sources_reference_known_symbols():
    known = set(materials_by_symbol())
    for src in load("material_sources")["sources"]:
        for sym in src["materials"]:
            assert sym in known or sym.startswith("any"), (src["key"], sym)


def test_blueprint_costs_resolve_to_symbols():
    bps = bp.blueprints()
    assert "FSD_LongRange" in bps
    unmatched = {c["name"] for b in bps.values() for g in b["grades"].values() for c in g["components"] if not c["symbol"]}
    assert unmatched == set()
    cost = bp.cost_for("FSD_LongRange", 5, {"arsenic": 2})
    arsenic = next(r for r in cost["need"] if r["symbol"] == "arsenic")
    assert arsenic["count"] == 5 and arsenic["have"] == 2 and arsenic["short"] == 3


def test_bgs_states_cover_journal_values():
    states = load("bgs")["states"]
    for name in ("Boom", "Bust", "Civil Unrest", "Civil War", "War", "Election", "Outbreak", "Famine", "Expansion", "Retreat", "Lockdown", "Pirate Attack"):
        assert name in states, name
        assert states[name]["meaning"]


def test_outfitting_names_cover_new_drives():
    names = outfitting_names()
    assert names["int_hyperdrive_overcharge_size8_class5"].startswith("Frame Shift Drive (SCO)")
    assert "Docking Computer" in names["int_dockingcomputer_advanced"]
