import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { useStore } from '../store'
import { ancestorsOf } from '../lib/manifestIndex'
import { enter } from '../lib/nav'
import { Icon } from './Icons'

const ROW = 32
const OVERSCAN = 8

interface Row {
  key: string
  depth: number
  kind: 'group' | 'part'
  id: string
  expandable: boolean
}

export function PartsTree() {
  const index = useStore((s) => s.index)
  const manifest = useStore((s) => s.manifest)
  const selectedId = useStore((s) => s.selectedId)
  const hiddenParts = useStore((s) => s.hiddenParts)
  const available = useStore((s) => s.available)
  const select = useStore((s) => s.select)
  const [open, setOpen] = useState(true)
  const [expanded, setExpanded] = useState<ReadonlySet<string>>(new Set())
  const [scrollTop, setScrollTop] = useState(0)
  const [height, setHeight] = useState(240)
  const box = useRef<HTMLDivElement>(null)

  useEffect(() => {
    setExpanded(new Set())
  }, [manifest])

  useLayoutEffect(() => {
    const el = box.current
    if (!el) return
    const ro = new ResizeObserver(() => setHeight(el.clientHeight))
    ro.observe(el)
    setHeight(el.clientHeight)
    return () => ro.disconnect()
  }, [open, index])

  useEffect(() => {
    if (!selectedId || !index) return
    const keys = ancestorsOf(index, selectedId).map((p) => `p:${p.id}`)
    const part = index.parts.get(selectedId)
    if (part) keys.unshift(`g:${part.group}`)
    setExpanded((prev) => {
      if (keys.every((k) => prev.has(k))) return prev
      const next = new Set(prev)
      keys.forEach((k) => next.add(k))
      return next
    })
  }, [selectedId, index])

  const rows = useMemo(() => {
    if (!index || !manifest) return []
    const out: Row[] = []
    const walk = (id: string, depth: number, seen: Set<string>) => {
      if (seen.has(id)) return
      seen.add(id)
      const kids = index.children.get(id) ?? []
      out.push({ key: `p:${id}`, depth, kind: 'part', id, expandable: kids.length > 0 })
      if (kids.length && expanded.has(`p:${id}`)) kids.forEach((k) => walk(k, depth + 1, seen))
    }
    for (const g of manifest.groups) {
      out.push({ key: `g:${g.id}`, depth: 0, kind: 'group', id: g.id, expandable: true })
      if (expanded.has(`g:${g.id}`)) {
        const seen = new Set<string>()
        ;(index.groupRoots.get(g.id) ?? []).forEach((r) => walk(r, 1, seen))
      }
    }
    return out
  }, [index, manifest, expanded])

  useEffect(() => {
    if (!selectedId || !box.current) return
    const i = rows.findIndex((r) => r.key === `p:${selectedId}`)
    if (i < 0) return
    const top = i * ROW
    const el = box.current
    if (top < el.scrollTop || top + ROW > el.scrollTop + el.clientHeight) {
      el.scrollTo({ top: Math.max(0, top - el.clientHeight / 2), behavior: 'smooth' })
    }
  }, [selectedId, rows])

  if (!index) return null

  const toggle = (key: string) =>
    setExpanded((prev) => {
      const next = new Set(prev)
      if (next.has(key)) next.delete(key)
      else next.add(key)
      return next
    })

  const start = Math.max(0, Math.floor(scrollTop / ROW) - OVERSCAN)
  const end = Math.min(rows.length, Math.ceil((scrollTop + height) / ROW) + OVERSCAN)

  return (
    <section className={`tree ${open ? 'tree--open' : ''}`}>
      <button className="tree__head" onClick={() => setOpen(!open)} aria-expanded={open}>
        <span className={`chev ${open ? 'chev--open' : ''}`}>
          <Icon name="chevron" size={14} />
        </span>
        <span>Parts</span>
        <span className="layer__count">{index.meshParts.length}</span>
      </button>
      {open && (
        <div className="tree__scroll" ref={box} onScroll={(e) => setScrollTop(e.currentTarget.scrollTop)}>
          <div style={{ height: rows.length * ROW, position: 'relative' }}>
            {rows.slice(start, end).map((r, i) => {
              const top = (start + i) * ROW
              const isOpen = expanded.has(r.key)
              if (r.kind === 'group') {
                const g = index.groups.get(r.id)!
                return (
                  <button
                    key={r.key}
                    className="trow trow--group"
                    style={{ top, height: ROW }}
                    onClick={() => toggle(r.key)}
                    aria-expanded={isOpen}
                  >
                    <span className={`chev ${isOpen ? 'chev--open' : ''}`}>
                      <Icon name="chevron" size={13} />
                    </span>
                    <span className="swatch" style={{ background: g.color }} />
                    <span className="trow__name">{g.name}</span>
                  </button>
                )
              }
              const p = index.parts.get(r.id)!
              const selectable = !!p.mesh
              return (
                <div
                  key={r.key}
                  className={`trow ${selectedId === p.id ? 'trow--sel' : ''} ${hiddenParts.has(p.id) ? 'trow--off' : ''}`}
                  style={{ top, height: ROW, paddingLeft: 10 + r.depth * 16 }}
                  onClick={() => (selectable ? select(p.id, { reveal: true, focus: false }) : toggle(r.key))}
                  onDoubleClick={() => {
                    if (!selectable) return
                    if (p.drill && available[p.drill]) enter(p.id)
                    else select(p.id, { reveal: true, focus: true })
                  }}
                  role="treeitem"
                  tabIndex={-1}
                >
                  {r.expandable ? (
                    <button
                      className={`chev chev--btn ${isOpen ? 'chev--open' : ''}`}
                      onClick={(e) => {
                        e.stopPropagation()
                        toggle(r.key)
                      }}
                      aria-label={isOpen ? 'Collapse' : 'Expand'}
                    >
                      <Icon name="chevron" size={13} />
                    </button>
                  ) : (
                    <span className="chev chev--none" />
                  )}
                  <span className="trow__name">{p.name}</span>
                  {p.drill && available[p.drill] && (
                    <span className="trow__drill" title={`Has an inside level: ${p.drill}`}>
                      <Icon name="inside" size={11} />
                    </span>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}
    </section>
  )
}
