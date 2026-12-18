import { useCallback, useEffect, useRef, useState } from 'react'
import type { Alert, CommanderState, JournalStatus, SettingsResponse } from './types'

async function json<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, { ...init, headers: { 'content-type': 'application/json', ...(init?.headers || {}) } })
  if (!r.ok) {
    let detail = r.statusText
    try {
      const body = await r.json()
      const d = body.detail || body.error || detail
      detail = typeof d === 'string' ? d : JSON.stringify(d)
    } catch {
      /* plain error */
    }
    throw new Error(`${r.status} ${detail}`)
  }
  return r.json() as Promise<T>
}

export const api = {
  state: () => json<CommanderState>('/api/state'),
  statistics: () => json<Record<string, Record<string, number>>>('/api/state/statistics'),
  journal: () => json<JournalStatus>('/api/journal'),
  rescan: () => json<{ ok: boolean }>('/api/journal/rescan', { method: 'POST' }),
  settings: () => json<SettingsResponse>('/api/settings'),
  saveSettings: (patch: Record<string, unknown>) =>
    json<{ ok: boolean }>('/api/settings', { method: 'PUT', body: JSON.stringify(patch) }),
  saveSecrets: (patch: Record<string, string>) =>
    json<{ ok: boolean }>('/api/secrets', { method: 'PUT', body: JSON.stringify(patch) }),
  get: <T,>(url: string) => json<T>(url),
  post: <T,>(url: string, body: unknown) => json<T>(url, { method: 'POST', body: JSON.stringify(body) }),
  del: <T,>(url: string) => json<T>(url, { method: 'DELETE' }),
}

export interface LiveEvent {
  type: string
  event?: Record<string, unknown> & { event: string; timestamp: string }
  version?: number
  reason?: string
  alert?: Alert
}

/** The commander state, refreshed whenever the server says it changed. */
export function useCommanderState() {
  const [state, setState] = useState<CommanderState | null>(null)
  const [error, setError] = useState('')
  const [connected, setConnected] = useState(false)
  const [lastEvent, setLastEvent] = useState<LiveEvent['event'] | null>(null)
  const pending = useRef(false)
  const listeners = useRef(new Set<(e: LiveEvent) => void>())

  const refresh = useCallback(async () => {
    if (pending.current) return
    pending.current = true
    try {
      setState(await api.state())
      setError('')
    } catch (e) {
      setError(String(e))
    } finally {
      pending.current = false
    }
  }, [])

  useEffect(() => {
    void refresh()
    let es: EventSource | null = null
    let timer: number | undefined
    let closed = false
    const open = () => {
      es = new EventSource('/api/events')
      es.onopen = () => setConnected(true)
      es.addEventListener('state', () => {
        // Coalesce bursts: one fetch per 300 ms at most.
        if (timer) return
        timer = window.setTimeout(() => {
          timer = undefined
          void refresh()
        }, 300)
      })
      es.addEventListener('journal', (m) => {
        const msg = JSON.parse((m as MessageEvent).data) as LiveEvent
        if (msg.event) setLastEvent(msg.event)
        listeners.current.forEach((fn) => fn(msg))
      })
      es.addEventListener('alert', (m) => {
        const msg = JSON.parse((m as MessageEvent).data) as LiveEvent
        listeners.current.forEach((fn) => fn(msg))
      })
      es.onerror = () => {
        setConnected(false)
        es?.close()
        if (!closed) window.setTimeout(open, 2000)
      }
    }
    open()
    return () => {
      closed = true
      es?.close()
      if (timer) window.clearTimeout(timer)
    }
  }, [refresh])

  const subscribe = useCallback((fn: (e: LiveEvent) => void) => {
    listeners.current.add(fn)
    return () => {
      listeners.current.delete(fn)
    }
  }, [])

  return { state, error, connected, lastEvent, refresh, subscribe }
}
