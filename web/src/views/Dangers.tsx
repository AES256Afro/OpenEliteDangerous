import { num } from '../format'
import type { Hazards } from '../types'
import { Badge, ErrorLine, Ext, Panel, useFetch } from '../ui'

const TONE: Record<string, 'ok' | 'warn' | 'bad'> = { info: 'ok', warn: 'warn', danger: 'bad' }

export function Dangers({ system, version }: { system: string; version: number }) {
  const h = useFetch<Hazards>(`/api/hazards${system ? `?system=${encodeURIComponent(system)}` : ''}`, version)
  const d = h.data
  const rec = d?.record
  const quiet = d && d.bodies.length === 0 && d.stars.length === 0 && (!rec || rec.level === 'typical')
  return (
    <Panel title="Dangers here" actions={<a href="#/tips">How landings are graded</a>}>
      <ErrorLine error={h.error} />
      {!d && !h.error && <p className="muted small">Asking Spansh and EDSM.</p>}
      {d && d.errors.length > 0 && (
        <p className="tip warn small">{d.errors.join(' and ')} did not answer, so this list may be missing dangers. Read each planet&apos;s gravity on the system map before you land.</p>
      )}
      {quiet && d.errors.length === 0 && (
        <p className="small">
          {d.charted
            ? `Nothing stands out. ${d.landable ? `The ${d.landable} landable ${d.landable === 1 ? 'body' : 'bodies'} on record ${d.landable === 1 ? 'is' : 'are'} under 1 g.` : 'No landable bodies on record.'}`
            : 'Nobody has reported the bodies here. Scan before you land; the app grades each one as you do.'}
        </p>
      )}
      {d && d.bodies.length > 0 && (
        <>
          <table className="grid">
            <tbody>
              {d.bodies.slice(0, 8).map((b) => (
                <tr key={b.body}>
                  <td className="nowrap">
                    <Badge tone={TONE[b.severity]}>{b.label}</Badge>
                  </td>
                  <td>
                    <b>{b.body}</b>
                    <div className="muted small">
                      {b.meaning}
                      {!b.walk && ' Too heavy to leave the ship on foot.'}
                    </div>
                  </td>
                  <td className="num nowrap">{b.g.toFixed(1)} g</td>
                  <td className="num small muted nowrap">{num(b.distance_ls)} ls</td>
                </tr>
              ))}
            </tbody>
          </table>
          {d.bodies.length > 8 && <p className="small muted">{d.bodies.length - 8} more of 1 g or more, all lighter than these.</p>}
          {d.ship.length > 0 && <p className="tip warn small">Graded one step worse for the ship you are in: {d.ship.join('; ')}.</p>}
          <details className="fold">
            <summary>Before you land on one</summary>
            <ul className="small" style={{ paddingLeft: 18 }}>
              <li>{d.bodies[0].advice}</li>
              {d.checklist.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </details>
        </>
      )}
      {d &&
        d.stars.map((s) => (
          <p key={s.star} className="small">
            <Badge tone="warn">close star</Badge> <b>{s.star}</b> ({s.kind}) is {s.distance_ls} ls from where you arrive. Throttle down and find it before you scoop or turn.
          </p>
        ))}
      {rec && (
        <div className="small" style={{ marginTop: 8 }}>
          <Badge tone={rec.level === 'high' ? 'bad' : rec.level === 'elevated' ? 'warn' : 'ok'}>{rec.level === 'typical' ? 'usual losses' : 'many losses'}</Badge> {num(rec.deaths)} ships lost for {num(rec.arrivals)} arrivals,{' '}
          {rec.per_100} per 100; about {rec.typical_per_100} is usual in busy systems. Last week: {num(rec.deaths_week)} lost, {num(rec.arrivals_week)} arrived.{' '}
          <span className="faint">
            Reported to <Ext href="https://www.edsm.net/">EDSM</Ext>, which does not record why.
          </span>
          {rec.level !== 'typical' && (
            <ul style={{ paddingLeft: 18, margin: '4px 0 0' }}>
              {d.clues.length === 0 && <li>Nothing the app knows about the system explains it.</li>}
              {d.clues.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          )}
        </div>
      )}
    </Panel>
  )
}
