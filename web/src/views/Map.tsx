import { useEffect, useRef, useState } from 'react'
import { ago, ly, num } from '../format'
import type { CommanderState } from '../types'
import { Badge, Empty, ErrorLine, Ext, useFetch } from '../ui'

interface MapSystem {
  name: string
  coords: number[]
  distance: number
  star: string
  star_type: string
  scoopable: boolean
  allegiance: string
  government: string
  faction: string
  state: string
  population: number
  security: string
  economy: string
  visits: number
  last_visit: string
}
interface Marker {
  kind: 'engineer' | 'material' | 'fleet' | 'sight' | 'here'
  name: string
  system: string
  detail: string
  coords: number[]
  distance: number
  summary?: string
  url?: string
}
interface MapData {
  center: { name: string; coords: number[]; is_here: boolean } | null
  radius: number
  systems: MapSystem[]
  visited: { name: string; coords: number[]; visits: number; last_visit: string }[]
  markers: Marker[]
  route: { name: string; coords: number[]; star: string }[]
  plotted: { system: string; x: number; y: number; z: number; neutron: boolean; waypoint: boolean; done: boolean }[]
  error: string
  offline?: boolean
  offline_info?: { systems: number; built: string } | null
  sights_attribution?: string
}
interface Filters {
  visited: boolean
  engineers: boolean
  materials: boolean
  fleet: boolean
  sights: boolean
  scoopableOnly: boolean
  stems: boolean
}
type Pick = { kind: 'system'; system: MapSystem } | { kind: 'marker'; marker: Marker } | { kind: 'visited'; name: string; coords: number[]; visits: number; last_visit: string }

const RADII = [25, 50, 100]
const KIND_LABEL: Record<Marker['kind'], string> = { engineer: 'Engineer', material: 'Material site', fleet: 'Your ship', sight: 'Sight', here: 'You are here' }

export function MapView({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const center = route[1] ? decodeURIComponent(route[1]) : state.location.system
  const [radius, setRadius] = useState(50)
  const [filters, setFilters] = useState<Filters>({ visited: true, engineers: true, materials: true, fleet: true, sights: true, scoopableOnly: false, stems: true })
  const [pick, setPick] = useState<Pick | null>(null)
  const [query, setQuery] = useState('')
  const data = useFetch<MapData>(center ? `/api/map?center=${encodeURIComponent(center)}&radius=${radius}` : null, 0)
  useEffect(() => setPick(null), [center, radius])

  const markersAt = (name: string) => (data.data?.markers || []).filter((m) => m.system.toLowerCase() === name.toLowerCase() && m.kind !== 'here')

  return (
    <div className="map-wrap">
      <div className="map-stage">
        {data.loading && !data.data && <div className="map-note">Loading systems around {center}…</div>}
        {data.data?.error && <div className="map-note warn">{data.data.error}</div>}
        {data.error && <div className="map-note warn">{data.error}</div>}
        {data.data?.offline && (
          <div className="map-note">
            EDSM did not answer, so this shows the offline copy of the populated bubble{data.data.offline_info?.built ? ` (built ${data.data.offline_info.built.slice(0, 10)})` : ''}. Unpopulated systems are missing.
          </div>
        )}
        {data.data && !data.data.error && <MapCanvas data={data.data} filters={filters} pick={pick} onPick={setPick} />}
        <div className="map-legend small">
          <span><i className="sw star" /> system</span>
          <span><i className="sw scoop" /> scoopable star</span>
          <span><i className="sw visited" /> visited</span>
          <span><i className="sw engineer" /> engineer</span>
          <span><i className="sw material" /> material site</span>
          <span><i className="sw fleet" /> your ship</span>
          <span><i className="sw sight" /> sight</span>
          <span><i className="sw here" /> you</span>
          {data.data && data.data.plotted.length > 1 && (
            <span>
              <i className="sw plotted" /> <a href="#/route">plotted route</a>
            </span>
          )}
          <span className="muted">drag to turn · wheel to zoom · right drag to pan · click a dot</span>
        </div>
      </div>
      <aside className="map-side">
        <form
          className="btn-row"
          onSubmit={(e) => {
            e.preventDefault()
            if (query.trim()) nav(`map/${encodeURIComponent(query.trim())}`)
          }}
        >
          <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Centre on a system…" style={{ flex: 1 }} />
          <button className="btn" type="submit">Go</button>
          {center !== state.location.system && (
            <button className="btn" type="button" onClick={() => nav('map')}>
              Back to me
            </button>
          )}
        </form>
        <div className="btn-row" style={{ marginTop: 10 }}>
          <span className="muted small">Radius</span>
          <div className="seg">
            {RADII.map((r) => (
              <button key={r} className={radius === r ? 'active' : ''} onClick={() => setRadius(r)}>
                {r} ly
              </button>
            ))}
          </div>
        </div>
        <div className="map-filters small">
          {(
            [
              ['visited', 'Visited systems'],
              ['engineers', 'Engineers'],
              ['materials', 'Material sites'],
              ['fleet', 'Your ships'],
              ['sights', 'Sights'],
              ['scoopableOnly', 'Scoopable stars only'],
              ['stems', 'Height lines'],
            ] as [keyof Filters, string][]
          ).map(([k, label]) => (
            <label key={k} className="check">
              <input type="checkbox" checked={filters[k]} onChange={(e) => setFilters((f) => ({ ...f, [k]: e.target.checked }))} /> {label}
            </label>
          ))}
        </div>
        {data.data?.center && (
          <div className="small muted" style={{ marginTop: 10 }}>
            {num(data.data.systems.length)} systems within {radius} ly of <b>{data.data.center.name}</b>
            {data.data.center.is_here ? ' (you are here)' : ''}. {num(data.data.visited.length)} systems visited in your journals.
          </div>
        )}
        <ErrorLine error={data.error} />
        <div className="map-detail">
          {!pick && <Empty>Click a system for its facts, or search above. Engineers and material sites are drawn even when they are outside the radius; sights from EDAstro's catalogue only inside it.</Empty>}
          {pick?.kind === 'system' && <SystemCard s={pick.system} markers={markersAt(pick.system.name)} nav={nav} here={state.location.system} />}
          {pick?.kind === 'marker' && (
            <div className="stack">
              <div>
                <Badge tone="accent">{KIND_LABEL[pick.marker.kind]}</Badge>
                <h2 style={{ margin: '6px 0 0' }}>{pick.marker.name}</h2>
                <div className="muted small">{pick.marker.system}{pick.marker.detail ? ` · ${pick.marker.detail}` : ''}</div>
                <div className="small">{ly(pick.marker.distance)} from the centre</div>
              </div>
              {pick.marker.kind === 'sight' && (
                <div className="small">
                  {pick.marker.summary && <p style={{ margin: '0 0 6px' }}>{pick.marker.summary}</p>}
                  {pick.marker.url && <Ext href={pick.marker.url}>Read it on EDAstro</Ext>}
                  {data.data?.sights_attribution && <div className="faint">{data.data.sights_attribution}</div>}
                </div>
              )}
              <Links name={pick.marker.system} nav={nav} />
              {markersAt(pick.marker.system).length > 1 && <AlsoHere list={markersAt(pick.marker.system)} />}
            </div>
          )}
          {pick?.kind === 'visited' && (
            <div className="stack">
              <div>
                <Badge>visited</Badge>
                <h2 style={{ margin: '6px 0 0' }}>{pick.name}</h2>
                <div className="muted small">{pick.visits} visit{pick.visits === 1 ? '' : 's'}, last {ago(pick.last_visit)}</div>
              </div>
              <Links name={pick.name} nav={nav} />
            </div>
          )}
        </div>
      </aside>
    </div>
  )
}

function SystemCard({ s, markers, nav, here }: { s: MapSystem; markers: Marker[]; nav: (to: string) => void; here: string }) {
  return (
    <div className="stack">
      <div>
        {s.name === here && <Badge tone="ok">you are here</Badge>}
        <h2 style={{ margin: '6px 0 0' }}>{s.name}</h2>
        <div className="muted small">
          {s.star_type || 'star class unknown'}
          {s.scoopable ? ' · scoopable' : s.star_type ? ' · not scoopable' : ''}
        </div>
        <div className="small">{ly(s.distance)} from the centre</div>
      </div>
      <dl className="kv">
        {s.faction && (
          <>
            <dt>Ruled by</dt>
            <dd>
              {s.faction}
              {s.state && s.state !== 'None' ? ` (${s.state})` : ''}
            </dd>
          </>
        )}
        {s.allegiance && (
          <>
            <dt>Allegiance</dt>
            <dd>
              {s.allegiance}
              {s.government ? ` · ${s.government}` : ''}
            </dd>
          </>
        )}
        {s.population > 0 && (
          <>
            <dt>Population</dt>
            <dd>{num(s.population)}</dd>
          </>
        )}
        {s.security && (
          <>
            <dt>Security</dt>
            <dd>
              {s.security}
              {s.economy ? ` · ${s.economy}` : ''}
            </dd>
          </>
        )}
        {s.visits > 0 && (
          <>
            <dt>Visited</dt>
            <dd>
              {s.visits} time{s.visits === 1 ? '' : 's'}, last {ago(s.last_visit)}
            </dd>
          </>
        )}
        {s.population === 0 && !s.faction && (
          <>
            <dt>Status</dt>
            <dd>Unpopulated</dd>
          </>
        )}
      </dl>
      {markers.length > 0 && <AlsoHere list={markers} />}
      {(s.population > 0 || s.faction) && <StoryPeek name={s.name} />}
      <Links name={s.name} nav={nav} />
    </div>
  )
}

interface StoryBrief {
  paragraphs: string[]
  conflicts: { text: string }[]
  warnings: string[]
  options: { title: string }[]
}

// The opening of the This system story, so a picked system reads without leaving the map; the Story button has the rest.
function StoryPeek({ name }: { name: string }) {
  const st = useFetch<StoryBrief>(`/api/system/${encodeURIComponent(name)}/story`, 0)
  if (st.loading && !st.data) return <div className="small muted">Reading the story…</div>
  if (st.error || !st.data) return null
  const lines = [st.data.paragraphs[1], st.data.conflicts[0]?.text, st.data.warnings[0]].filter(Boolean)
  return (
    <div className="small stack" style={{ gap: 4 }}>
      {lines.map((l, i) => (
        <p key={i} style={{ margin: 0 }}>
          {l}
        </p>
      ))}
      {st.data.options.length > 0 && (
        <div>
          <b>You can:</b> {st.data.options.slice(0, 3).map((o) => o.title).join('; ')}
          {st.data.options.length > 3 ? ` and ${st.data.options.length - 3} more` : ''}.
        </div>
      )}
    </div>
  )
}

function AlsoHere({ list }: { list: Marker[] }) {
  return (
    <div className="small">
      <b>Here:</b>
      {list.map((m) => (
        <div key={m.kind + m.name}>
          <Badge tone="accent">{KIND_LABEL[m.kind]}</Badge> {m.name}
          {m.detail && <span className="muted"> · {m.detail}</span>}
          {m.kind === 'sight' && m.url && (
            <>
              {' '}
              · <Ext href={m.url}>EDAstro</Ext>
            </>
          )}
        </div>
      ))}
    </div>
  )
}

function Links({ name, nav }: { name: string; nav: (to: string) => void }) {
  const [copied, setCopied] = useState(false)
  return (
    <div className="btn-row">
      <button className="btn primary small" onClick={() => nav(`system/${encodeURIComponent(name)}`)}>
        Story
      </button>
      <button
        className="btn small"
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(name)
            setCopied(true)
            window.setTimeout(() => setCopied(false), 1500)
          } catch {
            /* clipboard refused */
          }
        }}
        title="Copy the name to paste into the in-game galaxy map search"
      >
        {copied ? 'Copied' : 'Copy name'}
      </button>
      <button className="btn small" onClick={() => nav(`map/${encodeURIComponent(name)}`)}>
        Centre here
      </button>
      <button className="btn small" onClick={() => nav(`route/${encodeURIComponent(name)}`)}>
        Route here
      </button>
      <Ext href={`https://www.edsm.net/en/system?systemName=${encodeURIComponent(name)}`}>EDSM</Ext>
      <Ext href={`https://inara.cz/elite/starsystem/?search=${encodeURIComponent(name)}`}>Inara</Ext>
      <Ext href={`https://spansh.co.uk/search/${encodeURIComponent(name)}`}>Spansh</Ext>
      <Ext href={`https://signals.canonn.tech/?system=${encodeURIComponent(name)}`}>Canonn</Ext>
    </div>
  )
}

/* ---------------------------------------------------------------- three.js scene */

let dotTexture: import('three').Texture | null = null
function dot(THREE: typeof import('three')): import('three').Texture {
  if (dotTexture) return dotTexture
  const c = document.createElement('canvas')
  c.width = c.height = 64
  const g = c.getContext('2d')!
  const grad = g.createRadialGradient(32, 32, 0, 32, 32, 32)
  grad.addColorStop(0, 'rgba(255,255,255,1)')
  grad.addColorStop(0.55, 'rgba(255,255,255,1)')
  grad.addColorStop(0.7, 'rgba(255,255,255,0.35)')
  grad.addColorStop(1, 'rgba(255,255,255,0)')
  g.fillStyle = grad
  g.fillRect(0, 0, 64, 64)
  dotTexture = new THREE.CanvasTexture(c)
  return dotTexture
}

function cssVar(name: string, fallback: string): string {
  const v = getComputedStyle(document.body).getPropertyValue(name).trim()
  return v || fallback
}

const MARKER_COLORS: Record<Marker['kind'], string> = { engineer: '#e6a23c', material: '#58b368', fleet: '#4ea1ff', sight: '#c39bff', here: '#ffffff' }

function MapCanvas({ data, filters, pick, onPick }: { data: MapData; filters: Filters; pick: Pick | null; onPick: (p: Pick | null) => void }) {
  const host = useRef<HTMLDivElement>(null)
  const sceneRef = useRef<Record<string, unknown> | null>(null)
  const [ready, setReady] = useState(false)

  // Build the renderer once.
  useEffect(() => {
    let alive = true
    let frame = 0
    let cleanup: (() => void) | null = null
    ;(async () => {
      const THREE = await import('three')
      const { OrbitControls } = await import('three/examples/jsm/controls/OrbitControls.js')
      const { CSS2DRenderer, CSS2DObject } = await import('three/examples/jsm/renderers/CSS2DRenderer.js')
      if (!alive || !host.current) return
      const el = host.current
      const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))
      renderer.setSize(el.clientWidth, el.clientHeight)
      el.appendChild(renderer.domElement)
      const labels = new CSS2DRenderer()
      labels.setSize(el.clientWidth, el.clientHeight)
      labels.domElement.className = 'map-labels'
      el.appendChild(labels.domElement)
      const scene = new THREE.Scene()
      const camera = new THREE.PerspectiveCamera(55, el.clientWidth / el.clientHeight, 0.1, 5000)
      camera.position.set(0, 40, 70)
      const controls = new OrbitControls(camera, renderer.domElement)
      controls.enableDamping = true
      controls.dampingFactor = 0.08
      const group = new THREE.Group()
      scene.add(group)
      const onResize = () => {
        renderer.setSize(el.clientWidth, el.clientHeight)
        labels.setSize(el.clientWidth, el.clientHeight)
        camera.aspect = el.clientWidth / el.clientHeight
        camera.updateProjectionMatrix()
      }
      const ro = new ResizeObserver(onResize)
      ro.observe(el)
      const loop = () => {
        frame = requestAnimationFrame(loop)
        controls.update()
        renderer.render(scene, camera)
        labels.render(scene, camera)
      }
      loop()
      sceneRef.current = { THREE, scene, camera, renderer, controls, group, el, CSS2DObject }
      setReady(true)
      cleanup = () => {
        cancelAnimationFrame(frame)
        ro.disconnect()
        controls.dispose()
        renderer.dispose()
        el.innerHTML = ''
      }
    })()
    return () => {
      alive = false
      cleanup?.()
      sceneRef.current = null
    }
  }, [])

  // Rebuild the point clouds when the data or the filters change.
  useEffect(() => {
    const ctx = sceneRef.current
    if (!ready || !ctx || !data.center) return
    const THREE = ctx.THREE as typeof import('three')
    const group = ctx.group as import('three').Group
    const camera = ctx.camera as import('three').PerspectiveCamera
    const controls = ctx.controls as import('three/examples/jsm/controls/OrbitControls.js').OrbitControls
    const renderer = ctx.renderer as import('three').WebGLRenderer
    group.clear()
    const c = data.center.coords
    const rel = (p: number[]) => new THREE.Vector3(p[0] - c[0], p[1] - c[1], p[2] - c[2])
    const accent = new THREE.Color(cssVar('--accent', '#ff8c1a'))
    const starCol = new THREE.Color(cssVar('--muted', '#9aa0a6'))
    const scoopCol = new THREE.Color('#ffd166')
    const visitedCol = new THREE.Color(cssVar('--text', '#e8e8e8'))

    // Grid at the centre's height for depth.
    const grid = new THREE.GridHelper(data.radius * 2, 10, new THREE.Color(cssVar('--line2', '#333')), new THREE.Color(cssVar('--line', '#222')))
    ;(grid.material as import('three').Material).transparent = true
    ;(grid.material as import('three').Material).opacity = 0.35
    group.add(grid)

    const pickables: { points: import('three').Points; items: Pick[] }[] = []

    // Systems around the centre.
    const systems = data.systems.filter((s) => !filters.scoopableOnly || s.scoopable)
    if (systems.length) {
      const pos = new Float32Array(systems.length * 3)
      const col = new Float32Array(systems.length * 3)
      const stems: number[] = []
      systems.forEach((s, i) => {
        const v = rel(s.coords)
        pos.set([v.x, v.y, v.z], i * 3)
        const cc = s.scoopable ? scoopCol : starCol
        col.set([cc.r, cc.g, cc.b], i * 3)
        if (filters.stems) stems.push(v.x, v.y, v.z, v.x, 0, v.z)
      })
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
      g.setAttribute('color', new THREE.BufferAttribute(col, 3))
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 1.3, vertexColors: true, sizeAttenuation: true, transparent: true, opacity: 0.95, map: dot(THREE), alphaTest: 0.2, depthWrite: false }))
      group.add(pts)
      pickables.push({ points: pts, items: systems.map((s) => ({ kind: 'system', system: s })) })
      if (stems.length) {
        const sg = new THREE.BufferGeometry()
        sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(stems), 3))
        group.add(new THREE.LineSegments(sg, new THREE.LineBasicMaterial({ color: starCol, transparent: true, opacity: 0.12 })))
      }
    }

    // Visited systems (the whole history), small and bright.
    if (filters.visited && data.visited.length) {
      const inSphere = new Set(systems.map((s) => s.name.toLowerCase()))
      const vis = data.visited.filter((v) => !inSphere.has(v.name.toLowerCase()) && v.coords.length === 3)
      const pos = new Float32Array(vis.length * 3)
      vis.forEach((v, i) => {
        const p = rel(v.coords)
        pos.set([p.x, p.y, p.z], i * 3)
      })
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 1.0, color: visitedCol, sizeAttenuation: true, transparent: true, opacity: 0.8, map: dot(THREE), alphaTest: 0.2, depthWrite: false }))
      group.add(pts)
      pickables.push({ points: pts, items: vis.map((v) => ({ kind: 'visited', ...v })) })
      // Visited systems inside the sphere get a ring so they read as visited.
      const ringed = systems.filter((s) => s.visits > 0)
      if (ringed.length) {
        const rp = new Float32Array(ringed.length * 3)
        ringed.forEach((s, i) => {
          const p = rel(s.coords)
          rp.set([p.x, p.y, p.z], i * 3)
        })
        const rg = new THREE.BufferGeometry()
        rg.setAttribute('position', new THREE.BufferAttribute(rp, 3))
        group.add(new THREE.Points(rg, new THREE.PointsMaterial({ size: 2.4, color: visitedCol, sizeAttenuation: true, transparent: true, opacity: 0.25, map: dot(THREE), alphaTest: 0.05, depthWrite: false })))
      }
    }

    // Markers with labels.
    const { CSS2DObject } = ctx as unknown as { CSS2DObject?: typeof import('three/examples/jsm/renderers/CSS2DRenderer.js').CSS2DObject }
    const markers = data.markers.filter((m) => (m.kind === 'engineer' && filters.engineers) || (m.kind === 'material' && filters.materials) || (m.kind === 'fleet' && filters.fleet) || (m.kind === 'sight' && filters.sights) || m.kind === 'here')
    if (markers.length) {
      const pos = new Float32Array(markers.length * 3)
      const col = new Float32Array(markers.length * 3)
      const stems: number[] = []
      markers.forEach((m, i) => {
        const p = rel(m.coords)
        pos.set([p.x, p.y, p.z], i * 3)
        const cc = new THREE.Color(MARKER_COLORS[m.kind])
        col.set([cc.r, cc.g, cc.b], i * 3)
        stems.push(p.x, p.y, p.z, p.x, 0, p.z)
      })
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
      g.setAttribute('color', new THREE.BufferAttribute(col, 3))
      const pts = new THREE.Points(g, new THREE.PointsMaterial({ size: 2.8, vertexColors: true, sizeAttenuation: true, transparent: true, map: dot(THREE), alphaTest: 0.2, depthWrite: false }))
      group.add(pts)
      pickables.push({ points: pts, items: markers.map((m) => ({ kind: 'marker', marker: m })) })
      const sg = new THREE.BufferGeometry()
      sg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(stems), 3))
      group.add(new THREE.LineSegments(sg, new THREE.LineBasicMaterial({ color: accent, transparent: true, opacity: 0.25 })))
      if (CSS2DObject) {
        const seen = new Set<string>()
        for (const m of markers) {
          const key = m.system.toLowerCase()
          if (seen.has(key) && m.kind !== 'here') continue
          seen.add(key)
          const div = document.createElement('div')
          div.className = `map-label ${m.kind}`
          div.textContent = m.kind === 'here' ? `${m.system} (you)` : m.kind === 'fleet' || m.kind === 'engineer' ? `${m.name} · ${m.system}` : m.kind === 'sight' ? m.name : m.system
          const label = new CSS2DObject(div)
          const p = rel(m.coords)
          label.position.set(p.x, p.y + 0.8, p.z)
          group.add(label)
        }
      }
    }

    // Plotted route.
    if (data.route.length > 1) {
      const pts = data.route.map((r) => rel(r.coords))
      const g = new THREE.BufferGeometry().setFromPoints(pts)
      group.add(new THREE.Line(g, new THREE.LineBasicMaterial({ color: accent, linewidth: 2 })))
      const last = pts[pts.length - 1]
      const end = new THREE.Mesh(new THREE.SphereGeometry(0.6, 12, 12), new THREE.MeshBasicMaterial({ color: accent }))
      end.position.copy(last)
      group.add(end)
    }

    // Route plotted in the app (Spansh). Jumps already made are dimmed; neutron stars get a dot.
    if (data.plotted.length > 1) {
      const pts = data.plotted.map((p) => rel([p.x, p.y, p.z]))
      const split = Math.max(0, data.plotted.findIndex((p) => !p.done) - 1)
      if (split > 0) group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts.slice(0, split + 1)), new THREE.LineBasicMaterial({ color: '#4ea1ff', transparent: true, opacity: 0.35 })))
      group.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts.slice(split)), new THREE.LineBasicMaterial({ color: '#4ea1ff' })))
      const stops = data.plotted.map((p, i) => ({ p, v: pts[i] })).filter(({ p }) => p.waypoint || p.neutron)
      const pos = new Float32Array(stops.length * 3)
      stops.forEach(({ v }, i) => pos.set([v.x, v.y, v.z], i * 3))
      const g = new THREE.BufferGeometry()
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
      group.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 1.6, color: '#4ea1ff', sizeAttenuation: true, transparent: true, map: dot(THREE), alphaTest: 0.2, depthWrite: false })))
      if (CSS2DObject) {
        const end = data.plotted[data.plotted.length - 1]
        const div = document.createElement('div')
        div.className = 'map-label route'
        div.textContent = `${end.system} (route end)`
        const label = new CSS2DObject(div)
        label.position.set(pts[pts.length - 1].x, pts[pts.length - 1].y + 0.8, pts[pts.length - 1].z)
        group.add(label)
      }
    }

    // The centre.
    const centre = new THREE.Mesh(new THREE.SphereGeometry(0.5, 16, 16), new THREE.MeshBasicMaterial({ color: data.center.is_here ? '#ffffff' : accent }))
    group.add(centre)
    const ring = new THREE.Mesh(new THREE.RingGeometry(1.2, 1.4, 48), new THREE.MeshBasicMaterial({ color: data.center.is_here ? '#ffffff' : accent, side: THREE.DoubleSide, transparent: true, opacity: 0.8 }))
    ring.rotation.x = Math.PI / 2
    group.add(ring)

    // Selected system highlight.
    if (pick) {
      const p = pick.kind === 'system' ? pick.system.coords : pick.kind === 'marker' ? pick.marker.coords : pick.coords
      const v = rel(p)
      const hl = new THREE.Mesh(new THREE.RingGeometry(0.9, 1.1, 32), new THREE.MeshBasicMaterial({ color: accent, side: THREE.DoubleSide }))
      hl.position.copy(v)
      hl.lookAt(camera.position)
      group.add(hl)
    }

    controls.target.set(0, 0, 0)
    const dist = Math.max(20, data.radius * 1.3)
    if (camera.position.length() > dist * 3 || camera.position.length() < 5) camera.position.set(0, dist * 0.6, dist)

    // Click to pick.
    const ray = new THREE.Raycaster()
    ray.params.Points = { threshold: Math.max(0.6, data.radius * 0.012) }
    const mouse = new THREE.Vector2()
    let down: [number, number] | null = null
    const onDown = (e: PointerEvent) => {
      down = [e.clientX, e.clientY]
    }
    const onUp = (e: PointerEvent) => {
      if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 4) return
      const r = renderer.domElement.getBoundingClientRect()
      mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1)
      ray.setFromCamera(mouse, camera)
      let best: { d: number; item: Pick } | null = null
      for (const pk of pickables) {
        const hits = ray.intersectObject(pk.points)
        for (const h of hits) {
          if (h.index == null) continue
          const d = h.distanceToRay ?? h.distance
          if (!best || d < best.d) best = { d, item: pk.items[h.index] }
        }
      }
      onPick(best ? best.item : null)
    }
    renderer.domElement.addEventListener('pointerdown', onDown)
    renderer.domElement.addEventListener('pointerup', onUp)
    return () => {
      renderer.domElement.removeEventListener('pointerdown', onDown)
      renderer.domElement.removeEventListener('pointerup', onUp)
    }
  }, [ready, data, filters, pick, onPick])

  return <div ref={host} className="map-canvas" />
}
