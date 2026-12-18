import { useEffect, useMemo, useState } from 'react'
import { ago, cr, num } from '../format'
import type { BuilderCatalog, CommanderState, FinderMeta, FinderResult, FinderRow } from '../types'
import { Badge, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, Tabs, useFetch } from '../ui'
import { MaterialFinder } from './MaterialFinder'

type Tab = 'service' | 'sell' | 'buy' | 'module' | 'ship' | 'material'

const TABS: { key: Tab; label: string; intro: string }[] = [
  { key: 'service', label: 'Nearest service', intro: 'Material traders, technology brokers, Interstellar Factors, Universal Cartographics, Vista Genomics, black markets and more, nearest first.' },
  { key: 'sell', label: 'Sell cargo', intro: 'Where a commodity fetches the most within range. Prices are what the last visitor saw, so the age column matters.' },
  { key: 'buy', label: 'Buy a commodity', intro: 'Where a commodity is cheapest within range, with enough stock to fill your hold.' },
  { key: 'module', label: 'Buy a module', intro: 'Nearest stations whose outfitting lists the exact module, with the price they ask.' },
  { key: 'ship', label: 'Buy a ship', intro: 'Nearest shipyards selling a hull, with its price. Only ordinary ports, not carriers.' },
  { key: 'material', label: 'A material', intro: '' },
]

const PADS: { key: string; label: string }[] = [
  { key: 'S', label: 'Small pad is enough' },
  { key: 'M', label: 'Medium pad or larger' },
  { key: 'L', label: 'Large pad' },
]

interface Query {
  system: string
  pad: string
  carriers: boolean
  maxLy: number
  maxAge: number
  minQty: number
  maxLs: number
}

function buildUrl(tab: Tab, arg: string, q: Query): string | null {
  if (!arg) return null
  const p = new URLSearchParams()
  if (q.system) p.set('system', q.system)
  if (q.pad) p.set('pad', q.pad)
  if (q.carriers) p.set('carriers', 'true')
  if (q.maxLs) p.set('max_ls', String(q.maxLs))
  switch (tab) {
    case 'service':
      p.set('key', arg)
      return `/api/finders/service?${p}`
    case 'sell':
    case 'buy':
      p.set('name', arg)
      p.set('mode', tab)
      p.set('max_ly', String(q.maxLy || 50))
      p.set('max_age', String(q.maxAge || 0))
      if (q.minQty) p.set('min_qty', String(q.minQty))
      return `/api/finders/commodity?${p}`
    case 'module':
      p.set('symbol', arg)
      return `/api/finders/module?${p}`
    case 'ship':
      p.set('symbol', arg)
      return `/api/finders/ship?${p}`
    case 'material':
      return null
  }
}

export function Finders({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const tab = (TABS.some((t) => t.key === route[1]) ? route[1] : 'service') as Tab
  const arg = route[2] ? decodeURIComponent(route[2]) : ''
  // #/finders/buy/<name>/<tons> (an engineer's unlock) or #/finders/sell/<name>/<tons> (the hold)
  // fills "Stock at least" or "Demand at least" with that tonnage; a fifth part (a construction
  // site's system) is the search centre.
  const linkQty = Math.max(0, Math.floor(Number(route[3]) || 0))
  const linkSystem = route[4] ? decodeURIComponent(route[4]) : ''
  const meta = useFetch<FinderMeta>('/api/finders', 0)
  const cat = useFetch<BuilderCatalog>(tab === 'module' ? '/api/builder/catalog' : null, 0)
  const d = meta.data?.defaults
  const [q, setQ] = useState<Query>({ system: '', pad: '', carriers: false, maxLy: 50, maxAge: 2, minQty: 0, maxLs: 0 })
  const [submitted, setSubmitted] = useState<Query | null>(null)
  const [draft, setDraft] = useState(arg)
  const [version, setVersion] = useState(0)

  // Fill the form from the journal once: where you are and the pad your ship needs.
  useEffect(() => {
    if (!d) return
    setQ((old) => (old.system || old.pad ? old : { ...old, system: d.system, pad: d.pad || 'S' }))
  }, [d])

  // A link straight to a search (from Materials, the builder, the cargo panel) runs it at once.
  useEffect(() => {
    setDraft(arg)
    if (linkQty || linkSystem) setQ((old) => ({ ...old, minQty: linkQty || old.minQty, system: linkSystem || old.system }))
    if (arg && d) setSubmitted((s) => s || { ...q, system: linkSystem || q.system || d.system, pad: q.pad || d.pad || 'S', minQty: linkQty || q.minQty })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [arg, d, linkQty, linkSystem])

  const url = submitted ? buildUrl(tab, arg, submitted) : null
  const res = useFetch<FinderResult>(url, version)

  const run = (value?: string) => {
    const v = (value ?? draft).trim()
    if (!v) return
    setSubmitted({ ...q })
    setVersion((n) => n + 1)
    if (v !== arg) nav(`finders/${tab}/${encodeURIComponent(v)}`)
  }

  const modules = useMemo(() => (cat.data?.modules || []).slice().sort((a, b) => a.name.localeCompare(b.name)), [cat.data])
  const moduleBySymbol = useMemo(() => Object.fromEntries(modules.map((m) => [m.symbol, m])), [modules])
  const moduleByName = useMemo(() => Object.fromEntries(modules.map((m) => [m.name.toLowerCase(), m.symbol])), [modules])
  const info = TABS.find((t) => t.key === tab)!
  const svc = meta.data?.services.find((s) => s.key === (tab === 'service' ? draft : ''))
  const needPad = d?.pad ? `${d.ship ? `Your ${d.ship}` : 'Your ship'} needs a ${d.pad === 'L' ? 'large' : d.pad === 'M' ? 'medium' : 'small'} pad` : ''

  const tabs = (
    <Tabs<Tab>
      tabs={TABS.map((t) => ({ key: t.key, label: t.label }))}
      value={tab}
      onChange={(k) => {
        setSubmitted(null)
        nav(`finders/${k}`)
      }}
    />
  )
  if (tab === 'material') {
    return (
      <div className="stack">
        <div>
          <h1>Find a material</h1>
          <p className="sub">
            System and body data come from <Ext href="https://spansh.co.uk/systems">Spansh</Ext>, built from what players' game clients upload to EDDN. Farming sites come from the knowledge base in this app.
          </p>
        </div>
        {tabs}
        <ErrorLine error={meta.error} />
        <MaterialFinder state={state} meta={meta.data} symbol={arg} linkQty={linkQty} nav={nav} />
      </div>
    )
  }

  return (
    <div className="stack">
      <div>
        <h1>Find a station</h1>
        <p className="sub">
          Answers come from <Ext href="https://spansh.co.uk/stations">Spansh</Ext>, which collects what players' game clients upload to EDDN. Searches start from your current system unless you type another. Carriers are left out unless you tick them in: they move and their prices are set by their owners.
        </p>
      </div>
      {tabs}
      <ErrorLine error={meta.error} />

      <Panel title={info.label}>
        <p className="small muted" style={{ marginTop: 0 }}>
          {info.intro}
        </p>
        <div className="field">
          <label htmlFor="f-what">{tab === 'service' ? 'Service' : tab === 'module' ? 'Module' : tab === 'ship' ? 'Ship' : 'Commodity'}</label>
          <div>
            {tab === 'service' && (
              <select id="f-what" value={draft} onChange={(e) => run(e.target.value)}>
                <option value="">Pick a service</option>
                {meta.data?.services.map((s) => (
                  <option key={s.key} value={s.key}>
                    {s.name}
                  </option>
                ))}
              </select>
            )}
            {tab === 'ship' && (
              <select id="f-what" value={draft} onChange={(e) => run(e.target.value)}>
                <option value="">Pick a ship</option>
                {meta.data?.ships.map((s) => (
                  <option key={s.symbol} value={s.symbol}>
                    {s.name} ({s.size} pad){s.available === 'arx' ? ', ARX only for now' : ''}
                  </option>
                ))}
              </select>
            )}
            {(tab === 'sell' || tab === 'buy') && (
              <>
                <input
                  id="f-what"
                  type="text"
                  list="f-commodities"
                  value={draft}
                  onChange={(e) => setDraft(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && run()}
                  placeholder="Start typing: Tritium, Gold, Bertrandite"
                />
                <datalist id="f-commodities">
                  {meta.data?.commodities.map((c) => (
                    <option key={c.symbol} value={c.name}>
                      {c.category}
                      {c.rare ? ', rare' : ''}
                    </option>
                  ))}
                </datalist>
              </>
            )}
            {tab === 'module' && (
              <>
                <input
                  id="f-what"
                  type="text"
                  list="f-modules"
                  value={moduleBySymbol[draft]?.name || draft}
                  onChange={(e) => setDraft(moduleByName[e.target.value.toLowerCase()] || e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && run()}
                  placeholder="Start typing: Frame Shift Drive (SCO) 5A, Fuel Scoop 6C"
                />
                <datalist id="f-modules">
                  {modules.map((m) => (
                    <option key={m.symbol} value={m.name} />
                  ))}
                </datalist>
              </>
            )}
          </div>
          {svc && <div className="help">{svc.what}</div>}
          {tab === 'sell' && d && d.cargo.length > 0 && (
            <div className="help">
              In your hold:{' '}
              {d.cargo.map((c, i) => (
                <span key={c.symbol}>
                  {i > 0 && ', '}
                  <a href={`#/finders/sell/${encodeURIComponent(c.name)}`} onClick={() => setSubmitted(null)}>
                    {c.name} ({c.count} t{c.stolen ? `, ${c.stolen} stolen: black market only` : ''})
                  </a>
                </span>
              ))}
            </div>
          )}
        </div>
        <div className="field">
          <label htmlFor="f-system">From system</label>
          <input id="f-system" type="text" value={q.system} onChange={(e) => setQ({ ...q, system: e.target.value })} onKeyDown={(e) => e.key === 'Enter' && run()} />
          {d?.system && q.system !== d.system && (
            <div className="help">
              <a onClick={() => setQ({ ...q, system: d.system })} href={window.location.hash}>
                Back to where you are: {d.system}
              </a>
            </div>
          )}
        </div>
        <div className="field">
          <label htmlFor="f-pad">Landing pad</label>
          <select id="f-pad" value={q.pad} onChange={(e) => setQ({ ...q, pad: e.target.value })}>
            {PADS.map((p) => (
              <option key={p.key} value={p.key}>
                {p.label}
              </option>
            ))}
          </select>
          {needPad && <div className="help">{needPad}.</div>}
        </div>
        {(tab === 'sell' || tab === 'buy') && (
          <>
            <div className="field">
              <label htmlFor="f-ly">Within</label>
              <div className="btn-row">
                <input id="f-ly" type="number" min={5} max={500} value={q.maxLy} onChange={(e) => setQ({ ...q, maxLy: Number(e.target.value) })} style={{ width: 90 }} /> ly
              </div>
            </div>
            <div className="field">
              <label htmlFor="f-qty">{tab === 'sell' ? 'Demand at least' : 'Stock at least'}</label>
              <div className="btn-row">
                <input id="f-qty" type="number" min={0} value={q.minQty} onChange={(e) => setQ({ ...q, minQty: Number(e.target.value) })} style={{ width: 90 }} /> t
              </div>
              <div className="help">{tab === 'sell' ? 'A price only holds while demand lasts; set it to the tonnage you carry.' : 'Set it to your cargo space to skip stations that would sell you a handful.'}</div>
            </div>
            <div className="field">
              <label htmlFor="f-age">Prices no older than</label>
              <div className="btn-row">
                <input id="f-age" type="number" min={0} max={90} value={q.maxAge} onChange={(e) => setQ({ ...q, maxAge: Number(e.target.value) })} style={{ width: 90 }} /> days
              </div>
              <div className="help">0 takes any age.</div>
            </div>
          </>
        )}
        <div className="field">
          <label htmlFor="f-ls">Arrival distance</label>
          <div className="btn-row">
            <input id="f-ls" type="number" min={0} step={500} value={q.maxLs} onChange={(e) => setQ({ ...q, maxLs: Number(e.target.value) })} style={{ width: 110 }} /> Ls at most
          </div>
          <div className="help">0 takes any. Stations past 10,000 Ls are a long supercruise even with SCO.</div>
        </div>
        <div className="field">
          <label>Fleet carriers</label>
          <label className="check">
            <input type="checkbox" checked={q.carriers} onChange={(e) => setQ({ ...q, carriers: e.target.checked })} disabled={tab === 'ship'} /> Include carriers
          </label>
        </div>
        <div className="btn-row" style={{ marginTop: 12 }}>
          <button className="btn primary" onClick={() => run()} disabled={!draft || !q.system}>
            Search
          </button>
          {res.loading && <span className="muted small">Asking Spansh.</span>}
        </div>
      </Panel>

      <ErrorLine error={res.error.replace(/^Error: \d{3} /, '')} />
      {res.data && url && <Results r={res.data} tab={tab} nav={nav} here={state.location.system} />}
      {!arg && (
        <p className="small muted">
          Other places to look: <Ext href="https://inara.cz/elite/nearest-stations/">Inara nearest stations</Ext>, <Ext href="https://inara.cz/elite/commodities/">Inara commodities</Ext>, <Ext href="https://spansh.co.uk/stations">Spansh station search</Ext>.
        </p>
      )}
      {state.location.system === '' && <p className="small muted">The journal has no location yet, so type a system to search from.</p>}
    </div>
  )
}

function Results({ r, tab, nav, here }: { r: FinderResult; tab: Tab; nav: (to: string) => void; here: string }) {
  const what = r.service?.name || r.label || r.commodity || ''
  const priced = tab !== 'service'
  const copy = (system: string) => {
    void navigator.clipboard?.writeText(system)
  }
  return (
    <Panel
      title={
        <>
          {what} from {r.reference}
          {r.count > r.rows.length ? <span className="faint"> (nearest {r.rows.length} of {num(r.count)})</span> : null}
        </>
      }
      actions={
        <div className="btn-row">
          <a className="btn small" href={r.spansh_url} target="_blank" rel="noreferrer">
            Open in Spansh
          </a>
          {r.inara_url && (
            <a className="btn small" href={r.inara_url} target="_blank" rel="noreferrer">
              Open in Inara
            </a>
          )}
        </div>
      }
      tight
    >
      {r.available === 'arx' && <p className="tip warn" style={{ margin: 12 }}>This hull is sold for ARX in the in-game store for now; shipyards list it once it is released for credits.</p>}
      {r.rows.length === 0 ? (
        <Empty>Nothing matched. Widen the range, allow older prices, a smaller pad or carriers, or open the same search in Spansh.</Empty>
      ) : (
        <table className="grid">
          <thead>
            <tr>
              <th>Station</th>
              <th>System</th>
              <th className="num">Distance</th>
              <th className="num">Arrival</th>
              <th>Pads</th>
              {priced && <th className="num">{tab === 'sell' ? 'Pays' : 'Price'}</th>}
              {(tab === 'sell' || tab === 'buy') && <th className="num">{tab === 'sell' ? 'Demand' : 'Stock'}</th>}
              <th>Data</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {r.rows.map((s: FinderRow) => (
              <tr key={`${s.market_id}-${s.station}`}>
                <td>
                  <b>{s.station}</b>
                  <div className="small muted">
                    {s.type}
                    {s.economy ? `, ${s.economy}` : ''} {s.carrier && <Badge tone="warn">carrier</Badge>}
                    {s.planetary && <Badge>surface</Badge>}
                  </div>
                </td>
                <td>
                  <a href={`#/system/${encodeURIComponent(s.system)}`} onClick={(e) => (e.preventDefault(), nav(`system/${encodeURIComponent(s.system)}`))}>
                    {s.system}
                  </a>{' '}
                  <PlotIt system={s.system} here={here} /> <OpenIn system={s.system} station={s.station} marketId={s.market_id} />
                </td>
                <td className="num">{s.distance_ly ? `${s.distance_ly} ly` : 'here'}</td>
                <td className="num">{num(s.distance_ls)} Ls</td>
                <td className="small">
                  {[s.large_pads ? `${s.large_pads} L` : '', s.medium_pads ? `${s.medium_pads} M` : '', s.small_pads ? `${s.small_pads} S` : ''].filter(Boolean).join(', ') || 'unknown'}
                </td>
                {priced && <td className="num">{s.price ? cr(s.price) : '?'}</td>}
                {(tab === 'sell' || tab === 'buy') && <td className="num">{num(s.quantity || 0)}</td>}
                <td className="small muted">{ago(s.updated)}</td>
                <td>
                  <button className="btn small" onClick={() => copy(s.system)} title="Copies the system name for the galaxy map search">
                    Copy system
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {r.fetched_at && <p className="small faint" style={{ margin: '8px 12px' }}>Spansh answered {ago(new Date(r.fetched_at * 1000).toISOString())}. Answers are kept {tab === 'sell' || tab === 'buy' ? 'for 30 minutes' : 'for six hours'}.</p>}
    </Panel>
  )
}
