import { useStore, type RightTab } from '../store'
import { DetailsPanel } from './DetailsPanel'
import { GuidePanel } from './GuidePanel'
import { Icon } from './Icons'

const TABS: { id: RightTab; label: string }[] = [
  { id: 'details', label: 'Details' },
  { id: 'guide', label: 'Guide' },
]

export function RightPanel() {
  const tab = useStore((s) => s.rightTab)
  const setTab = useStore((s) => s.setRightTab)
  const setSheet = useStore((s) => s.setSheet)
  return (
    <div className="panel__inner">
      <header className="panel__head panel__head--tabs">
        <div className="tabs" role="tablist" aria-label="Right panel">
          {TABS.map((t) => (
            <button
              key={t.id}
              role="tab"
              aria-selected={tab === t.id}
              className={tab === t.id ? 'is-active' : ''}
              onClick={() => setTab(t.id)}
            >
              {t.id === 'guide' && <Icon name="sparkle" size={13} />}
              {t.label}
            </button>
          ))}
        </div>
        <button className="icon-btn sheet-close" onClick={() => setSheet(null)} aria-label="Close panel">
          <Icon name="close" />
        </button>
      </header>
      {tab === 'details' ? <DetailsPanel /> : <GuidePanel />}
    </div>
  )
}
