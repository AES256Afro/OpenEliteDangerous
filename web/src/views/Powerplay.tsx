import { useEffect, useState } from 'react'
import { num } from '../format'
import type { PowerModuleStep, PowerRow, PowerplayCycle, PowerplayView as View } from '../types'
import { Badge, Bar, ErrorLine, Ext, Panel, Stat, useFetch } from '../ui'

const WIKI = 'https://elite-dangerous.fandom.com/wiki/Powerplay'

type Rate = View['merit_rates'][number]

function hours(merits: number, r: Rate): string {
  const h = (per: number) => Math.max(1, Math.round(merits / per))
  if (merits <= 0) return 'done'
  if (!r.up_to) return `${num(h(r.per_hour))} h`
  const lo = h(r.up_to)
  const hi = h(r.per_hour)
  return lo === hi ? `${num(hi)} h` : `${num(lo)} to ${num(hi)} h`
}

function rate(r: Rate): string {
  return r.up_to ? `${num(r.per_hour)} to ${num(r.up_to)}` : num(r.per_hour)
}

const TURN = new Intl.DateTimeFormat('en-US', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'UTC' })

function countdown(iso: string, now: number): string {
  const s = Math.max(0, Math.round((Date.parse(iso) - now) / 1000))
  const d = Math.floor(s / 86400)
  const h = Math.floor((s % 86400) / 3600)
  const m = Math.floor((s % 3600) / 60)
  return d ? `${d} d ${h} h` : h ? `${h} h ${m} min` : `${m} min`
}

function useNow(ms: number): number {
  const [now, setNow] = useState(Date.now())
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), ms)
    return () => clearInterval(t)
  }, [ms])
  return now
}

function Cycle({ c }: { c: PowerplayCycle }) {
  const now = useNow(30_000)
  const here = c.here
  const since = c.tracked_since && Date.parse(c.tracked_since) > Date.parse(c.start) - 7 * 86400_000 ? c.tracked_since : null
  return (
    <Panel title="This cycle" actions={<span className="muted">turns {TURN.format(new Date(c.end))} UTC</span>}>
      <div className="stat-row">
        <Stat value={countdown(c.end, now)} label="Until the cycle turns" />
        {c.pledged && !c.assignments_first && (
          <>
            <Stat value={num(c.this_cycle)} label="Merits this cycle" />
            <Stat value={num(c.last_cycle)} label="Merits last cycle" />
          </>
        )}
      </div>
      {c.pledged && !c.assignments_first && c.rank_progress != null && (
        <div style={{ marginTop: 10 }}>
          <div className="small muted" style={{ marginBottom: 4 }}>
            Rank {c.rank} to {c.next_rank}: {Math.round(c.rank_progress * 100)}%, {num(c.to_next)} merits to go
            {c.cycles_to_next ? `, about ${c.cycles_to_next} cycle${c.cycles_to_next === 1 ? '' : 's'} at your best recent pace` : ''}
          </div>
          <Bar value={c.rank_progress} max={1} />
        </div>
      )}
      {here && (
        <p className="small" style={{ marginTop: 10 }}>
          <b>{here.system}</b>:{' '}
          {here.race.length > 0 ? (
            <>acquisition race, {here.race.map((r) => `${r.power} ${(r.progress * 100).toFixed(1)}%`).join(', ')}.</>
          ) : (
            <>
              {here.state || 'no Powerplay state'}
              {here.controlling ? ` for ${here.controlling}` : ''}
              {here.progress != null ? `, control ${Math.round(here.progress * 100)}%` : ''}. This cycle {num(here.reinforcement)} reinforcement against {num(here.undermining)} undermining.
            </>
          )}{' '}
          <span className="muted">From your last arrival there.</span>
        </p>
      )}
      <ul className="small" style={{ margin: '10px 0 0', paddingLeft: 18 }}>
        {c.at_turn.map((t) => (
          <li key={t}>{t}</li>
        ))}
      </ul>
      <p className="small muted" style={{ marginTop: 8 }}>
        The turn happens during Thursday's server maintenance, which Frontier starts at about 07:00 UTC.
        {c.pledged && ` Merits are summed from this PC's journals${since ? ` since ${new Date(since).toLocaleDateString('en-US', { day: 'numeric', month: 'short' })}` : ''}; play on another PC is not counted.`}
      </p>
    </Panel>
  )
}

function stepBadge(s: PowerModuleStep) {
  if (s.status === 'unlocked') return <Badge tone="ok">unlocked</Badge>
  if (s.status === 'next') return <Badge tone="accent">next</Badge>
  return <Badge>locked</Badge>
}

export function Powerplay({ version, want, nav }: { version: number; want: string[]; nav: (to: string) => void }) {
  const v = useFetch<View>(`/api/engineering/powerplay?want=${want.join(',')}`, version)
  const [sel, setSel] = useState<string | null>(null)
  const data = v.data
  if (!data) return <ErrorLine error={v.error} />

  const toggle = (key: string) => {
    const next = want.includes(key) ? want.filter((k) => k !== key) : [...want, key]
    nav(`engineering/powerplay/${next.join(',')}`)
  }
  const chosen = data.powers.find((p) => p.name === sel) || data.powers[0]
  const pledged = data.powers.find((p) => p.pledged)
  const pledge = data.pledge
  const columns = [...data.powers].sort((a, b) => Number(b.pledged) - Number(a.pledged) || a.name.localeCompare(b.name))
  // What the hours column counts toward: the picked modules with the chosen Power, else the pledge's next module, else rank 34 from zero.
  const target =
    want.length && chosen.merits_all != null
      ? { merits: chosen.merits_all, label: `your picks with ${chosen.name}` }
      : pledge?.next_module
        ? { merits: pledge.next_module.to_go, label: `the ${pledge.next_module.name}` }
        : { merits: chosen.order[0].merits, label: 'the first module (rank 34)' }

  return (
    <div className="stack">
      <Cycle c={data.cycle} />
      {pledge ? (
        <Panel title={`Pledged to ${pledge.power}`}>
          <div className="stat-row">
            <Stat value={num(pledge.rank)} label="Rank" />
            <Stat value={num(pledge.merits)} label="Merits" />
            <Stat value={num(pledge.to_next_rank)} label={`Merits to rank ${pledge.next_rank}`} />
            <Stat value={`${pledge.unlocked} / 12`} label="Power modules unlocked" />
          </div>
          {pledge.assignments_first && (
            <div className="tip warn" style={{ marginTop: 10 }}>
              Rank stays at 0 until you complete five weekly assignments from the Powerplay panel. Merits you earn before then still count, and the rank catches up once the fifth is done.
            </div>
          )}
          <p className="small" style={{ marginTop: 10 }}>
            {pledge.next_module ? (
              <>
                Next module: <b>{pledge.next_module.name}</b> at rank {pledge.next_module.rank}, {num(pledge.next_module.to_go)} merits to go.{' '}
              </>
            ) : (
              'All twelve Power modules are unlocked. '
            )}
            Rebuy discount when you die in {pledge.power}'s territory: {pledge.rebuy_now}%
            {pledge.rebuy_next ? `, ${pledge.rebuy_next.pct}% from rank ${pledge.rebuy_next.rank}.` : '.'}
          </p>
        </Panel>
      ) : (
        <div className="tip">
          You are not pledged to a Power, or have not logged in since pledging. Every Power unlocks all twelve Power modules, each at a different rank. Pick the modules you want below to see which Power gets you there for the fewest merits. Rank 1 comes after
          your first five weekly assignments; after that the rank follows your merits. Changing Power later resets your merits to 0 and starts a pledge cooldown (3 days the first time, then a week).
        </div>
      )}

      <Panel title="Which modules do you want?">
        <div className="btn-row" style={{ flexWrap: 'wrap' }}>
          {data.modules.map((m) => (
            <button key={m.key} className={`btn small ${want.includes(m.key) ? 'primary' : ''}`} onClick={() => toggle(m.key)} title={m.what}>
              {m.name}
            </button>
          ))}
          {want.length > 0 && (
            <button className="btn small" onClick={() => nav('engineering/powerplay')}>
              Clear
            </button>
          )}
        </div>
        {data.advice && (
          <div className="tip" style={{ marginTop: 10 }}>
            {data.advice}
          </div>
        )}
      </Panel>

      <Panel title={want.length ? 'Powers, fewest merits to your picks first' : 'Powers'} tight>
        <table className="grid">
          <thead>
            <tr>
              <th>Power</th>
              <th>Allegiance</th>
              {want.length > 0 && <th className="num">All picks at rank</th>}
              {want.length > 0 && <th className="num">Merits {pledged ? 'still' : ''} needed</th>}
              <th>First module (rank 34)</th>
              <th>In its own territory</th>
            </tr>
          </thead>
          <tbody>
            {data.powers.map((p) => (
              <tr key={p.name} className={`clickable ${p.name === chosen.name ? 'selected' : ''}`} onClick={() => setSel(p.name)}>
                <td>
                  {p.name} {p.pledged && <Badge tone="accent">pledged</Badge>}
                  <div className="faint small">HQ {p.hq}</div>
                </td>
                <td>{p.allegiance}</td>
                {want.length > 0 && <td className="num mono">{p.rank_all}</td>}
                {want.length > 0 && <td className="num mono">{num(p.merits_all ?? 0)}</td>}
                <td>{p.order[0].name}</td>
                <td className="small">{p.benefits.map((b) => b.text).join('; ')}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Panel>

      <OrderPanel power={chosen} want={want} />

      <Panel title="Merits per hour that players report" tight>
        <table className="grid">
          <thead>
            <tr>
              <th>Activity</th>
              <th className="num">Merits an hour</th>
              <th className="num">Hours to {target.label}</th>
            </tr>
          </thead>
          <tbody>
            {data.merit_rates.map((r) => (
              <tr key={r.activity}>
                <td>
                  {r.activity}
                  {r.note && <span className="faint small"> ({r.note})</span>}
                </td>
                <td className="num mono">{rate(r)}</td>
                <td className="num mono">{hours(target.merits, r)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <p className="faint small" style={{ padding: '8px 14px' }}>
          Community figures from late 2024 to 2025, not checked here. Frontier has rebalanced merits since, and the right system (your Power's, or one it is acquiring) matters more than the activity. The Powerplay activity guide covers where to earn them:{' '}
          <a href="#/activities/powerplay">Activities, Powerplay</a>.
        </p>
      </Panel>

      <Panel title="Unlock rank for every Power and module" tight>
        <table className="grid">
          <thead>
            <tr>
              <th>Module</th>
              {columns.map((p) => (
                <th key={p.name} className="num" title={p.name} style={p.pledged ? { color: 'var(--accent)' } : undefined}>
                  {p.short}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.modules.map((m) => {
              const low = data.earliest[m.key].rank
              return (
                <tr key={m.key} className={want.includes(m.key) ? 'selected' : ''}>
                  <td title={m.what}>{m.name}</td>
                  {columns.map((p) => {
                    const r = m.ranks[p.name]
                    return (
                      <td key={p.name} className="num mono" style={r === low ? { color: 'var(--accent)', fontWeight: 600 } : undefined}>
                        {r}
                      </td>
                    )
                  })}
                </tr>
              )
            })}
          </tbody>
        </table>
        <p className="faint small" style={{ padding: '8px 14px' }}>
          Highlighted: the earliest rank for that module. Ranks come from the community-collected unlock table on the <Ext href={WIKI}>Elite Dangerous wiki Powerplay page</Ext>, read 2026-12-17 and not checked in game. Rank 34 needs 247,000 merits, rank 97 needs 751,000.
        </p>
      </Panel>
    </div>
  )
}

function OrderPanel({ power, want }: { power: PowerRow; want: string[] }) {
  return (
    <Panel title={`Unlock order with ${power.name}`} tight>
      <table className="grid">
        <thead>
          <tr>
            <th className="num">Rank</th>
            <th>Module</th>
            <th className="num">{power.pledged ? 'Merits to go' : 'Merits from zero'}</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          {power.order.map((s) => (
            <tr key={s.key} className={want.includes(s.key) ? 'selected' : ''}>
              <td className="num mono">{s.rank}</td>
              <td>
                {s.name}
                <div className="faint small">{s.what}</div>
                {s.owned && <div className="small">{s.owned}</div>}
              </td>
              <td className="num mono">{s.status === 'unlocked' ? '' : num(s.to_go)}</td>
              <td>{power.pledged ? stepBadge(s) : null}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </Panel>
  )
}
