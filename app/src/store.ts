import { create } from 'zustand'
import type { Manifest, SubjectKey, Vec3 } from './manifest'
import { buildIndex, type ManifestIndex } from './lib/manifestIndex'
import type { SubjectId } from './subjects'

export type Sheet = 'layers' | 'details' | null
export type RightTab = 'details' | 'guide'

export interface ViewRequest {
  kind: 'home' | 'part'
  id: string | null
  instant: boolean
  n: number
  intro?: boolean
  dive?: boolean
}

interface SelectOptions {
  reveal?: boolean
  focus?: boolean
}

export type NavBy = 'user' | 'guide'

interface State {
  subjectId: SubjectId
  path: SubjectKey[]
  navBy: NavBy
  veil: boolean
  introPending: boolean
  available: Readonly<Record<string, boolean>>
  plucks: Readonly<Record<string, Vec3>>
  manifest: Manifest | null
  index: ManifestIndex | null
  selectedId: string | null
  hoveredId: string | null
  hiddenGroups: ReadonlySet<string>
  hiddenParts: ReadonlySet<string>
  isolatedId: string | null
  peel: number
  explodeTarget: number
  playing: boolean
  ready: boolean
  sheet: Sheet
  rightTab: RightTab
  view: ViewRequest
  loadSubject: (id: SubjectId, manifest: Manifest | null, path?: SubjectKey[], by?: NavBy) => void
  setVeil: (v: boolean) => void
  setIntro: (v: boolean) => void
  setAvailable: (id: string, v: boolean) => void
  setPluck: (id: string, v: Vec3 | null) => void
  clearPlucks: () => void
  select: (id: string | null, options?: SelectOptions) => void
  hover: (id: string | null) => void
  toggleGroup: (groupId: string) => void
  soloGroup: (groupId: string) => void
  hidePart: (id: string) => void
  isolate: (id: string | null) => void
  showAll: () => void
  setExplode: (v: number) => void
  setPlaying: (v: boolean) => void
  setPeel: (v: number) => void
  setReady: (v: boolean) => void
  setSheet: (v: Sheet) => void
  setRightTab: (v: RightTab) => void
  setGroupHidden: (groupId: string, hidden: boolean) => void
  requestView: (kind: 'home' | 'part', id?: string | null, instant?: boolean, flags?: { intro?: boolean; dive?: boolean }) => void
}

const empty: ReadonlySet<string> = new Set()

export const useStore = create<State>((set, get) => ({
  subjectId: 'body',
  path: ['body'],
  navBy: 'user',
  veil: false,
  introPending: false,
  available: {},
  plucks: {},
  manifest: null,
  index: null,
  selectedId: null,
  hoveredId: null,
  hiddenGroups: empty,
  hiddenParts: empty,
  isolatedId: null,
  peel: 0,
  explodeTarget: 0,
  playing: false,
  ready: false,
  sheet: null,
  rightTab: 'details',
  view: { kind: 'home', id: null, instant: true, n: 0 },

  loadSubject: (id, manifest, path, by = 'user') =>
    set({
      subjectId: id,
      path: path ?? [id],
      navBy: by,
      plucks: {},
      manifest,
      index: manifest ? buildIndex(manifest) : null,
      selectedId: null,
      hoveredId: null,
      hiddenGroups: empty,
      hiddenParts: empty,
      isolatedId: null,
      peel: 0,
      explodeTarget: 0,
      playing: false,
      ready: false,
      sheet: null,
    }),

  select: (id, options = {}) => {
    const s = get()
    if (!id) {
      set({ selectedId: null })
      return
    }
    const patch: Partial<State> = { selectedId: id }
    const part = s.index?.parts.get(id)
    if (options.reveal && part && s.index) {
      if (s.hiddenGroups.has(part.group)) {
        const g = new Set(s.hiddenGroups)
        g.delete(part.group)
        patch.hiddenGroups = g
      }
      if (s.hiddenParts.has(id)) {
        const h = new Set(s.hiddenParts)
        h.delete(id)
        patch.hiddenParts = h
      }
      patch.isolatedId = null
      const idx = s.index.layers.indexOf(part.layer)
      const maxPeel = s.index.layers.length - idx - 1
      if (s.peel > maxPeel) patch.peel = maxPeel
    }
    set(patch)
    if (options.focus) get().requestView('part', id)
  },

  hover: (id) => {
    if (get().hoveredId !== id) set({ hoveredId: id })
  },

  toggleGroup: (groupId) => {
    const g = new Set(get().hiddenGroups)
    if (g.has(groupId)) g.delete(groupId)
    else g.add(groupId)
    set({ hiddenGroups: g, isolatedId: null })
  },

  soloGroup: (groupId) => {
    const { index, hiddenGroups } = get()
    if (!index) return
    const others = [...index.groups.keys()].filter((k) => k !== groupId)
    const isSolo = !hiddenGroups.has(groupId) && others.every((k) => hiddenGroups.has(k))
    set({ hiddenGroups: isSolo ? empty : new Set(others), isolatedId: null })
  },

  hidePart: (id) => {
    const h = new Set(get().hiddenParts)
    h.add(id)
    set({ hiddenParts: h, selectedId: get().selectedId === id ? null : get().selectedId })
  },

  isolate: (id) => set({ isolatedId: get().isolatedId === id ? null : id }),

  showAll: () => set({ hiddenGroups: empty, hiddenParts: empty, isolatedId: null, peel: 0 }),

  setExplode: (v) => set({ explodeTarget: v }),
  setPlaying: (v) => set({ playing: v }),
  setPeel: (v) => set({ peel: v }),
  setReady: (v) => set({ ready: v }),
  setSheet: (v) => set({ sheet: v }),
  setRightTab: (v) => set({ rightTab: v }),
  setGroupHidden: (groupId, hidden) => {
    const g = new Set(get().hiddenGroups)
    if (hidden) g.add(groupId)
    else g.delete(groupId)
    set({ hiddenGroups: g, isolatedId: null })
  },
  setVeil: (v) => set({ veil: v }),
  setIntro: (v) => set({ introPending: v }),
  setAvailable: (id, v) => {
    if (get().available[id] !== v) set({ available: { ...get().available, [id]: v } })
  },
  setPluck: (id, v) => {
    const next = { ...get().plucks }
    if (v) next[id] = v
    else delete next[id]
    set({ plucks: next })
  },
  clearPlucks: () => set({ plucks: {} }),
  requestView: (kind, id = null, instant = false, flags = {}) =>
    set({ view: { kind, id, instant, n: get().view.n + 1, ...flags } }),
}))

export function isPartVisible(
  s: Pick<State, 'hiddenGroups' | 'hiddenParts' | 'isolatedId' | 'peel' | 'index'>,
  groupId: string,
  partId: string,
  layer: number,
): boolean {
  if (s.isolatedId) return s.isolatedId === partId
  if (s.hiddenGroups.has(groupId) || s.hiddenParts.has(partId)) return false
  if (s.peel > 0 && s.index) {
    const idx = s.index.layers.indexOf(layer)
    if (idx >= s.index.layers.length - s.peel) return false
  }
  return true
}
