import { useState } from 'react'
import { api } from '../api'
import { ago, num } from '../format'
import type { CommanderState, EddnStatus, JournalStatus, SettingsResponse } from '../types'
import { Badge, KV, Panel, useFetch } from '../ui'

export function Sync({ state, settings, nav }: { state: CommanderState; settings: SettingsResponse | null; nav: (to: string) => void }) {
  const j = useFetch<JournalStatus>('/api/journal', state.version)
  const e = useFetch<EddnStatus>('/api/eddn', state.version)
  const [busy, setBusy] = useState(false)
  const s = settings?.settings
  const present = settings?.secrets_present || {}

  const rescan = async () => {
    setBusy(true)
    try {
      await api.rescan()
      await j.reload()
    } finally {
      setBusy(false)
    }
  }

  const services: { key: string; name: string; on: boolean; ready: boolean; what: string; why: string }[] = [
    {
      key: 'eddn',
      name: 'EDDN',
      on: !!s?.eddn.enabled,
      ready: true,
      what: 'Market, outfitting, shipyard and scan data from your journal go to the shared network that Inara, EDSM, Spansh and every other tool read.',
      why: 'Nothing personal is sent: no commander name, no credits, no location history beyond the station you just docked at. Everyone else gets fresher prices because you docked.',
    },
    {
      key: 'inara',
      name: 'Inara',
      on: !!s?.inara.enabled,
      ready: !!present.inara_api_key && !!s?.inara.commander_name,
      what: 'Your ships, materials, ranks, engineers, missions and location go to your own Inara profile.',
      why: 'Inara then shows your fleet and materials on any device, and its wishlist and nearest-station tools work against your real inventory.',
    },
    {
      key: 'edsm',
      name: 'EDSM',
      on: !!s?.edsm.enabled,
      ready: !!present.edsm_api_key && !!s?.edsm.commander_name,
      what: 'Jumps, scans and your position go to your EDSM flight log.',
      why: 'EDSM keeps your full travel history even when the game deletes old journals, and feeds the map here with systems you have been to.',
    },
    {
      key: 'capi',
      name: 'Frontier Companion API',
      on: !!s?.capi.enabled,
      ready: !!present.capi_refresh_token,
      what: "Frontier's own read-only account API: the current station market, outfitting and shipyard, your fleet carrier, and journals from the last 25 days even from another PC.",
      why: 'Fills in anything the journal missed and lets the app pull commodity prices without you opening the market screen.',
    },
  ]

  return (
    <div className="stack">
      <div>
        <h1>Data and sync</h1>
        <p className="sub">Everything the app knows comes from the game's journal files on this PC. Sharing is optional and each service is explained before it is switched on.</p>
      </div>
      <Panel
        title="Journal"
        actions={
          <button className="btn small" onClick={rescan} disabled={busy}>
            {busy ? 'Reading' : 'Read again'}
          </button>
        }
      >
        {j.data && (
          <KV
            rows={[
              ['Folder', <span key="d" className="mono small">{j.data.dir || 'not found'}</span>],
              ['Files', `${num(j.data.files)} journal file${j.data.files === 1 ? '' : 's'}`],
              ['Newest', j.data.newest ? <span key="n" className="mono small">{j.data.newest}</span> : ''],
              ['Replay', j.data.replay_done ? `done, ${num(j.data.replayed_files)} files read` : 'in progress'],
              ['Game', j.data.game_running ? <Badge key="g" tone="ok">running</Badge> : <Badge key="g">not running</Badge>],
              ['Last event', j.data.last_event_time ? `${j.data.last_event_name} ${ago(j.data.last_event_time)}` : 'none yet'],
              ['Commander', state.commander],
              ...(j.data.replay_error ? [['Error', <span key="e" className="bad">{j.data.replay_error}</span>] as [string, React.ReactNode]] : []),
            ]}
          />
        )}
        {j.data && j.data.files <= 1 && (
          <p className="tip" style={{ marginTop: 12 }}>
            Only {j.data.files === 1 ? 'one journal file is' : 'no journal files are'} on this PC, so visited systems and past activity before today are unknown here. If you played on another computer, copy its <code>Journal.*.log</code> files into the folder above and press Read again; EDSM can also fill the travel history once connected.
          </p>
        )}
      </Panel>

      <Panel
        title="What left this PC for EDDN"
        actions={
          e.data ? (
            e.data.enabled ? (
              <Badge tone="ok">{e.data.pending ? `${num(e.data.pending)} waiting` : 'up to date'}</Badge>
            ) : (
              <Badge>off</Badge>
            )
          ) : null
        }
      >
        <p className="muted small">
          Each line is one message, built from the journal the moment the game wrote it, with every commander-specific field removed. Station prices are sent once per visit and never kept; the
          rest waits in <code>eddn_pending.json</code> if the network is down. Messages carry the software name <code>{e.data?.software.name}</code> {e.data?.software.version} so the EDDN
          operators can reach this app if a message is ever malformed.{' '}
          <a href="https://github.com/EDCD/EDDN/blob/live/docs/Developers.md" target="_blank" rel="noreferrer">
            The rules this follows
          </a>
          .
        </p>
        {e.data && (
          <KV
            rows={[
              ['Sent this session', num(e.data.sent)],
              ['Last sent', e.data.last_sent_at ? ago(new Date(e.data.last_sent_at * 1000).toISOString()) : 'nothing yet'],
              ['Rejected by EDDN', e.data.rejected ? <span key="r" className="bad">{num(e.data.rejected)}</span> : '0'],
              ['Waiting to retry', e.data.retrying ? num(e.data.retrying) : '0'],
              ...(e.data.last_error ? [['Last problem', <span key="e" className="warn small">{e.data.last_error}</span>] as [string, React.ReactNode]] : []),
            ]}
          />
        )}
        {e.data && e.data.history.length > 0 && (
          <table className="table small" style={{ marginTop: 12 }}>
            <thead>
              <tr>
                <th>When</th>
                <th>What</th>
                <th>Schema</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {e.data.history.map((h, i) => (
                <tr key={i}>
                  <td className="muted">{ago(new Date(h.at * 1000).toISOString())}</td>
                  <td>{h.label}</td>
                  <td className="mono muted">{h.schema}</td>
                  <td>{h.ok ? <Badge tone="ok">sent</Badge> : <Badge tone="warn">{h.error || 'failed'}</Badge>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {e.data && e.data.history.length === 0 && e.data.enabled && (
          <p className="muted small" style={{ marginTop: 10 }}>
            Nothing sent yet this session. Dock somewhere and open the commodities market, or scan a body, and the message will appear here.
          </p>
        )}
        {e.data && e.data.dropped.length > 0 && (
          <details style={{ marginTop: 10 }}>
            <summary className="small muted">{e.data.dropped.length} message{e.data.dropped.length === 1 ? '' : 's'} held back on purpose</summary>
            <ul className="small muted">
              {e.data.dropped.map((d, i) => (
                <li key={i}>{d}</li>
              ))}
            </ul>
          </details>
        )}
      </Panel>

      <div className="cols even">
        {services.map((sv) => (
          <Panel
            key={sv.key}
            title={sv.name}
            actions={
              <>
                {sv.on ? sv.ready ? <Badge tone="ok">on</Badge> : <Badge tone="warn">on, not configured</Badge> : <Badge>off</Badge>}
                <a href="#/settings" onClick={() => nav(`settings/${sv.key}`)}>
                  settings
                </a>
              </>
            }
          >
            <p>{sv.what}</p>
            <p className="muted small">{sv.why}</p>
          </Panel>
        ))}
      </div>
    </div>
  )
}
