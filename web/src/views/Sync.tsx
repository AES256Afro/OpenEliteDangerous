import { useEffect, useState } from 'react'
import { api } from '../api'
import { ago, num } from '../format'
import type { CapiJournalsStatus, CommanderState, EddnStatus, EdsmHistoryStatus, FeedsStatus, JournalStatus, SenderStatus, SettingsResponse, SyncStatus } from '../types'
import { Badge, Bar, ErrorLine, Ext, KV, Panel, useFetch } from '../ui'

export function Sync({ state, settings, nav }: { state: CommanderState; settings: SettingsResponse | null; nav: (to: string) => void }) {
  const j = useFetch<JournalStatus>('/api/journal', state.version)
  const feeds = useFetch<FeedsStatus>('/api/feeds', state.version)
  const e = useFetch<EddnStatus>('/api/eddn', state.version)
  const sy = useFetch<SyncStatus>('/api/sync', state.version)
  const [busy, setBusy] = useState(false)
  const [bubbleBusy, setBubbleBusy] = useState(false)
  const refreshBubble = async () => {
    setBubbleBusy(true)
    try {
      await api.post('/api/bubble/refresh', {})
    } finally {
      setBubbleBusy(false)
      feeds.reload()
    }
  }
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
      ready: !!present.inara_api_key && !!(s?.inara.commander_name || state.commander),
      what: 'Your ships, materials, ranks, engineers, missions and location go to your own Inara profile.',
      why: 'Inara then shows your fleet and materials on any device, and its wishlist and nearest-station tools work against your real inventory.',
    },
    {
      key: 'edsm',
      name: 'EDSM',
      on: !!s?.edsm.enabled,
      ready: !!present.edsm_api_key && !!(s?.edsm.commander_name || state.commander),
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
            Only {j.data.files === 1 ? 'one journal file is' : 'no journal files are'} on this PC, so visited systems and past activity before today are unknown here. If you played on another computer, copy its <code>Journal.*.log</code> files into the folder above and press Read again. Further down, EDSM can fill in the travel history and Frontier can send its copies of the last 25 days.
          </p>
        )}
      </Panel>

      <Panel title="Public feeds the app reads">
        <p className="muted small">Small requests to public pages that carry nothing about you. Server status is checked when the app opens and every 5 minutes while the game runs; GalNet once each game session.</p>
        <KV
          rows={[
            [
              'Frontier servers',
              <span key="s">
                {feeds.data?.server.status ? <Badge tone={feeds.data.server.status === 'Good' ? 'ok' : 'warn'}>{feeds.data.server.status}</Badge> : <span className="muted">not checked yet</span>}{' '}
                {feeds.data?.server.message && <span className="small">{feeds.data.server.message} </span>}
                <span className="faint small">
                  every 5 min from <Ext href="https://ed-server-status.orerve.net/">ed-server-status.orerve.net</Ext>
                </span>
              </span>,
            ],
            [
              'System dangers',
              <span key="d" className="faint small">
                gravity and stars from <Ext href="https://spansh.co.uk/">Spansh</Ext>, ships lost and arriving from <Ext href="https://www.edsm.net/">EDSM</Ext>, by system name, at each jump and plotted route; the switch is on{' '}
                <a href="#/alerts">Alerts</a>
              </span>,
            ],
            [
              'BGS tick',
              <span key="t">
                {feeds.data?.tick ? ago(feeds.data.tick) : <span className="muted">not known yet</span>}{' '}
                <span className="faint small">
                  from EDCD&apos;s <Ext href="https://tick.edcd.io/">tick detector</Ext>
                </span>
              </span>,
            ],
            [
              'GalNet',
              <span key="g">
                {feeds.data ? `${num(feeds.data.galnet_new)} new at the start of this session` : ''}{' '}
                <span className="faint small">
                  from <Ext href="https://www.elitedangerous.com/news/galnet">elitedangerous.com</Ext>, read on This system
                </span>
              </span>,
            ],
            [
              'Community goals',
              <span key="c" className="faint small">
                Frontier&apos;s goal list, hourly, on the Community goals page
              </span>,
            ],
            [
              'New version',
              <span key="u">
                {!feeds.data?.update ? (
                  <span className="muted">check off in Settings</span>
                ) : feeds.data.update.newer ? (
                  <>
                    <Badge tone="accent">{feeds.data.update.latest} is out</Badge> <Ext href={feeds.data.update.url}>release page</Ext>
                  </>
                ) : feeds.data.update.latest ? (
                  <span>{feeds.data.update.current} is the latest</span>
                ) : (
                  <span className="muted">{feeds.data.update.error ? `could not check: ${feeds.data.update.error}` : 'not checked yet'}</span>
                )}{' '}
                <span className="faint small">
                  twice a day from <Ext href="https://github.com/AES256Afro/OpenEliteDangerous/releases">GitHub releases</Ext>
                </span>
              </span>,
            ],
            [
              'Offline map',
              <span key="b">
                {feeds.data?.bubble.info ? (
                  <span>
                    {num(feeds.data.bubble.info.systems)} populated systems, built {feeds.data.bubble.info.built.slice(0, 10)}
                    {feeds.data.bubble.info.packaged ? ' (the copy that came with the app)' : ''}
                  </span>
                ) : (
                  <span className="muted">no copy yet</span>
                )}{' '}
                {feeds.data?.bubble.status.state === 'error' && (
                  <>
                    <Badge tone="bad">fetch failed</Badge> <span className="small muted">{feeds.data.bubble.status.error}</span>{' '}
                  </>
                )}
                <button className="link-btn" disabled={bubbleBusy} onClick={() => void refreshBubble()}>
                  {bubbleBusy ? 'fetching' : 'fetch now'}
                </button>{' '}
                <span className="faint small">
                  from <Ext href="https://github.com/AES256Afro/OpenEliteDangerous/releases/tag/bubble-data">bubble-data</Ext>, built weekly from EDSM&apos;s <Ext href="https://www.edsm.net/en/nightly-dumps">nightly dump</Ext>
                </span>
              </span>,
            ],
          ]}
        />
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

      {sy.data && (
        <div className="cols even">
          <SenderPanel
            title="What left this PC for EDSM"
            st={sy.data.edsm}
            nav={nav}
            settingsKey="edsm"
            idle="Nothing sent yet this session. Jump, scan or dock and the events appear here within 15 seconds."
            note={`EDSM publishes a list of ${num(sy.data.edsm.discarded)} event types it does not want (chat, music, menus); those never leave this PC.`}
          />
          <SenderPanel
            title="What left this PC for Inara"
            st={sy.data.inara}
            nav={nav}
            settingsKey="inara"
            idle="Nothing sent yet this session. The first live event sends your ranks, reputation, engineers, current ship and inventories; after that only changes go."
            note={sy.data.inara.profile?.url ? <>Inara profile: <a href={sy.data.inara.profile.url} target="_blank" rel="noreferrer">{sy.data.inara.profile.name}</a>. Batches go every 35 seconds, inside Inara's limit of two requests a minute.</> : 'Batches go every 35 seconds, inside Inara\'s limit of two requests a minute. Friends are never sent.'}
          />
        </div>
      )}

      <TravelHistory hasKey={!!present.edsm_api_key} nav={nav} />
      {sy.data && (
        <Panel
          title="Frontier Companion API"
          actions={
            sy.data.capi.connected ? (
              <Badge tone={sy.data.capi.fid_match === false ? 'bad' : 'ok'}>{sy.data.capi.customer_id || 'connected'}</Badge>
            ) : (
              <Badge>{sy.data.capi.enabled ? 'not connected' : 'off'}</Badge>
            )
          }
        >
          {sy.data.capi.connected ? (
            <KV
              rows={[
                ['Account', sy.data.capi.fid_match === false ? <span key="a" className="bad">different from the journal ({sy.data.capi.fid})</span> : sy.data.capi.fid_match ? 'same as the journal' : 'journal account not seen yet'],
                ['Sign-in', `token ${sy.data.capi.token_expires_in > 0 ? `good for ${Math.round(sy.data.capi.token_expires_in / 60)} min` : 'renews on next pull'}; the login itself lasts 25 days`],
                ['Last pull', sy.data.capi.last_pull_at ? ago(new Date(sy.data.capi.last_pull_at * 1000).toISOString()) : 'none yet'],
                ...(sy.data.capi.last_result?.pulled_at
                  ? ([
                      ['Profile', `${sy.data.capi.last_result.commander}, ${num(sy.data.capi.last_result.credits || 0)} Cr, ${sy.data.capi.last_result.ships} ships, ${sy.data.capi.last_result.ship_type}${sy.data.capi.last_result.ship_name ? ` "${sy.data.capi.last_result.ship_name}"` : ''}`],
                      ['Where', `${sy.data.capi.last_result.system}${sy.data.capi.last_result.starport ? `, ${sy.data.capi.last_result.starport}` : ''}${sy.data.capi.last_result.docked ? ' (docked)' : ''}`],
                      ['Station data', sy.data.capi.last_result.market_items ? `${num(sy.data.capi.last_result.market_items)} commodities, ${num(sy.data.capi.last_result.outfitting_modules || 0)} modules, ${num(sy.data.capi.last_result.shipyard_ships || 0)} ships` : sy.data.capi.last_result.station_match === false ? 'skipped: Frontier thinks you are docked somewhere else' : 'none (not docked)'],
                    ] as [string, React.ReactNode][])
                  : []),
                ...(sy.data.capi.last_error ? [['Last problem', <span key="e" className="warn small">{sy.data.capi.last_error}</span>] as [string, React.ReactNode]] : []),
                ['Raw files', <span key="f" className="mono small">{sy.data.capi.folder}</span>],
              ]}
            />
          ) : (
            <p className="muted small">
              Frontier's own read-only API fills in what the journal cannot: the full market, outfitting and shipyard of the station you are docked at, your fleet carrier, and the account's journals from the last 25 days. It needs a one-time sign-in from{' '}
              <a href="#/settings" onClick={() => nav('settings/capi')}>
                Settings
              </a>
              . {sy.data.capi.last_error && <span className="bad">{sy.data.capi.last_error}</span>}
            </p>
          )}
          <p className="muted small" style={{ marginTop: 10 }}>
            The app asks Frontier at most once a minute and only when you press Pull in Settings or fetch journals below. It never writes anything to your account; the API cannot.
          </p>
          <FrontierJournals nav={nav} />
        </Panel>
      )}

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

function SenderPanel({ title, st, nav, settingsKey, idle, note }: { title: string; st: SenderStatus; nav: (to: string) => void; settingsKey: string; idle: string; note: React.ReactNode }) {
  const badge = !st.enabled ? <Badge>off</Badge> : st.blocked ? <Badge tone="bad">stopped</Badge> : !st.key ? <Badge tone="warn">no key</Badge> : st.pending ? <Badge tone="ok">{num(st.pending)} waiting</Badge> : <Badge tone="ok">up to date</Badge>
  return (
    <Panel title={title} actions={badge}>
      {st.blocked && (
        <p className="tip bad small" style={{ marginBottom: 10 }}>
          {st.blocked}{' '}
          <a href="#/settings" onClick={() => nav(`settings/${settingsKey}`)}>
            Open settings
          </a>
          . Nothing is lost: the events wait here and go once the key works.
        </p>
      )}
      <KV
        rows={[
          ['Commander', st.commander || 'unknown until the game runs'],
          ['Sent this session', num(st.sent)],
          ['Last sent', st.last_sent_at ? ago(new Date(st.last_sent_at * 1000).toISOString()) : 'nothing yet'],
          ['Refused', st.rejected ? <span key="r" className="warn">{num(st.rejected)}</span> : '0'],
          ...(st.next_try_in ? [['Next try', `in ${st.next_try_in} s`] as [string, React.ReactNode]] : []),
          ...(st.last_error && !st.blocked ? [['Last problem', <span key="e" className="warn small">{st.last_error}</span>] as [string, React.ReactNode]] : []),
        ]}
      />
      {st.history.length > 0 ? (
        <table className="table small" style={{ marginTop: 12 }}>
          <thead>
            <tr>
              <th>When</th>
              <th>What</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {st.history.slice(0, 8).map((h, i) => (
              <tr key={i}>
                <td className="muted">{ago(new Date(h.at * 1000).toISOString())}</td>
                <td>
                  {h.label}
                  {h.notes.length > 0 && <div className="faint">{h.notes.join('; ')}</div>}
                </td>
                <td>{h.ok ? <Badge tone={h.rejected ? 'warn' : 'ok'}>{h.rejected ? `${h.accepted} ok, ${h.rejected} refused` : 'sent'}</Badge> : <Badge tone="warn">{h.error || 'failed'}</Badge>}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        st.enabled && <p className="muted small" style={{ marginTop: 10 }}>{idle}</p>
      )}
      <p className="muted small" style={{ marginTop: 10 }}>{note}</p>
    </Panel>
  )
}

function TravelHistory({ hasKey, nav }: { hasKey: boolean; nav: (to: string) => void }) {
  const [tick, setTick] = useState(0)
  const [err, setErr] = useState('')
  const h = useFetch<EdsmHistoryStatus>('/api/edsm/history', tick)
  const d = h.data
  useEffect(() => {
    if (!d?.running) return
    const t = window.setInterval(() => setTick((n) => n + 1), 5000)
    return () => window.clearInterval(t)
  }, [d?.running])
  const act = async (fn: () => Promise<unknown>) => {
    setErr('')
    try {
      await fn()
    } catch (e) {
      setErr(String(e instanceof Error ? e.message : e))
    }
    setTick((n) => n + 1)
  }
  const day = (iso: string) => (iso ? iso.slice(0, 10) : '')
  return (
    <Panel
      title="Travel history from EDSM"
      actions={
        d &&
        (d.running ? (
          <Badge tone="accent">{d.phase === 'coords' ? 'finding coordinates' : 'reading'}</Badge>
        ) : d.phase === 'done' ? (
          <Badge tone="ok">done</Badge>
        ) : null)
      }
    >
      <p className="muted small" style={{ marginTop: 0 }}>
        Reads the flight log on your EDSM account for the years before the journals on this PC, so the map marks every system you have been to and counts the visits. EDSM hands
        out one week per request and allows 360 requests an hour, so the app asks every 11 seconds: about an hour and three quarters to reach the game's launch in December
        2014, in the background, picking up where it stopped after a restart. It only reads; nothing is sent to EDSM.
      </p>
      {!hasKey && (
        <p className="tip">
          Needs your EDSM API key: get it at <Ext href="https://www.edsm.net/settings/api">edsm.net/settings/api</Ext> (log in, the key is under "My API Key"), then paste it in{' '}
          <a href="#/settings" onClick={(e) => (e.preventDefault(), nav('settings'))}>
            Settings
          </a>{' '}
          with your EDSM commander name.
        </p>
      )}
      <ErrorLine error={err || h.error || d?.error || ''} />
      {d && d.phase !== 'idle' && (
        <>
          <KV
            rows={[
              ['Read back to', d.back_to ? `${day(d.back_to)} (from ${day(d.until)})` : 'not started'],
              ['Systems found', `${num(d.systems)}, ${num(d.visits)} visits${d.with_coords ? `, ${num(d.with_coords)} placed on the map` : ''}`],
              ['Requests', `${num(d.requests)}${d.running && d.minutes_left ? `, about ${num(d.minutes_left)} minutes left` : ''}`],
            ]}
          />
          {d.days_total > 0 && d.phase === 'logs' && <Bar value={d.days_done} max={d.days_total} />}
        </>
      )}
      <div className="btn-row" style={{ marginTop: 10 }}>
        {d && !d.running && d.phase !== 'done' && (
          <button className="btn primary" disabled={!hasKey} onClick={() => act(() => api.post('/api/edsm/history', {}))}>
            {d.phase === 'idle' ? 'Import my travel history' : 'Continue'}
          </button>
        )}
        {d?.running && (
          <button className="btn" onClick={() => act(() => api.post('/api/edsm/history/stop', {}))}>
            Pause
          </button>
        )}
        {d && d.phase !== 'idle' && !d.running && (
          <button className="btn" onClick={() => window.confirm('Forget the imported travel history? The journals on this PC are not touched.') && act(() => api.del('/api/edsm/history'))}>
            Forget the import
          </button>
        )}
      </div>
    </Panel>
  )
}

function FrontierJournals({ nav }: { nav: (to: string) => void }) {
  const [tick, setTick] = useState(0)
  const [err, setErr] = useState('')
  const v = useFetch<CapiJournalsStatus>('/api/capi/journals', tick)
  const d = v.data
  useEffect(() => {
    if (!d?.running) return
    const t = window.setInterval(() => setTick((n) => n + 1), 10000)
    return () => window.clearInterval(t)
  }, [d?.running])
  const act = async (url: string) => {
    setErr('')
    try {
      await api.post(url, {})
    } catch (e) {
      setErr(String(e instanceof Error ? e.message : e))
    }
    setTick((n) => n + 1)
  }
  if (!d) return null
  return (
    <div style={{ marginTop: 14, paddingTop: 12, borderTop: '1px solid var(--line)' }}>
      <h3 style={{ margin: '0 0 6px', fontSize: 13 }}>Journals from Frontier</h3>
      <p className="muted small" style={{ marginTop: 0 }}>
        Frontier keeps a copy of each day's journal for about 25 days. For days in that window with no journal file on this PC (another computer, a reinstall), the app fetches
        Frontier's copy, one day a minute, saves it under <span className="mono">{d.folder}</span> and reads it with the rest. The game's own folder is not touched.
      </p>
      <ErrorLine error={err || d.error} />
      <p className="small" style={{ margin: '6px 0' }}>
        {d.missing === 0
          ? 'Every one of the last 25 days has a journal file on this PC.'
          : `${num(d.missing)} of the last 25 days have no journal file here: ${num(d.saved)} fetched, ${num(d.no_play)} with no play, ${num(d.todo)} to ask${d.running && d.todo ? ` (about ${num(d.minutes_left)} minutes)` : ''}.`}
      </p>
      <div className="btn-row">
        {!d.connected ? (
          <a href="#/settings" className="btn" onClick={(e) => (e.preventDefault(), nav('settings/capi'))}>
            Connect in Settings first
          </a>
        ) : d.running ? (
          <button className="btn" onClick={() => act('/api/capi/journals/stop')}>
            Pause
          </button>
        ) : (
          d.todo > 0 && (
            <button className="btn primary" onClick={() => act('/api/capi/journals')}>
              Fetch the missing days
            </button>
          )
        )}
      </div>
    </div>
  )
}
