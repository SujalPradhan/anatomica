import { useEffect, useRef } from 'react'
import { useStore } from '../store'
import { Icon } from './Icons'

function setFill(el: HTMLInputElement, v: number, max: number) {
  el.style.setProperty('--p', `${(v / max) * 100}%`)
}

function ExplodeSlider() {
  const ref = useRef<HTMLInputElement>(null)
  const readout = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    const sync = (v: number) => {
      const el = ref.current
      if (!el) return
      el.value = String(v)
      setFill(el, v, 1)
      if (readout.current) readout.current.textContent = `${Math.round(v * 100)}%`
    }
    sync(useStore.getState().explodeTarget)
    let prev = useStore.getState().explodeTarget
    return useStore.subscribe((s) => {
      if (s.explodeTarget !== prev) {
        prev = s.explodeTarget
        sync(prev)
      }
    })
  }, [])

  return (
    <div className="explode">
      <span className="explode__label">Assembled</span>
      <input
        ref={ref}
        className="range"
        type="range"
        min={0}
        max={1}
        step={0.001}
        defaultValue={0}
        aria-label="Explode amount"
        onChange={(e) => {
          const s = useStore.getState()
          if (s.playing) s.setPlaying(false)
          s.setExplode(Number(e.target.value))
        }}
      />
      <span className="explode__label">Exploded</span>
      <span ref={readout} className="explode__value">0%</span>
    </div>
  )
}

function PeelSlider() {
  const index = useStore((s) => s.index)
  const peel = useStore((s) => s.peel)
  const setPeel = useStore((s) => s.setPeel)
  if (!index || index.layers.length < 2) return null
  const max = index.layers.length - 1
  const outer = index.layers[index.layers.length - 1 - peel]
  const names = (index.layerGroups.get(outer) ?? []).map((g) => index.groups.get(g)?.name ?? g)
  return (
    <div className="peel">
      <span className="peel__title">Peel</span>
      <input
        className="range range--steps"
        style={{ '--p': `${(peel / max) * 100}%` } as React.CSSProperties}
        type="range"
        min={0}
        max={max}
        step={1}
        value={peel}
        aria-label="Peel layers from the outside in"
        onChange={(e) => setPeel(Number(e.target.value))}
      />
      <span className="peel__value">{peel === 0 ? 'All layers' : `Outer: ${names.join(', ')}`}</span>
    </div>
  )
}

export function ExplodeControl() {
  const playing = useStore((s) => s.playing)
  const setPlaying = useStore((s) => s.setPlaying)
  const requestView = useStore((s) => s.requestView)
  const clearPlucks = useStore((s) => s.clearPlucks)
  return (
    <div className="controls">
      <button
        className={`round ${playing ? 'round--on' : ''}`}
        onClick={() => setPlaying(!playing)}
        aria-label={playing ? 'Pause animation' : 'Play explode animation'}
        title={playing ? 'Pause' : 'Play explode animation'}
      >
        <Icon name={playing ? 'pause' : 'play'} size={15} />
      </button>
      <div className="controls__sliders">
        <ExplodeSlider />
        <PeelSlider />
      </div>
      <button
        className="round round--ghost"
        onClick={() => {
          clearPlucks()
          requestView('home')
        }}
        aria-label="Reset view"
        title="Reset view"
      >
        <Icon name="reset" size={16} />
      </button>
    </div>
  )
}
