import { useEffect, useRef, useState, type FormEvent } from 'react'
import { useStore } from '../store'
import { useGuide } from '../lib/guideStore'
import { Icon } from './Icons'

const PROMPTS: Record<string, string> = {
  body: 'What does the heart do?',
  plane: 'How do the wings create lift?',
  cell: 'What does the mitochondrion do?',
  earth: 'What is inside the Earth?',
  solar: 'Which planet is the largest?',
}

function Tag() {
  return (
    <span className="ai-tag">
      <Icon name="sparkle" size={10} /> AI guide
    </span>
  )
}

function Dots() {
  return (
    <span className="dots" aria-label="Guide is thinking">
      <i />
      <i />
      <i />
    </span>
  )
}

function StepCard() {
  const tour = useGuide((s) => s.tour)
  const i = useGuide((s) => s.tourIndex)
  const pending = useGuide((s) => s.pending)
  const error = useGuide((s) => s.tourError)
  const autoplay = useGuide((s) => s.autoplay)
  const voice = useGuide((s) => s.voice)
  const speaking = useGuide((s) => s.speaking)
  const preparing = useGuide((s) => s.preparing)
  const mode = useGuide((s) => s.tourMode)
  const stopTour = useGuide((s) => s.stopTour)
  const goTo = useGuide((s) => s.goTo)
  const setAutoplay = useGuide((s) => s.setAutoplay)

  useEffect(() => {
    if (!autoplay || !tour || voice) return
    if (i >= tour.length - 1) {
      setAutoplay(false)
      return
    }
    const t = window.setTimeout(() => goTo(i + 1), Math.min(14000, 4500 + tour[i].say.length * 45))
    return () => window.clearTimeout(t)
  }, [autoplay, tour, i, goTo, setAutoplay, voice])

  if (pending === 'tour')
    return (
      <div className="step step--loading" aria-busy="true">
        <div className="step__top">
          <Tag />
          <Dots />
        </div>
        <span className="skeleton" />
        <span className="skeleton" style={{ width: '82%' }} />
        <span className="skeleton" style={{ width: '60%' }} />
      </div>
    )
  if (error)
    return (
      <div className="step step--error" role="alert">
        <p>{error}</p>
      </div>
    )
  if (!tour) return null
  const step = tour[i]
  return (
    <div className={`step ${speaking === `tour:${i}` ? 'step--speaking' : ''}`}>
      <div className="step__top">
        <Tag />
        {mode === 'dive' && <span className="step__mode">Deep dive</span>}
        {preparing === `tour:${i}` && <span className="step__prep">Preparing voice</span>}
        {speaking === `tour:${i}` && (
          <span className="eq" aria-label="Speaking">
            <i />
            <i />
            <i />
          </span>
        )}
        <span className="step__count">
          {i + 1} / {tour.length}
        </span>
      </div>
      <p className="step__say" key={i}>
        {step.say}
      </p>
      <div className="step__bar">
        <span style={{ width: `${((i + 1) / tour.length) * 100}%` }} />
      </div>
      <div className="step__nav">
        <button className="btn btn--sm" disabled={i === 0} onClick={() => goTo(i - 1)}>
          <span className="flip">
            <Icon name="chevron" size={13} />
          </span>
          Back
        </button>
        <button className="btn btn--sm btn--primary" disabled={i >= tour.length - 1} onClick={() => goTo(i + 1)}>
          Next <Icon name="chevron" size={13} />
        </button>
        {!voice && (
          <label className="switch" title="Advance automatically">
            <input type="checkbox" checked={autoplay} onChange={(e) => setAutoplay(e.target.checked)} />
            <span className="switch__track" />
            <span>Auto-play</span>
          </label>
        )}
        <button className={`btn btn--sm`} onClick={stopTour}>
          End
        </button>
      </div>
    </div>
  )
}

function Transcript() {
  const messages = useGuide((s) => s.messages)
  const pending = useGuide((s) => s.pending)
  const error = useGuide((s) => s.chatError)
  const ask = useGuide((s) => s.ask)
  const subjectId = useStore((s) => s.subjectId)
  const speaking = useGuide((s) => s.speaking)
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    ref.current?.scrollTo({ top: ref.current.scrollHeight, behavior: 'smooth' })
  }, [messages.length, pending, error])
  return (
    <div className="chat" ref={ref} aria-live="polite">
      {messages.length === 0 && !pending && !error && (
        <div className="chat__empty">
          <p className="muted">Ask anything about this model. The guide will move the view to show you.</p>
          <button className="chipbtn" onClick={() => ask(PROMPTS[subjectId] ?? 'What am I looking at?')}>
            {PROMPTS[subjectId] ?? 'What am I looking at?'}
          </button>
        </div>
      )}
      {messages.map((m, i) =>
        m.role === 'user' ? (
          <div key={i} className="bubble bubble--user">
            {m.content}
          </div>
        ) : (
          <div key={i} className={`bubble bubble--guide ${speaking === `chat:${i}` ? 'bubble--speaking' : ''}`}>
            <Tag />
            <p>{m.content}</p>
          </div>
        ),
      )}
      {pending === 'chat' && messages[messages.length - 1]?.role === 'user' && (
        <div className="bubble bubble--guide">
          <Tag />
          <Dots />
        </div>
      )}
      {error && (
        <div className="bubble bubble--error" role="alert">
          {error}
        </div>
      )}
    </div>
  )
}

export function GuidePanel() {
  const ready = useStore((s) => !!s.manifest)
  const pending = useGuide((s) => s.pending)
  const tour = useGuide((s) => s.tour)
  const startTour = useGuide((s) => s.startTour)
  const voice = useGuide((s) => s.voice)
  const setVoice = useGuide((s) => s.setVoice)
  const ask = useGuide((s) => s.ask)
  const [draft, setDraft] = useState('')

  const submit = (e: FormEvent) => {
    e.preventDefault()
    if (!draft.trim() || pending || !ready) return
    ask(draft)
    setDraft('')
  }

  return (
    <div className="guide">
      <div className="guide__intro">
        <p>
          <Tag /> Walks you through the model, moving the camera and layers as it explains.
        </p>
        <div className="guide__row">
          <button className="btn btn--primary" disabled={!ready || pending === 'tour'} onClick={startTour}>
            <Icon name="sparkle" size={14} /> {tour ? 'Restart the tour' : 'Take a tour'}
          </button>
          <button
            className={`btn btn--icon ${voice ? 'btn--on' : ''}`}
            onClick={() => setVoice(!voice)}
            aria-pressed={voice}
            aria-label={voice ? 'Mute voice' : 'Turn voice on'}
            title={voice ? 'Voice on. Click to mute' : 'Voice muted. Click to turn on'}
          >
            <Icon name={voice ? 'volume' : 'mute'} size={16} />
          </button>
        </div>
      </div>
      <StepCard />
      <Transcript />
      <form className="ask" onSubmit={submit}>
        <input
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          placeholder="Ask about this model…"
          aria-label="Ask the AI guide"
          disabled={!ready}
        />
        <button className="ask__send" type="submit" disabled={!draft.trim() || !!pending || !ready} aria-label="Send">
          <Icon name="send" size={16} />
        </button>
      </form>
    </div>
  )
}
