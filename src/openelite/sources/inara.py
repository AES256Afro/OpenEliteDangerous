"""Inara: the commander's own profile, fed from the journal the way EDMC's plugin does it.

Only live events go (never the replay of old files), only Live-galaxy data, and only what the
commander turned on. Friends lists are not sent: other players' names are theirs. Event shapes
follow EDMC's plugins/inara.py (read 2026-12-17); the header carries this app's name and version
and the commander's own API key from https://inara.cz/settings-api/.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import httpx

from openelite import __version__
from openelite.journal.state import CommanderState
from openelite.sources.batch import BatchSender, SendResult

URL = "https://inara.cz/inapi/v1/"
APP_NAME = "OpenEliteDangerous"
USER_AGENT = f"EDCD-{APP_NAME}-{__version__}"

Credentials = Callable[[], tuple[str, str, str]]  # commander name, api key, FID


@dataclass
class InaraEvent:
    name: str
    timestamp: str
    data: Any

    def as_dict(self) -> dict[str, Any]:
        return {"eventName": self.name, "eventTimestamp": self.timestamp, "eventData": self.data}


def _ts(ev: dict[str, Any]) -> str:
    return str(ev.get("timestamp") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


def _live_galaxy(state: CommanderState) -> bool:
    v = (state.session.game_version or "4").split(".")[0]
    try:
        return int(v) >= 4
    except ValueError:
        return True


def ship_loadout(state: CommanderState) -> dict[str, Any] | None:
    ship = state.current_ship
    if not ship or not ship.modules:
        return None
    modules = []
    for m in ship.modules:
        row: dict[str, Any] = {"slotName": m.slot, "itemName": m.item, "itemHealth": m.health, "isOn": m.on, "itemPriority": m.priority}
        if m.ammo_in_clip is not None:
            row["itemAmmoClip"] = m.ammo_in_clip
        if m.ammo_in_hopper is not None:
            row["itemAmmoHopper"] = m.ammo_in_hopper
        if m.value:
            row["itemValue"] = m.value
        if m.engineering and m.engineering.blueprint_name:
            e = m.engineering
            eng: dict[str, Any] = {"blueprintName": e.blueprint_name, "blueprintLevel": e.level, "blueprintQuality": e.quality}
            if e.experimental_effect:
                eng["experimentalEffect"] = e.experimental_effect
            mods = []
            for mod in e.modifiers:
                entry: dict[str, Any] = {"name": mod.get("Label")}
                if "OriginalValue" in mod:
                    entry.update({"value": mod.get("Value"), "originalValue": mod.get("OriginalValue"), "lessIsGood": mod.get("LessIsGood")})
                else:
                    entry["value"] = mod.get("ValueStr")
                mods.append(entry)
            eng["modifiers"] = mods
            row["engineering"] = eng
        modules.append(row)
    return {"shipType": ship.ship_type, "shipGameID": ship.ship_id, "shipLoadout": modules}


def current_ship(state: CommanderState) -> dict[str, Any] | None:
    ship = state.current_ship
    if not ship:
        return None
    row: dict[str, Any] = {"shipType": ship.ship_type, "shipGameID": ship.ship_id, "shipName": ship.name or None, "shipIdent": ship.ident or None, "isCurrentShip": True}
    if ship.max_jump_range:
        row["shipMaxJumpRange"] = ship.max_jump_range
    if ship.cargo_capacity:
        row["shipCargoCapacity"] = ship.cargo_capacity
    if ship.hull_value:
        row["shipHullValue"] = ship.hull_value
    if ship.modules_value:
        row["shipModulesValue"] = ship.modules_value
    if ship.rebuy:
        row["shipRebuyCost"] = ship.rebuy
    return row


def _opponent(ev: dict[str, Any], *keys: str) -> str:
    for k in keys:
        v = ev.get(f"{k}_Localised") or ev.get(k)
        if v:
            return str(v)
    if ev.get("IsThargoid") or ev.get("isThargoid"):
        return "Thargoid"
    return ""


class InaraBuilder:
    """Journal event in, Inara events out. Remembers what was last sent so unchanged inventories stay quiet."""

    def __init__(self) -> None:
        self.started = False
        self.cargo: list[dict[str, Any]] | None = None
        self.materials: list[dict[str, Any]] | None = None
        self.loadout: dict[str, Any] | None = None
        self.stored: list[dict[str, Any]] | None = None
        self.fleet: list[dict[str, Any]] | None = None
        self.suppress_docked = False

    def _startup(self, ev: dict[str, Any], state: CommanderState) -> list[InaraEvent]:
        ts = _ts(ev)
        out = []
        if state.reputation:
            out.append(InaraEvent("setCommanderReputationMajorFaction", ts, [{"majorfactionName": k.lower(), "majorfactionReputation": v / 100.0} for k, v in state.reputation.items()]))
        if state.engineers:
            out.append(InaraEvent("setCommanderRankEngineer", ts, [
                {"engineerName": name, "rankValue": e.rank if e.progress == "Unlocked" else None, "rankStage": e.progress} for name, e in state.engineers.items()
            ]))
        if state.ranks:
            out.append(InaraEvent("setCommanderRankPilot", ts, [
                {"rankName": k.lower(), "rankValue": v, "rankProgress": (state.progress.get(k, 0) or 0) / 100.0} for k, v in state.ranks.items()
            ]))
        ship = current_ship(state)
        if ship:
            out.append(InaraEvent("setCommanderShip", ts, ship))
            lo = ship_loadout(state)
            if lo:
                self.loadout = lo
                out.append(InaraEvent("setCommanderShipLoadout", ts, lo))
        if state.credits:
            out.append(InaraEvent("setCommanderCredits", ts, {"commanderCredits": state.credits, "commanderLoan": state.loan}))
        return out

    def on_event(self, ev: dict[str, Any], state: CommanderState) -> list[InaraEvent]:
        if not _live_galaxy(state):
            return []
        name = str(ev.get("event") or "")
        ts = _ts(ev)
        system = state.location.system
        station = state.location.station
        ship = state.current_ship
        ship_type = ship.ship_type if ship else None
        ship_id = ship.ship_id if ship else None
        out: list[InaraEvent] = []

        if not self.started and state.commander:
            self.started = True
            out.extend(self._startup(ev, state))

        if name == "Progress":
            out.append(InaraEvent("setCommanderRankPilot", ts, [
                {"rankName": k.lower(), "rankValue": state.ranks.get(k, 0), "rankProgress": (v or 0) / 100.0} for k, v in state.progress.items()
            ]))
        elif name == "Promotion":
            for k, v in ev.items():
                if k not in ("event", "timestamp"):
                    out.append(InaraEvent("setCommanderRankPilot", ts, {"rankName": k.lower(), "rankValue": v, "rankProgress": 0}))
        elif name == "EngineerProgress" and ev.get("Engineer"):
            out.append(InaraEvent("setCommanderRankEngineer", ts, {"engineerName": ev["Engineer"], "rankValue": ev.get("Rank"), "rankStage": ev.get("Progress")}))
        elif name == "Powerplay" and ev.get("Power"):
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": ev["Power"], "rankValue": ev.get("Rank", 0), "meritsValue": ev.get("Merits", 0)}))
        elif name == "PowerplayJoin":
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": ev.get("Power"), "rankValue": 1}))
        elif name == "PowerplayLeave":
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": ev.get("Power"), "rankValue": 0}))
        elif name == "PowerplayDefect":
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": ev.get("ToPower"), "rankValue": 1}))
        elif name == "PowerplayMerits" and state.powerplay.power:
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": state.powerplay.power, "rankValue": state.powerplay.rank, "meritsValue": ev.get("TotalMerits", state.powerplay.merits)}))
        elif name == "PowerplayRank":
            out.append(InaraEvent("setCommanderRankPower", ts, {"powerName": ev.get("Power"), "rankValue": ev.get("Rank")}))

        elif name == "Loadout":
            lo = ship_loadout(state)
            if lo and lo != self.loadout:
                self.loadout = lo
                out.append(InaraEvent("setCommanderShipLoadout", ts, lo))
            cur = current_ship(state)
            if cur:
                out.append(InaraEvent("setCommanderShip", ts, cur))
        elif name in ("ShipyardNew",):
            out.append(InaraEvent("addCommanderShip", ts, {"shipType": ev.get("ShipType"), "shipGameID": ev.get("NewShipID")}))
            self.suppress_docked = True
        elif name in ("ShipyardBuy", "ShipyardSell", "SellShipOnRebuy", "ShipyardSwap"):
            if name == "ShipyardSwap":
                self.suppress_docked = True
            if "StoreShipID" in ev:
                out.append(InaraEvent("setCommanderShip", ts, {"shipType": ev.get("StoreOldShip"), "shipGameID": ev["StoreShipID"], "starsystemName": system, "stationName": station}))
            elif "SellShipID" in ev:
                out.append(InaraEvent("delCommanderShip", ts, {"shipType": ev.get("SellOldShip", ev.get("ShipType")), "shipGameID": ev["SellShipID"]}))
        elif name == "SetUserShipName":
            out.append(InaraEvent("setCommanderShip", ts, {"shipType": ev.get("Ship"), "shipGameID": ev.get("ShipID"), "shipName": ev.get("UserShipName"), "shipIdent": ev.get("UserShipId"), "isCurrentShip": True}))
        elif name == "ShipyardTransfer":
            out.append(InaraEvent("setCommanderShipTransfer", ts, {"shipType": ev.get("ShipType"), "shipGameID": ev.get("ShipID"), "starsystemName": system, "stationName": station, "transferTime": ev.get("TransferTime")}))
        elif name == "StoredShips":
            fleet = [
                {"shipType": x.get("ShipType"), "shipGameID": x.get("ShipID"), "shipName": x.get("Name"), "isHot": x.get("Hot", False), "starsystemName": ev.get("StarSystem"), "stationName": ev.get("StationName"), "marketID": ev.get("MarketID")}
                for x in ev.get("ShipsHere") or []
            ] + [
                {"shipType": x.get("ShipType"), "shipGameID": x.get("ShipID"), "shipName": x.get("Name"), "isHot": x.get("Hot", False), "starsystemName": x.get("StarSystem"), "marketID": x.get("ShipMarketID")}
                for x in ev.get("ShipsRemote") or []
            ]
            fleet.sort(key=lambda s: int(s.get("shipGameID") or 0))
            if fleet != self.fleet:
                self.fleet = fleet
                out.extend(InaraEvent("setCommanderShip", ts, s) for s in fleet)
        elif name == "StoredModules":
            modules = []
            for item in sorted(ev.get("Items") or [], key=lambda i: int(i.get("StorageSlot") or 0)):
                row: dict[str, Any] = {"itemName": item.get("Name"), "itemValue": item.get("BuyPrice", 0), "isHot": item.get("Hot", False)}
                if item.get("StarSystem"):
                    row["starsystemName"] = item["StarSystem"]
                if item.get("MarketID"):
                    row["marketID"] = item["MarketID"]
                if item.get("EngineerModifications"):
                    row["engineering"] = {"blueprintName": item["EngineerModifications"]}
                    if "Level" in item:
                        row["engineering"]["blueprintLevel"] = item["Level"]
                    if "Quality" in item:
                        row["engineering"]["blueprintQuality"] = item["Quality"]
                modules.append(row)
            if modules != self.stored:
                self.stored = modules
                out.append(InaraEvent("setCommanderStorageModules", ts, modules))

        elif name == "Docked":
            if self.suppress_docked:
                self.suppress_docked = False
            else:
                data: dict[str, Any] = {"starsystemName": ev.get("StarSystem") or system, "stationName": ev.get("StationName") or station}
                if ev.get("Taxi"):
                    data["isTaxiShuttle"] = True
                else:
                    data.update({"shipType": ship_type, "shipGameID": ship_id})
                if ev.get("MarketID"):
                    data["marketID"] = ev["MarketID"]
                out.append(InaraEvent("addCommanderTravelDock", ts, data))
        elif name == "SupercruiseExit":
            data = {"starsystemName": ev.get("StarSystem") or system}
            if ev.get("BodyType") == "Planet" and ev.get("Body"):
                data["starsystemBodyName"] = ev["Body"]
            out.append(InaraEvent("setCommanderTravelLocation", ts, data))
        elif name == "ApproachSettlement" and system:
            data = {"starsystemName": system, "stationName": ev.get("Name"), "starsystemBodyName": ev.get("BodyName")}
            if "Latitude" in ev and "Longitude" in ev:
                data["starsystemBodyCoords"] = [ev["Latitude"], ev["Longitude"]]
            if ev.get("MarketID"):
                data["marketID"] = ev["MarketID"]
            out.append(InaraEvent("setCommanderTravelLocation", ts, data))
        elif name == "FSDJump":
            data = {"starsystemName": ev.get("StarSystem"), "starsystemCoords": ev.get("StarPos"), "jumpDistance": ev.get("JumpDist")}
            if ev.get("Taxi"):
                data["isTaxiShuttle"] = True
            else:
                data.update({"shipType": ship_type, "shipGameID": ship_id})
            out.append(InaraEvent("addCommanderTravelFSDJump", ts, data))
            out.extend(self._minor_reputation(ev, ts))
        elif name == "CarrierJump":
            data = {"starsystemName": ev.get("StarSystem"), "stationName": ev.get("StationName"), "marketID": ev.get("MarketID"), "shipType": ship_type, "shipGameID": ship_id}
            if ev.get("StarPos"):
                data["starsystemCoords"] = ev["StarPos"]
            out.append(InaraEvent("addCommanderTravelCarrierJump", ts, data))
            out.extend(self._minor_reputation(ev, ts))
        elif name == "Location":
            data = {"starsystemName": ev.get("StarSystem"), "starsystemCoords": ev.get("StarPos")}
            if ev.get("Docked"):
                data["stationName"] = ev.get("StationName")
                data["marketID"] = ev.get("MarketID")
                self.suppress_docked = True
            if ev.get("Docked") and ev.get("BodyType") == "Planet":
                data["starsystemBodyName"] = ev.get("Body")
            if "Latitude" in ev and "Longitude" in ev:
                data["starsystemBodyCoords"] = [ev["Latitude"], ev["Longitude"]]
                data["starsystemBodyName"] = ev.get("Body")
            out.append(InaraEvent("setCommanderTravelLocation", ts, data))
        elif name == "Touchdown" and ev.get("PlayerControlled", True) and ev.get("StarSystem") and ev.get("Body"):
            data = {"starsystemName": ev["StarSystem"], "starsystemBodyName": ev["Body"]}
            if "Latitude" in ev and "Longitude" in ev:
                data["starsystemBodyCoords"] = [ev["Latitude"], ev["Longitude"]]
            if ship_id is not None:
                data.update({"shipGameID": ship_id, "shipType": ship_type})
            data.update({"isTaxiShuttle": False, "isTaxiDropShip": False})
            out.append(InaraEvent("addCommanderTravelLand", ts, data))

        elif name == "Statistics":
            data = {"commanderCredits": state.credits, "commanderLoan": state.loan}
            wealth = (ev.get("Bank_Account") or {}).get("Current_Wealth")
            if wealth is not None:
                data["commanderAssets"] = wealth
            out.append(InaraEvent("setCommanderCredits", ts, data))
            out.append(InaraEvent("setCommanderGameStatistics", ts, state.statistics))

        elif name == "MissionAccepted":
            data = {
                "missionName": ev.get("Name"), "missionGameID": ev.get("MissionID"), "influenceGain": ev.get("Influence"), "reputationGain": ev.get("Reputation"),
                "starsystemNameOrigin": system, "stationNameOrigin": station, "minorfactionNameOrigin": ev.get("Faction"),
            }
            for iprop, prop in (
                ("missionExpiry", "Expiry"), ("starsystemNameTarget", "DestinationSystem"), ("stationNameTarget", "DestinationStation"),
                ("minorfactionNameTarget", "TargetFaction"), ("commodityName", "Commodity"), ("commodityCount", "Count"), ("targetName", "Target"),
                ("targetType", "TargetType"), ("killCount", "KillCount"), ("passengerType", "PassengerType"), ("passengerCount", "PassengerCount"),
                ("passengerIsVIP", "PassengerVIPs"), ("passengerIsWanted", "PassengerWanted"),
            ):
                if prop in ev:
                    data[iprop] = ev[prop]
            out.append(InaraEvent("addCommanderMission", ts, data))
        elif name == "MissionAbandoned":
            out.append(InaraEvent("setCommanderMissionAbandoned", ts, {"missionGameID": ev.get("MissionID")}))
        elif name == "MissionFailed":
            out.append(InaraEvent("setCommanderMissionFailed", ts, {"missionGameID": ev.get("MissionID")}))
        elif name == "MissionCompleted":
            for x in ev.get("PermitsAwarded") or []:
                out.append(InaraEvent("addCommanderPermit", ts, {"starsystemName": x}))
            data = {"missionGameID": ev.get("MissionID")}
            if "Donation" in ev:
                data["donationCredits"] = ev["Donation"]
            if "Reward" in ev:
                data["rewardCredits"] = ev["Reward"]
            if ev.get("PermitsAwarded"):
                data["rewardPermits"] = [{"starsystemName": x} for x in ev["PermitsAwarded"]]
            if ev.get("CommodityReward"):
                data["rewardCommodities"] = [{"itemName": x.get("Name"), "itemCount": x.get("Count")} for x in ev["CommodityReward"]]
            if ev.get("MaterialsReward"):
                data["rewardMaterials"] = [{"itemName": x.get("Name"), "itemCount": x.get("Count")} for x in ev["MaterialsReward"]]
            effects = []
            for faction in ev.get("FactionEffects") or []:
                effect: dict[str, Any] = {"minorfactionName": faction.get("Faction")}
                for inf in faction.get("Influence") or []:
                    gain = str(inf.get("Influence") or "")
                    if len(gain) > len(effect.get("influenceGain", "")):
                        effect["influenceGain"] = gain
                if "Reputation" in faction:
                    effect["reputationGain"] = faction["Reputation"]
                effects.append(effect)
            if effects:
                data["minorfactionEffects"] = effects
            out.append(InaraEvent("setCommanderMissionCompleted", ts, data))

        elif name == "Died":
            data = {"starsystemName": system}
            if ev.get("Killers"):
                data["wingOpponentNames"] = [k.get("Name_Localised") or k.get("Name") for k in ev["Killers"]]
            else:
                who = _opponent(ev, "KillerName", "KillerShip")
                if who:
                    data["opponentName"] = who
            if data.get("opponentName") or data.get("wingOpponentNames"):
                out.append(InaraEvent("addCommanderCombatDeath", ts, data))
        elif name == "Interdicted":
            who = _opponent(ev, "Interdictor", "Faction", "Power")
            if who:
                out.append(InaraEvent("addCommanderCombatInterdicted", ts, {"starsystemName": system, "opponentName": who, "isPlayer": bool(ev.get("IsPlayer")), "isSubmit": bool(ev.get("Submitted"))}))
        elif name == "Interdiction":
            who = _opponent(ev, "Interdicted", "Faction", "Power")
            if who:
                out.append(InaraEvent("addCommanderCombatInterdiction", ts, {"starsystemName": system, "opponentName": who, "isPlayer": bool(ev.get("IsPlayer")), "isSuccess": bool(ev.get("Success"))}))
        elif name == "EscapeInterdiction":
            who = _opponent(ev, "Interdictor", "Faction", "Power")
            if who:
                out.append(InaraEvent("addCommanderCombatInterdictionEscape", ts, {"starsystemName": system, "opponentName": who, "isPlayer": bool(ev.get("IsPlayer"))}))
        elif name == "PVPKill":
            out.append(InaraEvent("addCommanderCombatKill", ts, {"starsystemName": system, "opponentName": ev.get("Victim")}))

        elif name == "CommunityGoal":
            for goal in ev.get("CurrentGoals") or []:
                data = {
                    "communitygoalGameID": goal.get("CGID"), "communitygoalName": goal.get("Title"), "starsystemName": goal.get("SystemName"), "stationName": goal.get("MarketName"),
                    "goalExpiry": goal.get("Expiry"), "isCompleted": goal.get("IsComplete"), "contributorsNum": goal.get("NumContributors"), "contributionsTotal": goal.get("CurrentTotal"),
                }
                if goal.get("TierReached"):
                    data["tierReached"] = int(str(goal["TierReached"]).split()[-1])
                if "TopRankSize" in goal:
                    data["topRankSize"] = goal["TopRankSize"]
                if goal.get("TopTier"):
                    data["tierMax"] = int(str(goal["TopTier"].get("Name", "0")).split()[-1])
                    data["completionBonus"] = goal["TopTier"].get("Bonus")
                out.append(InaraEvent("setCommunityGoal", ts, data))
                progress = {"communitygoalGameID": goal.get("CGID"), "contribution": goal.get("PlayerContribution"), "percentileBand": goal.get("PlayerPercentileBand")}
                if "Bonus" in goal:
                    progress["percentileBandReward"] = goal["Bonus"]
                if "PlayerInTopRank" in goal:
                    progress["isTopRank"] = goal["PlayerInTopRank"]
                out.append(InaraEvent("setCommanderCommunityGoalProgress", ts, progress))

        elif name == "ShipLocker" and all(k in ev for k in ("Items", "Components", "Consumables", "Data")):
            kinds = ("Items", "Components", "Data", "Consumables")
            out.append(InaraEvent("resetCommanderInventory", ts, [{"itemType": t} for t in kinds]))
            out.append(InaraEvent("setCommanderInventory", ts, [{"itemName": x.get("Name"), "itemCount": x.get("Count"), "itemType": t} for t in kinds for x in ev.get(t) or []]))
        elif name in ("SuitLoadout", "SwitchSuitLoadout", "CreateSuitLoadout"):
            out.append(InaraEvent("setCommanderSuitLoadout", ts, {
                "loadoutGameID": ev.get("LoadoutID"), "loadoutName": ev.get("LoadoutName"), "suitGameID": ev.get("SuitID"), "suitType": ev.get("SuitName"), "suitMods": ev.get("SuitMods") or [],
                "suitLoadout": [
                    {"slotName": x.get("SlotName"), "itemName": x.get("ModuleName"), "itemClass": x.get("Class"), "itemGameID": x.get("SuitModuleID"), "engineering": [{"blueprintName": m} for m in x.get("WeaponMods") or []]}
                    for x in ev.get("Modules") or []
                ],
            }))
        elif name == "DeleteSuitLoadout":
            out.append(InaraEvent("delCommanderSuitLoadout", ts, {"loadoutGameID": ev.get("LoadoutID")}))
        elif name == "RenameSuitLoadout":
            out.append(InaraEvent("updateCommanderSuitLoadout", ts, {"loadoutGameID": ev.get("LoadoutID"), "loadoutName": ev.get("LoadoutName"), "suitType": ev.get("SuitName"), "suitGameID": ev.get("SuitID")}))
        elif name == "LoadoutEquipModule":
            out.append(InaraEvent("updateCommanderSuitLoadout", ts, {
                "loadoutGameID": ev.get("LoadoutID"), "loadoutName": ev.get("LoadoutName"), "suitType": ev.get("SuitName"), "suitGameID": ev.get("SuitID"),
                "suitLoadout": [{"slotName": ev.get("SlotName"), "itemName": ev.get("ModuleName"), "itemGameID": ev.get("SuitModuleID"), "itemClass": ev.get("Class"), "engineering": [{"blueprintName": m} for m in ev.get("WeaponMods") or []]}],
            }))

        # Inventories: send only when they changed.
        cargo = [{"itemName": k, "itemCount": v} for k, v in sorted(state.cargo.items())]
        if cargo != self.cargo:
            self.cargo = cargo
            out.append(InaraEvent("setCommanderInventoryCargo", ts, cargo))
        materials = [
            {"itemName": k, "itemCount": v}
            for store in (state.materials.raw, state.materials.manufactured, state.materials.encoded)
            for k, v in sorted(store.items())
        ]
        if materials != self.materials:
            self.materials = materials
            out.append(InaraEvent("setCommanderInventoryMaterials", ts, materials))
        return out

    @staticmethod
    def _minor_reputation(ev: dict[str, Any], ts: str) -> list[InaraEvent]:
        factions = [f for f in ev.get("Factions") or [] if f.get("Name") and f.get("MyReputation") is not None]
        if not factions:
            return []
        return [InaraEvent("setCommanderReputationMinorFaction", ts, [{"minorfactionName": f["Name"], "minorfactionReputation": float(f["MyReputation"]) / 100.0} for f in factions])]


class InaraSender(BatchSender):
    name = "inara"
    interval = 35.0
    max_batch = 100

    def __init__(self, credentials: Credentials, enabled: Callable[[], bool] = lambda: True, transport: httpx.BaseTransport | None = None, developing: bool = True):
        super().__init__(enabled)
        self.credentials = credentials
        self.developing = developing
        self._client = httpx.Client(timeout=httpx.Timeout(30.0), headers={"User-Agent": USER_AGENT}, transport=transport)
        self.profile: dict[str, Any] = {}

    def _label(self, batch: list[InaraEvent]) -> str:
        names = sorted({e.name for e in batch})
        return ", ".join(names[:4]) + (f" and {len(names) - 4} more" if len(names) > 4 else "")

    def _header(self, cmdr: str, key: str, fid: str) -> dict[str, Any]:
        return {"appName": APP_NAME, "appVersion": __version__, "isBeingDeveloped": self.developing, "APIkey": key, "commanderName": cmdr, "commanderFrontierID": fid}

    def _send(self, batch: list[InaraEvent]) -> SendResult:
        cmdr, key, fid = self.credentials()
        if not cmdr or not key:
            return SendResult(ok=False, block="Inara needs your commander name and API key in Settings.", retry=True)
        payload = {"header": self._header(cmdr, key, fid), "events": [e.as_dict() for e in batch]}
        r = self._client.post(URL, json=payload)
        if r.status_code == 429 or r.status_code >= 500:
            return SendResult(ok=False, error=f"Inara answered {r.status_code}; trying again later.", retry=True)
        r.raise_for_status()
        reply = r.json()
        header = reply.get("header") or {}
        status = int(header.get("eventStatus") or 0)
        text = str(header.get("eventStatusText") or "")
        if status // 100 != 2:
            low = text.lower()
            block = ""
            if "invalid api key" in low or "revoked" in low or status == 401:
                block = f"Inara: {text or 'the API key was refused'}. Check the key in Settings."
            return SendResult(ok=False, error=f"Inara {status}: {text}", retry=False, block=block)
        accepted = rejected = 0
        notes = []
        for e, re_ in zip(batch, reply.get("events") or [], strict=False):
            st = int((re_ or {}).get("eventStatus") or 0)
            if st // 100 == 2:
                accepted += 1
                if st != 200 and (re_ or {}).get("eventStatusText"):
                    notes.append(f"{e.name}: {re_['eventStatusText']}")
            else:
                rejected += 1
                notes.append(f"{e.name}: {st} {(re_ or {}).get('eventStatusText', '')}".strip())
        return SendResult(ok=True, accepted=accepted, rejected=rejected, error=text if status != 200 else "", notes=notes)

    def test(self, cmdr: str, key: str, fid: str) -> dict[str, Any]:
        """getCommanderProfile: proves the key and returns the profile link."""
        if not cmdr or not key:
            return {"ok": False, "error": "Enter the commander name and the API key first."}
        payload = {"header": self._header(cmdr, key, fid), "events": [{"eventName": "getCommanderProfile", "eventTimestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "eventData": {"searchName": cmdr}}]}
        try:
            r = self._client.post(URL, json=payload)
            r.raise_for_status()
            reply = r.json()
        except (httpx.HTTPError, ValueError) as e:
            return {"ok": False, "error": f"Could not reach Inara: {e}"}
        header = reply.get("header") or {}
        if int(header.get("eventStatus") or 0) // 100 != 2:
            return {"ok": False, "error": f"Inara {header.get('eventStatus')}: {header.get('eventStatusText', '')}"}
        ev = ((reply.get("events") or [{}])[0]) or {}
        if int(ev.get("eventStatus") or 0) // 100 != 2:
            return {"ok": False, "error": f"Inara: {ev.get('eventStatusText') or 'no profile for that name'}"}
        data = ev.get("eventData") or {}
        self.profile = {"name": data.get("userName") or data.get("commanderName") or cmdr, "url": data.get("inaraURL", ""), "ranks": data.get("commanderRanksPilot") or [], "squadron": (data.get("commanderSquadron") or {}).get("squadronName", ""), "role": data.get("preferredGameRole", "")}
        self.unblock()
        return {"ok": True, **self.profile}
