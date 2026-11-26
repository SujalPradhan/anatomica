import http from 'node:http'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { patchManifest, SOURCE } from './fixtures.mjs'

const dir = fileURLToPath(new URL('../../app/public/models/', import.meta.url))
const port = Number(process.env.PORT ?? 8788)

function load(subject) {
  const src = SOURCE[subject] ?? subject
  return patchManifest(subject, JSON.parse(fs.readFileSync(`${dir}${src}.manifest.json`, 'utf8')))
}

function wav(seconds = 1.2, rate = 24000) {
  const n = Math.floor(seconds * rate)
  const buf = Buffer.alloc(44 + n * 2)
  buf.write('RIFF', 0)
  buf.writeUInt32LE(36 + n * 2, 4)
  buf.write('WAVEfmt ', 8)
  buf.writeUInt32LE(16, 16)
  buf.writeUInt16LE(1, 20)
  buf.writeUInt16LE(1, 22)
  buf.writeUInt32LE(rate, 24)
  buf.writeUInt32LE(rate * 2, 28)
  buf.writeUInt16LE(2, 32)
  buf.writeUInt16LE(16, 34)
  buf.write('data', 36)
  buf.writeUInt32LE(n * 2, 40)
  for (let i = 0; i < n; i++) buf.writeInt16LE(Math.round(Math.sin((i / rate) * 440 * 2 * Math.PI) * 3000 * Math.min(1, (n - i) / 2000)), 44 + i * 2)
  return buf
}

function steps(r) {
  const m = load(r.subject)
  const path = r.state?.path ?? [r.subject]
  const here = path[path.length - 1]
  const drills = m.parts.filter((p) => p.drill)
  const d = drills[0]
  if (r.mode === 'dive') {
    return [
      { say: 'Starting at this part.', actions: [{ type: 'focus', id: r.focusId ?? d.id }] },
      { say: 'Going inside it.', actions: [{ type: 'enter', id: r.focusId ?? d.id }] },
      { say: 'And one level deeper.', actions: [{ type: 'enter', id: load('head').parts.find((p) => p.drill).id }, { type: 'home' }] },
      { say: 'Now back up.', actions: [{ type: 'up' }, { type: 'up' }] },
    ]
  }
  if (r.mode === 'tour') {
    const s = [{ say: `Welcome to the ${m.title}.`, actions: [{ type: 'home' }] }]
    if (d) {
      s.push({ say: 'Let us go inside.', actions: [{ type: 'enter', id: d.id }, { type: 'focus', id: load('head').parts.find((p) => p.mesh).id }] })
      s.push({ say: 'Back out again.', actions: [{ type: 'up' }] })
    }
    s.push({ say: 'That is the tour.', actions: [{ type: 'home' }] })
    return s
  }
  return [{ say: `You are in ${here}.`, actions: d ? [{ type: 'enter', id: d.id }] : [{ type: 'home' }] }]
}

http
  .createServer((req, res) => {
    if (req.method !== 'POST') return res.writeHead(404).end('{"error":"not found"}')
    let body = ''
    req.on('data', (c) => (body += c))
    req.on('end', () => {
      try {
        const r = JSON.parse(body)
        if (req.url === '/api/tts') {
          if (process.env.TTS_FAIL) return res.writeHead(500, { 'content-type': 'application/json' }).end('{"error":"x"}')
          console.log('tts', r.text.slice(0, 40))
          return res.writeHead(200, { 'content-type': 'audio/wav' }).end(wav(Number(process.env.CLIP ?? 1.2)))
        }
        if (req.url === '/api/guide') {
          console.log('guide', r.mode, JSON.stringify(r.state?.path), r.focusId ?? '')
          return setTimeout(() => res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify({ steps: steps(r), model: 'mock' })), 300)
        }
        res.writeHead(404).end('{"error":"not found"}')
      } catch (e) {
        res.writeHead(400, { 'content-type': 'application/json' }).end(JSON.stringify({ error: String(e.message) }))
      }
    })
  })
  .listen(port, () => console.log(`mock levels on ${port}`))
