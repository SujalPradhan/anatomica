import { useEffect, useMemo, useRef, useState } from 'react'
import { useStore } from '../store'
import { searchParts } from '../lib/fuzzy'
import { Icon } from './Icons'

export function SearchBox() {
  const index = useStore((s) => s.index)
  const select = useStore((s) => s.select)
  const [query, setQuery] = useState('')
  const [active, setActive] = useState(0)
  const [focused, setFocused] = useState(false)
  const input = useRef<HTMLInputElement>(null)

  const results = useMemo(() => (index ? searchParts(index.meshParts, query) : []), [index, query])

  useEffect(() => {
    setQuery('')
  }, [index])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement
      const typing = t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable
      if (e.key === '/' && !typing) {
        e.preventDefault()
        input.current?.focus()
      } else if (e.key === 'Escape' && !typing) {
        useStore.getState().select(null)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  const choose = (id: string) => {
    select(id, { reveal: true, focus: true })
    setQuery('')
    input.current?.blur()
  }

  const open = focused && query.trim().length > 0

  return (
    <div className="search">
      <Icon name="search" size={16} />
      <input
        ref={input}
        value={query}
        placeholder={index ? 'Search parts' : 'Search'}
        disabled={!index}
        aria-label="Search parts"
        role="combobox"
        aria-expanded={open}
        onChange={(e) => {
          setQuery(e.target.value)
          setActive(0)
        }}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        onKeyDown={(e) => {
          if (e.key === 'ArrowDown') {
            e.preventDefault()
            setActive((a) => Math.min(results.length - 1, a + 1))
          } else if (e.key === 'ArrowUp') {
            e.preventDefault()
            setActive((a) => Math.max(0, a - 1))
          } else if (e.key === 'Enter' && results[active]) {
            choose(results[active].id)
          } else if (e.key === 'Escape') {
            setQuery('')
            input.current?.blur()
          }
        }}
      />
      <kbd className="search__kbd">/</kbd>
      {open && (
        <ul className="search__results" role="listbox">
          {results.length === 0 && <li className="search__empty">No parts match "{query}"</li>}
          {results.map((p, i) => {
            const g = index?.groups.get(p.group)
            return (
              <li
                key={p.id}
                role="option"
                aria-selected={i === active}
                className={i === active ? 'is-active' : ''}
                onMouseEnter={() => setActive(i)}
                onMouseDown={(e) => {
                  e.preventDefault()
                  choose(p.id)
                }}
              >
                <span className="swatch" style={{ background: g?.color }} />
                <span className="search__name">{p.name}</span>
                <span className="search__group">{g?.name}</span>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}
