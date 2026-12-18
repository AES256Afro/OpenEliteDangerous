import { useState } from 'react'
import { num } from '../format'
import type { CommanderState } from '../types'
import { Badge, Bar, Empty, ErrorLine, Ext, KV, OpenIn, Panel, PlotIt, Stat, Tabs, useFetch } from '../ui'

interface UnlockItem {
  kind: string
  symbol: string
  name: string
  count: number
  have: number | null
  type?: string
  tradeable?: boolean
}

interface Eng {
  id: number
  kind: 'ship' | 'odyssey'
  name: string
  workshop: string
  system: string
  body: string
  region: string
  permit?: string
  discovered: string | { referral: string | string[] }
  invite: string
  invite_met: boolean | null
  invite_help?: { label: string; view: string } | null
  invite_progress: string
  unlock?: string
  unlock_items: UnlockItem[]
  access_boost?: string
  modules?: Record<string, number>
  reveals?: string[]
  suit_mods?: string[]
  weapon_mods?: string[]
  referral_item?: { name: string; count: number; reveals: string }
  notes?: string
  inara_url?: string
  status: 'Unlocked' | 'Invited' | 'Known' | 'Unrevealed'
  rank: number
  rank_progress: number
  next: string
}

interface Coverage {
  module: string
  now: number
  now_by: string
  best: number
  best_by: string[]
}

interface Resp {
  summary: { unlocked: number; invited: number; known: number; unrevealed: number; grade5: number; total: number }
  ship: Eng[]
  odyssey: Eng[]
  coverage: Coverage[]
}

const STATUS_TONE: Record<string, 'ok' | 'warn' | 'accent' | undefined> = { Unlocked: 'ok', Invited: 'accent', Known: 'warn', Unrevealed: undefined }
const STATUS_TEXT: Record<string, string> = { Unlocked: 'Unlocked', Invited: 'Invited', Known: 'Known, not invited', Unrevealed: 'Not revealed yet' }

export function Engineers({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const r = useFetch<Resp>('/api/engineers', state.version)
  const [tab, setTab] = useState<'ship' | 'odyssey' | 'coverage'>((route[1] as 'ship' | 'odyssey' | 'coverage') || 'ship')
  const selId = route[2] ? Number(route[2]) : null
  const all = [...(r.data?.ship || []), ...(r.data?.odyssey || [])]
  const sel = all.find((e) => e.id === selId) || null
  const list = tab === 'ship' ? r.data?.ship || [] : r.data?.odyssey || []

  return (
    <div className="stack">
      <div>
        <h1>Engineers</h1>
        <p className="sub">Who you can reach, what each one needs from you, and the one next thing to do. Rolls are deterministic since the 2024 rebalance: a full grade 1 to 5 modification is 15 rolls at grade 5 access.</p>
      </div>
      {r.data && (
        <div className="stat-row">
          <Stat value={num(r.data.summary.unlocked)} label="Unlocked" />
          <Stat value={num(r.data.summary.grade5)} label="At grade 5 access" />
          <Stat value={num(r.data.summary.invited)} label="Invited, go and unlock" />
          <Stat value={num(r.data.summary.known)} label="Known, requirement open" />
          <Stat value={num(r.data.summary.unrevealed)} label="Not revealed yet" />
        </div>
      )}
      <ErrorLine error={r.error} />
      <Tabs
        tabs={[
          { key: 'ship', label: 'Ship engineers', count: r.data?.ship.length },
          { key: 'odyssey', label: 'On-foot engineers', count: r.data?.odyssey.length },
          { key: 'coverage', label: 'What you can engineer' },
        ]}
        value={tab}
        onChange={(k) => {
          setTab(k)
          nav(`engineers/${k}`)
        }}
      />

      {tab === 'coverage' ? (
        <CoverageTable rows={r.data?.coverage || []} />
      ) : (
        <div className="cols">
          <Panel tight>
            <table className="grid">
              <thead>
                <tr>
                  <th>Engineer</th>
                  <th>Where</th>
                  <th>Status</th>
                  <th>Next</th>
                </tr>
              </thead>
              <tbody>
                {list.map((e) => (
                  <tr key={e.id} className={`clickable ${e.id === selId ? 'selected' : ''}`} onClick={() => nav(`engineers/${tab}/${e.id}`)}>
                    <td>
                      <b>{e.name}</b>
                      <div className="muted small">{e.workshop}</div>
                    </td>
                    <td className="small">
                      {e.system} {e.body}
                      {e.region !== 'bubble' && <div className="muted">{e.region}</div>}
                      {e.permit && <div className="warn">permit</div>}
                    </td>
                    <td className="small" style={{ minWidth: 120 }}>
                      <Badge tone={STATUS_TONE[e.status]}>{STATUS_TEXT[e.status]}</Badge>
                      {e.kind === 'ship' && e.status === 'Unlocked' && (
                        <div style={{ marginTop: 6 }}>
                          <span className="mono muted">grade {e.rank}</span>
                          <Bar value={e.rank + e.rank_progress / 100} max={5} tone={e.rank >= 5 ? 'ok' : undefined} />
                        </div>
                      )}
                      {e.status === 'Known' && e.invite_met === true && <div className="ok" style={{ marginTop: 4 }}>requirement met</div>}
                    </td>
                    <td className="small muted">{e.next}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Panel>
          {sel ? <Detail e={sel} here={state.location.system} /> : <Panel><Empty>Pick an engineer for the unlock steps.</Empty></Panel>}
        </div>
      )}
    </div>
  )
}

function Detail({ e, here }: { e: Eng; here: string }) {
  const discovered = typeof e.discovered === 'string' ? 'Known from the start' : `Referral from ${Array.isArray(e.discovered.referral) ? e.discovered.referral.join(', ') : e.discovered.referral}`
  return (
    <div className="stack">
      <Panel title={e.name} actions={e.inara_url ? <Ext href={e.inara_url}>Inara page</Ext> : <Ext href={`https://inara.cz/elite/engineers/`}>Inara engineers</Ext>}>
        <KV
          rows={[
            [
              'Workshop',
              <span key="w">
                {e.workshop}, {e.system} {e.body} <PlotIt system={e.system} here={here} /> <OpenIn system={e.system} />
              </span>,
            ],
            ['Region', e.region === 'bubble' ? 'The bubble' : e.region === 'colonia' ? 'Colonia (about 22,000 ly)' : e.region === 'witch head' ? 'Witch Head Nebula (about 900 ly)' : e.region],
            ['Permit', e.permit || 'none needed'],
            ['Found by', discovered],
            ['Status', <Badge key="s" tone={STATUS_TONE[e.status]}>{STATUS_TEXT[e.status]}</Badge>],
            ...(e.kind === 'ship' && e.status === 'Unlocked' ? [['Access', `grade ${e.rank}, ${e.rank_progress}% to the next`] as [string, string]] : []),
          ]}
        />
      </Panel>
      <Panel title="Next">
        <p className="tip">{e.next}</p>
      </Panel>
      <Panel title="Invite requirement">
        <p>
          {e.invite}
          {e.invite_met === true && <span className="ok"> Met.</span>}
          {e.invite_met === false && <span className="warn"> Not yet.</span>}
        </p>
        {e.invite_progress && <p className="muted small">{e.invite_progress}</p>}
        {e.invite_help && (
          <p className="small">
            <a href={`#/${e.invite_help.view}`}>{e.invite_help.label}</a>
          </p>
        )}
      </Panel>
      {e.unlock && (
        <Panel title="Unlock hand-in">
          <p>{e.unlock}</p>
          {e.unlock_items.map((it, i) => (
            <div key={i} className="small">
              {it.name}: <span className="mono">{it.have != null ? `${num(it.have)} of ${num(it.count)}` : num(it.count)}</span>
              {it.have != null && it.have >= it.count && <span className="ok"> ready</span>}
              {it.kind === 'commodity' && <span className="muted"> (in cargo)</span>}
              {it.kind === 'vouchers' && <span className="muted"> (unclaimed vouchers on you now)</span>}
              {(it.have == null || it.have < it.count) && <WhereToGet it={it} />}
            </div>
          ))}
          {e.access_boost && e.access_boost !== 'none' && <p className="muted small" style={{ marginTop: 8 }}>Faster access: {e.access_boost}.</p>}
        </Panel>
      )}
      {e.referral_item && (
        <Panel title="Referral">
          <p>
            Hand over {e.referral_item.count} {e.referral_item.name} to reveal {e.referral_item.reveals}.
          </p>
        </Panel>
      )}
      {e.modules && (
        <Panel title="Modifies" tight>
          <table className="grid">
            <tbody>
              {Object.entries(e.modules)
                .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
                .map(([m, g]) => (
                  <tr key={m}>
                    <td>{m}</td>
                    <td className="num">
                      <Badge tone={g >= 5 ? 'accent' : undefined}>G{g}</Badge>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </Panel>
      )}
      {(e.suit_mods || e.weapon_mods) && (
        <Panel title="Modifications">
          {e.suit_mods && <p className="small"><b>Suits:</b> {e.suit_mods.join(', ')}</p>}
          {e.weapon_mods && <p className="small"><b>Weapons:</b> {e.weapon_mods.join(', ')}</p>}
        </Panel>
      )}
      {e.reveals && e.reveals.length > 0 && (
        <Panel title="Reveals">
          <p className="small">{e.reveals.join(', ')} once you reach grade 3 to 4 here.</p>
        </Panel>
      )}
      {e.notes && (
        <Panel title="Notes">
          <p className="small">{e.notes}</p>
        </Panel>
      )}
    </div>
  )
}

function CoverageTable({ rows }: { rows: Coverage[] }) {
  return (
    <Panel title="Best grade you can apply now, per module" tight>
      <table className="grid">
        <thead>
          <tr>
            <th>Module</th>
            <th>Now</th>
            <th>With</th>
            <th>Best anywhere</th>
            <th>Who offers it</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((c) => (
            <tr key={c.module}>
              <td>{c.module}</td>
              <td>{c.now ? <Badge tone={c.now >= c.best ? 'ok' : 'warn'}>G{c.now}</Badge> : <Badge tone="bad">none</Badge>}</td>
              <td className="small muted">{c.now_by}</td>
              <td>
                <Badge>G{c.best}</Badge>
              </td>
              <td className="small muted">{c.best_by.join(', ')}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length === 0 && <Empty>Loading.</Empty>}
    </Panel>
  )
}

function WhereToGet({ it }: { it: UnlockItem }) {
  if (it.kind === 'commodity') {
    return (
      <>
        {' · '}
        <a href={`#/finders/buy/${encodeURIComponent(it.name)}/${it.count}`}>where to get it</a>
      </>
    )
  }
  if (it.kind === 'material' && it.type) {
    return (
      <>
        {' · '}
        <a href={`#/materials/${it.type}/${it.symbol}`}>where to get it</a>
        {it.tradeable && (
          <>
            {' · '}
            <a href={`#/finders/service/trader-${it.type.toLowerCase()}`}>nearest {it.type} trader</a>
          </>
        )}
      </>
    )
  }
  return null
}
