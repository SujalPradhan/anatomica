import { create } from 'zustand'
import type { GuideError, GuideMessage, GuideRequest, GuideResponse, GuideStep } from '../guide'
import { useStore } from '../store'
import { applyStep } from './guideRunner'
import { loadVoicePref, playClip, prefetchStep, saveVoicePref, stopVoice } from './voice'

type Pending = 'tour' | 'chat' | null
type Mode = 'tour' | 'chat' | 'dive'

interface GuideStore {
  tour: GuideStep[] | null
  tourMode: 'tour' | 'dive'
  tourIndex: number
  voice: boolean
  speaking: string | null
  preparing: string | null
  messages: GuideMessage[]
  pending: Pending
  tourError: string | null
  chatError: string | null
  autoplay: boolean
  startTour: () => void
  startDive: (focusId: string) => void
  stopTour: () => void
  setVoice: (v: boolean) => void
  goTo: (i: number) => void
  ask: (text: string) => void
  setAutoplay: (v: boolean) => void
  reset: () => void
}

let controller: AbortController | null = null
let timers: number[] = []
let runId = 0

function clearTimers() {
  timers.forEach((t) => window.clearTimeout(t))
  timers = []
}

function abort() {
  runId++
  stopVoice()
  controller?.abort()
  controller = null
  clearTimers()
}

function friendly(status: number, body: unknown, fallback: string): string {
  const msg = body && typeof body === 'object' && 'error' in body ? String((body as GuideError).error) : ''
  if (status === 503)
    return 'The AI guide is not switched on for this deployment yet (no key is configured on the server).'
  if (status === 429) return 'The guide is getting a lot of questions right now. Try again in a moment.'
  if (status >= 500 || status === 404) return msg && status !== 404 && status !== 502 ? msg : fallback
  return msg || fallback
}

const UNREACHABLE = 'The AI guide could not be reached. Check that the server is running, then try again.'

async function call(mode: Mode, messages: GuideMessage[], focusId?: string): Promise<GuideStep[]> {
  abort()
  const c = new AbortController()
  controller = c
  const s = useStore.getState()
  const body: GuideRequest = {
    subject: s.subjectId,
    mode,
    ...(focusId ? { focusId } : {}),
    messages: messages.slice(-10),
    state: {
      selectedId: s.selectedId,
      explode: s.explodeTarget,
      peel: s.peel,
      hiddenGroups: [...s.hiddenGroups],
      path: s.path,
    },
  }
  let res: Response
  try {
    res = await fetch('/api/guide', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
      signal: c.signal,
    })
  } catch (e) {
    if (c.signal.aborted) throw e
    throw new Error(UNREACHABLE)
  }
  let data: unknown = null
  try {
    data = await res.json()
  } catch {
    data = null
  }
  if (!res.ok || !data) throw new Error(friendly(res.status, data, UNREACHABLE))
  const steps = (data as GuideResponse).steps
  if (!Array.isArray(steps) || steps.length === 0) throw new Error('The guide did not have an answer for that. Try rephrasing.')
  if (controller === c) controller = null
  return steps.filter((st) => st && typeof st.say === 'string')
}

const isAbort = (e: unknown) => e instanceof DOMException && e.name === 'AbortError'
const text = (e: unknown) => (e instanceof Error ? e.message : UNREACHABLE)

const wait = (ms: number) => new Promise<void>((r) => window.setTimeout(r, ms))

export const useGuide = create<GuideStore>((set, get) => {
  const begin = (mode: 'tour' | 'dive', message: string, focusId?: string) => {
    set({ pending: 'tour', tourError: null, tour: null, tourIndex: 0, autoplay: false, speaking: null, tourMode: mode })
    call(mode, [{ role: 'user', content: message }], focusId)
      .then((steps) => {
        const st = useStore.getState()
        if (mode === 'tour') {
          st.showAll()
          st.setExplode(0)
          st.select(null)
          st.requestView('home')
        }
        set({ tour: steps, pending: null })
        get().goTo(0)
      })
      .catch((e) => {
        if (isAbort(e)) return
        set({ pending: null, tourError: text(e) })
      })
  }

  const speak = async (line: string, key: string, id: number, nextLine?: string) => {
    if (!get().voice) return 'off' as const
    if (nextLine) prefetchStep(nextLine)
    set({ preparing: key })
    const r = await playClip(line, () => {
      if (id === runId) set({ preparing: null, speaking: key })
    })
    if (id === runId) set({ speaking: null, preparing: null })
    return r
  }

  return {
    tour: null,
    tourMode: 'tour',
    tourIndex: 0,
    voice: loadVoicePref(),
    speaking: null,
    preparing: null,
    messages: [],
    pending: null,
    tourError: null,
    chatError: null,
    autoplay: false,
    startTour: () => begin('tour', 'Give me a guided tour of this model, from the outside in.'),
    startDive: (focusId) => {
      const name = useStore.getState().index?.parts.get(focusId)?.name ?? 'this part'
      useStore.getState().select(focusId, { reveal: true })
      begin('dive', `Take me on a deep dive into ${name}, all the way down.`, focusId)
    },
    stopTour: () => {
      abort()
      set({ tour: null, tourIndex: 0, pending: null, tourError: null, autoplay: false, speaking: null, preparing: null })
    },
    setVoice: (v) => {
      saveVoicePref(v)
      if (!v) {
        stopVoice()
        set({ voice: false, speaking: null, preparing: null })
      } else set({ voice: true })
    },
    goTo: (i) => {
      const { tour } = get()
      if (!tour || i < 0 || i >= tour.length) return
      const id = ++runId
      stopVoice()
      set({ tourIndex: i, speaking: null, preparing: null })
      const done = applyStep(tour[i], () => id === runId)
      speak(tour[i].say, `tour:${i}`, id, tour[i + 1]?.say).then(async (r) => {
        await done
        if (id !== runId || r !== 'ended' || i >= tour.length - 1) return
        get().goTo(i + 1)
      })
    },
    ask: (q) => {
      const clean = q.trim()
      if (!clean || get().pending === 'chat') return
      const messages: GuideMessage[] = [...get().messages, { role: 'user', content: clean }]
      set({ messages, pending: 'chat', chatError: null, autoplay: false })
      call('chat', messages)
        .then(async (steps) => {
          clearTimers()
          const id = ++runId
          stopVoice()
          for (let i = 0; i < steps.length; i++) {
            if (id !== runId) return
            const st = steps[i]
            const last = i === steps.length - 1
            const done = applyStep(st, () => id === runId)
            set((s) => ({ messages: [...s.messages, { role: 'guide', content: st.say }], pending: last ? null : 'chat' }))
            const key = `chat:${get().messages.length - 1}`
            const r = await speak(st.say, key, id, steps[i + 1]?.say)
            await done
            if (id !== runId) return
            if (!last && r !== 'ended') await wait(2600)
          }
        })
        .catch((e) => {
          if (isAbort(e)) return
          set({ pending: null, chatError: text(e) })
        })
    },
    setAutoplay: (v) => set({ autoplay: v }),
    reset: () => {
      abort()
      set({ tour: null, tourIndex: 0, messages: [], pending: null, tourError: null, chatError: null, autoplay: false, speaking: null, preparing: null })
    },
  }
})

let lastPath = useStore.getState().path.join('>')
useStore.subscribe((s) => {
  const key = s.path.join('>')
  if (key !== lastPath) {
    lastPath = key
    if (s.navBy !== 'guide') useGuide.getState().reset()
  }
})
