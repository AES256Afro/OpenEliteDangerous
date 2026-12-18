import { useState } from 'react'
import { api } from '../api'
import { num } from '../format'
import type { AssistantReply, AssistantView, SettingsResponse } from '../types'
import { Badge, Empty, ErrorLine, Panel, useFetch } from '../ui'

const PROVIDERS: Record<string, string> = { anthropic: 'Claude', openai: 'OpenAI', gemini: 'Gemini', local: 'a local server' }

// Outside the component so the conversation survives a visit to another page.
let kept: AssistantReply[] = []

export function Ask({ settings, reloadSettings }: { settings: SettingsResponse | null; reloadSettings: () => Promise<void> }) {
  const view = useFetch<AssistantView>('/api/assistant')
  const [turns, setTurns] = useState<AssistantReply[]>(kept)
  const [q, setQ] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const v = view.data

  const send = async () => {
    const question = q.trim()
    if (!question || busy) return
    setBusy(true)
    setErr('')
    try {
      const r = await api.post<AssistantReply>('/api/assistant/ask', { question, history: turns.map((t) => ({ user: t.user, assistant: t.answer })) })
      kept = [...turns, r]
      setTurns(kept)
      setQ('')
    } catch (e) {
      setErr(String(e instanceof Error ? e.message : e).replace(/^502 /, ''))
    } finally {
      setBusy(false)
    }
  }

  const toggle = async (key: string, on: boolean) => {
    if (!settings || !v) return
    const chosen = on ? [...v.chosen, key] : v.chosen.filter((k) => k !== key)
    await api.saveSettings({ ai: { ...settings.settings.ai, sections: chosen } })
    await reloadSettings()
    await view.reload()
  }

  return (
    <div className="stack">
      <div>
        <h1>Ask</h1>
        <p className="sub">Questions about your commander, answered by the model you picked in Settings from the app&apos;s own summary of your state. Everything else in the app works without this.</p>
      </div>
      <ErrorLine error={view.error} />
      {v && !v.ready && (
        <Panel title="Turn it on">
          <p className="small">
            Pick a provider in <a href="#/settings">Settings &gt; Assistant</a>: Claude, OpenAI or Gemini with your own API key, or a model running on this PC through Ollama or LM Studio (no key, nothing leaves the PC). Each question then sends the summary shown below plus your question, and nothing else.
          </p>
        </Panel>
      )}
      {v?.ready && (
        <Panel
          title={`Conversation with ${PROVIDERS[v.provider] || v.provider}`}
          actions={
            <div className="btn-row">
              {v.model && <Badge>{v.model}</Badge>}
              {turns.length > 0 && (
                <button
                  className="link-btn"
                  onClick={() => {
                    kept = []
                    setTurns([])
                  }}
                >
                  new conversation
                </button>
              )}
            </div>
          }
        >
          {turns.length === 0 && <Empty>Ask what to do tonight, how to fit a ship for an activity, or what a mission needs. The model sees the summary below, not the game.</Empty>}
          <div className="ask-turns">
            {turns.map((t, i) => (
              <div key={i} className="ask-turn">
                <div className="ask-q">{t.question}</div>
                <div className="ask-a">{t.answer || <span className="muted">(an empty answer)</span>}</div>
                <div className="faint small">
                  {t.model} · {t.seconds} s{t.usage.input != null ? ` · ${num(t.usage.input)} tokens in, ${num(t.usage.output ?? 0)} out` : ''}
                  {t.usage.cached ? `, ${num(t.usage.cached)} from the cache` : ''}
                  {t.truncated && ' · cut off at the length limit'}
                </div>
                <details className="small">
                  <summary>What was sent with this question</summary>
                  <pre className="ask-sent">{t.user}</pre>
                </details>
              </div>
            ))}
          </div>
          <div className="ask-box">
            <textarea
              rows={3}
              value={q}
              placeholder="Ask about your ship, missions, materials or what to do next. Ctrl+Enter sends."
              onChange={(e) => setQ(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) void send()
              }}
            />
            <div className="btn-row">
              <button className="btn primary" disabled={busy || !q.trim()} onClick={() => void send()}>
                {busy ? 'Waiting for the answer' : 'Ask'}
              </button>
              {err && <span className="small bad">{err}</span>}
            </div>
          </div>
        </Panel>
      )}
      {v && (
        <Panel title="What goes with each question" actions={<Badge>about {num(v.tokens)} tokens</Badge>}>
          <p className="small muted">
            Only these summaries, written by the app from the journal, and your question. Never journal files, screenshots, your commander name, friends or chat: Frontier&apos;s EULA bars feeding the game itself to AI tools. Untick a part to keep it on this PC.
          </p>
          {v.sections.map((s) => {
            const on = v.chosen.includes(s.key)
            return (
              <div key={s.key} className="ask-section">
                <label className="check">
                  <input type="checkbox" checked={on} onChange={(e) => void toggle(s.key, e.target.checked)} /> {s.label}
                </label>
                {on && <pre className="ask-sent">{s.text}</pre>}
              </div>
            )
          })}
        </Panel>
      )}
    </div>
  )
}
