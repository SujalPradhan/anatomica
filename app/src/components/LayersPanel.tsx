import { useStore } from '../store'
import { Icon } from './Icons'
import { PartsTree } from './PartsTree'

export function LayersPanel() {
  const index = useStore((s) => s.index)
  const manifest = useStore((s) => s.manifest)
  const hiddenGroups = useStore((s) => s.hiddenGroups)
  const toggleGroup = useStore((s) => s.toggleGroup)
  const soloGroup = useStore((s) => s.soloGroup)
  const setSheet = useStore((s) => s.setSheet)

  return (
    <div className="panel__inner">
      <header className="panel__head">
        <h2>Layers</h2>
        <button className="icon-btn sheet-close" onClick={() => setSheet(null)} aria-label="Close panel">
          <Icon name="close" />
        </button>
      </header>
      {!manifest || !index ? (
        <p className="muted pad">Layers appear once a model is loaded.</p>
      ) : (
        <>
          <ul className="layers">
            {manifest.groups.map((g) => {
              const hidden = hiddenGroups.has(g.id)
              const others = manifest.groups.filter((o) => o.id !== g.id)
              const solo = !hidden && others.length > 0 && others.every((o) => hiddenGroups.has(o.id))
              return (
                <li
                  key={g.id}
                  className={`layer ${hidden ? 'layer--hidden' : ''}`}
                  onClick={(e) => {
                    if (e.altKey) soloGroup(g.id)
                  }}
                >
                  <span className="swatch swatch--lg" style={{ background: g.color }} />
                  <span className="layer__name" title={g.description}>
                    {g.name}
                  </span>
                  <span className="layer__count">{index.groupCounts.get(g.id) ?? 0}</span>
                  <button
                    className={`icon-btn ${solo ? 'icon-btn--on' : ''}`}
                    onClick={(e) => {
                      e.stopPropagation()
                      soloGroup(g.id)
                    }}
                    aria-pressed={solo}
                    aria-label={`Show only ${g.name}`}
                    title="Show only this layer (alt-click row)"
                  >
                    <Icon name="solo" size={15} />
                  </button>
                  <button
                    className="icon-btn"
                    onClick={(e) => {
                      e.stopPropagation()
                      toggleGroup(g.id)
                    }}
                    aria-pressed={!hidden}
                    aria-label={hidden ? `Show ${g.name}` : `Hide ${g.name}`}
                    title={hidden ? 'Show layer' : 'Hide layer'}
                  >
                    <Icon name={hidden ? 'eye-off' : 'eye'} size={16} />
                  </button>
                </li>
              )
            })}
          </ul>
          <PartsTree />
        </>
      )}
    </div>
  )
}
