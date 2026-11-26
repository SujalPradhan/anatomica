import { useEffect, useRef } from 'react'
import { useStore } from '../store'

export function HoverLabel() {
  const hoveredId = useStore((s) => s.hoveredId)
  const index = useStore((s) => s.index)
  const ref = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const move = (e: PointerEvent) => {
      const el = ref.current
      const parent = el?.parentElement
      if (!el || !parent) return
      const rect = parent.getBoundingClientRect()
      el.style.transform = `translate3d(${e.clientX - rect.left + 14}px, ${e.clientY - rect.top + 16}px, 0)`
    }
    window.addEventListener('pointermove', move)
    return () => window.removeEventListener('pointermove', move)
  }, [])

  const part = hoveredId ? index?.parts.get(hoveredId) : undefined
  const group = part ? index?.groups.get(part.group) : undefined

  return (
    <div ref={ref} className={`hover-label ${part ? 'hover-label--on' : ''}`}>
      {part && (
        <>
          <span className="swatch" style={{ background: group?.color }} />
          <span>{part.name}</span>
        </>
      )}
    </div>
  )
}
