import { useGLTF } from '@react-three/drei'
import type { LevelId, SubjectKey } from '../manifest'
import { useStore, type NavBy } from '../store'
import { isLevel, probeSubject } from '../subjects'

let token = 0
const via: Record<number, string> = {}

export function cancelNav() {
  token++
  useStore.getState().setVeil(false)
}
export const navToken = () => token

const sleep = (ms: number) => new Promise<void>((r) => window.setTimeout(r, ms))

export function syncUrl(path: SubjectKey[]) {
  const url = new URL(window.location.href)
  url.searchParams.set('subject', path[0])
  if (path.length > 1) url.searchParams.set('path', path.slice(1).join(','))
  else url.searchParams.delete('path')
  window.history.replaceState(null, '', url)
}

export function waitReady(timeout = 25000): Promise<boolean> {
  return new Promise((resolve) => {
    if (useStore.getState().ready) return resolve(true)
    const t = window.setTimeout(() => {
      unsub()
      resolve(false)
    }, timeout)
    const unsub = useStore.subscribe((s) => {
      if (s.ready) {
        window.clearTimeout(t)
        unsub()
        resolve(true)
      }
    })
  })
}

export function prefetchTargets() {
  const { manifest, setAvailable } = useStore.getState()
  if (!manifest) return
  const targets = [...new Set(manifest.parts.map((p) => p.drill).filter((d): d is LevelId => !!d))]
  targets.forEach((t) => {
    probeSubject(t).then((r) => {
      setAvailable(t, r.status === 'ready')
      if (r.status === 'ready') useGLTF.preload(r.manifest.model)
    })
  })
}

async function swap(path: SubjectKey[], by: NavBy, selectId: string | null, intro: boolean): Promise<boolean> {
  const my = ++token
  const s = useStore.getState()
  const target = path[path.length - 1]
  const r = await probeSubject(target)
  if (r.status !== 'ready' || my !== token) return false
  s.setVeil(true)
  await sleep(320)
  if (my !== token) return false
  useStore.getState().loadSubject(target, r.manifest, path, by)
  useStore.setState({ selectedId: selectId })
  useStore.getState().setIntro(intro)
  syncUrl(path)
  const ok = await waitReady()
  if (my !== token) return false
  await sleep(80)
  useStore.getState().setVeil(false)
  return ok
}

export async function enter(partId: string, by: NavBy = 'user'): Promise<boolean> {
  const s = useStore.getState()
  const part = s.index?.parts.get(partId)
  if (!part?.drill || !s.manifest || s.veil) return false
  const target = part.drill
  const r = await probeSubject(target)
  if (r.status !== 'ready') return false
  via[s.path.length - 1] = partId
  s.select(partId)
  s.requestView('part', partId, false, { dive: true })
  const my = token
  await sleep(650)
  if (my !== token) return false
  return swap([...s.path, target], by, null, true)
}

export async function goToDepth(depth: number, by: NavBy = 'user'): Promise<boolean> {
  const s = useStore.getState()
  if (depth < 0 || depth >= s.path.length - 1 || s.veil) return false
  const from = s.path[depth + 1]
  const parentManifest = (await probeSubject(s.path[depth]))
  if (parentManifest.status !== 'ready') return false
  const sel = via[depth] ?? parentManifest.manifest.parts.find((p) => p.drill === from)?.id ?? null
  return swap(s.path.slice(0, depth + 1), by, sel, false)
}

export const up = (by: NavBy = 'user') => goToDepth(useStore.getState().path.length - 2, by)

export async function openPath(path: string[]): Promise<SubjectKey[]> {
  const [root, ...rest] = path
  const out: SubjectKey[] = [root as SubjectKey]
  for (const id of rest) {
    if (!isLevel(id)) break
    const r = await probeSubject(id)
    if (r.status !== 'ready' || r.manifest.parentLevel !== out[out.length - 1]) break
    out.push(id)
  }
  return out
}
