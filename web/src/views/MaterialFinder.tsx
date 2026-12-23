import { useEffect, useMemo, useState } from 'react'
import { ago, num } from '../format'
import type { CommanderState, FinderMeta, FixedSource, MaterialFinderResult } from '../types'
import { Badge, Empty, ErrorLine, Grav, OpenIn, Panel, PlotIt, useFetch } from '../ui'

interface Query {
  system: string
  need: number
  maxLy: number
  maxAge: number
  maxGravity: number
}

const TYPES = ['raw', 'manufactured', 'encoded'] as const

function copy(system: string) {
  void navigator.clipboard?.writeText(system)
}

function SystemLink({ name, nav }: { name: string; nav: (to: string) => void }) {
  return (
    <a href={`#/system/${encodeURIComponent(name)}`} onClick={(e) => (e.preventDefault(), nav(`system/${encodeURIComponent(name)}`))}>
      {name}
    </a>
  )
}

function SystemCell({ name, nav, here }: { name: string; nav: (to: string) => void; here?: string }) {
  return (
    <>
      <SystemLink name={name} nav={nav} /> <PlotIt system={name} here={here} /> <OpenIn system={name} />
    </>
  )
}

// #/finders/material/<symbol>/<count>: the count (a wishlist shortfall, a broker cost) sets "How many".
export function MaterialFinder({ state, meta, symbol, linkQty, nav }: { state: CommanderState; meta: FinderMeta | null; symbol: string; linkQty: number; nav: (to: string) => void }) {
  const d = meta?.defaults
  const [q, setQ] = useState<Query>({ system: '', need: 0, maxLy: 60, maxAge: 3, maxGravity: 1 })
  const [submitted, setSubmitted] = useState<Query | null>(null)
  const [version, setVersion] = useState(0)

  useEffect(() => {
    if (d && !q.system) setQ((old) => ({ ...old, system: d.system }))
  }, [d, q.system])

  useEffect(() => {
    setQ((old) => ({ ...old, need: linkQty }))
    if (symbol && d) setSubmitted((s) => ({ ...(s || q), system: (s || q).system || d.system, need: linkQty }))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [symbol, d, linkQty])

  const mats = meta?.materials || []
  const info = mats.find((m) => m.symbol === symbol)
  const url = useMemo(() => {
    if (!submitted || !symbol) return null
    const p = new URLSearchParams({ symbol, max_ly: String(submitted.maxLy || 60), max_age: String(submitted.maxAge || 0), max_gravity: String(submitted.maxGravity || 0) })
    if (submitted.system) p.set('system', submitted.system)
    if (submitted.need) p.set('need', String(submitted.need))
    return `/api/finders/material?${p}`
  }, [submitted, symbol])
  const res = useFetch<MaterialFinderResult>(url, version)

  const run = (sym?: string) => {
    const s = sym ?? symbol
    if (!s) return
    setSubmitted({ ...q })
    setVersion((n) => n + 1)
    if (s !== symbol) nav(`finders/material/${s}`)
  }

  return (
    <>
      <Panel title="A material">
        <p className="small muted" style={{ marginTop: 0 }}>
          Every way to get one engineering material from where you are: a trade from what you already hold, the nearest systems whose factions fill High Grade Emissions with it, the landable bodies richest in it, and the fixed farming sites with their distance from you.
        </p>
        <div className="field">
          <label htmlFor="m-what">Material</label>
          <select id="m-what" value={symbol} onChange={(e) => run(e.target.value)}>
            <option value="">Pick a material</option>
            {TYPES.map((t) => (
              <optgroup key={t} label={t[0].toUpperCase() + t.slice(1)}>
                {mats
                  .filter((m) => m.type === t)
                  .map((m) => (
                    <option key={m.symbol} value={m.symbol}>
                      {m.name} (G{m.grade}){m.hge ? ', high grade emissions' : ''}
                    </option>
                  ))}
              </optgroup>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="m-system">From system</label>
          <input id="m-system" type="text" value={q.system} onChange={(e) => setQ({ ...q, system: e.target.value })} onKeyDown={(e) => e.key === 'Enter' && run()} />
          {d?.system && q.system !== d.system && (
            <div className="help">
              <a onClick={() => setQ({ ...q, system: d.system })} href={window.location.hash}>
                Back to where you are: {d.system}
              </a>
            </div>
          )}
        </div>
        <div className="field">
          <label htmlFor="m-need">How many</label>
          <div className="btn-row">
            <input id="m-need" type="number" min={0} value={q.need} onChange={(e) => setQ({ ...q, need: Number(e.target.value) })} style={{ width: 90 }} />
          </div>
          <div className="help">Sizes the trade suggestions. 0 means up to 10, or what fills the store if that is less.</div>
        </div>
        <div className="field">
          <label htmlFor="m-ly">Within</label>
          <div className="btn-row">
            <input id="m-ly" type="number" min={5} max={200} value={q.maxLy} onChange={(e) => setQ({ ...q, maxLy: Number(e.target.value) })} style={{ width: 90 }} /> ly
          </div>
        </div>
        {info?.hge && (
          <div className="field">
            <label htmlFor="m-age">Faction states no older than</label>
            <div className="btn-row">
              <input id="m-age" type="number" min={0} max={30} value={q.maxAge} onChange={(e) => setQ({ ...q, maxAge: Number(e.target.value) })} style={{ width: 90 }} /> days
            </div>
            <div className="help">States change with the daily tick, so a system last reported a week ago may have moved on. 0 takes any age.</div>
          </div>
        )}
        {info?.type === 'raw' && (
          <div className="field">
            <label htmlFor="m-g">Gravity at most</label>
            <div className="btn-row">
              <input id="m-g" type="number" min={0} step={0.1} value={q.maxGravity} onChange={(e) => setQ({ ...q, maxGravity: Number(e.target.value) })} style={{ width: 90 }} /> g
            </div>
            <div className="help">The SRV handles badly above about 1 g. 0 takes any.</div>
          </div>
        )}
        <div className="btn-row" style={{ marginTop: 12 }}>
          <button className="btn primary" onClick={() => run()} disabled={!symbol || !q.system}>
            Search
          </button>
          {res.loading && <span className="muted small">Asking Spansh.</span>}
        </div>
      </Panel>
      <ErrorLine error={res.error.replace(/^Error: \d{3} /, '')} />
      {res.data && url && <MaterialResults r={res.data} nav={nav} />}
      {state.location.system === '' && <p className="small muted">The journal has no location yet, so type a system to search from.</p>}
    </>
  )
}

function MaterialResults({ r, nav }: { r: MaterialFinderResult; nav: (to: string) => void }) {
  const m = r.material
  const hgeSource = r.fixed.find((s) => s.key === 'hge')
  const sites = r.fixed.filter((s) => s.specific && s.key !== 'hge')
  const general = r.fixed.filter((s) => !s.specific)
  return (
    <>
      <div className="tip">
        <b>
          {m.name} <span className="faint mono">G{m.grade}</span>
        </b>{' '}
        <span className="muted small">
          {m.type}, {m.category}. You hold {num(m.have)} of {num(m.cap)}.{!m.tradeable && ' Material traders do not take it.'}
        </span>
        <div style={{ marginTop: 6 }}>{r.best}</div>
      </div>
      {r.errors.map((e) => (
        <ErrorLine key={e} error={e} />
      ))}

      {r.trade.length > 0 && (
        <Panel title={`Trade for ${num(r.need)} from what you hold`}>
          {r.trade.map((t) => (
            <div key={t.text} style={{ margin: '4px 0' }}>
              {t.text}. <span className="muted small">You hold {num(t.have)}.</span>
            </div>
          ))}
          <div style={{ marginTop: 8 }}>
            <a href={`#/finders/service/trader-${m.type}`}>Nearest {m.type} material trader</a>
          </div>
        </Panel>
      )}

      {r.hge && (
        <Panel
          title={
            <>
              High grade emissions: {r.hge.condition}
              {r.hge.count > r.hge.rows.length ? <span className="faint"> (nearest {r.hge.rows.length} of {num(r.hge.count)})</span> : null}
            </>
          }
          actions={
            r.hge.spansh_url ? (
              <a className="btn small" href={r.hge.spansh_url} target="_blank" rel="noreferrer">
                Open in Spansh
              </a>
            ) : null
          }
          tight
        >
          {hgeSource && (
            <p className="small muted" style={{ margin: '8px 12px' }}>
              {hgeSource.how} {hgeSource.notes}
            </p>
          )}
          {r.hge.rows.length === 0 ? (
            <Empty>No populated system in range has such a faction in fresh data. Widen the range or allow older faction states.</Empty>
          ) : (
            <table className="grid">
              <thead>
                <tr>
                  <th>System</th>
                  <th className="num">Distance</th>
                  <th>Faction</th>
                  <th className="num">Population</th>
                  <th>Security</th>
                  <th>Data</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {r.hge.rows.map((s) => (
                  <tr key={s.system}>
                    <td>
                      <SystemCell name={s.system} nav={nav} />
                    </td>
                    <td className="num">{s.distance_ly ? `${s.distance_ly} ly` : 'here'}</td>
                    <td className="small">
                      {s.factions.map((f) => (
                        <div key={f.name}>
                          {f.name} <span className="muted">{f.allegiance}{f.state && f.state !== 'None' ? `, ${f.state}` : ''}, {f.influence}%</span>
                        </div>
                      ))}
                    </td>
                    <td className="num">{num(s.population)}</td>
                    <td className="small">{s.security}</td>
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
        </Panel>
      )}

      {r.bodies && (
        <Panel
          title={<>Landable bodies richest in {m.name}</>}
          actions={
            r.bodies.spansh_url ? (
              <a className="btn small" href={r.bodies.spansh_url} target="_blank" rel="noreferrer">
                Open in Spansh
              </a>
            ) : null
          }
          tight
        >
          <p className="small muted" style={{ margin: '8px 12px' }}>
            The share is how much of the body's surface material is {m.name}; a higher share means more of it per pickup. Shoot outcrops from the SRV, or land at a geological signal (the Detailed Surface Scanner shows them) and shoot the fumaroles.
          </p>
          {r.bodies.rows.length === 0 ? (
            <Empty>No landable body in range carries it. Widen the range or raise the gravity limit.</Empty>
          ) : (
            <table className="grid">
              <thead>
                <tr>
                  <th>Body</th>
                  <th className="num">Distance</th>
                  <th className="num">Arrival</th>
                  <th className="num">Gravity</th>
                  <th className="num">Share</th>
                  <th>Volcanism</th>
                  <th className="num">Geological</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {r.bodies.rows.map((b) => (
                  <tr key={b.body}>
                    <td>
                      <b>{b.body}</b>
                      <div className="small">
                        <SystemCell name={b.system} nav={nav} />
                      </div>
                    </td>
                    <td className="num">{b.distance_ly ? `${b.distance_ly} ly` : 'here'}</td>
                    <td className="num">{num(b.distance_ls)} Ls</td>
                    <td className="num"><Grav g={b.gravity} /></td>
                    <td className="num">{b.share}%</td>
                    <td className="small">{b.volcanism || <span className="faint">none</span>}</td>
                    <td className="num">{b.geological || ''}</td>
                    <td>
                      <button className="btn small" onClick={() => copy(b.system)} title="Copies the system name for the galaxy map search">
                        Copy system
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Panel>
      )}

      <Panel title="Farming sites" tight>
        {sites.length === 0 && <Empty>No fixed site in the knowledge base gives it.</Empty>}
        <ul className="list">
          {sites.map((s) => (
            <SiteRow key={s.key} s={s} nav={nav} />
          ))}
        </ul>
        {general.length > 0 && (
          <p className="small muted" style={{ margin: '8px 14px' }}>
            Also: {general.map((g) => g.name).join(', ')}. {general.find((g) => g.key === 'mission-rewards')?.how}
          </p>
        )}
      </Panel>
      <p className="small muted">
        <a href={`#/materials/${m.type}/${m.symbol}`}>{m.name} on the Materials page</a>, with what uses it.
      </p>
    </>
  )
}

function SiteRow({ s, nav }: { s: FixedSource; nav: (to: string) => void }) {
  return (
    <li>
      <span className="dot info" />
      <div>
        <div className="what">
          {s.name} {s.via_trade && <Badge>then trade</Badge>}
        </div>
        <div className="why">{s.how}</div>
        {s.places.length > 0 && (
          <div className="small" style={{ marginTop: 4 }}>
            {s.places.map((p) => (
              <div key={p.system + p.body}>
                <SystemCell name={p.system} nav={nav} />
                {p.body && <span className="muted"> {p.body}</span>}
                {p.distance_ly != null && <span className="mono"> · {p.distance_ly} ly</span>}
                {p.notes && <span className="muted"> · {p.notes}</span>}{' '}
                <a href={window.location.hash} onClick={(e) => (e.preventDefault(), copy(p.system))}>
                  copy
                </a>
              </div>
            ))}
          </div>
        )}
        {(s.bring.length > 0 || s.notes) && (
          <div className="small muted" style={{ marginTop: 4 }}>
            {s.bring.length > 0 && <>Bring: {s.bring.join(', ')}. </>}
            {s.notes}
          </div>
        )}
      </div>
      <div className="go mono small">{s.nearest_ly != null ? `${s.nearest_ly} ly` : ''}</div>
    </li>
  )
}
