import { Color, MeshPhysicalMaterial, type Material, type Mesh, type MeshStandardMaterial } from 'three'
import type { Manifest } from '../manifest'

export const ACCENT = '#5b9bff'

export interface GroupMaterials {
  base: Material
  dim: Material
  hover: Material
  selected: Material
  all: Material[]
}

const GHOST = new Color('#6f86d8')
const HSL = { h: 0, s: 0, l: 0 }

export function boost(hex: string): Color {
  const c = new Color(hex)
  c.getHSL(HSL)
  const s = Math.min(1, HSL.s * 1.18 + 0.04)
  const l = Math.min(0.72, Math.max(0.4, HSL.l * 0.96))
  return c.setHSL(HSL.h, s, l)
}

function ghostify<T extends Material>(m: T): T {
  m.transparent = true
  m.opacity = 0.16
  m.depthWrite = false
  return m
}

function makeBase(color: string, subject: Manifest['subject']): MeshPhysicalMaterial {
  const plane = subject === 'plane'
  const organic = subject !== 'plane' && subject !== 'earth' && subject !== 'solar'
  return new MeshPhysicalMaterial({
    color: boost(color),
    roughness: plane ? 0.3 : organic ? 0.46 : 0.4,
    metalness: plane ? 0.35 : 0.02,
    clearcoat: plane ? 0.7 : 0.35,
    clearcoatRoughness: plane ? 0.18 : 0.3,
    sheen: organic ? 0.3 : 0,
    sheenRoughness: 0.5,
    sheenColor: new Color('#ffffff'),
    envMapIntensity: 1.15,
  })
}

function link(base: Material, dim: Material, hover: Material, selected: Material): GroupMaterials {
  return { base, dim, hover, selected, all: [base, dim, hover, selected] }
}

export function createGroupMaterials(color: string, subject: Manifest['subject']): GroupMaterials {
  const base = makeBase(color, subject)
  const dim = ghostify(makeBase(color, subject))
  dim.color.lerp(GHOST, 0.55)
  dim.clearcoat = 0
  dim.metalness = base.metalness * 0.4
  const hover = makeBase(color, subject)
  hover.emissive = new Color(ACCENT)
  hover.emissiveIntensity = 0.16
  const selected = makeBase(color, subject)
  selected.emissive = new Color(ACCENT)
  selected.emissiveIntensity = 0.22
  return link(base, dim, hover, selected)
}

export function hasNativeLook(mesh: Mesh): boolean {
  const m = mesh.material as MeshStandardMaterial | MeshStandardMaterial[]
  if (!m || Array.isArray(m)) return false
  if (mesh.geometry.hasAttribute('color')) return true
  if (m.map || m.emissiveMap) return true
  return !!m.emissive && m.emissive.getHex() !== 0 && m.emissiveIntensity > 0
}

export function createNativeMaterials(mesh: Mesh): GroupMaterials {
  const src = mesh.material as MeshStandardMaterial
  const lit = src.emissive && src.emissive.getHex() !== 0
  const base = src.clone()
  base.envMapIntensity = 1.1
  const dim = ghostify(src.clone())
  dim.emissive = new Color(0x000000)
  dim.emissiveMap = null
  if (dim.color) dim.color.lerp(GHOST, 0.3)
  const hover = src.clone()
  const selected = src.clone()
  if (lit) {
    hover.emissiveIntensity = src.emissiveIntensity * 1.15
    selected.emissiveIntensity = src.emissiveIntensity * 1.3
  } else {
    hover.emissive = new Color(ACCENT)
    hover.emissiveIntensity = 0.2
    selected.emissive = new Color(ACCENT)
    selected.emissiveIntensity = 0.32
  }
  return link(base, dim, hover, selected)
}

export function createFallbackMaterials(subject: Manifest['subject']): GroupMaterials {
  return createGroupMaterials('#9aa7bd', subject)
}

export function disposeMaterials(m: GroupMaterials) {
  m.all.forEach((x) => x.dispose())
}
