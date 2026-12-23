import { useMemo, useState } from 'react'
import { api } from '../api'
import { cr, ly, mcr, num } from '../format'
import type { CommanderState, ExoGaps, ExoNearest } from '../types'
import { Badge, Empty, ErrorLine, Grav, Ext, OpenIn, Panel, PlotIt, Stat, useFetch } from '../ui'

interface Candidate {
  symbol: string
  name: string
  genus: string
  value: number | null
  colony_m: number | null
  share: number | null
  place_bound: boolean
  outside: boolean
}
interface GenusRow {
  genus_symbol: string
  genus: string
  species: Candidate[]
  low: number
  high: number
  share: number | null
  confirmed: boolean
  colony_m: number | null
}
interface BioBody {
  body: string
  body_id: number
  distance_ls: number
  planet_class: string
  atmosphere: string
  gravity_g: number
  temperature: number
  pressure_atm: number
  volcanism: string
  landable: boolean
  signals: number
  mapped: boolean
  genera: GenusRow[]
  known: { name: string; genus: string; value: number; symbol: string }[]
  low: number
  high: number
  first_footfall: boolean | null
  done: string[]
  multiplier: number
}
interface Sampling {
  species: string
  variant: string
  genus: string
  body: string
  system: string
  stage: number
  colony_m: number | null
  value: number | null
  distances: (number | null)[]
  far_enough: boolean | null
  positioned: boolean
}
interface ExoView {
  system: string
  odyssey: boolean
  sampling: Sampling | null
  unsold: {
    rows: { system: string; body: string; species: string; genus: string; variant: string; value: number | null; first_footfall: boolean | null; timestamp: string }[]
    base: number
    best: number
    unknown: number
    multiplier: number
  }
  rank: { rank: number; name: string; progress: number; next: string | null; to_next: number | null }
  bodies: BioBody[]
  bodies_scanned: number
  system_body_count: number
}
interface SpeciesRow {
  symbol: string
  name: string
  genus: string
  value: number | null
  colony_m: number | null
  finds: number
  atmospheres: string[]
  bodies: string[]
  gravity_g: [number, number] | null
  temperature: [number, number] | null
  needs: string[]
}

const atm = (a: string) => (a === 'None' ? 'no atmosphere' : a.replace(/Rich$/, '-rich').replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase())
const bodyClass = (b: string) => b.replace(/ body$/, '').toLowerCase()
const span = (low: number, high: number) => (!high ? 'unknown' : low === high ? mcr(high) : `${mcr(low)} to ${mcr(high)}`)

export function Exobiology({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const v = useFetch<ExoView>('/api/exobiology', state.version)
  const d = v.data
  return (
    <div className="stack">
      <div>
        <h1>Exobiology</h1>
        <p className="sub">
          What the samples aboard are worth, which species the bodies in this system can carry, how far to walk between samples, and where to find more. Species conditions and values come from commanders' shared finds (the{' '}
          <Ext href="https://github.com/arne-fuchs/edcas-client">edcas-client</Ext> data), colony ranges from the <Ext href="https://elite-dangerous.fandom.com/wiki/Exobiologist">wiki</Ext>.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {d && !d.odyssey && <div className="tip warn">Odyssey is off in this session. Exobiology needs the Odyssey client and the Artemis suit.</div>}
      {d && !Object.values(state.odyssey.suits_owned).some((s) => /exploration|artemis/i.test(s)) && (
        <div className="tip warn">
          No Artemis suit in your journal yet, and only the Artemis carries the Genetic Sampler.{' '}
          <a href="#/path/suit/explorationsuit" onClick={(e) => (e.preventDefault(), nav('path/suit/explorationsuit'))}>
            Where to buy one, what it costs, and the route there
          </a>
        </div>
      )}
      {d && (
        <div className="stat-row">
          <Stat value={num(d.unsold.rows.length)} label="Samples aboard, unsold" />
          <Stat value={mcr(d.unsold.base)} label="Base value" />
          <Stat value={mcr(d.unsold.best)} label={`If first logged (x${d.unsold.multiplier} where you had first footfall)`} />
          <Stat value={d.rank.name} label={d.rank.next ? `Exobiologist, ${mcr(d.rank.to_next)} to ${d.rank.next}` : 'Exobiologist'} />
        </div>
      )}
      {d && (d.sampling || d.unsold.rows.length > 0) && (
        <div className="cols">
          {d.sampling && <SamplingPanel s={d.sampling} />}
          {d.unsold.rows.length > 0 && <UnsoldPanel u={d.unsold} />}
        </div>
      )}
      {d && <SystemPanel d={d} />}
      {d && <LoopPanel state={state} nav={nav} />}
      <GapsPanel state={state} />
      <SpeciesPanel />
    </div>
  )
}

function SamplingPanel({ s }: { s: Sampling }) {
  return (
    <Panel title="In the sampler">
      <div className="stack">
        <div>
          <div style={{ fontSize: 18, fontWeight: 600 }}>{s.species}</div>
          <div className="small muted">
            {s.variant || s.genus} · {s.body} · {s.value ? mcr(s.value) : 'value unknown'}
          </div>
        </div>
        <div className="btn-row">
          {[1, 2, 3].map((n) => (
            <span key={n} className={`dot ${n <= s.stage ? 'ok' : 'off'}`} title={`Sample ${n}`} />
          ))}
          <span className="small">{s.stage} of 3 samples</span>
        </div>
        {s.colony_m ? (
          <div className="small">
            Colony range {num(s.colony_m)} m: take the next sample at least {num(s.colony_m)} m from every earlier one. Starting another species throws these samples away.
          </div>
        ) : (
          <div className="small muted">No published colony range for this genus yet.</div>
        )}
        {s.positioned ? (
          <ul className="list">
            {s.distances.map((m, i) => (
              <li key={i}>
                <span className={`dot ${m == null ? 'off' : s.colony_m && m >= s.colony_m ? 'ok' : 'warn'}`} />
                <div className="what">
                  Sample {i + 1}: {m == null ? 'position not recorded' : `${num(m)} m away`}
                  {m != null && s.colony_m && m < s.colony_m ? <span className="muted">, {num(s.colony_m - m)} m to go</span> : null}
                </div>
              </li>
            ))}
          </ul>
        ) : (
          <div className="small muted">Distances to earlier samples show here while you are on {s.body}.</div>
        )}
        {s.far_enough && <div className="tip">Far enough from every earlier sample: take the next one.</div>}
      </div>
    </Panel>
  )
}

function UnsoldPanel({ u }: { u: ExoView['unsold'] }) {
  return (
    <Panel title="Unsold samples" actions={<a href="#/finders/service/vista">Nearest Vista Genomics</a>} tight>
      <table className="grid">
        <thead>
          <tr>
            <th>Species</th>
            <th>Body</th>
            <th className="num">Value</th>
          </tr>
        </thead>
        <tbody>
          {u.rows.map((r, i) => (
            <tr key={`${r.body}-${r.species}-${i}`}>
              <td>
                {r.species}
                {r.first_footfall && (
                  <>
                    {' '}
                    <Badge tone="ok">first footfall</Badge>
                  </>
                )}
                <div className="small muted">{r.variant}</div>
              </td>
              <td className="small">{r.body}</td>
              <td className="num mono">{r.value ? cr(r.value) : 'unknown'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="small muted" style={{ padding: '8px 12px' }}>
        Base {cr(u.base)}
        {u.best > u.base ? `, up to ${cr(u.best)} where you were first to log a species (x${u.multiplier})` : ''}. Samples are lost with the ship: sell before a risky stretch.
      </div>
    </Panel>
  )
}

function SystemPanel({ d }: { d: ExoView }) {
  const title = `Biology in ${d.system || 'this system'}`
  if (d.bodies.length === 0) {
    return (
      <Panel title={title}>
        <Empty>
          {d.bodies_scanned
            ? 'No body scanned here shows biological signals.'
            : 'Nothing scanned here yet. Honk and open the FSS; bodies with biological signals show here with the species they can carry.'}
        </Empty>
      </Panel>
    )
  }
  return (
    <Panel title={title} tight>
      <table className="grid">
        <thead>
          <tr>
            <th>Body</th>
            <th>Conditions</th>
            <th>What can grow there</th>
            <th className="num">Worth</th>
          </tr>
        </thead>
        <tbody>
          {d.bodies.map((b) => (
            <tr key={b.body_id}>
              <td style={{ minWidth: 160 }}>
                <b>{b.body}</b>
                <div className="small muted">{num(b.distance_ls)} ls</div>
                <div className="small">
                  {b.signals ? `${b.signals} biological` : ''} {b.mapped ? <Badge>mapped</Badge> : null} {b.first_footfall ? <Badge tone="ok">first footfall</Badge> : null}
                  {!b.landable && <Badge tone="warn">not landable</Badge>}
                </div>
              </td>
              <td className="small" style={{ minWidth: 150 }}>
                {bodyClass(b.planet_class)}, {atm(b.atmosphere)}
                <div className="muted">
                  <Grav g={b.gravity_g} /> · {num(b.temperature)} K{b.pressure_atm ? ` · ${b.pressure_atm} atm` : ''}
                  {b.volcanism ? ` · ${b.volcanism}` : ''}
                </div>
              </td>
              <td className="small">
                {b.known.length > 0 && (
                  <div style={{ marginBottom: 4 }}>
                    <Badge tone="accent">found by others</Badge> {b.known.map((k) => `${k.name} ${mcr(k.value)}`).join(', ')}
                  </div>
                )}
                {!b.mapped && b.signals > 0 && b.known.length === 0 && <div className="muted">Map it with the surface scanner to see which genera are there.</div>}
                {b.genera.map((g) => (
                  <div key={g.genus_symbol}>
                    <b>{g.genus}</b>{' '}
                    <span className="muted">
                      {g.species.every((sp) => sp.outside)
                        ? `${g.confirmed ? 'on this body, ' : ''}nearest fit, outside the conditions it was found in`
                        : g.confirmed
                          ? 'on this body'
                          : g.share != null
                            ? `found on ${Math.round(g.share * 100)}% of bodies like this`
                            : 'possible'}
                      {g.colony_m ? `, ${g.colony_m} m apart` : ''}:
                    </span>{' '}
                    {g.species.map((sp, i) => (
                      <span key={sp.symbol}>
                        {i ? ', ' : ''}
                        {sp.name.replace(`${g.genus} `, '')} {sp.value ? mcr(sp.value) : '?'}
                        {b.done.includes(sp.symbol) ? ' (scanned)' : ''}
                      </span>
                    ))}
                  </div>
                ))}
                {b.genera.length === 0 && b.known.length === 0 && <div className="muted">No known species fits these conditions.</div>}
              </td>
              <td className="num">
                {span(b.low, b.high)}
                {b.first_footfall && b.high ? <div className="small ok">up to {mcr(b.high * b.multiplier)} if first logged</div> : null}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <div className="small muted" style={{ padding: '8px 12px' }}>
        A body shows every species its conditions allow, so the list is longer than what grows; each body carries one species per genus. The percentage is how often the genus was found on scanned bodies like this one.
        {d.system_body_count ? ` ${d.bodies_scanned} of ${d.system_body_count} bodies scanned.` : ''}
      </div>
    </Panel>
  )
}

function LoopPanel({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const ship = state.current_ship_id != null ? state.ships[String(state.current_ship_id)] : undefined
  const [radius, setRadius] = useState('25')
  const [systems, setSystems] = useState('10')
  const [minValue, setMinValue] = useState('3000000')
  const [maxLs, setMaxLs] = useState('5000')
  const [range, setRange] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const plot = async () => {
    setBusy(true)
    setErr('')
    try {
      await api.post('/api/routes', {
        kind: 'exobiology',
        radius: Number(radius) || 25,
        max_results: Number(systems) || 10,
        min_value: Number(minValue),
        max_distance: maxLs ? Number(maxLs) : null,
        range: range ? Number(range) : null,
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
    <Panel title="Find more: a loop of bio-rich systems">
      <div className="stack">
        <p className="small muted" style={{ margin: 0 }}>
          Spansh picks systems near you whose bodies have species other commanders found and shared, worth at least the value below, and orders them into a loop back here. Those bodies have been sampled before, so they pay base value; unexplored bodies near the route can still pay x5.
        </p>
        <div>
          <div className="field">
            <label htmlFor="exo-radius">Within (ly of {state.location.system || 'here'})</label>
            <input id="exo-radius" type="number" min={5} max={500} value={radius} onChange={(e) => setRadius(e.target.value)} />
          </div>
          <div className="field">
            <label htmlFor="exo-systems">Systems to visit</label>
            <input id="exo-systems" type="number" min={1} max={100} value={systems} onChange={(e) => setSystems(e.target.value)} />
          </div>
          <div className="field">
            <label htmlFor="exo-min">Each species worth at least</label>
            <select id="exo-min" value={minValue} onChange={(e) => setMinValue(e.target.value)}>
              {[1000000, 3000000, 5000000, 10000000, 15000000].map((n) => (
                <option key={n} value={n}>
                  {mcr(n)}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="exo-ls">Body at most (ls from arrival)</label>
            <select id="exo-ls" value={maxLs} onChange={(e) => setMaxLs(e.target.value)}>
              {['1000', '5000', '20000', ''].map((n) => (
                <option key={n} value={n}>
                  {n ? `${num(Number(n))} ls` : 'any distance'}
                </option>
              ))}
            </select>
          </div>
          <div className="field">
            <label htmlFor="exo-range">Jump range (ly)</label>
            <input id="exo-range" type="number" min={1} step={0.01} value={range} onChange={(e) => setRange(e.target.value)} placeholder={ship?.max_jump_range ? String(Math.round(ship.max_jump_range * 100) / 100) : 'e.g. 45'} />
          </div>
        </div>
        <ErrorLine error={err} />
        <div className="btn-row">
          <button className="btn primary" onClick={plot} disabled={busy}>
            {busy ? 'Sending to Spansh' : 'Plot the loop'}
          </button>
          <span className="small faint">
            Opens on the Route page, which follows your jumps. From <Ext href="https://spansh.co.uk/exobiology">Spansh</Ext>.
          </span>
        </div>
      </div>
    </Panel>
  )
}

function SpeciesPanel() {
  const s = useFetch<SpeciesRow[]>('/api/exobiology/species', 0)
  const [q, setQ] = useState('')
  const [genus, setGenus] = useState('')
  const genera = useMemo(() => [...new Set((s.data || []).map((r) => r.genus))].sort(), [s.data])
  const rows = (s.data || []).filter((r) => (!genus || r.genus === genus) && (!q || `${r.name} ${r.atmospheres.join(' ')} ${r.bodies.join(' ')}`.toLowerCase().includes(q.toLowerCase())))
  return (
    <Panel
      title={`Species (${(s.data || []).length})`}
      tight
      actions={
        <div className="btn-row">
          <select value={genus} onChange={(e) => setGenus(e.target.value)}>
            <option value="">Every genus</option>
            {genera.map((g) => (
              <option key={g} value={g}>
                {g}
              </option>
            ))}
          </select>
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filter: name, atmosphere, body" />
        </div>
      }
    >
      <ErrorLine error={s.error} />
      <table className="grid">
        <thead>
          <tr>
            <th>Species</th>
            <th className="num">Value</th>
            <th className="num">Colony</th>
            <th>Found in</th>
            <th>On</th>
            <th className="num">Gravity</th>
            <th className="num">Temperature</th>
            <th>Needs</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.symbol}>
              <td>
                {r.name}
                <div className="small muted">
                  {r.genus} · {num(r.finds)} finds
                </div>
              </td>
              <td className="num mono">{r.value ? mcr(r.value) : 'unknown'}</td>
              <td className="num mono">{r.colony_m ? `${r.colony_m} m` : ''}</td>
              <td className="small">{r.atmospheres.map(atm).join(', ')}</td>
              <td className="small">{r.bodies.map(bodyClass).join(', ')}</td>
              <td className="num small">{r.gravity_g ? `${r.gravity_g[0]} to ${r.gravity_g[1]} g` : ''}</td>
              <td className="num small">{r.temperature ? `${r.temperature[0]} to ${r.temperature[1]} K` : ''}</td>
              <td className="small">{r.needs.join('; ')}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Panel>
  )
}

function GapsPanel({ state }: { state: CommanderState }) {
  const g = useFetch<ExoGaps>('/api/exobiology/gaps', state.version)
  const [all, setAll] = useState(false)
  const [open, setOpen] = useState('')
  const d = g.data
  if (!d) return <ErrorLine error={g.error} />
  const rows = all ? d.rows : d.rows.slice(0, 12)
  const since = d.since ? new Date(d.since).toLocaleDateString('en-US', { day: 'numeric', month: 'short', year: 'numeric' }) : ''
  const codex = Object.entries(d.codex)
  return (
    <Panel title={`Not analyzed yet: ${d.rows.length} of ${d.total} species`} tight>
      <p className="small muted" style={{ margin: '8px 12px' }}>
        From the journals on this PC{since ? `, which start ${since}` : ''}: a species counts once all three samples are analyzed. Older journals copied into the journal folder fill this in.
        {codex.length > 0 && ` Codex entries in them: ${codex.map(([c, n]) => `${num(n)} ${c.toLowerCase()}`).join(', ')}, across ${d.regions.length} region${d.regions.length === 1 ? '' : 's'}.`}{' '}
        "Nearest known" asks Spansh for the closest bodies where commanders logged the species and shared it.
      </p>
      {d.rows.length === 0 ? (
        <Empty>Every species in the catalog is analyzed in these journals.</Empty>
      ) : (
        <table className="grid">
          <thead>
            <tr>
              <th>Species</th>
              <th className="num">Value</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <GapRow key={r.symbol} r={r} open={open === r.name} onToggle={() => setOpen(open === r.name ? '' : r.name)} here={state.location.system} />
            ))}
          </tbody>
        </table>
      )}
      {d.rows.length > 12 && (
        <div className="btn-row" style={{ margin: '8px 12px' }}>
          <button className="btn small" onClick={() => setAll(!all)}>
            {all ? 'Show the 12 dearest' : `Show all ${d.rows.length}`}
          </button>
        </div>
      )}
    </Panel>
  )
}

function GapRow({ r, open, onToggle, here }: { r: ExoGaps['rows'][number]; open: boolean; onToggle: () => void; here: string }) {
  const n = useFetch<ExoNearest>(open ? `/api/exobiology/nearest?species=${encodeURIComponent(r.name)}` : null, 0)
  return (
    <>
      <tr>
        <td>
          {r.name} {r.seen && <Badge tone="accent">seen, not analyzed</Badge>}
          <div className="small muted">
            {r.genus} · {num(r.finds)} finds shared
          </div>
        </td>
        <td className="num">{r.value ? mcr(r.value) : 'unknown'}</td>
        <td style={{ whiteSpace: 'nowrap' }}>
          <button className="btn small" onClick={onToggle}>
            {open ? 'Hide' : 'Nearest known'}
          </button>
        </td>
      </tr>
      {open && (
        <tr>
          <td colSpan={3}>
            <ErrorLine error={n.error} />
            {n.loading && <span className="small muted">Asking Spansh.</span>}
            {n.data && n.data.rows.length === 0 && <span className="small muted">Spansh has no shared find of it.</span>}
            {n.data &&
              n.data.rows.map((b) => (
                <div key={b.body} className="small" style={{ marginBottom: 4 }}>
                  <strong>{b.body}</strong> <span className="muted">{ly(b.distance_ly)}, {num(b.distance_ls)} Ls from arrival, <Grav g={b.gravity_g} />{b.variants.length ? `, ${b.variants.join(', ')}` : ''}</span>
                  {b.where.length > 0 && <span className="faint"> at {b.where.map((w) => `${w.lat}, ${w.lon}`).join('; ')}</span>} <PlotIt system={b.system} here={here} /> <OpenIn system={b.system} />
                </div>
              ))}
            {n.data?.spansh_url && <Ext href={n.data.spansh_url}>More on Spansh</Ext>}
          </td>
        </tr>
      )}
    </>
  )
}
