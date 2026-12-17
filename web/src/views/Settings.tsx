import { useEffect, useState, type ReactNode } from 'react'
import { api } from '../api'
import type { Settings, SettingsResponse } from '../types'
import { Badge, Ext, Panel } from '../ui'

export function SettingsView({ settings, reload }: { settings: SettingsResponse | null; reload: () => Promise<void> }) {
  if (!settings) return <p className="muted">Loading settings.</p>
  return <Form key={JSON.stringify(settings.settings)} initial={settings} reload={reload} />
}

function Form({ initial, reload }: { initial: SettingsResponse; reload: () => Promise<void> }) {
  const [s, setS] = useState<Settings>(initial.settings)
  const [secrets, setSecrets] = useState<Record<string, string>>({})
  const [saved, setSaved] = useState('')
  const present = initial.secrets_present

  // Look and text size apply as you change them; the save button makes them stick.
  useEffect(() => {
    document.body.dataset.look = s.look
    document.documentElement.style.setProperty('--text-scale', String(s.text_size / 100))
  }, [s.look, s.text_size])

  const patch = <K extends keyof Settings>(k: K, v: Settings[K]) => setS({ ...s, [k]: v })
  const save = async (keys: (keyof Settings)[], secretKeys: string[] = []) => {
    const body: Record<string, unknown> = {}
    for (const k of keys) body[k] = s[k]
    await api.saveSettings(body)
    const sec: Record<string, string> = {}
    for (const k of secretKeys) if (secrets[k] != null && secrets[k] !== '') sec[k] = secrets[k]
    if (Object.keys(sec).length) await api.saveSecrets(sec)
    setSecrets({})
    setSaved(keys.join(','))
    await reload()
    window.setTimeout(() => setSaved(''), 2000)
  }
  const SaveBtn = ({ keys, secretKeys }: { keys: (keyof Settings)[]; secretKeys?: string[] }) => (
    <div className="btn-row" style={{ paddingTop: 10 }}>
      <button className="btn primary" onClick={() => save(keys, secretKeys)}>
        Save
      </button>
      {saved === keys.join(',') && <span className="ok small">Saved</span>}
    </div>
  )

  return (
    <div className="stack" style={{ maxWidth: 900 }}>
      <div>
        <h1>Settings</h1>
        <p className="sub">
          Stored in <code className="small">{initial.data_home}</code>. API keys go to a separate secrets file in the same folder and never leave this PC except to the service they belong to.
        </p>
      </div>

      <Panel title="Appearance">
        <Field label="Look" help="Cockpit is dark with amber accents. Chart is dark with a cool green. Paper is light.">
          <div className="seg">
            {(['cockpit', 'chart', 'paper'] as const).map((l) => (
              <button key={l} className={s.look === l ? 'active' : ''} onClick={() => patch('look', l)}>
                {l[0].toUpperCase() + l.slice(1)}
              </button>
            ))}
          </div>
        </Field>
        <Field label="Text size" help={`${s.text_size}%`}>
          <input type="range" min={85} max={130} step={5} value={s.text_size} onChange={(e) => patch('text_size', Number(e.target.value))} />
        </Field>
        <Field label="Comfort mode" help="Loadout suggestions include a docking computer and supercruise assist, and the advisor reminds you when a ship lacks them.">
          <label className="check">
            <input type="checkbox" checked={s.comfort_mode} onChange={(e) => patch('comfort_mode', e.target.checked)} /> prefer low-stress fits
          </label>
        </Field>
        <SaveBtn keys={['look', 'text_size', 'comfort_mode']} />
      </Panel>

      <Panel title="Alerts" actions={s.alerts.enabled ? <Badge tone="ok">on</Badge> : <Badge>off</Badge>}>
        <Field label="Show alerts" help="Warnings bottom-right as things happen: interdictions, heat, fuel, wanted status, dangerous stars, expiring missions, full material stores, and more. The Alerts page lists every rule.">
          <label className="check">
            <input type="checkbox" checked={s.alerts.enabled} onChange={(e) => patch('alerts', { ...s.alerts, enabled: e.target.checked })} /> enabled
          </label>
        </Field>
        <Field label="Show from" help="The least severe alert that gets a toast.">
          <div className="seg">
            {(['info', 'warn', 'danger'] as const).map((l) => (
              <button key={l} className={s.alerts.min_severity === l ? 'active' : ''} onClick={() => patch('alerts', { ...s.alerts, min_severity: l })}>
                {l}
              </button>
            ))}
          </div>
        </Field>
        <Field label="Speak alerts" help="Uses the Windows voice (Settings > Time and language > Speech picks which one). Nothing is installed and nothing leaves this PC.">
          <label className="check">
            <input type="checkbox" checked={s.alerts.voice} onChange={(e) => patch('alerts', { ...s.alerts, voice: e.target.checked })} /> read alerts aloud
          </label>
        </Field>
        <Field label="Speak from" help="The least severe alert that is spoken. Warn is a good default; info includes pad numbers and scan finds.">
          <div className="seg">
            {(['info', 'warn', 'danger'] as const).map((l) => (
              <button key={l} className={s.alerts.voice_min_severity === l ? 'active' : ''} onClick={() => patch('alerts', { ...s.alerts, voice_min_severity: l })}>
                {l}
              </button>
            ))}
          </div>
        </Field>
        <Field label="Voice speed" help={`${s.alerts.voice_rate > 0 ? '+' : ''}${s.alerts.voice_rate} (0 is normal)`}>
          <input type="range" min={-5} max={5} step={1} value={s.alerts.voice_rate} onChange={(e) => patch('alerts', { ...s.alerts, voice_rate: Number(e.target.value) })} />
        </Field>
        <div className="btn-row" style={{ paddingTop: 10 }}>
          <button className="btn primary" onClick={() => save(['alerts'])}>
            Save
          </button>
          <button className="btn" onClick={async () => { await save(['alerts']); await api.post('/api/alerts/test', {}) }}>
            Save and test
          </button>
          {saved === 'alerts' && <span className="ok small">Saved</span>}
        </div>
      </Panel>

      <Panel title="Journal">
        <Field label="Journal folder" help={<>Leave empty to use the detected folder: <code>{initial.journal_dir_detected || 'none found'}</code>. The game writes journals to <code>%USERPROFILE%\Saved Games\Frontier Developments\Elite Dangerous</code>.</>}>
          <input type="text" value={s.journal_dir} placeholder={initial.journal_dir_detected} onChange={(e) => patch('journal_dir', e.target.value)} />
        </Field>
        <SaveBtn keys={['journal_dir']} />
      </Panel>

      <Panel title="EDDN (shared market data)" actions={s.eddn.enabled ? <Badge tone="ok">on</Badge> : <Badge>off</Badge>}>
        <Field label="Send to EDDN" help="Sends station market, outfitting, shipyard, system and body scan data as you play. No commander name or credits. This is how every third-party site stays current; the data is public already. Switching it off keeps everything local.">
          <label className="check">
            <input type="checkbox" checked={s.eddn.enabled} onChange={(e) => patch('eddn', { enabled: e.target.checked })} /> share anonymised game data
          </label>
        </Field>
        <SaveBtn keys={['eddn']} />
      </Panel>

      <Panel title="Inara" actions={present.inara_api_key ? <Badge tone="ok">key stored</Badge> : <Badge>no key</Badge>}>
        <Field label="Sync to Inara" help="Pushes your ships, materials, ranks, engineers and location to your Inara profile every 35 seconds while you play.">
          <label className="check">
            <input type="checkbox" checked={s.inara.enabled} onChange={(e) => patch('inara', { ...s.inara, enabled: e.target.checked })} /> enabled
          </label>
        </Field>
        <Field label="Commander name" help="Exactly as it appears on Inara (not the Frontier name).">
          <input type="text" value={s.inara.commander_name} onChange={(e) => patch('inara', { ...s.inara, commander_name: e.target.value })} />
        </Field>
        <Field
          label="Inara API key"
          help={
            <>
              Get it at <Ext href="https://inara.cz/settings-api/">inara.cz/settings-api</Ext> (log in, the key is the long string under "Your personal API key"). Paste it here; it is stored in the secrets file only.
            </>
          }
        >
          <input type="password" placeholder={present.inara_api_key ? 'stored (paste a new one to replace)' : 'paste key'} value={secrets.inara_api_key || ''} onChange={(e) => setSecrets({ ...secrets, inara_api_key: e.target.value })} />
        </Field>
        <SaveBtn keys={['inara']} secretKeys={['inara_api_key']} />
      </Panel>

      <Panel title="EDSM" actions={present.edsm_api_key ? <Badge tone="ok">key stored</Badge> : <Badge>no key</Badge>}>
        <Field label="Sync to EDSM" help="Sends jumps, scans and your position to your EDSM flight log.">
          <label className="check">
            <input type="checkbox" checked={s.edsm.enabled} onChange={(e) => patch('edsm', { ...s.edsm, enabled: e.target.checked })} /> enabled
          </label>
        </Field>
        <Field label="Commander name" help="Your EDSM commander name.">
          <input type="text" value={s.edsm.commander_name} onChange={(e) => patch('edsm', { ...s.edsm, commander_name: e.target.value })} />
        </Field>
        <Field
          label="EDSM API key"
          help={
            <>
              Get it at <Ext href="https://www.edsm.net/settings/api">edsm.net/settings/api</Ext> (log in, "API key" box). Paste it here.
            </>
          }
        >
          <input type="password" placeholder={present.edsm_api_key ? 'stored (paste a new one to replace)' : 'paste key'} value={secrets.edsm_api_key || ''} onChange={(e) => setSecrets({ ...secrets, edsm_api_key: e.target.value })} />
        </Field>
        <SaveBtn keys={['edsm']} secretKeys={['edsm_api_key']} />
      </Panel>

      <Panel title="Frontier Companion API (cAPI)" actions={present.capi_refresh_token ? <Badge tone="ok">connected</Badge> : <Badge>not connected</Badge>}>
        <p className="small muted">
          Frontier's official read-only account API. It needs a developer client registered to you, then a one-time login in your browser. The app never sees your Frontier password; Frontier hands back a token that is stored in the secrets file.
        </p>
        <ol className="small" style={{ paddingLeft: 18, margin: '0 0 12px' }}>
          <li>
            Open <Ext href="https://user.frontierstore.net/developer">user.frontierstore.net/developer</Ext> and sign in with your Frontier account (the one the game uses; Steam and Epic players link it at <Ext href="https://user.frontierstore.net/user/info">user.frontierstore.net/user/info</Ext>).
          </li>
          <li>Create a client. Name it anything (OpenEliteDangerous is fine). Scopes: AUTH and CAPI. Shared key: leave inactive.</li>
          <li>
            Add this redirect endpoint exactly: <code className="small">https://aes256afro.github.io/OpenEliteDangerous/auth/</code>. Frontier only accepts https, so a tiny page on GitHub bounces the login back to this app on your PC.
          </li>
          <li>Copy the Client ID into the box below and save, then press Connect.</li>
        </ol>
        <Field label="Use cAPI" help="Pull market, outfitting, shipyard, carrier and recent journals from Frontier once connected.">
          <label className="check">
            <input type="checkbox" checked={s.capi.enabled} onChange={(e) => patch('capi', { ...s.capi, enabled: e.target.checked })} /> enabled
          </label>
        </Field>
        <Field label="Client ID" help="From your developer client page. It is not secret, but it is yours; keep it out of screenshots you post.">
          <input type="text" value={s.capi.client_id} onChange={(e) => patch('capi', { ...s.capi, client_id: e.target.value })} />
        </Field>
        <div className="btn-row" style={{ paddingTop: 10 }}>
          <button className="btn primary" onClick={() => save(['capi'])}>
            Save
          </button>
          <button className="btn" disabled title="The login flow lands in the next build.">
            Connect
          </button>
          {saved === 'capi' && <span className="ok small">Saved</span>}
        </div>
      </Panel>

      <Panel title="Assistant (optional)">
        <p className="small muted">
          Everything in the app works without this. When set, the Ask page sends a short summary of your state (ships, materials, ranks, location) to the provider you pick and shows the reply. Frontier's EULA forbids feeding the game itself to AI tools; this app sends only its own summaries, never game files or screenshots.
        </p>
        <Field label="Provider" help="Local runs against an OpenAI-compatible server on this PC (Ollama, LM Studio).">
          <select value={s.ai.provider} onChange={(e) => patch('ai', { ...s.ai, provider: e.target.value })}>
            <option value="none">Off</option>
            <option value="anthropic">Anthropic (Claude)</option>
            <option value="openai">OpenAI (ChatGPT)</option>
            <option value="gemini">Google (Gemini)</option>
            <option value="local">Local (OpenAI-compatible)</option>
          </select>
        </Field>
        {s.ai.provider && s.ai.provider !== 'none' && (
          <>
            <Field label="Model" help="Leave empty for the provider's default.">
              <input type="text" value={s.ai.model} onChange={(e) => patch('ai', { ...s.ai, model: e.target.value })} />
            </Field>
            {s.ai.provider === 'local' && (
              <Field label="Base URL" help="For Ollama: http://127.0.0.1:11434/v1">
                <input type="text" value={s.ai.base_url} onChange={(e) => patch('ai', { ...s.ai, base_url: e.target.value })} />
              </Field>
            )}
            {s.ai.provider !== 'local' && (
              <Field
                label="API key"
                help={
                  <>
                    {s.ai.provider === 'anthropic' && <Ext href="https://console.anthropic.com/settings/keys">console.anthropic.com/settings/keys</Ext>}
                    {s.ai.provider === 'openai' && <Ext href="https://platform.openai.com/api-keys">platform.openai.com/api-keys</Ext>}
                    {s.ai.provider === 'gemini' && <Ext href="https://aistudio.google.com/app/apikey">aistudio.google.com/app/apikey</Ext>}
                  </>
                }
              >
                <input type="password" placeholder={present.ai_api_key ? 'stored' : 'paste key'} value={secrets.ai_api_key || ''} onChange={(e) => setSecrets({ ...secrets, ai_api_key: e.target.value })} />
              </Field>
            )}
          </>
        )}
        <SaveBtn keys={['ai']} secretKeys={['ai_api_key']} />
      </Panel>
    </div>
  )
}

function Field({ label, help, children }: { label: string; help?: ReactNode; children: ReactNode }) {
  return (
    <div className="field">
      <label>{label}</label>
      <div>{children}</div>
      {help && <div className="help">{help}</div>}
    </div>
  )
}
