import { useEffect, useState } from 'react'
import { api } from '../api'
import { ago, cr } from '../format'
import type { BuildCompare, CommanderState, CompareRow, LoadoutExport, LoadoutsSummary, SavedBuild } from '../types'
import { Badge, Empty, ErrorLine, Ext, KV, Panel, Tabs, useFetch } from '../ui'
import { Builder } from './Builder'
import { blueprintName } from './Ships'

const TIER_TONE: Record<string, 'ok' | 'warn' | 'bad' | 'accent' | undefined> = { meta: 'accent', comfort: 'ok', mid: undefined, budget: undefined }

function short(n: number | null | undefined): string {
  if (n == null || !n) return ''
  if (n >= 1e9) return `${(n / 1e9).toFixed(2)} B Cr`
  if (n >= 1e6) return `${(n / 1e6).toFixed(1)} M Cr`
  return cr(n)
}

type Tab = 'build' | 'compare' | 'export' | 'fits'

export function Loadouts({ state, route, nav }: { state: CommanderState; route: string[]; nav: (to: string) => void }) {
  const tab = (route[1] as Tab) || 'build'
  const arg = route[2] ? decodeURIComponent(route[2]) : ''
  const [version, setVersion] = useState(0)
  const d = useFetch<LoadoutsSummary>('/api/loadouts', state.version + version)
  const s = d.data
  return (
    <div className="stack">
      <div>
        <h1>Loadouts</h1>
        <p className="sub">
          Build a fit here from one of your ships or a stock hull and see its jump range, power, shield and price as you go. Bring a build in from Coriolis, EDSY or Inara and see what your ship is missing. Send a ship of yours out to either site. Or start from a suggested fit for what you want to do.
        </p>
      </div>
      <ErrorLine error={d.error} />
      <Tabs<Tab>
        tabs={[
          { key: 'build', label: 'Build' },
          { key: 'compare', label: 'Compare a build', count: s?.builds.length || undefined },
          { key: 'export', label: 'Send a ship to a builder' },
          { key: 'fits', label: 'Suggested fits' },
        ]}
        value={tab}
        onChange={(k) => nav(`loadouts/${k}`)}
      />
      {s && tab === 'build' && (
        <Builder s={s} arg={arg} nav={nav} onSaved={() => setVersion((v) => v + 1)} renderCompare={(r) => <CompareResult r={r} nav={nav} />} />
      )}
      {s && tab === 'compare' && <Compare s={s} state={state} savedId={arg ? Number(arg) : null} nav={nav} onChange={() => setVersion((v) => v + 1)} />}
      {s && tab === 'export' && <Export s={s} shipArg={arg} nav={nav} />}
      {s && tab === 'fits' && <Fits s={s} state={state} nav={nav} />}
    </div>
  )
}

function Compare({ s, state, savedId, nav, onChange }: { s: LoadoutsSummary; state: CommanderState; savedId: number | null; nav: (to: string) => void; onChange: () => void }) {
  const [text, setText] = useState('')
  const [shipId, setShipId] = useState<number | ''>('')
  const [result, setResult] = useState<BuildCompare | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [saveName, setSaveName] = useState('')

  useEffect(() => {
    if (savedId == null) return
    let live = true
    setBusy(true)
    api
      .get<BuildCompare>(`/api/loadouts/builds/${savedId}/compare${shipId !== '' ? `?ship_id=${shipId}` : ''}`)
      .then((r) => live && (setResult(r), setError('')))
      .catch((e: Error) => live && setError(e.message))
      .finally(() => live && setBusy(false))
    return () => {
      live = false
    }
  }, [savedId, shipId, state.version])

  async function run() {
    setBusy(true)
    setError('')
    try {
      const r = await api.post<BuildCompare>('/api/loadouts/compare', { text, ship_id: shipId === '' ? null : shipId })
      setResult(r)
      if (savedId != null) nav('loadouts/compare')
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  async function save() {
    setBusy(true)
    setError('')
    try {
      const saved = await api.post<SavedBuild>('/api/loadouts/builds', { text, name: saveName })
      onChange()
      setText('')
      setSaveName('')
      nav(`loadouts/compare/${saved.id}`)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  async function remove(id: number) {
    await api.get(`/api/loadouts/builds/${id}/compare`).catch(() => null)
    await fetch(`/api/loadouts/builds/${id}`, { method: 'DELETE' })
    onChange()
    if (savedId === id) {
      setResult(null)
      nav('loadouts/compare')
    }
  }

  return (
    <div className="cols">
      <div className="stack">
        <Panel title="Paste a build">
          <p className="small muted" style={{ marginTop: 0 }}>
            {s.how_to_get_a_build} Export buttons: <Ext href="https://coriolis.io/">Coriolis</Ext> (Export, SLEF), <Ext href="https://edsy.org/">EDSY</Ext> (Export..., SLEF), <Ext href="https://inara.cz/elite/cmdr-fleet/">Inara fleet</Ext> (ship page, Export to SLEF). A Coriolis or EDSY import link pasted whole works too.
          </p>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            rows={9}
            spellCheck={false}
            placeholder={'[{"header": {"appName": "EDSY", ...}, "data": {"event": "Loadout", "Ship": "krait_mkii", "Modules": [...]}}]'}
            style={{ width: '100%', fontFamily: 'var(--mono)', fontSize: 12 }}
          />
          <div className="btn-row" style={{ marginTop: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <label className="small muted">
              Against{' '}
              <select value={shipId} onChange={(e) => setShipId(e.target.value === '' ? '' : Number(e.target.value))}>
                <option value="">the matching ship of yours</option>
                {s.ships.map((sh) => (
                  <option key={sh.ship_id} value={sh.ship_id}>
                    {sh.label} ({sh.display_name}){sh.known ? '' : ', loadout unknown'}
                  </option>
                ))}
              </select>
            </label>
            <button className="btn primary" disabled={busy || !text.trim()} onClick={run}>
              Compare
            </button>
            <input type="text" value={saveName} onChange={(e) => setSaveName(e.target.value)} placeholder="Name to save it under" style={{ width: 180 }} />
            <button className="btn" disabled={busy || !text.trim()} onClick={save}>
              Save build
            </button>
          </div>
          {error && <p className="tip bad" style={{ marginBottom: 0 }}>{error}</p>}
        </Panel>
        {s.builds.length > 0 && (
          <Panel title="Saved builds" tight>
            <table className="grid">
              <tbody>
                {s.builds.map((b) => (
                  <tr key={b.id} className={`clickable${savedId === b.id ? ' selected' : ''}`} onClick={() => nav(`loadouts/compare/${b.id}`)}>
                    <td>
                      <b>{b.name}</b>
                      <div className="muted small">
                        {b.ship_display} · {b.modules} modules, {b.engineered} engineered · from {b.source}
                      </div>
                    </td>
                    <td className="small muted">{ago(new Date(b.added_at * 1000).toISOString())}</td>
                    <td className="num">
                      <button
                        className="btn small"
                        onClick={(e) => {
                          e.stopPropagation()
                          remove(b.id)
                        }}
                      >
                        Remove
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Panel>
        )}
      </div>
      <div className="stack">{result ? <CompareResult r={result} nav={nav} /> : <Panel title="The comparison">{busy ? <p className="muted">Reading the build.</p> : <Empty>Paste a build on the left, or pick a saved one. The result lists every slot: what the build wants, what your ship carries, what to buy and what to engineer.</Empty>}</Panel>}</div>
    </div>
  )
}

const STATUS_TONE: Record<CompareRow['status'], 'ok' | 'warn' | 'bad' | 'accent' | undefined> = { same: 'ok', different: 'warn', missing: 'bad', extra: undefined }
const STATUS_WORD: Record<CompareRow['status'], string> = { same: 'fitted', different: 'swap', missing: 'buy', extra: 'not in build' }

function engText(e: CompareRow['wanted_engineering']): string {
  if (!e || !e.BlueprintName) return ''
  const bp = blueprintName(e.BlueprintName)
  return `${bp} G${e.Level}${e.ExperimentalEffect ? `, ${blueprintName(e.ExperimentalEffect.replace(/^special_/, ''))}` : ''}`
}

function CompareResult({ r, nav }: { r: BuildCompare; nav: (to: string) => void }) {
  const [showSame, setShowSame] = useState(false)
  const rows = showSame ? r.rows : r.rows.filter((x) => !(x.status === 'same' && (x.engineering_status === 'same' || x.engineering_status === 'none' || x.engineering_status === 'spare')))
  const total = r.rows.length
  return (
    <>
      <Panel
        title={r.saved ? r.saved.name : r.build_label}
        actions={
          r.links && (
            <span className="btn-row">
              <Ext href={r.links.coriolis}>Open in Coriolis</Ext>
              <Ext href={r.links.edsy}>Open in EDSY</Ext>
            </span>
          )
        }
      >
        <KV
          rows={[
            ['Build', <>{r.build_ship_name} <span className="muted">from {r.source}</span></>],
            [
              'Your ship',
              r.ship_id != null ? (
                <>
                  <a href={`#/ships/${r.ship_id}`}>{r.ship_label}</a> {r.hull_matches ? <Badge tone="ok">same hull</Badge> : <Badge tone="bad">different hull: {r.ship_type ? r.ship_type : 'none'}</Badge>}
                  {!r.loadout_known && <Badge tone="warn">loadout unknown until you board it</Badge>}
                </>
              ) : (
                <span className="muted">none of yours is a {r.build_ship_name}</span>
              ),
            ],
            ['Matches', `${r.same} of ${total} slots`],
            ['To buy', r.to_buy.length ? <>{r.to_buy.length} modules, about {cr(r.cost_total)}{r.unpriced.length ? <span className="muted"> plus {r.unpriced.length} without a known price</span> : null}</> : 'nothing'],
            ['To engineer', r.to_engineer.length ? `${r.to_engineer.length} modules` : 'nothing'],
          ]}
        />
        {!r.hull_matches && r.ship_id != null && (
          <p className="tip warn" style={{ marginBottom: 0 }}>
            The build is for a {r.build_ship_name}; slots are compared by name, so some will not line up on a different hull. Pick the matching ship above if you own one.
          </p>
        )}
        {r.to_engineer.length > 0 && r.ship_id != null && (
          <div className="btn-row" style={{ marginTop: 8 }}>
            <a className="btn small primary" href={`#/engineering/ship/${r.ship_id}`}>Engineering plan for {r.ship_label}</a>
            <a className="btn small" href="#/engineering">Shopping list</a>
          </div>
        )}
      </Panel>
      <Panel
        title="Slot by slot"
        tight
        actions={
          <a href="#" className="small" onClick={(e) => { e.preventDefault(); setShowSame(!showSame) }}>
            {showSame ? 'Hide what already matches' : `Show all ${total} slots`}
          </a>
        }
      >
        {rows.length === 0 ? (
          <Empty>Every slot already matches the build.</Empty>
        ) : (
          <table className="grid">
            <thead>
              <tr>
                <th>Slot</th>
                <th>Build wants</th>
                <th>You have</th>
                <th className="num">Cost</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((x) => (
                <tr key={x.slot}>
                  <td className="small">{x.slot_label}</td>
                  <td>
                    <Badge tone={STATUS_TONE[x.status]}>{STATUS_WORD[x.status]}</Badge> {x.wanted_name || <span className="muted">empty</span>}
                    {x.wanted_engineering && (
                      <div className="small" style={{ color: x.engineering_status === 'needs' ? 'var(--warn)' : 'var(--muted)' }}>
                        {engText(x.wanted_engineering)}
                        {x.engineering_status === 'needs' && ' (to roll)'}
                      </div>
                    )}
                  </td>
                  <td>
                    {x.have_name || <span className="muted">empty</span>}
                    {x.have_engineering && <div className="small muted">{engText(x.have_engineering)}</div>}
                  </td>
                  <td className="num small">
                    {x.status === 'missing' || x.status === 'different' ? (x.cost ? cr(x.cost) : <span className="muted">?</span>) : ''}
                    {(x.status === 'missing' || x.status === 'different') && x.wanted && (
                      <div>
                        <a href={`#/finders/module/${encodeURIComponent(x.wanted)}`} title="Nearest stations selling this module">
                          where to buy
                        </a>
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Panel>
      {r.to_engineer.length > 0 && (
        <Panel title="Blueprints the build carries that yours does not">
          <ul style={{ margin: 0, paddingLeft: 18 }}>
            {r.to_engineer.map((e) => (
              <li key={e.slot} style={{ marginBottom: 4 }}>
                <b>{e.name}</b> <span className="muted small">({e.slot.replace(/_/g, ' ')})</span>: {blueprintName(e.blueprint)} grade {e.level}
                {e.experimental ? `, ${blueprintName(e.experimental.replace(/^special_/, ''))}` : ''}
              </li>
            ))}
          </ul>
          <p className="small muted" style={{ marginBottom: 0 }}>
            The <a href="#" onClick={(e) => { e.preventDefault(); nav('engineers') }}>Engineers</a> page says who rolls each blueprint and whether you have them unlocked.
          </p>
        </Panel>
      )}
    </>
  )
}

function Export({ s, shipArg, nav }: { s: LoadoutsSummary; shipArg: string; nav: (to: string) => void }) {
  const picked = shipArg ? Number(shipArg) : s.ships.find((x) => x.is_current)?.ship_id ?? s.ships[0]?.ship_id
  const d = useFetch<LoadoutExport>(picked != null ? `/api/loadouts/export/${picked}` : null, 0)
  const ex = d.data
  const [copied, setCopied] = useState('')
  async function copy(what: 'slef' | 'loadout') {
    if (!ex) return
    const text = JSON.stringify(what === 'slef' ? ex.slef : ex.loadout, null, 2)
    try {
      await navigator.clipboard.writeText(text)
      setCopied(what)
      setTimeout(() => setCopied(''), 1500)
    } catch {
      setCopied('failed')
    }
  }
  return (
    <div className="cols">
      <Panel title="Your ships" tight>
        <table className="grid">
          <tbody>
            {s.ships.map((sh) => (
              <tr key={sh.ship_id} className={`clickable${picked === sh.ship_id ? ' selected' : ''}`} onClick={() => nav(`loadouts/export/${sh.ship_id}`)}>
                <td>
                  <b>{sh.label}</b> {sh.is_current && <Badge tone="accent">with you</Badge>}
                  <div className="muted small">{sh.display_name}</div>
                </td>
                <td className="small muted">{sh.known ? '' : 'loadout unknown until you board it'}</td>
              </tr>
            ))}
            {s.ships.length === 0 && (
              <tr>
                <td className="muted">No ships in the journal yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </Panel>
      <div className="stack">
        <ErrorLine error={d.error} />
        {ex && (
          <Panel title={ex.label} actions={<a className="btn small" href={`#/ships/${ex.ship_id}`}>Open the ship</a>}>
            {!ex.known ? (
              <Empty>The journal has not listed this ship's modules. Board it once and come back.</Empty>
            ) : (
              <div className="stack">
                <p className="small" style={{ margin: 0 }}>
                  {ex.display_name}, {ex.modules} modules including engineering. The links open the build in the site's own editor; nothing about you goes with it beyond the ship, its name and its modules.
                </p>
                <div className="btn-row" style={{ flexWrap: 'wrap' }}>
                  <a className="btn primary" href={`#/loadouts/build/ship:${ex.ship_id}`}>
                    Open in the builder here
                  </a>
                  <a className="btn primary" href={ex.coriolis_url} target="_blank" rel="noreferrer">
                    Open in Coriolis
                  </a>
                  <a className="btn primary" href={ex.edsy_url} target="_blank" rel="noreferrer">
                    Open in EDSY
                  </a>
                  <a className="btn" href={`/api/loadouts/export/${ex.ship_id}/file`} download={ex.filename}>
                    Download SLEF file
                  </a>
                  <button className="btn" onClick={() => copy('slef')}>
                    {copied === 'slef' ? 'Copied' : 'Copy SLEF'}
                  </button>
                  <button className="btn" onClick={() => copy('loadout')}>
                    {copied === 'loadout' ? 'Copied' : 'Copy Loadout JSON'}
                  </button>
                </div>
                {copied === 'failed' && <p className="tip warn">The clipboard refused; use the download instead.</p>}
                <p className="small muted" style={{ margin: 0 }}>
                  Inara: <Ext href="https://inara.cz/elite/cmdr-fleet/">your fleet page</Ext>, Import from SLEF, paste what you copied. The same text goes into Coriolis (Import) and EDSY (Import...) if a link does not open.
                </p>
              </div>
            )}
          </Panel>
        )}
      </div>
    </div>
  )
}

function Fits({ s, state, nav }: { s: LoadoutsSummary; state: CommanderState; nav: (to: string) => void }) {
  const [key, setKey] = useState(s.fits[0]?.key || '')
  const act = s.fits.find((f) => f.key === key) || s.fits[0]
  if (!act) return <Empty>No activity guides loaded.</Empty>
  const owned = new Set(Object.values(state.ships).map((sh) => (sh.ship_type || '').toLowerCase()))
  return (
    <div className="cols">
      <Panel title="What do you want to do?" tight>
        <table className="grid">
          <tbody>
            {s.fits.map((f) => {
              const have = f.tiers.filter((t) => owned.has(t.symbol)).length
              return (
                <tr key={f.key} className={`clickable${f.key === act.key ? ' selected' : ''}`} onClick={() => setKey(f.key)}>
                  <td>
                    <b>{f.title}</b>
                  </td>
                  <td className="small muted num">{have ? `${have} owned` : ''}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </Panel>
      <div className="stack">
        <Panel title={`${act.title}: ship tiers against your ${short(s.credits)}`} tight actions={<a className="btn small" href={`#/activities/${act.key}`}>The guide</a>}>
          <table className="grid">
            <thead>
              <tr>
                <th>Tier</th>
                <th>Ship</th>
                <th className="num">Hull</th>
                <th className="num">Fitted</th>
              </tr>
            </thead>
            <tbody>
              {act.tiers.map((t, i) => (
                <tr key={`${t.tier}-${t.symbol}-${i}`} className={t.owned ? 'clickable' : ''} onClick={() => t.owned && t.owned_ship_id != null && nav(`loadouts/export/${t.owned_ship_id}`)}>
                  <td>
                    <Badge tone={TIER_TONE[t.tier]}>{t.tier}</Badge>
                  </td>
                  <td>
                    <b>{t.name}</b> {t.owned && <Badge tone="ok">owned</Badge>} {t.available === 'arx' && <Badge tone="warn">ARX</Badge>}
                    {t.rank && !t.rank.met && (
                      <>
                        {' '}
                        <Badge tone="bad">
                          needs {t.rank.track} {t.rank.name}
                        </Badge>
                      </>
                    )}
                    <div className="muted small">{t.note}</div>
                    <div className="small">
                      <a
                        href={`#/loadouts/build/${t.owned && t.owned_ship_id != null ? `ship:${t.owned_ship_id}` : `hull:${t.symbol}`}`}
                        onClick={(e) => e.stopPropagation()}
                      >
                        {t.owned ? 'Open yours in the builder' : 'Try the stock hull in the builder'}
                      </a>
                    </div>
                  </td>
                  <td className="num">
                    {short(t.hull_cost)}
                    <div className="small">{t.owned ? '' : t.affordable_hull ? <Badge tone="ok">in budget</Badge> : <Badge tone="warn">short</Badge>}</div>
                  </td>
                  <td className="num small">
                    {t.build ? `${short(t.build[0])} to ${short(t.build[1])}` : ''}
                    <div className="small">{t.owned || !t.build ? '' : t.affordable_build ? <Badge tone="ok">fits</Badge> : null}</div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
        <p className="small muted" style={{ margin: 0 }}>
          Fitted prices are community ranges from the builders' public builds, not live prices. A ship marked owned opens its export; from there Coriolis or EDSY has the full module list to edit against. The guide page for each activity lists the modules the build should carry.
        </p>
      </div>
    </div>
  )
}
