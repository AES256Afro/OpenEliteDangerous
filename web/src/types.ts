// Mirrors src/openelite/journal/state.py. Keep the two in step.

export interface Engineering {
  engineer: string
  engineer_id: number
  blueprint_name: string
  blueprint_id: number
  level: number
  quality: number
  experimental_effect: string
  experimental_effect_localised: string
  modifiers: { Label: string; Value: number; OriginalValue?: number; LessIsGood?: number }[]
}

export interface ShipModule {
  slot: string
  item: string
  on: boolean
  priority: number
  health: number
  value: number
  ammo_in_clip: number | null
  ammo_in_hopper: number | null
  engineering: Engineering | null
  item_name?: string
}

export interface Ship {
  ship_id: number
  ship_type: string
  ship_type_localised: string
  name: string
  ident: string
  hull_value: number
  modules_value: number
  rebuy: number
  hull_health: number
  unladen_mass: number
  cargo_capacity: number
  max_jump_range: number
  fuel_main: number
  fuel_reserve: number
  hot: boolean
  modules: ShipModule[]
  stored_system: string
  stored_station: string
  stored_market_id: number
  in_transit: boolean
  value: number
  last_seen: string
  display_name?: string
}

export interface StoredModule {
  name: string
  name_localised: string
  storage_slot: number
  system: string
  market_id: number
  buy_price: number
  hot: boolean
  engineer_modifications: string
  level: number
  quality: number
  in_transit: boolean
}

export interface EngineerStatus {
  engineer: string
  engineer_id: number
  progress: 'Known' | 'Invited' | 'Unlocked' | string
  rank: number
  rank_progress: number
}

export interface Materials {
  raw: Record<string, number>
  manufactured: Record<string, number>
  encoded: Record<string, number>
  names: Record<string, string>
}

export interface Location {
  system: string
  system_address: number
  star_pos: number[]
  body: string
  body_id: number
  body_type: string
  station: string
  station_type: string
  market_id: number
  docked: boolean
  landed: boolean
  on_foot: boolean
  in_srv: boolean
  in_supercruise: boolean
  in_taxi: boolean
  allegiance: string
  economy: string
  second_economy: string
  government: string
  security: string
  population: number
  controlling_faction: string
  controlling_faction_state: string
  controlling_power: string
  powerplay_state: string
  powers: string[]
  factions: Record<string, unknown>[]
  conflicts: Record<string, unknown>[]
  thargoid_war: Record<string, unknown>
  station_services: string[]
  station_economy: string
  station_faction: string
  landing_pads: Record<string, number>
  dist_from_star_ls: number
  latitude: number | null
  longitude: number | null
}

export interface Mission {
  mission_id: number
  name: string
  name_localised: string
  faction: string
  accepted: string
  expiry: string
  reward: number
  influence: string
  reputation: string
  wing: boolean
  destination_system: string
  destination_station: string
  destination_settlement: string
  commodity: string
  commodity_localised: string
  count: number
  target: string
  target_type: string
  target_faction: string
  kill_count: number
  passenger_count: number
  passenger_vips: boolean
  passenger_wanted: boolean
  passenger_type: string
  status: string
}

export interface Body {
  body_name: string
  body_id: number
  scan_type: string
  star_type: string
  planet_class: string
  terraform_state: string
  atmosphere: string
  atmosphere_type: string
  volcanism: string
  landable: boolean
  distance_ls: number
  mass_em: number
  radius: number
  surface_gravity: number
  surface_temperature: number
  surface_pressure: number
  was_discovered: boolean
  was_mapped: boolean
  mapped_by_me: boolean
  materials: Record<string, number>
  rings: Record<string, unknown>[]
  reserve_level: string
  signals: Record<string, number>
  genuses: string[]
  hotspots: Record<string, number>
  organic_scanned: Record<string, number>
}

export interface SystemVisit {
  name: string
  system_address: number
  star_pos: number[]
  first_visit: string
  last_visit: string
  visits: number
  allegiance: string
  population: number
}

export interface Powerplay {
  power: string
  rank: number
  merits: number
  time_pledged: number
}

export interface SuitLoadout {
  loadout_id: number
  loadout_name: string
  suit_id: number
  suit_name: string
  suit_name_localised: string
  suit_mods: string[]
  modules: Record<string, unknown>[]
}

export interface Odyssey {
  suit_loadouts: Record<string, SuitLoadout>
  current_suit_loadout: number
  suits_owned: Record<string, string>
  weapons_owned: Record<string, string>
  locker_items: Record<string, number>
  locker_components: Record<string, number>
  locker_consumables: Record<string, number>
  locker_data: Record<string, number>
  locker_names: Record<string, string>
}

export interface Session {
  game_version: string
  build: string
  language: string
  odyssey: boolean
  horizons: boolean
  game_mode: string
  started: string
  last_event_time: string
  last_event_name: string
  events: number
  running: boolean
}

export interface Totals {
  jumps: number
  distance_ly: number
  bodies_scanned: number
  bodies_mapped: number
  first_discoveries: number
  first_mapped: number
  earth_likes_found: number
  water_worlds_found: number
  ammonia_worlds_found: number
  organic_species_logged: number
  organic_samples: number
  bounties_earned: number
  bonds_earned: number
  exploration_sold: number
  organic_sold: number
  mined_tons: number
  traded_profit: number
  missions_completed: number
  deaths: number
  interdictions: number
  engineer_crafts: number
  materials_collected: number
}

export interface Display {
  ranks: Record<string, string>
  ships: Record<string, string>
  suits: Record<string, string>
}

export interface CommanderState {
  version: number
  commander: string
  fid: string
  credits: number
  loan: number
  session: Session
  ranks: Record<string, number>
  progress: Record<string, number>
  reputation: Record<string, number>
  location: Location
  current_ship_id: number | null
  ships: Record<string, Ship>
  stored_modules: StoredModule[]
  materials: Materials
  cargo: Record<string, number>
  cargo_names: Record<string, string>
  cargo_stolen: Record<string, number>
  engineers: Record<string, EngineerStatus>
  missions: Record<string, Mission>
  visited: Record<string, SystemVisit>
  bodies: Record<string, Body>
  bodies_system_address: number
  system_body_count: number
  system_bodies_found: boolean
  nav_route: { StarSystem: string; StarPos: number[]; StarClass: string }[]
  unclaimed_bounties: Record<string, number>
  unclaimed_bonds: Record<string, number>
  unsold_exploration_systems: string[]
  unsold_organic: Record<string, string>[]
  powerplay: Powerplay
  odyssey: Odyssey
  totals: Totals
  fuel_level: number
  fuel_capacity: number
  legal_state: string
  status_flags: number
  status_flags2: number
  status: Record<string, unknown>
  community_goals: Record<string, unknown>[]
  carrier: Record<string, unknown>
  engineer_crafts: Record<string, unknown>[]
  display: Display
}

export interface JournalStatus {
  dir: string
  found: boolean
  files: number
  newest: string
  newest_mtime: number
  replay_done: boolean
  replayed_files: number
  replay_error: string
  version: number
  last_poll: number
  game_running: boolean
  last_event_time: string
  last_event_name: string
}

export interface Settings {
  journal_dir: string
  look: 'cockpit' | 'chart' | 'paper'
  comfort_mode: boolean
  text_size: number
  inara: { enabled: boolean; commander_name: string }
  edsm: { enabled: boolean; commander_name: string }
  capi: { enabled: boolean; client_id: string; redirect_port: number }
  eddn: { enabled: boolean }
  ai: { provider: string; base_url: string; model: string }
  alerts: { enabled: boolean; min_severity: 'info' | 'warn' | 'danger'; voice: boolean; voice_min_severity: 'info' | 'warn' | 'danger'; voice_rate: number }
  first_run_done: boolean
}

export interface SettingsResponse {
  settings: Settings
  secrets_present: Record<string, boolean>
  data_home: string
  journal_dir_detected: string
}

export interface Alert {
  key: string
  severity: 'info' | 'warn' | 'danger'
  title: string
  detail: string
  speak: string
  at: number
  event: string
}

export interface EddnStatus {
  enabled: boolean
  gateway: string
  pending: number
  retrying: number
  sent: number
  rejected: number
  failed: number
  last_sent_at: number
  last_error: string
  history: { at: number; schema: string; label: string; ok: boolean; error?: string }[]
  dropped: string[]
  software: { name: string; version: string }
}
