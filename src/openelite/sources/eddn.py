"""EDDN sender: turns journal events and the station files into the messages the EDDN schemas
allow, and uploads them in the background.

Rules followed (docs/Developers.md and schemas/*-README.md in EDCD/EDDN, live branch):
- only live, in-order data from the tail of the journal, never the replay;
- every `_Localised` key and every commander-specific field is removed;
- system name, address and coordinates are added only after a cross-check against the last
  Location, FSDJump or CarrierJump, and the message is dropped on a mismatch;
- `horizons` and `odyssey` are sent only when LoadGame said so;
- failures wait at least a minute before a retry; 400, 413 and 426 are never retried;
- alpha and beta journals go to the `/test` schemas.

The builder is pure (no network, no clock) so the tests can check every message against the
vendored schema files. The sender owns the queue and the HTTP client.
"""

from __future__ import annotations

import gzip
import json
import logging
import re
import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx

from openelite import __version__

log = logging.getLogger(__name__)

GATEWAY = "https://eddn.edcd.io:4430/upload/"
SCHEMA_BASE = "https://eddn.edcd.io/schemas/"
SOFTWARE_NAME = "OpenEliteDangerous"

STATION_SCHEMAS = ("commodity/3", "outfitting/2", "shipyard/2")

# Keys the journal schema disallows because they describe the commander, not the galaxy. Taxi,
# Multicrew, OnFoot and InSRV are not listed by EDDN but are about the player too.
PERSONAL_KEYS = (
    "ActiveFine", "CockpitBreach", "BoostUsed", "FuelLevel", "FuelUsed", "JumpDist",
    "Latitude", "Longitude", "Wanted", "Taxi", "Multicrew", "OnFoot", "InSRV",
)
FACTION_PERSONAL_KEYS = ("HappiestSystem", "HomeSystem", "MyReputation", "SquadronFaction")

GENERIC_EVENTS = ("Location", "FSDJump", "CarrierJump", "Docked", "Scan", "SAASignalsFound")

# Allowed keys of the schemas that forbid additional properties. Whitelisting beats blacklisting
# here: a key Frontier adds in a patch would otherwise turn into a 400 for every message.
ALLOWED: dict[str, tuple[str, ...]] = {
    "codexentry/1": (
        "timestamp", "event", "System", "StarPos", "SystemAddress", "Name", "Region", "EntryID",
        "Category", "SubCategory", "Latitude", "Longitude", "NearestDestination", "VoucherAmount",
        "Traits", "BodyID", "BodyName",
    ),
    "fssdiscoveryscan/1": ("timestamp", "event", "SystemName", "StarPos", "SystemAddress", "BodyCount", "NonBodyCount"),
    "fssbodysignals/1": ("timestamp", "event", "StarSystem", "StarPos", "SystemAddress", "BodyID", "BodyName", "Signals"),
    "fssallbodiesfound/1": ("timestamp", "event", "SystemName", "StarPos", "SystemAddress", "Count"),
    "navbeaconscan/1": ("timestamp", "event", "StarSystem", "StarPos", "SystemAddress", "NumBodies"),
    "scanbarycentre/1": (
        "timestamp", "event", "StarSystem", "StarPos", "SystemAddress", "BodyID", "SemiMajorAxis",
        "Eccentricity", "OrbitalInclination", "Periapsis", "OrbitalPeriod", "AscendingNode", "MeanAnomaly",
    ),
    "approachsettlement/1": (
        "timestamp", "event", "StarSystem", "StarPos", "StationGovernment", "StationAllegiance",
        "StationEconomies", "StationFaction", "StationServices", "StationEconomy", "SystemAddress",
        "Name", "MarketID", "BodyID", "BodyName", "Latitude", "Longitude",
    ),
    "dockinggranted/1": ("timestamp", "event", "MarketID", "StationName", "StationType", "LandingPad"),
    "dockingdenied/1": ("timestamp", "event", "MarketID", "StationName", "StationType", "Reason"),
}
SIGNAL_KEYS = (
    "timestamp", "SignalName", "SignalType", "IsStation", "USSType", "SpawningState",
    "SpawningFaction", "SpawningPower", "OpposingPower", "ThreatLevel",
)
ROUTE_KEYS = ("StarSystem", "SystemAddress", "StarPos", "StarClass")

# "armour_" without the leading underscore so capitalize() lands on the A, as EDMC does.
MODULE_RE = re.compile(r"^hpt_|^int_|armour_", re.I)
COMMODITY_RE = re.compile(r"^\$(.+)_name;$", re.I)


def strip_localised(obj: Any) -> Any:
    """Copy without any key ending in _Localised, at every depth."""
    if isinstance(obj, dict):
        return {k: strip_localised(v) for k, v in obj.items() if not k.endswith("_Localised")}
    if isinstance(obj, list):
        return [strip_localised(x) for x in obj]
    return obj


def canonical_commodity(name: str) -> str:
    m = COMMODITY_RE.match(name or "")
    return (m.group(1) if m else name or "").lower()


def canonical_module(name: str) -> str:
    return MODULE_RE.sub(lambda m: m.group(0).capitalize(), name)


@dataclass
class Message:
    schema: str  # "commodity/3", "journal/1", ...
    body: dict[str, Any]
    header: dict[str, Any]
    label: str  # one line for the "what was sent" list
    test: bool = False
    attempts: int = 0
    not_before: float = 0.0

    @property
    def schema_ref(self) -> str:
        return f"{SCHEMA_BASE}{self.schema}{'/test' if self.test else ''}"

    def envelope(self) -> dict[str, Any]:
        return {"$schemaRef": self.schema_ref, "header": dict(self.header), "message": self.body}

    @property
    def station_data(self) -> bool:
        return self.schema in STATION_SCHEMAS


class EddnBuilder:
    """Tracks what EDDN needs to know about the session and builds messages from events."""

    def __init__(self) -> None:
        self.beta = False
        self.gameversion = ""
        self.gamebuild = ""
        self.horizons: bool | None = None
        self.odyssey: bool | None = None
        self.commander = ""
        self.system = ""
        self.system_address: int | None = None
        self.star_pos: list[float] | None = None
        self.body_name: str | None = None
        self.body_id: int | None = None
        self.body_type: str | None = None
        self.status_body_name: str | None = None
        self.crew = False  # aboard someone else's ship: their station data, not ours
        self.market_id: int | None = None
        self._last_commodities: list[dict[str, Any]] | None = None
        self._last_outfitting: tuple[bool, list[str]] | None = None
        self._last_shipyard: tuple[bool, list[str]] | None = None
        self.fss_signals: list[dict[str, Any]] = []
        self.dropped: list[str] = []  # reasons, newest last, for the status page

    # ------------------------------------------------------------------ session facts
    def seed(self, state: Any) -> None:
        """Start from the replayed state, for when the game was already running."""
        loc = state.location
        if loc.system and loc.system_address and loc.star_pos:
            self.system = loc.system
            self.system_address = int(loc.system_address)
            self.star_pos = [float(x) for x in loc.star_pos]
        self.commander = state.commander or ""
        s = state.session
        self.gameversion = s.game_version or ""
        self.gamebuild = s.build or ""
        if s.game_version:
            self.horizons = bool(s.horizons)
            # Only a 4.0 client writes an Odyssey key into LoadGame; the 3.8 client does not.
            self.odyssey = bool(s.odyssey) if s.game_version.startswith("4") else None

    def header(self) -> dict[str, Any]:
        return {
            "uploaderID": self.commander or "unknown",
            "softwareName": SOFTWARE_NAME,
            "softwareVersion": __version__,
            "gameversion": self.gameversion,
            "gamebuild": self.gamebuild,
        }

    def on_status(self, status: dict[str, Any]) -> None:
        name = status.get("BodyName")
        self.status_body_name = name if isinstance(name, str) and name else None

    # ------------------------------------------------------------------ events
    def on_event(self, ev: dict[str, Any], journal_dir: Path | None = None) -> list[Message]:
        name = ev.get("event")
        if not isinstance(name, str):
            return []
        out: list[Message] = []
        if name != "FSSSignalDiscovered" and self.fss_signals:
            out.extend(self._flush_signals(ev))
        self._track(name, ev)
        if self.crew:
            return out
        build = getattr(self, f"_b_{name}", None)
        if name in GENERIC_EVENTS:
            msg = self._generic(name, ev)
            if msg:
                out.append(msg)
        elif build is not None:
            msg = build(ev, journal_dir)
            if msg:
                out.append(msg)
        return out

    def _track(self, name: str, ev: dict[str, Any]) -> None:
        if name == "Fileheader":
            self.gameversion = str(ev.get("gameversion", ""))
            self.gamebuild = str(ev.get("build", ""))
            self.horizons = self.odyssey = None
            low = self.gameversion.lower()
            if "alpha" in low or "beta" in low:
                self.beta = True
        elif name == "LoadGame":
            self.commander = str(ev.get("Commander") or self.commander)
            self.horizons = bool(ev["Horizons"]) if "Horizons" in ev else None
            self.odyssey = bool(ev["Odyssey"]) if "Odyssey" in ev else None
            if ev.get("gameversion") and not self.gameversion:
                self.gameversion = str(ev["gameversion"])
                self.gamebuild = str(ev.get("build", ""))
        elif name in ("Location", "FSDJump", "CarrierJump"):
            if ev.get("SystemAddress") and ev.get("StarSystem") and ev.get("StarPos"):
                self.system = str(ev["StarSystem"])
                self.system_address = int(ev["SystemAddress"])
                self.star_pos = [float(x) for x in ev["StarPos"]]
            if name == "FSDJump":
                self.body_name = self.body_id = self.body_type = None
            elif ev.get("Body"):
                self.body_name = str(ev["Body"])
                self.body_id = int(ev["BodyID"]) if ev.get("BodyID") is not None else None
                self.body_type = str(ev.get("BodyType") or "")
        elif name in ("ApproachBody", "SupercruiseExit"):
            if ev.get("Body"):
                self.body_name = str(ev["Body"])
                self.body_id = int(ev["BodyID"]) if ev.get("BodyID") is not None else None
                self.body_type = str(ev.get("BodyType") or "Planet")
        elif name == "LeaveBody":
            self.body_name = self.body_id = self.body_type = None
        elif name == "Music" and ev.get("MusicTrack") == "MainMenu":
            self.status_body_name = None
        elif name == "JoinACrew":
            self.crew = not bool(ev.get("Captain") == self.commander)
        elif name == "QuitACrew":
            self.crew = False
        elif name in ("Market", "Outfitting", "Shipyard"):
            mid = ev.get("MarketID")
            if mid is not None and mid != self.market_id:
                self.market_id = int(mid)
                self._last_commodities = self._last_outfitting = self._last_shipyard = None

    # ------------------------------------------------------------------ helpers
    def _drop(self, why: str) -> None:
        self.dropped.append(why)
        del self.dropped[:-20]
        log.debug("eddn drop: %s", why)

    def _flags(self, body: dict[str, Any]) -> dict[str, Any]:
        if self.horizons is not None:
            body["horizons"] = self.horizons
        if self.odyssey is not None:
            body["odyssey"] = self.odyssey
        return body

    def _msg(self, schema: str, body: dict[str, Any], label: str) -> Message:
        return Message(schema=schema, body=body, header=self.header(), label=label, test=self.beta)

    def _here(self, ev: dict[str, Any]) -> tuple[str, int, list[float]] | None:
        """System facts to add to an event, only if its SystemAddress matches where we are."""
        addr = ev.get("SystemAddress")
        if addr is None or self.system_address is None or int(addr) != self.system_address:
            self._drop(f"{ev.get('event')}: SystemAddress does not match the last jump, skipped")
            return None
        if not self.system or not self.star_pos:
            self._drop(f"{ev.get('event')}: current system unknown (started after the game?), skipped")
            return None
        return self.system, self.system_address, list(self.star_pos)

    def _pick(self, schema: str, ev: dict[str, Any]) -> dict[str, Any]:
        src = strip_localised(ev)
        return {k: src[k] for k in ALLOWED[schema] if k in src}

    # ------------------------------------------------------------------ journal/1
    def _generic(self, name: str, ev: dict[str, Any]) -> Message | None:
        entry = strip_localised(ev)
        for k in PERSONAL_KEYS:
            entry.pop(k, None)
        if isinstance(entry.get("Factions"), list):
            entry["Factions"] = [
                {k: v for k, v in f.items() if k not in FACTION_PERSONAL_KEYS} for f in entry["Factions"] if isinstance(f, dict)
            ]
        if name == "Docked" and self.body_type == "Planet" and self.body_name:
            entry["Body"] = self.body_name
            entry["BodyType"] = "Planet"
        if "SystemAddress" not in entry:
            self._drop(f"{name}: no SystemAddress, skipped")
            return None
        if "StarSystem" not in entry or "StarPos" not in entry:
            here = self._here(entry)
            if here is None:
                return None
            entry.setdefault("StarSystem", here[0])
            entry.setdefault("StarPos", here[2])
        label = {
            "Scan": f"Scan of {entry.get('BodyName', '?')}",
            "SAASignalsFound": f"Surface signals on {entry.get('BodyName', '?')}",
            "Docked": f"Docked at {entry.get('StationName', '?')}, {entry.get('StarSystem', '?')}",
        }.get(name, f"{name}: {entry.get('StarSystem', '?')}")
        return self._msg("journal/1", self._flags(entry), label)

    # ------------------------------------------------------------------ event schemas
    def _augmented(self, schema: str, ev: dict[str, Any], name_key: str | None, want_pos: bool = True) -> dict[str, Any] | None:
        here = self._here(ev)
        if here is None:
            return None
        body = self._pick(schema, ev)
        if name_key and name_key not in body:
            body[name_key] = here[0]
        body.setdefault("SystemAddress", here[1])
        if want_pos:
            body.setdefault("StarPos", here[2])
        return self._flags(body)

    def _b_CodexEntry(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("codexentry/1", ev, "System")
        if body is None:
            return None
        for k in ("System", "Name", "Region", "Category", "SubCategory"):
            if k in body and not body[k]:
                self._drop("CodexEntry with an empty field, skipped")
                return None
        if any(not t for t in body.get("Traits") or []):
            self._drop("CodexEntry with an empty trait, skipped")
            return None
        if self.status_body_name:
            body.setdefault("BodyName", self.status_body_name)
            if "BodyID" not in body and self.status_body_name == self.body_name and isinstance(self.body_id, int):
                body["BodyID"] = self.body_id
        return self._msg("codexentry/1", body, f"Codex: {ev.get('Name_Localised') or ev.get('Name', '?')}")

    def _b_FSSDiscoveryScan(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("fssdiscoveryscan/1", ev, "SystemName")
        return self._msg("fssdiscoveryscan/1", body, f"Discovery scan: {body['SystemName']}") if body else None

    def _b_FSSAllBodiesFound(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("fssallbodiesfound/1", ev, "SystemName")
        return self._msg("fssallbodiesfound/1", body, f"All bodies found: {body['SystemName']}") if body else None

    def _b_FSSBodySignals(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("fssbodysignals/1", ev, "StarSystem")
        if body is None or not body.get("Signals"):
            return None
        body["Signals"] = [{"Type": s.get("Type"), "Count": s.get("Count")} for s in body["Signals"] if isinstance(s, dict)]
        return self._msg("fssbodysignals/1", body, f"Body signals: {body.get('BodyName', '?')}")

    def _b_NavBeaconScan(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("navbeaconscan/1", ev, "StarSystem")
        return self._msg("navbeaconscan/1", body, f"Nav beacon: {body['StarSystem']}") if body else None

    def _b_ScanBaryCentre(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._augmented("scanbarycentre/1", ev, "StarSystem")
        return self._msg("scanbarycentre/1", body, f"Barycentre in {body['StarSystem']}") if body else None

    def _b_ApproachSettlement(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        if any(k not in ev for k in ("Latitude", "Longitude", "BodyID", "BodyName")):
            self._drop("ApproachSettlement without coordinates, skipped")
            return None
        body = self._augmented("approachsettlement/1", ev, "StarSystem")
        if body is None:
            return None
        if isinstance(body.get("StationEconomies"), list):
            body["StationEconomies"] = [
                {"Name": e.get("Name"), "Proportion": e.get("Proportion")} for e in body["StationEconomies"] if isinstance(e, dict)
            ]
        return self._msg("approachsettlement/1", body, f"Settlement: {ev.get('Name_Localised') or ev.get('Name', '?')}")

    def _b_DockingGranted(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._pick("dockinggranted/1", ev)
        if "MarketID" not in body or "StationName" not in body:
            return None
        return self._msg("dockinggranted/1", self._flags(body), f"Docking granted: {body['StationName']}")

    def _b_DockingDenied(self, ev: dict[str, Any], _dir: Path | None) -> Message | None:
        body = self._pick("dockingdenied/1", ev)
        if any(k not in body for k in ("MarketID", "StationName", "Reason")):
            return None
        return self._msg("dockingdenied/1", self._flags(body), f"Docking denied: {body['StationName']}")

    def _b_FSSSignalDiscovered(self, ev: dict[str, Any], _dir: Path | None) -> None:
        self.fss_signals.append(dict(ev))
        return None

    def _flush_signals(self, next_ev: dict[str, Any]) -> list[Message]:
        """Signals are batched; the first event that is not one of them sends the batch.

        In Odyssey the signals of a new system can be written before its FSDJump, so when the
        closing event is a jump its own system facts are the cross-check."""
        signals, self.fss_signals = self.fss_signals, []
        if next_ev.get("event") in ("Location", "FSDJump", "CarrierJump") and next_ev.get("StarPos"):
            addr, system, pos = int(next_ev["SystemAddress"]), str(next_ev["StarSystem"]), list(next_ev["StarPos"])
        elif self.system_address is not None and self.system and self.star_pos:
            addr, system, pos = self.system_address, self.system, list(self.star_pos)
        else:
            self._drop("FSSSignalDiscovered: current system unknown, batch skipped")
            return []
        if int(signals[0].get("SystemAddress") or 0) != addr:
            self._drop("FSSSignalDiscovered: batch is for another system, skipped")
            return []
        kept = []
        for s in signals:
            if int(s.get("SystemAddress") or 0) != addr or s.get("USSType") == "$USS_Type_MissionTarget;":
                continue
            src = strip_localised(s)
            kept.append({k: src[k] for k in SIGNAL_KEYS if k in src})
        if not kept:
            return []
        body = self._flags({
            "event": "FSSSignalDiscovered",
            "timestamp": signals[0]["timestamp"],
            "SystemAddress": addr,
            "StarSystem": system,
            "StarPos": pos,
            "signals": kept,
        })
        return [self._msg("fsssignaldiscovered/1", body, f"{len(kept)} signals in {system}")]

    # ------------------------------------------------------------------ file-backed schemas
    @staticmethod
    def _read(journal_dir: Path | None, name: str, ev: dict[str, Any]) -> dict[str, Any] | None:
        if journal_dir is None:
            return None
        path = journal_dir / name
        for _ in range(3):
            try:
                obj = json.loads(path.read_text(encoding="utf-8"))
            except FileNotFoundError:
                return None
            except (OSError, ValueError):
                time.sleep(0.05)
                continue
            if isinstance(obj, dict) and obj.get("MarketID", ev.get("MarketID")) == ev.get("MarketID"):
                return obj
            return None
        return None

    def _b_NavRoute(self, ev: dict[str, Any], journal_dir: Path | None) -> Message | None:
        obj = self._read(journal_dir, "NavRoute.json", ev)
        route = (obj or {}).get("Route")
        if not isinstance(route, list) or not route:
            return None
        items = []
        for r in route:
            if not isinstance(r, dict) or any(k not in r for k in ROUTE_KEYS):
                return None
            items.append({k: r[k] for k in ROUTE_KEYS})
        body = self._flags({"timestamp": obj.get("timestamp") or ev.get("timestamp"), "event": "NavRoute", "Route": items})
        return self._msg("navroute/1", body, f"Route of {len(items)} jumps to {items[-1]['StarSystem']}")

    def _station(self, obj: dict[str, Any]) -> dict[str, Any] | None:
        if not all(obj.get(k) for k in ("StarSystem", "StationName", "MarketID", "timestamp")):
            return None
        return {
            "timestamp": obj["timestamp"],
            "systemName": obj["StarSystem"],
            "stationName": obj["StationName"],
            "marketId": int(obj["MarketID"]),
        }

    def _b_Market(self, ev: dict[str, Any], journal_dir: Path | None) -> Message | None:
        obj = self._read(journal_dir, "Market.json", ev)
        if not obj:
            return None
        base = self._station(obj)
        if base is None:
            return None
        items = []
        for c in obj.get("Items") or []:
            if not isinstance(c, dict) or "nonmarketable" in str(c.get("Category", "")).lower():
                continue
            try:
                items.append({
                    "name": canonical_commodity(c["Name"]),
                    "meanPrice": c["MeanPrice"],
                    "buyPrice": c["BuyPrice"],
                    "stock": c["Stock"],
                    "stockBracket": c["StockBracket"],
                    "sellPrice": c["SellPrice"],
                    "demand": c["Demand"],
                    "demandBracket": c["DemandBracket"],
                })
            except KeyError:
                continue
        items.sort(key=lambda c: c["name"])
        # An empty list is still news for a fleet carrier that just cleared its orders.
        if items == self._last_commodities:
            return None
        self._last_commodities = items
        body = {**base, "commodities": items}
        if obj.get("StationType"):
            body["stationType"] = obj["StationType"]
        if obj.get("CarrierDockingAccess"):
            body["carrierDockingAccess"] = obj["CarrierDockingAccess"]
        return self._msg("commodity/3", self._flags(body), f"Market at {base['stationName']}: {len(items)} commodities")

    def _b_Outfitting(self, ev: dict[str, Any], journal_dir: Path | None) -> Message | None:
        obj = self._read(journal_dir, "Outfitting.json", ev)
        if not obj:
            return None
        base = self._station(obj)
        if base is None:
            return None
        names = sorted(
            canonical_module(str(m["Name"]))
            for m in obj.get("Items") or []
            if isinstance(m, dict) and m.get("Name") and MODULE_RE.search(str(m["Name"])) and str(m["Name"]).lower() != "int_planetapproachsuite"
        )
        horizons = bool(obj.get("Horizons", self.horizons))
        if not names or (horizons, names) == self._last_outfitting:
            return None
        self._last_outfitting = (horizons, names)
        body = {**base, "horizons": horizons, "modules": names}
        if self.odyssey is not None:
            body["odyssey"] = self.odyssey
        return self._msg("outfitting/2", body, f"Outfitting at {base['stationName']}: {len(names)} modules")

    def _b_Shipyard(self, ev: dict[str, Any], journal_dir: Path | None) -> Message | None:
        obj = self._read(journal_dir, "Shipyard.json", ev)
        if not obj:
            return None
        base = self._station(obj)
        if base is None:
            return None
        ships = sorted(str(s["ShipType"]) for s in (obj.get("PriceList") or obj.get("Pricelist") or []) if isinstance(s, dict) and s.get("ShipType"))
        horizons = bool(obj.get("Horizons", self.horizons))
        if not ships or (horizons, ships) == self._last_shipyard:
            return None
        self._last_shipyard = (horizons, ships)
        body = {**base, "horizons": horizons, "ships": ships}
        if self.odyssey is not None:
            body["odyssey"] = self.odyssey
        if "AllowCobraMkIV" in obj:
            body["allowCobraMkIV"] = bool(obj["AllowCobraMkIV"])
        return self._msg("shipyard/2", body, f"Shipyard at {base['stationName']}: {len(ships)} ships")


# ---------------------------------------------------------------------- sending


RETRY_WAIT = (60.0, 120.0, 300.0, 600.0, 900.0, 900.0, 900.0, 900.0)
NO_RETRY = {400, 413, 426}


class EddnSender:
    """Queue plus a background thread. Station data (prices) is not kept across restarts: it is
    stale within minutes. Everything else survives in pending.json until it is sent."""

    def __init__(self, pending_path: Path | None = None, transport: httpx.BaseTransport | None = None,
                 gateway: str = GATEWAY, enabled: Callable[[], bool] = lambda: True):
        self.pending_path = pending_path
        self.gateway = gateway
        self.enabled = enabled
        self._client = httpx.Client(
            timeout=httpx.Timeout(20.0), transport=transport, http2=False,
            headers={"User-Agent": f"{SOFTWARE_NAME}/{__version__}"},
        )
        self._queue: deque[Message] = deque()
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.sent = 0
        self.rejected = 0
        self.failed = 0
        self.last_sent_at = 0.0
        self.last_error = ""
        self.history: deque[dict[str, Any]] = deque(maxlen=30)
        self._load()

    # ------------------------------------------------------------------ lifecycle
    def start(self) -> None:
        if self._thread is None:
            self._thread = threading.Thread(target=self._run, name="eddn", daemon=True)
            self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()
        self._save()

    def submit(self, messages: list[Message]) -> None:
        if not messages:
            return
        with self._lock:
            for m in messages:
                self._queue.append(m)
            while len(self._queue) > 2000:
                self._queue.popleft()
        self._wake.set()

    # ------------------------------------------------------------------ status
    def status(self) -> dict[str, Any]:
        with self._lock:
            pending = len(self._queue)
            waiting = sum(1 for m in self._queue if m.attempts)
        return {
            "gateway": self.gateway,
            "pending": pending,
            "retrying": waiting,
            "sent": self.sent,
            "rejected": self.rejected,
            "failed": self.failed,
            "last_sent_at": self.last_sent_at,
            "last_error": self.last_error,
            "history": list(self.history),
        }

    # ------------------------------------------------------------------ work
    def _run(self) -> None:
        while not self._stop.is_set():
            delay = self.send_due()
            self._wake.wait(timeout=delay)
            self._wake.clear()

    def send_due(self, now: float | None = None) -> float:
        """Send every message that is due. Returns how long to sleep before the next one."""
        now = time.time() if now is None else now
        if not self.enabled():
            return 5.0
        while True:
            with self._lock:
                due = next((m for m in self._queue if m.not_before <= now), None)
                if due is None:
                    nxt = min((m.not_before for m in self._queue), default=now + 30.0)
                    return max(0.5, min(30.0, nxt - now))
                self._queue.remove(due)
            keep = self._send(due, now)
            if keep:
                with self._lock:
                    self._queue.append(due)
                self._save()

    def _send(self, m: Message, now: float) -> bool:
        """Returns True when the message should be kept for a retry."""
        data = json.dumps(m.envelope(), separators=(",", ":")).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if len(data) > 2048:
            data = gzip.compress(data)
            headers["Content-Encoding"] = "gzip"
        try:
            r = self._client.post(self.gateway, content=data, headers=headers)
        except httpx.HTTPError as e:
            return self._retry(m, now, f"{type(e).__name__}: {e}")
        if r.status_code == 200:
            self.sent += 1
            self.last_sent_at = now
            self.last_error = ""
            self.history.appendleft({"at": now, "schema": m.schema, "label": m.label, "ok": True})
            return False
        if r.status_code in NO_RETRY:
            self.rejected += 1
            self.last_error = f"{m.schema} rejected: {r.status_code} {r.text[:200]}"
            self.history.appendleft({"at": now, "schema": m.schema, "label": m.label, "ok": False, "error": self.last_error})
            log.warning("eddn %s", self.last_error)
            return False
        return self._retry(m, now, f"{r.status_code} {r.text[:120]}")

    def _retry(self, m: Message, now: float, why: str) -> bool:
        self.last_error = why
        if m.attempts >= len(RETRY_WAIT):
            self.failed += 1
            self.history.appendleft({"at": now, "schema": m.schema, "label": m.label, "ok": False, "error": f"gave up: {why}"})
            return False
        m.not_before = now + RETRY_WAIT[m.attempts]
        m.attempts += 1
        return True

    # ------------------------------------------------------------------ persistence
    def _save(self) -> None:
        if self.pending_path is None:
            return
        with self._lock:
            keep = [
                {"schema": m.schema, "body": m.body, "header": m.header, "label": m.label, "test": m.test, "attempts": m.attempts}
                for m in self._queue if not m.station_data
            ][-500:]
        try:
            from openelite.config import atomic_write_text

            atomic_write_text(self.pending_path, json.dumps(keep))
        except OSError as e:
            log.warning("eddn pending not saved: %s", e)

    def _load(self) -> None:
        if self.pending_path is None or not self.pending_path.exists():
            return
        try:
            items = json.loads(self.pending_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return
        for it in items if isinstance(items, list) else []:
            try:
                self._queue.append(Message(schema=it["schema"], body=it["body"], header=it["header"], label=it.get("label", ""),
                                           test=bool(it.get("test")), attempts=int(it.get("attempts", 0))))
            except (KeyError, TypeError):
                continue
