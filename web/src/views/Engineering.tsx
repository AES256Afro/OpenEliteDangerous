import { useEffect, useState } from 'react'
import { api } from '../api'
import { ly, num } from '../format'
import type { CommanderState } from '../types'
import { Badge, Bar, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, Stat, Tabs, useFetch } from '../ui'
import { Brokers } from './Brokers'
import { Powerplay } from './Powerplay'
import { blueprintName } from './Ships'

interface EngRow {
  id: number
  name: string
  system: string
  max_grade: number
  status: string
  rank: number
  now: number
}
interface Workshop {
  where: 'done' | 'remote' | 'pinned' | 'rank' | 'trip' | 'unlock' | 'none'
  text: string
  upto: number | null
  engineer: string
  engineer_id: number | null
  system: string
  distance_ly: number | null
}
interface Trip {
  engineer: string
  engineer_id: number
  system: string
  distance_ly: number | null
  unlock: boolean
  jobs: string[]
}
interface PinRow {
  engineer_id: number
  name: string
  pinned: string
  options: { blueprint: string; module: string }[]
}
interface Pick {
  blueprint: string
  experimental: string
  experimental_name: string
  roles: string[]
  why: string
  optional: boolean
  workshop: Workshop
}
interface NeedRow {
  symbol: string | null
  name: string
  count: number
  have: number
  short: number
}
interface ModRow {
  ship_id: number
  slot: string
  item: string
  item_name: string
  group: string
  group_label: string
  blueprint: string
  grade: number
  experimental: string
  experimental_name: string
  engineer: string
  max_grade: number
  best_now: number
  engineers: EngRow[]
  picks: Pick[]
  finish: { need: NeedRow[] } | null
  done: boolean
  workshop: Workshop | null
}
interface ShipPlan {
  ship_id: number
  ship_name: string
  ship_type: string
  modules: ModRow[]
  summary: { engineerable: number; engineered: number; grade_max: number; short_of_materials: number }
}
interface Entry {
  id: number
  ship_id: number
  ship_name: string
  slot: string
  item: string
  item_name: string
  group: string
  group_label: string
  blueprint: string
  target_grade: number
  experimental: string
  experimental_name: string
  experimental_done: boolean
  present: boolean
  current_grade: number
  done: boolean
  need: NeedRow[]
  rolls_left: number
  workshop: Workshop | null
  label: string
}
interface Source {
  key: string
  name: string
  system: string
  kind: string
  how: string
  specific: boolean
}
interface Shopping extends NeedRow {
  grade: number
  type: string
  category: string
  cap: number
  sources: Source[]
  trade: { text: string }[]
}
interface Plan {
  entries: Entry[]
  shopping: Shopping[]
  summary: { entries: number; done: number; materials_short: number; rolls_left: number; remote: number; trips: number }
  trips: Trip[]
}

const ROLES = ['general', 'combat', 'explorer', 'miner', 'hauler', 'ax'] as const
type Role = (typeof ROLES)[number]
const ROLE_LABEL: Record<Role, string> = { general: 'General', combat: 'Combat', explorer: 'Explorer', miner: 'Miner', hauler: 'Hauler', ax: 'Thargoids' }
const STATUS_TONE: Record<string, 'ok' | 'warn' | 'accent' | undefined> = { Unlocked: 'ok', Invited: 'accent', Known: 'warn' }

function pickFor(row: ModRow, role: Role): Pick | null {
  return row.picks.find((p) => p.roles.includes(role)) || row.picks[0] || null
}

function whereLabel(w: Workshop): string {
  if (w.where === 'remote') return 'from any station'
  if (w.where === 'pinned') return 'from any station (pinned)'
  if (w.where === 'rank') return w.upto ? `from any station to G${w.upto}` : `needs more rank with ${w.engineer}`
  if (w.where === 'trip') return `trip to ${w.engineer}${w.distance_ly != null ? `, ${ly(w.distance_ly)}` : ''}`
  if (w.where === 'unlock') return `unlock ${w.engineer} first`
  return 'no engineer offers it'
}

function WhereLine({ w }: { w: Workshop | null | undefined }) {
  if (!w || w.where === 'done' || !w.text) return null
  const tone = w.where === 'remote' || w.where === 'pinned' ? 'ok' : w.where === 'rank' ? 'muted' : 'warn'
  return (
    <div className={`small ${tone}`} title={w.text}>
      {whereLabel(w)}
    </div>
  )
}

function pickLabel(p: Pick): string {
  return blueprintName(p.blueprint) + (p.experimental_name ? ` + ${p.experimental_name}` : '')
}

export function Engineering({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const tab = (['wishlist', 'brokers', 'powerplay'].includes(route[1]) ? route[1] : 'ship') as 'ship' | 'wishlist' | 'brokers' | 'powerplay'
  const shipId = route[1] === 'ship' && route[2] ? Number(route[2]) : state.current_ship_id
  const [role, setRole] = useState<Role>('general')
  const [version, setVersion] = useState(0)
  const plan = useFetch<ShipPlan>(shipId != null ? `/api/engineering/ship/${shipId}` : null, state.version)
  const wish = useFetch<Plan>('/api/engineering/wishlist', state.version + version)

  const ships = Object.values(state.ships).sort((a, b) => (a.ship_id === state.current_ship_id ? -1 : b.ship_id === state.current_ship_id ? 1 : 0))

  return (
    <div className="stack">
      <div>
        <h1>Engineering</h1>
        <p className="sub">What is left to engineer on each ship, who can do it for you right now, and the materials you still need to collect for the modules you have put on the wishlist.</p>
      </div>
      <Tabs
        tabs={[
          { key: 'ship', label: 'Finish this ship' },
          { key: 'wishlist', label: 'Wishlist and shopping list', count: wish.data?.summary.entries },
          { key: 'brokers', label: 'Technology brokers' },
          { key: 'powerplay', label: 'Powerplay modules' },
        ]}
        value={tab}
        onChange={(k) => nav(k === 'ship' ? `engineering/ship/${shipId ?? ''}` : `engineering/${k}`)}
      />
      {tab === 'ship' ? (
        <>
          <div className="btn-row">
            <select value={shipId ?? ''} onChange={(e) => nav(`engineering/ship/${e.target.value}`)}>
              {ships.map((s) => (
                <option key={s.ship_id} value={s.ship_id}>
                  {s.name || state.display.ships[String(s.ship_id)]} · {state.display.ships[String(s.ship_id)]}
                  {s.ship_id === state.current_ship_id ? ' (current)' : ''}
                </option>
              ))}
            </select>
            <span className="muted small">Build for</span>
            <div className="seg">
              {ROLES.map((r) => (
                <button key={r} className={role === r ? 'active' : ''} onClick={() => setRole(r)}>
                  {ROLE_LABEL[r]}
                </button>
              ))}
            </div>
          </div>
          <ErrorLine error={plan.error} />
          {plan.data && (
            <div className="stat-row">
              <Stat value={num(plan.data.summary.engineerable)} label="Modules that take blueprints" />
              <Stat value={num(plan.data.summary.engineered)} label="Engineered" />
              <Stat value={num(plan.data.summary.grade_max)} label="At the top grade" />
              <Stat value={num(plan.data.summary.short_of_materials)} label="Started, short of materials" />
            </div>
          )}
          {plan.data && <ShipTable plan={plan.data} role={role} onAdded={() => setVersion((v) => v + 1)} />}
          {shipId == null && <Empty>No ship in the journal yet.</Empty>}
        </>
      ) : tab === 'brokers' ? (
        <Brokers version={state.version} />
      ) : tab === 'powerplay' ? (
        <Powerplay version={state.version} want={(route[2] || '').split(',').filter(Boolean)} nav={nav} />
      ) : (
        <WishlistView here={state.location.system} plan={wish.data} error={wish.error} onChange={() => setVersion((v) => v + 1)} nav={nav} />
      )}
    </div>
  )
}

function ShipTable({ plan, role, onAdded }: { plan: ShipPlan; role: Role; onAdded: () => void }) {
  const [open, setOpen] = useState<string | null>(null)
  const [choice, setChoice] = useState<Record<string, string>>({})
  const [added, setAdded] = useState<Record<string, boolean>>({})
  const [err, setErr] = useState('')
  useEffect(() => setChoice({}), [role])

  const add = async (row: ModRow) => {
    const idx = Number(choice[row.slot] ?? row.picks.indexOf(pickFor(row, role) as Pick))
    const pick = row.picks[idx] || pickFor(row, role)
    if (!pick) return
    try {
      await api.post('/api/engineering/wishlist', {
        ship_id: row.ship_id,
        slot: row.slot,
        item: row.item,
        group: row.group,
        blueprint: pick.blueprint,
        target_grade: row.max_grade,
        experimental: pick.experimental,
      })
      setErr('')
      setAdded((a) => ({ ...a, [row.slot]: true }))
      onAdded()
    } catch (e) {
      setErr(`Could not add to the wishlist: ${(e as Error).message}`)
    }
  }

  return (
    <Panel tight>
      <ErrorLine error={err} />
      <table className="grid">
        <thead>
          <tr>
            <th>Module</th>
            <th>Now</th>
            <th>You can apply today</th>
            <th>Top grade from</th>
            <th>Materials</th>
            <th>Wishlist</th>
          </tr>
        </thead>
        <tbody>
          {plan.modules.map((row) => {
            const short = row.finish ? row.finish.need.filter((n) => n.short > 0) : []
            const top = row.engineers.filter((e) => e.max_grade >= row.max_grade)
            const def = pickFor(row, role)
            const defIdx = def ? row.picks.indexOf(def) : 0
            const sel = row.picks[Number(choice[row.slot] ?? defIdx)] || def
            const where = sel && sel.blueprint !== row.blueprint ? sel.workshop : row.workshop || sel?.workshop
            const isOpen = open === row.slot
            return (
              <>
                <tr key={row.slot} className={row.finish ? 'clickable' : ''} onClick={() => row.finish && setOpen(isOpen ? null : row.slot)}>
                  <td>
                    <b>{row.group_label}</b>
                    <div className="muted small">{row.item_name}</div>
                  </td>
                  <td className="small">
                    {row.blueprint ? (
                      <>
                        <Badge tone={row.done ? 'ok' : 'accent'}>G{row.grade}</Badge> {blueprintName(row.blueprint)}
                        {row.experimental_name && <div className="muted">{row.experimental_name}</div>}
                        <div className="faint">{row.engineer}</div>
                      </>
                    ) : (
                      <span className="faint">not engineered</span>
                    )}
                  </td>
                  <td className="small">
                    {row.best_now > 0 ? (
                      <>
                        <span className="mono">G{row.best_now}</span>{' '}
                        <span className="muted">{row.engineers.filter((e) => e.now === row.best_now).map((e) => e.name).slice(0, 2).join(', ')}</span>
                      </>
                    ) : (
                      <span className="warn">no engineer unlocked</span>
                    )}
                    {!row.done && <WhereLine w={where} />}
                  </td>
                  <td className="small">
                    {top.slice(0, 3).map((e) => (
                      <div key={e.id}>
                        <a href={`#/engineers/ship/${e.id}`} onClick={(ev) => ev.stopPropagation()}>
                          {e.name}
                        </a>{' '}
                        <Badge tone={STATUS_TONE[e.status]}>{e.status === 'Unlocked' ? `access ${e.rank}` : e.status.toLowerCase()}</Badge>
                      </div>
                    ))}
                  </td>
                  <td className="small">
                    {row.done ? (
                      <span className="ok">done</span>
                    ) : row.finish ? (
                      short.length ? (
                        <span className="warn">{short.length} short to reach G{row.max_grade}</span>
                      ) : (
                        <span className="ok">all on board for G{row.max_grade}</span>
                      )
                    ) : (
                      <span className="faint">pick a blueprint</span>
                    )}
                  </td>
                  <td className="small" onClick={(ev) => ev.stopPropagation()}>
                    {row.picks.length > 0 && !row.done ? (
                      <div className="btn-row">
                        <select value={choice[row.slot] ?? String(defIdx)} onChange={(e) => setChoice((c) => ({ ...c, [row.slot]: e.target.value }))} title={def?.why}>
                          {row.picks.map((p, i) => (
                            <option key={p.blueprint + p.experimental} value={i}>
                              {pickLabel(p)}
                              {p.optional ? ' (optional)' : ''}
                            </option>
                          ))}
                        </select>
                        <button className="btn small" onClick={() => add(row)}>
                          {added[row.slot] ? 'Added' : 'Add'}
                        </button>
                      </div>
                    ) : (
                      !row.done && <span className="faint">no pick for this module</span>
                    )}
                    {def && !row.done && <div className="muted" style={{ marginTop: 4, maxWidth: 360 }}>{(row.picks[Number(choice[row.slot] ?? defIdx)] || def).why}</div>}
                  </td>
                </tr>
                {isOpen && row.finish && (
                  <tr key={row.slot + '-need'}>
                    <td colSpan={6} style={{ background: 'var(--panel2)' }}>
                      <NeedTable rows={row.finish.need} title={`To finish ${blueprintName(row.blueprint)} at G${row.max_grade}: ${row.finish.need.reduce((a, n) => a + n.count, 0)} materials over ${row.max_grade - row.grade} grades`} />
                    </td>
                  </tr>
                )}
              </>
            )
          })}
        </tbody>
      </table>
      {plan.modules.length === 0 && <Empty>No module on this ship takes a blueprint.</Empty>}
    </Panel>
  )
}

function NeedTable({ rows, title }: { rows: NeedRow[]; title?: string }) {
  return (
    <div>
      {title && <div className="small muted" style={{ marginBottom: 6 }}>{title}</div>}
      <table className="grid">
        <tbody>
          {rows.map((n) => (
            <tr key={n.symbol || n.name}>
              <td>{n.name}</td>
              <td className="num">
                {n.have} / {n.count}
              </td>
              <td style={{ width: 160 }}>
                <Bar value={Math.min(n.have, n.count)} max={n.count} tone={n.short ? 'warn' : 'ok'} />
              </td>
              <td className={`num ${n.short ? 'warn' : 'ok'}`}>{n.short ? `${n.short} short` : 'ok'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

function WishlistView({ plan, error, onChange, nav, here }: { plan: Plan | null; error: string; onChange: () => void; nav: (to: string) => void; here: string }) {
  const [open, setOpen] = useState<string | null>(null)
  const remove = async (id: number) => {
    await fetch(`/api/engineering/wishlist/${id}`, { method: 'DELETE' })
    onChange()
  }
  return (
    <>
      <ErrorLine error={error} />
      {plan && (
        <div className="stat-row">
          <Stat value={num(plan.summary.entries)} label="Modules on the list" />
          <Stat value={num(plan.summary.done)} label="Finished" />
          <Stat value={num(plan.summary.rolls_left)} label="Rolls left" />
          <Stat value={num(plan.summary.materials_short)} label="Materials to collect" />
        </div>
      )}
      {plan && plan.entries.some((e) => !e.done) && <TripsPanel plan={plan} here={here} />}
      <div className="cols">
        <Panel title="Shopping list" tight>
          {plan && plan.shopping.length === 0 && (
            <Empty>
              Nothing yet. Add modules from <a onClick={() => nav('engineering/ship/')}>Finish this ship</a> and the materials they need show up here against what you carry.
            </Empty>
          )}
          <table className="grid">
            {plan && plan.shopping.length > 0 && (
              <thead>
                <tr>
                  <th>Material</th>
                  <th className="num">Need</th>
                  <th className="num">Have</th>
                  <th />
                  <th className="num">Short</th>
                </tr>
              </thead>
            )}
            <tbody>
              {(plan?.shopping || []).map((s) => {
                const key = s.symbol || s.name
                const isOpen = open === key
                return (
                  <>
                    <tr key={key} className={s.short ? 'clickable' : ''} onClick={() => s.short && setOpen(isOpen ? null : key)}>
                      <td>
                        {s.name} <span className="faint mono">G{s.grade}</span>
                        <div className="muted small">{s.type}{s.category ? ` · ${s.category}` : ''}</div>
                      </td>
                      <td className="num">{s.count}</td>
                      <td className="num">{s.have}</td>
                      <td style={{ width: 140 }}>
                        <Bar value={Math.min(s.have, s.count)} max={s.count} tone={s.short ? 'warn' : 'ok'} />
                      </td>
                      <td className={`num ${s.short ? 'warn' : 'ok'}`}>
                        {s.short || 'ok'}
                        {s.short > 0 && s.symbol && (
                          <div className="small">
                            <a href={`#/finders/material/${s.symbol}/${s.short}`} onClick={(e) => e.stopPropagation()}>
                              {s.trade.length > 0 ? 'trade or find it' : 'find it'}
                            </a>
                          </div>
                        )}
                      </td>
                    </tr>
                    {isOpen && (
                      <tr key={key + '-where'}>
                        <td colSpan={5} style={{ background: 'var(--panel2)' }}>
                          <div className="small">
                            {s.trade.length > 0 && (
                              <div style={{ marginBottom: 8 }}>
                                <b>Fastest:</b>{' '}
                                {s.trade.map((t) => (
                                  <div key={t.text}>
                                    {t.text}.{' '}
                                    <a href={`#/finders/service/trader-${s.type.toLowerCase()}`} onClick={(e) => e.stopPropagation()}>
                                      Trade for it: nearest {s.type.toLowerCase()} trader
                                    </a>
                                  </div>
                                ))}
                              </div>
                            )}
                            {s.sources.filter((x) => x.specific).length > 0 && <b>Collect:</b>}
                            {s.sources
                              .filter((x) => x.specific)
                              .map((x) => (
                                <div key={x.key} style={{ margin: '4px 0' }}>
                                  <b>{x.name}</b>
                                  {x.system && (
                                    <>
                                      {' '}
                                      · {x.system} · <Ext href={`https://www.edsm.net/en/system?systemName=${encodeURIComponent(x.system)}`}>EDSM</Ext> ·{' '}
                                      <a href={`#/system/${encodeURIComponent(x.system)}`}>story</a>
                                    </>
                                  )}
                                  <div className="muted">{x.how}</div>
                                </div>
                              ))}
                            {s.sources.filter((x) => !x.specific).length > 0 && (
                              <div className="muted" style={{ marginTop: 6 }}>Also: {s.sources.filter((x) => !x.specific).map((x) => x.name).join(', ')}.</div>
                            )}
                            <div style={{ marginTop: 6 }}>
                              {s.symbol && (
                                <>
                                  <a href={`#/finders/material/${s.symbol}/${s.short}`}>Where to get {s.short} near you</a>
                                  {' · '}
                                </>
                              )}
                              <a href={`#/materials/${s.type.toLowerCase()}/${s.symbol || ''}`}>This material on the Materials page</a>
                            </div>
                          </div>
                        </td>
                      </tr>
                    )}
                  </>
                )
              })}
            </tbody>
          </table>
        </Panel>
        <Panel title="Wishlist" tight>
          {plan && plan.entries.length === 0 && <Empty>No modules on the list.</Empty>}
          <ul className="list">
            {(plan?.entries || []).map((e) => (
              <li key={e.id}>
                <span className={`dot ${e.done ? '' : e.present ? 'warn' : 'off'}`} />
                <div>
                  <div className="what">
                    {e.group_label} <span className="muted small">{e.item_name}</span>
                  </div>
                  <div className="why">
                    {e.ship_name} · {blueprintName(e.blueprint)} G{e.current_grade} to G{e.target_grade}
                    {e.experimental_name && <> · {e.experimental_name}{e.experimental_done ? ' (applied)' : ''}</>}
                    {!e.present && <span className="warn"> · module no longer in this slot</span>}
                    {e.done && <span className="ok"> · done</span>}
                    {!e.done && <span className="faint"> · {e.rolls_left} rolls</span>}
                  </div>
                  {e.workshop && e.workshop.text && (
                    <div className={`small ${e.workshop.where === 'remote' || e.workshop.where === 'pinned' ? 'ok' : e.workshop.where === 'rank' ? 'muted' : 'warn'}`} style={{ marginTop: 2 }}>
                      {e.workshop.text}
                    </div>
                  )}
                </div>
                <div className="go">
                  <button className="btn small" onClick={() => remove(e.id)}>
                    Remove
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </Panel>
      </div>
      <PinsPanel onChange={onChange} />
    </>
  )
}

function TripsPanel({ plan, here }: { plan: Plan; here: string }) {
  const open = plan.entries.filter((e) => !e.done && e.workshop)
  const partly = open.filter((e) => e.workshop?.where === 'rank').length
  const parts = [
    `${plan.summary.remote} of ${open.length} can be done from any station's Remote Workshop`,
    partly ? `${partly} part of the way` : '',
    plan.summary.trips ? `${plan.summary.trips} need a trip` : 'none needs a trip',
  ].filter(Boolean)
  return (
    <Panel title="Trip or Remote Workshop" tight>
      <p className="small" style={{ padding: '10px 14px 0' }}>
        {parts.join(', ')}. The Remote Workshop (Outfitting at any station) rolls a blueprint already on a module, raises its grade within your rank with an unlocked engineer, and applies experimental effects. Starting a new blueprint needs the engineer's workshop, unless that engineer has it pinned.
      </p>
      {plan.trips.length > 0 && (
        <ul className="list">
          {plan.trips.map((t) => (
            <li key={t.engineer}>
              <span className={`dot ${t.unlock ? 'off' : 'warn'}`} />
              <div>
                <div className="what">
                  {t.unlock ? 'Unlock ' : ''}
                  {t.engineer} <span className="muted small">{t.system}{t.distance_ly != null ? ` · ${ly(t.distance_ly)}` : ''}</span>
                </div>
                <div className="why">{t.jobs.join(', ')}</div>
              </div>
              <div className="go">
                <PlotIt system={t.system} here={here} /> <OpenIn system={t.system} />{' '}
                <a href={`#/engineers/ship/${t.engineer_id}`}>Engineer</a>
              </div>
            </li>
          ))}
        </ul>
      )}
    </Panel>
  )
}

function PinsPanel({ onChange }: { onChange: () => void }) {
  const [version, setVersion] = useState(0)
  const pins = useFetch<PinRow[]>('/api/engineering/pins', version)
  const [err, setErr] = useState('')
  const set = async (engineer_id: number, blueprint: string) => {
    try {
      await api.post('/api/engineering/pins', { engineer_id, blueprint })
      setErr('')
      setVersion((v) => v + 1)
      onChange()
    } catch (e) {
      setErr(`Could not save the pin: ${(e as Error).message}`)
    }
  }
  if (!pins.data || pins.data.length === 0) return null
  return (
    <Panel title="Pinned blueprints" tight>
      <p className="small muted" style={{ padding: '10px 14px 0' }}>
        Each engineer can hold one pinned blueprint, which the Remote Workshop can then start on a fresh module from any station. You pin it in game at the engineer's workshop. The journal does not record pins, so set yours here and the trip advice above takes them into account.
      </p>
      <ErrorLine error={err || pins.error} />
      <table className="grid">
        <tbody>
          {pins.data.map((r) => (
            <tr key={r.engineer_id}>
              <td style={{ width: 240 }}>
                <a href={`#/engineers/ship/${r.engineer_id}`}>{r.name}</a>
              </td>
              <td>
                <select value={r.pinned} onChange={(e) => set(r.engineer_id, e.target.value)}>
                  <option value="">Nothing pinned</option>
                  {r.options.map((o) => (
                    <option key={o.blueprint} value={o.blueprint}>
                      {o.module}: {blueprintName(o.blueprint)}
                    </option>
                  ))}
                </select>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </Panel>
  )
}
