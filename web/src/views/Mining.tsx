import { useState } from 'react'
import { ago, cr, ly, num } from '../format'
import type { CommanderState, FinderResult, Hotspots, MiningView } from '../types'
import { Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, useFetch } from '../ui'

const RESERVE_CHOICES: Record<string, string> = {
  '': 'Any reserve level',
  'Pristine,Major': 'Major or Pristine',
  Pristine: 'Pristine only',
}

export function Mining({ state }: { state: CommanderState }) {
  const v = useFetch<MiningView>('/api/mining', state.version)
  const d = v.data
  const [mineral, setMineral] = useState('Platinum')
  const [minCount, setMinCount] = useState('1')
  const [reserves, setReserves] = useState('Pristine,Major')
  const [range, setRange] = useState('60')
  const [system, setSystem] = useState('')
  const [asked, setAsked] = useState<string | null>(null)
  const q = (sys: string) => `mineral=${encodeURIComponent(mineral)}&min_count=${minCount}&reserves=${encodeURIComponent(reserves)}&max_ly=${range}&system=${encodeURIComponent(sys)}`
  const spots = useFetch<Hotspots>(asked ? `/api/mining/hotspots?${asked}` : null, 0)
  const prices = useFetch<FinderResult>(asked ? `/api/mining/prices?mineral=${encodeURIComponent(spots.data?.mineral || mineral)}&max_ly=${range}` : null, 0)

  return (
    <div className="stack">
      <div>
        <h1>Mining</h1>
        <p className="sub">
          The nearest rings with hotspots for a mineral, from the ring scans players share through Spansh, and where it sells best near you. Ships, loadouts and the mining loop are in the{' '}
          <a href="#/activities/mining">mining guide</a>.
        </p>
      </div>
      <ErrorLine error={v.error} />
      {d && d.in_hold.length > 0 && (
        <div className="tip">
          In your hold:{' '}
          {d.in_hold.map((m, i) => (
            <span key={m.name}>
              {i ? ', ' : ''}
              {num(m.count)} t {m.name} (<a href={`#/finders/sell/${encodeURIComponent(m.name)}/${m.count}`}>where to sell</a>)
            </span>
          ))}
          .
        </div>
      )}
      {d && d.scanned.length > 0 && (
        <Panel title={`Rings scanned in ${d.here}`} tight>
          <table className="grid">
            <thead>
              <tr>
                <th>Ring</th>
                <th>Hotspots</th>
                <th>Reserve</th>
                <th className="num">From arrival</th>
              </tr>
            </thead>
            <tbody>
              {d.scanned.map((r) => (
                <tr key={r.ring}>
                  <td>
                    {r.ring}
                    {r.type && <div className="small faint">{r.type}</div>}
                  </td>
                  <td>{r.hotspots.map(([k, n]) => `${n} ${k}`).join(', ')}</td>
                  <td>{r.reserve || '?'}</td>
                  <td className="num">{r.distance_ls != null ? `${num(r.distance_ls)} Ls` : ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      )}
      {d && (
        <Panel title="Find hotspots">
          <div className="stack">
            <div>
              <div className="field">
                <label>Mineral</label>
                <select value={mineral} onChange={(e) => setMineral(e.target.value)}>
                  {d.minerals.map((m) => (
                    <option key={m} value={m}>
                      {m}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Hotspots of it in the ring</label>
                <select value={minCount} onChange={(e) => setMinCount(e.target.value)}>
                  <option value="1">1 or more</option>
                  <option value="2">2 or more (a chance of an overlap)</option>
                  <option value="3">3 or more</option>
                </select>
              </div>
              <div className="field">
                <label>Reserves</label>
                <select value={reserves} onChange={(e) => setReserves(e.target.value)}>
                  {Object.entries(RESERVE_CHOICES).map(([k, label]) => (
                    <option key={k} value={k}>
                      {label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Within</label>
                <select value={range} onChange={(e) => setRange(e.target.value)}>
                  {['20', '40', '60', '100', '150'].map((r) => (
                    <option key={r} value={r}>
                      {r} ly
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Near</label>
                <input value={system} onChange={(e) => setSystem(e.target.value)} placeholder={d.here || 'System name'} />
              </div>
            </div>
            <div className="btn-row">
              <button className="btn primary" onClick={() => setAsked(q(system.trim()))} disabled={spots.loading}>
                {spots.loading ? 'Asking Spansh' : 'Find rings'}
              </button>
              <span className="small faint">Reserves set the yield: Pristine 100%, Major 85%, Common 70%, Low 50%, Depleted 25%. Inside a hotspot about a quarter of prospected rocks hold its mineral, against about a tenth outside.</span>
            </div>
          </div>
        </Panel>
      )}
      {asked && <ErrorLine error={spots.error} />}
      {spots.data && <Rings h={spots.data} here={d?.here || ''} />}
      {asked && spots.data && (
        <Panel
          title={`Where ${spots.data.mineral} sells near you`}
          tight
          actions={prices.data?.spansh_url ? <Ext href={prices.data.spansh_url}>Open in Spansh</Ext> : undefined}
        >
          <ErrorLine error={prices.error} />
          {prices.loading && <p className="muted small" style={{ margin: '8px 12px' }}>Asking Spansh.</p>}
          {prices.data && prices.data.rows.length === 0 && <Empty>No market within {range} ly pays for a hold of it with prices from the last two days.</Empty>}
          {prices.data && prices.data.rows.length > 0 && (
            <table className="grid">
              <thead>
                <tr>
                  <th>Station</th>
                  <th className="num">Pays</th>
                  <th className="num">Demand</th>
                  <th className="num">Seen</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {prices.data.rows.map((s) => (
                  <tr key={`${s.system}/${s.station}`}>
                    <td>
                      {s.station}
                      <div className="small faint">
                        {s.system}, {ly(s.distance_ly)}, {num(s.distance_ls)} Ls
                      </div>
                    </td>
                    <td className="num">{cr(s.price)}</td>
                    <td className="num">{num(s.quantity || 0)}</td>
                    <td className="num">{ago(s.updated)}</td>
                    <td style={{ whiteSpace: 'nowrap' }}>
                      <PlotIt system={s.system} here={d?.here} /> <OpenIn system={s.system} station={s.station} marketId={s.market_id} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          <p className="small faint" style={{ margin: '8px 12px' }}>
            Sell no more than about a quarter of a station's demand at once: the price drops as you sell. More choices in <a href={`#/finders/sell/${encodeURIComponent(spots.data.mineral)}`}>Find a station</a>.
          </p>
        </Panel>
      )}
    </div>
  )
}

function Rings({ h, here }: { h: Hotspots; here: string }) {
  return (
    <Panel
      title={`${h.mineral} hotspots within ${ly(h.max_ly, 0)} of ${h.reference}`}
      tight
      actions={h.spansh_url ? <Ext href={h.spansh_url}>Open in Spansh</Ext> : undefined}
    >
      {h.rows.length === 0 ? (
        <Empty>No ring in range has {h.min_count > 1 ? `${h.min_count} or more ${h.mineral} hotspots` : `a ${h.mineral} hotspot`} with these reserves. Widen the range or allow other reserve levels.</Empty>
      ) : (
        <table className="grid">
          <thead>
            <tr>
              <th>Ring</th>
              <th className="num">Hotspots</th>
              <th className="num">Distance</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {h.rows.map((r) => (
              <tr key={`${r.body}/${r.ring}`}>
                <td>
                  {r.body} {r.ring}
                  <div className="small faint">
                    {r.type}, {r.reserve ? `${r.reserve} reserves` : 'reserves unknown'}, {num(r.distance_ls)} Ls from arrival{r.updated ? `, scanned ${ago(r.updated)}` : ''}
                  </div>
                  {r.others.length > 0 && <div className="small faint">Also {r.others.map(([k, n]) => `${n} ${k}`).join(', ')}</div>}
                </td>
                <td className="num">{r.count}</td>
                <td className="num">{ly(r.distance_ly)}</td>
                <td style={{ whiteSpace: 'nowrap' }}>
                  <PlotIt system={r.system} here={here} /> <OpenIn system={r.system} />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="small faint" style={{ margin: '8px 12px' }}>
        Two hotspots of one mineral in a ring often overlap, but not always: probe the ring with the detailed surface scanner and drop where the markers touch.
      </p>
    </Panel>
  )
}
