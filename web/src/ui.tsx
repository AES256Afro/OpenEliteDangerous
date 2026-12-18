import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { api } from './api'

/** GET a JSON url; refetches when `version` changes. */
export function useFetch<T>(url: string | null, version = 0) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const reload = useCallback(async () => {
    if (!url) return
    setLoading(true)
    try {
      setData(await api.get<T>(url))
      setError('')
    } catch (e) {
      setError(String(e))
    } finally {
      setLoading(false)
    }
  }, [url])
  useEffect(() => {
    void reload()
  }, [reload, version])
  return { data, error, loading, reload }
}

export function useRoute(): [string[], (to: string) => void] {
  const [hash, setHash] = useState(window.location.hash)
  useEffect(() => {
    const f = () => setHash(window.location.hash)
    window.addEventListener('hashchange', f)
    return () => window.removeEventListener('hashchange', f)
  }, [])
  const nav = useCallback((to: string) => {
    window.location.hash = '#/' + to.replace(/^#?\/?/, '')
  }, [])
  const parts = hash.replace(/^#\/?/, '').split('/').filter(Boolean)
  return [parts.length ? parts : ['tonight'], nav]
}

export function Panel({ title, actions, children, tight, className }: { title?: ReactNode; actions?: ReactNode; children: ReactNode; tight?: boolean; className?: string }) {
  return (
    <section className={`panel ${className || ''}`}>
      {(title || actions) && (
        <div className="ph">
          <h2>{title}</h2>
          {actions && <div className="actions">{actions}</div>}
        </div>
      )}
      <div className={`pb ${tight ? 'tight' : ''}`}>{children}</div>
    </section>
  )
}

export function KV({ rows }: { rows: [ReactNode, ReactNode][] }) {
  return (
    <dl className="kv">
      {rows.map(([k, v], i) => (
        <KVRow key={i} k={k} v={v} />
      ))}
    </dl>
  )
}

function KVRow({ k, v }: { k: ReactNode; v: ReactNode }) {
  return (
    <>
      <dt>{k}</dt>
      <dd>{v}</dd>
    </>
  )
}

export function Badge({ children, tone }: { children: ReactNode; tone?: 'ok' | 'warn' | 'bad' | 'accent' }) {
  return <span className={`badge ${tone || ''}`}>{children}</span>
}

export function Bar({ value, max, tone }: { value: number; max: number; tone?: 'ok' | 'warn' }) {
  const w = max > 0 ? Math.min(100, Math.max(0, (value / max) * 100)) : 0
  return (
    <div className={`bar ${tone || ''}`}>
      <i style={{ width: `${w}%` }} />
    </div>
  )
}

export function Empty({ children }: { children: ReactNode }) {
  return <div className="empty">{children}</div>
}

export function Tabs<T extends string>({ tabs, value, onChange }: { tabs: { key: T; label: string; count?: number }[]; value: T; onChange: (k: T) => void }) {
  return (
    <div className="tabs">
      {tabs.map((t) => (
        <button key={t.key} className={t.key === value ? 'active' : ''} onClick={() => onChange(t.key)}>
          {t.label}
          {t.count != null && <span className="faint mono"> {t.count}</span>}
        </button>
      ))}
    </div>
  )
}

export function Ext({ href, children }: { href: string; children: ReactNode }) {
  return (
    <a href={href} target="_blank" rel="noreferrer noopener">
      {children}
    </a>
  )
}

// A link to the Route page with this system as the destination. Hidden for the system you are in.
export function PlotIt({ system, here, children }: { system: string; here?: string; children?: ReactNode }) {
  if (!system || (here && system.toLowerCase() === here.toLowerCase())) return null
  return (
    <a className="plot-it" href={`#/route/${encodeURIComponent(system)}`} onClick={(e) => e.stopPropagation()} title={`Plot a route to ${system} with Spansh`}>
      {children || 'plot route'}
    </a>
  )
}

export function Stat({ value, label }: { value: ReactNode; label: string }) {
  return (
    <div className="stat">
      <div className="v">{value}</div>
      <div className="l">{label}</div>
    </div>
  )
}

export function ErrorLine({ error }: { error: string }) {
  if (!error) return null
  return <p className="bad small">Could not load: {error}</p>
}
