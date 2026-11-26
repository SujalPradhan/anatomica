import { Suspense } from 'react'
import { Canvas } from '@react-three/fiber'
import { useProgress } from '@react-three/drei'
import type { Manifest } from '../manifest'
import { useStore } from '../store'
import { Model } from './Model'
import { CameraRig } from './CameraRig'
import { Studio } from './Studio'
import { HoverLabel } from './HoverLabel'
import { ExplodeControl } from './ExplodeControl'
import { Icon } from './Icons'
import { Breadcrumb } from './Breadcrumb'

function LoadingOverlay({ title }: { title: string }) {
  const ready = useStore((s) => s.ready)
  const { progress, active } = useProgress()
  const pct = Math.round(active || !ready ? progress : 100)
  return (
    <div className={`loading ${ready ? 'loading--done' : ''}`} aria-live="polite">
      <div className="loading__card">
        <div className="loading__title">Preparing {title}</div>
        <div className="loading__bar">
          <span style={{ width: `${Math.max(6, pct)}%` }} />
        </div>
        <div className="loading__pct">{pct > 0 ? `${pct}%` : 'Starting'}</div>
      </div>
    </div>
  )
}

export default function Viewport({ manifest }: { manifest: Manifest }) {
  const select = useStore((s) => s.select)
  const setSheet = useStore((s) => s.setSheet)
  const setRightTab = useStore((s) => s.setRightTab)
  const veil = useStore((s) => s.veil)
  return (
    <div className="viewport">
      <Canvas
        key={manifest.model}
        camera={{ fov: 32, near: 0.01, far: 100, position: [2, 1.5, 4] }}
        dpr={[1, 1.75]}
        gl={{ antialias: false, powerPreference: 'high-performance' }}
        onPointerMissed={() => select(null)}
      >
        <Studio subject={manifest.subject} />
        <CameraRig />
        <Suspense fallback={null}>
          <Model manifest={manifest} />
        </Suspense>
      </Canvas>
      <div className={`veil ${veil ? 'veil--on' : ''}`} />
      <LoadingOverlay title={manifest.title} />
      <HoverLabel />
      <Breadcrumb />
      <div className="viewport__tabs">
        <button className="chip" onClick={() => setSheet('layers')}>
          <Icon name="layers" /> Layers
        </button>
        <button
          className="chip"
          onClick={() => {
            setRightTab('details')
            setSheet('details')
          }}
        >
          <Icon name="info" /> Details
        </button>
        <button
          className="chip chip--ai"
          onClick={() => {
            setRightTab('guide')
            setSheet('details')
          }}
        >
          <Icon name="sparkle" /> Guide
        </button>
      </div>
      <ExplodeControl />
    </div>
  )
}
