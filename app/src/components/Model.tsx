import { Fragment, useEffect, useLayoutEffect, useMemo, useState } from 'react'
import { createPortal, useFrame, useThree, type ThreeEvent } from '@react-three/fiber'
import { Bvh, Outlines, useGLTF } from '@react-three/drei'
import { Box3, MathUtils, Sphere, Vector3 } from 'three'
import type { Manifest } from '../manifest'
import { isPartVisible, useStore } from '../store'
import { registry } from '../registry'
import { buildRig, applyExplode, type Rig } from '../lib/rig'
import { ACCENT } from '../lib/materials'
import { usePluck } from '../lib/pluck'
import { enter, prefetchTargets } from '../lib/nav'

useGLTF.setDecoderPath('/draco/')

function cycle(phase: number): number {
  const ease = (x: number) => x * x * (3 - 2 * x)
  if (phase < 0.38) return ease(phase / 0.38)
  if (phase < 0.52) return 1
  if (phase < 0.9) return 1 - ease((phase - 0.52) / 0.38)
  return 0
}

function SelectionOutline({ rig }: { rig: Rig }) {
  const selectedId = useStore((s) => s.selectedId)
  const rp = selectedId ? rig.byId.get(selectedId) : undefined
  if (!rp) return null
  return (
    <>
      {rp.meshes.map((m) => (
        <Fragment key={m.uuid}>
          {createPortal(<Outlines angle={0} thickness={3} color={ACCENT} screenspace={false} />, m)}
        </Fragment>
      ))}
    </>
  )
}

export function Model({ manifest }: { manifest: Manifest }) {
  const gltf = useGLTF(manifest.model)
  const gl = useThree((s) => s.gl)
  const invalidate = useThree((s) => s.invalidate)
  const root = useMemo(() => gltf.scene.clone(true), [gltf.scene])
  const rig = useMemo(() => buildRig(root, manifest), [root, manifest])
  const [current] = useState({ t: 0, phase: 0, playing: false, applied: -1, plucks: {} as ReturnType<typeof useStore.getState>['plucks'] })
  usePluck(rig, root)

  useEffect(() => () => rig.dispose(), [rig])

  useLayoutEffect(() => {
    const store = useStore.getState()
    registry.home.center = rig.box.getCenter(registry.home.center)
    registry.home.radius = Math.max(0.01, rig.box.getBoundingSphere(new Sphere()).radius)
    registry.home.box.copy(rig.box)
    registry.groundY = rig.box.min.y
    const pts: Vector3[] = []
    const spreadPts: Vector3[] = []
    rig.parts.forEach((rp) => {
      const b = new Box3().setFromObject(rp.root)
      b.translate(new Vector3().copy(rp.root.position).sub(rp.origin).negate())
      for (let i = 0; i < 8; i++) {
        const p = new Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z)
        pts.push(p)
        spreadPts.push(p.clone().add(rp.explode))
      }
    })
    registry.home.pts = pts
    registry.spreadPts = spreadPts
    registry.getPartBox = (id) => {
      const b = new Box3()
      const rp = rig.byId.get(id)
      if (rp) {
        rp.meshes.forEach((m) => b.expandByObject(m))
        return b
      }
      const parentOf = new Map(manifest.parts.map((p) => [p.id, p.parent]))
      const under = (pid: string | null): boolean => {
        for (let cur = pid, n = 0; cur && n < 32; cur = parentOf.get(cur) ?? null, n++) if (cur === id) return true
        return false
      }
      rig.parts.forEach((child) => {
        if (child.part && under(child.part.parent)) child.meshes.forEach((m) => b.expandByObject(m))
      })
      return b.isEmpty() ? null : b
    }
    current.t = 0
    current.applied = -1
    store.setReady(true)
    const intro = store.introPending
    if (intro) store.setIntro(false)
    store.requestView('home', null, !intro, { intro })
    const pending = useStore.getState().selectedId
    if (pending && rig.byId.has(pending)) store.requestView('part', pending)
    return () => {
      useStore.getState().setReady(false)
    }
  }, [rig, current])

  useEffect(() => {
    prefetchTargets()
  }, [rig])

  useLayoutEffect(() => {
    const apply = () => {
      const s = useStore.getState()
      const { selectedId, hoveredId } = s
      for (const rp of rig.parts) {
        const part = rp.part!
        const visible = isPartVisible(s, part.group, part.id, part.layer)
        for (const m of rp.meshes) {
          const look = rp.variants.get(m)!
          const material =
            part.id === selectedId
              ? look.selected
              : part.id === hoveredId
                ? look.hover
                : selectedId
                  ? look.dim
                  : look.base
          if (m.material !== material) m.material = material
          if (m.visible !== visible) {
            m.visible = visible
            m.layers.set(visible ? 0 : 1)
          }
        }
      }
      gl.domElement.style.cursor = hoveredId ? 'pointer' : ''
      invalidate()
    }
    apply()
    let prev = useStore.getState()
    const unsub = useStore.subscribe((s) => {
      if (
        s.selectedId !== prev.selectedId ||
        s.hoveredId !== prev.hoveredId ||
        s.hiddenGroups !== prev.hiddenGroups ||
        s.hiddenParts !== prev.hiddenParts ||
        s.isolatedId !== prev.isolatedId ||
        s.peel !== prev.peel
      )
        apply()
      prev = s
    })
    return () => {
      unsub()
      gl.domElement.style.cursor = ''
    }
  }, [rig, gl, invalidate])

  useFrame((_, delta) => {
    const dt = Math.min(delta, 0.05)
    const s = useStore.getState()
    if (s.playing) {
      if (!current.playing) current.phase = 0
      current.phase = (current.phase + dt / 7) % 1
      s.setExplode(cycle(current.phase))
    }
    current.playing = s.playing
    const target = s.explodeTarget
    let next = MathUtils.damp(current.t, target, 6, dt)
    if (Math.abs(next - target) < 0.0004) next = target
    current.t = next
    registry.explodeT = next
    if (s.plucks !== current.plucks) {
      current.plucks = s.plucks
      current.applied = -1
    }
    if (next !== current.applied) {
      current.applied = next
      registry.groundY = applyExplode(rig, next, s.plucks)
    }
  })

  const onMove = (e: ThreeEvent<PointerEvent>) => {
    e.stopPropagation()
    const rp = rig.meshToPart.get(e.object)
    useStore.getState().hover(rp?.part?.id ?? null)
  }

  const onClick = (e: ThreeEvent<MouseEvent>) => {
    if (e.delta > 4) return
    e.stopPropagation()
    const rp = rig.meshToPart.get(e.object)
    if (rp?.part) useStore.getState().select(rp.part.id)
  }

  const onDouble = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation()
    const rp = rig.meshToPart.get(e.object)
    const part = rp?.part
    if (!part) return
    const st = useStore.getState()
    if (part.drill && st.available[part.drill]) enter(part.id)
    else st.select(part.id, { focus: true })
  }

  return (
    <Bvh firstHitOnly>
      <primitive
        object={root}
        onPointerMove={onMove}
        onPointerOut={() => useStore.getState().hover(null)}
        onClick={onClick}
        onDoubleClick={onDouble}
      />
      <SelectionOutline rig={rig} />
    </Bvh>
  )
}
