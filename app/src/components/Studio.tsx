import { useEffect, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { ContactShadows, Environment, Lightformer } from '@react-three/drei'
import { Bloom, EffectComposer, HueSaturation, N8AO, SMAA, ToneMapping, Vignette } from '@react-three/postprocessing'
import { ToneMappingMode } from 'postprocessing'
import { CanvasTexture, NoToneMapping, SRGBColorSpace, type Group } from 'three'
import type { Manifest } from '../manifest'
import { registry } from '../registry'
import { useStore } from '../store'

function gradient(size: number, stops: [number, string][], cx = 0.5, cy = 0.42, r = 0.78) {
  const c = document.createElement('canvas')
  c.width = c.height = size
  const g = c.getContext('2d')!
  const grad = g.createRadialGradient(size * cx, size * cy, 0, size * cx, size * cy, size * r)
  stops.forEach(([o, col]) => grad.addColorStop(o, col))
  g.fillStyle = grad
  g.fillRect(0, 0, size, size)
  const t = new CanvasTexture(c)
  t.colorSpace = SRGBColorSpace
  return t
}

function Backdrop() {
  const scene = useThree((s) => s.scene)
  useEffect(() => {
    const t = gradient(512, [
      [0, '#3a509a'],
      [0.5, '#1c2750'],
      [1, '#0d1328'],
    ])
    scene.background = t
    return () => {
      scene.background = null
      t.dispose()
    }
  }, [scene])
  return null
}

function PostFx() {
  const ready = useStore((s) => s.ready)
  const radius = ready ? registry.home.radius : 1
  return (
    <EffectComposer multisampling={0} enableNormalPass={false}>
      <N8AO
        aoRadius={Math.max(radius * 0.07, 0.01)}
        distanceFalloff={1}
        intensity={2.6}
        quality="low"
        aoSamples={14}
        denoiseSamples={4}
        halfRes
        color="#02040c"
      />
      <Bloom mipmapBlur luminanceThreshold={1.15} luminanceSmoothing={0.2} intensity={0.85} radius={0.72} />
      <HueSaturation saturation={0.14} />
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <Vignette offset={0.32} darkness={0.4} />
      <SMAA />
    </EffectComposer>
  )
}

export function Studio({ subject }: { subject: Manifest['subject'] }) {
  const gl = useThree((s) => s.gl)
  useStore((s) => s.ready)
  const grounded = subject === 'body' || subject === 'plane'
  const shadowGroup = useRef<Group>(null)
  useEffect(() => {
    gl.toneMapping = NoToneMapping
  }, [gl])

  useFrame(() => {
    if (shadowGroup.current) shadowGroup.current.position.y = registry.groundY - 0.002
  })

  const r = registry.home.radius

  return (
    <>
      <Backdrop />
      <hemisphereLight args={['#9db4ff', '#1a2038', 0.4]} />
      <directionalLight position={[3.5, 6, 4.5]} intensity={1.9} color="#fff4e6" />
      <directionalLight position={[-5, 3.5, -4.5]} intensity={2.8} color="#6f9dff" />
      <directionalLight position={[-4, 1, 4]} intensity={0.7} color="#c9d6ff" />
      <Environment resolution={256} environmentIntensity={0.5}>
        <color attach="background" args={['#0b1226']} />
        <Lightformer form="rect" intensity={4} position={[0, 6, 2]} rotation-x={Math.PI / 2} scale={[14, 6, 1]} color="#ffffff" />
        <Lightformer form="rect" intensity={2.6} position={[-7, 2, 3]} rotation-y={Math.PI / 2} scale={[8, 5, 1]} color="#8fb0ff" />
        <Lightformer form="rect" intensity={2} position={[7, 1.5, 2]} rotation-y={-Math.PI / 2} scale={[8, 5, 1]} color="#ffd9b0" />
        <Lightformer form="rect" intensity={3} position={[0, 2, -7]} scale={[12, 5, 1]} color="#6c8cff" />
        <Lightformer form="ring" intensity={1.4} position={[0, 3, 7]} scale={4} />
      </Environment>
      {grounded && (
        <group ref={shadowGroup}>
          <ContactShadows
            opacity={0.75}
            scale={Math.max(r * 7, 4)}
            blur={2.4}
            far={Math.max(r * 2.4, 2)}
            resolution={512}
            color="#000008"
            frames={Infinity}
          />
        </group>
      )}
      <PostFx />
    </>
  )
}
