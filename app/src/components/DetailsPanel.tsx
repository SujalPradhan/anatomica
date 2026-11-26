import { useEffect, useState } from 'react'
import { useStore } from '../store'
import { probeSubject } from '../subjects'
import { ancestorsOf } from '../lib/manifestIndex'
import { enter } from '../lib/nav'
import { useGuide } from '../lib/guideStore'
import { Icon } from './Icons'

function HowTo() {
  const steps = [
    ['Drag', 'to rotate the model'],
    ['Scroll or pinch', 'to zoom'],
    ['Click a part', 'to read about it'],
    ['Double-click', 'to fly the camera to it, or go inside it'],
    ['Drag a selected part', 'to pull it out'],
    ['Use the slider', 'to pull everything apart'],
  ]
  return (
    <div className="howto">
      <div className="howto__icon">
        <Icon name="cube" size={22} />
      </div>
      <h3>Explore the model</h3>
      <p className="muted">Pick any part to see what it is and where it sits.</p>
      <ul>
        {steps.map(([a, b]) => (
          <li key={a}>
            <strong>{a}</strong> {b}
          </li>
        ))}
      </ul>
    </div>
  )
}

function useLevelTitle(id: string | undefined) {
  const [title, setTitle] = useState('')
  useEffect(() => {
    setTitle('')
    if (!id) return
    let live = true
    probeSubject(id as never).then((r) => {
      if (live && r.status === 'ready') setTitle(r.manifest.title)
    })
    return () => {
      live = false
    }
  }, [id])
  return title
}

export function DetailsPanel() {
  const index = useStore((s) => s.index)
  const selectedId = useStore((s) => s.selectedId)
  const isolatedId = useStore((s) => s.isolatedId)
  const hiddenParts = useStore((s) => s.hiddenParts)
  const hiddenGroups = useStore((s) => s.hiddenGroups)
  const peel = useStore((s) => s.peel)
  const isolate = useStore((s) => s.isolate)
  const hidePart = useStore((s) => s.hidePart)
  const showAll = useStore((s) => s.showAll)
  const requestView = useStore((s) => s.requestView)
  const select = useStore((s) => s.select)
  const available = useStore((s) => s.available)
  const plucks = useStore((s) => s.plucks)
  const setPluck = useStore((s) => s.setPluck)
  const veil = useStore((s) => s.veil)
  const setRightTab = useStore((s) => s.setRightTab)
  const startDive = useGuide((s) => s.startDive)

  const part = selectedId ? index?.parts.get(selectedId) : undefined
  const group = part ? index?.groups.get(part.group) : undefined
  const trail = part && index ? ancestorsOf(index, part.id) : []
  const levelTitle = useLevelTitle(part?.drill)
  const canEnter = !!part?.drill && !!available[part.drill]
  const plucked = !!part && !!plucks[part.id]
  const anyHidden = hiddenParts.size > 0 || hiddenGroups.size > 0 || isolatedId !== null || peel > 0

  return (
    <>
      <div className="details">
        {!part || !group ? (
          <HowTo />
        ) : (
          <div className="details__body" key={part.id}>
            <span className="pill" style={{ ['--c' as string]: group.color }}>
              <span className="swatch" style={{ background: group.color }} />
              {group.name}
            </span>
            <h3 className="details__name">{part.name}</h3>
            {trail.length > 0 && (
              <nav className="crumbs" aria-label="Part hierarchy">
                <span>{group.name}</span>
                {trail.map((t) => (
                  <span key={t.id}>
                    <Icon name="chevron" size={11} />
                    {t.mesh ? (
                      <button onClick={() => select(t.id, { reveal: true, focus: true })}>{t.name}</button>
                    ) : (
                      t.name
                    )}
                  </span>
                ))}
              </nav>
            )}
            {part.description ? (
              <p className="details__desc">{part.description}</p>
            ) : (
              <p className="muted details__desc">No notes for this part yet.</p>
            )}
            {part.facts.length > 0 && (
              <ul className="facts">
                {part.facts.map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>
      <div className="actions">
        {part && (canEnter || plucked) && (
          <div className="actions__wide">
            {canEnter && (
              <>
                <button className="btn btn--primary btn--inside" disabled={veil} onClick={() => enter(part.id)}>
                  <Icon name="inside" /> Go inside {levelTitle || part.drill}
                </button>
                <button
                  className="btn btn--dive"
                  disabled={veil}
                  onClick={() => {
                    setRightTab('guide')
                    startDive(part.id)
                  }}
                >
                  <Icon name="sparkle" /> Deep dive
                </button>
              </>
            )}
            {plucked && (
              <button className="btn" onClick={() => setPluck(part.id, null)}>
                <Icon name="hand" /> Put back
              </button>
            )}
          </div>
        )}
        <button
          className="btn btn--primary"
          disabled={!part}
          onClick={() => part && requestView('part', part.id)}
        >
          <Icon name="focus" /> Focus
        </button>
        <button
          className={`btn ${isolatedId ? 'btn--on' : ''}`}
          disabled={!part}
          onClick={() => part && isolate(part.id)}
        >
          <Icon name="isolate" /> {isolatedId && isolatedId === part?.id ? 'Unisolate' : 'Isolate'}
        </button>
        <button className="btn" disabled={!part} onClick={() => part && hidePart(part.id)}>
          <Icon name="eye-off" /> Hide
        </button>
        <button className="btn" disabled={!anyHidden} onClick={showAll}>
          <Icon name="eye" /> Show all
        </button>
      </div>
    </>
  )
}
