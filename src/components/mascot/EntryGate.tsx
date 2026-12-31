import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { WobbleMetal } from './WobbleMetal.tsx'
import { gatePassed, passGate } from './entryGate.ts'

let passed = false
void gatePassed.then(() => (passed = true))
import { MetalButton } from './MetalButton.tsx'
import { CHROME, SKIN } from './chrome.ts'
import './veil.css'
import './entry-gate.css'
import { setSound, soundOn, tick } from './voice.ts'

/**
 * The way in (user, 20 Dec 2026: "mimic 1:1" adamperlis.com's intro, motion and button; words stay ours).
 * A chrome window types a command; Run (or return) prints an npx install; then the window melts into the
 * guide's orb, the page shows through and he hatches. Timings and easings are measured from that site.
 * Draft lines, awaiting the user's OK; they must stay true.
 */
const COMMAND = 'npx hello @abhishek'
type Line = { mark?: string; label?: string; text: string; dim?: boolean }
const OUTPUT: Line[] = [
  { text: 'Need to install the following packages:', dim: true },
  { text: '  @abhishek/portfolio@2026.12.20' },
  { text: 'Ok to proceed? (y) y', dim: true },
  { text: '' },
  { mark: '✔', label: 'now', text: 'designer at KPMG' },
  { mark: '✔', label: 'makes', text: 'design · code · AI workflows' },
  { mark: '✔', label: 'tools', text: 'Figma · Claude Code · Power Apps' },
  { mark: '✔', label: 'status', text: 'open to design roles & projects' },
  { mark: '+', label: 'glint', text: 'your guide' },
  { mark: '➜', label: 'ready', text: 'abhishek-portfolio-ui-ux.vercel.app' },
]
/** When each line prints after Run, in seconds: the npm lines quick, the results in a slower roll. */
const lineAt = (n: number) => (n < 4 ? n * 0.05 : 0.22 + (n - 4) * 0.09) // quick: Enter must feel instant (user, 20 Dec)

const expoOut = 'cubic-bezier(0.16, 1, 0.3, 1)'
const power2In = 'cubic-bezier(0.55, 0.085, 0.68, 0.53)'
const sineInOut = 'cubic-bezier(0.37, 0, 0.63, 1)'
const MELT_S = 0.95
const HATCH_S = 0.77
// The orb in his rendered colours (velvet head under the room light: paler and softer than SKIN_CSS), so the
// handover to the 3D head has no colour jump (user, 20 Dec).
const ORB_CSS = 'radial-gradient(60% 50% at 38% 26%, rgb(255 255 255 / 55%), transparent 70%), radial-gradient(90% 70% at 50% 100%, rgb(70 60 140 / 16%), transparent 70%), linear-gradient(172deg, #f2c8ea 0%, #d6bdf0 42%, #c0b6f2 64%, #a9c2f0 100%)'
const ORB = 132 // matched to his 3D head's drawn size at centre stage (measured 20 Dec); the guide's centre-stage size

/** The two outlines as the same 96 points, so CSS can morph one into the other (user, 20 Dec: it should become his
    shape, not a circle). Points in % of the stage; the shape fills 87% of it, as the window does. */
const N = 96
// Corners concentric with the screen inside (user, 21 Dec: outer radius = inner radius + the gap between them, as
// 8 px outside 6 px with a 2 px gap): screen 12.8 px + the ~5.2% bezel, as a share of the metal's side (0.87 of the stage).
const CORNER = 0.084 // of the side
/** masks.window already run through toProcessedLiquidMetal (perf/gen.mjs), so the gate skips ~250 ms of solver work on load. Re-make it if CORNER changes. */
const WINDOW_METAL = '/mascot/entry-window-metal.png'
const square = (a: number) => {
  // Where a ray from the centre meets a rounded square of half-side 1 and corner radius k.
  const k = CORNER * 2, x = Math.abs(Math.cos(a)), y = Math.abs(Math.sin(a))
  const flat = 1 / Math.max(x, y)
  if (Math.min(x, y) * flat <= 1 - k) return flat
  const b = (1 - k) * (x + y)
  return b + Math.sqrt(b * b - (2 * (1 - k) ** 2 - k * k))
}
// His head's front outline (buddyHead: HEAD 1.12 x 1.1, 8 lobes, valleys 0.13 deep).
const flower = (a: number) => 1 - 0.13 * (1 - Math.abs(Math.cos(4 * a))) ** 1.4
const outline = (shape: 'square' | 'flower') =>
  Array.from({ length: N }, (_, i) => {
    const a = (i / N) * Math.PI * 2
    const r = shape === 'square' ? square(a) : flower(a)
    const [kx, ky] = shape === 'square' ? [1, 1] : [1, 1.1 / 1.12]
    return [50 + 43.5 * r * kx * Math.cos(a), 50 - 43.5 * r * ky * Math.sin(a)]
  })
export const clip = (shape: 'square' | 'flower') => `polygon(${outline(shape).map(([x, y]) => `${x.toFixed(2)}% ${y.toFixed(2)}%`).join(', ')})`

/** The metal's outline, drawn here rather than shipped: a rounded square, or his flower. */
export function maskImage(kind: 'window' | 'orb') {
  const c = document.createElement('canvas')
  c.width = c.height = 512
  const ctx = c.getContext('2d')!
  const side = 512 * 0.87
  const o = (512 - side) / 2
  ctx.fillStyle = '#000'
  ctx.beginPath()
  if (kind === 'window') ctx.roundRect(o, o, side, side, side * CORNER)
  else outline('flower').forEach(([x, y], i) => (i ? ctx.lineTo : ctx.moveTo).call(ctx, (x / 100) * 512, (y / 100) * 512))
  ctx.fill()
  return c.toDataURL('image/png')
}

/** No WebGL (blocked GPU, old device): the metal is a still chrome gradient in the same outline. */
export const webgl = (() => {
  try {
    return !!document.createElement('canvas').getContext('webgl2')
  } catch {
    return false
  }
})()

type Phase = 'typing' | 'ready' | 'running' | 'melting'
/** `gone`: the hand-off is over; it stays mounted but hidden and still, because unmounting its two WebGL canvases
 * blocked the page for ~1 s right as he docked (Paper's loseContext). */
type Props = { onReveal: () => void; onHatch: () => void; onDone: () => void; gone?: boolean }

export default function EntryGate({ onReveal, onHatch, onDone, gone = false }: Props) {
  const [reduced] = useState(() => matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [touch] = useState(() => !matchMedia('(pointer: fine)').matches)
  const [sound, setSoundState] = useState(soundOn)
  const pickSound = (on: boolean) => (setSound(on), setSoundState(on))
  const [masks] = useState(() => ({ window: maskImage('window'), orb: maskImage('orb') }))
  const [loaded, setLoaded] = useState(false)
  const [typed, setTyped] = useState(0)
  const [phase, setPhase] = useState<Phase>('typing')
  const [shown, setShown] = useState(0)
  const rootRef = useRef<HTMLDivElement>(null)
  const veilRef = useRef<HTMLDivElement>(null)
  const stageRef = useRef<HTMLDivElement>(null)
  const windowRef = useRef<HTMLDivElement>(null)
  const orbRef = useRef<HTMLDivElement>(null)
  const termRef = useRef<HTMLDivElement>(null)
  const textRef = useRef<HTMLDivElement>(null)
  const hintRef = useRef<HTMLDivElement>(null)
  const runRef = useRef<HTMLButtonElement>(null)
  const pulse = useRef<Animation | null>(null)
  const phaseRef = useRef(phase)
  phaseRef.current = phase

  const anim = (el: Element | null, frames: Keyframe[], opts: KeyframeAnimationOptions) =>
    el?.animate(frames, reduced ? { ...opts, duration: 0, delay: 0, fill: 'both' } : { fill: 'both', ...opts })

  useEffect(() => {
    void import('./MascotGuide.tsx') // he hatches the moment the metal becomes the orb
    // and his 3D head is built and its shaders compiled while the command types, so the hatch doesn't stall
    const warmUp = () => void import('./buddyHead.ts').then(({ prewarmHead }) => prewarmHead(reduced, SKIN))
    // Now, not at idle: idle landed it mid-typing (a 215 ms hitch, 20 Dec); this way it shares the load's first second.
    warmUp()
    setLoaded(true)
  }, [])

  // The text shrinks (to 0.6 at most) until the whole install fits the window, as on a small phone.
  useLayoutEffect(() => {
    const term = termRef.current
    const text = textRef.current
    if (!term || !text) return
    const fit = () => {
      let z = 1
      text.style.setProperty('--fit', '1')
      for (let i = 0; i < 4 && z > 0.6; i++) {
        const over = text.scrollHeight / term.clientHeight
        if (over <= 1) break
        z *= Math.max(0.9, 1 / over)
        text.style.setProperty('--fit', String(z))
      }
    }
    fit()
    addEventListener('resize', fit)
    return () => removeEventListener('resize', fit)
  }, [])

  // The metal surfaces out of a blur, the text a beat later, then the command types itself.
  useEffect(() => {
    if (!loaded) return
    anim(stageRef.current, [{ opacity: 0, scale: 0.94, filter: 'blur(16px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)' }], { duration: 1400, easing: expoOut })
    anim(textRef.current, [{ opacity: 0, translate: '0 8px' }, { opacity: 1, translate: '0 0' }], { duration: 900, delay: 500, easing: expoOut })
    runRef.current?.focus({ preventScroll: true })
    // eslint-disable-next-line react-hooks/exhaustive-deps -- once, when the loader has gone
  }, [loaded])

  useEffect(() => {
    if (!loaded || phase !== 'typing') return
    if (typed >= COMMAND.length) return ready()
    const t = window.setTimeout(() => (setTyped(typed + 1), reduced || tick()), reduced ? 0 : typed === 0 ? 1000 : 45 + Math.random() * 70)
    return () => window.clearTimeout(t)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [loaded, phase, typed])

  function ready(skipMotion = false) {
    setTyped(COMMAND.length)
    setPhase('ready')
    warmVideos()
    if (skipMotion) return
    anim(hintRef.current, [{ opacity: 0, translate: '0 12px' }, { opacity: 1, translate: '0 0' }], { duration: 1100, delay: 150, easing: expoOut })
    if (!reduced)
      pulse.current = runRef.current?.animate([{ scale: 1 }, { scale: 1.04 }], { duration: 1300, delay: 1200, easing: sineInOut, iterations: Infinity, direction: 'alternate' }) ?? null
  }

  // A card video's FIRST play starts its decoder, which froze every frame for ~1 s (measured 20 Dec: right as he
  // hatched, when the board's videos start). Start each one here, under the gate, and pause it at once, so the
  // later play() is cheap and the hitch is spent while the page waits for Enter.
  function warmVideos() {
    for (const video of document.querySelectorAll<HTMLVideoElement>('.landing-page video')) {
      if (video.readyState < 2 || !video.paused || video.dataset.warm) continue
      video.dataset.warm = '1'
      video.muted = true
      video.play().then(() => { if (!passed) video.pause() }, () => {})
    }
  }

  // While it types, a click or Enter only finishes the typing and brings up the Run prompt (as on adamperlis.com);
  // the next Enter, or the Run button, runs it.
  function hurry() {
    if (phaseRef.current === 'typing') ready()
  }

  function run() {
    if (phaseRef.current === 'typing') return hurry()
    if (phaseRef.current !== 'ready') return
    setPhase('running')
    pulse.current?.cancel()
    anim(hintRef.current, [{ opacity: 1, translate: '0 0' }, { opacity: 0, translate: '0 8px' }], { duration: 250, easing: power2In })
  }

  // Lines print on their schedule; a breath after the last, the melt.
  useEffect(() => {
    if (phase !== 'running') return
    const timers = OUTPUT.map((_, n) => window.setTimeout(() => setShown(n + 1), reduced ? 0 : lineAt(n) * 1000))
    timers.push(window.setTimeout(melt, reduced ? 0 : (lineAt(OUTPUT.length - 1) + 0.2) * 1000))
    return () => timers.forEach(window.clearTimeout)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase])

  function melt() {
    if (phaseRef.current === 'melting') return
    setPhase('melting')
    pulse.current?.cancel()
    // No blur filter on the frosted panes: iOS Safari flashes a backdrop-filter box under one (20 Dec).
    const out = [{ opacity: 1, translate: '0 0' }, { opacity: 0, translate: '0 -6px' }]
    anim(textRef.current, out, { duration: 280, easing: power2In })
    anim(hintRef.current, out, { duration: 280, delay: 40, easing: power2In })
    anim(rootRef.current, [{ backgroundColor: 'var(--theme-page)' }, { backgroundColor: 'transparent' }], { duration: 900, delay: 200, easing: power2In })
    // The page shows through frosted, so he reads clearly; the guide keeps the same frost until he docks.
    anim(veilRef.current, [{ opacity: 0 }, { opacity: 1 }], { duration: 520, delay: 150, easing: sineInOut }) // full before he mounts his own (HATCH_S)
    // The window shrinks to the orb's size and turns into it: square to round.
    const side = (windowRef.current?.offsetWidth ?? ORB / 0.87) * 0.87
    const k = ORB / side
    const ms = MELT_S * 1000
    // Chrome to pastel through a soft white glow (user, 20 Dec: the straight crossfade looked muddy): the metal
    // brightens to white as it shrinks, the orb is born from that white and settles into its colour.
    anim(windowRef.current, [
      { scale: 1, opacity: 1, filter: 'blur(0px) brightness(1)', clipPath: clip('square') },
      { scale: (1 + k) / 2, opacity: 1, filter: 'blur(2px) brightness(1.6)', clipPath: clip('flower'), offset: 0.45 },
      { scale: (1 + 2 * k) / 3, opacity: 0, filter: 'blur(4px) brightness(2.1)', clipPath: clip('flower'), offset: 0.62 },
      { scale: k, opacity: 0, filter: 'blur(4px) brightness(2.1)', clipPath: clip('flower') },
    ], { duration: ms, easing: sineInOut })
    anim(orbRef.current, [
      { scale: 1, opacity: 0, filter: 'blur(4px) brightness(2)', clipPath: clip('square') },
      { scale: (1 + k) / 2, opacity: 0.35, filter: 'blur(3px) brightness(1.7)', clipPath: clip('flower'), offset: 0.45 },
      { scale: (1 + 2 * k) / 3, opacity: 1, filter: 'blur(2px) brightness(1.35)', clipPath: clip('flower'), offset: 0.62 },
      { scale: k, opacity: 1, filter: 'blur(0px) brightness(1)', clipPath: clip('flower') },
    ], { duration: ms, easing: sineInOut })
    window.setTimeout(() => {
      passGate()
      onReveal()
    }, reduced ? 0 : 200)
    window.setTimeout(onHatch, reduced ? 0 : HATCH_S * 1000)
    // The orb stays until his head has really drawn, then dissolves into him (user, 20 Dec: a fixed timer left the
    // stage empty for a second when the head was slow). A 3 s fallback, in case he never reports.
    let drawn = false
    let settled = false
    let handed = false
    const handOver = () => {
      if (handed || !drawn || !settled) return
      handed = true
      // One slow crossfade in place: he fades in from a soft blur on top (MascotGuide, same 800 ms) while the orb
      // softens and fades beneath him, so it reads as the orb becoming him, not a cut (user, 20 Dec).
      // Both faceless and the same size and colour, so this is the orb simply turning 3D (no second face to ghost).
      anim(orbRef.current, [{ opacity: 1 }, { opacity: 0 }], { duration: 600, easing: sineInOut })
      window.setTimeout(onDone, reduced ? 0 : 620)
    }
    const onDrawn = () => ((drawn = true), handOver())
    addEventListener('mascot:drawn', onDrawn, { once: true })
    window.setTimeout(onDrawn, 8000) // only if his head never reports (a slow phone still gets the real handover)
    window.setTimeout(() => ((settled = true), handOver()), reduced ? 0 : ms)
  }

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (!loaded) return
      if (event.key === 'Escape') melt()
      else if (event.key === 'Enter' && !(event.target instanceof HTMLButtonElement)) run()
    }
    addEventListener('keydown', onKey)
    return () => removeEventListener('keydown', onKey)
  })

  const metal = { colorBack: '#00000000', shiftRed: CHROME.shiftRed, shiftBlue: CHROME.shiftBlue, angle: 70, speed: reduced || gone ? 0 : 1 } as const
  const quiet = phase !== 'typing' && phase !== 'ready'

  return (
    <div ref={rootRef} className={`entry-gate is-${phase}`} hidden={gone}>
      {/* On <body>, not inside the gate: iOS Safari will not blur through a layer nested in the gate, so the page
          stayed sharp until his own frost snapped on (user, 20 Dec). His veil is the same, so the swap is unseen. */}
      {/* Gone with the gate: the gate stays mounted (hidden) after, and this frost stayed over the page (20 Dec). */}
      {gone ? null : createPortal(<div ref={veilRef} className="mascot-veil is-gate" aria-hidden="true" />, document.body)}
      <div ref={stageRef} className="entry-stage" style={{ opacity: loaded ? undefined : 0 }}>
        <div ref={windowRef} className={webgl ? 'entry-metal' : 'entry-metal is-still'} style={webgl ? undefined : { maskImage: `url(${masks.window})`, WebkitMaskImage: `url(${masks.window})` }}>
          {webgl ? <WobbleMetal {...metal} image={masks.window} ready={WINDOW_METAL} colorTint={CHROME.tint} repetition={2.2} softness={0.14} distortion={0.09} contour={0.6} /> : null}
        </div>
        {/* The guide's own skin (a CSS gradient, no second shader), so the hand-over to him is seamless. */}
        <div ref={orbRef} className="entry-metal is-orb" style={{ background: ORB_CSS, maskImage: `url(${masks.orb})`, WebkitMaskImage: `url(${masks.orb})` }}>
        </div>
        <div
          ref={termRef}
          className="entry-term"
          role="dialog"
          aria-label="Intro"
          onClick={(event) => !(event.target as Element).closest('button') && hurry()}
        >
          <div ref={textRef} className="entry-text" style={{ opacity: 0 }}>
            <div className="entry-dots" aria-hidden="true">
              <i />
              <i />
              <i />
            </div>
            <p className="is-dim">abhishek@kashid ~ zsh</p>
            <p className="is-dim entry-comment"># best with sound</p>
            <p className="entry-prompt">
              <span className="is-faint">~ $ </span>
              <span>{COMMAND.slice(0, typed)}</span>
              {quiet ? null : <span className="entry-caret" aria-hidden="true" />}
            </p>
            <ol className="entry-output" aria-live="polite">
              {OUTPUT.map((line, n) => (
                <li key={n} className={n < shown ? 'is-shown' : undefined}>
                  {line.mark ? <span>{line.mark} </span> : null}
                  {line.label ? <span className="entry-label is-dim">{line.label}</span> : null}
                  <span className={line.dim ? 'is-dim' : undefined}>{line.text}</span>
                </li>
              ))}
            </ol>
          </div>
          <div ref={hintRef} className="entry-hint" style={{ opacity: 0 }} hidden={phase === 'typing'}>
            <span className="entry-hint-text">
              {touch ? 'Tap to run' : (
                <>
                  Press <kbd>enter ⏎</kbd> to run
                </>
              )}
            </span>
            <MetalButton ref={runRef} onClick={run} paused={gone}>
              Run ⏎
            </MetalButton>
          </div>
        </div>
      </div>
      {/* Bottom centre on Skip's line, as adamperlis.com does it (user, 23 Dec): Glint's voice on or off, remembered. */}
      <div className="entry-sound" role="group" aria-label="Sound" hidden={quiet}>
        <span className="entry-sound-label" aria-hidden="true">
          {/* Line speaker, no emoji (user, 24 Dec): the waves fade out when sound is off. */}
          <svg className="entry-sound-icon" data-on={sound} viewBox="0 0 16 16" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round">
            <path d="M2.5 6.2h2.2L8 3.5v9L4.7 9.8H2.5z" />
            <path className="entry-sound-wave" d="M10.6 6a2.8 2.8 0 0 1 0 4" />
            <path className="entry-sound-wave" d="M12.6 4.2a5.4 5.4 0 0 1 0 7.6" />
          </svg>
          Sound
        </span>
        <button type="button" aria-pressed={sound} onClick={() => pickSound(true)}>
          On
        </button>
        <button type="button" aria-pressed={!sound} onClick={() => pickSound(false)}>
          Off
        </button>
      </div>
      {quiet ? null : (
        <button type="button" className="entry-skip" onClick={melt}>
          Skip intro
        </button>
      )}
    </div>
  )
}
