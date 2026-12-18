import { useEffect, useState, type ReactNode } from 'react'
import { api } from '../api'
import type { CapiStatus, Settings, SettingsResponse } from '../types'
import { Badge, Ext, Panel, useFetch } from '../ui'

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
        <Field label="BGS tick" help={<>An info alert when the daily background simulation tick lands while the game runs, from the community <Ext href="https://tick.edcd.io/">tick detector</Ext> (checked once a minute while you play, every ten minutes otherwise).</>}>
          <label className="check">
            <input type="checkbox" checked={s.alerts.bgs_tick} onChange={(e) => patch('alerts', { ...s.alerts, bgs_tick: e.target.checked })} /> tell me when the tick lands
          </label>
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

      <Panel title="Updates and offline data">
        <Field label="New versions" help={<>Reads the latest release from <Ext href="https://github.com/AES256Afro/OpenEliteDangerous/releases">the project&apos;s GitHub releases</Ext> when the app opens and twice a day after. A link appears next to the version at the top; nothing is downloaded or installed.</>}>
          <label className="check">
            <input type="checkbox" checked={s.update_check} onChange={(e) => patch('update_check', e.target.checked)} /> tell me when a new version is out
          </label>
        </Field>
        <Field label="Offline map" help={<>Keeps a copy of every populated system (about 3 MB, refreshed weekly from <Ext href="https://github.com/AES256Afro/OpenEliteDangerous/releases/tag/bubble-data">this project&apos;s bubble-data release</Ext>, built from EDSM&apos;s nightly dump). The map and distances use it when EDSM cannot be reached. The installer carries a copy too.</>}>
          <label className="check">
            <input type="checkbox" checked={s.offline_bubble} onChange={(e) => patch('offline_bubble', e.target.checked)} /> keep the offline copy up to date
          </label>
        </Field>
        <SaveBtn keys={['update_check', 'offline_bubble']} />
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
        <TestLine url="/api/inara/test" label="Check the key" render={(r) => <>Inara knows {r.name as string}{r.squadron ? `, ${r.squadron as string}` : ''}. {r.url ? <Ext href={r.url as string}>Your profile</Ext> : null}</>} />
        <p className="small muted" style={{ marginTop: 8 }}>
          What goes: ships and loadouts, materials and cargo, ranks, engineers, missions, jumps and dockings, deaths and interdictions, community goals, suits. What never goes: your friends list, anything from a beta or Legacy journal. Inara asks apps to send batches at most twice a minute; this one sends every 35 seconds and only what changed.
        </p>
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
        <TestLine url="/api/edsm/test" label="Check the key" render={(r) => <>EDSM accepted the key. {r.url ? <Ext href={r.url as string}>Your flight log</Ext> : null}</>} />
        <p className="small muted" style={{ marginTop: 8 }}>
          Every journal event EDSM wants goes to it within 15 seconds while you play, with the system and station it happened at. EDSM publishes the list of events it discards (chat, music, UI noise), and this app drops those before sending.
        </p>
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
          <li>Copy the Client ID into the box below and save, then press Connect. Your browser opens Frontier's login; sign in (an email code may follow) and allow the app. The browser lands on the GitHub page, which hands the code back to the app here.</li>
        </ol>
        <Field label="Use cAPI" help="Pull market, outfitting, shipyard, carrier and recent journals from Frontier once connected.">
          <label className="check">
            <input type="checkbox" checked={s.capi.enabled} onChange={(e) => patch('capi', { ...s.capi, enabled: e.target.checked })} /> enabled
          </label>
        </Field>
        <Field label="Client ID" help="From your developer client page. It is not secret, but it is yours; keep it out of screenshots you post.">
          <input type="text" value={s.capi.client_id} onChange={(e) => patch('capi', { ...s.capi, client_id: e.target.value })} />
        </Field>
        <CapiControls saved={saved === 'capi'} save={() => save(['capi'])} clientId={s.capi.client_id} reload={reload} />
      </Panel>

      <Panel title="Assistant (optional)">
        <p className="small muted">
          Everything in the app works without this. When set, the <a href="#/ask">Ask</a> page sends the app&apos;s own summary of your state and your question to the provider you pick, and shows the exact text it sent. You choose there which parts go. Frontier&apos;s EULA bars feeding the game itself to AI tools, so game files, screenshots, your commander name, friends and chat never leave this PC.
        </p>
        <Field
          label="Provider"
          help={
            <>
              Cloud providers bill your account per token; the Ask page shows each question&apos;s size (about 1,200 tokens with every part ticked). On Claude Opus 5.5 at $4 per million tokens in and $20 out, a question and its answer come to one or two cents. Prices: <Ext href="https://claude.com/pricing">Claude</Ext>, <Ext href="https://openai.com/business/pricing/#api">OpenAI</Ext>, <Ext href="https://aistudio.google.com/docs/pricing">Gemini</Ext>. A local model is free and nothing leaves the PC.
            </>
          }
        >
          <select value={s.ai.provider} onChange={(e) => patch('ai', { ...s.ai, provider: e.target.value })}>
            <option value="none">Off</option>
            <option value="anthropic">Anthropic (Claude)</option>
            <option value="openai">OpenAI (ChatGPT)</option>
            <option value="gemini">Google (Gemini)</option>
            <option value="local">Local: Ollama or LM Studio</option>
          </select>
        </Field>
        {s.ai.provider && s.ai.provider !== 'none' && (
          <>
            <Field
              label="Model"
              help={
                <>
                  {s.ai.provider === 'anthropic' && <>Empty uses claude-opus-5-5. Model names: <Ext href="https://platform.claude.com/docs/en/models/overview">platform.claude.com</Ext>.</>}
                  {s.ai.provider === 'openai' && <>Required. Copy a name from <Ext href="https://developers.openai.com/api/docs/models">OpenAI&apos;s model list</Ext>.</>}
                  {s.ai.provider === 'gemini' && <>Required. Copy a name from <Ext href="https://aistudio.google.com/docs/models">Google&apos;s model list</Ext>; the app uses Gemini&apos;s <Ext href="https://aistudio.google.com/docs/openai">OpenAI-compatible address</Ext>.</>}
                  {s.ai.provider === 'local' && <>Required. Ollama: a name from <code>ollama list</code>, for example <code>llama3.1:8b</code>. LM Studio: the model identifier on its Developer tab.</>}
                </>
              }
            >
              <input type="text" value={s.ai.model} placeholder={s.ai.provider === 'anthropic' ? 'claude-opus-5-5' : ''} onChange={(e) => patch('ai', { ...s.ai, model: e.target.value })} />
            </Field>
            {s.ai.provider === 'local' && (
              <Field
                label="Server address"
                help={
                  <>
                    Start the server first: <Ext href="https://ollama.com/download">Ollama</Ext> runs one on install (<Ext href="https://docs.ollama.com/api/openai-compatibility">its OpenAI address</Ext>); in <Ext href="https://lmstudio.ai/">LM Studio</Ext> turn on the server on the Developer tab (<Ext href="https://lmstudio.ai/docs/developer/openai-compat">docs</Ext>).
                  </>
                }
              >
                <div className="btn-row">
                  <input type="text" value={s.ai.base_url} onChange={(e) => patch('ai', { ...s.ai, base_url: e.target.value })} />
                  <button className="link-btn" onClick={() => patch('ai', { ...s.ai, base_url: 'http://localhost:11434/v1' })}>set to Ollama</button>
                  <button className="link-btn" onClick={() => patch('ai', { ...s.ai, base_url: 'http://localhost:1234/v1' })}>set to LM Studio</button>
                </div>
              </Field>
            )}
            {s.ai.provider !== 'local' && (
              <Field
                label="API key"
                help={
                  <>
                    {s.ai.provider === 'anthropic' && <>Create one at <Ext href="https://platform.claude.com/settings/keys">platform.claude.com/settings/keys</Ext> (a Claude Console account, separate from a claude.ai plan). Or leave it empty when this PC already has ANTHROPIC_API_KEY set or is signed in with Anthropic&apos;s <code>ant auth login</code>.</>}
                    {s.ai.provider === 'openai' && <>Create one at <Ext href="https://platform.openai.com/api-keys">platform.openai.com/api-keys</Ext>.</>}
                    {s.ai.provider === 'gemini' && <>Create one at <Ext href="https://aistudio.google.com/app/apikey">aistudio.google.com/app/apikey</Ext>.</>}
                    {' '}It is kept in the secrets file on this PC and sent only to that provider.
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

function TestLine({ url, label, render }: { url: string; label: string; render: (r: Record<string, unknown>) => ReactNode }) {
  const [busy, setBusy] = useState(false)
  const [out, setOut] = useState<Record<string, unknown> | null>(null)
  const run = async () => {
    setBusy(true)
    setOut(null)
    try {
      setOut(await api.post<Record<string, unknown>>(url, {}))
    } catch (e) {
      setOut({ ok: false, error: (e as Error).message })
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="btn-row small" style={{ paddingTop: 6, alignItems: 'center' }}>
      <button className="btn small" onClick={run} disabled={busy}>
        {busy ? 'Checking' : label}
      </button>
      {out && (out.ok ? <span className="ok">{render(out)}</span> : <span className="bad">{String(out.error || 'refused')}</span>)}
    </div>
  )
}

function CapiControls({ saved, save, clientId, reload }: { saved: boolean; save: () => Promise<void>; clientId: string; reload: () => Promise<void> }) {
  const [tick, setTick] = useState(0)
  const st = useFetch<CapiStatus>('/api/capi/status', tick)
  const [msg, setMsg] = useState<{ tone: 'ok' | 'bad' | 'muted'; text: ReactNode } | null>(null)
  const [pasted, setPasted] = useState('')
  const [loginUrl, setLoginUrl] = useState('')
  const [busy, setBusy] = useState('')
  const c = st.data

  // While a login is pending, look again every few seconds so the panel flips to "connected" on its own.
  useEffect(() => {
    if (!c?.login_pending || c.connected) return
    const t = window.setInterval(() => setTick((n) => n + 1), 4000)
    return () => window.clearInterval(t)
  }, [c?.login_pending, c?.connected])

  const run = async (what: string, fn: () => Promise<ReactNode>) => {
    setBusy(what)
    setMsg(null)
    try {
      const text = await fn()
      setMsg({ tone: 'ok', text })
    } catch (e) {
      setMsg({ tone: 'bad', text: (e as Error).message.replace(/^\d{3} /, '') })
    } finally {
      setBusy('')
      setTick((n) => n + 1)
      await reload()
    }
  }

  const connect = () =>
    run('connect', async () => {
      await save()
      const r = await api.get<{ url: string }>('/api/capi/login?open=1')
      setLoginUrl(r.url)
      return (
        <>
          Frontier's login opened in your browser. If it did not, <a href={r.url} target="_blank" rel="noreferrer">open it here</a>. This panel updates itself once the sign-in lands.
        </>
      )
    })
  const paste = () =>
    run('paste', async () => {
      const r = await api.post<{ ok: boolean; customer_id: string }>('/api/capi/paste', { text: pasted })
      setPasted('')
      return `Connected to Frontier as customer F${r.customer_id || '?'}.`
    })
  const pull = () =>
    run('pull', async () => {
      const r = await api.post<CapiStatus['last_result']>('/api/capi/pull', {})
      return `Pulled: ${r.commander || 'profile'}, ${r.ships ?? 0} ships, ${r.credits?.toLocaleString() ?? '?'} Cr${r.market_items ? `, ${r.market_items} market items` : ''}${r.shipyard_ships ? `, ${r.shipyard_ships} ships for sale` : ''}.`
    })
  const disconnect = () =>
    run('disconnect', async () => {
      await api.post('/api/capi/disconnect', {})
      return 'Disconnected. The saved login is gone from this PC; revoke the app at Frontier too if you like.'
    })

  return (
    <>
      <div className="btn-row" style={{ paddingTop: 10 }}>
        <button className="btn" onClick={() => save()}>
          Save
        </button>
        {c?.connected ? (
          <>
            <button className="btn primary" onClick={pull} disabled={busy !== ''}>
              {busy === 'pull' ? 'Pulling' : 'Pull from Frontier now'}
            </button>
            <button className="btn" onClick={disconnect} disabled={busy !== ''}>
              Disconnect
            </button>
          </>
        ) : (
          <button className="btn primary" onClick={connect} disabled={busy !== '' || !clientId.trim()} title={clientId.trim() ? '' : 'Paste the Client ID first'}>
            {busy === 'connect' ? 'Opening' : 'Connect'}
          </button>
        )}
        {saved && <span className="ok small">Saved</span>}
      </div>
      {msg && <p className={`small ${msg.tone}`} style={{ marginTop: 8 }}>{msg.text}</p>}
      {c && (
        <div className="small" style={{ marginTop: 10 }}>
          {c.connected ? (
            <>
              <Badge tone={c.fid_match === false ? 'bad' : 'ok'}>{c.customer_id || 'connected'}</Badge>{' '}
              {c.fid_match === false && <span className="bad">This is not the account in the journal ({c.fid}). Disconnect and sign in with the right one.</span>}
              {c.fid_match === true && <span className="muted">Same account as the journal. </span>}
              {c.fid_match === null && <span className="muted">Journal account not seen yet; start the game once to confirm it is the same account. </span>}
              <span className="muted">Access token {c.token_expires_in > 0 ? `good for ${Math.round(c.token_expires_in / 60)} min, renewed automatically` : 'will be renewed on the next pull'}. The sign-in itself lasts 25 days.</span>
              {c.last_result?.pulled_at ? (
                <span className="muted"> Last pull: {c.last_result.commander}, {c.last_result.ships} ships, {c.last_result.system}{c.last_result.starport ? `, ${c.last_result.starport}` : ''}. Raw JSON in <code>{c.folder}</code>.</span>
              ) : null}
            </>
          ) : (
            <span className="muted">
              Not connected.{c.login_pending ? ' A login is in progress in your browser.' : ''} {c.last_error ? <span className="bad">{c.last_error}</span> : null}
            </span>
          )}
        </div>
      )}
      {!c?.connected && (loginUrl || c?.login_pending) && (
        <Field label="Paste the link the browser ended on" help="Only needed when the GitHub page could not reach the app (another port, another PC, a strict browser). Copy the whole address from the browser's address bar after signing in and paste it here.">
          <div className="btn-row">
            <input type="text" value={pasted} onChange={(e) => setPasted(e.target.value)} placeholder="https://aes256afro.github.io/OpenEliteDangerous/auth/?code=...&state=..." style={{ flex: 1 }} />
            <button className="btn small" onClick={paste} disabled={!pasted.trim() || busy !== ''}>
              Finish sign-in
            </button>
          </div>
        </Field>
      )}
    </>
  )
}
