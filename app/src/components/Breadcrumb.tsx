import { useEffect, useState } from 'react'
import { useStore } from '../store'
import { goToDepth } from '../lib/nav'
import { probeSubject } from '../subjects'
import { Icon } from './Icons'

function useTitles(path: string[]) {
  const [titles, setTitles] = useState<Record<string, string>>({})
  const key = path.join(',')
  useEffect(() => {
    let live = true
    path.forEach((id) =>
      probeSubject(id as never).then((r) => {
        if (live && r.status === 'ready') setTitles((t) => (t[id] === r.manifest.title ? t : { ...t, [id]: r.manifest.title }))
      }),
    )
    return () => {
      live = false
    }
  }, [key])
  return titles
}

export function Breadcrumb() {
  const path = useStore((s) => s.path)
  const scale = useStore((s) => s.manifest?.scale)
  const current = useStore((s) => s.manifest?.title)
  const veil = useStore((s) => s.veil)
  const titles = useTitles(path)
  if (path.length < 2 && !scale) return null
  return (
    <div className="crumbbar">
      {path.length > 1 && (
        <nav className="levelcrumbs" aria-label="Level">
          {path.map((id, i) => (
            <span key={`${id}-${i}`} className="levelcrumbs__item">
              {i > 0 && <Icon name="chevron" size={11} />}
              {i === path.length - 1 ? (
                <span className="levelcrumbs__here" aria-current="page">
                  {current ?? titles[id] ?? id}
                </span>
              ) : (
                <button disabled={veil} onClick={() => goToDepth(i)}>
                  {titles[id] ?? id}
                </button>
              )}
            </span>
          ))}
        </nav>
      )}
      {scale && <span className="scalechip">{scale}</span>}
    </div>
  )
}
