export function patchManifest(subject, m) {
  const meshParts = m.parts.filter((p) => p.mesh)
  if (subject === 'body') {
    for (const p of m.parts) if (p.id === 'FMA7088' || p.id === 'FMA7197') p.drill = 'head'
    return m
  }
  if (subject === 'head') {
    const out = structuredClone(m)
    out.subject = 'head'
    out.parentLevel = 'body'
    out.title = 'Head'
    out.scale = 'Test level, about 24 mm across'
    const target = out.parts.find((p) => p.mesh)
    target.drill = 'eye'
    return out
  }
  if (subject === 'eye') {
    const out = structuredClone(m)
    out.subject = 'eye'
    out.parentLevel = 'head'
    out.title = 'Eye'
    out.scale = 'Test eye, about 24 mm'
    return out
  }
  return m
}

export const SOURCE = { head: 'cell', eye: 'plane' }
