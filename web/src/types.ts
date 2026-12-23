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
  capi: { enabled: boolean; client_id: string; redirect_uri: string; redirect_port: number }
  eddn: { enabled: boolean }
  ai: { provider: string; base_url: string; model: string; sections: string[] }
  alerts: { enabled: boolean; min_severity: 'info' | 'warn' | 'danger'; voice: boolean; voice_min_severity: 'info' | 'warn' | 'danger'; voice_rate: number; bgs_tick: boolean; hazard_lookup: boolean; off: string[]; quiet: string[]; quiet_on_foot: boolean; quiet_mining: boolean; lines: Record<string, string> }
  first_run_done: boolean
  update_check: boolean
  offline_bubble: boolean
}

export interface CommunityGoal {
  id: number
  title: string
  system: string
  station: string
  activity: string
  objective: string
  bulletin: string
  commodities: string
  qty: number
  target: number
  pct: number | null
  expiry: string
  seconds_left: number | null
  joined: boolean
  distance_ly: number | null
  contribution?: number
  band?: number
  tier?: number
  top_tier?: number
  bonus?: number
  contributors?: number
  top_rank?: boolean
  top_size?: number
  complete?: boolean
}

export interface CommunityGoalsView {
  goals: CommunityGoal[]
  fetched_at: number | null
  error: string
}

export interface UpdateInfo {
  current: string
  latest: string
  url: string
  published: string
  newer: boolean
  error?: string
}

export interface BubbleInfo {
  systems: number
  built: string
  source_date: string
  source: string
  path: string
  packaged: boolean
}

export interface AppInfo {
  version: string
  shell: { mode: 'window' | 'browser' | 'server'; reason: string }
  update: UpdateInfo | null
}

export interface FeedsStatus {
  server: { status: string; message: string; at: number; error: string }
  tick: string | null
  galnet_new: number
  update: UpdateInfo | null
  bubble: { enabled: boolean; info: BubbleInfo | null; status: { state: string; error: string; at: number } }
}

export interface AlertRule {
  key: string
  group: string
  label: string
  on: boolean
  mode: 'spoken' | 'shown' | 'off'
  line: string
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

export interface ActivityCheck {
  name: string
  why: string
  have: boolean | null
  buy?: { label: string; view: string } | null
}

export interface ComfortCheck {
  key: string
  name: string
  what: string
  cost: number
  slot: string
  have: boolean | null
}

export interface ActivityShipCard {
  ship_id: number
  name: string
  display_name: string
  ship_type: string
  tier: string | null
  is_current: boolean
  in_transit: boolean
  where: string
  value: number
  jump: number
  cargo: number
  loadout_known: boolean
  modules: ActivityCheck[]
  missing: string[]
  comfort: ComfortCheck[]
  comfort_missing: string[]
  fit: number
  links: { ship: string; engineering: string }
}

export interface RankNeed {
  track: string
  name: string
  have: string
  met: boolean
  path?: string
}

export interface ShipyardHit {
  station: string
  system: string
  distance_ly: number
  distance_ls: number
  type: string
  large_pads: number
  price: number | null
  updated: string
}

export interface BuySuggestion {
  symbol: string
  name: string
  maker: string
  size: string
  tier: string
  note: string
  hull_cost: number
  build: [number, number] | null
  sco: boolean
  available: string
  kb_note: string
  rank: RankNeed | null
  affordable_hull: boolean
  affordable_build: boolean
  credits: number
  where: ShipyardHit[]
  where_error: string
  links: { name: string; url: string }[]
}

export interface TierRow {
  tier: string
  symbol: string
  name: string
  maker: string
  size: string
  hull_cost: number
  build: [number, number] | null
  note: string
  sco: boolean
  available: string
  rank: RankNeed | null
  owned: boolean
  owned_ship_id: number | null
}

export interface NearTarget {
  kind: string
  title: string
  detail: string
  view?: string
  link?: string
  body?: string
  distance_text?: string
}

export interface ActivitySystem {
  name: string
  here: boolean
  security: string
  population: number
  controlling_faction: string
  source: string
}

export interface ActivityCard {
  key: string
  title: string
  short: string
  group: string
  tag: string
  needs_ok: boolean
  needs_text: string
  pick: { ship_id: number; name: string; display_name: string; tier: string | null; missing: string[]; is_current: boolean; loadout_known: boolean } | null
  buy: { name: string; hull_cost: number; affordable_hull: boolean } | null
  near_count: number
  near_top: string
  income: { text?: string; verified?: boolean }
}

export interface ActivitiesIndex {
  system: ActivitySystem
  activities: ActivityCard[]
  hge_here: { faction: string; materials: string }[]
  materials_near: { kind: string; name: string; system: string; detail: string; distance: number; view: string }[]
  groups: { key: string; title: string }[]
}

export interface ActivityTable {
  title: string
  columns: string[]
  rows: string[][]
}

export interface ActivityDetail {
  key: string
  title: string
  short: string
  group: string
  tag: string
  what: string
  relaxed: string
  progress: string
  needs: { odyssey?: boolean }
  engineering_role: string
  weapons?: { name: string; damage: string; for: string }[]
  suits?: { symbol: string; name: string; why: string }[]
  engineering: string[]
  bring: string[]
  steps: string[]
  tips: string[]
  dangers: string[]
  income: { text?: string; verified?: boolean }
  tables?: ActivityTable[]
  tools: { name: string; url: string; what: string }[]
  sources: string[]
  system: ActivitySystem
  requirements: { name: string; kind?: string; met: boolean | null; detail: string; path?: string }[]
  your_ships: ActivityShipCard[]
  pick: ActivityShipCard | null
  buy: BuySuggestion[]
  tiers: TierRow[]
  near: NearTarget[]
  comfort_kit: ComfortCheck[]
  module_checks: ActivityCheck[]
  story_options: { kind: string; title: string; why: string; payoff: string; for: string; note: string }[]
  tier_meanings: Record<string, string>
}

export interface LoadoutShip {
  ship_id: number
  label: string
  display_name: string
  ship_type: string
  known: boolean
  is_current: boolean
}

export interface SavedBuild {
  id: number
  name: string
  ship: string
  ship_display: string
  source: string
  modules: number
  engineered: number
  note: string
  added_at: number
}

export interface LoadoutsSummary {
  credits: number
  ships: LoadoutShip[]
  builds: SavedBuild[]
  fits: { key: string; title: string; group: string; tiers: (TierRow & { affordable_hull: boolean; affordable_build: boolean })[] }[]
  how_to_get_a_build: string
}

export interface LoadoutExport {
  ship_id: number
  label: string
  display_name: string
  known: boolean
  modules: number
  loadout: Record<string, unknown>
  slef: unknown[]
  coriolis_url: string
  edsy_url: string
  filename: string
}

export interface BuildEngineering {
  BlueprintName: string
  Level: number
  Quality: number
  ExperimentalEffect: string
  Engineer: string
}

export interface CompareRow {
  slot: string
  slot_label: string
  wanted: string
  wanted_name: string
  have: string
  have_name: string
  status: 'same' | 'different' | 'missing' | 'extra'
  wanted_engineering: BuildEngineering | null
  have_engineering: BuildEngineering | null
  engineering_status: 'same' | 'needs' | 'spare' | 'none'
  cost: number
}

export interface BuildCompare {
  build_ship: string
  build_ship_name: string
  build_label: string
  source: string
  ship_id: number | null
  ship_label: string
  ship_type: string
  hull_matches: boolean
  loadout_known: boolean
  rows: CompareRow[]
  same: number
  to_buy: { slot: string; item: string; name: string; cost: number }[]
  cost_total: number
  unpriced: string[]
  to_engineer: { slot: string; item: string; name: string; blueprint: string; level: number; experimental: string }[]
  saved?: SavedBuild
  links?: { coriolis: string; edsy: string }
}

export interface Tip {
  id: string
  title: string
  text: string
  trigger: string
  watched: string[]
  live: boolean
  fired: number
  last: number | null
  activities: string[]
  sources: string[]
}

export interface Hazards {
  system: string
  bodies: { body: string; g: number; distance_ls: number; key: string; label: string; severity: 'info' | 'warn' | 'danger'; meaning: string; advice: string; raised: boolean; walk: boolean }[]
  landable: number
  stars: { star: string; kind: string; distance_ls: number; compact: string }[]
  record: { level: 'typical' | 'elevated' | 'high'; recent: boolean; deaths: number; arrivals: number; per_100: number; typical_per_100: number; deaths_week: number; arrivals_week: number } | null
  clues: string[]
  ship: string[]
  errors: string[]
  charted: boolean
  checklist: string[]
}

export interface TipsView {
  gravity_scale: { key: string; label: string; from_g: number; to_g: number | null; severity: 'info' | 'warn' | 'danger'; meaning: string; advice: string }[]
  now: { id: string; severity: 'info' | 'warn' | 'danger'; title: string; detail: string; view?: string }[]
  topics: { key: string; title: string; tips: Tip[] }[]
  comfort: { kit: { key: string; name: string; slot: string; cost: number; what: string }[]; examples: { hull: string; items: string; extra: string; note: string }[] }
  tip_count: number
  watched_count: number
  alerts_total: number
}

export interface SenderStatus {
  pending: number
  sent: number
  rejected: number
  failed: number
  last_sent_at: number
  last_error: string
  blocked: string
  next_try_in: number
  history: { at: number; label: string; ok: boolean; accepted: number; rejected: number; error: string; notes: string[] }[]
  enabled: boolean
  commander: string
  key: boolean
}

export interface CapiStatus {
  enabled: boolean
  client_id_set: boolean
  redirect_uri: string
  connected: boolean
  customer_id: string
  fid: string
  fid_match: boolean | null
  token_expires_in: number
  login_pending: boolean
  last_pull_at: number
  last_error: string
  last_result: {
    commander?: string
    credits?: number
    debt?: number
    docked?: boolean
    system?: string
    starport?: string
    ship_type?: string
    ship_name?: string
    ships?: number
    market_items?: number
    shipyard_ships?: number
    outfitting_modules?: number
    station_match?: boolean | null
    fid_match?: boolean | null
    carrier?: string
    pulled_at?: number
  }
  next_pull_in: number
  folder: string
}

export interface SyncStatus {
  edsm: SenderStatus & { discarded: number }
  inara: SenderStatus & { profile: { name?: string; url?: string; squadron?: string; role?: string } }
  capi: CapiStatus
  live_only: boolean
}

export interface BuilderSlot {
  slot: string
  section: 'core' | 'weapon' | 'utility' | 'internal' | 'pas'
  size: number
  label: string
  groups: string[] | null
  restricted?: string
  mvr?: boolean
}

export interface BuilderModule {
  symbol: string
  grp: string
  section: 'core' | 'weapon' | 'utility' | 'internal'
  class: number
  rating: string
  mount: string
  name: string
  cost: number
  mass: number
  power: number
  ships: string[]
  stats: Record<string, number>
}

export interface BuilderCatalog {
  modules: BuilderModule[]
  groups: { grp: string; label: string; section: string; count: number }[]
}

export interface FitModule {
  slot: string
  item: string
  engineering?: (Record<string, unknown> & { BlueprintName?: string; Level?: number; ExperimentalEffect?: string; ExperimentalEffect_Localised?: string }) | null
}

export interface BuilderStats {
  known: boolean
  ship: string
  ship_display: string
  hull?: { cost: number; mass: number; shield: number; armour: number; speed: number; boost: number; reserve: number; pad: string; sco: boolean; maker: string }
  cost?: { hull: number; modules: number; total: number; rebuy: number; unpriced: string[] }
  mass?: { unladen: number; fuel: number; cargo: number; laden: number; offset: number }
  fuel?: { main: number; total: number; reserve: number }
  cargo?: number
  passengers?: number
  power?: { available: number; retracted: number; deployed: number }
  jump?: { unladen: number; laden: number; full_tank: number; fuel_per_jump: number }
  jump_boost?: number
  shield?: number
  armour?: number
  speed?: { top: number; boost: number; can_boost: boolean }
  warnings: { tone: 'warn' | 'bad'; text: string }[]
  comfort?: { key: string; name: string; have: boolean; what: string; slot: string; add: { slot: string; item: string; label: string } | null }[]
  unknown?: string[]
}

export interface BuilderExport {
  loadout: Record<string, unknown>
  slef: unknown[]
  coriolis_url: string
  edsy_url: string
}

export interface BuilderStart {
  ship: string
  ship_display: string
  name: string
  source: { kind: 'ship' | 'hull' | 'build'; label: string; ship_id?: number }
  layout: BuilderSlot[]
  armour: { symbol: string; name: string; cost: number; mass: number; hullboost: number }[]
  modules: FitModule[]
  stats: BuilderStats
  calibration: { mass_offset: number; journal_mass?: number; journal_jump?: number; journal_rebuy?: number }
  export: BuilderExport
}

export interface BuilderHull {
  symbol: string
  name: string
  maker: string
  size: string
  cost: number
  owned: number
  sco: boolean
  roles: string[]
  available: string
  sold_here?: number | null
}

export interface FinderService {
  key: string
  name: string
  inara: string | null
  what: string
}

export interface FinderMeta {
  defaults: { system: string; pad: string; ship: string; cargo: { symbol: string; name: string; count: number; stolen: number }[] }
  services: FinderService[]
  commodities: { symbol: string; name: string; category: string; rare: boolean }[]
  ships: { symbol: string; name: string; size: string; available: string }[]
  materials: { symbol: string; name: string; type: string; grade: number; hge: boolean }[]
}

export interface FinderRow {
  station: string
  system: string
  distance_ly: number
  distance_ls: number
  type: string
  large_pads: number
  medium_pads: number
  small_pads: number
  planetary: boolean
  carrier: boolean
  economy: string
  market_id: number | null
  updated: string
  price?: number | null
  quantity?: number
}

export interface FinderResult {
  reference: string
  count: number
  rows: FinderRow[]
  fetched_at: number | null
  spansh_url: string
  inara_url: string
  service?: FinderService
  commodity?: string
  mode?: 'buy' | 'sell'
  module?: string
  label?: string
  ship?: string
  available?: string
}

// ---------------------------------------------------------------- material finder
export interface MaterialTrade {
  symbol: string
  name: string
  grade: number
  units: number
  have: number
  trader: string
  text: string
}

export interface HgeSystemRow {
  system: string
  distance_ly: number
  population: number
  security: string
  factions: { name: string; allegiance: string; state: string; influence: number }[]
  updated: string
}

export interface RichBodyRow {
  system: string
  body: string
  distance_ly: number
  distance_ls: number
  gravity: number
  share: number
  volcanism: string
  geological: number
}

export interface FixedSource {
  key: string
  name: string
  kind: string
  how: string
  specific: boolean
  via_trade?: boolean
  bring: string[]
  notes: string
  nearest_ly?: number | null
  places: { system: string; body: string; notes: string; distance_ly?: number | null }[]
}

export interface MaterialFinderResult {
  reference: string
  material: { symbol: string; name: string; type: string; grade: number; category: string; tradeable: boolean; have: number; cap: number }
  need: number
  best: string
  trade: MaterialTrade[]
  hge: { condition: string; count: number; rows: HgeSystemRow[]; fetched_at: number | null; spansh_url: string } | null
  hge_rule?: string
  bodies: { count: number; rows: RichBodyRow[]; fetched_at: number | null; spansh_url: string } | null
  fixed: FixedSource[]
  errors: string[]
}

// ---------------------------------------------------------------- technology brokers
export interface BrokerCostRow {
  kind: 'material' | 'commodity' | 'untracked'
  symbol: string
  name: string
  count: number
  have: number | null
  short: number | null
  type?: string
  grade?: number
  tradeable?: boolean
  category?: string
  buyable?: boolean
  how?: string
  source?: string
}

export interface BrokerVariant {
  variant: string
  status: 'unlocked' | 'ready' | 'short' | 'maybe'
  evidence: string
  times: number | null
  cost: BrokerCostRow[]
}

export interface BrokerItem {
  key: string
  name: string
  broker: 'guardian' | 'human' | 'rescue'
  kind: 'unlock' | 'purchase' | 'cosmetic'
  what: string
  variants: BrokerVariant[]
  unlocked: number
  ready: number
  journal_note: string
}

export interface ScoAdvice {
  ship_id: number
  ship: string
  hull: string
  current: boolean
  drive?: string
  status: 'buy' | 'has' | 'none' | 'unknown'
  seen?: boolean
  text: string
  variant?: string
  cost?: BrokerCostRow[]
  ready?: boolean
  times?: number | null
}

export interface BrokersView {
  brokers: Record<string, { name: string; finder: string | null; where: string }>
  items: BrokerItem[]
  sco: ScoAdvice[]
  sco_item: { name: string; what: string } | null
  unlocks_seen: number
}

export interface PowerModuleStep {
  key: string
  name: string
  what: string
  rank: number
  merits: number
  to_go: number
  status: 'unlocked' | 'next' | 'locked'
  owned: string
}

export interface PowerRow {
  name: string
  short: string
  allegiance: string
  hq: string
  benefits: { text: string; kind: string }[]
  pledged: boolean
  order: PowerModuleStep[]
  rank_all: number | null
  merits_all: number | null
}

export interface PowerplayView {
  pledge: {
    power: string
    rank: number
    merits: number
    hours_pledged: number | null
    next_rank: number
    next_rank_merits: number
    to_next_rank: number
    assignments_first: boolean
    rebuy_now: number
    rebuy_next: { rank: number; pct: number } | null
    unlocked: number
    next_module: PowerModuleStep | null
  } | null
  want: string[]
  advice: string
  powers: PowerRow[]
  modules: { key: string; name: string; what: string; ranks: Record<string, number> }[]
  earliest: Record<string, { rank: number; powers: string[] }>
  merit_rates: { activity: string; per_hour: number; up_to?: number; kind: string; note?: string }[]
  cycle: PowerplayCycle
}

export interface PowerplayCycle {
  start: string
  end: string
  seconds_left: number
  at_turn: string[]
  pledged: boolean
  power: string
  rank?: number
  merits?: number
  this_cycle?: number
  last_cycle?: number
  next_rank?: number
  to_next?: number
  rank_progress?: number | null
  cycles_to_next?: number | null
  assignments_first?: boolean
  tracked_since?: string | null
  here?: {
    system: string
    state: string
    controlling: string
    powers: string[]
    progress: number | null
    reinforcement: number
    undermining: number
    race: { power: string; progress: number }[]
    yours: boolean
  }
}

export interface RouteShip {
  ship_id: number
  ship_name: string
  jump_range: number
  supercharge_multiplier: number
  cargo_capacity: number
  current: boolean
}

export interface RouteStop {
  system: string
  id64: number
  x: number
  y: number
  z: number
  neutron: boolean
  distance: number
  waypoint: boolean
  refuel: boolean
  scoopable: boolean | null
  inject?: number
  jumps?: number
  value?: number
  bodies?: {
    name: string
    distance_ls: number
    subtype: string
    value: number
    species: { name: string; genus: string; value: number; count: number }[]
    scan_value?: number
    mapping_value?: number
    terraformable?: boolean
  }[]
}

export interface ActiveRoute {
  kind: 'neutron' | 'galaxy' | 'exobiology' | 'riches'
  job: string
  state: 'running' | 'ready' | 'error'
  error: string
  source: string
  destination: string
  via: string[]
  ship: string
  total_jumps: number
  distance: number
  spansh_url: string
  created_at: number
  reached: number
  next: number | null
  jumps_left: number | null
  path: RouteStop[]
  permits: Record<string, string>
  warnings: string[]
  on_route: boolean
}

export interface RouteView {
  here: string
  ships: RouteShip[]
  algorithms: string[]
  route: ActiveRoute | null
}

export interface ColonyNeed {
  symbol: string
  name: string
  required: number
  provided: number
  left: number
  in_hold: number
  mine: number
  on_carrier: number
}

export interface ColonyDepot {
  market_id: number
  system: string
  station: string
  kind: string
  progress: number
  complete: boolean
  failed: boolean
  updated: string
  first_seen: string
  needs: ColonyNeed[]
  left: number
  total: number
  in_hold: number
  on_carrier: number
  mine: number
  last_delivery: string
  cargo_capacity: number
  trips: number
  here: boolean
  opens_at: string | null
  hidden: boolean
}

export interface ColonyClaim {
  system: string
  claimed: string
  beacon: string | null
  beacon_by: string | null
  port_by: string | null
  built: boolean
}

export interface ColonisationView {
  depots: ColonyDepot[]
  claims: ColonyClaim[]
  pad: string
  ship_cargo: number
  carrier: { name: string; callsign: string; at: string; tonnes: number } | null
  hidden: number
}

export interface ColonyMarketRow {
  station: string
  system: string
  distance_ly: number
  distance_ls: number
  type: string
  large_pads: number
  planetary: boolean
  market_id: number
  updated: string
  goods: { name: string; left: number; supply: number; price: number; covers: number }[]
  tonnes: number
  count: number
  lacks: string[]
}

export interface ColonyMarkets {
  reference: string
  pad: string
  rows: ColonyMarketRow[]
  searched: { name: string; spansh_url: string }[]
  left: number
  goods: number
  max_ly: number
  max_age_days: number
}

export interface TradeStop {
  station: string
  system: string
  distance_ls: number
  market_id: number | null
  updated: string
}

export interface TradeGood {
  name: string
  amount: number
  buy: number
  sell: number
  profit: number
  total: number
  supply: number
  demand: number
}

export interface TradeHop {
  from: TradeStop
  to: TradeStop
  distance_ly: number
  jumps: number | null
  goods: TradeGood[]
  tonnes: number
  cost: number
  profit: number
  cumulative: number
}

export interface LoopHop {
  from: TradeStop
  to: TradeStop
  distance_ly: number
  jumps: number | null
  commodity: string
  buy: number
  sell: number
  profit_t: number
  supply: number
  demand: number
  load: number
}

export interface TradeLoop {
  hops: LoopHop[]
  profit_t: number
  per_loop: number
  capital: number
  affordable: boolean
  distance_ly: number
  jumps: number | null
  oldest: string
}

export interface TradePlan {
  kind: 'trade' | 'loops'
  job: string
  state: 'running' | 'ready' | 'error'
  error: string
  created_at: number
  spansh_url: string
  meta: { station: string; system: string; distance_ly?: number; ship: string; cargo: number; laden_range: number; pad: string; credits: number }
  result: null | TradeRouteResult | { loops: TradeLoop[] }
}

export interface TradeRouteResult {
  hops: TradeHop[]
  profit: number
  distance_ly: number
  jumps: number | null
  oldest: string
  start_updated: string
}

export interface TradeLive {
  name: string
  planned: number
  price: number | null
  stock: number
  short: boolean
}

export interface TradeView {
  here: string
  credits: number
  ship: { ship: string; cargo: number; laden_range: number; pad: string }
  docked: { station: string; system: string } | null
  last_dock: { station: string; system: string; at: string } | null
  plan: TradePlan | null
  live: TradeLive[] | null
}

export interface MiningView {
  here: string
  minerals: string[]
  reserves: string[]
  pad: string
  cargo: number
  scanned: { ring: string; type: string; reserve: string; distance_ls: number | null; hotspots: [string, number][] }[]
  in_hold: { name: string; count: number }[]
}

export interface HotspotRow {
  system: string
  body: string
  ring: string
  type: string
  count: number
  others: [string, number][]
  reserve: string
  distance_ly: number
  distance_ls: number
  updated: string
}

export interface Hotspots {
  reference: string
  mineral: string
  min_count: number
  max_ly: number
  rows: HotspotRow[]
  spansh_url: string
  fetched_at: number | null
}

export interface ExoGapRow {
  symbol: string
  name: string
  genus: string
  value: number
  seen: boolean
  finds: number
}

export interface ExoGaps {
  total: number
  analysed: number
  rows: ExoGapRow[]
  since: string
  codex: Record<string, number>
  regions: string[]
}

export interface ExoNearest {
  reference: string
  species: string
  value: number | null
  rows: { body: string; system: string; distance_ly: number; distance_ls: number; gravity_g: number; variants: string[]; where: { lat: number; lon: number }[] }[]
  spansh_url: string
}

export interface Sight {
  id: number
  name: string
  type: string
  type2: string
  region: string
  system: string
  summary: string
  rating: number | null
  votes: number
  rare: boolean
  url: string
  distance_ly: number | null
  permit: string
}

export interface SightsView {
  here: string
  has_position: boolean
  fetched_at: number
  total: number
  categories: string[]
  rows: Sight[]
  attribution: string
}

export interface EdsmHistoryStatus {
  phase: 'idle' | 'logs' | 'coords' | 'done'
  running: boolean
  error: string
  until: string
  back_to: string
  days_done: number
  days_total: number
  systems: number
  with_coords: number
  visits: number
  requests: number
  updated: string
  minutes_left: number
}

export interface CapiJournalsStatus {
  connected: boolean
  running: boolean
  error: string
  missing: number
  saved: number
  no_play: number
  todo: number
  minutes_left: number
  folder: string
  days: string[]
}

export interface BuilderWhere {
  station: string
  source: '' | 'journal' | 'capi'
  read_at: string
  sold_here: Record<string, number>
  stored: Record<string, { system: string; in_transit: boolean; engineered: boolean; blueprint: string; level: number; hot: boolean }[]>
  docked: boolean
}

export interface AssistantSection {
  key: string
  label: string
  text: string
}

export interface AssistantView {
  provider: string
  model: string
  ready: boolean
  key_stored: boolean
  sections: AssistantSection[]
  chosen: string[]
  tokens: number
}

export interface AssistantReply {
  answer: string
  model: string
  provider: string
  seconds: number
  truncated: boolean
  usage: { input: number | null; output: number | null; cached: number }
  question: string
  user: string
}
