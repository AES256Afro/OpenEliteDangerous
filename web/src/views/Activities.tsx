import { useState } from 'react'
import { ago, cr, ly, num } from '../format'
import type { ActivitiesIndex, ActivityCard, ActivityDetail, ActivityShipCard, BuySuggestion, CommanderState, NearTarget, TierRow } from '../types'
import { Badge, Empty, ErrorLine, Ext, KV, OpenIn, Panel, PlotIt, useFetch } from '../ui'

const TIER_TONE: Record<string, 'ok' | 'warn' | 'bad' | 'accent' | undefined> = { meta: 'accent', comfort: 'ok', mid: undefined, budget: undefined }

function short(n: number | null | undefined): string {
  if (n == null || !n) return ''
  if (n >= 1e9) return `${(n / 1e9).toFixed(2)} B Cr`
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} M Cr`
  return cr(n)
}

function range(b: [number, number] | null | undefined): string {
  if (!b) return ''
  return `${short(b[0])} to ${short(b[1])}`
}

export function Activities({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const key = route[1] ? decodeURIComponent(route[1]) : ''
  const pinned = route[2] ? decodeURIComponent(route[2]) : ''
  if (key) return <ActivityPage activityKey={key} pinned={pinned} state={state} nav={nav} />
  return <ActivityIndex state={state} nav={nav} />
}

function SystemLine({ system, state, onClear }: { system: ActivityDetail['system']; state: CommanderState; onClear?: () => void }) {
  return (
    <p className="sub">
      {system.here ? <>Following your location: </> : <>Pinned from the map: </>}
      <b>{system.name || 'unknown system'}</b>
      {system.security ? `, ${system.security.toLowerCase()} security` : ''}
      {system.controlling_faction ? `, ${system.controlling_faction} in charge` : ''}
      {system.name && (
        <>
          {' · '}
          <a href={`#/system/${encodeURIComponent(system.name)}`}>Story</a>
          {' · '}
          <a href={`#/map/${encodeURIComponent(system.name)}`}>Map</a>
        </>
      )}
      {!system.here && onClear && (
        <>
          {' · '}
          <a href="#" onClick={(e) => { e.preventDefault(); onClear() }}>
            Back to where you are ({state.location.system})
          </a>
        </>
      )}
    </p>
  )
}

function ActivityIndex({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const d = useFetch<ActivitiesIndex>('/api/activities', state.version)
  const idx = d.data
  return (
    <div className="stack">
      <div>
        <h1>Activities</h1>
        {idx ? <SystemLine system={idx.system} state={state} /> : <p className="sub">Reading your ships and the system you are in.</p>}
      </div>
      <ErrorLine error={d.error} />
      {idx && (idx.hge_here.length > 0 || idx.materials_near.length > 0) && (
        <Panel title="Engineering materials from here" actions={<a className="btn small" href="#/engineering">Shopping list</a>}>
          {idx.hge_here.length > 0 && (
            <p className="small" style={{ marginTop: 0 }}>
              High grade emissions in this system: {idx.hge_here.map((h) => `${h.faction} (${h.materials})`).join('; ')}. Drop into the signal, scoop, relog for a fresh one.
            </p>
          )}
          {idx.materials_near.length > 0 && (
            <table className="grid">
              <tbody>
                {idx.materials_near.map((m) => (
                  <tr key={m.name + m.system} className="clickable" onClick={() => nav(m.view)}>
                    <td>
                      <b>{m.name}</b>
                      <div className="muted small">{m.detail}</div>
                    </td>
                    <td className="small">{m.system}</td>
                    <td className="num">{ly(m.distance, 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Panel>
      )}
      {idx &&
        idx.groups.map((g) => {
          const cards = idx.activities.filter((a) => a.group === g.key)
          if (!cards.length) return null
          return (
            <div key={g.key}>
              <h2 style={{ fontSize: 13, textTransform: 'uppercase', letterSpacing: '.05em', color: 'var(--muted)', margin: '4px 0 8px' }}>{g.title}</h2>
              <div className="moods">
                {cards.map((c) => (
                  <ActivityTile key={c.key} card={c} onOpen={() => nav(`activities/${c.key}`)} />
                ))}
              </div>
            </div>
          )
        })}
    </div>
  )
}

function ActivityTile({ card, onOpen }: { card: ActivityCard; onOpen: () => void }) {
  const p = card.pick
  return (
    <button className="mood" onClick={onOpen}>
      <div className="t">
        {card.title}
        {card.tag && <small>{card.tag}</small>}
      </div>
      <div className="d">{card.short}</div>
      {!card.needs_ok && <div className="d" style={{ color: 'var(--warn)' }}>{card.needs_text}</div>}
      {p ? (
        <div className="d">
          Your <b>{p.name}</b>
          {p.tier ? ` (${p.tier} tier)` : ''}
          {!p.loadout_known ? ', loadout unknown until you board it' : p.missing.length ? `, missing ${p.missing.slice(0, 2).join(' and ')}${p.missing.length > 2 ? ` and ${p.missing.length - 2} more` : ''}` : ' is fitted for it'}
        </div>
      ) : card.buy ? (
        <div className="d">
          No ship of yours fits. {card.buy.name} from {short(card.buy.hull_cost)}
          {card.buy.affordable_hull ? ', in budget' : ''}.
        </div>
      ) : null}
      {card.near_top && <div className="r">{card.near_top}</div>}
    </button>
  )
}

function ActivityPage({ activityKey, pinned, state, nav }: { activityKey: string; pinned: string; state: CommanderState; nav: (to: string) => void }) {
  const url = `/api/activities/${encodeURIComponent(activityKey)}${pinned ? `?system=${encodeURIComponent(pinned)}` : ''}`
  const d = useFetch<ActivityDetail>(url, pinned ? 0 : state.version)
  const a = d.data
  if (d.error) {
    return (
      <div className="stack">
        <h1>Activity</h1>
        <ErrorLine error={d.error} />
        <a href="#/activities">All activities</a>
      </div>
    )
  }
  if (!a) return <p className="muted">Reading the guide and your fleet.</p>
  return (
    <div className="stack">
      <div>
        <div className="small muted" style={{ marginBottom: 4 }}>
          <a href="#/activities">Activities</a> · {a.title}
        </div>
        <h1>
          {a.title} {a.tag && <Badge>{a.tag}</Badge>}
        </h1>
        <SystemLine system={a.system} state={state} onClear={() => nav(`activities/${a.key}`)} />
      </div>
      {a.key === 'exploration' && (
        <div className="tip">
          The <a href="#/exploration">Exploration</a> page prices every body you scan, marks the ones worth mapping, totals the data aboard, and plots a Road to Riches loop.
        </div>
      )}
      {a.key === 'exobiology' && (
        <div className="tip">
          The <a href="#/exobiology">Exobiology</a> page ranks the bodies in your system by what they can grow, prices the samples aboard, and plots a loop of bio-rich systems.
        </div>
      )}

      <Panel>
        <p style={{ margin: 0 }}>{a.what}</p>
        <div className="cols even" style={{ marginTop: 10 }}>
          <div className="small">
            <b>Relaxed evening.</b> {a.relaxed}
          </div>
          <div className="small">
            <b>Progress.</b> {a.progress}
          </div>
        </div>
        {a.requirements.length > 0 && (
          <div className="small" style={{ marginTop: 10 }}>
            {a.requirements.map((r) => (
              <div key={r.name} style={{ marginTop: 4 }}>
                <Badge tone={r.met === true ? 'ok' : r.met === false ? (r.kind === 'rank' ? 'warn' : 'bad') : undefined}>{r.met === true ? 'have' : r.met === false ? 'missing' : 'unknown'}</Badge> <b>{r.name}</b> <span className="muted">{r.detail}</span>
                {r.path && r.met !== true && (
                  <>
                    {' '}
                    <a href={`#/${r.path}`} onClick={(e) => (e.preventDefault(), nav(r.path!))}>
                      {r.kind === 'rank' ? 'How to reach the rank' : 'Where to get it'}
                    </a>
                  </>
                )}
              </div>
            ))}
          </div>
        )}
      </Panel>

      <div className="cols">
        <div className="stack">
          <YourShip a={a} state={state} nav={nav} />
          <StepUp a={a} />
          <Near a={a} nav={nav} />
          {a.story_options.length > 0 && (
            <Panel title="From the system story">
              {a.story_options.map((o, i) => (
                <div key={i} className="small" style={{ marginBottom: 8 }}>
                  <b>{o.title}.</b> {o.why} <span className="muted">{o.payoff}</span>
                  {o.note && <div className="muted">{o.note}</div>}
                </div>
              ))}
            </Panel>
          )}
          <Panel title="First three steps from here">
            <ol style={{ margin: 0, paddingLeft: 20 }}>
              {a.steps.map((s, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  {s}
                </li>
              ))}
            </ol>
          </Panel>
          <Panel title="Tips">
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.tips.map((s, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  {s}
                </li>
              ))}
            </ul>
          </Panel>
          <Panel title="Dangers">
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.dangers.map((s, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  {s}
                </li>
              ))}
            </ul>
          </Panel>
        </div>

        <div className="stack">
          <Tiers a={a} nav={nav} />
          <Panel title="What the build needs">
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.module_checks.map((m) => (
                <li key={m.name} style={{ marginBottom: 6 }}>
                  <b>{m.name}.</b> <span className="muted">{m.why}</span>
                </li>
              ))}
            </ul>
            {a.comfort_kit.length > 0 && (
              <>
                <div className="small muted" style={{ margin: '12px 0 6px', textTransform: 'uppercase', letterSpacing: '.05em' }}>Comfort kit</div>
                <ul style={{ margin: 0, paddingLeft: 18 }}>
                  {a.comfort_kit.map((c) => (
                    <li key={c.key} style={{ marginBottom: 6 }}>
                      <b>{c.name}</b> <span className="muted small">{c.slot}, about {short(c.cost)}.</span> <span className="muted">{c.what}</span>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </Panel>
          {a.weapons && a.weapons.length > 0 && (
            <Panel title="Weapons and damage types" tight>
              <table className="grid">
                <tbody>
                  {a.weapons.map((w) => (
                    <tr key={w.name}>
                      <td>
                        <b>{w.name}</b>
                        <div className="muted small">{w.damage}</div>
                      </td>
                      <td className="small">{w.for}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Panel>
          )}
          {a.suits && a.suits.length > 0 && (
            <Panel title="Suits">
              {a.suits.map((s) => (
                <div key={s.symbol} className="small" style={{ marginBottom: 6 }}>
                  <b>{s.name}.</b> {s.why}
                </div>
              ))}
            </Panel>
          )}
          <Panel title="Engineering that matters" actions={<a className="btn small" href="#/engineering">Engineering</a>}>
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.engineering.map((s, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  {s}
                </li>
              ))}
            </ul>
          </Panel>
          <Panel title="Bring">
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.bring.map((s, i) => (
                <li key={i} style={{ marginBottom: 4 }}>
                  {s}
                </li>
              ))}
            </ul>
          </Panel>
          {a.income?.text && (
            <Panel title="What it pays">
              <p className="small" style={{ margin: 0 }}>
                {a.income.text} {a.income.verified === false && <Badge tone="warn">community figures, not checked against a live price</Badge>}
              </p>
            </Panel>
          )}
          {(a.tables || []).map((t) => (
            <Panel key={t.title} title={t.title} tight>
              <table className="grid">
                <thead>
                  <tr>
                    {t.columns.map((c) => (
                      <th key={c}>{c}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {t.rows.map((r, i) => (
                    <tr key={i}>
                      {r.map((cell, j) => (
                        <td key={j} className={j > 0 && /^[\d,.]+$/.test(String(cell)) ? 'num' : 'small'}>
                          {String(cell)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </Panel>
          ))}
          <Panel title="Tools outside the app">
            <ul style={{ margin: 0, paddingLeft: 18 }}>
              {a.tools.map((t) => (
                <li key={t.url} style={{ marginBottom: 6 }}>
                  <Ext href={t.url}>{t.name}</Ext> <span className="muted small">{t.what}</span>
                </li>
              ))}
            </ul>
          </Panel>
          <details className="small muted">
            <summary>Sources (read 2026-12-17)</summary>
            <ul style={{ paddingLeft: 18 }}>
              {a.sources.map((s) => (
                <li key={s}>
                  <Ext href={s}>{s}</Ext>
                </li>
              ))}
            </ul>
          </details>
        </div>
      </div>
    </div>
  )
}

function ShipCard({ c, nav, big }: { c: ActivityShipCard; nav: (to: string) => void; big?: boolean }) {
  return (
    <div className="panel" style={{ padding: big ? '12px 14px' : '8px 12px', background: 'var(--panel2)', cursor: 'pointer' }} onClick={() => nav(c.links.ship)}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8 }}>
        <div>
          <b style={{ fontSize: big ? 16 : 13 }}>{c.name}</b>
          {c.name !== c.display_name && <span className="muted"> {c.display_name}</span>}
        </div>
        <div className="small">
          {c.tier && <Badge tone={TIER_TONE[c.tier]}>{c.tier}</Badge>} {c.is_current && <Badge tone="accent">with you</Badge>} {c.in_transit && <Badge tone="warn">in transit</Badge>}
        </div>
      </div>
      <div className="muted small">
        {c.where}
        {c.jump ? ` · ${ly(c.jump)}` : ''}
        {c.cargo ? ` · ${num(c.cargo)} t` : ''}
        {c.value ? ` · ${short(c.value)}` : ''}
      </div>
    </div>
  )
}

function YourShip({ a, state, nav }: { a: ActivityDetail; state: CommanderState; nav: (to: string) => void }) {
  const p = a.pick
  const fleet = Object.keys(state.ships).length
  const [showAll, setShowAll] = useState(false)
  return (
    <Panel
      title="Your ship for this"
      actions={
        p ? (
          <span className="btn-row">
            <a className="btn small" href={`#/${p.links.ship}`}>Open the ship</a>
            <a className="btn small primary" href={`#/${p.links.engineering}`}>Engineering plan</a>
          </span>
        ) : (
          <a className="btn small" href="#/ships">Your fleet</a>
        )
      }
    >
      {!p ? (
        <Empty>
          None of your {fleet} ship{fleet === 1 ? '' : 's'} is built for this. The step up below is the usual answer, or refit a hull you own from the tiers on the right.
        </Empty>
      ) : (
        <div className="stack">
          <ShipCard c={p} nav={nav} big />
          <div className="cols even">
            <div>
              <div className="small muted" style={{ textTransform: 'uppercase', letterSpacing: '.05em', marginBottom: 6 }}>This is the build it should have</div>
              <ul style={{ margin: 0, paddingLeft: 18 }}>
                {p.modules.map((m) => (
                  <li key={m.name} style={{ marginBottom: 4 }}>
                    <Badge tone={m.have === true ? 'ok' : m.have === false ? 'bad' : undefined}>{m.have === true ? 'fitted' : m.have === false ? 'missing' : 'unknown'}</Badge> <b>{m.name}</b>
                    {m.have !== true && <div className="muted small">{m.why}</div>}
                    {m.buy && (
                      <div className="small">
                        <a href={`#/${m.buy.view}`}>{m.buy.label}</a>
                      </div>
                    )}
                  </li>
                ))}
                {p.modules.length === 0 && <li className="muted">No specific modules; any fit of this hull works.</li>}
              </ul>
            </div>
            <div>
              <div className="small muted" style={{ textTransform: 'uppercase', letterSpacing: '.05em', marginBottom: 6 }}>Comfort kit</div>
              <ul style={{ margin: 0, paddingLeft: 18 }}>
                {p.comfort.map((c) => (
                  <li key={c.key} style={{ marginBottom: 4 }}>
                    <Badge tone={c.have === true ? 'ok' : undefined}>{c.have === true ? 'fitted' : c.have === false ? short(c.cost) : 'unknown'}</Badge> {c.name}
                  </li>
                ))}
              </ul>
              {p.comfort_missing.length > 0 && (
                <p className="muted small" style={{ marginBottom: 0 }}>
                  About {short(p.comfort.filter((c) => c.have === false).reduce((s, c) => s + c.cost, 0))} turns this into the comfort build.
                </p>
              )}
            </div>
          </div>
          {!p.loadout_known && (
            <p className="tip" style={{ margin: 0 }}>
              <b>Loadout not in the journal yet.</b> The game writes a ship's modules when you board it. Board {p.name} once (or transfer it here) and this compares its build with the recommended one, module by module.
            </p>
          )}
          {p.loadout_known && p.missing.length > 0 && (
            <p className="tip" style={{ margin: 0 }}>
              <b>Current build against the recommended one.</b> {p.name} is missing {p.missing.join(', ')}. Outfitting sells the modules; the engineering plan says which blueprints to put on them and what the materials cost you.
            </p>
          )}
          {p.loadout_known && p.missing.length === 0 && p.modules.length > 0 && (
            <p className="tip" style={{ margin: 0 }}>
              <b>Build complete for this.</b> Every module the activity wants is fitted. The engineering plan shows which blueprints are still worth rolling.
            </p>
          )}
          {a.your_ships.length > 1 && (
            <div>
              <a href="#" className="small" onClick={(e) => { e.preventDefault(); setShowAll(!showAll) }}>
                {showAll ? 'Hide' : 'Show'} the other {a.your_ships.length - 1} ship{a.your_ships.length === 2 ? '' : 's'} of yours that fit
              </a>
              {showAll && (
                <div className="stack" style={{ marginTop: 8 }}>
                  {a.your_ships.slice(1).map((c) => (
                    <div key={c.ship_id}>
                      <ShipCard c={c} nav={nav} />
                      {!c.loadout_known ? <div className="muted small" style={{ padding: '2px 12px' }}>Loadout unknown until you board it</div> : c.missing.length > 0 && <div className="muted small" style={{ padding: '2px 12px' }}>Missing {c.missing.join(', ')}</div>}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </Panel>
  )
}

function StepUp({ a }: { a: ActivityDetail }) {
  if (!a.buy.length) return null
  return (
    <Panel title={a.pick ? 'The step up you do not own yet' : 'The hull to buy'}>
      <div className="stack">
        {a.buy.map((b) => (
          <BuyCard key={b.symbol} b={b} />
        ))}
      </div>
    </Panel>
  )
}

function BuyCard({ b }: { b: BuySuggestion }) {
  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 8, flexWrap: 'wrap' }}>
        <div>
          <b style={{ fontSize: 15 }}>{b.name}</b> <span className="muted small">{b.maker}, {b.size === 'L' ? 'large' : b.size === 'M' ? 'medium' : 'small'} pad</span>
        </div>
        <div className="small">
          <Badge tone={TIER_TONE[b.tier]}>{b.tier}</Badge> {b.sco && <Badge>SCO</Badge>} {b.available === 'arx' && <Badge tone="warn">ARX only for now</Badge>}
        </div>
      </div>
      <div className="small" style={{ marginTop: 4 }}>{b.note}</div>
      <KV
        rows={[
          ['Hull', <>{cr(b.hull_cost)} {b.affordable_hull ? <Badge tone="ok">in budget</Badge> : <Badge tone="warn">{short(b.hull_cost - b.credits)} short</Badge>}</>],
          ['Fitted', b.build ? <>{range(b.build)} {b.affordable_build ? <Badge tone="ok">in budget</Badge> : null}</> : ''],
          ['Rank', b.rank ? <>{b.rank.track} {b.rank.name} {b.rank.met ? <Badge tone="ok">you hold {b.rank.have}</Badge> : <><Badge tone="bad">you are {b.rank.have}</Badge> {b.rank.path && <a href={`#/${b.rank.path}`}>how to get there</a>}</>}</> : 'none needed'],
        ].filter(([, v]) => v) as [string, React.ReactNode][]}
      />
      {b.kb_note && <div className="muted small" style={{ marginTop: 6 }}>{b.kb_note}</div>}
      <div className="small muted" style={{ margin: '10px 0 4px', textTransform: 'uppercase', letterSpacing: '.05em' }}>Where to buy it</div>
      {b.where.length > 0 ? (
        <table className="grid">
          <tbody>
            {b.where.map((w) => (
              <tr key={`${w.system}-${w.station}`}>
                <td>
                  <b>{w.station}</b>
                  <div className="muted small">{w.type}</div>
                </td>
                <td className="small">
                  <a href={`#/map/${encodeURIComponent(w.system)}`}>{w.system}</a> <PlotIt system={w.system} /> <OpenIn system={w.system} station={w.station} />
                  <div className="muted">{num(w.distance_ls)} ls from the star</div>
                </td>
                <td className="num">{ly(w.distance_ly)}</td>
                <td className="num">{w.price ? cr(w.price) : ''}</td>
                <td className="small muted">{w.updated ? `seen ${ago(w.updated)}` : ''}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p className="muted small" style={{ margin: 0 }}>
          {b.available === 'arx' ? 'Not sold for credits yet, so no shipyard lists it.' : b.where_error || 'No shipyard answer yet.'}
        </p>
      )}
      <div className="small" style={{ marginTop: 6 }}>
        {b.links.map((l, i) => (
          <span key={l.url}>
            {i > 0 && ' · '}
            <Ext href={l.url}>{l.name}</Ext>
          </span>
        ))}
        <span className="muted"> (Spansh data comes from EDDN, so a price is as fresh as the last player who docked there.)</span>
      </div>
    </div>
  )
}

const KIND_LABEL: Record<string, string> = {
  conflict: 'war', security: 'security', state: 'state', ring: 'ring', hotspot: 'hotspot', beacon: 'beacon', bio: 'biology', star: 'star',
  route: 'route', unsold: 'unsold', vouchers: 'vouchers', services: 'here', missions: 'missions', powerplay: 'power', carrier: 'carrier',
  community: 'goal', region: 'region',
}

function Near({ a, nav }: { a: ActivityDetail; nav: (to: string) => void }) {
  const title = a.system.here ? 'Near you' : `In ${a.system.name}`
  return (
    <Panel title={title}>
      {a.near.length === 0 ? (
        <Empty>Nothing in this system points at {a.title.toLowerCase()} right now.</Empty>
      ) : (
        <div className="stack" style={{ gap: 0 }}>
          {a.near.map((n: NearTarget, i) => (
            <div key={i} style={{ display: 'flex', gap: 10, padding: '6px 0', borderTop: i ? '1px solid var(--line)' : 'none', alignItems: 'baseline' }}>
              <div style={{ minWidth: 64 }}>
                <Badge>{KIND_LABEL[n.kind] || n.kind}</Badge>
              </div>
              <div style={{ flex: 1 }}>
                <b>{n.title}</b>
                {n.distance_text && <span className="muted small"> · {n.distance_text}</span>}
                {n.detail && <div className="muted small">{n.detail}</div>}
                {(n.view || n.link) && (
                  <div className="small" style={{ marginTop: 2 }}>
                    {n.view && (
                      <a href={`#/${n.view}`} onClick={(e) => { e.preventDefault(); nav(n.view!) }}>
                        {n.view.startsWith('map') ? 'Show on the map' : n.view.startsWith('system') ? 'System story' : 'Open'}
                      </a>
                    )}
                    {n.view && n.link && ' · '}
                    {n.link && <Ext href={n.link}>Look it up</Ext>}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </Panel>
  )
}

function Tiers({ a, nav }: { a: ActivityDetail; nav: (to: string) => void }) {
  const [open, setOpen] = useState(false)
  return (
    <Panel
      title="Ship tiers"
      tight
      actions={
        <a href="#" className="small" onClick={(e) => { e.preventDefault(); setOpen(!open) }}>
          {open ? 'Hide' : 'What the tiers mean'}
        </a>
      }
    >
      {open && (
        <div className="small" style={{ padding: '8px 12px 0' }}>
          {Object.entries(a.tier_meanings).map(([k, v]) => (
            <div key={k} style={{ marginBottom: 4 }}>
              <Badge tone={TIER_TONE[k]}>{k}</Badge> {v}
            </div>
          ))}
        </div>
      )}
      <table className="grid">
        <thead>
          <tr>
            <th>Tier</th>
            <th>Ship</th>
            <th className="num">Hull</th>
            <th className="num">Fitted</th>
          </tr>
        </thead>
        <tbody>
          {a.tiers.map((t: TierRow, i) => (
            <tr key={`${t.tier}-${t.symbol}-${i}`} className={t.owned ? 'clickable' : ''} onClick={() => t.owned && t.owned_ship_id != null && nav(`ships/${t.owned_ship_id}`)}>
              <td>
                <Badge tone={TIER_TONE[t.tier]}>{t.tier}</Badge>
              </td>
              <td>
                <b>{t.name}</b> {t.owned && <Badge tone="ok">owned</Badge>} {t.available === 'arx' && <Badge tone="warn">ARX</Badge>}
                <div className="muted small">
                  {t.note}
                  {t.rank && (
                    <>
                      {' '}
                      <Badge tone={t.rank.met ? 'ok' : 'bad'}>
                        {t.rank.track} {t.rank.name}
                      </Badge>
                      {!t.rank.met && t.rank.path && (
                        <>
                          {' '}
                          <a href={`#/${t.rank.path}`} onClick={(e) => e.stopPropagation()}>
                            how to get there
                          </a>
                        </>
                      )}
                    </>
                  )}
                </div>
              </td>
              <td className="num">{short(t.hull_cost)}</td>
              <td className="num small">{range(t.build)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Panel>
  )
}
