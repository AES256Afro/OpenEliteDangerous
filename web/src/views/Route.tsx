import { useEffect, useState } from 'react'
import { api } from '../api'
import { ly, mcr, num } from '../format'
import type { ActiveRoute, CommanderState, RouteStop, RouteView } from '../types'
import { Badge, Empty, ErrorLine, Ext, Panel, Stat, useFetch } from '../ui'

const ALGO_LABEL: Record<string, string> = {
  beam: 'Beam: fewest jumps, usually best and quickest',
  fuel: 'Fuel: least fuel, many short jumps',
  fuel_jumps: 'Fuel and jumps: saves fuel with fewer jumps',
  guided: 'Guided: follows a neutron route',
  optimistic: 'Optimistic: older, kept for comparison',
  pessimistic: 'Pessimistic: older, single quick pass',
}

export function Route({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const [tick, setTick] = useState(0)
  const v = useFetch<RouteView>('/api/routes', state.version + tick)
  const [view, setView] = useState<RouteView | null>(null)
  const data = view ?? v.data
  const running = data?.route?.state === 'running'

  useEffect(() => {
    if (v.data) setView(v.data)
  }, [v.data])
  useEffect(() => {
    if (!running) return
    const t = window.setTimeout(() => setTick((n) => n + 1), 2000)
    return () => window.clearTimeout(t)
  }, [running, v.data])

  const clear = async () => {
    setView(await api.del<RouteView>('/api/routes'))
  }

  return (
    <div className="stack">
      <div>
        <h1>Route</h1>
        <p className="sub">
          Plot a route with Spansh from where you are, using your ship's frame shift drive from the journal. The app follows your jumps and tells you the next system to plot to in the galaxy map.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {data?.route && <Active r={data.route} here={data.here} onClear={clear} nav={nav} />}
      {data && <PlotForm view={data} initialTo={route[1] ? decodeURIComponent(route[1]) : ''} onPlotted={setView} hasRoute={!!data.route} />}
    </div>
  )
}

function PlotForm({ view, initialTo, onPlotted, hasRoute }: { view: RouteView; initialTo: string; onPlotted: (v: RouteView) => void; hasRoute: boolean }) {
  const cur = view.ships.find((s) => s.current) || view.ships[0]
  const [kind, setKind] = useState<'neutron' | 'galaxy'>('neutron')
  const [source, setSource] = useState('')
  const [destination, setDestination] = useState(initialTo)
  const [via, setVia] = useState('')
  const [shipId, setShipId] = useState<number | null>(cur?.ship_id ?? null)
  const ship = view.ships.find((s) => s.ship_id === shipId) || null
  const [range, setRange] = useState('')
  const [boost, setBoost] = useState<number | null>(null)
  const [cargo, setCargo] = useState('0')
  const [algorithm, setAlgorithm] = useState('beam')
  const [useBoost, setUseBoost] = useState(true)
  const [inject, setInject] = useState(false)
  const [refuel, setRefuel] = useState(true)
  const [noSecondary, setNoSecondary] = useState(false)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')

  useEffect(() => setDestination(initialTo), [initialTo])

  const plot = async () => {
    setBusy(true)
    setErr('')
    try {
      const body = {
        kind,
        source: source.trim(),
        destination: destination.trim(),
        via: kind === 'neutron' ? via.split(',').map((x) => x.trim()).filter(Boolean) : [],
        ship_id: shipId,
        range: range ? Number(range) : null,
        supercharge_multiplier: boost,
        cargo: Number(cargo) || 0,
        algorithm,
        use_supercharge: useBoost,
        use_injections: inject,
        refuel_every_scoopable: refuel,
        exclude_secondary: noSecondary,
      }
      onPlotted(await api.post<RouteView>('/api/routes', body))
    } catch (e) {
      setErr((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <Panel title={hasRoute ? 'Plot a new route (replaces the one above)' : 'Plot a route'}>
      <div className="stack">
        <div className="seg">
          <button className={kind === 'neutron' ? 'active' : ''} onClick={() => setKind('neutron')}>
            Neutron highway
          </button>
          <button className={kind === 'galaxy' ? 'active' : ''} onClick={() => setKind('galaxy')}>
            Jump by jump
          </button>
        </div>
        <p className="small muted" style={{ margin: 0 }}>
          {kind === 'neutron'
            ? 'For long trips: Spansh routes you through neutron stars, whose jet cones supercharge the next jump. It only needs a jump range and does not plan fuel.'
            : "Every jump with fuel and scooping worked out from this ship's drive, mass and tanks, with neutron boosts where they help. Best up to a few thousand light years; Spansh gives it a minute to search."}{' '}
          For a loop of bio-rich systems, use <a href="#/exobiology">Exobiology</a>; for bodies worth scanning and mapping, <a href="#/exploration">Exploration</a>.
        </p>
        <div>
          <div className="field">
            <label>From</label>
            <input value={source} onChange={(e) => setSource(e.target.value)} placeholder={view.here || 'Current system'} />
          </div>
          <div className="field">
            <label>To</label>
            <input value={destination} onChange={(e) => setDestination(e.target.value)} placeholder="System name, e.g. Colonia" />
          </div>
          {kind === 'neutron' && (
            <div className="field">
              <label>Via (optional, comma separated, in order)</label>
              <input value={via} onChange={(e) => setVia(e.target.value)} placeholder="e.g. Sagittarius A*, Beagle Point" />
            </div>
          )}
          <div className="field">
            <label>Ship</label>
            <select value={shipId ?? ''} onChange={(e) => setShipId(e.target.value ? Number(e.target.value) : null)}>
              {view.ships.map((s) => (
                <option key={s.ship_id} value={s.ship_id}>
                  {s.ship_name} · {ly(s.jump_range, 2)}
                  {s.current ? ' (current)' : ''}
                </option>
              ))}
              <option value="">Another ship (type the range)</option>
            </select>
          </div>
          {kind === 'neutron' ? (
            <>
              <div className="field">
                <label>Jump range (ly)</label>
                <input type="number" min={1} step={0.01} value={range} onChange={(e) => setRange(e.target.value)} placeholder={ship ? String(ship.jump_range) : 'e.g. 45'} />
              </div>
              <div className="field">
                <label>Neutron boost</label>
                <select value={boost ?? ship?.supercharge_multiplier ?? 4} onChange={(e) => setBoost(Number(e.target.value))}>
                  <option value={4}>x4 (every drive but one)</option>
                  <option value={6}>x6 (Caspian Mk II supercharge optimized drive)</option>
                </select>
              </div>
            </>
          ) : (
            <>
              <div className="field">
                <label>Cargo carried (t)</label>
                <input type="number" min={0} max={ship?.cargo_capacity || undefined} value={cargo} onChange={(e) => setCargo(e.target.value)} />
              </div>
              <div className="field">
                <label>How Spansh searches</label>
                <select value={algorithm} onChange={(e) => setAlgorithm(e.target.value)}>
                  {view.algorithms.map((a) => (
                    <option key={a} value={a}>
                      {ALGO_LABEL[a] || a}
                    </option>
                  ))}
                </select>
              </div>
            </>
          )}
        </div>
        {kind === 'galaxy' && (
          <div className="btn-row" style={{ flexWrap: 'wrap', gap: 16 }}>
            <label className="small">
              <input type="checkbox" checked={useBoost} onChange={(e) => setUseBoost(e.target.checked)} /> Use neutron boosts
            </label>
            <label className="small">
              <input type="checkbox" checked={inject} onChange={(e) => setInject(e.target.checked)} /> FSD injections (synthesis) only where there is no other way on
            </label>
            <label className="small">
              <input type="checkbox" checked={refuel} onChange={(e) => setRefuel(e.target.checked)} /> Refuel at every scoopable star
            </label>
            <label className="small">
              <input type="checkbox" checked={noSecondary} onChange={(e) => setNoSecondary(e.target.checked)} /> Leave out secondary stars
            </label>
          </div>
        )}
        {kind === 'galaxy' && !ship && <div className="tip warn">Jump by jump needs a ship whose modules the journal has shown. Board the ship once, or use the neutron highway with a typed range.</div>}
        <ErrorLine error={err} />
        <div className="btn-row">
          <button className="btn primary" onClick={plot} disabled={busy || !destination.trim() || (kind === 'galaxy' && !ship)}>
            {busy ? 'Sending to Spansh' : 'Plot route'}
          </button>
          <span className="small faint">
            Routes come from <Ext href="https://spansh.co.uk/plotter">Spansh</Ext>, a free community service run by one volunteer.
          </span>
        </div>
      </div>
    </Panel>
  )
}

function Active({ r, here, onClear, nav }: { r: ActiveRoute; here: string; onClear: () => void; nav: (to: string) => void }) {
  const [copied, setCopied] = useState('')
  const copy = async (name: string) => {
    try {
      await navigator.clipboard.writeText(name)
      setCopied(name)
      window.setTimeout(() => setCopied(''), 1500)
    } catch {
      /* clipboard refused */
    }
  }
  const title = (
    <>
      {r.source} {r.destination ? `to ${r.destination}` : 'and back'} <Badge>{KIND_LABEL[r.kind]}</Badge>
    </>
  )
  const actions = (
    <div className="btn-row">
      <Ext href={r.spansh_url}>Open on Spansh</Ext>
      <button className="btn small" onClick={() => nav(r.next != null && r.path[r.next] ? `map/${encodeURIComponent(r.path[r.next].system)}` : 'map')} title="Centers the map on the next stop">
        Show on map
      </button>
      <button className="btn small" onClick={onClear}>
        Clear route
      </button>
    </div>
  )
  if (r.state === 'running') {
    return (
      <Panel title={title} actions={actions}>
        <p className="small">Spansh is plotting this route. Jump by jump can take up to a minute; the page fills in when it is done.</p>
      </Panel>
    )
  }
  if (r.state === 'error') {
    return (
      <Panel title={title} actions={actions}>
        <div className="tip bad">Spansh could not plot this route: {r.error}</div>
      </Panel>
    )
  }
  const next = r.next != null ? r.path[r.next] : null
  const arrived = r.reached >= r.path.length - 1
  const at = r.path[r.reached]
  const loop = r.kind === 'exobiology' || r.kind === 'riches'
  const jumpsToNext = r.next == null ? 0 : loop ? r.path[r.next].jumps || 1 : r.next - r.reached
  const stopJumps = (i: number) => {
    let prev = i - 1
    while (prev > 0 && !r.path[prev].waypoint) prev--
    return i === 0 ? 0 : i - prev
  }
  return (
    <Panel title={title} actions={actions}>
      <div className="stack">
        <div className="stat-row">
          <Stat value={num(r.total_jumps)} label="Jumps in all" />
          <Stat value={r.jumps_left != null ? num(r.jumps_left) : '?'} label="Jumps left" />
          <Stat value={ly(r.distance, 0)} label="Distance" />
          <Stat value={r.ship || 'typed range'} label="Ship" />
        </div>
        {arrived ? (
          <div className="tip">You have arrived at {r.destination || r.source}.</div>
        ) : (
          next && (
            <div className="tip">
              <div className="btn-row" style={{ justifyContent: 'space-between' }}>
                <div>
                  <div className="small muted">Next system to plot to{jumpsToNext > 1 ? `, ${jumpsToNext} jumps` : ', one jump'}</div>
                  <div style={{ fontSize: 20, fontWeight: 600, margin: '2px 0' }}>{next.system}</div>
                  <StopNotes s={next} permit={r.permits[next.system.toLowerCase()]} />
                  {next.bodies && next.bodies.length > 0 && <BodyList bodies={next.bodies} />}
                </div>
                <button className="btn primary" onClick={() => copy(next.system)} title="Paste it into the search box of the in-game galaxy map">
                  {copied === next.system ? 'Copied' : 'Copy name'}
                </button>
              </div>
              {!r.on_route && here && (
                <div className="small warn" style={{ marginTop: 6 }}>
                  You are in {here}, which is not on this route. The last route system you reached is {at.system}; plot to {next.system} from where you are, or plot a new route.
                </div>
              )}
              {next.neutron && (
                <div className="small muted" style={{ marginTop: 6 }}>
                  Neutron star: throttle to zero on arrival, fly into the jet cone in supercruise until the drive is charged, and never drop to normal space inside the cone. Each boost wears the drive about one percent.
                </div>
              )}
            </div>
          )
        )}
        {r.warnings.map((w) => (
          <div key={w} className="tip warn">
            {w}
          </div>
        ))}
        <table className="grid">
          <thead>
            <tr>
              <th className="num">#</th>
              <th>System</th>
              <th className="num">{r.kind === 'galaxy' ? 'Jump' : 'Jumps'}</th>
              <th></th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {r.path.map((s, i) =>
              s.waypoint ? (
                <tr key={`${s.id64}-${i}`} className={i === r.next ? 'selected' : ''} style={i <= r.reached ? { opacity: 0.5 } : undefined}>
                  <td className="num mono">{i}</td>
                  <td>
                    {s.system}
                    {i === r.reached && <Badge tone="ok">{i === 0 && !r.on_route ? 'start' : 'here'}</Badge>}
                  </td>
                  <td className="num mono">{r.kind === 'neutron' ? stopJumps(i) || '' : loop ? s.jumps || '' : s.distance ? ly(s.distance, 1) : ''}</td>
                  <td>
                    <StopNotes s={s} permit={r.permits[s.system.toLowerCase()]} ends={i === 0 || i === r.path.length - 1} />
                    {s.bodies && s.bodies.length > 0 && <BodyList bodies={s.bodies} />}
                  </td>
                  <td>
                    <button className="btn small" onClick={() => copy(s.system)}>
                      {copied === s.system ? 'Copied' : 'Copy'}
                    </button>
                  </td>
                </tr>
              ) : null,
            )}
          </tbody>
        </table>
        {r.path.length === 0 && <Empty>Spansh returned no systems for this route.</Empty>}
      </div>
    </Panel>
  )
}

// Spansh does not plan fuel at the start and the end, so its scoopable value there means nothing.
const KIND_LABEL: Record<ActiveRoute['kind'], string> = {
  neutron: 'neutron highway',
  galaxy: 'jump by jump',
  exobiology: 'exobiology loop',
  riches: 'Road to Riches',
}

function BodyList({ bodies }: { bodies: NonNullable<RouteStop['bodies']> }) {
  return (
    <div className="small" style={{ marginTop: 4 }}>
      {bodies.map((b) => (
        <div key={b.name}>
          <b>{b.name}</b> <span className="muted">{num(b.distance_ls)} ls</span> ·{' '}
          {b.species.length > 0
            ? b.species.map((sp) => `${sp.name} ${mcr(sp.value)}`).join(', ')
            : `${b.subtype.toLowerCase()}${b.terraformable ? ', terraformable' : ''}: scan ${mcr(b.scan_value)}, mapped ${mcr(b.mapping_value)}`}
        </div>
      ))}
    </div>
  )
}

function StopNotes({ s, permit, ends }: { s: RouteStop; permit?: string; ends?: boolean }) {
  return (
    <span className="small">
      {s.neutron && <Badge tone="accent">neutron</Badge>} {s.refuel && <Badge tone="ok">scoop</Badge>} {s.scoopable === false && !s.neutron && !ends && <Badge>not scoopable</Badge>}{' '}
      {s.inject ? <Badge tone="warn">inject</Badge> : null} {permit && <Badge tone="bad">permit: {permit}</Badge>}
    </span>
  )
}
