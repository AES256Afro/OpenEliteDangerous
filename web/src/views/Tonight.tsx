import { ago, cr, ly, num } from '../format'
import type { CommanderState } from '../types'
import { Bar, Empty, ErrorLine, KV, Panel, PlotIt, useFetch } from '../ui'

interface Card {
  key: string
  title: string
  tag: string
  view: string
  lines?: string[]
  ready?: string
  plot?: string[]
  links?: { label: string; view: string }[]
}

interface WorthItem {
  key: string
  severity: 'do' | 'soon' | 'idea'
  title: string
  why: string
  action: string
  view: string
  system: string
  link: string
  amount: number
}

const TONE: Record<string, string> = { do: 'bad', soon: 'warn', idea: 'off' }
const LABEL: Record<string, string> = { do: 'Do this', soon: 'Soon', idea: 'Idea' }

export function Tonight({ state, nav }: { state: CommanderState; nav: (to: string) => void }) {
  const cards = useFetch<Card[]>('/api/advisor/tonight', state.version)
  const worth = useFetch<WorthItem[]>('/api/advisor/worth-doing', state.version)
  const ship = state.current_ship_id != null ? state.ships[String(state.current_ship_id)] : undefined
  const l = state.location
  const cargo = Object.values(state.cargo).reduce((a, b) => a + b, 0)

  return (
    <div className="stack">
      <div>
        <h1>What do you want to do tonight?</h1>
        <p className="sub">Each card is written from your own ships, ranks and materials. Pick one and the app lays out the steps.</p>
      </div>

      <div className="moods">
        {(cards.data || []).map((c) => (
          <div key={c.key} className="mood" role="button" tabIndex={0} onClick={() => nav(c.view)} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), nav(c.view))}>
            <div className="t">
              {c.title}
              {c.tag && <small>{c.tag}</small>}
            </div>
            {(c.lines || []).map((line, i) => (
              <div key={i} className="d">
                {line}
              </div>
            ))}
            {c.plot && c.plot.length > 0 && (
              <div className="d">
                Plot a route:{' '}
                {c.plot.map((s, i) => (
                  <span key={s}>
                    {i ? ', ' : ''}
                    <PlotIt system={s}>{s}</PlotIt>
                  </span>
                ))}
              </div>
            )}
            {(c.links || []).map((l) => (
              <div key={l.view} className="d">
                <a href={`#/${l.view}`} onClick={(e) => (e.preventDefault(), e.stopPropagation(), nav(l.view))}>
                  {l.label}
                </a>
              </div>
            ))}
            {c.ready && <div className="r">{c.ready}</div>}
          </div>
        ))}
      </div>
      <ErrorLine error={cards.error} />

      <div className="cols">
        <Panel title="Worth doing" tight actions={<span className="muted">{(worth.data || []).length} items</span>}>
          <ErrorLine error={worth.error} />
          {worth.data && worth.data.length === 0 && <Empty>Nothing is waiting on you. Enjoy the flight.</Empty>}
          <ul className="list">
            {(worth.data || []).map((w) => (
              <li key={w.key} className={w.view ? 'clickable' : ''} onClick={() => w.view && nav(w.view)}>
                <span className={`dot ${TONE[w.severity] || 'off'}`} title={LABEL[w.severity]} />
                <div>
                  <div className="what">{w.title}</div>
                  <div className="why">{w.why}</div>
                  {w.action && <div className="why">{w.action}</div>}
                </div>
                <div className="go muted small">
                  {w.amount ? <span className="mono">{cr(w.amount)}</span> : null}
                  {w.system ? (
                    <div>
                      {w.system} <PlotIt system={w.system} here={l.system} />
                    </div>
                  ) : null}
                  {w.link ? (
                    <a href={w.link} target="_blank" rel="noreferrer noopener" onClick={(e) => e.stopPropagation()}>
                      link
                    </a>
                  ) : null}
                </div>
              </li>
            ))}
          </ul>
        </Panel>

        <div className="stack">
          <Panel title="Right now">
            <KV
              rows={[
                ['Where', `${l.system || 'Unknown'}${l.station ? `, ${l.station}` : l.body ? `, ${l.body}` : ''}`],
                ['Status', statusWords(state)],
                ['Ship', ship ? `${ship.name ? `${ship.name} (${ship.display_name})` : ship.display_name}` : 'On foot, no ship here'],
                ['Jump range', ship ? ly(ship.max_jump_range) : ''],
                ['Fuel', <Fuel key="f" state={state} />],
                [
                  'Cargo',
                  <span key="cg">
                    {ship ? `${num(cargo)} of ${num(ship.cargo_capacity)} t` : num(cargo)}
                    {cargo > 0 && (
                      <>
                        {' '}
                        <a href="#/finders/sell">where to sell</a>
                      </>
                    )}
                  </span>,
                ],
                ['Credits', <span key="c" className="mono">{cr(state.credits)}</span>],
                ['Rebuy', ship ? <span key="r" className="mono">{cr(ship.rebuy)}</span> : ''],
                ['Legal', state.legal_state || 'Clean'],
                ['Mode', state.session.game_mode || ''],
                ['Last event', `${state.session.last_event_name} ${ago(state.session.last_event_time)}`],
              ].filter(([, v]) => v !== '' && v != null) as [string, React.ReactNode][]}
            />
          </Panel>
          {state.nav_route.length > 1 && (
            <Panel title="Plotted route" tight>
              <ul className="list">
                {state.nav_route.slice(0, 8).map((r, i) => (
                  <li key={i}>
                    <span className={`dot ${i === 0 ? 'ok' : 'off'}`} />
                    <div className="what">{r.StarSystem}</div>
                    <div className="go muted small mono">{r.StarClass}</div>
                  </li>
                ))}
                {state.nav_route.length > 8 && (
                  <li>
                    <span />
                    <div className="muted small">and {state.nav_route.length - 8} more jumps</div>
                    <div />
                  </li>
                )}
              </ul>
            </Panel>
          )}
        </div>
      </div>
    </div>
  )
}

function Fuel({ state }: { state: CommanderState }) {
  if (!state.fuel_capacity) return <span className="muted">unknown</span>
  const f = state.fuel_level / state.fuel_capacity
  return (
    <div>
      <span className="mono">
        {num(state.fuel_level, 1)} / {num(state.fuel_capacity, 0)} t
      </span>
      <Bar value={state.fuel_level} max={state.fuel_capacity} tone={f < 0.3 ? 'warn' : undefined} />
    </div>
  )
}

function statusWords(s: CommanderState): string {
  const l = s.location
  if (l.on_foot) return l.docked ? 'On foot, in a station' : 'On foot'
  if (l.in_srv) return 'In the SRV'
  if (l.docked) return 'Docked'
  if (l.landed) return 'Landed'
  if (l.in_supercruise) return 'In supercruise'
  return s.session.running ? 'In normal space' : 'Not in game'
}
