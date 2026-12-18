import { useState } from 'react'
import { api } from '../api'
import { ago, ly, num } from '../format'
import type { ColonisationView as View, ColonyDepot, ColonyMarkets, CommanderState } from '../types'
import { Badge, Bar, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, Stat, useFetch } from '../ui'

const WIKI = 'https://elite-dangerous.fandom.com/wiki/System_Colonisation'
const GUIDE = 'https://www.elitedangerous.com/news/system-colonisation-guide'
const DAY = new Intl.DateTimeFormat('en-US', { weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23', timeZone: 'UTC' })

const when = (iso: string | null) => (iso ? `${DAY.format(new Date(iso))} UTC` : '')

function Markets({ d, here }: { d: ColonyDepot; here: string }) {
  const [near, setNear] = useState<'site' | 'you'>('site')
  const [maxLy, setMaxLy] = useState(40)
  const [go, setGo] = useState(0)
  const ref = near === 'site' ? d.system : here
  const url = go ? `/api/colonisation/markets?market_id=${d.market_id}&system=${encodeURIComponent(ref)}&max_ly=${maxLy}` : null
  const m = useFetch<ColonyMarkets>(url, go)
  const r = m.data
  return (
    <div style={{ marginTop: 12 }}>
      <div className="btn-row" style={{ alignItems: 'center', flexWrap: 'wrap' }}>
        <button className="btn primary small" onClick={() => setGo((g) => g + 1)} disabled={m.loading}>
          {m.loading ? 'Asking Spansh' : 'Find markets that stock it'}
        </button>
        <label className="small">
          near{' '}
          <select value={near} onChange={(e) => setNear(e.target.value as 'site' | 'you')}>
            <option value="site">the site ({d.system})</option>
            <option value="you" disabled={!here}>
              you ({here || 'unknown'})
            </option>
          </select>
        </label>
        <label className="small">
          within{' '}
          <select value={maxLy} onChange={(e) => setMaxLy(Number(e.target.value))}>
            {[20, 40, 60, 100].map((n) => (
              <option key={n} value={n}>
                {n} ly
              </option>
            ))}
          </select>
        </label>
      </div>
      <ErrorLine error={m.error} />
      {r && (
        <>
          <p className="small muted" style={{ margin: '8px 0' }}>
            Searched Spansh for the {r.searched.length} largest needs ({r.searched.map((s, i) => (
              <span key={s.name}>
                {i ? ', ' : ''}
                <Ext href={s.spansh_url}>{s.name}</Ext>
              </span>
            ))}) within {r.max_ly} ly of {r.reference}, {r.pad === 'L' ? 'large pads, ' : r.pad === 'M' ? 'medium pads or larger, ' : ''}prices from the last {r.max_age_days} days, then scored each station against all {r.goods} goods still needed ({num(r.left)} t). Stations that cover about the same share are listed by how many of the goods they stock, then nearest first; hover a tonnage for stock and prices.
          </p>
          {r.rows.length === 0 ? (
            <Empty>No station in range stocks any of them. Widen the range or search near you.</Empty>
          ) : (
            <table className="grid">
              <thead>
                <tr>
                  <th>Station</th>
                  <th className="num">Distance</th>
                  <th className="num">Covers</th>
                  <th>Lacks</th>
                  <th className="num">Prices from</th>
                </tr>
              </thead>
              <tbody>
                {r.rows.map((s) => (
                  <tr key={s.market_id}>
                    <td>
                      <b>{s.station}</b>
                      <div className="small muted">
                        {s.system} <PlotIt system={s.system} here={here} /> <OpenIn system={s.system} station={s.station} marketId={s.market_id} />
                      </div>
                    </td>
                    <td className="num">
                      {ly(s.distance_ly)}
                      <div className="small muted">{num(s.distance_ls)} Ls</div>
                    </td>
                    <td className="num" style={{ whiteSpace: 'nowrap' }} title={s.goods.map((g) => `${g.name}: ${num(g.supply)} t at ${num(g.price)} Cr`).join('\n')}>
                      {num(s.tonnes)} t<div className="small muted">{s.count} of {r.goods} goods</div>
                    </td>
                    <td className="small">{s.lacks.length ? s.lacks.join(', ') : <span className="muted">nothing</span>}</td>
                    <td className="num small">{ago(s.updated)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}
    </div>
  )
}

function DepotPanel({ d, here, carrier, onHide }: { d: ColonyDepot; here: string; carrier: View['carrier']; onHide: (hidden: boolean) => void }) {
  const open = d.needs.filter((n) => n.left > 0)
  const done = d.needs.filter((n) => n.left === 0)
  const status = d.failed ? <Badge tone="bad">failed</Badge> : d.complete ? <Badge tone="ok">complete</Badge> : d.here ? <Badge tone="accent">docked here</Badge> : null
  return (
    <Panel
      title={
        <>
          {d.station} {status}
        </>
      }
      actions={
        <span className="muted">
          {d.system}, read {ago(d.updated)} <PlotIt system={d.system} here={here} /> <OpenIn system={d.system} station={d.station} marketId={d.market_id} />{' '}
          <button type="button" className="link-btn plot-it" onClick={() => onHide(!d.hidden)} title={d.hidden ? 'Show this site in the list again' : 'Take this site off the list; hidden sites stay one click away at the bottom'}>
            {d.hidden ? 'unhide' : 'hide'}
          </button>
        </span>
      }
    >
      <div className="stat-row">
        <Stat value={`${Math.floor(d.progress * 100)}%`} label={`Built (${d.kind})`} />
        <Stat value={`${num(d.left)} t`} label={`Left of ${num(d.total)} t`} />
        {d.cargo_capacity > 0 && !d.complete && <Stat value={num(d.trips)} label={`Trips at ${num(d.cargo_capacity)} t`} />}
        <Stat value={`${num(d.mine)} t`} label="Delivered by you" />
      </div>
      <div style={{ marginTop: 10 }}>
        <Bar value={d.progress} max={1} tone={d.complete ? 'ok' : undefined} />
      </div>
      {d.complete && (
        <p className="small" style={{ marginTop: 10 }}>
          {d.opens_at ? `Finished. It opens after the weekly server tick, ${when(d.opens_at)}.` : 'Finished.'}
        </p>
      )}
      {d.in_hold > 0 && !d.complete && (
        <div className="tip" style={{ marginTop: 10 }}>
          {num(d.in_hold)} t in your hold is on this site's list
          {d.here ? ': deliver it from the construction panel.' : '.'}
        </div>
      )}
      {carrier && !d.complete && d.left > 0 && (
        <p className="small muted" style={{ marginTop: 10 }}>
          {d.on_carrier > 0
            ? `Your carrier ${carrier.name || carrier.callsign} held ${num(d.on_carrier)} t of what is left here`
            : `Your carrier ${carrier.name || carrier.callsign} held nothing on this list`}{' '}
          when the companion API last read it, {ago(carrier.at)}. Press Pull in Settings to read it again.
        </p>
      )}
      {open.length > 0 && (
        <table className="grid" style={{ marginTop: 12 }}>
          <thead>
            <tr>
              <th>Commodity</th>
              <th className="num">Left</th>
              <th className="num">In hold</th>
              {carrier && <th className="num">Carrier</th>}
              <th className="num">By you</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {open.map((n) => (
              <tr key={n.symbol}>
                <td>{n.name}</td>
                <td className="num">
                  {num(n.left)}
                  <div className="small muted">of {num(n.required)}</div>
                </td>
                <td className="num">{n.in_hold ? num(n.in_hold) : ''}</td>
                {carrier && <td className="num">{n.on_carrier ? num(n.on_carrier) : ''}</td>}
                <td className="num muted">{n.mine ? num(n.mine) : ''}</td>
                <td className="small" style={{ whiteSpace: 'nowrap' }}>
                  <a href={`#/finders/buy/${encodeURIComponent(n.name)}/${Math.min(n.left, d.cargo_capacity || n.left)}/${encodeURIComponent(d.system)}`}>where to buy</a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {done.length > 0 && (
        <p className="small muted" style={{ marginTop: 8 }}>
          Delivered in full: {done.map((n) => `${n.name} ${num(n.required)} t`).join(', ')}.
        </p>
      )}
      {!d.complete && !d.failed && d.left > 0 && <Markets d={d} here={here} />}
    </Panel>
  )
}

export function Colonisation({ state }: { state: CommanderState }) {
  const [showHidden, setShowHidden] = useState(false)
  const [bump, setBump] = useState(0)
  const v = useFetch<View>(`/api/colonisation?show_hidden=${showHidden}`, state.version + bump)
  const data = v.data
  const hide = async (market_id: number, hidden: boolean) => {
    await api.post('/api/colonisation/hide', { market_id, hidden })
    setBump((n) => n + 1)
  }
  const here = state.location.system
  return (
    <div className="stack">
      <div>
        <h1>Colonisation</h1>
        <p className="sub">
          What each construction site you have docked at still needs, what is in your hold for it, the trips left in this ship, and which markets near the site stock the most of the rest. The game writes a site's list to the journal every 15 seconds while you are docked there, so a site appears
          here once you have docked at it. Rules: <Ext href={GUIDE}>Frontier's guide</Ext>, <Ext href={WIKI}>wiki</Ext>.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {data?.claims.map((c) => (
        <Panel key={c.system} title={`Your claim: ${c.system}`} actions={
            <>
              <PlotIt system={c.system} here={here} /> <OpenIn system={c.system} />
            </>
          }>
          <p className="small">
            Claimed {when(c.claimed)}.{' '}
            {c.beacon ? (
              `Beacon deployed ${when(c.beacon)}.`
            ) : (
              <b>Deploy the beacon from the System Colonisation Suite by {when(c.beacon_by)}, or the claim lapses and the system opens to others.</b>
            )}{' '}
            {c.built
              ? 'The primary port is finished; further facilities have no time limit.'
              : c.port_by
                ? `The primary port must be finished within four weeks of the claim, by about ${when(c.port_by)}, or the claim is revoked and everything delivered is lost. The Colonisation Ship shows the exact time left.`
                : ''}
          </p>
        </Panel>
      ))}
      {data && data.depots.length === 0 && data.hidden === 0 && (
        <Empty>
          No construction site in the journal yet. Dock at a Colonisation Ship or a construction site and its list shows here. <Ext href="https://ravencolonial.com/">Raven Colonial</Ext> lists projects that want haulers (Spansh's station data keeps the construction type on
          finished sites, so the app does not search for open ones). To claim a system yourself, start at a <a href="#/finders/service/colonisation">System Colonisation contact</a>; the <a href="#/activities/colonization">colonisation guide</a> covers ships and the hauling loop.
        </Empty>
      )}
      {data?.depots.map((d) => <DepotPanel key={d.market_id} d={d} here={here} carrier={data.carrier} onHide={(h) => hide(d.market_id, h)} />)}
      {data && (data.hidden > 0 || showHidden) && (
        <p className="small muted">
          <button type="button" className="link-btn" onClick={() => setShowHidden(!showHidden)}>
            {showHidden ? 'Leave the hidden sites out' : `Show ${num(data.hidden)} hidden site${data.hidden === 1 ? '' : 's'}`}
          </button>
        </p>
      )}
      {data && data.depots.length > 0 && <p className="small muted">Sites leave this list 14 days after they finish, or after 90 days without a visit.</p>}
    </div>
  )
}
