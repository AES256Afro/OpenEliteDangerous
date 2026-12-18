import { cr, num, untilText } from '../format'
import type { CommanderState } from '../types'
import { Badge, Empty, OpenIn, Panel, PlotIt } from '../ui'

export function Missions({ state }: { state: CommanderState }) {
  const missions = Object.values(state.missions).sort((a, b) => Date.parse(a.expiry || '') - Date.parse(b.expiry || ''))
  const total = missions.reduce((a, m) => a + (m.reward || 0), 0)
  return (
    <div className="stack">
      <div>
        <h1>Missions</h1>
        <p className="sub">
          {missions.length} active{total ? `, ${cr(total)} on completion` : ''}. Missions expire in real time, whether you are logged in or not.
        </p>
      </div>
      <Panel tight>
        {missions.length === 0 ? (
          <Empty>No active missions. The board at any station lists what is on offer; the Tonight page says which kinds pay for you right now.</Empty>
        ) : (
          <table className="grid">
            <thead>
              <tr>
                <th>Mission</th>
                <th>For</th>
                <th>Where</th>
                <th>Expires</th>
                <th className="num">Reward</th>
              </tr>
            </thead>
            <tbody>
              {missions.map((m) => {
                const left = untilText(m.expiry)
                const soon = m.expiry && Date.parse(m.expiry) - Date.now() < 6 * 3600 * 1000
                return (
                  <tr key={m.mission_id}>
                    <td>
                      {m.name_localised || m.name}
                      <div className="muted small">
                        {m.commodity_localised && `${num(m.count)} ${m.commodity_localised}`}
                        {m.kill_count ? `${num(m.kill_count)} kills` : ''}
                        {m.passenger_count ? `${num(m.passenger_count)} passengers${m.passenger_vips ? ', VIP' : ''}${m.passenger_wanted ? ', wanted' : ''}` : ''}
                        {m.wing && <span> <Badge>wing</Badge></span>}
                      </div>
                    </td>
                    <td className="small">
                      {m.faction}
                      {m.influence && <div className="muted">influence {m.influence} · reputation {m.reputation}</div>}
                    </td>
                    <td className="small">
                      {m.destination_system} {m.destination_system && (
                        <>
                          <PlotIt system={m.destination_system} here={state.location.system} /> <OpenIn system={m.destination_system} station={m.destination_station || undefined} />
                        </>
                      )}
                      {m.destination_station && <div className="muted">{m.destination_station}</div>}
                      {m.destination_settlement && <div className="muted">{m.destination_settlement}</div>}
                    </td>
                    <td className={`small ${soon ? 'warn' : ''}`}>{left}</td>
                    <td className="num">{cr(m.reward)}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}
      </Panel>
    </div>
  )
}
