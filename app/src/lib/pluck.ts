import { useEffect } from 'react'
import { useThree } from '@react-three/fiber'
import { Plane, Raycaster, Vector2, Vector3, type Object3D } from 'three'
import type { OrbitControls } from 'three-stdlib'
import type { Rig } from './rig'
import { useStore } from '../store'

const HOLD_MS = 400
const SLOP = 8

export function usePluck(rig: Rig, root: Object3D) {
  const gl = useThree((s) => s.gl)
  const camera = useThree((s) => s.camera)
  const controls = useThree((s) => s.controls) as OrbitControls | null

  useEffect(() => {
    if (!controls) return
    const el = gl.domElement
    const host = el.parentElement ?? el
    const raycaster = new Raycaster()
    const ndc = new Vector2()
    const plane = new Plane()
    const hit = new Vector3()
    const startHit = new Vector3()
    let drag: { id: string; start: [number, number, number]; pointer: number } | null = null
    let hold: { timer: number; x: number; y: number; pointer: number } | null = null

    const aim = (e: PointerEvent) => {
      const r = el.getBoundingClientRect()
      ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1)
      raycaster.setFromCamera(ndc, camera)
    }

    const pick = (e: PointerEvent, prefer: string | null) => {
      aim(e)
      const hits = raycaster.intersectObject(root, true)
      let first: { id: string; point: Vector3 } | null = null
      for (const h of hits) {
        const id = rig.meshToPart.get(h.object)?.part?.id
        if (!id) continue
        if (id === prefer) return { id, point: h.point.clone() }
        if (!first) first = { id, point: h.point.clone() }
      }
      return first
    }

    const move = (e: PointerEvent) => {
      if (!drag || e.pointerId !== drag.pointer) return
      aim(e)
      if (!raycaster.ray.intersectPlane(plane, hit)) return
      const d = hit.sub(startHit)
      useStore.getState().setPluck(drag.id, [drag.start[0] + d.x, drag.start[1] + d.y, drag.start[2] + d.z])
    }

    const end = (e: PointerEvent) => {
      if (!drag || e.pointerId !== drag.pointer) return
      drag = null
      controls.enabled = true
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', end)
      window.removeEventListener('pointercancel', end)
    }

    const begin = (id: string, point: Vector3, pointer: number) => {
      const start = useStore.getState().plucks[id] ?? [0, 0, 0]
      drag = { id, start: [start[0], start[1], start[2]], pointer }
      startHit.copy(point)
      plane.setFromNormalAndCoplanarPoint(camera.getWorldDirection(new Vector3()).negate(), point)
      controls.enabled = false
      window.addEventListener('pointermove', move)
      window.addEventListener('pointerup', end)
      window.addEventListener('pointercancel', end)
    }

    const cancelHold = () => {
      if (!hold) return
      window.clearTimeout(hold.timer)
      hold = null
      window.removeEventListener('pointermove', holdMove)
      window.removeEventListener('pointerup', cancelHold)
      window.removeEventListener('pointercancel', cancelHold)
    }

    const holdMove = (e: PointerEvent) => {
      if (hold && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) > SLOP) cancelHold()
    }

    const down = (e: PointerEvent) => {
      if (drag || !e.isPrimary) return
      const picked = pick(e, useStore.getState().selectedId)
      if (!picked) return
      if (e.pointerType === 'touch') {
        cancelHold()
        const pointer = e.pointerId
        hold = {
          x: e.clientX,
          y: e.clientY,
          pointer,
          timer: window.setTimeout(() => {
            cancelHold()
            const s = useStore.getState()
            s.select(picked.id, { reveal: true })
            if (navigator.vibrate) navigator.vibrate(12)
            begin(picked.id, picked.point, pointer)
          }, HOLD_MS),
        }
        window.addEventListener('pointermove', holdMove)
        window.addEventListener('pointerup', cancelHold)
        window.addEventListener('pointercancel', cancelHold)
        return
      }
      if (e.button !== 0 || picked.id !== useStore.getState().selectedId) return
      begin(picked.id, picked.point, e.pointerId)
    }

    host.addEventListener('pointerdown', down, true)
    return () => {
      host.removeEventListener('pointerdown', down, true)
      cancelHold()
      if (drag) {
        drag = null
        controls.enabled = true
      }
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', end)
      window.removeEventListener('pointercancel', end)
    }
  }, [controls, gl, camera, rig, root])
}
