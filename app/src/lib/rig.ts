import { Box3, Mesh, MathUtils, PropertyBinding, Vector3, type Object3D } from 'three'
import type { Manifest, Part, Vec3 } from '../manifest'
import {
  createFallbackMaterials,
  createGroupMaterials,
  createNativeMaterials,
  disposeMaterials,
  hasNativeLook,
  type GroupMaterials,
} from './materials'

export interface RigPart {
  part: Part | null
  root: Object3D
  meshes: Mesh[]
  origin: Vector3
  explode: Vector3
  minY: number
  variants: Map<Mesh, GroupMaterials>
}

export interface Rig {
  parts: RigPart[]
  byId: Map<string, RigPart>
  meshToPart: Map<Object3D, RigPart>
  box: Box3
  dispose: () => void
}

export function buildRig(root: Object3D, manifest: Manifest): Rig {
  root.updateMatrixWorld(true)
  const byName = new Map<string, Object3D>()
  root.traverse((o) => {
    if (o.name) byName.set(o.name, o)
  })

  const groupMats = new Map<string, GroupMaterials>()
  manifest.groups.forEach((g) => groupMats.set(g.id, createGroupMaterials(g.color, manifest.subject)))
  const native: GroupMaterials[] = []
  const fallback = createFallbackMaterials(manifest.subject)

  const parts: RigPart[] = []
  const byId = new Map<string, RigPart>()
  const meshToPart = new Map<Object3D, RigPart>()
  const claimed = new Set<Object3D>()

  for (const part of manifest.parts) {
    if (!part.mesh) continue
    const node = byName.get(part.mesh) ?? byName.get(PropertyBinding.sanitizeNodeName(part.mesh))
    if (!node) continue
    const meshes: Mesh[] = []
    node.traverse((o) => {
      if ((o as Mesh).isMesh) meshes.push(o as Mesh)
    })
    if (!meshes.length) continue
    const box = new Box3().setFromObject(node)
    const groupLook = groupMats.get(part.group) ?? fallback
    const variants = new Map<Mesh, GroupMaterials>()
    for (const m of meshes) {
      if (hasNativeLook(m)) {
        const nm = createNativeMaterials(m)
        native.push(nm)
        variants.set(m, nm)
      } else variants.set(m, groupLook)
    }
    const rp: RigPart = {
      part,
      root: node,
      meshes,
      origin: node.position.clone(),
      explode: new Vector3(...part.explode),
      minY: box.min.y,
      variants,
    }
    parts.push(rp)
    byId.set(part.id, rp)
    meshes.forEach((m) => {
      meshToPart.set(m, rp)
      claimed.add(m)
    })
  }

  root.traverse((o) => {
    if ((o as Mesh).isMesh && !claimed.has(o)) {
      const m = o as Mesh
      m.material = fallback.base
      m.raycast = () => {}
    }
  })

  const box = new Box3().setFromObject(root)

  return {
    parts,
    byId,
    meshToPart,
    box,
    dispose: () => {
      groupMats.forEach(disposeMaterials)
      native.forEach(disposeMaterials)
      disposeMaterials(fallback)
    },
  }
}

export function applyExplode(rig: Rig, t: number, plucks: Readonly<Record<string, Vec3>> = {}): number {
  let minY = Infinity
  for (const rp of rig.parts) {
    rp.root.position.copy(rp.origin).addScaledVector(rp.explode, t)
    const pl = rp.part ? plucks[rp.part.id] : undefined
    if (pl) rp.root.position.add(new Vector3(pl[0], pl[1], pl[2]))
    const y = rp.minY + rp.explode.y * t + (pl ? pl[1] : 0)
    if (y < minY) minY = y
  }
  return Number.isFinite(minY) ? minY : 0
}

export function clamp01(v: number) {
  return MathUtils.clamp(v, 0, 1)
}
