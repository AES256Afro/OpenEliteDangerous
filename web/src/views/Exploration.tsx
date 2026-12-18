import { useState } from 'react'
import { api } from '../api'
import { ago, cr, mcr, num } from '../format'
import type { CommanderState } from '../types'
import { Badge, Empty, ErrorLine, Ext, Panel, Stat, useFetch } from '../ui'

interface BodyRow {
  body: string
  body_id: number
  kind: string
  star: boolean
  distance_ls: number
  mass: number
  terraformable: boolean
  landable: boolean
  first_discovery: boolean
  first_mapped: boolean
  mapped: boolean
  efficient: boolean
  value: number
  mapped_value: number
  gain: number
  bio: number
  worth_mapping: boolean
  notes: string[]
}
interface ExploView {
  system: string
  odyssey_bonus: boolean
  unsold: {
    systems: { system: string; bodies: number; first: number; mapped: number; value: number; best: number; since: string }[]
    value: number
    bodies: number
    first_discoveries: number
    here_unsellable: number
  }
  here: { bodies: BodyRow[]; scanned: number; count: number; all_found: boolean; value: number; if_mapped: number; worth_mapping: string[] }
  edsm: { value: number; mapped: number; url: string; unscanned: { body: string; distance_ls: number | null; value: number | null }[] } | null
  rank: { rank: number; name: string; progress: number; next: string | null; to_next: number | null }
  sold_total: number
  rules: string[]
}

export function Exploration({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const v = useFetch<ExploView>('/api/exploration', state.version)
  const d = v.data
  return (
    <div className="stack">
      <div>
        <h1>Exploration</h1>
        <p className="sub">
          What the data aboard is worth at Universal Cartographics, which bodies in this system pay for the trip to map them, and where to find more. Values use the community formula (
          <Ext href="https://forums.frontier.co.uk/threads/exploration-value-formulae.232000/">MattG's thread</Ext>), checked against Spansh's estimates and the{' '}
          <Ext href="https://elite-dangerous.fandom.com/wiki/Explorer">wiki</Ext>
          {d?.odyssey_bonus === false ? '; your journal is from a 3.x client, so the Odyssey mapping bonus is left out' : ''}.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {d && (
        <div className="stat-row">
          <Stat value={mcr(d.unsold.value)} label={`Data aboard, ${num(d.unsold.bodies)} bodies`} />
          <Stat value={num(d.unsold.systems.length)} label="Systems not sold" />
          <Stat value={num(d.unsold.first_discoveries)} label="First discoveries (x2.6)" />
          <Stat value={d.rank.name} label={d.rank.next ? `Explorer, ${mcr(d.rank.to_next)} to ${d.rank.next}` : 'Explorer'} />
        </div>
      )}
      {d && d.unsold.here_unsellable > 0 && (
        <div className="tip warn">
          {mcr(d.unsold.here_unsellable)} of it is from {d.system}: data cannot be sold within 20 ly of the system it was scanned in.
        </div>
      )}
      {d && <HerePanel d={d} />}
      {d && d.unsold.systems.length > 0 && <UnsoldPanel d={d} />}
      {d && <RichesPanel state={state} nav={nav} />}
      {d && d.rules.length > 0 && (
        <Panel title="Rules that cost money">
          <ul style={{ margin: 0, paddingLeft: 18 }}>
            {d.rules.map((r) => (
              <li key={r} className="small" style={{ marginBottom: 4 }}>
                {r}
              </li>
            ))}
          </ul>
        </Panel>
      )}
    </div>
  )
}

function HerePanel({ d }: { d: ExploView }) {
  const h = d.here
  const title = `Bodies in ${d.system || 'this system'}`
  const progress = h.count ? `${h.scanned} of ${h.count} bodies scanned${h.all_found ? ', all found' : ''}` : `${h.scanned} scanned`
  if (h.bodies.length === 0) {
    return (
      <Panel title={title}>
        <Empty>Nothing scanned here yet. Honk, then open the FSS: each body you resolve shows here with what it pays now and mapped.</Empty>
        {d.edsm && <EdsmLine e={d.edsm} />}
      </Panel>
    )
  }
  return (
    <Panel title={title} actions={<span className="small muted">{progress}</span>} tight>
      <table className="grid">
        <thead>
          <tr>
            <th>Body</th>
            <th>Type</th>
            <th className="num">Arrival</th>
            <th className="num">Now</th>
            <th className="num">Mapped</th>
            <th>Map it?</th>
          </tr>
        </thead>
        <tbody>
          {h.bodies.map((b) => (
            <tr key={b.body_id}>
              <td>
                <b>{b.body}</b>
                <div className="small">
                  {b.first_discovery && <Badge tone="ok">first discovery</Badge>} {b.first_mapped && !b.mapped && <Badge tone="accent">never mapped</Badge>}{' '}
                  {b.bio > 0 && <a href="#/exobiology">{b.bio} biological</a>}
                </div>
                {b.notes.length > 0 && <div className="small muted">{b.notes.join('; ')}</div>}
              </td>
              <td className="small">
                {b.kind}
                <div className="muted">{b.star ? `${b.mass} solar masses` : `${b.mass} Earth masses`}</div>
              </td>
              <td className="num small">{num(b.distance_ls)} ls</td>
              <td className="num mono">{cr(b.value)}</td>
              <td className="num mono">{b.star ? '' : cr(b.mapped_value)}</td>
              <td className="small">
                {b.mapped ? (
                  <Badge tone="ok">{b.efficient ? 'mapped, efficient' : 'mapped'}</Badge>
                ) : b.worth_mapping ? (
                  <Badge tone="warn">worth it: +{mcr(b.gain)}</Badge>
                ) : b.star ? (
                  ''
                ) : (
                  <span className="muted">+{mcr(b.gain)}</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="small muted" style={{ padding: '8px 12px' }}>
        {cr(h.value)} as scanned; {cr(h.if_mapped)} after mapping the {h.worth_mapping.length === 1 ? 'body' : `${h.worth_mapping.length} bodies`} marked worth it. Mapped values assume no more probes than the target (25% more).
        {d.edsm && <EdsmLine e={d.edsm} />}
      </div>
    </Panel>
  )
}

function EdsmLine({ e }: { e: NonNullable<ExploView['edsm']> }) {
  return (
    <div className="small muted" style={{ marginTop: 6 }}>
      <Ext href={e.url}>EDSM</Ext> puts the whole system at {mcr(e.value)} scanned, {mcr(e.mapped)} mapped (its figures leave out the Odyssey mapping bonus).
      {e.unscanned.length > 0 && (
        <>
          {' '}
          Valuable bodies you have not scanned:{' '}
          {e.unscanned.map((u) => `${u.body}${u.distance_ls != null ? ` (${num(u.distance_ls)} ls)` : ''}`).join(', ')}.
        </>
      )}
    </div>
  )
}

function UnsoldPanel({ d }: { d: ExploView }) {
  return (
    <Panel title="Data aboard, not sold" actions={<a href="#/finders/service/cartographics">Nearest Universal Cartographics</a>} tight>
      <table className="grid">
        <thead>
          <tr>
            <th>System</th>
            <th className="num">Bodies</th>
            <th className="num">First</th>
            <th className="num">Mapped</th>
            <th className="num">Value</th>
            <th className="num">If all mapped</th>
          </tr>
        </thead>
        <tbody>
          {d.unsold.systems.map((s) => (
            <tr key={s.system}>
              <td>
                {s.system}
                <div className="small muted">{ago(s.since)}</div>
              </td>
              <td className="num">{s.bodies}</td>
              <td className="num">{s.first || ''}</td>
              <td className="num">{s.mapped || ''}</td>
              <td className="num mono">{cr(s.value)}</td>
              <td className="num mono">{s.best > s.value ? cr(s.best) : ''}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="small muted" style={{ padding: '8px 12px' }}>
        Lost if the ship is destroyed. {d.sold_total ? `Sold since the journal starts: ${cr(d.sold_total)}.` : ''}
      </div>
    </Panel>
  )
}

function RichesPanel({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const ship = state.current_ship_id != null ? state.ships[String(state.current_ship_id)] : undefined
  const [radius, setRadius] = useState('50')
  const [systems, setSystems] = useState('15')
  const [minValue, setMinValue] = useState('300000')
  const [maxLs, setMaxLs] = useState('5000')
  const [range, setRange] = useState('')
  const [mapping, setMapping] = useState(true)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const plot = async () => {
    setBusy(true)
    setErr('')
    try {
      await api.post('/api/routes', {
        kind: 'riches',
        radius: Number(radius) || 50,
        max_results: Number(systems) || 15,
        min_value: Number(minValue),
        max_distance: maxLs ? Number(maxLs) : null,
        range: range ? Number(range) : null,
        use_mapping_value: mapping,
        loop: true,
      })
      nav('route')
    } catch (e) {
      setErr((e as Error).message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <Panel title="Find more: Road to Riches">
      <div className="stack">
        <p className="small muted" style={{ margin: 0 }}>
          Spansh picks systems near you with bodies worth at least the value below (Earth-like, water and ammonia worlds, terraformables) and orders them into a loop back here. Near the Bubble most of these were mapped long ago; the farther out, the more first-mapped money.
        </p>
        <div>
          <div className="field">
            <label htmlFor="rr-radius">Within (ly of {state.location.system || 'here'})</label>
            <input id="rr-radius" type="number" min={5} max={1000} value={radius} onChange={(e) => setRadius(e.target.value)} />
          </div>
          <div className="field">
            <label htmlFor="rr-systems">Systems to visit</label>
            <input id="rr-systems" type="number" min={1} max={100} value={systems} onChange={(e) => setSystems(e.target.value)} />
          </div>
          <div className="field">
            <label htmlFor="rr-min">Each body worth at least</label>
            <select id="rr-min" value={minValue} onChange={(e) => setMinValue(e.target.value)}>
              {[100000, 300000, 500000, 1000000].map((n) => (
                <option key={n} value={n}>
                  {mcr(n)}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="rr-ls">Body at most (ls from arrival)</label>
            <select id="rr-ls" value={maxLs} onChange={(e) => setMaxLs(e.target.value)}>
              {['1000', '5000', '20000', ''].map((n) => (
                <option key={n} value={n}>
                  {n ? `${num(Number(n))} ls` : 'any distance'}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="rr-range">Jump range (ly)</label>
            <input id="rr-range" type="number" min={1} step={0.01} value={range} onChange={(e) => setRange(e.target.value)} placeholder={ship?.max_jump_range ? String(Math.round(ship.max_jump_range * 100) / 100) : 'e.g. 45'} />
          </div>
          <div className="field">
            <label htmlFor="rr-map">Count mapping value</label>
            <div>
              <input id="rr-map" type="checkbox" checked={mapping} onChange={(e) => setMapping(e.target.checked)} />{' '}
              <span className="small muted">Off picks bodies on scan value alone, for a ship without a surface scanner.</span>
            </div>
          </div>
        </div>
        <ErrorLine error={err} />
        <div className="btn-row">
          <button className="btn primary" onClick={plot} disabled={busy}>
            {busy ? 'Sending to Spansh' : 'Plot the loop'}
          </button>
          <span className="small faint">
            Opens on the Route page, which follows your jumps. From <Ext href="https://spansh.co.uk/riches">Spansh</Ext>.
          </span>
        </div>
      </div>
    </Panel>
  )
}
