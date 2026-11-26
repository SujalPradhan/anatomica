import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import { Box3, MathUtils, PerspectiveCamera, Sphere, Vector3 } from 'three'
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib'
import { useStore, type ViewRequest } from '../store'
import { registry } from '../registry'

interface Tween {
  fromPos: Vector3
  toPos: Vector3
  fromTarget: Vector3
  toTarget: Vector3
  t: number
  duration: number
}

const HOME_DIR = new Vector3(0.55, 0.26, 1).normalize()

function fitDistance(camera: PerspectiveCamera, radius: number, margin: number) {
  const v = MathUtils.degToRad(camera.fov)
  const h = 2 * Math.atan(Math.tan(v / 2) * camera.aspect)
  return (radius / Math.sin(Math.min(v, h) / 2)) * margin
}

function fitPoints(camera: PerspectiveCamera, pts: Vector3[], c: Vector3, dir: Vector3, margin: number) {
  const fwd = dir.clone().negate()
  const ref = Math.abs(fwd.y) > 0.99 ? new Vector3(0, 0, 1) : new Vector3(0, 1, 0)
  const right = new Vector3().crossVectors(fwd, ref).normalize()
  const up = new Vector3().crossVectors(right, fwd).normalize()
  const tanV = Math.tan(MathUtils.degToRad(camera.fov) / 2)
  const tanH = tanV * camera.aspect
  const p = new Vector3()
  let d = 0
  for (const q of pts) {
    p.copy(q).sub(c)
    const z = p.dot(dir)
    d = Math.max(d, Math.abs(p.dot(right)) / tanH + z, Math.abs(p.dot(up)) / tanV + z)
  }
  return { dist: d * margin, tanV }
}

const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2)

export function CameraRig() {
  const camera = useThree((s) => s.camera) as PerspectiveCamera
  const controls = useThree((s) => s.controls) as OrbitControlsImpl | null
  const tween = useRef<Tween | null>(null)
  const radius = useRef(1)
  const ratio = useRef(1)
  const scaleWithExplode = useRef(true)
  const appliedScale = useRef(1)
  const appliedT = useRef(0)
  const homeTarget = useRef(new Vector3())
  const spreadTarget = useRef(new Vector3())
  const offset = useRef({ current: 0, target: 0 })
  const size = useThree((s) => s.size)
  const gl = useThree((s) => s.gl)

  useEffect(() => {
    if (!controls) return
    const handle = (view: ViewRequest) => {
      scaleWithExplode.current = view.kind === 'home'
      appliedScale.current = 1
      let target: Vector3
      let dist: number
      let dir: Vector3
      if (view.kind === 'part' && view.id) {
        const box = registry.getPartBox(view.id)
        if (!box) return
        target = box.getCenter(new Vector3())
        const r = Math.max(box.getBoundingSphere(new Sphere()).radius, 0.005)
        dist = view.dive ? fitDistance(camera, r, 0.5) : Math.max(fitDistance(camera, r, 2.4), radius.current * 0.12)
        dir = camera.position.clone().sub(controls.target)
        if (dir.lengthSq() < 1e-8) dir = HOME_DIR.clone()
        dir.normalize()
      } else {
        const { center, radius: r, pts } = registry.home
        radius.current = r
        dir = HOME_DIR.clone()
        const fit = fitPoints(camera, pts, center, dir, 1.13)
        const spreadCenter = registry.spreadPts.length
          ? new Box3().setFromPoints(registry.spreadPts).getCenter(new Vector3())
          : center.clone()
        const spreadFit = fitPoints(camera, registry.spreadPts, spreadCenter, dir, 1.13)
        ratio.current = Math.max(1, spreadFit.dist / fit.dist)
        homeTarget.current.copy(center)
        homeTarget.current.y -= fit.dist * fit.tanV * 0.07
        spreadTarget.current.copy(spreadCenter)
        spreadTarget.current.y -= spreadFit.dist * spreadFit.tanV * 0.07
        appliedT.current = registry.explodeT
        target = homeTarget.current.clone().lerp(spreadTarget.current, registry.explodeT)
        dist = fit.dist * (1 + (ratio.current - 1) * registry.explodeT)
        camera.near = Math.max(r * 0.01, 0.001)
        camera.far = Math.max(r * 60, spreadFit.dist * 10)
        camera.updateProjectionMatrix()
        controls.minDistance = r * 0.04
        controls.maxDistance = Math.max(r * 7, spreadFit.dist * 2.5)
      }
      const pos = target.clone().addScaledVector(dir, dist)
      if (view.intro) {
        camera.position.copy(target).addScaledVector(dir, dist * 0.16)
        controls.target.copy(target)
        controls.update()
      }
      if (view.instant) {
        camera.position.copy(pos)
        controls.target.copy(target)
        controls.update()
        tween.current = null
      } else {
        tween.current = {
          fromPos: camera.position.clone(),
          toPos: pos,
          fromTarget: controls.target.clone(),
          toTarget: target,
          t: 0,
          duration: view.dive ? 0.62 : view.intro ? 1.15 : 0.85,
        }
      }
    }
    let last = useStore.getState().view
    handle(last)
    return useStore.subscribe((s) => {
      if (s.view !== last) {
        last = s.view
        handle(last)
      }
    })
  }, [controls, camera])

  useEffect(() => {
    const update = () => {
      const s = useStore.getState()
      const mobile = window.matchMedia('(max-width: 900px)').matches
      let shift = 0
      if (mobile && s.sheet === 'details') {
        const rect = gl.domElement.getBoundingClientRect()
        const tall = s.rightTab === 'guide'
        const sheetTop = window.innerHeight - 8 - (tall ? Math.min(window.innerHeight * 0.64, 540) : Math.min(window.innerHeight * 0.46, 420))
        const visibleCenter = (rect.top + Math.min(sheetTop, rect.bottom)) / 2
        shift = rect.top + rect.height / 2 - visibleCenter
      }
      offset.current.target = shift
    }
    update()
    return useStore.subscribe((s, p) => {
      if (s.sheet !== p.sheet || s.rightTab !== p.rightTab) update()
    })
  }, [gl, size])

  useFrame((_, delta) => {
    const o = offset.current
    if (Math.abs(o.current - o.target) > 0.5) {
      o.current = MathUtils.damp(o.current, o.target, 9, delta)
      camera.setViewOffset(size.width, size.height, 0, o.current, size.width, size.height)
    } else if (o.current !== o.target) {
      o.current = o.target
      if (o.target === 0) camera.clearViewOffset()
      else camera.setViewOffset(size.width, size.height, 0, o.current, size.width, size.height)
    }
    if (scaleWithExplode.current && controls) {
      const sc = 1 + (ratio.current - 1) * registry.explodeT
      if (sc !== appliedScale.current && !tween.current) {
        const ratio = sc / appliedScale.current
        appliedScale.current = sc
        const shift = spreadTarget.current
          .clone()
          .sub(homeTarget.current)
          .multiplyScalar(registry.explodeT - appliedT.current)
        appliedT.current = registry.explodeT
        camera.position.sub(controls.target).multiplyScalar(ratio).add(controls.target).add(shift)
        controls.target.add(shift)
        controls.update()
      }
    }
    const tw = tween.current
    if (!tw || !controls) return
    tw.t = Math.min(1, tw.t + delta / tw.duration)
    const k = ease(tw.t)
    camera.position.lerpVectors(tw.fromPos, tw.toPos, k)
    controls.target.lerpVectors(tw.fromTarget, tw.toTarget, k)
    controls.update()
    if (tw.t >= 1) tween.current = null
  })

  return (
    <OrbitControls
      makeDefault
      enableDamping
      dampingFactor={0.08}
      rotateSpeed={0.8}
      zoomSpeed={0.9}
      screenSpacePanning
      onStart={() => {
        tween.current = null
      }}
    />
  )
}
