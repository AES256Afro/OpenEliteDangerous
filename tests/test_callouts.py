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
