import type { Part } from '../manifest'

function score(name: string, query: string): number {
  const n = name.toLowerCase()
  const q = query.toLowerCase().trim()
  if (!q) return 0
  if (n === q) return 1000
  if (n.startsWith(q)) return 900 - n.length
  const idx = n.indexOf(q)
  if (idx >= 0) {
    const wordStart = idx === 0 || n[idx - 1] === ' ' || n[idx - 1] === '-'
    return (wordStart ? 800 : 700) - idx - n.length * 0.1
  }
  const tokens = q.split(/\s+/)
  if (tokens.length > 1 && tokens.every((t) => n.includes(t))) return 600 - n.length * 0.1
  let qi = 0
  let streak = 0
  let total = 0
  let last = -2
  for (let i = 0; i < n.length && qi < q.length; i++) {
    if (n[i] === q[qi]) {
      streak = last === i - 1 ? streak + 1 : 1
      total += streak
      last = i
      qi++
    }
  }
  if (qi < q.length) return 0
  return 100 + total * 4 - n.length * 0.2
}

export function searchParts(parts: Part[], query: string, limit = 8): Part[] {
  if (!query.trim()) return []
  const scored: { p: Part; s: number }[] = []
  for (const p of parts) {
    const s = score(p.name, query)
    if (s > 0) scored.push({ p, s })
  }
  scored.sort((a, b) => b.s - a.s)
  return scored.slice(0, limit).map((x) => x.p)
}
