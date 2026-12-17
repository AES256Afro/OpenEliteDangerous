import type { CommanderState } from '../types'
import { Panel } from '../ui'

const PLANNED: Record<string, { title: string; lines: string[] }> = {
  system: {
    title: 'This system',
    lines: [
      'Follows your location, or a system you pick on the map.',
      'Reads the factions, states, influence and conflicts the journal gives on arrival and tells the story: who is fighting whom, what each side is, what a war, election, outbreak or boom means for you.',
      'Options with payoffs: which side to fight for and where the bonds are, how to push a faction you like, which missions and trades move influence.',
      'Galnet items and community goals that mention the system.',
    ],
  },
  map: {
    title: 'Map',
    lines: [
      '3D galaxy map of the systems around you, your visited systems and the plotted route.',
      'Markers for engineers, material traders, technology brokers and the material sites in the knowledge base.',
      'Search any system by name; distance and jumps from where you are.',
    ],
  },
  activities: {
    title: 'Activities',
    lines: [
      'One guide per activity: mining, exobiology, exploration, bounty hunting, AX, trading, smuggling, passengers, on foot, Powerplay, colonisation.',
      'Each with what you need, what you own that fits, the ship tiers (budget, mid, meta, comfort) and the first three steps from where you are.',
    ],
  },
  loadouts: {
    title: 'Loadouts',
    lines: [
      'Builder with the live module database, your stored modules and engineering.',
      'Import from Coriolis, EDSY and Inara (SLEF), save and compare.',
      'Suggested fits per activity at budget, mid, meta and comfort tiers, priced against your credits.',
    ],
  },
  tips: {
    title: 'Tips and dangers',
    lines: [
      'Short warnings that surface when they apply: neutron and white dwarf cones, black holes, high-gravity landings, heat on scooping, Thargoid systems, notoriety.',
      'How to scan the special bodies correctly for first-footfall and mapping bonuses.',
    ],
  },
}

export function Planned({ view, state }: { view: string; state: CommanderState }) {
  const p = PLANNED[view] || { title: view, lines: [] }
  return (
    <div className="stack" style={{ maxWidth: 760 }}>
      <div>
        <h1>{p.title}</h1>
        <p className="sub">Not built yet. This is what it will hold.</p>
      </div>
      <Panel>
        <ul style={{ margin: 0, paddingLeft: 18 }}>
          {p.lines.map((l, i) => (
            <li key={i} style={{ marginBottom: 6 }}>
              {l}
            </li>
          ))}
        </ul>
        {view === 'system' && state.location.system && (
          <p className="muted small" style={{ marginTop: 12 }}>
            You are in {state.location.system}
            {state.location.controlling_faction ? `, controlled by ${state.location.controlling_faction}` : ''}
            {state.location.factions.length ? ` with ${state.location.factions.length} factions present` : ''}.
          </p>
        )}
      </Panel>
    </div>
  )
}
