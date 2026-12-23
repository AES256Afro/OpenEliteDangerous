import { useState } from 'react'
import { ago } from '../format'
import type { CommanderState, TipsView, Tip } from '../types'
import { Badge, Empty, ErrorLine, Ext, Panel, useFetch } from '../ui'

const TONE: Record<string, 'ok' | 'warn' | 'bad'> = { info: 'ok', warn: 'warn', danger: 'bad' }

function short(n: number): string {
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} M Cr`
  return `${n.toLocaleString('en-US')} Cr`
}

export function Tips({ state }: { state: CommanderState }) {
  const d = useFetch<TipsView>('/api/tips', state.version)
  const [q, setQ] = useState('')
  const [onlyLive, setOnlyLive] = useState(false)
  const t = d.data
  const needle = q.trim().toLowerCase()
  const match = (tip: Tip) => (!needle || `${tip.title} ${tip.text} ${tip.trigger} ${tip.activities.join(' ')}`.toLowerCase().includes(needle)) && (!onlyLive || tip.live)
  return (
    <div className="stack">
      <div>
        <h1>Tips and dangers</h1>
        <p className="sub">
          What goes wrong in this game and what to do about it. Every tip says how the app can see it coming; the ones marked <Badge tone="ok">watched live</Badge> raise an <a href="#/alerts">alert</a> when it happens.
        </p>
      </div>
      <ErrorLine error={d.error} />
      {t && (
        <Panel title="Right now" actions={<a className="btn small" href="#/alerts">Alerts</a>}>
          {t.now.length === 0 ? (
            <Empty>Nothing in your current state needs a warning. Credits cover the rebuy, no legal trouble, the tank is fine.</Empty>
          ) : (
            <div className="stack" style={{ gap: 6 }}>
              {t.now.map((n) => (
                <div key={n.id} style={{ display: 'flex', gap: 10, alignItems: 'baseline' }}>
                  <Badge tone={TONE[n.severity]}>{n.severity}</Badge>
                  <div>
                    <b>{n.title}</b> <span className="muted small">{n.detail}</span>
                    {n.view && (
                      <>
                        {' '}
                        <a className="small" href={`#/${n.view}`}>
                          Open
                        </a>
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </Panel>
      )}
      {t && (
        <Panel title="How hard is the landing" tight>
          <table className="grid">
            <tbody>
              {t.gravity_scale.map((s) => (
                <tr key={s.key}>
                  <td className="nowrap">
                    <Badge tone={TONE[s.severity]}>{s.label}</Badge>
                  </td>
                  <td className="nowrap num">{s.to_g === null ? `${s.from_g} g and up` : `${s.from_g} to ${s.to_g} g`}</td>
                  <td className="small">
                    {s.meaning}
                    <div className="muted">{s.advice}</div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="faint small">
            The steps are this app&apos;s own and lean early; Frontier publishes no safe limit. A body of 1 g or more counts one step worse when your ship is over its thrusters&apos; optimal mass, has no shield or is under half
            hull. <a href="#/system">This system</a> lists the bodies where you are.
          </p>
        </Panel>
      )}
      <div className="btn-row" style={{ alignItems: 'center' }}>
        <input type="text" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search the tips (neutron, rebuy, gravity, wanted...)" style={{ width: 360 }} />
        <label className="small muted" style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          <input type="checkbox" checked={onlyLive} onChange={(e) => setOnlyLive(e.target.checked)} /> only the ones watched live
        </label>
        {t && (
          <span className="small muted">
            {t.watched_count} of {t.tip_count} tips are watched live; {t.alerts_total} alerts raised this session.
          </span>
        )}
      </div>
      {t &&
        t.topics.map((topic) => {
          const tips = topic.tips.filter(match)
          if (!tips.length) return null
          return (
            <Panel key={topic.key} title={topic.title}>
              <div className="stack" style={{ gap: 14 }}>
                {tips.map((tip) => (
                  <TipBlock key={tip.id} tip={tip} />
                ))}
              </div>
            </Panel>
          )
        })}
      {t && t.topics.every((topic) => topic.tips.filter(match).length === 0) && <Empty>No tip matches that search.</Empty>}
      {t && !needle && !onlyLive && (
        <Panel title="The comfort kit" actions={<a className="btn small" href="#/loadouts/fits">Suggested fits</a>}>
          <p className="small" style={{ marginTop: 0 }}>
            The comfort tier adds calm, not capability. It takes the four stressful legs out of a session: the supercruise approach, the docking, the fuel stop and the moment you wonder if the shield holds. Every activity's ship card checks these against your build.
          </p>
          <table className="grid">
            <tbody>
              {t.comfort.kit.map((k) => (
                <tr key={k.key}>
                  <td>
                    <b>{k.name}</b>
                    <div className="muted small">{k.slot}</div>
                  </td>
                  <td className="small">{k.what}</td>
                  <td className="num small">{k.cost ? short(k.cost) : ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="small muted" style={{ margin: '12px 0 6px', textTransform: 'uppercase', letterSpacing: '.05em' }}>What it costs on top of a meta build</div>
          <table className="grid">
            <tbody>
              {t.comfort.examples.map((e) => (
                <tr key={e.hull}>
                  <td>
                    <b>{e.hull}</b>
                    <div className="muted small">{e.items}</div>
                  </td>
                  <td className="small">
                    {e.extra}
                    {e.note && <div className="muted">{e.note}</div>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      )}
    </div>
  )
}

function TipBlock({ tip }: { tip: Tip }) {
  return (
    <div>
      <div style={{ display: 'flex', gap: 8, alignItems: 'baseline', flexWrap: 'wrap' }}>
        <b>{tip.title}</b>
        {tip.live ? <Badge tone="ok">watched live</Badge> : <Badge>not watched yet</Badge>}
        {tip.fired > 0 && (
          <span className="small muted">
            raised {tip.fired} time{tip.fired === 1 ? '' : 's'} this session{tip.last ? `, last ${ago(new Date(tip.last * 1000).toISOString())}` : ''}
          </span>
        )}
      </div>
      <p style={{ margin: '4px 0' }}>{tip.text}</p>
      <div className="small muted">
        Trigger: {tip.trigger}
        {tip.activities.length > 0 && (
          <>
            {' · '}
            {tip.activities.map((a, i) => (
              <span key={a}>
                {i > 0 && ', '}
                <a href={`#/activities/${a}`}>{a}</a>
              </span>
            ))}
          </>
        )}
        {tip.sources.length > 0 && (
          <>
            {' · '}
            {tip.sources.map((s, i) => (
              <span key={s}>
                {i > 0 && ', '}
                <Ext href={s}>source {tip.sources.length > 1 ? i + 1 : ''}</Ext>
              </span>
            ))}
          </>
        )}
      </div>
    </div>
  )
}
