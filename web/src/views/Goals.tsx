import type { ReactNode } from 'react'
import { ago, ly, num, untilText } from '../format'
import type { CommanderState, CommunityGoalsView } from '../types'
import { Badge, Bar, Empty, Ext, KV, OpenIn, Panel, PlotIt, useFetch } from '../ui'

export function Goals({ state }: { state: CommanderState }) {
  const v = useFetch<CommunityGoalsView>('/api/community-goals', state.version)
  const d = v.data
  const here = state.location.system
  return (
    <div className="stack">
      <div>
        <h1>Community goals</h1>
        <p className="sub">
          Every goal running now, from Frontier's own list, with your part in each from the journal once you sign up at the station. Contributions count in Solo and Private Group as well as Open.
        </p>
      </div>
      {v.error && <p className="bad small">Could not load: {v.error}</p>}
      {d?.error && <p className="warn">{d.error}. Goals you joined in game still show below.</p>}
      {d && d.goals.length === 0 && (
        <Empty>
          No community goal is running right now. The list comes from Frontier and is checked once an hour; <Ext href="https://www.elitedangerous.com/community/goals">elitedangerous.com</Ext> shows the same list.
        </Empty>
      )}
      {d?.goals.map((g) => (
        <Panel
          key={g.id}
          title={g.title || 'Community goal'}
          actions={
            <div className="btn-row">
              {g.joined && <Badge tone="ok">joined</Badge>}
              {g.complete && <Badge tone="accent">complete</Badge>}
              {g.activity && <Badge>{g.activity}</Badge>}
            </div>
          }
        >
          <KV
            rows={[
              [
                'Where',
                <span key="w">
                  {g.station ? `${g.station}, ` : ''}
                  {g.system}
                  {g.distance_ly != null && <span className="muted"> · {ly(g.distance_ly, 0)}</span>} <PlotIt system={g.system} here={here} />
                  <OpenIn system={g.system} station={g.station || undefined} />
                </span>,
              ],
              ['Ends', untilText(g.expiry) || 'not given'],
              ...(g.target
                ? ([
                    [
                      'Progress',
                      <span key="p">
                        <Bar value={g.qty} max={g.target} tone={g.pct != null && g.pct >= 100 ? 'ok' : undefined} /> {num(g.qty)} of {num(g.target)} ({num(g.pct, 0)}%)
                      </span>,
                    ],
                  ] as [string, ReactNode][])
                : []),
              ...(g.commodities ? ([['Wanted', g.commodities]] as [string, ReactNode][]) : []),
              ...(g.joined
                ? ([
                    ['Your part', `${num(g.contribution)}${g.band ? `, top ${g.band}%` : ''}${g.top_rank ? `, in the top ${g.top_size}` : ''}`],
                    ['Tier', `${g.tier} of ${g.top_tier || '?'}${g.contributors ? ` · ${num(g.contributors)} commanders` : ''}`],
                    ...(g.bonus ? ([['Reward so far', `${num(g.bonus)} Cr`]] as [string, ReactNode][]) : []),
                  ] as [string, ReactNode][])
                : []),
            ]}
          />
          {g.objective && <p>{g.objective}</p>}
          {g.bulletin && <p className="muted small">{g.bulletin}</p>}
          {!g.joined && <p className="faint small">Sign up for it at {g.station || 'the goal station'} before you hand anything in.</p>}
        </Panel>
      ))}
      {d && (
        <p className="faint small">
          Frontier's list{d.fetched_at ? `, fetched ${ago(new Date(d.fetched_at * 1000).toISOString())}` : ''}. Tier reward bands are on <Ext href="https://inara.cz/elite/communitygoals/">Inara</Ext>.
        </p>
      )}
    </div>
  )
}
