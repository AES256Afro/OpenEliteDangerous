"""The commander's state, rebuilt from journal events.

`CommanderState.apply(event)` folds one journal event into the state. Replaying every journal
file in order gives the full picture (ships, materials, engineers, ranks, visited systems);
tailing the newest file keeps it live. Every field is read with .get because the journal
has changed shape over the years and a missing key must never crash the app.

Only the current system's bodies are kept in memory; the long history (every scan, every
jump) goes to SQLite through `journal.store`.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from pydantic import BaseModel, Field

RANK_KEYS = ("Combat", "Trade", "Explore", "Soldier", "Exobiologist", "Empire", "Federation", "CQC")


BIO_SIGNAL = "$SAA_SignalType_Biological;"

def _ts(ev: dict[str, Any]) -> str:
    return str(ev.get("timestamp", ""))


def _iso_days_before(ts: str, days: int) -> str:
    """The journal timestamp `days` earlier, in the same "YYYY-MM-DDTHH:MM:SSZ" form so strings compare."""
    try:
        t = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return ""
    return (t - timedelta(days=days)).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _species_base(symbol: str) -> str:
    """"$Codex_Ent_Stratum_07_K_Name;" (a colour variant) -> "$Codex_Ent_Stratum_07_Name;". Numbered species
    carry the colour after the number; others ("$Codex_Ent_Cone_Name;") are kept as they are."""
    parts = symbol.removesuffix("_Name;").split("_")
    if len(parts) >= 2 and parts[-2].isdigit() and not parts[-1].isdigit():
        parts = parts[:-1]
    return "_".join(parts) + "_Name;"


def _commodity(name: Any) -> str:
    """"$CMMComposite_name;" (depot, Market.json) and "cmmcomposite" (cargo) to one key."""
    s = str(name or "").strip().lower()
    if s.startswith("$"):
        s = s[1:]
    if s.endswith("_name;"):
        s = s[:-6]
    return s


def _lower(name: Any) -> str:
    return str(name or "").lower()


class Engineering(BaseModel):
    engineer: str = ""
    engineer_id: int = 0
    blueprint_name: str = ""
    blueprint_id: int = 0
    level: int = 0
    quality: float = 0.0
    experimental_effect: str = ""
    experimental_effect_localised: str = ""
    modifiers: list[dict[str, Any]] = Field(default_factory=list)


class ShipModule(BaseModel):
    slot: str
    item: str
    on: bool = True
    priority: int = 0
    health: float = 1.0
    value: int = 0
    ammo_in_clip: int | None = None
    ammo_in_hopper: int | None = None
    engineering: Engineering | None = None


class Ship(BaseModel):
    ship_id: int
    ship_type: str  # journal symbol, lower case (krait_mkii)
    ship_type_localised: str = ""
    name: str = ""
    ident: str = ""
    hull_value: int = 0
    modules_value: int = 0
    rebuy: int = 0
    hull_health: float = 1.0
    unladen_mass: float = 0.0
    cargo_capacity: int = 0
    max_jump_range: float = 0.0
    fuel_main: float = 0.0
    fuel_reserve: float = 0.0
    hot: bool = False
    modules: list[ShipModule] = Field(default_factory=list)
    # for stored ships
    stored_system: str = ""
    stored_station: str = ""
    stored_market_id: int = 0
    in_transit: bool = False
    value: int = 0
    last_seen: str = ""


class StoredModule(BaseModel):
    name: str
    name_localised: str = ""
    storage_slot: int = 0
    system: str = ""
    market_id: int = 0
    buy_price: int = 0
    hot: bool = False
    engineer_modifications: str = ""
    level: int = 0
    quality: float = 0.0
    in_transit: bool = False


class EngineerStatus(BaseModel):
    engineer: str
    engineer_id: int = 0
    progress: str = "Known"  # Known | Invited | Unlocked
    rank: int = 0
    rank_progress: int = 0


class Materials(BaseModel):
    raw: dict[str, int] = Field(default_factory=dict)
    manufactured: dict[str, int] = Field(default_factory=dict)
    encoded: dict[str, int] = Field(default_factory=dict)
    names: dict[str, str] = Field(default_factory=dict)  # symbol -> localised name

    def category(self, name: str) -> str | None:
        name = _lower(name)
        for cat in ("raw", "manufactured", "encoded"):
            if name in getattr(self, cat):
                return cat
        return None

    def add(self, category: str, name: str, count: int, localised: str = "") -> None:
        cat = _lower(category)
        if cat.startswith("$microresource_category_"):
            cat = cat[len("$microresource_category_"):].rstrip(";")
        if cat not in ("raw", "manufactured", "encoded"):
            return
        bucket: dict[str, int] = getattr(self, cat)
        key = _lower(name)
        bucket[key] = max(0, bucket.get(key, 0) + count)
        if bucket[key] == 0:
            del bucket[key]
        if localised:
            self.names[key] = localised

    def remove_any(self, name: str, count: int) -> None:
        cat = self.category(name)
        if cat:
            self.add(cat, name, -count)


class Location(BaseModel):
    system: str = ""
    system_address: int = 0
    star_pos: list[float] = Field(default_factory=list)
    body: str = ""
    body_id: int = 0
    body_type: str = ""
    station: str = ""
    station_type: str = ""
    market_id: int = 0
    docked: bool = False
    landed: bool = False
    on_foot: bool = False
    in_srv: bool = False
    in_supercruise: bool = False
    in_taxi: bool = False
    allegiance: str = ""
    economy: str = ""
    second_economy: str = ""
    government: str = ""
    security: str = ""
    population: int = 0
    controlling_faction: str = ""
    controlling_faction_state: str = ""
    controlling_power: str = ""
    powerplay_state: str = ""
    powerplay_progress: float | None = None  # PowerplayStateControlProgress at arrival
    powerplay_reinforcement: int = 0
    powerplay_undermining: int = 0
    powerplay_conflict: list[dict[str, Any]] = Field(default_factory=list)  # acquisition race: [{Power, ConflictProgress}]
    powers: list[str] = Field(default_factory=list)
    factions: list[dict[str, Any]] = Field(default_factory=list)
    factions_at: str = ""  # journal time of the arrival the factions and conflicts above come from
    conflicts: list[dict[str, Any]] = Field(default_factory=list)
    thargoid_war: dict[str, Any] = Field(default_factory=dict)
    station_services: list[str] = Field(default_factory=list)
    station_economy: str = ""
    station_faction: str = ""
    landing_pads: dict[str, int] = Field(default_factory=dict)
    dist_from_star_ls: float = 0.0
    latitude: float | None = None
    longitude: float | None = None


def signal_kind(ev: dict[str, Any]) -> str:
    """What an FSSSignalDiscovered is, in the few kinds the alerts and This system care about."""
    name = str(ev.get("SignalName") or "")
    uss = str(ev.get("USSType") or "")
    stype = str(ev.get("SignalType") or "")
    if ev.get("IsStation") or stype in ("FleetCarrier", "StationCoriolis", "StationONeilCylinder", "StationONeilOrbis", "StationBernalSphere",
                                         "StationAsteroid", "StationMegaShip", "Outpost", "Megaship", "SquadronCarrier"):
        return "carrier" if stype in ("FleetCarrier", "SquadronCarrier") else "station"
    if name.startswith("$Warzone_TG"):
        return "ax conflict zone"
    if name.startswith("$Warzone_"):
        return "conflict zone"
    for key, kind in (("NonHuman", "non-human"), ("VeryValuableSalvage", "high grade emissions"), ("ValuableSalvage", "encoded emissions"),
                      ("Salvage", "degraded emissions"), ("MissionTarget", "mission target"), ("DistressSignal", "distress call"),
                      ("WeaponsFire", "weapons fire"), ("Convoy", "convoy"), ("Ceremonial", "ceremonial comms"), ("TradingBeacon", "trading beacon"),
                      ("Aftermath", "combat aftermath"), ("Anomaly", "anomaly")):
        if key in uss:
            return kind
    if stype == "USS" or uss:
        return "signal source"
    if "ResourceExtraction" in stype or "Resource Extraction" in str(ev.get("SignalName_Localised") or ""):
        return "resource extraction site"
    if stype == "NavBeacon":
        return "nav beacon"
    if stype == "Titan":
        return "titan"
    if stype == "Installation":
        return "installation"
    return "other"


def signal_row(ev: dict[str, Any]) -> dict[str, Any]:
    left = ev.get("TimeRemaining")
    expires = ""
    if left is not None and ev.get("timestamp"):
        try:
            at = datetime.strptime(str(ev["timestamp"]), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
            expires = (at + timedelta(seconds=float(left))).strftime("%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            expires = ""
    name = str(ev.get("SignalName_Localised") or ev.get("SignalName") or "")
    if name.startswith("$"):
        name = name.strip("$;").replace("_", " ")
    return {
        "name": name,
        "kind": signal_kind(ev),
        "uss": str(ev.get("USSType_Localised") or ""),
        "threat": int(ev["ThreatLevel"]) if ev.get("ThreatLevel") is not None else None,
        "faction": str(ev.get("SpawningFaction_Localised") or ev.get("SpawningFaction") or "").strip("$;").replace("faction_none", ""),
        "state": str(ev.get("SpawningState_Localised") or "").strip(),
        "expires": expires,
    }


class Mission(BaseModel):
    mission_id: int
    name: str
    name_localised: str = ""
    faction: str = ""
    accepted: str = ""
    expiry: str = ""
    reward: int = 0
    influence: str = ""
    reputation: str = ""
    wing: bool = False
    destination_system: str = ""
    destination_station: str = ""
    destination_settlement: str = ""
    commodity: str = ""
    commodity_localised: str = ""
    count: int = 0
    target: str = ""
    target_type: str = ""
    target_faction: str = ""
    kill_count: int = 0
    passenger_count: int = 0
    passenger_vips: bool = False
    passenger_wanted: bool = False
    passenger_type: str = ""
    status: str = "Active"  # Active | Complete | Failed | Abandoned
    completed_at: str = ""


class Body(BaseModel):
    body_name: str
    body_id: int
    scan_type: str = ""
    star_type: str = ""
    planet_class: str = ""
    terraform_state: str = ""
    atmosphere: str = ""
    atmosphere_type: str = ""
    volcanism: str = ""
    landable: bool = False
    distance_ls: float = 0.0
    mass_em: float = 0.0
    radius: float = 0.0
    surface_gravity: float = 0.0  # m/s^2 as the journal gives it
    surface_temperature: float = 0.0
    surface_pressure: float = 0.0
    was_discovered: bool = True
    was_mapped: bool = True
    mapped_by_me: bool = False
    mapped_efficiently: bool = False  # mapped with no more probes than the target
    stellar_mass: float = 0.0  # suns, for stars
    materials: dict[str, float] = Field(default_factory=dict)
    rings: list[dict[str, Any]] = Field(default_factory=list)
    reserve_level: str = ""
    signals: dict[str, int] = Field(default_factory=dict)  # localised signal type -> count
    genuses: list[str] = Field(default_factory=list)
    hotspots: dict[str, int] = Field(default_factory=dict)  # ring hotspots (commodity -> count)
    organic_scanned: dict[str, int] = Field(default_factory=dict)  # species -> samples (1..3)
    # What exobiology prediction needs, kept by symbol so a localised client reads the same.
    atmosphere_composition: dict[str, float] = Field(default_factory=dict)  # gas -> percent
    parents: list[dict[str, int]] = Field(default_factory=list)  # journal Parents, nearest first
    was_footfalled: bool | None = None  # None when the scan predates the field
    bio_signals: int = 0
    genus_symbols: list[str] = Field(default_factory=list)
    eccentricity: float = 0.0
    rotation_period: float = 0.0  # seconds, negative for retrograde
    orbital_period: float = 0.0  # seconds
    tidal_lock: bool = False
    semi_major_axis: float = 0.0  # metres, around the first parent


class SystemVisit(BaseModel):
    name: str
    system_address: int = 0
    star_pos: list[float] = Field(default_factory=list)
    first_visit: str = ""
    last_visit: str = ""
    visits: int = 0
    allegiance: str = ""
    population: int = 0


class Powerplay(BaseModel):
    power: str = ""
    rank: int = 0
    merits: int = 0
    time_pledged: int = 0
    # (journal time, merits gained) from PowerplayMerits, the last 35 days, so the advisor can total a cycle.
    gains: list[tuple[str, int]] = Field(default_factory=list)


class DepotNeed(BaseModel):
    name: str  # commodity symbol as the cargo uses it: "steel", "cmmcomposite"
    label: str = ""
    required: int = 0
    provided: int = 0
    payment: int = 0


class Depot(BaseModel):
    """A construction site or Colonisation Ship, from ColonisationConstructionDepot (written every 15 s
    while docked there) and ColonisationContribution."""

    market_id: int
    system: str = ""
    system_address: int = 0
    station: str = ""
    station_type: str = ""
    progress: float = 0.0
    complete: bool = False
    failed: bool = False
    completed_at: str = ""
    needs: list[DepotNeed] = Field(default_factory=list)
    first_seen: str = ""
    updated: str = ""
    mine: dict[str, int] = Field(default_factory=dict)  # tonnes this commander delivered, by symbol
    last_delivery: str = ""


class ColonyClaim(BaseModel):
    system: str
    system_address: int = 0
    claimed: str = ""
    beacon: str = ""  # when the beacon went up


class SuitLoadout(BaseModel):
    loadout_id: int = 0
    loadout_name: str = ""
    suit_id: int = 0
    suit_name: str = ""
    suit_name_localised: str = ""
    suit_mods: list[str] = Field(default_factory=list)
    modules: list[dict[str, Any]] = Field(default_factory=list)


class Odyssey(BaseModel):
    suit_loadouts: dict[int, SuitLoadout] = Field(default_factory=dict)
    current_suit_loadout: int = -1
    suits_owned: dict[int, str] = Field(default_factory=dict)  # suit id -> name
    weapons_owned: dict[int, str] = Field(default_factory=dict)
    locker_items: dict[str, int] = Field(default_factory=dict)
    locker_components: dict[str, int] = Field(default_factory=dict)
    locker_consumables: dict[str, int] = Field(default_factory=dict)
    locker_data: dict[str, int] = Field(default_factory=dict)
    locker_names: dict[str, str] = Field(default_factory=dict)


class Session(BaseModel):
    game_version: str = ""
    build: str = ""
    language: str = ""
    odyssey: bool = False
    horizons: bool = False
    game_mode: str = ""
    started: str = ""
    last_event_time: str = ""
    last_event_name: str = ""
    events: int = 0
    running: bool = False  # false after Shutdown


class Totals(BaseModel):
    jumps: int = 0
    distance_ly: float = 0.0
    bodies_scanned: int = 0
    bodies_mapped: int = 0
    first_discoveries: int = 0
    first_mapped: int = 0
    earth_likes_found: int = 0
    water_worlds_found: int = 0
    ammonia_worlds_found: int = 0
    organic_species_logged: int = 0
    organic_samples: int = 0
    bounties_earned: int = 0
    bonds_earned: int = 0
    exploration_sold: int = 0
    organic_sold: int = 0
    mined_tons: int = 0
    traded_profit: int = 0
    missions_completed: int = 0
    deaths: int = 0
    interdictions: int = 0
    engineer_crafts: int = 0
    materials_collected: int = 0


class CommanderState(BaseModel):
    commander: str = ""
    fid: str = ""
    credits: int = 0
    loan: int = 0
    session: Session = Field(default_factory=Session)
    ranks: dict[str, int] = Field(default_factory=dict)
    progress: dict[str, int] = Field(default_factory=dict)
    reputation: dict[str, float] = Field(default_factory=dict)
    location: Location = Field(default_factory=Location)
    current_ship_id: int | None = None
    ships: dict[int, Ship] = Field(default_factory=dict)
    stored_modules: list[StoredModule] = Field(default_factory=list)
    broker_unlocks: list[dict[str, Any]] = Field(default_factory=list)  # TechnologyBroker ItemsUnlocked
    materials: Materials = Field(default_factory=Materials)
    cargo: dict[str, int] = Field(default_factory=dict)
    cargo_names: dict[str, str] = Field(default_factory=dict)
    cargo_stolen: dict[str, int] = Field(default_factory=dict)
    # Bounties from CommitCrime in the journals on this PC, until PayBounties clears them. The wiki's
    # Bounty page: they attach to the ship they were earned in, never expire, and clear only when paid.
    bounties: list[dict[str, Any]] = Field(default_factory=list)
    engineers: dict[str, EngineerStatus] = Field(default_factory=dict)
    missions: dict[int, Mission] = Field(default_factory=dict)
    visited: dict[str, SystemVisit] = Field(default_factory=dict)
    bodies: dict[int, Body] = Field(default_factory=dict)  # current system only
    bodies_system_address: int = 0
    # FSSSignalDiscovered in the current system, cleared on arrival elsewhere.
    system_signals: list[dict[str, Any]] = Field(default_factory=list)
    system_body_count: int = 0
    system_bodies_found: bool = False
    nav_route: list[dict[str, Any]] = Field(default_factory=list)
    unclaimed_bounties: dict[str, int] = Field(default_factory=dict)
    unclaimed_bonds: dict[str, int] = Field(default_factory=dict)
    unsold_exploration_systems: list[str] = Field(default_factory=list)
    # Every body scanned since the last sale, across systems, with what its value depends on:
    # "<system address>:<body id>" -> {system, body, star, planet, terraform, mass, discovered, mapped_before, mapped, efficient}.
    unsold_exploration: dict[str, dict[str, Any]] = Field(default_factory=dict)
    unsold_organic: list[dict[str, Any]] = Field(default_factory=list)
    # The species the genetic sampler holds: starting another one discards it, the third sample completes it.
    organic_current: dict[str, Any] = Field(default_factory=dict)
    powerplay: Powerplay = Field(default_factory=Powerplay)
    odyssey: Odyssey = Field(default_factory=Odyssey)
    totals: Totals = Field(default_factory=Totals)
    statistics: dict[str, Any] = Field(default_factory=dict)
    fuel_level: float = 0.0
    fuel_capacity: float = 0.0
    legal_state: str = ""
    status_flags: int = 0
    status_flags2: int = 0
    status: dict[str, Any] = Field(default_factory=dict)
    community_goals: list[dict[str, Any]] = Field(default_factory=list)
    depots: dict[int, Depot] = Field(default_factory=dict)
    claims: list[ColonyClaim] = Field(default_factory=list)
    # The commodity market of the station last opened (Market.json): symbol -> {stock, price, label}.
    market_stock_id: int = 0
    # The last station with a market docked at, so trade plans can start there after undocking.
    last_dock: dict[str, Any] = Field(default_factory=dict)
    # From the journals on this PC: every species analysed or seen (by its base codex symbol), every codex
    # entry once per region, and the time of the first event, which bounds what "never logged" can mean.
    species_logged: dict[str, dict[str, Any]] = Field(default_factory=dict)
    codex: dict[str, dict[str, Any]] = Field(default_factory=dict)
    journal_since: str = ""
    market_stock: dict[str, dict[str, Any]] = Field(default_factory=dict)
    # The outfitting and shipyard of the station last opened, from Outfitting.json and Shipyard.json or
    # the companion API: {market_id, station, at, source, items|ships: {symbol: price}}.
    outfitting_here: dict[str, Any] = Field(default_factory=dict)
    shipyard_here: dict[str, Any] = Field(default_factory=dict)
    carrier: dict[str, Any] = Field(default_factory=dict)
    # The owner's carrier jump while one is scheduled: {system, body, departure}.
    carrier_jump: dict[str, Any] = Field(default_factory=dict)
    # Tons of fuel the last jumps used, newest last, for the route fuel check.
    fuel_per_jump: list[float] = Field(default_factory=list)
    recent_events: list[dict[str, Any]] = Field(default_factory=list)
    engineer_crafts: list[dict[str, Any]] = Field(default_factory=list)  # newest last, capped

    # ------------------------------------------------------------------ helpers
    @property
    def current_ship(self) -> Ship | None:
        if self.current_ship_id is None:
            return None
        return self.ships.get(self.current_ship_id)

    def _ship(self, ship_id: int, ship_type: str = "") -> Ship:
        ship = self.ships.get(ship_id)
        if ship is None:
            ship = Ship(ship_id=ship_id, ship_type=_lower(ship_type) or "unknown")
            self.ships[ship_id] = ship
        elif ship_type and ship.ship_type in ("", "unknown"):
            ship.ship_type = _lower(ship_type)
        return ship

    def _note(self, ev: dict[str, Any]) -> None:
        if not self.journal_since and ev.get("timestamp"):
            self.journal_since = str(ev["timestamp"])
        self.session.events += 1
        self.session.last_event_time = _ts(ev)
        self.session.last_event_name = str(ev.get("event", ""))
        if len(self.recent_events) >= 60:
            del self.recent_events[0]
        self.recent_events.append(ev)

    def _visit(self, ev: dict[str, Any]) -> None:
        name = ev.get("StarSystem")
        if not name:
            return
        v = self.visited.get(name)
        if v is None:
            v = SystemVisit(name=name, first_visit=_ts(ev))
            self.visited[name] = v
        v.last_visit = _ts(ev)
        v.visits += 1
        v.system_address = int(ev.get("SystemAddress") or v.system_address or 0)
        if ev.get("StarPos"):
            v.star_pos = [float(x) for x in ev["StarPos"]]
        v.allegiance = ev.get("SystemAllegiance") or v.allegiance
        v.population = int(ev.get("Population") or v.population or 0)

    def _set_system(self, ev: dict[str, Any]) -> None:
        loc = self.location
        new_address = int(ev.get("SystemAddress") or 0)
        if new_address and new_address != self.bodies_system_address:
            self.bodies = {}
            self.bodies_system_address = new_address
            self.system_signals = []
            self.system_body_count = 0
            self.system_bodies_found = False
        loc.system = ev.get("StarSystem", loc.system)
        loc.system_address = new_address or loc.system_address
        if ev.get("StarPos"):
            loc.star_pos = [float(x) for x in ev["StarPos"]]
        loc.allegiance = ev.get("SystemAllegiance", "")
        loc.economy = ev.get("SystemEconomy_Localised") or ev.get("SystemEconomy", "")
        loc.second_economy = ev.get("SystemSecondEconomy_Localised") or ev.get("SystemSecondEconomy", "")
        loc.government = ev.get("SystemGovernment_Localised") or ev.get("SystemGovernment", "")
        loc.security = ev.get("SystemSecurity_Localised") or ev.get("SystemSecurity", "")
        loc.population = int(ev.get("Population") or 0)
        sf = ev.get("SystemFaction") or {}
        loc.controlling_faction = sf.get("Name", "") if isinstance(sf, dict) else str(sf)
        loc.controlling_faction_state = sf.get("FactionState", "") if isinstance(sf, dict) else ""
        loc.controlling_power = ev.get("ControllingPower", "")
        loc.powerplay_state = ev.get("PowerplayState", "")
        prog = ev.get("PowerplayStateControlProgress")
        loc.powerplay_progress = float(prog) if isinstance(prog, (int, float)) else None
        loc.powerplay_reinforcement = int(ev.get("PowerplayStateReinforcement") or 0)
        loc.powerplay_undermining = int(ev.get("PowerplayStateUndermining") or 0)
        loc.powerplay_conflict = [c for c in (ev.get("PowerplayConflictProgress") or []) if isinstance(c, dict)]
        loc.powers = list(ev.get("Powers") or [])
        loc.factions = list(ev.get("Factions") or [])
        loc.factions_at = ev.get("timestamp", "")
        loc.conflicts = list(ev.get("Conflicts") or [])
        loc.thargoid_war = dict(ev.get("ThargoidWar") or {})
        loc.body = ev.get("Body", "")
        loc.body_id = int(ev.get("BodyID") or 0)
        loc.body_type = ev.get("BodyType", "")
        loc.dist_from_star_ls = float(ev.get("DistFromStarLS") or 0.0)

    # ------------------------------------------------------------------ apply
    def apply(self, ev: dict[str, Any]) -> None:
        name = ev.get("event")
        if not isinstance(name, str):
            return
        self._note(ev)
        handler = getattr(self, f"_on_{name}", None)
        if handler is not None:
            try:
                handler(ev)
            except Exception:  # a bad event must never stop the replay
                import logging

                logging.getLogger(__name__).exception("event %s failed", name)

    def apply_status(self, status: dict[str, Any]) -> None:
        self.status = status
        self.status_flags = int(status.get("Flags") or 0)
        self.status_flags2 = int(status.get("Flags2") or 0)
        fuel = status.get("Fuel") or {}
        if isinstance(fuel, dict) and "FuelMain" in fuel:
            self.fuel_level = float(fuel.get("FuelMain") or 0.0)
        if "Balance" in status:
            self.credits = int(status["Balance"])
        if "LegalState" in status:
            self.legal_state = str(status["LegalState"])
        f = self.status_flags
        loc = self.location
        loc.docked = bool(f & 1)
        loc.landed = bool(f & 2)
        loc.in_supercruise = bool(f & 16)
        loc.in_srv = bool(f & (1 << 26))
        loc.on_foot = bool(self.status_flags2 & 1)
        loc.in_taxi = bool(self.status_flags2 & 2)

    def apply_companion(self, name: str, obj: dict[str, Any]) -> None:
        if name == "Status.json":
            self.apply_status(obj)
        elif name == "Cargo.json":
            self._set_cargo(obj.get("Inventory") or [])
        elif name == "NavRoute.json":
            self.nav_route = list(obj.get("Route") or [])
        elif name == "ShipLocker.json":
            self._set_locker(obj)
        elif name == "Market.json":
            self._set_market(obj)
        elif name == "Outfitting.json" and obj.get("MarketID"):
            self.outfitting_here = {"market_id": int(obj["MarketID"]), "station": obj.get("StationName", ""), "at": str(obj.get("timestamp", "")), "source": "journal",
                                    "items": {str(i.get("Name", "")).lower(): int(i.get("BuyPrice") or 0) for i in obj.get("Items") or [] if i.get("Name")}}
        elif name == "Shipyard.json" and obj.get("MarketID") and obj.get("PriceList") is not None:
            self.shipyard_here = {"market_id": int(obj["MarketID"]), "station": obj.get("StationName", ""), "at": str(obj.get("timestamp", "")), "source": "journal",
                                  "ships": {str(i.get("ShipType", "")).lower(): int(i.get("ShipPrice") or 0) for i in obj.get("PriceList") or [] if i.get("ShipType")}}

    def apply_capi_station(self, market: dict[str, Any] | None, shipyard: dict[str, Any] | None, at: str) -> list[str]:
        """Fill the station's market, outfitting and shipyard from the companion API's last-docked
        station, when it is the station the journal says we are docked at and the journal has nothing
        for it yet. Returns what was filled."""
        here = self.location.market_id if self.location.docked else 0
        done = []
        if not here:
            return done
        if market and int(market.get("id") or 0) == here and self.market_stock_id != here:
            self.market_stock_id = here
            self.market_stock = {
                _commodity(c.get("name", "")): {"stock": int(c.get("stock") or 0), "price": int(c.get("buyPrice") or 0), "label": c.get("locName") or ""}
                for c in market.get("commodities") or [] if int(c.get("stock") or 0) > 0
            }
            done.append("market")
        if shipyard and int(shipyard.get("id") or 0) == here:
            station = str(shipyard.get("name") or self.location.station)
            mods = shipyard.get("modules") or {}
            if self.outfitting_here.get("market_id") != here and isinstance(mods, dict) and mods:
                self.outfitting_here = {"market_id": here, "station": station, "at": at, "source": "capi",
                                        "items": {str(m.get("name", "")).lower(): int(m.get("cost") or 0) for m in mods.values() if isinstance(m, dict) and m.get("name")}}
                done.append("outfitting")
            ships = shipyard.get("ships") or {}
            listed = ships.get("shipyard_list") or {} if isinstance(ships, dict) else {}
            if self.shipyard_here.get("market_id") != here and isinstance(listed, dict) and listed:
                self.shipyard_here = {"market_id": here, "station": station, "at": at, "source": "capi",
                                      "ships": {str(v.get("name", k)).lower(): int(v.get("basevalue") or 0) for k, v in listed.items() if isinstance(v, dict)}}
                done.append("shipyard")
        return done

    def _set_market(self, obj: dict[str, Any]) -> None:
        self.market_stock_id = int(obj.get("MarketID") or 0)
        self.market_stock = {
            _commodity(i.get("Name", "")): {"stock": int(i.get("Stock") or 0), "price": int(i.get("BuyPrice") or 0),
                                            "label": i.get("Name_Localised") or ""}
            for i in obj.get("Items") or [] if int(i.get("Stock") or 0) > 0
        }

    # ------------------------------------------------------------------ session
    def _on_Fileheader(self, ev: dict[str, Any]) -> None:
        s = self.session
        s.game_version = str(ev.get("gameversion", ""))
        s.build = str(ev.get("build", "")).strip()
        s.language = str(ev.get("language", ""))
        s.odyssey = bool(ev.get("Odyssey", False))
        s.started = _ts(ev)
        s.running = True

    def _on_Commander(self, ev: dict[str, Any]) -> None:
        self.commander = ev.get("Name", self.commander)
        self.fid = ev.get("FID", self.fid)

    def _on_LoadGame(self, ev: dict[str, Any]) -> None:
        self.commander = ev.get("Commander", self.commander)
        self.fid = ev.get("FID", self.fid)
        self.credits = int(ev.get("Credits") or self.credits)
        self.loan = int(ev.get("Loan") or 0)
        s = self.session
        s.horizons = bool(ev.get("Horizons", s.horizons))
        s.odyssey = bool(ev.get("Odyssey", s.odyssey))
        s.game_mode = str(ev.get("GameMode", ""))
        s.running = True
        if ev.get("ShipID") is not None and ev.get("Ship"):
            ship_type = _lower(ev["Ship"])
            if ship_type in ("", "testbuggy", "scarab") or "suit" in ship_type:
                return  # on foot or in an SRV: keep the last known ship
            ship = self._ship(int(ev["ShipID"]), ship_type)
            ship.ship_type_localised = ev.get("Ship_Localised", ship.ship_type_localised)
            ship.name = ev.get("ShipName", ship.name)
            ship.ident = ev.get("ShipIdent", ship.ident)
            self.current_ship_id = ship.ship_id
            self.fuel_level = float(ev.get("FuelLevel") or 0.0)
            self.fuel_capacity = float(ev.get("FuelCapacity") or 0.0)

    def _on_Shutdown(self, ev: dict[str, Any]) -> None:
        self.session.running = False

    def _on_Rank(self, ev: dict[str, Any]) -> None:
        for k in RANK_KEYS:
            if k in ev:
                self.ranks[k] = int(ev[k])

    def _on_Promotion(self, ev: dict[str, Any]) -> None:
        self._on_Rank(ev)

    def _on_Progress(self, ev: dict[str, Any]) -> None:
        for k in RANK_KEYS:
            if k in ev:
                self.progress[k] = int(ev[k])

    def _on_Reputation(self, ev: dict[str, Any]) -> None:
        for k in ("Empire", "Federation", "Alliance", "Independent"):
            if k in ev:
                self.reputation[k] = float(ev[k])

    def _on_Statistics(self, ev: dict[str, Any]) -> None:
        self.statistics = {k: v for k, v in ev.items() if k not in ("event", "timestamp")}

    def _on_Powerplay(self, ev: dict[str, Any]) -> None:
        same = ev.get("Power", "") == self.powerplay.power
        self.powerplay = Powerplay(
            power=ev.get("Power", ""),
            rank=int(ev.get("Rank") or 0),
            merits=int(ev.get("Merits") or 0),
            time_pledged=int(ev.get("TimePledged") or 0),
            gains=self.powerplay.gains if same else [],
        )

    def _on_PowerplayJoin(self, ev: dict[str, Any]) -> None:
        self.powerplay = Powerplay(power=ev.get("Power", ""))

    def _on_PowerplayLeave(self, ev: dict[str, Any]) -> None:
        self.powerplay = Powerplay()

    def _on_PowerplayDefect(self, ev: dict[str, Any]) -> None:
        # Changing Power starts merits again from zero.
        self.powerplay = Powerplay(power=ev.get("ToPower", ""))

    def _on_PowerplayMerits(self, ev: dict[str, Any]) -> None:
        pp = self.powerplay
        pp.power = ev.get("Power", pp.power)
        pp.merits = int(ev.get("TotalMerits") or pp.merits)
        gained = int(ev.get("MeritsGained") or 0)
        ts = ev.get("timestamp", "")
        if gained and ts:
            cutoff = _iso_days_before(ts, 35)
            pp.gains = [g for g in pp.gains if g[0] >= cutoff] + [(ts, gained)]

    def _on_PowerplayRank(self, ev: dict[str, Any]) -> None:
        self.powerplay.rank = int(ev.get("Rank") or self.powerplay.rank)

    # ------------------------------------------------------------------ colonisation
    def _depot(self, market_id: int, ts: str) -> Depot:
        d = self.depots.get(market_id)
        if d is None:
            d = self.depots[market_id] = Depot(market_id=market_id, first_seen=ts)
        loc = self.location
        if loc.docked and loc.market_id == market_id:
            d.system, d.system_address = loc.system, loc.system_address
            d.station, d.station_type = loc.station, loc.station_type
        return d

    def _on_ColonisationConstructionDepot(self, ev: dict[str, Any]) -> None:
        mid = int(ev.get("MarketID") or 0)
        if not mid:
            return
        ts = _ts(ev)
        d = self._depot(mid, ts)
        d.progress = float(ev.get("ConstructionProgress") or 0.0)
        d.complete = bool(ev.get("ConstructionComplete"))
        d.failed = bool(ev.get("ConstructionFailed"))
        if d.complete and not d.completed_at:
            d.completed_at = ts
        d.needs = [
            DepotNeed(name=_commodity(r.get("Name", "")), label=r.get("Name_Localised") or "", required=int(r.get("RequiredAmount") or 0),
                      provided=int(r.get("ProvidedAmount") or 0), payment=int(r.get("Payment") or 0))
            for r in ev.get("ResourcesRequired") or [] if r.get("Name")
        ]
        d.updated = ts
        self._prune_depots(ts)

    def _on_ColonisationContribution(self, ev: dict[str, Any]) -> None:
        mid = int(ev.get("MarketID") or 0)
        if not mid:
            return
        ts = _ts(ev)
        d = self._depot(mid, ts)
        for c in ev.get("Contributions") or []:
            key, n = _commodity(c.get("Name", "")), int(c.get("Amount") or 0)
            if not key or n <= 0:
                continue
            d.mine[key] = d.mine.get(key, 0) + n
            # Cargo.json follows with the new hold; replaying old journals has only this event.
            self._cargo_remove(key, n)
            need = next((x for x in d.needs if x.name == key), None)
            if need:
                need.provided = min(need.required, need.provided + n)
        d.last_delivery = ts

    def _prune_depots(self, ts: str) -> None:
        """Finished or failed sites go after 14 days, open ones not seen for 90."""
        done_cut, open_cut = _iso_days_before(ts, 14), _iso_days_before(ts, 90)
        self.depots = {k: d for k, d in self.depots.items()
                       if (d.updated or d.first_seen) >= (done_cut if d.complete or d.failed else open_cut)}

    def _on_ColonisationSystemClaim(self, ev: dict[str, Any]) -> None:
        addr = int(ev.get("SystemAddress") or 0)
        self.claims = [c for c in self.claims if c.system_address != addr or not addr]
        self.claims.append(ColonyClaim(system=ev.get("StarSystem", ""), system_address=addr, claimed=_ts(ev)))

    def _on_ColonisationSystemClaimRelease(self, ev: dict[str, Any]) -> None:
        addr, name = int(ev.get("SystemAddress") or 0), ev.get("StarSystem", "")
        self.claims = [c for c in self.claims if not ((addr and c.system_address == addr) or (name and c.system == name))]

    def _on_ColonisationBeaconDeployed(self, ev: dict[str, Any]) -> None:
        # The event carries no system: the beacon goes up where the ship is.
        here = self.location.system
        claim = next((c for c in reversed(self.claims) if c.system == here), None) or (self.claims[-1] if self.claims else None)
        if claim and not claim.beacon:
            claim.beacon = _ts(ev)

    def _on_CommunityGoal(self, ev: dict[str, Any]) -> None:
        self.community_goals = list(ev.get("CurrentGoals") or [])

    # ------------------------------------------------------------------ location
    def _on_Location(self, ev: dict[str, Any]) -> None:
        self._set_system(ev)
        loc = self.location
        loc.docked = bool(ev.get("Docked", False))
        loc.station = ev.get("StationName", "") if loc.docked else ""
        loc.station_type = ev.get("StationType", "") if loc.docked else ""
        loc.market_id = int(ev.get("MarketID") or 0) if loc.docked else 0
        loc.on_foot = bool(ev.get("OnFoot", False))
        loc.in_srv = bool(ev.get("InSRV", False))
        loc.in_taxi = bool(ev.get("Taxi", False))
        loc.latitude = ev.get("Latitude")
        loc.longitude = ev.get("Longitude")
        # On foot inside a station the journal says Docked false but Body is the station.
        if loc.on_foot and ev.get("BodyType") == "Station" and ev.get("Body"):
            loc.station = ev["Body"]
            loc.docked = True
            loc.station_type = ev.get("StationType", "")
            loc.market_id = int(ev.get("MarketID") or 0)
        # A Location written while docked carries the station block Docked would have given.
        if loc.docked:
            # Another station's services must not carry over to this one.
            loc.station_services = list(ev.get("StationServices") or [])
            if ev.get("StationEconomy") or ev.get("StationEconomy_Localised"):
                loc.station_economy = ev.get("StationEconomy_Localised") or ev.get("StationEconomy", "")
            if isinstance(ev.get("StationFaction"), dict):
                loc.station_faction = ev["StationFaction"].get("Name", "")
            self._note_market(ev)
        self._visit(ev)

    def _note_market(self, ev: dict[str, Any]) -> None:
        loc = self.location
        if loc.market_id and "ConstructionDepot" not in loc.station_type and (not loc.station_services or "commodities" in loc.station_services):
            self.last_dock = {"market_id": loc.market_id, "station": loc.station, "system": loc.system, "station_type": loc.station_type,
                              "at": ev.get("timestamp", "")}

    def _on_FSDJump(self, ev: dict[str, Any]) -> None:
        self._set_system(ev)
        loc = self.location
        loc.docked = False
        loc.landed = False
        loc.station = ""
        loc.station_type = ""
        loc.market_id = 0
        loc.in_supercruise = True
        loc.body = ev.get("Body", "")
        self.totals.jumps += 1
        self.totals.distance_ly += float(ev.get("JumpDist") or 0.0)
        if "FuelLevel" in ev:
            self.fuel_level = float(ev["FuelLevel"])
        if ev.get("FuelUsed"):
            self.fuel_per_jump = [*self.fuel_per_jump[-9:], float(ev["FuelUsed"])]
        self._visit(ev)

    def _on_CarrierJump(self, ev: dict[str, Any]) -> None:
        self._set_system(ev)
        self.location.docked = bool(ev.get("Docked", True))
        self.location.station = ev.get("StationName", "")
        self.location.station_type = ev.get("StationType", "")
        self.location.market_id = int(ev.get("MarketID") or 0)
        self._visit(ev)

    def _on_Docked(self, ev: dict[str, Any]) -> None:
        loc = self.location
        if ev.get("StarSystem"):
            loc.system = ev["StarSystem"]
        loc.docked = True
        loc.in_supercruise = False
        loc.station = ev.get("StationName", "")
        loc.station_type = ev.get("StationType", "")
        loc.market_id = int(ev.get("MarketID") or 0)
        loc.station_services = list(ev.get("StationServices") or [])
        loc.station_economy = ev.get("StationEconomy_Localised") or ev.get("StationEconomy", "")
        sf = ev.get("StationFaction") or {}
        loc.station_faction = sf.get("Name", "") if isinstance(sf, dict) else str(sf)
        loc.landing_pads = dict(ev.get("LandingPads") or {})
        loc.dist_from_star_ls = float(ev.get("DistFromStarLS") or loc.dist_from_star_ls)
        self._note_market(ev)

    def _on_Undocked(self, ev: dict[str, Any]) -> None:
        loc = self.location
        loc.docked = False
        loc.station = ""
        loc.station_type = ""
        loc.market_id = 0
        loc.station_services = []
        loc.landing_pads = {}

    def _on_SupercruiseEntry(self, ev: dict[str, Any]) -> None:
        self.location.in_supercruise = True
        self.location.landed = False

    def _on_SupercruiseExit(self, ev: dict[str, Any]) -> None:
        loc = self.location
        loc.in_supercruise = False
        loc.body = ev.get("Body", loc.body)
        loc.body_id = int(ev.get("BodyID") or loc.body_id)
        loc.body_type = ev.get("BodyType", loc.body_type)

    def _on_ApproachBody(self, ev: dict[str, Any]) -> None:
        self.location.body = ev.get("Body", "")
        self.location.body_id = int(ev.get("BodyID") or 0)
        self.location.body_type = "Planet"

    def _on_LeaveBody(self, ev: dict[str, Any]) -> None:
        self.location.landed = False

    def _on_Touchdown(self, ev: dict[str, Any]) -> None:
        if ev.get("PlayerControlled", True):
            self.location.landed = True
            self.location.latitude = ev.get("Latitude")
            self.location.longitude = ev.get("Longitude")

    def _on_Liftoff(self, ev: dict[str, Any]) -> None:
        if ev.get("PlayerControlled", True):
            self.location.landed = False

    def _station_from(self, ev: dict[str, Any]) -> None:
        loc = self.location
        if ev.get("StationName"):
            loc.station = ev["StationName"]
            loc.station_type = ev.get("StationType", loc.station_type)
            loc.market_id = int(ev.get("MarketID") or loc.market_id or 0)
            loc.docked = bool(ev.get("OnStation", True))
        if ev.get("StarSystem"):
            loc.system = ev["StarSystem"]
        if loc.docked:
            self._note_market(ev)

    def _on_Disembark(self, ev: dict[str, Any]) -> None:
        self.location.on_foot = True
        self._station_from(ev)

    def _on_Embark(self, ev: dict[str, Any]) -> None:
        self.location.on_foot = False
        self.location.in_srv = bool(ev.get("SRV", False))
        self.location.in_taxi = bool(ev.get("Taxi", False))
        self._station_from(ev)
        if not ev.get("SRV") and not ev.get("Taxi") and ev.get("ID") is not None and int(ev["ID"]) in self.ships:
            self.current_ship_id = int(ev["ID"])

    def _on_Market(self, ev: dict[str, Any]) -> None:
        self._station_from(ev)

    def _on_Outfitting(self, ev: dict[str, Any]) -> None:
        self._station_from(ev)

    def _on_Shipyard(self, ev: dict[str, Any]) -> None:
        self._station_from(ev)

    def _on_LaunchSRV(self, ev: dict[str, Any]) -> None:
        if ev.get("PlayerControlled", True):
            self.location.in_srv = True

    def _on_DockSRV(self, ev: dict[str, Any]) -> None:
        self.location.in_srv = False

    def _on_NavRoute(self, ev: dict[str, Any]) -> None:
        if ev.get("Route"):
            self.nav_route = list(ev["Route"])

    def _on_NavRouteClear(self, ev: dict[str, Any]) -> None:
        self.nav_route = []

    def _on_FuelScoop(self, ev: dict[str, Any]) -> None:
        self.fuel_level = float(ev.get("Total") or self.fuel_level)

    def _on_RefuelAll(self, ev: dict[str, Any]) -> None:
        self.credits -= int(ev.get("Cost") or 0)

    def _on_Interdicted(self, ev: dict[str, Any]) -> None:
        self.totals.interdictions += 1

    def _on_Died(self, ev: dict[str, Any]) -> None:
        self.totals.deaths += 1
        self.unclaimed_bounties = {}
        self.unclaimed_bonds = {}
        self.unsold_exploration_systems = []
        self.unsold_exploration = {}
        self.unsold_organic = []
        self.organic_current = {}
        self.cargo = {}
        self.cargo_stolen = {}

    def _on_Resurrect(self, ev: dict[str, Any]) -> None:
        self.credits -= int(ev.get("Cost") or 0)

    # ------------------------------------------------------------------ ships
    def _on_Loadout(self, ev: dict[str, Any]) -> None:
        ship_id = int(ev.get("ShipID") or 0)
        ship = self._ship(ship_id, ev.get("Ship", ""))
        ship.name = ev.get("ShipName", ship.name)
        ship.ident = ev.get("ShipIdent", ship.ident)
        ship.hull_value = int(ev.get("HullValue") or ship.hull_value)
        ship.modules_value = int(ev.get("ModulesValue") or ship.modules_value)
        ship.rebuy = int(ev.get("Rebuy") or ship.rebuy)
        ship.hull_health = float(ev.get("HullHealth") or 1.0)
        ship.unladen_mass = float(ev.get("UnladenMass") or 0.0)
        ship.cargo_capacity = int(ev.get("CargoCapacity") or 0)
        ship.max_jump_range = float(ev.get("MaxJumpRange") or 0.0)
        fuel = ev.get("FuelCapacity") or {}
        if isinstance(fuel, dict):
            ship.fuel_main = float(fuel.get("Main") or 0.0)
            ship.fuel_reserve = float(fuel.get("Reserve") or 0.0)
        ship.hot = bool(ev.get("Hot", False))
        ship.stored_system = ""
        ship.stored_station = ""
        ship.in_transit = False
        ship.last_seen = _ts(ev)
        mods: list[ShipModule] = []
        for m in ev.get("Modules") or []:
            eng = None
            e = m.get("Engineering")
            if isinstance(e, dict):
                eng = Engineering(
                    engineer=e.get("Engineer", ""),
                    engineer_id=int(e.get("EngineerID") or 0),
                    blueprint_name=e.get("BlueprintName", ""),
                    blueprint_id=int(e.get("BlueprintID") or 0),
                    level=int(e.get("Level") or 0),
                    quality=float(e.get("Quality") or 0.0),
                    experimental_effect=e.get("ExperimentalEffect", ""),
                    experimental_effect_localised=e.get("ExperimentalEffect_Localised", ""),
                    modifiers=list(e.get("Modifiers") or []),
                )
            mods.append(
                ShipModule(
                    slot=str(m.get("Slot", "")),
                    item=_lower(m.get("Item", "")),
                    on=bool(m.get("On", True)),
                    priority=int(m.get("Priority") or 0),
                    health=float(m.get("Health") or 1.0),
                    value=int(m.get("Value") or 0),
                    ammo_in_clip=m.get("AmmoInClip"),
                    ammo_in_hopper=m.get("AmmoInHopper"),
                    engineering=eng,
                )
            )
        ship.modules = mods
        self.current_ship_id = ship_id
        self.fuel_capacity = ship.fuel_main or self.fuel_capacity

    def _on_SetUserShipName(self, ev: dict[str, Any]) -> None:
        ship = self._ship(int(ev.get("ShipID") or 0), ev.get("Ship", ""))
        ship.name = ev.get("UserShipName", "")
        ship.ident = ev.get("UserShipId", "")

    def _on_StoredShips(self, ev: dict[str, Any]) -> None:
        here_system = ev.get("StarSystem", "")
        here_station = ev.get("StationName", "")
        here_market = int(ev.get("MarketID") or 0)
        seen: set[int] = set()
        for s in ev.get("ShipsHere") or []:
            ship = self._ship(int(s["ShipID"]), s.get("ShipType", ""))
            ship.ship_type_localised = s.get("ShipType_Localised", ship.ship_type_localised)
            ship.name = s.get("Name", ship.name)
            ship.value = int(s.get("Value") or 0)
            ship.hot = bool(s.get("Hot", False))
            ship.stored_system, ship.stored_station, ship.stored_market_id = here_system, here_station, here_market
            ship.in_transit = False
            seen.add(ship.ship_id)
        for s in ev.get("ShipsRemote") or []:
            ship = self._ship(int(s["ShipID"]), s.get("ShipType", ""))
            ship.ship_type_localised = s.get("ShipType_Localised", ship.ship_type_localised)
            ship.name = s.get("Name", ship.name)
            ship.value = int(s.get("Value") or 0)
            ship.hot = bool(s.get("Hot", False))
            ship.stored_system = s.get("StarSystem", "")
            ship.stored_market_id = int(s.get("ShipMarketID") or 0)
            ship.in_transit = bool(s.get("InTransit", False))
            seen.add(ship.ship_id)
        if self.current_ship_id is not None:
            seen.add(self.current_ship_id)
        # Ships the game no longer lists were sold while we were not watching.
        for sid in list(self.ships):
            if sid not in seen:
                del self.ships[sid]

    def _on_StoredModules(self, ev: dict[str, Any]) -> None:
        self.stored_modules = [
            StoredModule(
                name=_lower(i.get("Name", "")),
                name_localised=i.get("Name_Localised", ""),
                storage_slot=int(i.get("StorageSlot") or 0),
                system=i.get("StarSystem", ""),
                market_id=int(i.get("MarketID") or 0),
                buy_price=int(i.get("BuyPrice") or 0),
                hot=bool(i.get("Hot", False)),
                engineer_modifications=i.get("EngineerModifications", ""),
                level=int(i.get("Level") or 0),
                quality=float(i.get("Quality") or 0.0),
                in_transit=bool(i.get("InTransit", False)),
            )
            for i in ev.get("Items") or []
        ]

    def _on_ShipyardBuy(self, ev: dict[str, Any]) -> None:
        self.credits -= int(ev.get("ShipPrice") or 0)
        if ev.get("SellShipID") is not None:
            self.ships.pop(int(ev["SellShipID"]), None)
            self.credits += int(ev.get("SellPrice") or 0)

    def _on_ShipyardNew(self, ev: dict[str, Any]) -> None:
        ship = self._ship(int(ev.get("NewShipID") or 0), ev.get("ShipType", ""))
        ship.ship_type_localised = ev.get("ShipType_Localised", "")
        self.current_ship_id = ship.ship_id

    def _on_ShipyardSwap(self, ev: dict[str, Any]) -> None:
        ship = self._ship(int(ev.get("ShipID") or 0), ev.get("ShipType", ""))
        self.current_ship_id = ship.ship_id
        old = ev.get("StoreShipID")
        if old is not None and int(old) in self.ships:
            o = self.ships[int(old)]
            o.stored_system = self.location.system
            o.stored_station = self.location.station
            o.stored_market_id = self.location.market_id

    def _on_ShipyardSell(self, ev: dict[str, Any]) -> None:
        self.ships.pop(int(ev.get("SellShipID") or -1), None)
        self.credits += int(ev.get("ShipPrice") or 0)

    def _on_ShipyardTransfer(self, ev: dict[str, Any]) -> None:
        ship = self.ships.get(int(ev.get("ShipID") or -1))
        if ship:
            ship.in_transit = True
        self.credits -= int(ev.get("TransferPrice") or 0)

    # ------------------------------------------------------------------ materials
    def _on_Materials(self, ev: dict[str, Any]) -> None:
        mats = Materials()
        for cat in ("Raw", "Manufactured", "Encoded"):
            for m in ev.get(cat) or []:
                mats.add(cat, m.get("Name", ""), int(m.get("Count") or 0), m.get("Name_Localised", ""))
        mats.names = {**self.materials.names, **mats.names}
        self.materials = mats

    def _on_MaterialCollected(self, ev: dict[str, Any]) -> None:
        self.materials.add(ev.get("Category", ""), ev.get("Name", ""), int(ev.get("Count") or 0),
                           ev.get("Name_Localised", ""))
        self.totals.materials_collected += int(ev.get("Count") or 0)

    def _on_MaterialDiscarded(self, ev: dict[str, Any]) -> None:
        self.materials.add(ev.get("Category", ""), ev.get("Name", ""), -int(ev.get("Count") or 0))

    def _on_MaterialTrade(self, ev: dict[str, Any]) -> None:
        paid = ev.get("Paid") or {}
        got = ev.get("Received") or {}
        if paid:
            self.materials.add(paid.get("Category", ""), paid.get("Material", ""), -int(paid.get("Quantity") or 0))
        if got:
            self.materials.add(got.get("Category", ""), got.get("Material", ""), int(got.get("Quantity") or 0),
                               got.get("Material_Localised", ""))

    def _on_Synthesis(self, ev: dict[str, Any]) -> None:
        for m in ev.get("Materials") or []:
            self.materials.remove_any(m.get("Name", ""), int(m.get("Count") or 0))

    def _on_EngineerCraft(self, ev: dict[str, Any]) -> None:
        for m in ev.get("Ingredients") or []:
            self.materials.remove_any(m.get("Name", ""), int(m.get("Count") or 0))
        self.totals.engineer_crafts += 1
        self.engineer_crafts.append({
            "timestamp": _ts(ev),
            "engineer": ev.get("Engineer", ""),
            "module": _lower(ev.get("Module", "")),
            "slot": ev.get("Slot", ""),
            "blueprint": ev.get("BlueprintName", ""),
            "level": int(ev.get("Level") or 0),
            "quality": float(ev.get("Quality") or 0.0),
            "experimental": ev.get("ExperimentalEffect", ""),
        })
        if len(self.engineer_crafts) > 200:
            del self.engineer_crafts[0]

    def _on_EngineerContribution(self, ev: dict[str, Any]) -> None:
        if ev.get("Material"):
            self.materials.remove_any(ev["Material"], int(ev.get("Quantity") or 0))
        if ev.get("Commodity"):
            self._cargo_remove(_lower(ev["Commodity"]), int(ev.get("Quantity") or 0))

    def _on_TechnologyBroker(self, ev: dict[str, Any]) -> None:
        known = {u["name"] for u in self.broker_unlocks}
        for it in ev.get("ItemsUnlocked") or []:
            name = _lower(it.get("Name", ""))
            if name and name not in known:
                known.add(name)
                self.broker_unlocks.append({
                    "name": name, "localised": it.get("Name_Localised", ""),
                    "broker": _lower(ev.get("BrokerType", "")), "when": ev.get("timestamp", ""),
                })
        for m in ev.get("Materials") or []:
            self.materials.remove_any(m.get("Name", ""), int(m.get("Count") or 0))
        for c in ev.get("Commodities") or []:
            self._cargo_remove(_lower(c.get("Name", "")), int(c.get("Count") or 0))

    def _on_EngineerProgress(self, ev: dict[str, Any]) -> None:
        entries = ev.get("Engineers")
        if entries is None:
            entries = [ev]
        for e in entries:
            name = e.get("Engineer")
            if not name:
                continue
            cur = self.engineers.get(name) or EngineerStatus(engineer=name)
            cur.engineer_id = int(e.get("EngineerID") or cur.engineer_id)
            cur.progress = e.get("Progress", cur.progress)
            if "Rank" in e:
                cur.rank = int(e["Rank"] or 0)
            if "RankProgress" in e:
                cur.rank_progress = int(e["RankProgress"] or 0)
            self.engineers[name] = cur

    # ------------------------------------------------------------------ cargo
    def _set_cargo(self, inventory: list[dict[str, Any]]) -> None:
        self.cargo = {}
        self.cargo_stolen = {}
        for i in inventory:
            key = _lower(i.get("Name", ""))
            cnt = int(i.get("Count") or 0)
            self.cargo[key] = self.cargo.get(key, 0) + cnt
            if i.get("Name_Localised"):
                self.cargo_names[key] = i["Name_Localised"]
            stolen = int(i.get("Stolen") or 0)
            if stolen:
                self.cargo_stolen[key] = self.cargo_stolen.get(key, 0) + stolen

    def _cargo_add(self, key: str, count: int, localised: str = "") -> None:
        self.cargo[key] = self.cargo.get(key, 0) + count
        if localised:
            self.cargo_names[key] = localised

    def _cargo_remove(self, key: str, count: int) -> None:
        left = self.cargo.get(key, 0) - count
        if left > 0:
            self.cargo[key] = left
        else:
            self.cargo.pop(key, None)
            self.cargo_stolen.pop(key, None)

    def _on_Cargo(self, ev: dict[str, Any]) -> None:
        if ev.get("Vessel", "Ship") != "Ship":
            return
        if "Inventory" in ev:
            self._set_cargo(ev["Inventory"])

    def _on_CollectCargo(self, ev: dict[str, Any]) -> None:
        key = _lower(ev.get("Type", ""))
        self._cargo_add(key, 1, ev.get("Type_Localised", ""))
        if ev.get("Stolen"):
            self.cargo_stolen[key] = self.cargo_stolen.get(key, 0) + 1

    def _on_EjectCargo(self, ev: dict[str, Any]) -> None:
        self._cargo_remove(_lower(ev.get("Type", "")), int(ev.get("Count") or 1))

    def _on_MarketBuy(self, ev: dict[str, Any]) -> None:
        self._cargo_add(_lower(ev.get("Type", "")), int(ev.get("Count") or 0), ev.get("Type_Localised", ""))
        self.credits -= int(ev.get("TotalCost") or 0)

    def _on_MarketSell(self, ev: dict[str, Any]) -> None:
        count = int(ev.get("Count") or 0)
        self._cargo_remove(_lower(ev.get("Type", "")), count)
        self.credits += int(ev.get("TotalSale") or 0)
        self.totals.traded_profit += int(ev.get("TotalSale") or 0) - int(ev.get("AvgPricePaid") or 0) * count

    def _on_MiningRefined(self, ev: dict[str, Any]) -> None:
        self._cargo_add(_lower(ev.get("Type", "")), 1, ev.get("Type_Localised", ""))
        self.totals.mined_tons += 1

    def _on_CargoTransfer(self, ev: dict[str, Any]) -> None:
        for t in ev.get("Transfers") or []:
            key = _lower(t.get("Type", ""))
            n = int(t.get("Count") or 0)
            if t.get("Direction") == "toship":
                self._cargo_add(key, n, t.get("Type_Localised", ""))
            else:
                self._cargo_remove(key, n)

    # ------------------------------------------------------------------ missions
    def _on_MissionAccepted(self, ev: dict[str, Any]) -> None:
        mid = int(ev.get("MissionID") or 0)
        self.missions[mid] = Mission(
            mission_id=mid,
            name=ev.get("Name", ""),
            name_localised=ev.get("LocalisedName", ""),
            faction=ev.get("Faction", ""),
            accepted=_ts(ev),
            expiry=ev.get("Expiry", ""),
            reward=int(ev.get("Reward") or 0),
            influence=ev.get("Influence", ""),
            reputation=ev.get("Reputation", ""),
            wing=bool(ev.get("Wing", False)),
            destination_system=ev.get("DestinationSystem", ""),
            destination_station=ev.get("DestinationStation", ""),
            destination_settlement=ev.get("DestinationSettlement", ""),
            commodity=_lower(ev.get("Commodity", "")),
            commodity_localised=ev.get("Commodity_Localised", ""),
            count=int(ev.get("Count") or 0),
            target=ev.get("Target", ""),
            target_type=ev.get("TargetType", ""),
            target_faction=ev.get("TargetFaction", ""),
            kill_count=int(ev.get("KillCount") or 0),
            passenger_count=int(ev.get("PassengerCount") or 0),
            passenger_vips=bool(ev.get("PassengerVIPs", False)),
            passenger_wanted=bool(ev.get("PassengerWanted", False)),
            passenger_type=ev.get("PassengerType", ""),
        )

    def _on_MissionRedirected(self, ev: dict[str, Any]) -> None:
        m = self.missions.get(int(ev.get("MissionID") or 0))
        if m:
            m.destination_system = ev.get("NewDestinationSystem", m.destination_system)
            m.destination_station = ev.get("NewDestinationStation", m.destination_station)

    def _on_MissionCompleted(self, ev: dict[str, Any]) -> None:
        mid = int(ev.get("MissionID") or 0)
        self.missions.pop(mid, None)
        self.totals.missions_completed += 1
        self.credits += int(ev.get("Reward") or 0)
        for m in ev.get("MaterialsReward") or []:
            self.materials.add(m.get("Category", ""), m.get("Name", ""), int(m.get("Count") or 0),
                               m.get("Name_Localised", ""))
        for c in ev.get("CommodityReward") or []:
            self._cargo_add(_lower(c.get("Name", "")), int(c.get("Count") or 0), c.get("Name_Localised", ""))

    def _on_MissionFailed(self, ev: dict[str, Any]) -> None:
        self.missions.pop(int(ev.get("MissionID") or 0), None)

    def _on_MissionAbandoned(self, ev: dict[str, Any]) -> None:
        self.missions.pop(int(ev.get("MissionID") or 0), None)

    def _on_Missions(self, ev: dict[str, Any]) -> None:
        active = {int(m.get("MissionID") or 0) for m in ev.get("Active") or []}
        for mid in list(self.missions):
            if mid not in active:
                del self.missions[mid]
        for m in ev.get("Active") or []:
            mid = int(m.get("MissionID") or 0)
            if mid not in self.missions:
                self.missions[mid] = Mission(mission_id=mid, name=m.get("Name", ""), accepted=_ts(ev))
            expires = m.get("Expires")
            if isinstance(expires, (int, float)) and expires > 0 and not self.missions[mid].expiry:
                try:
                    base = datetime.strptime(_ts(ev), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
                    self.missions[mid].expiry = (
                        datetime.fromtimestamp(base.timestamp() + expires, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
                    )
                except ValueError:
                    pass

    # ------------------------------------------------------------------ combat and money
    def _on_Bounty(self, ev: dict[str, Any]) -> None:
        rewards = ev.get("Rewards")
        if rewards:
            for r in rewards:
                f = r.get("Faction", "")
                self.unclaimed_bounties[f] = self.unclaimed_bounties.get(f, 0) + int(r.get("Reward") or 0)
                self.totals.bounties_earned += int(r.get("Reward") or 0)
        elif ev.get("Faction"):
            f = ev["Faction"]
            self.unclaimed_bounties[f] = self.unclaimed_bounties.get(f, 0) + int(ev.get("Reward") or 0)
            self.totals.bounties_earned += int(ev.get("Reward") or 0)

    def _on_FactionKillBond(self, ev: dict[str, Any]) -> None:
        f = ev.get("AwardingFaction", "")
        self.unclaimed_bonds[f] = self.unclaimed_bonds.get(f, 0) + int(ev.get("Reward") or 0)
        self.totals.bonds_earned += int(ev.get("Reward") or 0)

    def _on_RedeemVoucher(self, ev: dict[str, Any]) -> None:
        kind = ev.get("Type", "")
        amount = int(ev.get("Amount") or 0)
        pct = float(ev.get("BrokerPercentage") or 0.0)
        self.credits += int(amount * (1 - pct / 100.0))
        target = self.unclaimed_bounties if kind == "bounty" else self.unclaimed_bonds
        if ev.get("Factions"):
            for f in ev["Factions"]:
                target.pop(f.get("Faction", ""), None)
        elif ev.get("Faction"):
            target.pop(ev["Faction"], None)
        elif kind in ("bounty", "CombatBond"):
            target.clear()

    def _on_PayFines(self, ev: dict[str, Any]) -> None:
        self.credits -= int(ev.get("Amount") or 0)

    def _on_PayBounties(self, ev: dict[str, Any]) -> None:
        self.credits -= int(ev.get("Amount") or 0)
        ship = int(ev.get("ShipID") if ev.get("ShipID") is not None else self.current_ship_id or 0)
        faction = str(ev.get("Faction_Localised") or ev.get("Faction") or "")
        # Without a faction the payment covers every bounty on that ship.
        self.bounties = [b for b in self.bounties if b["ship_id"] != ship or (faction and b["faction"] != faction)]

    def _on_CommitCrime(self, ev: dict[str, Any]) -> None:
        amount = int(ev.get("Bounty") or 0)
        if not amount:
            return
        faction = str(ev.get("Faction") or "")
        ship = int(self.current_ship_id or 0)
        for b in self.bounties:
            if b["faction"] == faction and b["ship_id"] == ship:
                b["amount"] += amount
                b["at"] = _ts(ev)
                return
        self.bounties.append({"faction": faction, "amount": amount, "ship_id": ship, "system": self.location.system, "at": _ts(ev)})

    # ------------------------------------------------------------------ exploration
    def _on_FSSSignalDiscovered(self, ev: dict[str, Any]) -> None:
        addr = int(ev.get("SystemAddress") or 0)
        if addr and self.bodies_system_address and addr != self.bodies_system_address:
            return
        sig = signal_row(ev)
        if not any(s["name"] == sig["name"] and s["uss"] == sig["uss"] and s["faction"] == sig["faction"] for s in self.system_signals):
            self.system_signals.append(sig)

    def _on_FSSDiscoveryScan(self, ev: dict[str, Any]) -> None:
        self.system_body_count = int(ev.get("BodyCount") or 0)

    def _on_FSSAllBodiesFound(self, ev: dict[str, Any]) -> None:
        self.system_bodies_found = True
        self.system_body_count = int(ev.get("Count") or self.system_body_count)

    def _on_Scan(self, ev: dict[str, Any]) -> None:
        addr = int(ev.get("SystemAddress") or 0)
        if addr and addr != self.bodies_system_address:
            self.bodies = {}
            self.bodies_system_address = addr
        bid = int(ev.get("BodyID") or 0)
        body = self.bodies.get(bid) or Body(body_name=ev.get("BodyName", ""), body_id=bid)
        body.scan_type = ev.get("ScanType", "")
        body.star_type = ev.get("StarType", "")
        body.planet_class = ev.get("PlanetClass", "")
        body.terraform_state = ev.get("TerraformState", "")
        body.atmosphere = ev.get("Atmosphere", "")
        body.atmosphere_type = ev.get("AtmosphereType", "")
        body.volcanism = ev.get("Volcanism", "")
        body.landable = bool(ev.get("Landable", False))
        body.distance_ls = float(ev.get("DistanceFromArrivalLS") or 0.0)
        body.mass_em = float(ev.get("MassEM") or 0.0)
        body.stellar_mass = float(ev.get("StellarMass") or 0.0)
        body.radius = float(ev.get("Radius") or 0.0)
        body.surface_gravity = float(ev.get("SurfaceGravity") or 0.0)
        body.surface_temperature = float(ev.get("SurfaceTemperature") or 0.0)
        body.surface_pressure = float(ev.get("SurfacePressure") or 0.0)
        body.was_discovered = bool(ev.get("WasDiscovered", True))
        body.was_mapped = bool(ev.get("WasMapped", True))
        body.materials = {_lower(m.get("Name")): float(m.get("Percent") or 0) for m in ev.get("Materials") or []}
        body.atmosphere_composition = {str(a.get("Name")): float(a.get("Percent") or 0) for a in ev.get("AtmosphereComposition") or []}
        body.parents = [{str(k): int(v) for k, v in p.items()} for p in ev.get("Parents") or [] if isinstance(p, dict)]
        if "WasFootfalled" in ev:
            body.was_footfalled = bool(ev["WasFootfalled"])
        body.rings = list(ev.get("Rings") or [])
        body.reserve_level = ev.get("ReserveLevel", "")
        body.eccentricity = float(ev.get("Eccentricity") or 0.0)
        body.rotation_period = float(ev.get("RotationPeriod") or 0.0)
        body.orbital_period = float(ev.get("OrbitalPeriod") or 0.0)
        body.tidal_lock = bool(ev.get("TidalLock", False))
        body.semi_major_axis = float(ev.get("SemiMajorAxis") or 0.0)
        is_new = bid not in self.bodies
        self.bodies[bid] = body
        if is_new and ev.get("ScanType") != "NavBeaconDetail":
            self.totals.bodies_scanned += 1
            if not body.was_discovered:
                self.totals.first_discoveries += 1
            pc = body.planet_class
            if pc == "Earthlike body":
                self.totals.earth_likes_found += 1
            elif pc == "Water world":
                self.totals.water_worlds_found += 1
            elif pc == "Ammonia world":
                self.totals.ammonia_worlds_found += 1
        sysname = ev.get("StarSystem") or self.location.system
        if sysname and sysname not in self.unsold_exploration_systems and ev.get("ScanType") != "NavBeaconDetail":
            self.unsold_exploration_systems.append(sysname)
        # Navigation beacon scans are not yours to sell, and belt clusters pay nothing.
        if ev.get("ScanType") not in ("NavBeaconDetail", "NavBeacon") and (body.star_type or body.planet_class):
            key = f"{addr or self.bodies_system_address}:{bid}"
            prev = self.unsold_exploration.get(key, {})
            self.unsold_exploration[key] = {
                "system": sysname, "body": body.body_name, "star": body.star_type, "planet": body.planet_class,
                "terraform": body.terraform_state, "mass": body.stellar_mass if body.star_type else body.mass_em,
                "discovered": body.was_discovered, "mapped_before": body.was_mapped, "distance_ls": round(body.distance_ls),
                "mapped": bool(prev.get("mapped") or body.mapped_by_me), "efficient": bool(prev.get("efficient") or body.mapped_efficiently),
                "timestamp": _ts(ev),
            }

    def _on_SAAScanComplete(self, ev: dict[str, Any]) -> None:
        bid = int(ev.get("BodyID") or 0)
        body = self.bodies.get(bid) or Body(body_name=ev.get("BodyName", ""), body_id=bid)
        if not body.mapped_by_me:
            self.totals.bodies_mapped += 1
            if not body.was_mapped:
                self.totals.first_mapped += 1
        body.mapped_by_me = True
        probes, target = ev.get("ProbesUsed"), ev.get("EfficiencyTarget")
        if probes is not None and target is not None and int(probes) <= int(target):
            body.mapped_efficiently = True
        self.bodies[bid] = body
        key = f"{int(ev.get('SystemAddress') or self.bodies_system_address)}:{bid}"
        if key in self.unsold_exploration:
            self.unsold_exploration[key]["mapped"] = True
            self.unsold_exploration[key]["efficient"] = self.unsold_exploration[key].get("efficient") or body.mapped_efficiently

    def _on_CodexEntry(self, ev: dict[str, Any]) -> None:
        name = str(ev.get("Name", ""))
        if not name:
            return
        region = str(ev.get("Region_Localised") or ev.get("Region") or "")
        key = f"{name}|{region}"
        if key not in self.codex:
            self.codex[key] = {
                "name": name, "label": ev.get("Name_Localised") or name, "category": ev.get("Category_Localised") or ev.get("Category", ""),
                "subcategory": ev.get("SubCategory_Localised") or ev.get("SubCategory", ""), "region": region,
                "system": ev.get("System", ""), "at": _ts(ev), "new": bool(ev.get("IsNewEntry")),
            }
        if "Biology" in str(ev.get("Category", "")) and name.startswith("$Codex_Ent_"):
            rec = self.species_logged.setdefault(_species_base(name), {"first_at": _ts(ev), "system": ev.get("System", "")})
            rec["seen"] = True

    def _on_SAASignalsFound(self, ev: dict[str, Any]) -> None:
        bid = int(ev.get("BodyID") or 0)
        body = self.bodies.get(bid) or Body(body_name=ev.get("BodyName", ""), body_id=bid)
        name = str(ev.get("BodyName", ""))
        signals = {}
        for s in ev.get("Signals") or []:
            label = s.get("Type_Localised") or s.get("Type", "")
            signals[label] = int(s.get("Count") or 0)
            if s.get("Type") == BIO_SIGNAL:
                body.bio_signals = int(s.get("Count") or 0)
        if " Ring" in name:  # a ring scan lists hotspots per commodity
            body.hotspots = signals
        else:
            body.signals.update(signals)
        body.genuses = [g.get("Genus_Localised") or g.get("Genus", "") for g in ev.get("Genuses") or []]
        body.genus_symbols = [str(g.get("Genus", "")) for g in ev.get("Genuses") or [] if g.get("Genus")]
        self.bodies[bid] = body

    def _on_FSSBodySignals(self, ev: dict[str, Any]) -> None:
        bid = int(ev.get("BodyID") or 0)
        body = self.bodies.get(bid) or Body(body_name=ev.get("BodyName", ""), body_id=bid)
        for s in ev.get("Signals") or []:
            label = s.get("Type_Localised") or s.get("Type", "")
            body.signals[label] = int(s.get("Count") or 0)
            if s.get("Type") == BIO_SIGNAL:
                body.bio_signals = int(s.get("Count") or 0)
        self.bodies[bid] = body

    def _sample_position(self, ev: dict[str, Any]) -> list[float] | None:
        """Where the sample was taken, from Status.json, only when its timestamp is the event's own: in a
        replay the Status on hand is today's, not the one at the time."""
        st = self.status
        if st.get("Latitude") is None or not st.get("PlanetRadius"):
            return None
        try:
            gap = abs((datetime.fromisoformat(str(st.get("timestamp", "")).replace("Z", "+00:00"))
                       - datetime.fromisoformat(_ts(ev).replace("Z", "+00:00"))).total_seconds())
        except ValueError:
            return None
        if gap > 30:
            return None
        return [float(st["Latitude"]), float(st["Longitude"]), float(st["PlanetRadius"])]

    def _on_ScanOrganic(self, ev: dict[str, Any]) -> None:
        bid = int(ev.get("Body") or 0)
        body = self.bodies.get(bid) or Body(body_name="", body_id=bid)
        species = ev.get("Species_Localised") or ev.get("Species", "")
        variant = ev.get("Variant_Localised") or ev.get("Variant", "")
        key = variant or species
        stage = {"Log": 1, "Sample": 2, "Analyse": 3}.get(ev.get("ScanType", ""), 0)
        prev = body.organic_scanned.get(key, 0)
        body.organic_scanned[key] = max(prev, stage)
        self.bodies[bid] = body
        self.totals.organic_samples += 1
        symbol = str(ev.get("Species", ""))
        cur = self.organic_current
        same = cur.get("species_symbol") == symbol and cur.get("body_id") == bid and cur.get("system_address") == int(ev.get("SystemAddress") or 0)
        if stage == 1 or not same:
            cur = self.organic_current = {
                "system": self.location.system, "system_address": int(ev.get("SystemAddress") or 0),
                "body": body.body_name or self.location.body, "body_id": bid,
                "genus_symbol": str(ev.get("Genus", "")), "genus": ev.get("Genus_Localised") or ev.get("Genus", ""),
                "species_symbol": symbol, "species": species, "variant": variant, "samples": [],
            }
        cur["stage"] = stage
        cur["samples"] = list(cur.get("samples") or []) + [self._sample_position(ev)]
        if stage == 3:
            self.totals.organic_species_logged += 1
            if symbol:
                rec = self.species_logged.setdefault(_species_base(symbol), {"first_at": _ts(ev), "system": self.location.system})
                rec["analysed"] = True
            self.unsold_organic.append({
                "system": self.location.system,
                "system_address": int(ev.get("SystemAddress") or 0),
                "body": body.body_name or self.location.body,
                "body_id": bid,
                "genus": ev.get("Genus_Localised") or ev.get("Genus", ""),
                "genus_symbol": str(ev.get("Genus", "")),
                "species": species,
                "species_symbol": symbol,
                "variant": variant,
                "first_footfall": None if body.was_footfalled is None else not body.was_footfalled,
                "timestamp": _ts(ev),
            })
            self.organic_current = {}

    def _on_SellOrganicData(self, ev: dict[str, Any]) -> None:
        total = 0
        for b in ev.get("BioData") or []:
            total += int(b.get("Value") or 0) + int(b.get("Bonus") or 0)
        self.credits += total
        self.totals.organic_sold += total
        self.unsold_organic = []

    def _on_MultiSellExplorationData(self, ev: dict[str, Any]) -> None:
        earned = int(ev.get("TotalEarnings") or 0)
        self.credits += earned
        self.totals.exploration_sold += earned
        sold = {d.get("SystemName") for d in ev.get("Discovered") or []}
        self.unsold_exploration_systems = [s for s in self.unsold_exploration_systems if s not in sold]
        self.unsold_exploration = {k: v for k, v in self.unsold_exploration.items() if v.get("system") not in sold}

    def _on_SellExplorationData(self, ev: dict[str, Any]) -> None:
        earned = int(ev.get("TotalEarnings") or 0)
        self.credits += earned
        self.totals.exploration_sold += earned
        sold = set(ev.get("Systems") or [])
        self.unsold_exploration_systems = [s for s in self.unsold_exploration_systems if s not in sold]
        self.unsold_exploration = {k: v for k, v in self.unsold_exploration.items() if v.get("system") not in sold}

    # ------------------------------------------------------------------ odyssey
    def _set_locker(self, ev: dict[str, Any]) -> None:
        o = self.odyssey

        def bucket(items: Any) -> dict[str, int]:
            out: dict[str, int] = {}
            for i in items or []:
                key = _lower(i.get("Name", ""))
                out[key] = out.get(key, 0) + int(i.get("Count") or 0)
                if i.get("Name_Localised"):
                    o.locker_names[key] = i["Name_Localised"]
            return out

        if "Items" in ev:
            o.locker_items = bucket(ev.get("Items"))
        if "Components" in ev:
            o.locker_components = bucket(ev.get("Components"))
        if "Consumables" in ev:
            o.locker_consumables = bucket(ev.get("Consumables"))
        if "Data" in ev:
            o.locker_data = bucket(ev.get("Data"))

    def _on_ShipLocker(self, ev: dict[str, Any]) -> None:
        if any(k in ev for k in ("Items", "Components", "Consumables", "Data")):
            self._set_locker(ev)

    def _on_SuitLoadout(self, ev: dict[str, Any]) -> None:
        lid = int(ev.get("LoadoutID") or 0)
        self.odyssey.suit_loadouts[lid] = SuitLoadout(
            loadout_id=lid,
            loadout_name=ev.get("LoadoutName", ""),
            suit_id=int(ev.get("SuitID") or 0),
            suit_name=_lower(ev.get("SuitName", "")),
            suit_name_localised=ev.get("SuitName_Localised", ""),
            suit_mods=list(ev.get("SuitMods") or []),
            modules=list(ev.get("Modules") or []),
        )
        self.odyssey.current_suit_loadout = lid
        self.odyssey.suits_owned[int(ev.get("SuitID") or 0)] = ev.get("SuitName_Localised") or _lower(ev.get("SuitName", ""))

    def _on_SwitchSuitLoadout(self, ev: dict[str, Any]) -> None:
        self._on_SuitLoadout(ev)

    def _on_CreateSuitLoadout(self, ev: dict[str, Any]) -> None:
        self._on_SuitLoadout(ev)

    def _on_BuySuit(self, ev: dict[str, Any]) -> None:
        self.odyssey.suits_owned[int(ev.get("SuitID") or 0)] = ev.get("Name_Localised") or _lower(ev.get("Name", ""))
        self.credits -= int(ev.get("Price") or 0)

    def _on_SellSuit(self, ev: dict[str, Any]) -> None:
        self.odyssey.suits_owned.pop(int(ev.get("SuitID") or 0), None)
        self.credits += int(ev.get("Price") or 0)

    def _on_BuyWeapon(self, ev: dict[str, Any]) -> None:
        self.odyssey.weapons_owned[int(ev.get("SuitModuleID") or 0)] = ev.get("Name_Localised") or _lower(ev.get("Name", ""))
        self.credits -= int(ev.get("Price") or 0)

    def _on_SellWeapon(self, ev: dict[str, Any]) -> None:
        self.odyssey.weapons_owned.pop(int(ev.get("SuitModuleID") or 0), None)
        self.credits += int(ev.get("Price") or 0)

    # ------------------------------------------------------------------ fleet carrier
    def _on_CarrierStats(self, ev: dict[str, Any]) -> None:
        self.carrier = {k: v for k, v in ev.items() if k not in ("event", "timestamp")}

    def _on_CarrierBuy(self, ev: dict[str, Any]) -> None:
        self.carrier = {"CarrierID": ev.get("CarrierID"), "Callsign": ev.get("Callsign"),
                        "Location": ev.get("Location"), "Price": ev.get("Price")}

    def _on_CarrierJumpRequest(self, ev: dict[str, Any]) -> None:
        self.carrier_jump = {"system": ev.get("SystemName") or "", "body": ev.get("Body") or "", "departure": ev.get("DepartureTime") or ""}

    def _on_CarrierJumpCancelled(self, ev: dict[str, Any]) -> None:
        self.carrier_jump = {}

    def _on_CarrierLocation(self, ev: dict[str, Any]) -> None:
        self.carrier["Location"] = ev.get("StarSystem")
        self.carrier["BodyID"] = ev.get("BodyID")
