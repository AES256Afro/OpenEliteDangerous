import { useState } from 'react'
import { api } from '../api'
import { ago, num } from '../format'
import type { CommanderState, JournalStatus, SettingsResponse } from '../types'
import { Badge, KV, Panel, useFetch } from '../ui'

export function Sync({ state, settings, nav }: { state: CommanderState; settings: SettingsResponse | null; nav: (to: string) => void }) {
  const j = useFetch<JournalStatus>('/api/journal', state.version)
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
