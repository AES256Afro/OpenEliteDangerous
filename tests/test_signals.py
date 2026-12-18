"""NPC intent from comms, Thargoid war on arrival, the signal monitor."""

from __future__ import annotations

import json

from openelite.advisor.alerts import AlertEngine, npc_intent
from openelite.advisor.system_story import from_journal, story
from openelite.journal.state import signal_kind
from tests.test_state import make_state


def _npc(msg: str, text: str = "Words.") -> dict:
    return {"event": "ReceiveText", "From": "$npc_name_decorate:#name=Ana;", "Message": msg, "Message_Localised": text, "Channel": "npc"}


def test_npc_intent_table():
    assert npc_intent("$Pirate_OnStartScanCargo07;") == ("Pirate", "scan", "Pirate_OnStartScanCargo")
    assert npc_intent("$Pirate_StartInterdiction03;")[1] == "interdiction"
    assert npc_intent("$Pirate_OnDeclarePiracyAttack01;")[1] == "attack"
    assert npc_intent("$Pirate_ThreatenSpecific02;")[1] == "attack"
    assert npc_intent("$Pirate_ThreatTooHigh01;")[1] == "leaving"
    assert npc_intent("$Pirate_OnNoCargoFound05;")[1] == "leaving"
    assert npc_intent("$Police_ArriveInvestigate02;")[1] == "arrival"
    assert npc_intent("$Commuter_AuthorityScan04;") == ("Commuter", "", "Commuter_AuthorityScan")
    assert npc_intent("plain words") is None


def test_npc_comms_raise_the_right_alerts():
    st = make_state()
    eng = AlertEngine()
    out = eng.on_event(_npc("$Pirate_OnStartScanCargo07;", "Let's see what you have."), st)
    assert [(a.key, a.severity, a.title) for a in out] == [("pirate:scan", "warn", "Pirate scanning your cargo")]
    st.cargo_stolen = {"gold": 2}
    out = AlertEngine().on_event(_npc("$Pirate_OnStartScanCargo07;"), st)
    assert out[0].severity == "danger" and out[0].detail.endswith("You carry stolen goods.")
    out = AlertEngine().on_event(_npc("$Police_StartScanCargo02;"), st)
    assert [(a.key, a.severity) for a in out] == [("security:scan", "warn")] and "fine" in out[0].detail
    st.cargo_stolen = {}
    assert [a.key for a in eng.on_event(_npc("$Pirate_OnDeclarePiracyAttack01;"), st)] == ["pirate:attack"]
    assert [a.severity for a in eng.on_event(_npc("$Pirate_NotEnoughCargo01;"), st)] == ["info"]
    assert [(a.key, a.title) for a in eng.on_event(_npc("$Hitman_OnAttack01;"), st)] == [("hunter:Hitman", "Hitman coming for you")]
    assert eng.on_event(_npc("$Commuter_AuthorityScan04;"), st) == []  # chatter: counted, not raised
    assert eng.npc_keys["Commuter_AuthorityScan"] == 1 and eng.npc_keys_new


def test_runtime_keeps_npc_key_counts(tmp_path):
    from openelite.app.runtime import Runtime
    from openelite.config import Store

    (tmp_path / "home").mkdir()
    rt = Runtime(Store(tmp_path / "home"))
    (tmp_path / "home" / "npc_keys.json").write_text(json.dumps({"Old_Key": 3}), encoding="utf-8")
    rt.alerts.on_event(_npc("$Pirate_Arrival01;"), make_state())
    rt._save_npc_keys()
    saved = json.loads((tmp_path / "home" / "npc_keys.json").read_text(encoding="utf-8"))
    assert saved == {"Old_Key": 3, "Pirate_Arrival": 1} and not rt.alerts.npc_keys_new


def test_thargoid_state_on_arrival():
    st = make_state()
    jump = {"event": "FSDJump", "StarSystem": "Hot Spot", "SystemAddress": 77,
            "ThargoidWar": {"CurrentState": "Thargoid_Controlled", "WarProgress": 0.25, "RemainingPorts": 2, "EstimatedRemainingTime": "4 Days"}}
    out = [a for a in AlertEngine().on_event(jump, st) if a.key.startswith("thargoid")]
    assert [(a.severity, a.title) for a in out] == [("danger", "Thargoid controlled: Hot Spot")]
    assert out[0].detail.startswith("War progress 25%, 2 ports left to free, 4 Days left.")
    jump["ThargoidWar"] = {"CurrentState": "Thargoid_Recovery"}
    assert [a.severity for a in AlertEngine().on_event(jump, st) if a.key.startswith("thargoid")] == ["info"]
    jump["ThargoidWar"] = {"CurrentState": ""}
    assert not [a for a in AlertEngine().on_event(jump, st) if a.key.startswith("thargoid")]


def test_signals_are_kept_per_system_and_shown():
    st = make_state()
    addr = st.location.system_address or 1
    st.bodies_system_address = addr

    def sig(**kw):
        return {"timestamp": "2026-12-18T12:00:00Z", "event": "FSSSignalDiscovered", "SystemAddress": addr, **kw}

    nhss = sig(SignalName="$USS_NonHumanSignalSource;", SignalName_Localised="Non-Human signal source", SignalType="USS",
               USSType="$USS_Type_NonHuman;", USSType_Localised="Non-Human signal source", ThreatLevel=4, TimeRemaining=600)
    cz = sig(SignalName="$Warzone_PointRace_High;", SignalName_Localised="Conflict Zone [High Intensity]", SignalType="Combat")
    station = sig(SignalName="Test Port", SignalType="StationCoriolis", IsStation=True)
    hge = sig(SignalName="$USS_HighGradeEmissions;", SignalName_Localised="High grade emissions", USSType="$USS_Type_VeryValuableSalvage;",
              SpawningFaction="Testa Patrol", SpawningState_Localised="Boom", ThreatLevel=0, TimeRemaining=1200)
    assert [signal_kind(e) for e in (nhss, cz, station, hge)] == ["non-human", "conflict zone", "station", "high grade emissions"]
    assert signal_kind(sig(SignalName="$Warzone_TG_High;")) == "ax conflict zone"
    eng = AlertEngine()
    raised = []
    for e in (nhss, cz, station, hge, nhss):
        st.apply(e)
        raised += [":".join(a.key.split(":")[:2]) for a in eng.on_event(e, st)]
    assert raised == ["signal:nhss", "signal:cz", "hge"]
    assert [s["kind"] for s in st.system_signals] == ["non-human", "conflict zone", "station", "high grade emissions"]  # the repeat is dropped
    assert st.system_signals[0]["expires"] == "2026-12-18T12:10:00Z" and st.system_signals[3]["faction"] == "Testa Patrol"
    shown = story(from_journal(st), st)["signals"]
    assert [s["kind"] for s in shown] == ["non-human", "conflict zone", "high grade emissions"]
    st.apply({"timestamp": "2026-12-18T13:00:00Z", "event": "FSDJump", "StarSystem": "Next", "SystemAddress": addr + 1, "StarPos": [1, 2, 3]})
    assert st.system_signals == []
