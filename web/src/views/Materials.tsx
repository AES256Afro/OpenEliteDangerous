import { useMemo, useState } from 'react'
import { num } from '../format'
import type { CommanderState } from '../types'
import { Badge, Bar, Empty, ErrorLine, Panel, Tabs, useFetch } from '../ui'

interface Row {
  symbol: string
  name: string
  type: 'raw' | 'manufactured' | 'encoded'
  category: string
  grade: number
  cap: number
  tradeable: boolean
  count: number
}

interface Source {
  key: string
  name: string
  kind: string
  system?: string
  materials: string[]
  how: string
  bring?: string[]
  notes?: string
  bodies?: { system?: string; body: string; coords?: number[]; materials?: string[]; notes?: string }[]
  by_faction?: { condition: string; materials: string[] }[]
}

type Kind = 'raw' | 'manufactured' | 'encoded'

export function Materials({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const rows = useFetch<Row[]>('/api/materials', state.version)
  const sources = useFetch<Source[]>('/api/kb/material-sources')
  const [tab, setTab] = useState<Kind>((route[1] as Kind) || 'raw')
  const [q, setQ] = useState('')
  const selected = route[2] || ''

  const data = rows.data || []
  const counts = {
    raw: data.filter((r) => r.type === 'raw').reduce((a, r) => a + r.count, 0),
    manufactured: data.filter((r) => r.type === 'manufactured').reduce((a, r) => a + r.count, 0),
    encoded: data.filter((r) => r.type === 'encoded').reduce((a, r) => a + r.count, 0),
  }
  const groups = useMemo(() => {
    const list = data.filter((r) => r.type === tab).filter((r) => !q || r.name.toLowerCase().includes(q.toLowerCase()) || r.category.toLowerCase().includes(q.toLowerCase()))
    const m = new Map<string, Row[]>()
    for (const r of list) m.set(r.category, [...(m.get(r.category) || []), r])
    return [...m.entries()].map(([cat, items]) => [cat, items.sort((a, b) => a.grade - b.grade)] as const).sort((a, b) => a[0].localeCompare(b[0]))
  }, [data, tab, q])

  const sel = data.find((r) => r.symbol === selected)
  const selSources = (sources.data || []).filter((s) => sel && (s.materials.includes(sel.symbol) || s.materials.includes('any') || (s.materials.includes('any tradeable') && sel.tradeable)))

  return (
    <div className="stack">
      <div>
        <h1>Materials</h1>
        <p className="sub">Caps per grade: 300, 250, 200, 150, 100. Anything collected over the cap is lost without a journal line, so trade down before farming.</p>
      </div>
      <Tabs
        tabs={[
          { key: 'raw', label: 'Raw', count: counts.raw },
          { key: 'manufactured', label: 'Manufactured', count: counts.manufactured },
          { key: 'encoded', label: 'Encoded', count: counts.encoded },
        ]}
        value={tab}
        onChange={(k) => {
          setTab(k)
          nav(`materials/${k}`)
        }}
      />
      <ErrorLine error={rows.error} />
      <div className="search">
        <input type="text" placeholder="Find a material or category" value={q} onChange={(e) => setQ(e.target.value)} />
      </div>
      <div className="cols">
        <div className="stack">
          {groups.map(([cat, items]) => (
            <Panel key={cat} title={cat} tight>
              <table className="grid">
                <tbody>
                  {items.map((r) => (
                    <tr key={r.symbol} className={`clickable ${r.symbol === selected ? 'selected' : ''}`} onClick={() => nav(`materials/${tab}/${r.symbol}`)}>
                      <td style={{ width: 28 }} className="muted mono small">
                        G{r.grade}
                      </td>
                      <td>
                        {r.name}
                        {!r.tradeable && <span> <Badge>no trader</Badge></span>}
                        <Bar value={r.count} max={r.cap || 1} tone={r.cap && r.count >= r.cap ? 'ok' : r.cap && r.count < r.cap * 0.2 ? 'warn' : undefined} />
                      </td>
                      <td className="num">
                        {num(r.count)} <span className="faint">/ {r.cap || '?'}</span>
                        {r.tradeable && r.cap > 0 && r.count < r.cap * 0.2 && (
                          <div className="small">
                            <a href={`#/finders/service/trader-${r.type}`} onClick={(e) => e.stopPropagation()} title={`Nearest ${r.type} material trader`}>
                              trade for it
                            </a>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Panel>
          ))}
          {groups.length === 0 && !rows.loading && (
            <Panel>
              <Empty>Nothing matches.</Empty>
            </Panel>
          )}
        </div>
        <div className="stack">
          {sel ? (
            <>
              <Panel title={sel.name}>
                <p>
                  Grade {sel.grade} {sel.type}, {sel.category}. You hold <b className="mono">{num(sel.count)}</b> of {sel.cap}.
                  {sel.cap > 0 && sel.count >= sel.cap && ' Full: anything more is wasted.'}
                </p>
                {sel.tradeable && sel.grade > 1 && (
                  <p className="muted small">Trader: one unit of this makes 3 of grade {sel.grade - 1} in the same category; 6 units make 1 of grade {sel.grade + 1}.</p>
                )}
                <p className="small" style={{ marginBottom: 0 }}>
                  <a href={`#/finders/material/${sel.symbol}`}>Find it near you</a>
                  {sel.tradeable && (
                    <>
                      {' · '}
                      <a href={`#/finders/service/trader-${sel.type}`}>Nearest {sel.type} material trader</a>
                    </>
                  )}
                </p>
              </Panel>
              <Panel title="Where to get it" tight>
                {selSources.length === 0 && <Empty>No source in the knowledge base yet for this material.</Empty>}
                {selSources.map((s) => (
                  <details key={s.key} className="fold">
                    <summary>
                      <span>
                        {s.name} <span className="faint small">{s.kind}</span>
                      </span>
                      {s.system && <span className="muted small">{s.system}</span>}
                    </summary>
                    <div className="pb small">
                      <p>{s.how}</p>
                      {s.bodies && s.bodies.length > 0 && (
                        <ul style={{ margin: '0 0 8px', paddingLeft: 18 }}>
                          {s.bodies.map((b, i) => (
                            <li key={i}>
                              {b.system ? `${b.system} ` : ''}
                              {b.body}
                              {b.coords && <span className="mono muted"> {b.coords[0]}, {b.coords[1]}</span>}
                              {b.notes && <span className="muted"> ({b.notes})</span>}
                            </li>
                          ))}
                        </ul>
                      )}
                      {s.by_faction && (
                        <ul style={{ margin: '0 0 8px', paddingLeft: 18 }}>
                          {s.by_faction.map((f, i) => (
                            <li key={i}>
                              <b>{f.condition}</b>: {f.materials.map((m) => data.find((r) => r.symbol === m)?.name || m).join(', ')}
                            </li>
                          ))}
                        </ul>
                      )}
                      {s.bring && s.bring.length > 0 && (
                        <p className="muted">Bring: {s.bring.join(', ')}.</p>
                      )}
                      {s.notes && <p className="muted">{s.notes}</p>}
                    </div>
                  </details>
                ))}
              </Panel>
            </>
          ) : (
            <Panel>
              <Empty>Pick a material to see where it comes from and what it trades for.</Empty>
            </Panel>
          )}
        </div>
      </div>
    </div>
  )
}
