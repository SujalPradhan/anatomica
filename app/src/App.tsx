import { Suspense, lazy, useCallback, useEffect, useState } from 'react'
import { useStore } from './store'
import { SUBJECTS, forgetSubject, probeSubject, type SubjectId, type SubjectResult } from './subjects'
import { cancelNav, openPath, syncUrl } from './lib/nav'
import { TopBar } from './components/TopBar'
import { LayersPanel } from './components/LayersPanel'
import { RightPanel } from './components/RightPanel'
import { EmptyState } from './components/EmptyState'

const Viewport = lazy(() => import('./components/Viewport'))

const MOBILE = '(max-width: 900px)'

function initialSubject(): { id: SubjectId; path: string[] } | null {
  const params = new URLSearchParams(window.location.search)
  const id = SUBJECTS.find((s) => s.id === params.get('subject'))?.id
  if (!id) return null
  const rest = (params.get('path') ?? '').split(',').filter(Boolean)
  return { id, path: [id, ...rest] }
}

export default function App() {
  const manifest = useStore((s) => s.manifest)
  const sheet = useStore((s) => s.sheet)
  const selectedId = useStore((s) => s.selectedId)
  const loadSubject = useStore((s) => s.loadSubject)
  const setSheet = useStore((s) => s.setSheet)
  const rightTab = useStore((s) => s.rightTab)
  const setRightTab = useStore((s) => s.setRightTab)
  const [result, setResult] = useState<SubjectResult | 'loading'>('loading')

  const open = useCallback(
    async (id: SubjectId, wanted?: string[]) => {
      cancelNav()
      setResult('loading')
      const chain = wanted && wanted.length > 1 ? await openPath(wanted) : [id]
      const target = chain[chain.length - 1]
      const r = await probeSubject(target)
      if (r.status === 'ready') loadSubject(target, r.manifest, chain)
      else loadSubject(id, null, [id])
      setResult(r)
      syncUrl(r.status === 'ready' ? chain : [id])
    },
    [loadSubject],
  )

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      const wanted = initialSubject()
      if (wanted) return open(wanted.id, wanted.path)
      const results = await Promise.all(SUBJECTS.map((s) => probeSubject(s.id)))
      if (cancelled) return
      const first = SUBJECTS.find((_, i) => results[i].status === 'ready') ?? SUBJECTS[0]
      open(first.id)
    })()
    return () => {
      cancelled = true
    }
  }, [open])

  useEffect(() => {
    if (!selectedId || !window.matchMedia(MOBILE).matches) return
    if (useStore.getState().sheet !== 'details') {
      setRightTab('details')
      setSheet('details')
    }
  }, [selectedId, setSheet, setRightTab])

  const rootId = useStore((s) => s.path[0])
  const label = SUBJECTS.find((s) => s.id === rootId)?.label ?? ''

  return (
    <div className={`app ${sheet ? `app--sheet app--sheet-${sheet}` : ''}`}>
      <TopBar subjectId={rootId} onSubject={(id) => open(id)} />
      <main className="main">
        <aside className={`panel panel--left ${sheet === 'layers' ? 'is-open' : ''}`}>
          <LayersPanel />
        </aside>
        <section className="stage">
          {result === 'loading' ? (
            <div className="viewport viewport--plain">
              <div className="loading">
                <div className="loading__card">
                  <div className="loading__title">Getting things ready</div>
                  <div className="loading__bar loading__bar--indeterminate">
                    <span />
                  </div>
                </div>
              </div>
            </div>
          ) : manifest ? (
            <Suspense fallback={<div className="viewport viewport--plain" />}>
              <Viewport manifest={manifest} />
            </Suspense>
          ) : (
            <div className="viewport viewport--plain">
              <EmptyState
                label={label}
                error={result.status === 'error' ? result.message : undefined}
                onRetry={() => {
                  forgetSubject(rootId)
                  open(rootId as SubjectId)
                }}
              />
            </div>
          )}
        </section>
        <aside className={`panel panel--right ${rightTab === 'guide' ? 'panel--tall' : ''} ${sheet === 'details' ? 'is-open' : ''}`}>
          <RightPanel />
        </aside>
      </main>
      <footer className="footer">{manifest?.attribution ?? 'Exploded-view study models'}</footer>
      <div className="scrim" onClick={() => setSheet(null)} />
    </div>
  )
}
