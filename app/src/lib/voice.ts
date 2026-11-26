const clips = new Map<string, Promise<string | null>>()
let audio: HTMLAudioElement | null = null
let session = 0
let release: ((r: ClipResult) => void) | null = null

export type ClipResult = 'ended' | 'failed' | 'stopped'

const MAX = 400
const MIN = 28

export function splitSentences(text: string): string[] {
  const raw = text.replace(/\s+/g, ' ').trim().match(/[^.!?]+[.!?]+["')\]]*|[^.!?]+$/g) ?? []
  const out: string[] = []
  let cur = ''
  for (const part of raw.map((x) => x.trim()).filter(Boolean)) {
    const pieces: string[] = []
    let rest = part
    while (rest.length > MAX) {
      const cut = rest.lastIndexOf(' ', MAX)
      pieces.push(rest.slice(0, cut > 0 ? cut : MAX))
      rest = rest.slice(cut > 0 ? cut : MAX).trim()
    }
    pieces.push(rest)
    for (const piece of pieces) {
      if (cur && (cur.length >= MIN || cur.length + 1 + piece.length > MAX)) {
        out.push(cur)
        cur = piece
      } else cur = cur ? `${cur} ${piece}` : piece
    }
  }
  if (cur) out.push(cur)
  return out
}

export function fetchClip(text: string): Promise<string | null> {
  const body = text.trim()
  let p = clips.get(body)
  if (!p) {
    p = fetch('/api/tts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: body }),
    })
      .then(async (res) => {
        const type = res.headers.get('content-type') ?? ''
        if (!res.ok || !type.includes('audio')) throw new Error('tts')
        return URL.createObjectURL(await res.blob())
      })
      .catch(() => {
        clips.delete(body)
        return null
      })
    clips.set(body, p)
  }
  return p
}

export function stopVoice() {
  session++
  const a = audio
  const r = release
  audio = null
  release = null
  if (a) {
    a.onended = null
    a.onerror = null
    a.pause()
  }
  r?.('stopped')
}

function playUrl(url: string): Promise<ClipResult> {
  return new Promise<ClipResult>((resolve) => {
    const a = new Audio(url)
    audio = a
    release = resolve
    const done = (r: ClipResult) => {
      if (audio === a) {
        audio = null
        release = null
      }
      resolve(r)
    }
    a.onended = () => done('ended')
    a.onerror = () => done('failed')
    a.play().catch(() => done('failed'))
  })
}

export function prefetchStep(text: string) {
  splitSentences(text).forEach((s) => fetchClip(s))
}

export async function playClip(text: string, onStart?: () => void): Promise<ClipResult> {
  stopVoice()
  const my = ++session
  const parts = splitSentences(text)
  if (!parts.length) return 'failed'
  const urls = parts.map((p) => fetchClip(p))
  let started = false
  for (const u of urls) {
    const url = await u
    if (my !== session) return 'stopped'
    if (!url) return started ? 'ended' : 'failed'
    if (!started) {
      started = true
      onStart?.()
    }
    const r = await playUrl(url)
    if (my !== session) return 'stopped'
    if (r !== 'ended') return started && r === 'failed' ? 'ended' : r
  }
  return 'ended'
}

const KEY = 'anatomica.voice'

export function loadVoicePref(): boolean {
  try {
    return window.localStorage.getItem(KEY) !== 'off'
  } catch {
    return true
  }
}

export function saveVoicePref(on: boolean) {
  try {
    window.localStorage.setItem(KEY, on ? 'on' : 'off')
  } catch {
    return
  }
}
