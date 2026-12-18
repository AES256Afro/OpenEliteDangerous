import { useState } from 'react'
import { num } from '../format'
import type { BrokerCostRow, BrokerItem, BrokersView as View, ScoAdvice } from '../types'
import { Badge, Empty, ErrorLine, Panel, useFetch } from '../ui'

type BrokerFilter = 'all' | 'guardian' | 'human' | 'rescue'
type ShowFilter = 'all' | 'ready' | 'unlocked' | 'locked'

const KIND: Record<BrokerItem['kind'], string> = { unlock: 'unlock once', purchase: 'paid each time', cosmetic: 'cosmetic' }

function costHref(c: BrokerCostRow): string | null {
  const short = c.short || 0
  if (c.kind === 'material') return `#/finders/material/${c.symbol}${short ? `/${short}` : ''}`
  if (c.kind === 'commodity' && c.buyable) return `#/finders/buy/${encodeURIComponent(c.name)}${short ? `/${short}` : ''}`
  return null
}

function Cost({ rows }: { rows: BrokerCostRow[] }) {
  return (
    <>
      {rows.map((c) => {
        const tone = c.have == null ? 'unknown' : (c.short || 0) > 0 ? 'short' : 'ok'
        const href = costHref(c)
        const title =
          c.kind === 'untracked'
            ? 'The journal symbol for this material is not in the app yet, so your count is unknown.'
            : c.how || (c.kind === 'material' ? `Where to get ${c.name}` : `Where to buy ${c.name}`)
        const body = (
          <>
            {c.name} <span className="n">{c.have == null ? `? / ${c.count}` : `${num(c.have)} / ${num(c.count)}`}</span>
          </>
        )
        return href ? (
          <a key={c.name} className={`need ${tone}`} href={href} title={title}>
            {body}
          </a>
        ) : (
          <span key={c.name} className={`need ${tone}`} title={title}>
            {body}
          </span>
        )
      })}
    </>
  )
}

function statusBadge(status: string, times: number | null) {
  if (status === 'unlocked') return <Badge tone="ok">unlocked</Badge>
  if (status === 'ready') return <Badge tone="accent">{times && times > 1 ? `ready, ${times} times` : 'ready'}</Badge>
  if (status === 'maybe') return <Badge>check the ? rows</Badge>
  return <Badge tone="warn">short</Badge>
}

export function Brokers({ version }: { version: number }) {
  const v = useFetch<View>('/api/engineering/brokers', version)
  const [broker, setBroker] = useState<BrokerFilter>('all')
  const [show, setShow] = useState<ShowFilter>('all')
  const data = v.data

  const items = (data?.items || []).filter((it) => {
    if (broker !== 'all' && it.broker !== broker) return false
    if (show === 'ready') return it.ready > 0
    if (show === 'unlocked') return it.unlocked > 0
    if (show === 'locked') return it.kind === 'unlock' && it.unlocked < it.variants.length
    return true
  })

  return (
    <>
      <ErrorLine error={v.error} />
      <p className="small muted" style={{ margin: 0 }}>
        A technology broker trades modules for materials and commodities. An unlock is paid once; after that the module is for sale for credits at every broker of that type. Pre-engineered items are paid in materials on every purchase. Click any ingredient to see where to get it near you. Nearest brokers:{' '}
        <a href="#/finders/service/broker-guardian">Guardian</a>, <a href="#/finders/service/broker-human">human</a>.
      </p>
      {data && <ScoPanel rows={data.sco} what={data.sco_item?.what || ''} />}
      <div className="btn-row">
        <div className="seg">
          {(['all', 'guardian', 'human', 'rescue'] as BrokerFilter[]).map((b) => (
            <button key={b} className={broker === b ? 'active' : ''} onClick={() => setBroker(b)}>
              {b === 'all' ? 'Every broker' : b === 'guardian' ? 'Guardian' : b === 'human' ? 'Human' : 'Rescue megaship'}
            </button>
          ))}
        </div>
        <div className="seg">
          {(['all', 'ready', 'locked', 'unlocked'] as ShowFilter[]).map((s) => (
            <button key={s} className={show === s ? 'active' : ''} onClick={() => setShow(s)}>
              {s === 'all' ? 'All' : s === 'ready' ? 'Can pay now' : s === 'locked' ? 'Not unlocked' : 'Unlocked'}
            </button>
          ))}
        </div>
      </div>
      {data && data.unlocks_seen === 0 && (
        <p className="small muted" style={{ margin: 0 }}>
          The journal on this PC has no broker unlock in it. Anything you unlocked before your oldest journal shows as unlocked only while you own one of the modules.
        </p>
      )}
      {data && broker !== 'all' && data.brokers[broker] && <p className="small muted" style={{ margin: 0 }}>{data.brokers[broker].name}: {data.brokers[broker].where}</p>}
      {data && items.length === 0 && <Empty>Nothing matches these filters.</Empty>}
      {items.map((it) => (
        <Panel
          key={it.key}
          title={
            <>
              {it.name} <span className="faint small">{data?.brokers[it.broker]?.name}</span>
            </>
          }
          actions={<Badge>{KIND[it.kind]}</Badge>}
          tight
        >
          <p className="small muted" style={{ margin: '8px 12px' }}>
            {it.what}
            {it.journal_note && <> {it.journal_note}</>}
          </p>
          <table className="grid">
            <tbody>
              {it.variants.map((vr) => (
                <tr key={vr.variant || it.key}>
                  <td style={{ width: 170 }}>
                    {vr.variant || <span className="faint">one unlock, every size</span>}
                    <div style={{ marginTop: 2 }}>{statusBadge(vr.status, vr.times)}</div>
                    {vr.evidence && <div className="small muted">{vr.evidence}</div>}
                  </td>
                  <td>
                    {vr.status === 'unlocked' && it.kind === 'unlock' ? <span className="small muted">Buy it for credits at any {it.broker} broker.</span> : <Cost rows={vr.cost} />}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Panel>
      ))}
    </>
  )
}

function ScoPanel({ rows, what }: { rows: ScoAdvice[]; what: string }) {
  const [all, setAll] = useState(false)
  const useful = rows.filter((r) => r.status === 'buy' || r.current)
  const shown = all ? rows : useful.slice(0, 4)
  return (
    <Panel title="Pre-engineered V1 SCO drive for your ships" tight>
      <p className="small muted" style={{ margin: '8px 12px' }}>
        {what} Sold by human technology brokers for class 2 to 7. The Titan Drive Component is the hard part: it only comes from Titan graveyards.
      </p>
      {rows.length === 0 && <Empty>No ships in the journal yet.</Empty>}
      <table className="grid">
        <tbody>
          {shown.map((r) => (
            <tr key={r.ship_id}>
              <td style={{ width: 210 }}>
                <b>{r.ship}</b> {r.current && <Badge tone="accent">current</Badge>}
                <div className="small muted">
                  {r.ship !== r.hull ? `${r.hull}, ` : ''}
                  {r.drive || ''}
                </div>
              </td>
              <td>
                <div className="small">{r.text}</div>
                {r.cost && (
                  <div style={{ marginTop: 4 }}>
                    <Cost rows={r.cost} /> {r.ready ? <Badge tone="accent">can buy now</Badge> : null}
                  </div>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {rows.length > shown.length && (
        <p className="small" style={{ margin: '8px 12px' }}>
          <a onClick={() => setAll(true)} href={window.location.hash}>
            Show all {rows.length} ships
          </a>
        </p>
      )}
    </Panel>
  )
}
