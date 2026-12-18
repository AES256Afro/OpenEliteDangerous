import { useMemo, useState } from 'react'
import { cr, ly, num, symbolToWords, titleCase } from '../format'
import type { CommanderState, Ship, ShipModule, StoredModule } from '../types'
import { Badge, Empty, KV, OpenIn, Panel, PlotIt, Tabs } from '../ui'

const CORE = ['Armour', 'PowerPlant', 'MainEngines', 'FrameShiftDrive', 'LifeSupport', 'PowerDistributor', 'Radar', 'FuelTank']
const COSMETIC = /^(Decal|PaintJob|Bobble|VesselVoice|WeaponColour|EngineColour|ShipName|ShipID|ShipKit|StringLights)/

export function Ships({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const ships = useMemo(() => Object.values(state.ships).sort((a, b) => (a.ship_id === state.current_ship_id ? -1 : b.ship_id === state.current_ship_id ? 1 : (b.value || b.hull_value) - (a.value || a.hull_value))), [state])
  const selectedId = route[1] ? Number(route[1]) : state.current_ship_id
  const ship = selectedId != null ? state.ships[String(selectedId)] : undefined
  const [tab, setTab] = useState<'fleet' | 'stored'>('fleet')
  const fleetValue = ships.reduce((a, s) => a + (s.value || s.hull_value + s.modules_value), 0)

  return (
    <div className="stack">
      <div>
        <h1>Ships</h1>
        <p className="sub">
          {ships.length} ships worth {cr(fleetValue)} · {state.stored_modules.length} stored modules
        </p>
      </div>
      <Tabs tabs={[{ key: 'fleet', label: 'Fleet', count: ships.length }, { key: 'stored', label: 'Stored modules', count: state.stored_modules.length }]} value={tab} onChange={setTab} />

      {tab === 'fleet' ? (
        <div className="cols">
          <Panel tight>
            <table className="grid">
              <thead>
                <tr>
                  <th>Ship</th>
                  <th>Where</th>
                  <th className="num">Jump</th>
                  <th className="num">Cargo</th>
                  <th className="num">Rebuy</th>
                  <th className="num">Value</th>
                </tr>
              </thead>
              <tbody>
                {ships.map((s) => (
                  <tr key={s.ship_id} className={`clickable ${s.ship_id === selectedId ? 'selected' : ''}`} onClick={() => nav(`ships/${s.ship_id}`)}>
                    <td>
                      <b>{s.name || s.display_name}</b>
                      {s.name && <div className="muted small">{s.display_name}</div>}
                      <div className="small">
                        {s.ship_id === state.current_ship_id && <Badge tone="accent">current</Badge>} {s.hot && <Badge tone="bad">hot</Badge>} {s.in_transit && <Badge tone="warn">in transit</Badge>}
                      </div>
                    </td>
                    <td className="small">
                      {s.ship_id === state.current_ship_id ? (
                        <span>{state.location.system}{state.location.station ? `, ${state.location.station}` : ''}</span>
                      ) : (
                        <span>
                          {s.stored_system}
                          {s.stored_station && <div className="muted">{s.stored_station}</div>}
                        </span>
                      )}
                    </td>
                    <td className="num">{s.max_jump_range ? ly(s.max_jump_range) : <span className="faint">?</span>}</td>
                    <td className="num">{s.cargo_capacity ? num(s.cargo_capacity) : <span className="faint">?</span>}</td>
                    <td className="num">{s.rebuy ? cr(s.rebuy) : ''}</td>
                    <td className="num">{cr(s.value || s.hull_value + s.modules_value)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            {ships.length === 0 && <Empty>No ships known yet. Open the shipyard once, or the StoredShips list fills when you dock.</Empty>}
          </Panel>
          {ship ? <ShipDetail ship={ship} state={state} /> : <Panel><Empty>Pick a ship.</Empty></Panel>}
        </div>
      ) : (
        <Stored modules={state.stored_modules} here={state.location.system} />
      )}
    </div>
  )
}

function ShipDetail({ ship, state }: { ship: Ship; state: CommanderState }) {
  const mods = ship.modules.filter((m) => !COSMETIC.test(m.slot))
  const groups: [string, ShipModule[]][] = [
    ['Hardpoints', mods.filter((m) => /^(Small|Medium|Large|Huge)Hardpoint/.test(m.slot))],
    ['Utility', mods.filter((m) => /^TinyHardpoint/.test(m.slot))],
    ['Core', mods.filter((m) => CORE.includes(m.slot))],
    ['Optional', mods.filter((m) => /^(Slot\d|Military)/.test(m.slot))],
    ['Other', mods.filter((m) => !/^(Small|Medium|Large|Huge|Tiny)Hardpoint|^(Slot\d|Military)/.test(m.slot) && !CORE.includes(m.slot))],
  ]
  const engineered = mods.filter((m) => m.engineering).length
  return (
    <div className="stack">
      <Panel title={ship.name ? `${ship.name} · ${ship.display_name}` : ship.display_name} actions={<a className="btn small" href={`#/engineering/ship/${ship.ship_id}`}>Engineering plan</a>}>
        <KV
          rows={[
            ['Ident', ship.ident || ''],
            ['Where', ship.ship_id === state.current_ship_id ? 'With you' : `${ship.stored_system}${ship.stored_station ? `, ${ship.stored_station}` : ''}`],
            ['Jump range', ship.max_jump_range ? ly(ship.max_jump_range) : 'unknown until flown'],
            ['Unladen mass', ship.unladen_mass ? `${num(ship.unladen_mass, 1)} t` : ''],
            ['Cargo', ship.cargo_capacity ? `${num(ship.cargo_capacity)} t` : ''],
            ['Fuel', ship.fuel_main ? `${num(ship.fuel_main)} t main, ${num(ship.fuel_reserve, 2)} t reserve` : ''],
            ['Hull', ship.hull_value ? cr(ship.hull_value) : ''],
            ['Modules', ship.modules_value ? cr(ship.modules_value) : ''],
            ['Rebuy', ship.rebuy ? cr(ship.rebuy) : ''],
            ['Engineered', mods.length ? `${engineered} of ${mods.length} modules` : 'loadout unknown until you board it'],
          ].filter(([, v]) => v) as [string, string][]}
        />
      </Panel>
      {ship.ship_id === state.current_ship_id && <Hold state={state} capacity={ship.cargo_capacity} />}
      {groups
        .filter(([, list]) => list.length)
        .map(([name, list]) => (
          <Panel key={name} title={name} tight>
            <table className="grid">
              <tbody>
                {list.map((m) => (
                  <tr key={m.slot}>
                    <td className="muted small nowrap">{slotName(m.slot)}</td>
                    <td>
                      {moduleName(m)}
                      {m.engineering && (
                        <div className="small">
                          <Badge tone="accent">G{m.engineering.level}</Badge> {blueprintName(m.engineering.blueprint_name)}
                          {m.engineering.experimental_effect_localised && <span className="muted"> · {m.engineering.experimental_effect_localised}</span>}
                          <span className="faint"> · {m.engineering.engineer}</span>
                        </div>
                      )}
                    </td>
                    <td className="num small muted">{m.on ? '' : 'off'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Panel>
        ))}
    </div>
  )
}

function Hold({ state, capacity }: { state: CommanderState; capacity: number }) {
  const rows = Object.entries(state.cargo)
    .filter(([key, n]) => n > 0 && key !== 'drones')
    .map(([key, n]) => ({ key, n, name: state.cargo_names[key] || titleCase(key), stolen: state.cargo_stolen[key] || 0 }))
    .sort((a, b) => b.n - a.n || a.name.localeCompare(b.name))
  const used = Object.values(state.cargo).reduce((a, b) => a + b, 0)
  return (
    <Panel
      title="In the hold"
      actions={
        <span className="small muted">
          {num(used)}
          {capacity ? ` of ${num(capacity)}` : ''} t
        </span>
      }
      tight
    >
      {rows.length === 0 ? (
        <Empty>
          Empty.{' '}
          <a href="#/finders/buy">Find something to buy</a>
        </Empty>
      ) : (
        <table className="grid">
          <tbody>
            {rows.map((r) => (
              <tr key={r.key}>
                <td>
                  {r.name}
                  {r.stolen > 0 && <span> <Badge tone="bad">{num(r.stolen)} stolen</Badge></span>}
                </td>
                <td className="num">{num(r.n)} t</td>
                <td className="right small nowrap">
                  <a href={`#/finders/sell/${encodeURIComponent(r.name)}/${r.n}`}>sell this</a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </Panel>
  )
}

function Stored({ modules, here }: { modules: StoredModule[]; here: string }) {
  const [q, setQ] = useState('')
  const [onlyEng, setOnlyEng] = useState(false)
  const rows = modules
    .filter((m) => !onlyEng || m.engineer_modifications)
    .filter((m) => !q || `${m.name_localised} ${m.name} ${m.system} ${m.engineer_modifications}`.toLowerCase().includes(q.toLowerCase()))
    .sort((a, b) => (b.level || 0) - (a.level || 0) || a.system.localeCompare(b.system))
  return (
    <Panel tight>
      <div className="pb" style={{ borderBottom: '1px solid var(--line)' }}>
        <div className="search">
          <input type="text" placeholder="Filter by module, system or blueprint" value={q} onChange={(e) => setQ(e.target.value)} />
          <label className="check small">
            <input type="checkbox" checked={onlyEng} onChange={(e) => setOnlyEng(e.target.checked)} /> engineered only
          </label>
        </div>
      </div>
      <table className="grid">
        <thead>
          <tr>
            <th>Module</th>
            <th>Engineering</th>
            <th>Stored at</th>
            <th className="num">Paid</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((m, i) => (
            <tr key={`${m.storage_slot}-${i}`}>
              <td>
                {m.name_localised || titleCase(symbolToWords(m.name))}
                {m.hot && <span> <Badge tone="bad">hot</Badge></span>}
                {m.in_transit && <span> <Badge tone="warn">in transit</Badge></span>}
              </td>
              <td className="small">
                {m.engineer_modifications ? (
                  <span>
                    <Badge tone="accent">G{m.level}</Badge> {blueprintName(m.engineer_modifications)}
                  </span>
                ) : (
                  <span className="faint">none</span>
                )}
              </td>
              <td className="small">
                {m.system} <PlotIt system={m.system} here={here} /> <OpenIn system={m.system} />
              </td>
              <td className="num">{m.buy_price ? cr(m.buy_price) : ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length === 0 && <Empty>No stored modules match.</Empty>}
    </Panel>
  )
}

export function moduleName(m: ShipModule & { item_name?: string }): string {
  if (m.item_name) return m.item_name
  return titleCase(symbolToWords(m.item).replace(/^(int|hpt) /, ''))
}

export function blueprintName(bp: string): string {
  return bp.replace(/^[A-Za-z]+_/, (p) => p.replace('_', ' ')).replace(/_/g, ' ').replace(/([a-z])([A-Z])/g, '$1 $2')
}

function slotName(slot: string): string {
  return slot
    .replace(/^(Small|Medium|Large|Huge)Hardpoint(\d)/, '$1 hardpoint $2')
    .replace(/^TinyHardpoint(\d)/, 'Utility $1')
    .replace(/^Slot(\d+)_Size(\d)/, 'Optional $1 (size $2)')
    .replace(/^Military(\d+)/, 'Military $1')
    .replace(/^MainEngines$/, 'Thrusters')
    .replace(/^Radar$/, 'Sensors')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
}
