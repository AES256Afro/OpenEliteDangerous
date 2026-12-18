"""Notable bodies after Observatory's default criteria, and the premium materials system check."""

from __future__ import annotations

from openelite.advisor.alerts import AlertEngine
from openelite.advisor.callouts import body_notes, premium_system
from openelite.advisor.exploration import system_view
from openelite.journal.state import CommanderState

SYS = 4242


def scan(st: CommanderState, eng: AlertEngine, body_id: int, **kw) -> list:
    ev = {"timestamp": "2026-12-18T10:00:00Z", "event": "Scan", "ScanType": "Detailed", "SystemAddress": SYS, "BodyID": body_id,
          "BodyName": f"Callout {body_id}", "DistanceFromArrivalLS": 100.0, **kw}
    st.apply(ev)
    return eng.on_event(ev, st)


def test_body_notes_and_alerts():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T09:59:00Z", "event": "FSDJump", "StarSystem": "Callout", "SystemAddress": SYS, "StarPos": [0, 0, 0]})
    eng = AlertEngine()
    out = scan(st, eng, 3, PlanetClass="Rocky body", Landable=True, SurfaceGravity=31.0, Radius=1_200_000.0, MassEM=0.1,
               Atmosphere="thin sulfur dioxide atmosphere", Rings=[{"Name": "Callout 3 A Ring"}], RotationPeriod=-20_000.0, TidalLock=False,
               Eccentricity=0.93, OrbitalPeriod=50_000.0,
               Materials=[{"Name": "carbon", "Percent": 20.0}, {"Name": "germanium", "Percent": 3.0}, {"Name": "arsenic", "Percent": 1.0},
                          {"Name": "niobium", "Percent": 1.0}, {"Name": "yttrium", "Percent": 1.0}])
    notes = body_notes(st.bodies[3])
    assert notes == ["landable with rings", "landable with an atmosphere (thin sulfur dioxide atmosphere)", "high gravity (3.2 g)",
                     "5 of the 6 premium jump boost materials", "high eccentricity (0.93)", "fast rotation (5.6 h)"]
    alert = next(a for a in out if a.key.startswith("notable"))
    assert alert.title == "Notable: Callout 3" and alert.detail.startswith("Landable with rings; landable with an atmosphere (thin sulfur")
    # Nothing new on a repeat; a later signal count that adds a note speaks again.
    assert not [a for a in scan(st, eng, 3, PlanetClass="Rocky body", Landable=True, SurfaceGravity=31.0, Radius=1_200_000.0,
                                Atmosphere="thin sulfur dioxide atmosphere", Rings=[{"Name": "x"}], RotationPeriod=-20_000.0, Eccentricity=0.93,
                                Materials=[{"Name": m, "Percent": 1.0} for m in ("carbon", "germanium", "arsenic", "niobium", "yttrium")])
                if a.key.startswith("notable")]
    sig = {"timestamp": "2026-12-18T10:01:00Z", "event": "FSSBodySignals", "SystemAddress": SYS, "BodyID": 3, "BodyName": "Callout 3",
           "Signals": [{"Type": "$SAA_SignalType_Biological;", "Type_Localised": "Biological", "Count": 8}]}
    st.apply(sig)
    assert st.bodies[3].bio_signals == 8
    later = [a for a in eng.on_event(sig, st) if a.key.startswith("notable")]
    assert later and "diverse life (8 biological signals)" in later[0].detail
    # A plain gas giant is not notable; a tidally locked fast rotator is not either.
    assert body_notes(st.bodies[3].model_copy(update={"landable": False, "rings": [], "atmosphere": "", "eccentricity": 0.1, "rotation_period": 20_000.0,
                                                       "tidal_lock": True, "bio_signals": 0, "materials": {}})) == []
    assert [r["notes"] for r in system_view(st)["bodies"] if r["body"] == "Callout 3"][0][0] == "landable with rings"


def test_premium_system_needs_all_six_on_landables():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T09:59:00Z", "event": "FSDJump", "StarSystem": "Callout", "SystemAddress": SYS, "StarPos": [0, 0, 0]})
    eng = AlertEngine()
    scan(st, eng, 4, PlanetClass="Icy body", Landable=True, Materials=[{"Name": m, "Percent": 1.0} for m in ("carbon", "germanium", "arsenic")])
    scan(st, eng, 5, PlanetClass="Rocky body", Landable=True, Materials=[{"Name": m, "Percent": 1.0} for m in ("niobium", "yttrium")])
    done = {"timestamp": "2026-12-18T10:05:00Z", "event": "FSSAllBodiesFound", "SystemName": "Callout", "SystemAddress": SYS, "Count": 2}
    st.apply(done)
    assert premium_system(st) is None and not [a for a in eng.on_event(done, st) if a.key.startswith("premium")]
    scan(st, eng, 6, PlanetClass="Rocky body", Landable=True, Materials=[{"Name": "polonium", "Percent": 0.5}])
    got = [a for a in eng.on_event(done, st) if a.key.startswith("premium")]
    assert got and got[0].detail.startswith("Carbon on Callout 4") and "Polonium on Callout 6" in got[0].detail


def test_checks_against_parent_partner_and_rings():
    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T09:59:00Z", "event": "FSDJump", "StarSystem": "Callout", "SystemAddress": SYS, "StarPos": [0, 0, 0]})
    eng = AlertEngine()
    # The moon first: nothing to compare with until its parent is scanned.
    moon = dict(PlanetClass="Rocky body", Radius=500_000.0, SemiMajorAxis=140_000_000.0, Parents=[{"Planet": 10}, {"Star": 0}])
    out = scan(st, eng, 11, **moon)
    assert not [a for a in out if a.key.startswith("notable")]
    rings = [{"Name": "Callout 10 A Ring", "RingClass": "eRingClass_Icy", "InnerRad": 70_000_000.0, "OuterRad": 120_000_000.0},
             {"Name": "Callout 10 B Ring", "RingClass": "eRingClass_Rocky", "InnerRad": 121_000_000.0, "OuterRad": 145_000_000.0}]
    out = scan(st, eng, 10, PlanetClass="Sudarsky class I gas giant", Radius=50_000_000.0, SemiMajorAxis=9e11, Rings=rings, Parents=[{"Star": 0}])
    said = {a.title: a.detail for a in out if a.key.startswith("notable")}
    assert said["Notable: Callout 11"] == ("Close orbit (140,000 km out from a parent of 50,000 km radius); shepherd moon (orbits inside "
                                          "Callout 10's rings); close to a ring (4,500 km).")
    assert "Notable: Callout 10" not in said
    assert body_notes(st.bodies[10], st.bodies) == []  # 50,000 km wide rings on a 50,000 km giant are not wide
    assert body_notes(st.bodies[10].model_copy(update={"radius": 9_000_000.0}), st.bodies) == ["wide ring (A Ring, 50,000 km across)"]
    # A moon of the moon.
    scan(st, eng, 12, PlanetClass="Icy body", Radius=100_000.0, SemiMajorAxis=50_000_000.0, Parents=[{"Planet": 11}, {"Planet": 10}, {"Star": 0}])
    assert "nested moon (a moon of a moon)" in body_notes(st.bodies[12], st.bodies)
    assert body_notes(st.bodies[11]) == []  # without the system, only the body's own checks

    # A binary pair around barycentre 20: close, then touching at periapsis.
    scan(st, eng, 21, PlanetClass="Rocky body", Radius=4_000_000.0, SemiMajorAxis=9_000_000.0, Eccentricity=0.0, Parents=[{"Null": 20}, {"Star": 0}])
    out = scan(st, eng, 22, PlanetClass="Rocky body", Radius=4_500_000.0, SemiMajorAxis=8_000_000.0, Eccentricity=0.0, Parents=[{"Null": 20}, {"Star": 0}])
    said = {a.title: a.detail for a in out if a.key.startswith("notable")}
    assert said == {"Notable: Callout 22": "Close binary with Callout 21.", "Notable: Callout 21": "Close binary with Callout 22."}
    # At periapsis they are 9,000 x 0.4 + 8,000 x 0.4 = 6,800 km apart, less than the 8,500 km their radii add to.
    a, b = (st.bodies[i].model_copy(update={"eccentricity": 0.6}) for i in (21, 22))
    assert body_notes(b, {**st.bodies, 21: a, 22: b}) == ["colliding binary with Callout 21"]

    # Secondary stars: a white dwarf is called out, a K star is not, nor the arrival star.
    scan(st, eng, 2, StarType="DA", Radius=8_000_000.0, DistanceFromArrivalLS=1500.0)
    scan(st, eng, 3, StarType="K", Radius=500_000_000.0, DistanceFromArrivalLS=900.0)
    scan(st, eng, 0, StarType="N", Radius=12_000.0, DistanceFromArrivalLS=0.0)
    assert body_notes(st.bodies[2], st.bodies) == ["uncommon secondary star (white dwarf, 1,500 ls)"]
    assert body_notes(st.bodies[3], st.bodies) == [] and body_notes(st.bodies[0], st.bodies) == []


def test_every_surface_material_in_the_system():
    from openelite.advisor.callouts import SURFACE, surface_system

    st = CommanderState()
    st.apply({"timestamp": "2026-12-18T09:59:00Z", "event": "FSDJump", "StarSystem": "Callout", "SystemAddress": SYS, "StarPos": [0, 0, 0]})
    eng = AlertEngine()
    scan(st, eng, 4, PlanetClass="Icy body", Landable=True, Materials=[{"Name": m, "Percent": 1.0} for m in SURFACE[:13]])
    scan(st, eng, 5, PlanetClass="Rocky body", Landable=True, Materials=[{"Name": m, "Percent": 1.0} for m in SURFACE[13:-1]])
    done = {"timestamp": "2026-12-18T10:05:00Z", "event": "FSSAllBodiesFound", "SystemName": "Callout", "SystemAddress": SYS, "Count": 3}
    assert not surface_system(st) and not [a for a in eng.on_event(done, st) if a.key.startswith("surface")]
    scan(st, eng, 6, PlanetClass="Rocky body", Landable=True, Materials=[{"Name": "Zirconium", "Percent": 0.5}])
    assert surface_system(st)
    assert [a.title for a in eng.on_event(done, st) if a.key.startswith("surface")] == ["All 25 surface materials here"]
