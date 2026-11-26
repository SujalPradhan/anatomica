import http from 'node:http'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'

const dir = fileURLToPath(new URL('../../app/public/models/', import.meta.url))
const port = Number(process.env.PORT ?? 8787)

function load(subject) {
  return JSON.parse(fs.readFileSync(`${dir}${subject}.manifest.json`, 'utf8'))
}

function tour(m) {
  const meshParts = m.parts.filter((p) => p.mesh)
  const layers = [...new Set(meshParts.map((p) => p.layer))].sort((a, b) => a - b)
  const byGroup = m.groups
    .map((g) => ({ g, ps: meshParts.filter((p) => p.group === g.id) }))
    .filter((x) => x.ps.length)
  const pick = (ps) => ps.find((p) => p.description) ?? ps[0]
  const steps = [{ say: `Welcome. This is the ${m.title}. Let's start with the whole thing before we look inside.`, actions: [{ type: 'showAll' }, { type: 'clear' }, { type: 'home' }, { type: 'explode', value: 0 }] }]
  if (layers.length > 1)
    steps.push({ say: 'Peeling back the outermost layer reveals the structure beneath it.', actions: [{ type: 'peel', value: 1 }] })
  steps.push({ say: 'Now the parts drift apart so you can see how they fit together.', actions: [{ type: 'peel', value: 0 }, { type: 'explode', value: 0.8 }] })
  byGroup.slice(0, 3).forEach(({ g, ps }, i) => {
    const p = pick(ps)
    steps.push({
      say: `${g.name}: ${p.description ?? `Here is the ${p.name.toLowerCase()}, one of its parts.`}`,
      actions: i === 0 ? [{ type: 'soloGroup', group: g.id }, { type: 'focus', id: p.id }] : [{ type: 'showAll' }, { type: 'soloGroup', group: g.id }, { type: 'select', id: p.id }, { type: 'focus', id: p.id }],
    })
  })
  const last = byGroup[byGroup.length - 1]
  steps.push({ say: 'Everything back together. Click any part to read more, or ask me a question.', actions: [{ type: 'showAll' }, { type: 'clear' }, { type: 'explode', value: 0 }, { type: 'home' }] })
  return steps.concat([]).filter(Boolean)
}

function chat(m, question) {
  const words = question.toLowerCase().split(/\W+/).filter((w) => w.length > 3).map((w) => w.replace(/s$/, ''))
  const hit = m.parts.find((p) => p.mesh && words.some((w) => p.name.toLowerCase().includes(w)))
  if (!hit) return [{ say: `I don't have a specific part for that, but the ${m.title} has ${m.groups.length} groups. Try a part name.`, actions: [{ type: 'home' }] }]
  return [
    { say: `${hit.name}: ${hit.description ?? 'This is one of the parts of the model.'}`, actions: [{ type: 'focus', id: hit.id }] },
  ]
}

http
  .createServer((req, res) => {
    if (req.method !== 'POST' || req.url !== '/api/guide') {
      res.writeHead(404, { 'content-type': 'application/json' }).end('{"error":"not found"}')
      return
    }
    let body = ''
    req.on('data', (c) => (body += c))
    req.on('end', () => {
      try {
        const r = JSON.parse(body)
        const m = load(r.subject)
        const last = [...r.messages].reverse().find((x) => x.role === 'user')?.content ?? ''
        const steps = r.mode === 'tour' ? tour(m) : chat(m, last)
        setTimeout(() => res.writeHead(200, { 'content-type': 'application/json' }).end(JSON.stringify({ steps, model: 'mock' })), Number(process.env.DELAY ?? 700))
      } catch (e) {
        res.writeHead(400, { 'content-type': 'application/json' }).end(JSON.stringify({ error: String(e.message) }))
      }
    })
  })
  .listen(port, () => console.log(`mock guide on ${port}`))
