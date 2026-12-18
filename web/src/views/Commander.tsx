import { cr, hours, num, pct } from '../format'
import type { CommanderState } from '../types'
import { Bar, KV, Panel, Stat, useFetch } from '../ui'

const RANK_ORDER = ['Combat', 'Trade', 'Explore', 'Soldier', 'Exobiologist', 'Empire', 'Federation', 'CQC']
const RANK_LABEL: Record<string, string> = { Explore: 'Exploration', Soldier: 'Mercenary', Empire: 'Imperial Navy', Federation: 'Federal Navy' }
const RANK_MAX: Record<string, number> = { Combat: 8, Trade: 8, Explore: 8, Soldier: 8, Exobiologist: 8, Empire: 14, Federation: 14, CQC: 8 }

type Stats = Record<string, Record<string, number | string>>

export function Commander({ state }: { state: CommanderState }) {
  const stats = useFetch<Stats>('/api/state/statistics', state.version)
  const s = stats.data || {}
  const g = (section: string, key: string): number | undefined => {
    const v = s[section]?.[key]
    return typeof v === 'number' ? v : undefined
  }

  return (
    <div className="stack">
      <div>
        <h1>CMDR {state.commander}</h1>
        <p className="sub">
          {state.session.game_mode} · {state.session.odyssey ? 'Odyssey' : state.session.horizons ? 'Horizons' : ''} · game {state.session.game_version}
        </p>
      </div>

      <div className="stat-row">
        <Stat value={cr(state.credits)} label="Credits" />
        {g('Bank_Account', 'Current_Wealth') != null && <Stat value={cr(g('Bank_Account', 'Current_Wealth'))} label="Total wealth (ships included)" />}
        {g('Exploration', 'Time_Played') != null && <Stat value={hours(g('Exploration', 'Time_Played'))} label="Played" />}
        {g('Exploration', 'Systems_Visited') != null && <Stat value={num(g('Exploration', 'Systems_Visited'))} label="Systems visited" />}
        {g('Exploration', 'Total_Hyperspace_Jumps') != null && <Stat value={num(g('Exploration', 'Total_Hyperspace_Jumps'))} label="Jumps" />}
        {g('Exploration', 'Greatest_Distance_From_Start') != null && <Stat value={`${num(g('Exploration', 'Greatest_Distance_From_Start'))} ly`} label="Farthest from start" />}
        <Stat value={num(Object.keys(state.ships).length)} label="Ships" />
        {state.loan > 0 && <Stat value={cr(state.loan)} label="Loan outstanding" />}
      </div>

      <div className="cols even">
        <Panel title="Ranks">
          <div className="stack">
            {RANK_ORDER.filter((k) => k in state.ranks).map((k) => {
              const rank = state.ranks[k]
              const prog = state.progress[k] ?? 0
              const max = RANK_MAX[k] || 8
              return (
                <div key={k}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', gap: 12 }}>
                    <span>
                      <span className="muted">{RANK_LABEL[k] || k}</span> <b>{state.display.ranks[k]}</b>
                    </span>
                    <span className="mono muted small">
                      {rank}/{max} · {pct(prog)} to next
                    </span>
                  </div>
                  <Bar value={rank + prog / 100} max={max} tone={prog >= 100 ? 'ok' : undefined} />
                  {(k === 'Federation' || k === 'Empire') && rank < max && (
                    <div className="small" style={{ marginTop: 2 }}>
                      <a href={`#/path/rank/${k}/next-ship`}>{prog >= 100 ? 'Promotion waiting: how to take it' : 'Path to the next navy ship'}</a>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        </Panel>

        <div className="stack">
          <Panel title="Reputation">
            <div className="stack">
              {['Federation', 'Empire', 'Alliance', 'Independent'].filter((k) => k in state.reputation).map((k) => {
                const v = state.reputation[k]
                return (
                  <div key={k}>
                    <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                      <span className="muted">{k}</span>
                      <span>
                        <b>{repBand(v)}</b> <span className="mono muted small">{num(v)}</span>
                      </span>
                    </div>
                    <Bar value={v + 100} max={200} tone={v >= 35 ? 'ok' : v < -35 ? 'warn' : undefined} />
                  </div>
                )
              })}
            </div>
          </Panel>
          {state.powerplay.power && (
            <Panel title="Powerplay" actions={<a href="#/engineering/powerplay">Module unlocks by rank</a>}>
              <KV
                rows={[
                  ['Power', state.powerplay.power],
                  ['Rank', num(state.powerplay.rank)],
                  ['Merits', num(state.powerplay.merits)],
                  ['Pledged', hours(state.powerplay.time_pledged)],
                ]}
              />
            </Panel>
          )}
        </div>
      </div>

      <Panel title="Career totals (from the game's Statistics event)" tight>
        {Object.keys(s).length === 0 ? (
          <div className="empty">No Statistics event in the journal yet. It is written at every login.</div>
        ) : (
          Object.entries(s).map(([section, rows]) => (
            <details key={section} className="fold">
              <summary>
                <span>{section.replace(/_/g, ' ')}</span>
                <span className="muted small">{Object.keys(rows).length} values</span>
              </summary>
              <div className="pb">
                <KV rows={Object.entries(rows).map(([k, v]) => [k.replace(/_/g, ' '), <span key={k} className="mono">{formatStat(k, v)}</span>])} />
              </div>
            </details>
          ))
        )}
      </Panel>
    </div>
  )
}

function formatStat(key: string, v: number | string): string {
  if (typeof v !== 'number') return String(v)
  if (/Profit|Wealth|Spent|Earn|Credits|Insurance|Fines|Bounties$|Value|Income|Paid|Cost|Claimed_Profit/i.test(key) && !/Count|Total_Hyperspace/.test(key)) return cr(v)
  if (/Time_Played|Time_Pledged/.test(key)) return hours(v)
  if (/Distance/.test(key)) return `${num(v)} ly`
  return num(v, Number.isInteger(v) ? 0 : 2)
}

export function repBand(v: number): string {
  if (v < -90) return 'Hostile'
  if (v < -35) return 'Unfriendly'
  if (v < 4) return 'Neutral'
  if (v < 35) return 'Cordial'
  if (v < 90) return 'Friendly'
  return 'Allied'
}
