import type { Group, Manifest, Part } from '../manifest'

export interface ManifestIndex {
  parts: Map<string, Part>
  groups: Map<string, Group>
  children: Map<string, string[]>
  groupRoots: Map<string, string[]>
  groupCounts: Map<string, number>
  meshParts: Part[]
  layers: number[]
  layerGroups: Map<number, string[]>
}

export function buildIndex(manifest: Manifest): ManifestIndex {
  const parts = new Map<string, Part>()
  const groups = new Map<string, Group>()
  manifest.groups.forEach((g) => groups.set(g.id, g))
  manifest.parts.forEach((p) => parts.set(p.id, p))

  const children = new Map<string, string[]>()
  const groupRoots = new Map<string, string[]>()
  const groupCounts = new Map<string, number>()
  const layerSet = new Set<number>()
  const layerGroups = new Map<number, string[]>()
  const meshParts: Part[] = []

  for (const p of manifest.parts) {
    const parent = p.parent ? parts.get(p.parent) : undefined
    if (parent && parent.group === p.group) {
      const list = children.get(parent.id) ?? []
      list.push(p.id)
      children.set(parent.id, list)
    } else {
      const list = groupRoots.get(p.group) ?? []
      list.push(p.id)
      groupRoots.set(p.group, list)
    }
    if (p.mesh) {
      meshParts.push(p)
      groupCounts.set(p.group, (groupCounts.get(p.group) ?? 0) + 1)
      layerSet.add(p.layer)
      const lg = layerGroups.get(p.layer) ?? []
      if (!lg.includes(p.group)) lg.push(p.group)
      layerGroups.set(p.layer, lg)
    }
  }

  return {
    parts,
    groups,
    children,
    groupRoots,
    groupCounts,
    meshParts,
    layers: [...layerSet].sort((a, b) => a - b),
    layerGroups,
  }
}

export function ancestorsOf(index: ManifestIndex, id: string): Part[] {
  const out: Part[] = []
  const seen = new Set<string>()
  let cur = index.parts.get(id)?.parent ?? null
  while (cur && !seen.has(cur)) {
    seen.add(cur)
    const p = index.parts.get(cur)
    if (!p) break
    out.unshift(p)
    cur = p.parent
  }
  return out
}
