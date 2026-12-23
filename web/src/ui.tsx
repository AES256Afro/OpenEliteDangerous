import { useCallback, useEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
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

/** A surface gravity, colored by the steps of kb/hazards.yaml (1, 1.5 and 2.5 g). */
export function Grav({ g }: { g: number }) {
  const tone = g >= 2.5 ? 'bad' : g >= 1 ? 'warn' : ''
  const title = g >= 4 ? 'Extreme landing' : g >= 2.5 ? 'Dangerous landing' : g >= 1.5 ? 'Hard landing' : g >= 1 ? 'Land with caution' : undefined
  return (
    <span className={tone} title={title}>
      {g} g
    </span>
  )
}

export function Bar({ value, max, tone }: { value: number; max: number; tone?: 'ok' | 'warn' }) {
  const w = max > 0 ? Math.min(100, Math.max(0, (value / max) * 100)) : 0
  return (
    <div className={`bar ${tone || ''}`}>
      <i style={{ width: `${w}%` }} />
    </div>
  )
}

/** A one-series trend line: muted line, accent dot on the latest reading, nearest reading on hover. */
export function Spark({ points, label, fmt, minRange = 0, width = 96, height = 24 }: {
  points: [number, number][]
  label: string
  fmt: (p: [number, number]) => string
  minRange?: number
  width?: number
  height?: number
}) {
  const [hover, setHover] = useState<number | null>(null)
  if (points.length < 2) return null
  const pad = 3
  const x0 = points[0][0]
  const x1 = points[points.length - 1][0]
  let lo = Math.min(...points.map((p) => p[1]))
  let hi = Math.max(...points.map((p) => p[1]))
  // A floor on the vertical range keeps small wobbles from filling the whole height.
  if (hi - lo < minRange) {
    const mid = (hi + lo) / 2
    lo = mid - minRange / 2
    hi = mid + minRange / 2
  }
  const sx = (t: number) => pad + ((t - x0) / (x1 - x0 || 1)) * (width - 2 * pad)
  const sy = (v: number) => height - pad - ((v - lo) / (hi - lo || 1)) * (height - 2 * pad)
  const d = points.map((p, i) => `${i ? 'L' : 'M'}${sx(p[0]).toFixed(1)},${sy(p[1]).toFixed(1)}`).join(' ')
  const last = points[points.length - 1]
  const h = hover === null ? null : points[hover]
  const move = (e: React.MouseEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect()
    const t = x0 + ((e.clientX - r.left - pad) / Math.max(1, r.width - 2 * pad)) * (x1 - x0)
    let best = 0
    points.forEach((p, i) => {
      if (Math.abs(p[0] - t) < Math.abs(points[best][0] - t)) best = i
    })
    setHover(best)
  }
  return (
    <span className="spark">
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`} role="img" aria-label={label} onMouseMove={move} onMouseLeave={() => setHover(null)}>
        {h && <line x1={sx(h[0])} x2={sx(h[0])} y1={0} y2={height} stroke="var(--line2)" strokeWidth={1} />}
        <path d={d} fill="none" stroke="var(--muted)" strokeWidth={1.5} strokeLinejoin="round" strokeLinecap="round" />
        <circle cx={sx(last[0])} cy={sy(last[1])} r={2.5} fill="var(--accent)" />
        {h && <circle cx={sx(h[0])} cy={sy(h[1])} r={3} fill="var(--text)" stroke="var(--panel)" strokeWidth={1.5} />}
      </svg>
      {h && <span className="spark-tip">{fmt(h)}</span>}
    </span>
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

interface OpenInProps {
  system?: string
  station?: string
  marketId?: number | null
  id64?: number | null
  faction?: string
}

/** The pages other sites keep for a system, station or faction; patterns in docs/sweeps/2-websites.md. */
export function openInLinks({ system, station, marketId, id64, faction }: OpenInProps): [string, string][] {
  const e = encodeURIComponent
  const out: [string, string][] = []
  if (station && system) out.push(['Station on Inara', `https://inara.cz/elite/station/?search=${e(`${station} [${system}]`)}`])
  if (marketId) out.push(['Station on Spansh', `https://spansh.co.uk/station/${marketId}`])
  if (faction) out.push(['Faction on Inara', `https://inara.cz/elite/minorfaction/?search=${e(faction)}`])
  if (system) {
    out.push(['System on Inara', `https://inara.cz/elite/starsystem/?search=${e(system)}`])
    out.push(['System on EDSM', `https://www.edsm.net/en/system?systemName=${e(system)}`])
    out.push(['System on Spansh', id64 ? `https://spansh.co.uk/system/${id64}` : `https://spansh.co.uk/search/${e(system)}`])
    out.push(['Signals on Canonn', `https://signals.canonn.tech/?system=${e(system)}`])
  }
  return out
}

/** A small "open in" menu. The menu is portalled to the body so a scrolling table cannot clip it. */
export function OpenIn(props: OpenInProps & { label?: string }) {
  const [at, setAt] = useState<{ x: number; y: number } | null>(null)
  const [copied, setCopied] = useState(false)
  const button = useRef<HTMLButtonElement>(null)
  const menu = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!at) return
    const away = (ev: Event) => {
      const t = ev.target as Node
      if (!menu.current?.contains(t) && !button.current?.contains(t)) setAt(null)
    }
    const close = () => setAt(null)
    document.addEventListener('mousedown', away)
    window.addEventListener('scroll', close, true)
    window.addEventListener('resize', close)
    return () => {
      document.removeEventListener('mousedown', away)
      window.removeEventListener('scroll', close, true)
      window.removeEventListener('resize', close)
    }
  }, [at])
  const links = openInLinks(props)
  if (!links.length) return null
  const name = props.system || props.station || props.faction || ''
  return (
    <>
      <button
        ref={button}
        type="button"
        className="link-btn plot-it"
        aria-expanded={!!at}
        title="Open on Inara, EDSM, Spansh or Canonn, or copy the name for the galaxy map"
        onClick={(e) => {
          e.stopPropagation()
          const r = e.currentTarget.getBoundingClientRect()
          setAt(at ? null : { x: Math.max(8, Math.min(r.left, window.innerWidth - 200)), y: r.bottom + 4 })
        }}
      >
        {props.label || 'open in'}
      </button>
      {at &&
        createPortal(
          <div ref={menu} className="open-in" style={{ left: at.x, top: at.y }} role="menu">
            {links.map(([label, href]) => (
              <a key={href} href={href} target="_blank" rel="noreferrer noopener" role="menuitem" onClick={() => setAt(null)}>
                {label}
              </a>
            ))}
            {name && (
              <button
                type="button"
                role="menuitem"
                onClick={async () => {
                  try {
                    await navigator.clipboard.writeText(name)
                    setCopied(true)
                    window.setTimeout(() => (setCopied(false), setAt(null)), 900)
                  } catch {
                    /* clipboard refused */
                  }
                }}
              >
                {copied ? 'Copied' : `Copy "${name.length > 28 ? name.slice(0, 27) + '…' : name}"`}
              </button>
            )}
          </div>,
          document.body,
        )}
    </>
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
