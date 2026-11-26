import type { Manifest, LevelId, RootId } from './manifest'

export type SubjectId = Manifest['subject']

export interface SubjectDef {
  id: RootId
  label: string
  manifestUrl: string
}

export const SUBJECTS: SubjectDef[] = [
  { id: 'body', label: 'Human body', manifestUrl: '/models/body.manifest.json' },
  { id: 'plane', label: 'Aeroplane', manifestUrl: '/models/plane.manifest.json' },
  { id: 'cell', label: 'Cell', manifestUrl: '/models/cell.manifest.json' },
  { id: 'earth', label: 'Earth', manifestUrl: '/models/earth.manifest.json' },
  { id: 'solar', label: 'Solar system', manifestUrl: '/models/solar.manifest.json' },
]

export const LEVELS: LevelId[] = [
  'head', 'eye', 'retina', 'rod', 'brain', 'cortex', 'neuron', 'synapse', 'heart', 'heartwall', 'myocyte', 'sarcomere',
]

export const isLevel = (id: string): id is LevelId => (LEVELS as string[]).includes(id)

export type SubjectResult =
  | { status: 'ready'; manifest: Manifest }
  | { status: 'missing' }
  | { status: 'error'; message: string }

const RETRY_MS = 15000
const cache = new Map<string, { at: number; p: Promise<SubjectResult> }>()

async function load(url: string): Promise<SubjectResult> {
  try {
    const res = await fetch(url, { cache: 'no-cache' })
    const type = res.headers.get('content-type') ?? ''
    if (!res.ok || type.includes('text/html')) return { status: 'missing' }
    const manifest = (await res.json()) as Manifest
    const head = await fetch(manifest.model, { method: 'HEAD' })
    const modelType = head.headers.get('content-type') ?? ''
    if (!head.ok || modelType.includes('text/html')) return { status: 'missing' }
    return { status: 'ready', manifest }
  } catch (e) {
    if (e instanceof SyntaxError) return { status: 'missing' }
    return { status: 'error', message: e instanceof Error ? e.message : 'Unknown error' }
  }
}

export function probeSubject(id: SubjectId): Promise<SubjectResult> {
  const hit = cache.get(id)
  if (hit) {
    const age = Date.now() - hit.at
    const settled = hit.p.then((r) => r.status === 'ready' || age < RETRY_MS)
    return settled.then((keep) => (keep ? hit.p : refresh(id)))
  }
  return refresh(id)
}

function refresh(id: SubjectId): Promise<SubjectResult> {
  const def = SUBJECTS.find((s) => s.id === id)
  const p = load(def ? def.manifestUrl : `/models/${id}.manifest.json`)
  cache.set(id, { at: Date.now(), p })
  return p
}

export function forgetSubject(id: SubjectId) {
  cache.delete(id)
}
