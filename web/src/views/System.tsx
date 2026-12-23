import { useEffect, useState } from 'react'
import { ago, mcr, untilText } from '../format'
import { Dangers } from './Dangers'
import type { CommanderState } from '../types'
import { Badge, Bar, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, Spark, useFetch } from '../ui'

interface Faction {
  name: string
  allegiance: string
  government: string
  government_word: string
  influence: number
  state: string
  active_states: string[]
  pending_states: string[]
  recovering_states: string[]
  happiness: string
  my_reputation: number
  standing: string
  is_squadron: boolean
}

interface Option {
  kind: 'fight' | 'bounty' | 'trade' | 'missions' | 'reputation' | string
  title: string
  why: string
  payoff: string
  for: string
  note?: string
}

interface Story {
  system: string
  source: 'journal' | 'edsm'
  here: boolean
  updated?: number
  headline: string
  sub: string
  paragraphs: string[]
  factions: Faction[]
  conflicts: { kind_word: string; text: string; status: string; sides: { name: string; stake: string; won_days: number | null }[] }[]
  states: { faction: string; state: string; meaning: string; for_you: string; pending: boolean }[]
  options: Option[]
  warnings: string[]
  hge: { faction: string; materials: string }[]
  signals: Signal[]
  station: { name: string; type: string; services: string[]; economy: string; faction: string } | null
  services: string[]
  powerplay: string
  bgs: Bgs | null
}

interface Signal {
  name: string
  kind: string
  uss: string
  threat: number | null
  faction: string
  state: string
  expires: string
}

interface Bgs {
  tick: { last: string; page: string } | null
  before_tick: boolean
  factions: Record<string, { points: [number, number][]; change_7d: number | null }>
  has_history: boolean
}

interface Galnet {
  items: { title: string; link: string; date: string; paragraphs: string[]; mentions: boolean; new?: boolean }[]
  fetched_at: number
}

interface ExploHere {
  here: { value: number; if_mapped: number; bodies: { body: string; kind: string; distance_ls: number; gain: number; worth_mapping: boolean }[] }
}

interface BioHere {
  bodies: { body: string; signals: number; low: number; high: number; first_footfall: boolean | null }[]
}

const KIND_TONE: Record<string, string> = { fight: 'bad', bounty: 'warn', trade: 'ok', missions: 'info', reputation: 'info' }
const KIND_LABEL: Record<string, string> = { fight: 'Fight', bounty: 'Bounties', trade: 'Trade', missions: 'Missions', reputation: 'Standing' }

const DAY = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
const UTC_TIME = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: 'UTC' })
const pct1 = (v: number) => `${(v * 100).toFixed(1)}%`

function TickLine({ tick }: { tick: Bgs['tick'] }) {
  if (!tick) return null
  return (
    <span className="faint">
      {' '}
      · last BGS tick {UTC_TIME.format(new Date(tick.last))} UTC, {ago(tick.last)} (<Ext href={tick.page}>tick detector</Ext>)
    </span>
  )
}

export function SystemView({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const pinned = route[1] ? decodeURIComponent(route[1]) : ''
  const url = pinned ? `/api/system/${encodeURIComponent(pinned)}/story` : '/api/system/story'
  const s = useFetch<Story>(url, pinned ? 0 : state.version)
  const galnet = useFetch<Galnet>(`/api/galnet?mention=${encodeURIComponent(s.data?.system || state.location.system || '')}`, 0)
  const bio = useFetch<BioHere>(pinned ? null : '/api/exobiology', state.version)
  const explo = useFetch<ExploHere>(pinned ? null : '/api/exploration', state.version)
  const [q, setQ] = useState('')
  const [showAll, setShowAll] = useState(false)

  useEffect(() => {
    setShowAll(false)
  }, [s.data?.system])

  const look = (e: React.FormEvent) => {
    e.preventDefault()
    if (q.trim()) nav(`system/${encodeURIComponent(q.trim())}`)
  }

  return (
    <div className="stack">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 16, flexWrap: 'wrap' }}>
        <div>
          <h1>{s.data?.headline || pinned || state.location.system || 'This system'}</h1>
          <p className="sub" style={{ marginBottom: 6 }}>
            {s.data?.sub}
            {s.data && (
              <span className="faint">
                {' '}
                · {s.data.source === 'journal' ? 'from your journal, as of your arrival' : `from EDSM${s.data.updated ? `, updated ${ago(new Date(s.data.updated * 1000).toISOString())}` : ''}`}
              </span>
            )}
            {s.data?.bgs && <TickLine tick={s.data.bgs.tick} />}
          </p>
          <span className="small">
            {pinned ? <a href="#/system">Back to where you are ({state.location.system})</a> : <span className="muted">Following your location.</span>}
            {(pinned || state.location.system) && (
              <>
                {' '}
                · <a href={`#/map/${encodeURIComponent(pinned || state.location.system)}`}>Show on the map</a> ·{' '}
                <OpenIn
                  system={pinned || state.location.system}
                  id64={!pinned || pinned.toLowerCase() === state.location.system.toLowerCase() ? state.location.system_address : null}
                  station={!pinned && state.location.docked ? state.location.station : undefined}
                  marketId={!pinned && state.location.docked ? state.location.market_id : null}
                  label="Open in another site"
                />
                {pinned && (
                  <>
                    {' '}
                    · <PlotIt system={pinned} here={state.location.system}>Plot a route here</PlotIt>
                  </>
                )}
              </>
            )}
          </span>
        </div>
        <form className="search" onSubmit={look} style={{ margin: 0 }}>
          <input type="text" placeholder="Look up another system" value={q} onChange={(e) => setQ(e.target.value)} />
          <button className="btn" type="submit">
            Look up
          </button>
        </form>
      </div>
      <ErrorLine error={s.error} />

      {s.data && (
        <div className="cols">
          <div className="stack">
            <Panel title="The story">
              {s.data.paragraphs.map((p, i) => (
                <p key={i}>{p}</p>
              ))}
              {s.data.warnings.map((w, i) => (
                <p key={`w${i}`} className="tip warn" style={{ marginTop: 8 }}>
                  {w}
                </p>
              ))}
            </Panel>

            <Dangers system={pinned} version={pinned ? 0 : state.version} />

            <Panel title="What you can do here" tight>
              {s.data.options.length === 0 && <Empty>Nothing to do here. Nobody lives in this system.</Empty>}
              <ul className="list">
                {s.data.options.map((o, i) => (
                  <li key={i}>
                    <span className={`dot ${KIND_TONE[o.kind] || 'off'}`} title={KIND_LABEL[o.kind] || o.kind} />
                    <div>
                      <div className="what">{o.title}</div>
                      <div className="why">{o.why}</div>
                      <div className="why">
                        <b>Pays:</b> {o.payoff}
                      </div>
                      {o.note && <div className="why info">{o.note}</div>}
                    </div>
                    <div className="go muted small">{KIND_LABEL[o.kind] || o.kind}</div>
                  </li>
                ))}
              </ul>
            </Panel>

            {s.data.states.length > 0 && (
              <Panel title="States, explained" tight>
                <table className="grid">
                  <tbody>
                    {s.data.states.map((st, i) => (
                      <tr key={i}>
                        <td className="nowrap">
                          <Badge tone={st.pending ? undefined : 'accent'}>{st.pending ? `${st.state} soon` : st.state}</Badge>
                        </td>
                        <td>
                          <b>{st.faction}</b>
                          <div className="muted small">{st.meaning}</div>
                          {st.for_you && <div className="small">{st.for_you}</div>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </Panel>
            )}
          </div>

          <div className="stack">
            <Panel title="Factions" tight actions={s.data.bgs?.has_history ? <span className="faint small">30 days, from EDSM</span> : undefined}>
              <table className="grid">
                <tbody>
                  {(showAll ? s.data.factions : s.data.factions.slice(0, 8)).map((f) => {
                    const h = s.data?.bgs?.factions[f.name]
                    return (
                      <tr key={f.name}>
                        <td>
                          <b>{f.name}</b> <OpenIn faction={f.name} />
                          <div className="muted small">
                            {f.government_word}
                            {f.allegiance && f.allegiance !== 'Independent' ? `, ${f.allegiance}` : ''}
                            {f.active_states.length > 0 && <span> · {f.active_states.join(', ')}</span>}
                          </div>
                          <Bar value={f.influence} max={1} />
                        </td>
                        <td className="nowrap" style={{ textAlign: 'right' }}>
                          {h && h.points.length > 1 && (
                            <Spark
                              points={h.points.map((p) => [p[0] * 1000, p[1]] as [number, number])}
                              minRange={0.04}
                              label={`${f.name} influence over 30 days, ${pct1(h.points[0][1])} to ${pct1(h.points[h.points.length - 1][1])}`}
                              fmt={(p) => `${DAY.format(new Date(p[0]))}: ${pct1(p[1])}`}
                            />
                          )}
                          {h && h.change_7d !== null && Math.abs(h.change_7d) >= 0.001 && (
                            <div className="faint small">
                              {h.change_7d > 0 ? '+' : ''}
                              {(h.change_7d * 100).toFixed(1)} pts this week
                            </div>
                          )}
                        </td>
                        <td className="num">{Math.round(f.influence * 100)}%</td>
                        <td className="small muted nowrap">{f.standing && f.standing !== 'Neutral' ? f.standing : ''}</td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
              {s.data.factions.length > 8 && !showAll && (
                <div className="pb">
                  <button className="btn small" onClick={() => setShowAll(true)}>
                    Show all {s.data.factions.length}
                  </button>
                </div>
              )}
              {s.data.factions.length === 0 && <Empty>No factions here.</Empty>}
            </Panel>

            {explo.data && explo.data.here.bodies.length > 0 && (
              <Panel title="Exploration here" actions={<a href="#/exploration">Exploration</a>}>
                <div className="small" style={{ marginBottom: 4 }}>
                  {mcr(explo.data.here.value)} as scanned
                  {explo.data.here.if_mapped > explo.data.here.value ? `, ${mcr(explo.data.here.if_mapped)} after mapping` : ''}.
                </div>
                {explo.data.here.bodies
                  .filter((b) => b.worth_mapping)
                  .slice(0, 4)
                  .map((b) => (
                    <div key={b.body} className="small" style={{ marginBottom: 4 }}>
                      <b>{b.body}</b> {b.kind}, {b.distance_ls.toLocaleString('en-US')} ls: mapping adds {mcr(b.gain)}
                    </div>
                  ))}
              </Panel>
            )}

            {bio.data && bio.data.bodies.length > 0 && (
              <Panel title="Biology here" actions={<a href="#/exobiology">Exobiology</a>}>
                {bio.data.bodies.slice(0, 4).map((b) => (
                  <div key={b.body} className="small" style={{ marginBottom: 4 }}>
                    <b>{b.body}</b> {b.signals ? `${b.signals} biological` : ''}, {b.high ? (b.low === b.high ? mcr(b.high) : `${mcr(b.low)} to ${mcr(b.high)}`) : 'value unknown'}
                    {b.first_footfall ? <span className="ok">, first footfall</span> : null}
                  </div>
                ))}
                {bio.data.bodies.length > 4 && <div className="small muted">{bio.data.bodies.length - 4} more on the Exobiology page.</div>}
              </Panel>
            )}

            {s.data.signals.length > 0 && (
              <Panel title={`Signals found here (${s.data.signals.length})`} tight>
                <table className="grid">
                  <tbody>
                    {s.data.signals.map((g, i) => (
                      <tr key={`${g.name}-${g.uss}-${g.faction}-${i}`}>
                        <td>
                          {g.name}
                          {g.uss && g.uss !== g.name && <div className="small muted">{g.uss}</div>}
                        </td>
                        <td className="small">
                          {g.kind === 'non-human' ? <Badge tone="bad">non-human</Badge> : g.kind === 'conflict zone' || g.kind === 'ax conflict zone' ? <Badge tone="warn">{g.kind}</Badge> : <span className="muted">{g.kind}</span>}
                          {g.threat != null && g.threat > 0 && <span className="muted"> · threat {g.threat}</span>}
                        </td>
                        <td className="small muted">
                          {g.faction}
                          {g.state ? ` (${g.state})` : ''}
                        </td>
                        <td className="num small muted">{g.expires ? untilText(g.expires) : ''}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
                <p className="faint small">From your discovery scans this visit. Stations and carriers are left out.</p>
              </Panel>
            )}

            {s.data.hge.length > 0 && (
              <Panel title="High Grade Emissions here would hold">
                {s.data.hge.map((h) => (
                  <div key={h.faction} className="small">
                    <b>{h.faction}</b>: {h.materials}
                  </div>
                ))}
              </Panel>
            )}

            {s.data.station && (
              <Panel title={`Here: ${s.data.station.name}`}>
                <p className="small muted">
                  {s.data.station.type}
                  {s.data.station.faction ? `, run by ${s.data.station.faction}` : ''}
                  {s.data.station.economy ? `, ${s.data.station.economy.replace(/^\$economy_|;$/g, '')} economy` : ''}
                </p>
                {s.data.services.length > 0 ? (
                  <ul style={{ margin: 0, paddingLeft: 18 }} className="small">
                    {s.data.services.map((sv) => (
                      <li key={sv}>{sv}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="small muted">Service list arrives when you dock.</p>
                )}
              </Panel>
            )}

            <Panel
              title="Galnet"
              tight
              actions={
                <>
                  {galnet.data && galnet.data.items.some((i) => i.mentions) && <Badge tone="accent">mentions this system</Badge>}
                  <Ext href="https://www.elitedangerous.com/news/galnet">all news</Ext>
                </>
              }
            >
              <ErrorLine error={galnet.error} />
              {galnet.data &&
                [...galnet.data.items]
                  .sort((a, b) => Number(b.mentions) - Number(a.mentions) || Number(!!b.new) - Number(!!a.new))
                  .slice(0, 8)
                  .map((it) => (
                    <details key={it.link} className="fold" open={it.mentions}>
                      <summary>
                        <span>
                          {it.mentions && <span className="dot info" style={{ marginRight: 8 }} />}
                          {it.title}
                          {it.new && (
                            <>
                              {' '}
                              <Badge tone="accent">new</Badge>
                            </>
                          )}
                        </span>
                        <span className="faint small nowrap">{it.date}</span>
                      </summary>
                      <div className="pb small">
                        {it.paragraphs.map((p, i) => (
                          <p key={i}>{p}</p>
                        ))}
                        <Ext href={it.link}>Read on elitedangerous.com</Ext>
                      </div>
                    </details>
                  ))}
            </Panel>
          </div>
        </div>
      )}
      {!s.data && !s.error && <p className="muted">Reading {pinned || 'the system'}{pinned ? ' from EDSM' : ''}.</p>}
    </div>
  )
}
