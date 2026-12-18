import { useEffect, useState } from 'react'
import { api, useCommanderState } from './api'
import { ago, cr } from './format'
import type { Alert, AppInfo, CommanderState, JournalStatus, SettingsResponse } from './types'
import { Ext, useFetch, useRoute } from './ui'
import { Tonight } from './views/Tonight'
import { Ask } from './views/Ask'
import { Commander } from './views/Commander'
import { Ships } from './views/Ships'
import { Materials } from './views/Materials'
import { Engineers } from './views/Engineers'
import { Missions } from './views/Missions'
import { Sync } from './views/Sync'
import { SettingsView } from './views/Settings'
import { Activities } from './views/Activities'
import { Loadouts } from './views/Loadouts'
import { Tips } from './views/Tips'
import { Planned } from './views/Planned'
import { SystemView } from './views/System'
import { Alerts } from './views/Alerts'
import { Goals } from './views/Goals'
import { Engineering } from './views/Engineering'
import { MapView } from './views/Map'
import { Finders } from './views/Finders'
import { Route } from './views/Route'
import { Colonisation } from './views/Colonisation'
import { Trade } from './views/Trade'
import { Mining } from './views/Mining'
import { Sights } from './views/Sights'
import { Exobiology } from './views/Exobiology'
import { Path } from './views/Path'
import { Exploration } from './views/Exploration'

const NAV: { group: string; items: { key: string; label: string }[] }[] = [
  {
    group: 'Commander',
    items: [
      { key: 'tonight', label: 'Tonight' },
      { key: 'ask', label: 'Ask' },
      { key: 'commander', label: 'Commander' },
      { key: 'ships', label: 'Ships' },
      { key: 'materials', label: 'Materials' },
      { key: 'engineers', label: 'Engineers' },
      { key: 'engineering', label: 'Engineering' },
      { key: 'missions', label: 'Missions' },
    ],
  },
  {
    group: 'Galaxy',
    items: [
      { key: 'system', label: 'This system' },
      { key: 'map', label: 'Map' },
      { key: 'route', label: 'Route' },
      { key: 'finders', label: 'Find a station' },
      { key: 'trade', label: 'Trade' },
      { key: 'mining', label: 'Mining' },
      { key: 'activities', label: 'Activities' },
      { key: 'goals', label: 'Community goals' },
      { key: 'exploration', label: 'Exploration' },
      { key: 'sights', label: 'Sights' },
      { key: 'exobiology', label: 'Exobiology' },
      { key: 'colonisation', label: 'Colonisation' },
      { key: 'loadouts', label: 'Loadouts' },
      { key: 'tips', label: 'Tips and dangers' },
    ],
  },
  {
    group: 'App',
    items: [
      { key: 'alerts', label: 'Alerts' },
      { key: 'sync', label: 'Data and sync' },
      { key: 'settings', label: 'Settings' },
    ],
  },
]

function applyLook(s: SettingsResponse | null) {
  if (!s) return
  document.body.dataset.look = s.settings.look
  const scale = s.settings.text_size > 3 ? s.settings.text_size / 100 : s.settings.text_size
  document.documentElement.style.setProperty('--text-scale', String(scale || 1))
}

export default function App() {
  const { state, error, connected, lastEvent, subscribe } = useCommanderState()
  const [route, nav] = useRoute()
  const [settings, setSettings] = useState<SettingsResponse | null>(null)
  const journal = useFetch<JournalStatus>('/api/journal', state?.version ?? 0)
  const app = useFetch<AppInfo>('/api/app')
  const [quitting, setQuitting] = useState(false)
  const [toast, setToast] = useState<{ t: string; d: string } | null>(null)
  const [alerts, setAlerts] = useState<(Alert & { id: number })[]>([])

  useEffect(() => {
    let n = 0
    return subscribe((msg) => {
      if (msg.type !== 'alert' || !msg.alert) return
      const id = ++n
      const a = { ...msg.alert, id }
      setAlerts((list) => [...list.slice(-3), a])
      window.setTimeout(() => setAlerts((list) => list.filter((x) => x.id !== id)), a.severity === 'danger' ? 12000 : 8000)
    })
  }, [subscribe])

  const reloadSettings = async () => {
    const s = await api.settings()
    setSettings(s)
    applyLook(s)
  }
  useEffect(() => {
    void reloadSettings()
  }, [])

  useEffect(() => {
    if (!lastEvent) return
    const name = String(lastEvent.event)
    const d = describeEvent(lastEvent)
    setToast({ t: name, d })
    const id = window.setTimeout(() => setToast(null), 4500)
    return () => window.clearTimeout(id)
  }, [lastEvent])

  const view = route[0]
  const ship = state?.current_ship_id != null ? state.ships[String(state.current_ship_id)] : undefined
  const status = !connected
    ? { tone: 'bad', text: 'App server unreachable' }
    : journal.data?.replay_done === false
      ? { tone: 'info', text: 'Reading journals' }
      : journal.data?.game_running
        ? { tone: 'ok', text: 'Live' }
        : { tone: 'off', text: 'Game not running' }

  return (
    <div className="shell">
      <header className="top">
        <div className="brand">
          OpenEliteDangerous<span>{app.data ? `v${app.data.version}` : ''}</span>
          {app.data?.update?.newer && (
            <a className="update-link" href={app.data.update.url} target="_blank" rel="noreferrer noopener" title="Opens the release page; the app downloads nothing">
              v{app.data.update.latest} is out
            </a>
          )}
        </div>
        {state && state.commander && (
          <div className="crumbs">
            <div>
              CMDR <b>{state.commander}</b>
            </div>
            <div>
              <b>{state.location.system || 'Unknown system'}</b>
              {state.location.station ? ` · ${state.location.station}` : state.location.body ? ` · ${state.location.body}` : ''}
              {whereWord(state)}
            </div>
            {ship && (
              <div>
                <b>{ship.name || ship.display_name}</b>
                {ship.name ? ` · ${ship.display_name}` : ''}
              </div>
            )}
            <div>
              <span className="num">{cr(state.credits)}</span>
              {ship && ship.rebuy > 0 && <span className="muted"> · rebuy {cr(ship.rebuy)}</span>}
            </div>
          </div>
        )}
        <div className="status">
          <span className={`dot ${status.tone}`} /> {status.text}
          {journal.data?.last_event_time && <span className="faint">· {ago(journal.data.last_event_time)}</span>}
        </div>
      </header>

      <nav className="side">
        {NAV.map((g) => (
          <div key={g.group}>
            <div className="group">{g.group}</div>
            {g.items.map((it) => (
              <a key={it.key} href={`#/${it.key}`} className={view === it.key ? 'active' : ''}>
                {it.label}
                {it.key === 'missions' && state && Object.keys(state.missions).length > 0 && <small>{Object.keys(state.missions).length}</small>}
                {it.key === 'ships' && state && <small>{Object.keys(state.ships).length}</small>}
              </a>
            ))}
          </div>
        ))}
        <div className="foot">
          {journal.data?.found ? (
            <>
              Journal: {journal.data.files} file{journal.data.files === 1 ? '' : 's'}
              <br />
              {journal.data.dir}
            </>
          ) : (
            <>Journal folder not found. Set it in Settings.</>
          )}
        </div>
      </nav>

      <main className="content">
        <div className="wrap">
          {error && !quitting && <p className="tip bad">The app server did not answer: {error}</p>}
          {app.data?.shell.mode === 'browser' && (
            <div className="tip warn shell-bar">
              <div>
                <b>{quitting ? 'The app has stopped. You can close this tab.' : 'Running in your browser.'}</b> {!quitting && app.data.shell.reason}{' '}
                {!quitting && app.data.shell.reason.includes('WebView2') && (
                  <>
                    Install the Evergreen runtime from <Ext href="https://developer.microsoft.com/microsoft-edge/webview2/">Microsoft&apos;s WebView2 page</Ext> and start the app again to get its own window.
                  </>
                )}{' '}
                {!quitting && 'Closing this tab leaves the app running; use Quit to stop it.'}
              </div>
              {!quitting && (
                <button
                  className="btn"
                  onClick={() => {
                    setQuitting(true)
                    void api.post('/api/app/quit', {})
                  }}
                >
                  Quit the app
                </button>
              )}
            </div>
          )}
          {settings && !settings.settings.first_run_done && state?.commander && <FirstRun nav={nav} onDone={reloadSettings} />}
          {!state ? (
            <p className="muted">Loading commander state.</p>
          ) : !state.commander ? (
            <NoCommander journal={journal.data} />
          ) : (
            <View view={view} route={route} state={state} nav={nav} settings={settings} reloadSettings={reloadSettings} />
          )}
        </div>
      </main>

      <div className="toasts">
        {alerts.map((a) => (
          <div key={a.id} className={`toast ${a.severity}`}>
            <div className="t">{a.title}</div>
            {a.detail && <div className="d">{a.detail}</div>}
          </div>
        ))}
        {toast && (
          <div className="toast event">
            <div className="t">{toast.t}</div>
            {toast.d && <div className="d">{toast.d}</div>}
          </div>
        )}
      </div>
    </div>
  )
}

function View({ view, route, state, nav, settings, reloadSettings }: { view: string; route: string[]; state: CommanderState; nav: (to: string) => void; settings: SettingsResponse | null; reloadSettings: () => Promise<void> }) {
  switch (view) {
    case 'tonight':
      return <Tonight state={state} nav={nav} />
    case 'ask':
      return <Ask settings={settings} reloadSettings={reloadSettings} />
    case 'commander':
      return <Commander state={state} />
    case 'ships':
      return <Ships state={state} route={route} nav={nav} />
    case 'materials':
      return <Materials state={state} route={route} nav={nav} />
    case 'engineers':
      return <Engineers state={state} route={route} nav={nav} />
    case 'engineering':
      return <Engineering state={state} route={route} nav={nav} />
    case 'activities':
      return <Activities state={state} route={route} nav={nav} />
    case 'loadouts':
      return <Loadouts state={state} route={route} nav={nav} />
    case 'tips':
      return <Tips state={state} />
    case 'missions':
      return <Missions state={state} />
    case 'system':
      return <SystemView state={state} route={route} nav={nav} />
    case 'map':
      return <MapView state={state} route={route} nav={nav} />
    case 'exploration':
      return <Exploration state={state} nav={nav} />
    case 'exobiology':
      return <Exobiology state={state} nav={nav} />
    case 'colonisation':
      return <Colonisation state={state} />
    case 'trade':
      return <Trade state={state} />
    case 'mining':
      return <Mining state={state} />
    case 'sights':
      return <Sights state={state} />
    case 'route':
      return <Route state={state} route={route} nav={nav} />
    case 'finders':
      return <Finders state={state} route={route} nav={nav} />
    case 'path':
      return <Path state={state} route={route} nav={nav} />
    case 'sync':
      return <Sync state={state} settings={settings} nav={nav} />
    case 'goals':
      return <Goals state={state} />
    case 'alerts':
      return <Alerts state={state} settings={settings} reloadSettings={reloadSettings} />
    case 'settings':
      return <SettingsView settings={settings} reload={reloadSettings} />
    default:
      return <Planned view={view} state={state} />
  }
}

function NoCommander({ journal }: { journal: JournalStatus | null }) {
  return (
    <div className="stack" style={{ maxWidth: 720 }}>
      <h1>Waiting for a commander</h1>
      {journal && !journal.found ? (
        <p className="tip warn">
          No journal folder was found. The game writes it to <code>%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous</code>. Set the folder in <a href="#/settings">Settings</a> if yours is elsewhere.
        </p>
      ) : journal && journal.files === 0 ? (
        <p className="tip">
          The journal folder is empty. Start Elite Dangerous and log in once; the app reads the first journal it sees.
        </p>
      ) : (
        <p className="tip">Reading journal files. Log in to the game if you have not yet; the state fills in as soon as the LoadGame event lands.</p>
      )}
    </div>
  )
}

function whereWord(s: CommanderState): string {
  const l = s.location
  if (l.on_foot) return ' · on foot'
  if (l.in_srv) return ' · in SRV'
  if (l.docked) return ' · docked'
  if (l.landed) return ' · landed'
  if (l.in_supercruise) return ' · supercruise'
  return ''
}

function describeEvent(e: Record<string, unknown> & { event: string }): string {
  const g = (k: string) => (e[`${k}_Localised`] as string) || (e[k] as string) || ''
  switch (e.event) {
    case 'FSDJump':
      return `Arrived in ${g('StarSystem')}`
    case 'Docked':
      return `Docked at ${g('StationName')}`
    case 'Undocked':
      return `Left ${g('StationName')}`
    case 'MaterialCollected':
      return `${e.Count} ${g('Name')}`
    case 'Scan':
      return g('BodyName')
    case 'MissionAccepted':
    case 'MissionCompleted':
      return g('Name')
    case 'Bounty':
      return `${e.TotalReward ?? ''} Cr on ${g('Target')}`
    case 'EngineerCraft':
      return `${g('Engineer')}: ${g('BlueprintName')} grade ${e.Level}`
    default:
      return ''
  }
}


function FirstRun({ nav, onDone }: { nav: (to: string) => void; onDone: () => void }) {
  const [busy, setBusy] = useState(false)
  const dismiss = async () => {
    setBusy(true)
    try {
      await api.saveSettings({ first_run_done: true })
      onDone()
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="tip" style={{ display: 'flex', gap: 16, alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap' }}>
      <div>
        <b>Sharing with EDDN is on.</b> As you play, station prices, outfitting, shipyards and scan results from your journal go to the Elite Dangerous Data Network, the public feed that
        Inara, EDSM, Spansh and every other tool read. Nothing about you is in it: no commander name, credits, ranks or position history.{' '}
        <a
          href="#/sync"
          onClick={(ev) => {
            ev.preventDefault()
            nav('sync')
          }}
        >
          See exactly what is sent
        </a>{' '}
        or turn it off in{' '}
        <a
          href="#/settings"
          onClick={(ev) => {
            ev.preventDefault()
            nav('settings/eddn')
          }}
        >
          Settings
        </a>
        .
      </div>
      <button className="btn small" onClick={dismiss} disabled={busy}>
        Understood
      </button>
    </div>
  )
}
