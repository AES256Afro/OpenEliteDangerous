import { useEffect, useState } from 'react'
import { api } from '../api'
import { ago, cr, ly, num } from '../format'
import type { CommanderState, TradeLive, TradeLoop, TradePlan, TradeRouteResult, TradeView } from '../types'
import { Badge, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, Stat, useFetch } from '../ui'

export function Trade({ state }: { state: CommanderState }) {
  const [tick, setTick] = useState(0)
  const v = useFetch<TradeView>('/api/trade', state.version + tick)
  const [view, setView] = useState<TradeView | null>(null)
  const data = view ?? v.data
  const running = data?.plan?.state === 'running'

  useEffect(() => {
    if (v.data) setView(v.data)
  }, [v.data])
  useEffect(() => {
    if (!running) return
    const t = window.setTimeout(() => setTick((n) => n + 1), 2000)
    return () => window.clearTimeout(t)
  }, [running, v.data])

  return (
    <div className="stack">
      <div>
        <h1>Trade</h1>
        <p className="sub">
          The most profitable chain of trades from a station, or a loop near it you can fly again and again, worked out by Spansh from the market data players upload, and sized to your hold, credits and pad. Prices move: check the market
          before you buy. Ships, loadouts and dangers are in the <a href="#/activities/trading">trading guide</a>.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {data && <PlanForm view={data} onStarted={setView} />}
      {data?.plan && <Result plan={data.plan} live={data.live} here={data.here} credits={data.credits} onClear={async () => setView(await api.del<TradeView>('/api/trade'))} />}
    </div>
  )
}

function PlanForm({ view, onStarted }: { view: TradeView; onStarted: (v: TradeView) => void }) {
  const [kind, setKind] = useState<'trade' | 'loops'>('trade')
  const [origin, setOrigin] = useState<'docked' | 'last' | 'near'>(view.docked ? 'docked' : view.last_dock ? 'last' : 'near')
  const [system, setSystem] = useState('')
  const [hops, setHops] = useState('3')
  const [hopLy, setHopLy] = useState('30')
  const [within, setWithin] = useState('40')
  const [loopSize, setLoopSize] = useState('2')
  const [capital, setCapital] = useState('')
  const [cargo, setCargo] = useState('')
  const [maxLs, setMaxLs] = useState('5000')
  const [age, setAge] = useState('3')
  const [planetary, setPlanetary] = useState(false)
  const [avoidLoops, setAvoidLoops] = useState(false)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const s = view.ship

  const go = async () => {
    setBusy(true)
    setErr('')
    try {
      onStarted(
        await api.post<TradeView>('/api/trade', {
          kind,
          origin,
          system: system.trim(),
          capital: capital ? Number(capital) : null,
          cargo: cargo ? Number(cargo) : null,
          max_hops: Number(hops) || 3,
          max_hop_distance: Number(hopLy) || 30,
          within: Number(within) || 40,
          loop_size: Number(loopSize) || 2,
          max_ls: Number(maxLs),
          max_age_days: Number(age),
          planetary,
          avoid_loops: avoidLoops,
        }),
      )
    } catch (e) {
      setErr((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <Panel title="Plan">
      <div className="stack">
        <div className="seg">
          <button className={kind === 'trade' ? 'active' : ''} onClick={() => setKind('trade')}>
            Trade route
          </button>
          <button className={kind === 'loops' ? 'active' : ''} onClick={() => setKind('loops')}>
            Loop (milk run)
          </button>
        </div>
        <p className="small muted" style={{ margin: 0 }}>
          {kind === 'trade'
            ? 'Buy here, sell at the next station, buy again there, for as many hops as you choose. Each hop fills the hold with what pays most for the credits you have.'
            : 'Round trips of two to five stations near the start: buy at each, sell at the next, end where you began. Every stop must stock a full hold of its commodity.'}
        </p>
        <div>
          <div className="field">
            <label>Start from</label>
            <select value={origin} onChange={(e) => setOrigin(e.target.value as 'docked' | 'last' | 'near')}>
              {view.docked && (
                <option value="docked">
                  {view.docked.station}, where you are docked
                </option>
              )}
              {view.last_dock && (!view.docked || view.last_dock.station !== view.docked.station) && (
                <option value="last">
                  {view.last_dock.station} in {view.last_dock.system}, docked {ago(view.last_dock.at)}
                </option>
              )}
              <option value="near">The nearest market to a system</option>
            </select>
          </div>
          {origin === 'near' && (
            <div className="field">
              <label>System</label>
              <input value={system} onChange={(e) => setSystem(e.target.value)} placeholder={view.here || 'System name'} />
            </div>
          )}
          {kind === 'trade' ? (
            <>
              <div className="field">
                <label>Hops</label>
                <input type="number" min={1} max={10} value={hops} onChange={(e) => setHops(e.target.value)} />
              </div>
              <div className="field">
                <label>Credits to spend</label>
                <input type="number" min={1} value={capital} onChange={(e) => setCapital(e.target.value)} placeholder={num(view.credits)} />
              </div>
            </>
          ) : (
            <>
              <div className="field">
                <label>Stations in the loop</label>
                <select value={loopSize} onChange={(e) => setLoopSize(e.target.value)}>
                  {[2, 3, 4, 5].map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Within (ly of the start)</label>
                <input type="number" min={1} value={within} onChange={(e) => setWithin(e.target.value)} />
              </div>
            </>
          )}
          <div className="field">
            <label>Longest hop (ly)</label>
            <input type="number" min={1} value={hopLy} onChange={(e) => setHopLy(e.target.value)} />
          </div>
          <div className="field">
            <label>Hold (t)</label>
            <input type="number" min={1} value={cargo} onChange={(e) => setCargo(e.target.value)} placeholder={s.cargo ? `${num(s.cargo)}${s.ship ? `, ${s.ship}` : ''}` : 'Cargo capacity'} />
          </div>
          <div className="field">
            <label>Station at most this far from the star</label>
            <select value={maxLs} onChange={(e) => setMaxLs(e.target.value)}>
              <option value="1000">1,000 Ls</option>
              <option value="5000">5,000 Ls</option>
              <option value="20000">20,000 Ls</option>
              <option value="0">Any distance</option>
            </select>
          </div>
          <div className="field">
            <label>Prices no older than</label>
            <select value={age} onChange={(e) => setAge(e.target.value)}>
              <option value="1">1 day</option>
              <option value="3">3 days</option>
              <option value="7">7 days</option>
              <option value="0">Any age</option>
            </select>
          </div>
        </div>
        <div className="btn-row" style={{ flexWrap: 'wrap', gap: 16 }}>
          <label className="small">
            <input type="checkbox" checked={planetary} onChange={(e) => setPlanetary(e.target.checked)} /> Include planetary ports (longer approach, often better prices)
          </label>
          {kind === 'trade' && (
            <label className="small">
              <input type="checkbox" checked={avoidLoops} onChange={(e) => setAvoidLoops(e.target.checked)} /> Visit each station once
            </label>
          )}
        </div>
        {s.pad === 'M' && planetary && <div className="tip warn">Spansh can only require a large pad. With planetary ports on, a stop may have small pads only; check the pads before you go.</div>}
        <ErrorLine error={err} />
        <div className="btn-row">
          <button className="btn primary" onClick={go} disabled={busy || (origin === 'near' && !system.trim() && !view.here)}>
            {busy ? 'Sending to Spansh' : 'Ask Spansh'}
          </button>
          <span className="small faint">
            Fleet carriers, permit systems and illegal goods are left out. Plans come from <Ext href="https://spansh.co.uk/trade">Spansh</Ext>, a free community service run by one volunteer.
          </span>
        </div>
      </div>
    </Panel>
  )
}

function Result({ plan, live, here, credits, onClear }: { plan: TradePlan; live: TradeLive[] | null; here: string; credits: number; onClear: () => void }) {
  const m = plan.meta
  const title = `${plan.kind === 'trade' ? 'Trade route' : 'Loops'} from ${m.station}`
  const actions = (
    <span className="btn-row">
      <Ext href={plan.spansh_url}>Open in Spansh</Ext>
      <button className="btn small" onClick={onClear}>
        Clear
      </button>
    </span>
  )
  if (plan.state === 'running') {
    return (
      <Panel title={title} actions={actions}>
        <p className="muted">Spansh is working on it. A trade route usually takes under a minute.</p>
      </Panel>
    )
  }
  if (plan.state === 'error') {
    return (
      <Panel title={title} actions={actions}>
        <ErrorLine error={`Spansh: ${plan.error}`} />
      </Panel>
    )
  }
  const r = plan.result
  return (
    <Panel title={title} actions={actions}>
      <p className="small muted" style={{ marginTop: 0 }}>
        {m.system}
        {m.distance_ly ? `, ${ly(m.distance_ly)} from you` : ''}. Hold {num(m.cargo)} t{m.laden_range ? `, ${ly(m.laden_range, 2)} a jump with a full hold and tank` : ''}. Asked {ago(new Date(plan.created_at * 1000).toISOString())}.
      </p>
      {r && 'hops' in r ? <Route r={r} here={here} live={live} /> : r && 'loops' in r ? <Loops loops={r.loops} here={here} credits={credits} cargo={m.cargo} /> : null}
    </Panel>
  )
}

function Route({ r, here, live }: { r: TradeRouteResult; here: string; live: TradeLive[] | null }) {
  if (!r.hops.length) return <Empty>Spansh found no trade with these limits. Allow older prices, longer hops or planetary ports.</Empty>
  const off = (live || []).filter((g) => g.short || (g.price != null && g.price > g.planned))
  return (
    <div className="stack">
      <div className="stat-row">
        <Stat value={cr(r.profit)} label={`profit over ${r.hops.length} hop${r.hops.length === 1 ? '' : 's'}`} />
        <Stat value={ly(r.distance_ly)} label={r.jumps != null ? `about ${r.jumps} jumps` : 'between stations'} />
        <Stat value={ago(r.oldest) || 'unknown'} label="oldest price after the start" />
      </div>
      {live ? (
        off.length ? (
          <div className="tip warn">
            The market open in the game differs from Spansh's prices for the first hop:{' '}
            {off.map((g) => (g.price == null ? `${g.name} is not in stock` : `${g.name} costs ${cr(g.price)} (plan ${cr(g.planned)}), ${num(g.stock)} in stock`)).join('; ')}. Ask again once
            the market has gone to EDDN, or buy what the hold still fits.
          </div>
        ) : (
          <div className="tip">The market open in the game matches the first hop: every good is in stock at the planned price or less.</div>
        )
      ) : (
        r.start_updated && (
          <p className="small muted" style={{ margin: 0 }}>
            Spansh last saw prices at the start {ago(r.start_updated)}. Open the market there in the game and the app checks the first hop against it.
          </p>
        )
      )}
      {r.hops.map((h, i) => (
        <div key={i}>
          <div style={{ marginBottom: 4 }}>
            <strong>
              {i + 1}. {h.from.station}
            </strong>{' '}
            <span className="muted">
              ({h.from.system}, {num(h.from.distance_ls)} Ls)
            </span>{' '}
            to <strong>{h.to.station}</strong>{' '}
            <span className="muted">
              ({h.to.system}, {num(h.to.distance_ls)} Ls), {ly(h.distance_ly)}
              {h.jumps ? `, about ${h.jumps} jump${h.jumps === 1 ? '' : 's'}` : ''}
            </span>{' '}
            <PlotIt system={h.to.system} here={i === 0 ? here : h.from.system} /> <OpenIn system={h.to.system} station={h.to.station} marketId={h.to.market_id} />
          </div>
          <table className="grid">
            <thead>
              <tr>
                <th>Buy</th>
                <th className="num">Tonnes</th>
                <th className="num">Buy at</th>
                <th className="num">Sells for</th>
                <th className="num">Profit</th>
              </tr>
            </thead>
            <tbody>
              {h.goods.map((g) => (
                <tr key={g.name}>
                  <td>{g.name}</td>
                  <td className="num">{num(g.amount)}</td>
                  <td className="num" title={`${num(g.supply)} in stock`}>
                    {cr(g.buy)}
                  </td>
                  <td className="num" title={`demand ${num(g.demand)}`}>
                    {cr(g.sell)}
                  </td>
                  <td className="num">
                    {cr(g.total)}
                    <div className="small faint">{cr(g.profit)} a tonne</div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="small muted" style={{ marginTop: 4 }}>
            Spend {cr(h.cost)}, make {cr(h.profit)}; {cr(h.cumulative)} so far. Prices at the far end seen {ago(h.to.updated)}.
          </div>
        </div>
      ))}
    </div>
  )
}

function Loops({ loops, here, credits, cargo }: { loops: TradeLoop[]; here: string; credits: number; cargo: number }) {
  if (!loops.length) return <Empty>Spansh found no loop with these limits. Widen the search, allow older prices or planetary ports, or try a smaller hold.</Empty>
  return (
    <div className="stack">
      {loops.map((lp, i) => (
        <div key={i}>
          <div style={{ marginBottom: 4 }}>
            <strong>
              {i + 1}. {lp.hops.map((h) => h.from.station).join(', ')}
            </strong>{' '}
            <span className="muted">
              {cr(lp.per_loop)} a round trip ({cr(lp.profit_t)} a tonne), {ly(lp.distance_ly)}
              {lp.jumps != null ? `, about ${lp.jumps} jumps` : ''}, prices from {ago(lp.oldest)}
            </span>{' '}
            {!lp.affordable && <Badge tone="warn">needs {cr(lp.capital)}</Badge>}
          </div>
          <table className="grid">
            <thead>
              <tr>
                <th>Buy</th>
                <th>At</th>
                <th>Sell at</th>
                <th className="num">Profit/t</th>
                <th className="num">Load</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {lp.hops.map((h, j) => (
                <tr key={j}>
                  <td>{h.commodity}</td>
                  <td>
                    {h.from.station}
                    <div className="small faint">
                      {h.from.system}, {num(h.from.distance_ls)} Ls
                    </div>
                  </td>
                  <td>
                    {h.to.station}
                    <div className="small faint">
                      {h.to.system}, {ly(h.distance_ly)} away
                    </div>
                  </td>
                  <td className="num" title={`buy ${cr(h.buy)}, sell ${cr(h.sell)}`}>
                    {cr(h.profit_t)}
                  </td>
                  <td className="num" title={`${num(h.supply)} in stock, demand ${num(h.demand)}`}>
                    {h.load < cargo ? <span className="warn">{num(h.load)} t</span> : `${num(h.load)} t`}
                  </td>
                  <td style={{ whiteSpace: 'nowrap' }}>
                    <PlotIt system={h.from.system} here={here} /> <OpenIn system={h.from.system} station={h.from.station} marketId={h.from.market_id} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
      <p className="small faint" style={{ margin: 0 }}>
        A round trip fills the hold at every stop. Credits on hand: {cr(credits)}. Load is less than the hold where the stock or the demand at the other end is smaller.
      </p>
    </div>
  )
}
