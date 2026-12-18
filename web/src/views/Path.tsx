import { ago, cr, ly, num } from '../format'
import type { CommanderState } from '../types'
import { Badge, ErrorLine, Ext, Panel, PlotIt, useFetch } from '../ui'

interface PathLink {
  label: string
  view?: string
  plot?: string
  url?: string
}

interface PathStation {
  station: string
  system: string
  distance_ly: number
  distance_ls: number
  type: string
  large_pads: number
  medium_pads: number
  planetary: boolean
  faction?: string
  state?: string
  price?: number | null
  updated?: string
}

interface PathStep {
  text: string
  status: 'done' | 'next' | 'todo' | 'info'
  detail: string
  links: PathLink[]
  stations: PathStation[]
}

interface PathView {
  kind: 'suit' | 'rank'
  key: string
  title: string
  goal: string
  have: boolean
  sections: { title: string; steps: PathStep[] }[]
  sources: { label: string; url: string }[]
}

const STATUS: Record<PathStep['status'], { label: string; tone?: 'ok' | 'warn' | 'accent' }> = {
  done: { label: 'done', tone: 'ok' },
  next: { label: 'do this', tone: 'warn' },
  todo: { label: 'to do' },
  info: { label: 'note', tone: 'accent' },
}

// One page for "how do I get X from where I am": a suit, or the navy rank a ship needs. Other pages link here.
export function Path({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const url = route[1] === 'suit' && route[2] ? `/api/path/suit/${encodeURIComponent(route[2])}` : route[1] === 'rank' && route[2] && route[3] ? `/api/path/rank/${encodeURIComponent(route[2])}/${encodeURIComponent(route[3])}` : null
  const v = useFetch<PathView>(url, state.version)
  const p = v.data
  const here = state.location.system

  if (!url) return <p className="muted">Nothing to plan: this link names no suit or rank.</p>
  return (
    <div className="stack">
      <div>
        <div className="small muted" style={{ marginBottom: 4 }}>How to get there</div>
        <h1>
          {p ? p.title : 'Working it out'} {p && p.have && <Badge tone="ok">you have this</Badge>}
        </h1>
        {p && <p className="sub">{p.goal}</p>}
      </div>
      <ErrorLine error={v.error} />
      {v.loading && !p && <p className="muted small">Asking Spansh for the nearest stations…</p>}
      {p &&
        p.sections.map((s) => (
          <Panel key={s.title} title={s.title}>
            <ol className="path-steps">
              {s.steps.map((st, i) => (
                <li key={i} className={`path-step step-${st.status}`}>
                  <div className="path-head">
                    <Badge tone={STATUS[st.status].tone}>{STATUS[st.status].label}</Badge> <b>{st.text}</b>
                  </div>
                  {st.detail && <div className="small muted">{st.detail}</div>}
                  {st.stations.length > 0 && <Stations rows={st.stations} here={here} />}
                  {st.links.length > 0 && (
                    <div className="path-links small">
                      {st.links.map((l) =>
                        l.view ? (
                          <a key={l.label} href={`#/${l.view}`} onClick={(e) => (e.preventDefault(), nav(l.view!))}>
                            {l.label}
                          </a>
                        ) : l.plot ? (
                          <PlotIt key={l.label} system={l.plot} here={here}>
                            {l.label}
                          </PlotIt>
                        ) : l.url ? (
                          <Ext key={l.label} href={l.url}>
                            {l.label}
                          </Ext>
                        ) : null,
                      )}
                    </div>
                  )}
                </li>
              ))}
            </ol>
          </Panel>
        ))}
      {p && p.sources.length > 0 && (
        <div className="small muted">
          Game facts from{' '}
          {p.sources.map((s, i) => (
            <span key={s.url}>
              {i ? ', ' : ''}
              <Ext href={s.url}>{s.label}</Ext>
            </span>
          ))}
          ; stations from Spansh, from the last commander who docked there.
        </div>
      )}
    </div>
  )
}

function Stations({ rows, here }: { rows: PathStation[]; here: string }) {
  const faction = rows.some((r) => r.faction)
  const price = rows.some((r) => r.price != null)
  return (
    <table className="grid" style={{ marginTop: 6 }}>
      <thead>
        <tr>
          <th>Station</th>
          <th>System</th>
          {faction && <th>Faction</th>}
          {price && <th className="num">Price</th>}
          <th className="num">Distance</th>
          <th className="num">From star</th>
          <th>Pads</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        {rows.map((r) => (
          <tr key={`${r.system}/${r.station}`}>
            <td>
              {r.station} {r.planetary && <span className="muted small">surface</span>}
            </td>
            <td>{r.system}</td>
            {faction && (
              <td className="small">
                {r.faction} {r.state && r.state !== 'None' && <span className="muted">({r.state})</span>}
              </td>
            )}
            {price && <td className="num">{r.price != null ? cr(r.price) : ''}</td>}
            <td className="num">{r.system === here ? 'here' : ly(r.distance_ly)}</td>
            <td className="num">{num(r.distance_ls)} ls</td>
            <td className="small">{r.large_pads ? 'L' : r.medium_pads ? 'M' : 'S'}</td>
            <td className="small">
              <PlotIt system={r.system} here={here} />
              {r.updated && <span className="muted"> {ago(r.updated)}</span>}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
