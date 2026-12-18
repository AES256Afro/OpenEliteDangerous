import { useState } from 'react'
import { api } from '../api'
import { ago } from '../format'
import type { Alert, AlertRule, CommanderState, SettingsResponse } from '../types'
import { Badge, Empty, ErrorLine, Panel, useFetch } from '../ui'

const TONE: Record<string, 'ok' | 'warn' | 'bad'> = { info: 'ok', warn: 'warn', danger: 'bad' }

const RULES: { severity: 'info' | 'warn' | 'danger'; when: string }[] = [
  { severity: 'danger', when: 'Interdiction starts, you are under attack, shields drop in combat, overheating or heat damage, hull under 30%, a Thargoid shutdown, suit oxygen or health low, you become wanted or local security turns hostile.' },
  { severity: 'warn', when: 'Fuel under 25% and again at 20, 15, 10 and 5, the plotted route runs dry before a scoopable star, a neutron star, white dwarf or black hole is the next jump, a crime is recorded against you, a pirate talks to you (danger when it scans your cargo with stolen goods aboard, or says it will attack), a bounty hunter comes for you, a non-human signal source is found, you arrive where Thargoids are active, docking is denied, a mission has under an hour left (again at 30 and 10 minutes), you leave the system of a mission with under 30 minutes on it, your carrier locks down for a jump, you are wanted on arrival, a faction in the system you arrive in has an unpaid bounty on this ship, you arrive in a high or medium security system with stolen cargo.' },
  { severity: 'info', when: 'A wanted ship is in your sights (with its bounty), docking is granted (pad number), a material store is full, an engineer invites you, a promotion, a new codex entry, an Earth-like, water or ammonia world or terraformable body is scanned, high grade emissions appear, biological signals are found, the daily BGS tick lands while you play, you jump into an anarchy, a conflict zone or mission target signal is found, security starts a scan, missions end at the station you dock at, you are far enough for the next exobiology sample, a species is analysed, a material reaches what the wishlist needs, a notable body is scanned, a system holds all six premium jump boost materials, every mission is handed in, the jump countdown of your carrier, the Powerplay cycle turns within the hour.' },
]

export function Alerts({ state, settings, reloadSettings }: { state: CommanderState; settings: SettingsResponse | null; reloadSettings: () => Promise<void> }) {
  const recent = useFetch<Alert[]>('/api/alerts', state.version)
  const rules = useFetch<AlertRule[]>('/api/alerts/rules', 0)
  const ctx = useFetch<{ context: string; words: string; quiet: boolean }>('/api/alerts/context', state.version)
  const [tested, setTested] = useState('')
  const [err, setErr] = useState('')
  const cfg = settings?.settings.alerts
  const setMode = async (key: string, mode: AlertRule['mode']) => {
    if (!cfg) return
    const off = cfg.off.filter((k) => k !== key)
    const quiet = cfg.quiet.filter((k) => k !== key)
    if (mode === 'off') off.push(key)
    if (mode === 'shown') quiet.push(key)
    try {
      await api.saveSettings({ alerts: { ...cfg, off, quiet } })
      setErr('')
    } catch (e) {
      setErr(String(e))
    }
    await reloadSettings()
    rules.reload()
  }
  const setQuiet = async (patch: Partial<NonNullable<typeof cfg>>) => {
    if (!cfg) return
    try {
      await api.saveSettings({ alerts: { ...cfg, ...patch } })
      setErr('')
    } catch (e) {
      setErr(String(e))
    }
    await reloadSettings()
    ctx.reload()
  }
  const groups: [string, AlertRule[]][] = []
  for (const r of rules.data || []) {
    const g = groups.find((x) => x[0] === r.group)
    if (g) g[1].push(r)
    else groups.push([r.group, [r]])
  }
  const offCount = (rules.data || []).filter((r) => r.mode === 'off').length
  const quietCount = (rules.data || []).filter((r) => r.mode === 'shown').length
  const test = async () => {
    await api.post('/api/alerts/test', {})
    setTested('A test alert was sent' + (cfg?.voice ? ' and spoken.' : '. Voice is off; turn it on in Settings to hear it.'))
    window.setTimeout(() => setTested(''), 5000)
  }
  return (
    <div className="stack">
      <div>
        <h1>Alerts</h1>
        <p className="sub">Warnings raised from the journal and Status.json as they happen, shown bottom-right and, if you turn it on, spoken aloud so you can keep your eyes on the game.</p>
      </div>
      <div className="btn-row">
        <button className="btn primary" onClick={test}>
          Send a test alert
        </button>
        <a className="btn" href="#/settings">
          Alert settings
        </a>
        {cfg && (
          <span className="muted small">
            Toasts from {cfg.min_severity} · voice {cfg.voice ? `on from ${cfg.voice_min_severity}` : 'off'}
          </span>
        )}
        {tested && <span className="ok small">{tested}</span>}
      </div>
      <div className="cols">
        <Panel title="Recent" tight>
          <ErrorLine error={recent.error} />
          {recent.data && recent.data.length === 0 && <Empty>Nothing yet this session. Alerts only fire for events that happen while the app is running.</Empty>}
          <ul className="list">
            {(recent.data || []).map((a, i) => (
              <li key={`${a.key}-${a.at}-${i}`}>
                <span className={`dot ${a.severity === 'danger' ? 'bad' : a.severity === 'warn' ? 'warn' : 'info'}`} />
                <div>
                  <div className="what">{a.title}</div>
                  {a.detail && <div className="why">{a.detail}</div>}
                </div>
                <div className="go muted small">{ago(new Date(a.at * 1000).toISOString())}</div>
              </li>
            ))}
          </ul>
        </Panel>
        <Panel title="What raises an alert" tight>
          <table className="grid">
            <tbody>
              {RULES.map((r) => (
                <tr key={r.severity}>
                  <td className="nowrap">
                    <Badge tone={TONE[r.severity]}>{r.severity}</Badge>
                  </td>
                  <td className="small">{r.when}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      </div>
      <Panel title="Quiet times">
        <p className="muted small">
          Every alert is still shown. Only danger alerts and the ones that belong to what you are doing are spoken. Mining starts with a prospector or collector limpet, a refined fragment or a cracked
          asteroid, and ends after ten minutes without one, or at a jump, supercruise or docking.
        </p>
        <div className="stack" style={{ gap: 6 }}>
          <label className="check">
            <input type="checkbox" disabled={!cfg} checked={!!cfg?.quiet_on_foot} onChange={(e) => void setQuiet({ quiet_on_foot: e.target.checked })} /> On foot: speak only danger alerts and the suit
            warnings
          </label>
          <label className="check">
            <input type="checkbox" disabled={!cfg} checked={!!cfg?.quiet_mining} onChange={(e) => void setQuiet({ quiet_mining: e.target.checked })} /> While mining: speak only danger alerts, full material
            stores and wishlist targets
          </label>
        </div>
        {ctx.data?.context && (
          <p className="small" style={{ marginBottom: 0 }}>
            Now: {ctx.data.words}.{ctx.data.quiet ? ' Quiet is on.' : ''}
          </p>
        )}
      </Panel>
      <Panel
        title="Each rule"
        actions={
          <div className="btn-row">
            {quietCount > 0 && <Badge>{quietCount} shown only</Badge>}
            {offCount ? <Badge tone="warn">{offCount} off</Badge> : <Badge tone="ok">none off</Badge>}
          </div>
        }
      >
        <p className="muted small">
          Spoken: a toast, and read aloud when voice is on and the alert reaches the voice threshold. Shown: a toast, never spoken. Off: nothing. Saved at once.
        </p>
        <ErrorLine error={rules.error || err} />
        <div className="rule-groups">
          {groups.map(([g, list]) => (
            <div key={g}>
              <h3>{g}</h3>
              {list.map((r) => (
                <label key={r.key} className="rule">
                  <select value={r.mode} disabled={!cfg} onChange={(e) => void setMode(r.key, e.target.value as AlertRule['mode'])} aria-label={r.label}>
                    <option value="spoken">spoken</option>
                    <option value="shown">shown</option>
                    <option value="off">off</option>
                  </select>
                  <span className={r.mode === 'off' ? 'faint' : ''}>{r.label}</span>
                </label>
              ))}
            </div>
          ))}
        </div>
      </Panel>
    </div>
  )
}
