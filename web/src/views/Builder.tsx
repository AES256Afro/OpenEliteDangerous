import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { api } from '../api'
import { cr, num } from '../format'
import type { BuildCompare, BuilderCatalog, BuilderExport, BuilderHull, BuilderModule, BuilderSlot, BuilderStart, BuilderStats, BuilderWhere, FitModule, LoadoutsSummary } from '../types'
import { Badge, Empty, ErrorLine, KV, Panel, useFetch } from '../ui'
import { blueprintName } from './Ships'

const DRAFT_KEY = 'oed.builder.draft'
// Raise when the vendored hull data changes: a kept draft carries slots and a mass correction worked out on the old data.
const DATA_REV = 2
const SECTIONS: { key: BuilderSlot['section'][]; title: string; help: string }[] = [
  { key: ['core'], title: 'Core internals', help: 'Every one must be filled. A smaller class than the slot is allowed and saves mass.' },
  { key: ['weapon'], title: 'Hardpoints', help: 'A weapon may be smaller than its hardpoint.' },
  { key: ['utility'], title: 'Utility mounts', help: 'Shield boosters, heat sinks, chaff, point defence, scanners.' },
  { key: ['internal', 'pas'], title: 'Optional internals', help: 'Military slots take only hull, module and shield reinforcements and shield cell banks. Cargo slots take cargo racks and fuel tanks.' },
]
const RATING = 'ABCDEFGHI'

interface Draft {
  ship: string
  ship_display: string
  name: string
  source: BuilderStart['source']
  layout: BuilderSlot[]
  armour: BuilderStart['armour']
  modules: FitModule[]
  start: FitModule[]
  offset: number
  calibration: BuilderStart['calibration']
  data?: number
}

function short(n: number | null | undefined): string {
  if (n == null || !n) return '0 Cr'
  if (n >= 1e9) return `${(n / 1e9).toFixed(2)} B Cr`
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} M Cr`
  return cr(n)
}

function fromStart(r: BuilderStart): Draft {
  return {
    ship: r.ship,
    ship_display: r.ship_display,
    name: r.name,
    source: r.source,
    layout: r.layout,
    armour: r.armour,
    modules: r.modules,
    start: r.modules,
    offset: r.calibration.mass_offset || 0,
    calibration: r.calibration,
    data: DATA_REV,
  }
}

function loadDraft(): Draft | null {
  try {
    const raw = localStorage.getItem(DRAFT_KEY)
    return raw ? (JSON.parse(raw) as Draft) : null
  } catch {
    return null
  }
}

function optionsFor(slot: BuilderSlot, cat: BuilderModule[], ship: string): BuilderModule[] {
  return cat.filter((m) => {
    if (m.ships.length && !m.ships.includes(ship)) return false
    switch (slot.section) {
      case 'core':
        return !!slot.groups && slot.groups.includes(m.grp) && m.class <= slot.size
      case 'weapon':
        if (m.section !== 'weapon' || m.class > slot.size || (m.grp === 'mvr' && slot.mvr === false)) return false
        return slot.groups ? slot.groups.includes(m.grp) : true
      case 'utility':
        return m.section === 'utility'
      case 'pas':
        return m.grp === 'pas'
      case 'internal':
        if (m.section !== 'internal' || m.grp === 'pas' || m.class > slot.size) return false
        return slot.groups ? slot.groups.includes(m.grp) : true
    }
    return false
  })
}

function grouped(opts: BuilderModule[], labels: Record<string, string>): [string, BuilderModule[]][] {
  const by: Record<string, BuilderModule[]> = {}
  for (const m of opts) (by[m.grp] ||= []).push(m)
  return Object.entries(by)
    .map(([g, ms]) => [labels[g] || g, ms.sort((a, b) => b.class - a.class || RATING.indexOf(a.rating) - RATING.indexOf(b.rating) || a.name.localeCompare(b.name))] as [string, BuilderModule[]])
    .sort((a, b) => a[0].localeCompare(b[0]))
}

export function Builder({
  s,
  arg,
  nav,
  onSaved,
  renderCompare,
}: {
  s: LoadoutsSummary
  arg: string
  nav: (to: string) => void
  onSaved: () => void
  renderCompare: (r: BuildCompare) => ReactNode
}) {
  const cat = useFetch<BuilderCatalog>('/api/builder/catalog', 0)
  const hulls = useFetch<{ hulls: BuilderHull[] }>('/api/builder/hulls', 0)
  const where = useFetch<BuilderWhere>('/api/builder/where', 0)
  const [draft, setDraft] = useState<Draft | null>(null)
  const [stats, setStats] = useState<BuilderStats | null>(null)
  const [exp, setExp] = useState<BuilderExport | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [note, setNote] = useState('')
  const [msg, setMsg] = useState('')
  const [compareShip, setCompareShip] = useState<number | ''>('')
  const [compare, setCompare] = useState<BuildCompare | null>(null)
  const loadedArg = useRef<string | null>(null)

  // Open what the address asks for (ship:49, hull:python, build:3), else the last draft, else the current ship.
  useEffect(() => {
    if (loadedArg.current === arg) return
    loadedArg.current = arg
    const saved = arg ? null : loadDraft()
    if (saved && saved.data === DATA_REV) {
      setDraft(saved)
      return
    }
    if (saved) {
      const from = saved.source.kind === 'ship' ? `ship_id=${saved.source.ship_id}` : `hull=${encodeURIComponent(saved.ship)}`
      api
        .get<BuilderStart>(`/api/builder/start?${from}`)
        .then((r) => setDraft({ ...fromStart(r), name: saved.name, source: saved.source, modules: saved.modules, start: saved.start }))
        .catch(() => setDraft({ ...saved, offset: 0, calibration: { mass_offset: 0 }, data: DATA_REV }))
      return
    }
    const [kind, value] = arg.split(':')
    const q = kind === 'ship' ? `ship_id=${encodeURIComponent(value)}` : kind === 'hull' ? `hull=${encodeURIComponent(value)}` : kind === 'build' ? `build=${encodeURIComponent(value)}` : ''
    setLoading(true)
    setError('')
    api
      .get<BuilderStart>(`/api/builder/start${q ? `?${q}` : ''}`)
      .then((r) => {
        setDraft(fromStart(r))
        setStats(r.stats)
        setExp(r.export)
        setCompare(null)
      })
      .catch((e: Error) => setError(e.message.replace(/^\d{3} /, '')))
      .finally(() => setLoading(false))
  }, [arg])

  // Recompute whenever the fit changes; the server owns the formulas.
  useEffect(() => {
    if (!draft) return
    try {
      localStorage.setItem(DRAFT_KEY, JSON.stringify(draft))
    } catch {
      /* storage full or off: the draft simply is not kept */
    }
    const t = window.setTimeout(() => {
      api
        .post<{ stats: BuilderStats; export?: BuilderExport }>('/api/builder/stats', { ship: draft.ship, modules: draft.modules, name: draft.name, mass_offset: draft.offset })
        .then((r) => {
          setStats(r.stats)
          setExp(r.export || null)
        })
        .catch((e: Error) => setError(e.message))
    }, 120)
    return () => window.clearTimeout(t)
  }, [draft])

  const labels = useMemo(() => Object.fromEntries((cat.data?.groups || []).map((g) => [g.grp, g.label])), [cat.data])
  const bySymbol = useMemo(() => Object.fromEntries((cat.data?.modules || []).map((m) => [m.symbol, m])), [cat.data])

  const open = (to: string) => {
    loadedArg.current = null
    nav(`loadouts/build/${to}`)
  }

  const setSlot = (slot: string, item: string) => {
    if (!draft) return
    const rest = draft.modules.filter((m) => m.slot !== slot)
    const before = draft.modules.find((m) => m.slot === slot)
    const next = item ? [...rest, { slot, item, engineering: before && before.item === item ? before.engineering : null }] : rest
    setDraft({ ...draft, modules: next })
    setCompare(null)
    setMsg('')
  }

  const save = async () => {
    if (!draft) return
    try {
      const r = await api.post<{ id: number; name: string }>('/api/builder/save', { ship: draft.ship, modules: draft.modules, name: draft.name, note })
      setNote('')
      onSaved()
      setError('')
      setMsg(`Saved as "${r.name}". It is in the list under Compare a build.`)
    } catch (e) {
      setError((e as Error).message.replace(/^\d{3} /, ''))
    }
  }

  const runCompare = async () => {
    if (!exp || compareShip === '') return
    try {
      setCompare(await api.post<BuildCompare>('/api/loadouts/compare', { text: JSON.stringify(exp.slef), ship_id: compareShip }))
    } catch (e) {
      setError((e as Error).message.replace(/^\d{3} /, ''))
    }
  }

  const copy = async () => {
    if (!exp) return
    try {
      await navigator.clipboard.writeText(JSON.stringify(exp.slef, null, 2))
      setError('')
      setMsg('SLEF copied. Paste it into Inara (your fleet, the ship, Import), EDSY or Coriolis.')
    } catch {
      setError('The clipboard refused. Open the build in Coriolis or EDSY instead.')
    }
  }

  const fitted = useMemo(() => Object.fromEntries((draft?.modules || []).map((m) => [m.slot, m])), [draft])
  const changed = useMemo(() => {
    if (!draft) return 0
    const a = new Map(draft.start.map((m) => [m.slot, m.item]))
    const b = new Map(draft.modules.map((m) => [m.slot, m.item]))
    let n = 0
    for (const k of new Set([...a.keys(), ...b.keys()])) if (a.get(k) !== b.get(k)) n++
    return n
  }, [draft])

  return (
    <div className="stack">
      <Panel title="Start from">
        <div className="btn-row">
          <select value="" onChange={(e) => e.target.value && open(`ship:${e.target.value}`)} style={{ flex: '1 1 220px', width: 'auto' }}>
            <option value="">One of your ships</option>
            {s.ships.map((sh) => (
              <option key={sh.ship_id} value={sh.ship_id} disabled={!sh.known}>
                {sh.label}
                {sh.label !== sh.display_name ? ` (${sh.display_name})` : ''}
                {sh.is_current ? ', flying now' : ''}
                {sh.known ? '' : ', board it once to load'}
              </option>
            ))}
          </select>
          <select value="" onChange={(e) => e.target.value && open(`hull:${e.target.value}`)} style={{ flex: '1 1 220px', width: 'auto' }}>
            <option value="">A stock hull from the shipyard</option>
            {(hulls.data?.hulls || []).map((h) => (
              <option key={h.symbol} value={h.symbol}>
                {h.name}, {short(h.cost)}
                {h.owned ? `, ${h.owned} owned` : ''}
                {h.available === 'arx' ? ', ARX only' : ''}
                {h.sold_here != null ? ` · sold here${h.sold_here ? `, ${short(h.sold_here)} with stock modules` : ''}` : ''}
              </option>
            ))}
          </select>
          <select value="" onChange={(e) => e.target.value && open(`build:${e.target.value}`)} disabled={!s.builds.length} style={{ flex: '1 1 220px', width: 'auto' }}>
            <option value="">{s.builds.length ? 'A saved build' : 'No saved builds yet'}</option>
            {s.builds.map((b) => (
              <option key={b.id} value={b.id}>
                {b.name} ({b.ship_display})
              </option>
            ))}
          </select>
          {draft && (
            <button className="btn small" onClick={() => setDraft({ ...draft, modules: draft.start })} disabled={!changed}>
              Undo {changed ? `${changed} change${changed === 1 ? '' : 's'}` : 'changes'}
            </button>
          )}
        </div>
        <p className="small muted" style={{ margin: '10px 0 0' }}>
          Numbers come from the EDCD coriolis-data module tables with Coriolis' own formulas. Engineering carried over from your ship keeps its effect; change a module and its engineering goes, because the new one is unmodified. The work in progress stays here until you start something else.
        </p>
      </Panel>

      <ErrorLine error={error || cat.error} />
      {loading && <p className="muted">Loading the hull.</p>}

      {draft && (
        <div className="cols">
          <div className="stack">
            <Panel
              title={
                <>
                  {draft.source.label === draft.ship_display ? draft.ship_display : `${draft.ship_display}: ${draft.source.label}`}
                </>
              }
              actions={
                <input
                  type="text"
                  value={draft.name}
                  onChange={(e) => setDraft({ ...draft, name: e.target.value })}
                  placeholder="Build name"
                  style={{ width: 220 }}
                  aria-label="Build name"
                />
              }
              tight
            >
              {!cat.data ? (
                <p className="muted" style={{ padding: 12 }}>
                  Loading the module list.
                </p>
              ) : (
                <>
                <WhereNote w={where.data} />
                <table className="grid">
                  <tbody>
                    {SECTIONS.map((sec) => {
                      const slots = draft.layout.filter((sl) => sec.key.includes(sl.section))
                      if (!slots.length) return null
                      return [
                        <tr key={`h-${sec.title}`}>
                          <th colSpan={3} style={{ paddingTop: 14 }}>
                            {sec.title} <span className="faint" style={{ textTransform: 'none', letterSpacing: 0, fontWeight: 400 }}>{sec.help}</span>
                          </th>
                        </tr>,
                        ...slots.map((sl) => (
                          <SlotRow key={sl.slot} slot={sl} fit={fitted[sl.slot]} draft={draft} cat={cat.data!.modules} labels={labels} bySymbol={bySymbol} where={where.data} onPick={(item) => setSlot(sl.slot, item)} />
                        )),
                      ]
                    })}
                  </tbody>
                </table>
                </>
              )}
            </Panel>
          </div>

          <div className="stack" style={{ position: 'sticky', top: 12 }}>
            <StatsPanel st={stats} draft={draft} credits={s.credits} />
            {stats?.warnings && stats.warnings.length > 0 && (
              <div className="stack" style={{ gap: 8 }}>
                {stats.warnings.map((w, i) => (
                  <p key={i} className={`tip ${w.tone}`} style={{ margin: 0 }}>
                    {w.text}
                  </p>
                ))}
              </div>
            )}
            {stats?.comfort && (
              <Panel title="Comfort kit">
                <table className="grid small">
                  <tbody>
                    {stats.comfort.map((c) => (
                      <tr key={c.key}>
                        <td>{c.have ? <Badge tone="ok">fitted</Badge> : <Badge>missing</Badge>}</td>
                        <td>
                          <b>{c.name}</b>
                          <div className="muted">{c.what}</div>
                        </td>
                        <td>
                          {!c.have && c.add && (
                            <button className="btn small" onClick={() => setSlot(c.add!.slot, c.add!.item)} title={`Puts it in ${c.add.label}`}>
                              Add
                            </button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Panel>
            )}
            <Panel title="Take it with you">
              {exp ? (
                <div className="stack" style={{ gap: 10 }}>
                  <div className="btn-row">
                    <a className="btn primary" href={exp.coriolis_url} target="_blank" rel="noreferrer">
                      Open in Coriolis
                    </a>
                    <a className="btn primary" href={exp.edsy_url} target="_blank" rel="noreferrer">
                      Open in EDSY
                    </a>
                    <button className="btn" onClick={copy}>
                      Copy SLEF
                    </button>
                  </div>
                  <div className="btn-row">
                    <input type="text" value={note} onChange={(e) => setNote(e.target.value)} placeholder="Note for the saved build (optional)" style={{ flex: 1 }} />
                    <button className="btn" onClick={save}>
                      Save build
                    </button>
                  </div>
                  <div className="btn-row">
                    <select value={compareShip} onChange={(e) => setCompareShip(e.target.value ? Number(e.target.value) : '')}>
                      <option value="">Compare with one of your ships</option>
                      {s.ships
                        .filter((sh) => sh.known)
                        .map((sh) => (
                          <option key={sh.ship_id} value={sh.ship_id}>
                            {sh.label}
                            {sh.ship_type !== draft.ship ? ' (other hull)' : ''}
                          </option>
                        ))}
                    </select>
                    <button className="btn" onClick={runCompare} disabled={compareShip === ''}>
                      Compare
                    </button>
                  </div>
                  {msg && (
                    <p className="small ok" style={{ margin: 0 }}>
                      {msg}
                    </p>
                  )}
                  <p className="small muted" style={{ margin: 0 }}>
                    Coriolis and EDSY add what this page leaves out: weapon damage, resistances, heat, and full engineering rolls. A saved build shows up under Compare a build, where it lists what to buy and which blueprints to apply.
                  </p>
                </div>
              ) : (
                <Empty>Nothing to export for this hull.</Empty>
              )}
            </Panel>
            {s.ships.length === 0 && (
              <p className="small muted">
                No ships in the journal yet. Start the game once and <a href="#/sync" onClick={() => nav('sync')}>check the journal folder</a>.
              </p>
            )}
          </div>
        </div>
      )}
      {compare && <Panel title="Against your ship">{renderCompare(compare)}</Panel>}
    </div>
  )
}

function SlotRow({
  slot,
  fit,
  draft,
  cat,
  labels,
  bySymbol,
  where,
  onPick,
}: {
  slot: BuilderSlot
  fit: FitModule | undefined
  draft: Draft
  cat: BuilderModule[]
  labels: Record<string, string>
  bySymbol: Record<string, BuilderModule>
  where: BuilderWhere | null
  onPick: (item: string) => void
}) {
  const opts = useMemo(() => (slot.slot === 'Armour' ? [] : grouped(optionsFor(slot, cat, draft.ship), labels)), [slot, cat, draft.ship, labels])
  const cur = fit ? bySymbol[fit.item] : undefined
  const armour = slot.slot === 'Armour' ? draft.armour.find((a) => a.symbol === fit?.item) : undefined
  const known = !fit || !!cur || !!armour
  const eng = fit?.engineering
  return (
    <tr>
      <td className="small" style={{ whiteSpace: 'nowrap', width: 1 }}>
        {slot.label}
        {slot.restricted && (
          <div>
            <Badge>{slot.restricted}</Badge>
          </div>
        )}
      </td>
      <td>
        {slot.slot === 'Armour' ? (
          <select value={fit?.item || ''} onChange={(e) => onPick(e.target.value)} style={{ width: '100%' }}>
            {draft.armour.map((a) => (
              <option key={a.symbol} value={a.symbol}>
                {a.name}, {a.mass} t, {short(a.cost)}
              </option>
            ))}
          </select>
        ) : (
          <select value={fit?.item || ''} onChange={(e) => onPick(e.target.value)} style={{ width: '100%' }}>
            <option value="">{slot.section === 'core' ? 'Empty (the ship will not fly)' : 'Empty'}</option>
            {!known && fit && <option value={fit.item}>{fit.item} (not in the module data)</option>}
            {opts.map(([label, ms]) => (
              <optgroup key={label} label={label}>
                {ms.map((m) => (
                  <option key={m.symbol} value={m.symbol}>
                    {m.name}
                    {m.mount && !/\((fixed|gimballed|turreted|gimbal|turret)\)/i.test(m.name) ? ` (${m.mount})` : ''}, {num(m.mass)} t, {m.grp === 'pp' ? `${m.stats.pgen ?? 0} MW out` : `${m.power} MW`}, {short(m.cost)}
                    {marks(m.symbol, where)}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        )}
        {fit && <Have symbol={fit.item} where={where} />}
        {eng && eng.BlueprintName && (
          <div className="small" style={{ marginTop: 4 }}>
            <Badge tone="accent">
              G{String(eng.Level ?? '')} {blueprintName(String(eng.BlueprintName))}
            </Badge>{' '}
            {eng.ExperimentalEffect && <span className="muted">{String(eng.ExperimentalEffect_Localised || eng.ExperimentalEffect)}</span>}
          </div>
        )}
      </td>
      <td className="num small muted" style={{ whiteSpace: 'nowrap' }}>
        {cur ? `${num(cur.mass)} t` : armour ? `${armour.mass} t` : ''}
        {cur && cur.grp === 'pp' ? <div>{cur.stats.pgen} MW out</div> : cur && cur.power ? <div>{cur.power} MW</div> : null}
        {cur && (
          <div>
            <a href={`#/finders/module/${cur.symbol}`} title="Nearest stations selling this module">
              where to buy
            </a>
          </div>
        )}
      </td>
    </tr>
  )
}

function StatsPanel({ st, draft, credits }: { st: BuilderStats | null; draft: Draft; credits: number }) {
  if (!st) return <Panel title="What it does">Working it out.</Panel>
  if (!st.known) return <Panel title="What it does">{st.warnings.map((w) => w.text).join(' ')}</Panel>
  const p = st.power!
  const pctR = p.available ? Math.round((p.retracted / p.available) * 100) : 0
  const pctD = p.available ? Math.round((p.deployed / p.available) * 100) : 0
  const cal = draft.calibration
  return (
    <Panel title="What it does" actions={st.hull?.sco ? <Badge tone="ok">SCO-optimized hull</Badge> : null}>
      <KV
        rows={[
          ['Jump range', <b key="j">{st.jump!.unladen.toFixed(2)} ly empty, {st.jump!.laden.toFixed(2)} ly full of cargo and fuel</b>],
          ['On one tank', `${num(Math.round(st.jump!.full_tank))} ly, ${st.jump!.fuel_per_jump} t a jump at most`],
          ['Mass', `${num(st.mass!.unladen)} t empty, ${num(st.mass!.laden)} t laden`],
          ['Fuel', `${st.fuel!.total} t (main tank ${st.fuel!.main} t)`],
          ['Cargo', `${num(st.cargo || 0)} t${st.passengers ? `, ${st.passengers} passengers` : ''}`],
          [
            'Power',
            <span key="p" className={pctR > 100 ? 'bad' : pctD > 100 ? 'warn' : ''}>
              {p.retracted.toFixed(2)} of {p.available.toFixed(2)} MW ({pctR}%), {pctD}% with hardpoints out
            </span>,
          ],
          ['Shield', st.shield ? `${num(Math.round(st.shield))} MJ before resistances` : <span key="s" className="warn">none</span>],
          ['Armour', `${num(Math.round(st.armour || 0))}`],
          ['Speed', st.speed!.top ? `${Math.round(st.speed!.top)} m/s, boost ${st.speed!.can_boost ? `${Math.round(st.speed!.boost)} m/s` : 'not possible'}` : 'no thrusters'],
          ['Price new', `${short(st.cost!.total)} (hull ${short(st.cost!.hull)}, modules ${short(st.cost!.modules)})`],
          [
            'Rebuy',
            <span key="r" className={credits && st.cost!.rebuy > credits ? 'bad' : ''}>
              {cr(st.cost!.rebuy)} at the standard 5%
              {cal.journal_rebuy ? <span className="muted"> (the game quotes {cr(cal.journal_rebuy)} for your ship as fitted)</span> : null}
            </span>,
          ],
        ]}
      />
      {cal.mass_offset ? (
        <p className="small muted" style={{ marginTop: 10 }}>
          The journal reports this ship at {num(cal.journal_mass || 0)} t and {Number(cal.journal_jump || 0).toFixed(2)} ly, {Math.abs(cal.mass_offset)} t {cal.mass_offset < 0 ? 'lighter' : 'heavier'} than the module tables add up to.
          The builder carries that difference so every change moves from the game's own figure.
        </p>
      ) : cal.journal_jump ? (
        <p className="small muted" style={{ marginTop: 10 }}>
          The journal reports {Number(cal.journal_jump).toFixed(2)} ly for this ship as fitted.
        </p>
      ) : null}
      {st.cost!.unpriced.length > 0 && <p className="small muted">No shop price for: {st.cost!.unpriced.join(', ')}.</p>}
    </Panel>
  )
}

function marks(symbol: string, w: BuilderWhere | null): string {
  if (!w) return ''
  const out = []
  if (w.sold_here[symbol] !== undefined) out.push('sold here')
  const st = w.stored[symbol]
  if (st?.length) out.push(st.some((x) => x.engineered) ? 'stored, engineered' : 'stored')
  return out.length ? ` · ${out.join(', ')}` : ''
}

function Have({ symbol, where }: { symbol: string; where: BuilderWhere | null }) {
  if (!where) return null
  const price = where.sold_here[symbol]
  const st = where.stored[symbol] || []
  if (price === undefined && !st.length) return null
  return (
    <div className="small muted" style={{ marginTop: 4 }}>
      {price !== undefined && <span>Sold here for {cr(price)}. </span>}
      {st.length > 0 && (
        <span>
          In storage: {st.map((x) => `${x.system || 'unknown'}${x.in_transit ? ' (in transit)' : ''}${x.engineered ? ` (${blueprintName(x.blueprint)} G${x.level})` : ''}`).join('; ')}.
        </span>
      )}
    </div>
  )
}

function WhereNote({ w }: { w: BuilderWhere | null }) {
  if (!w) return null
  const stored = Object.values(w.stored).reduce((n, l) => n + l.length, 0)
  const sold = Object.keys(w.sold_here).length
  return (
    <p className="small muted" style={{ margin: '8px 12px' }}>
      {w.station
        ? `Docked at ${w.station}: ${num(sold)} modules on sale there are marked "sold here" (${w.source === 'capi' ? 'from the companion API' : 'from the outfitting screen'}).`
        : w.docked
          ? 'Docked, but this station\'s outfitting has not been read: open Outfitting in game once, or press Pull in Settings if the companion API is connected.'
          : 'Dock at a station with outfitting and the modules it sells are marked here.'}{' '}
      {stored > 0 ? `${num(stored)} stored modules are marked "stored".` : 'No stored modules in the journal yet; the list arrives when you open Outfitting or a shipyard.'}
    </p>
  )
}
