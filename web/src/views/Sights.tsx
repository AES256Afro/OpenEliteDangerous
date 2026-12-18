import { useState } from 'react'
import { ago, ly, num } from '../format'
import type { CommanderState, SightsView } from '../types'
import { Badge, Empty, ErrorLine, Ext, OpenIn, Panel, PlotIt, useFetch } from '../ui'

export function Sights({ state }: { state: CommanderState }) {
  const [category, setCategory] = useState('')
  const [rating, setRating] = useState('0')
  const [range, setRange] = useState('0')
  const pos = (state.location.star_pos || []).join(',')
  const v = useFetch<SightsView>(`/api/sights?category=${encodeURIComponent(category)}&min_rating=${rating}&max_ly=${range}&at=${encodeURIComponent(pos)}`, 0)
  const d = v.data
  return (
    <div className="stack">
      <div>
        <h1>Sights near you</h1>
        <p className="sub">
          Places other commanders found worth the trip, nearest first: from the <Ext href="https://edastro.com/gec/">Galactic Exploration Catalog</Ext> on EDAstro, where explorers write them up and rate them. Each name opens
          the full write-up with pictures.
        </p>
      </div>
      <ErrorLine error={v.error} />
      <Panel
        title={d ? `${d.rows.length} of ${num(d.total)} sights` : 'Sights'}
        tight
        actions={
          <div className="btn-row">
            <select value={category} onChange={(e) => setCategory(e.target.value)} aria-label="Category">
              <option value="">Every kind</option>
              {(d?.categories || []).map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
            <select value={rating} onChange={(e) => setRating(e.target.value)} aria-label="Rating">
              <option value="0">Any rating</option>
              <option value="4">Rated 4 and up</option>
              <option value="5">Rated 5 and up</option>
              <option value="6">Rated 6 and up</option>
            </select>
            <select value={range} onChange={(e) => setRange(e.target.value)} aria-label="Range">
              <option value="0">Any distance</option>
              <option value="500">Within 500 ly</option>
              <option value="1000">Within 1,000 ly</option>
              <option value="5000">Within 5,000 ly</option>
            </select>
          </div>
        }
      >
        {v.loading && !d && <p className="muted small" style={{ margin: '8px 12px' }}>Fetching the catalog from EDAstro (once a day).</p>}
        {d && !d.has_position && <Empty>The journal has not given your position yet. Jump once, or start the game, and the list sorts by distance.</Empty>}
        {d && d.has_position && d.rows.length === 0 && <Empty>No sight matches these choices.</Empty>}
        {d && d.rows.length > 0 && (
          <table className="grid">
            <thead>
              <tr>
                <th>Sight</th>
                <th className="num">Distance</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {d.rows.map((s) => (
                <tr key={s.id}>
                  <td>
                    <Ext href={s.url}>{s.name}</Ext> {s.rare && <Badge tone="accent">rare</Badge>} {s.permit && <Badge tone="warn">permit: {s.permit}</Badge>}
                    <div className="small muted">
                      {[s.type, s.type2].filter(Boolean).join(', ')} · {s.system} · {s.region}
                      {s.rating != null ? ` · rated ${s.rating.toFixed(1)} by ${num(s.votes)} vote${s.votes === 1 ? '' : 's'}` : ''}
                    </div>
                    {s.summary && <div className="small">{s.summary}</div>}
                  </td>
                  <td className="num">{s.distance_ly != null ? ly(s.distance_ly, 0) : ''}</td>
                  <td style={{ whiteSpace: 'nowrap' }}>
                    <PlotIt system={s.system} here={d.here} /> <OpenIn system={s.system} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {d && (
          <p className="small faint" style={{ margin: '8px 12px' }}>
            Text from the {d.attribution}, fetched {ago(new Date(d.fetched_at * 1000).toISOString())}. To add a place you found, use <Ext href="https://edastro.com/gec/">the catalog's own form</Ext>.
          </p>
        )}
      </Panel>
    </div>
  )
}
