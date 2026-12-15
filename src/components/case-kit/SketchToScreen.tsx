import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { Icon } from './Icon.tsx'
import { useInter } from './LiveSystem.tsx'
import type { Ref, Screen } from './types.ts'
import './case-kit.css'

const STAGES = ['Wireframe', 'Collage', 'Final design']
const STAGE_ICONS = ['layout-template', 'layers', 'sparkles']
const SCREEN_ICONS: Record<string, string> = { runs: 'list', trace: 'activity', review: 'inbox', alerts: 'bell' }

/** One screen at a stage: grey boxes (0), the reference crops that filled them (1), or the final design (2). */
export function Frame({ s, base, stage, sel, onPick }: { s: Screen; base: string; stage: number; sel?: number | null; onPick?: (n: number) => void }) {
  useInter()
  return (
    <div className="ck-frame" data-stage={stage} data-hot={sel != null || undefined} data-portrait={s.frame[1] > s.frame[0] || undefined} style={{ aspectRatio: `${s.frame[0]} / ${s.frame[1]}` }}>
      <img className="ck-design" src={s.design} alt={`${s.label}, final design`} loading="lazy" />
      {stage === 2 && sel != null && (
        // One veil with a hole per selected part, so several boxes never stack their dimming.
        <svg className="ck-veil" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
          <path fillRule="evenodd" d={'M0 0H100V100H0Z' + s.boxes.filter((b) => b.n === sel).map(({ fin: f }) => `M${f.x - 0.4} ${f.y - 0.6}h${f.w + 0.8}v${f.h + 1.2}h${-(f.w + 0.8)}Z`).join('')} />
        </svg>
      )}
      {s.boxes.map((b, i) => {
        const r = stage === 2 ? b.fin : b
        return (
        <div key={i} className="ck-box" data-on={sel === b.n || undefined} data-thin={b.h < 8 || undefined} onMouseEnter={onPick && (() => onPick(b.n))} onClick={onPick && (() => onPick(b.n))}
          style={{ left: `${r.x}%`, top: `${r.y}%`, width: `${r.w}%`, height: `${r.h}%`, '--i': i } as CSSProperties}>
          <span className="ck-crop" aria-hidden="true">
            <img src={`${base}/refs/${b.ref}.webp`} alt="" loading="lazy" style={{ left: `${b.crop.l}%`, top: `${b.crop.t}%`, width: `${b.crop.w}%`, height: `${b.crop.h}%` }} />
          </span>
          <span className="ck-tag"><span className="ck-num">{b.n}</span><span className="ck-label">{b.short}</span></span>
        </div>
        )
      })}
    </div>
  )
}

/**
 * Wireframe → collage → final design, with one decision explained at a time: what the part is,
 * why it suits these users, and which reference it came from. Its box stays lit in every stage.
 */
export function SketchToScreen({ screens, refs, base }: { screens: Screen[]; refs: Ref[]; base: string }) {
  const [si, setSi] = useState(0)
  const [stage, setStage] = useState(0)
  const [k, setK] = useState(0)
  const [playing, setPlaying] = useState(false)
  const timers = useRef<number[]>([])
  const s = screens[si]
  const note = s.notes[Math.min(k, s.notes.length - 1)]
  const box = s.boxes.find((b) => b.n === note.n)
  const ref = refs.find((r) => r.id === box?.ref)

  const stop = () => { timers.current.forEach(clearTimeout); timers.current = []; setPlaying(false) }
  const build = () => {
    stop()
    setPlaying(true)
    setStage(0)
    timers.current = [window.setTimeout(() => setStage(1), 1300), window.setTimeout(() => setStage(2), 3600), window.setTimeout(() => setPlaying(false), 3700)]
  }
  useEffect(() => stop, [])

  const pick = (fn: () => void) => () => { stop(); fn() }
  const go = (d: number) => setK((k + d + s.notes.length) % s.notes.length)

  return (
    <div className="ck-sketch">
      <div className="ck-sketch-bar">
        <div className="ck-chips" role="tablist" aria-label="Screen">
          {screens.map((x, i) => (
            <button key={x.key} role="tab" aria-selected={i === si} className="ck-chip" onClick={pick(() => { setSi(i); setK(0) })}>{SCREEN_ICONS[x.key] && <Icon name={SCREEN_ICONS[x.key]} size={14} />}{x.label}</button>
          ))}
        </div>
        <div className="ck-sketch-controls">
          <div className="ck-seg" role="tablist" aria-label="Stage" style={{ '--n': stage } as CSSProperties}>
            <span className="ck-seg-thumb" aria-hidden="true" />
            {STAGES.map((t, i) => (
              <button key={t} role="tab" aria-selected={i === stage} onClick={pick(() => setStage(i))}><Icon name={STAGE_ICONS[i]} size={14} />{t}</button>
            ))}
          </div>
          <button className="ck-play" onClick={playing ? stop : build} aria-label={playing ? 'Stop' : 'Play the build from wireframe to design'}>
            <Icon name={playing ? 'x' : 'play'} size={14} />{playing ? 'Stop' : 'Build it'}
          </button>
        </div>
      </div>

      <div className="ck-sketch-body">
        <Frame key={s.key} s={s} base={base} stage={stage} sel={note.n} onPick={(n) => setK(s.notes.findIndex((x) => x.n === n))} />

        <aside className="ck-decide" aria-live="polite">
          <div className="ck-decide-head">
            <span className="ck-kicker">Decision {k + 1} of {s.notes.length}</span>
            <span className="ck-decide-nav">
              <button onClick={() => go(-1)} aria-label="Previous decision"><Icon name="chevron-left" size={16} /></button>
              <button onClick={() => go(1)} aria-label="Next decision"><Icon name="chevron-right" size={16} /></button>
            </span>
          </div>
          <div className="ck-decide-dots" role="tablist" aria-label="Decisions">
            {s.notes.map((x, i) => (
              <button key={x.n} role="tab" aria-selected={i === k} onClick={() => setK(i)} aria-label={`${x.n}. ${x.what}`}>{x.n}</button>
            ))}
          </div>
          <div className="ck-decide-body" key={`${s.key}-${note.n}`}>
            <div className="ck-why">
              <h4><span className="ck-why-n">{note.n}</span>{note.what}</h4>
              <span className="ck-label-sm">Why</span>
              <p>{note.why}</p>
            </div>
            <figure className="ck-borrow">
              <span className="ck-label-sm">Borrowed from {ref?.app}</span>
              {box && <img src={`${base}/refs/${box.ref}.webp`} alt={ref ? `${ref.app} reference` : ''} loading="lazy" />}
              <figcaption>{note.from}</figcaption>
            </figure>
          </div>
        </aside>
      </div>
    </div>
  )
}
