import { createRoot, type Root } from 'react-dom/client'
import { LiquidMetal } from '@paper-design/shaders-react'
import './metal-buttons.css'

/**
 * Primary buttons in a ring of moving chrome (user, 20 Dec 2026: the intro's chromatic Run button, after adamperlis.com).
 * ONE hidden liquid-metal shader for the whole page (browsers allow ~16 WebGL contexts, and each costs GPU time);
 * a single 60fps loop copies its frame into a ring canvas inside every primary button that is on screen.
 * The glass covers all but a 2.5px rim; a blurred copy outside is the halo. The loop and the shader sleep when no
 * metal button is visible, while the board pans, and after one frame for reduced motion. No WebGL: the buttons keep their old look.
 */

/** The site's chrome: pick H "Lilac pastel" (user, 20 Dec 2026, mascot ?metal-board). Same values as the mascot's chrome.ts. */
const CHROME = { tint: '#e2d3ff', shiftRed: 0.45, shiftBlue: 0.45 } as const
/** Every primary button: case-study calls to action, the dock's Download resume, the chat panel's first chip. */
const SELECTOR = '.vx .a-btn:not(.ghost), .ask-dock .ask-dock-resume, .ask-compose .ask-chip:first-child, .project-drawer-live'
const PAD = 18 // the ring and halo canvases reach this far past the button
const FPS = 60 // full refresh: at 30 the ring's flow stepped visibly

type Metal = { ring: HTMLCanvasElement; halo: HTMLCanvasElement; glass: HTMLElement; w: number; h: number; r: number }

export function startMetalButtons() {
  try {
    if (!document.createElement('canvas').getContext('webgl2')) return
  } catch {
    return
  }
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches
  const dpr = Math.min(devicePixelRatio || 1, 2)
  const metals = new Map<HTMLElement, Metal>()
  const visible = new Set<HTMLElement>()

  // The shared shader, off screen.
  const host = document.createElement('div')
  host.className = 'metal-source'
  host.setAttribute('aria-hidden', 'true')
  document.body.append(host)
  const root: Root = createRoot(host)
  let speed = -1
  const setSpeed = (next: number) => {
    if (next === speed) return
    speed = next
    root.render(
      <LiquidMetal
        width={280}
        height={80}
        shape="none"
        colorBack="#00000000"
        colorTint={CHROME.tint}
        repetition={1.7}
        softness={0.1}
        shiftRed={CHROME.shiftRed}
        shiftBlue={CHROME.shiftBlue}
        distortion={0.1}
        contour={0.5}
        angle={80}
        scale={1}
        speed={next}
        minPixelRatio={2}
        maxPixelCount={89600}
        webGlContextAttributes={{ preserveDrawingBuffer: true }}
      />,
    )
  }
  setSpeed(0)

  const size = (el: HTMLElement, m: Metal) => {
    m.w = el.offsetWidth
    m.h = el.offsetHeight
    m.r = parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0
    m.glass.style.borderRadius = `${Math.max(0, m.r - 2.5)}px`
    for (const c of [m.ring, m.halo]) {
      c.width = Math.ceil((m.w + PAD * 2) * dpr)
      c.height = Math.ceil((m.h + PAD * 2) * dpr)
    }
  }
  const resize = new ResizeObserver((entries) => entries.forEach((e) => { const m = metals.get(e.target as HTMLElement); if (m) size(e.target as HTMLElement, m) }))
  const seen = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? visible.add(e.target as HTMLElement) : visible.delete(e.target as HTMLElement)))
    wake()
  })

  const draw = (el: HTMLElement, m: Metal, src: HTMLCanvasElement) => {
    const rc = m.ring.getContext('2d')
    if (!rc || !m.w) return
    const [x, y, bw, bh] = [PAD * dpr, PAD * dpr, m.w * dpr, m.h * dpr]
    const radius = Math.max(0, Math.min(m.r * dpr, bw / 2, bh / 2))
    // Cover-crop the shader to the button, keep only the rounded rect.
    const k = Math.max(bw / src.width, bh / src.height)
    const [cw, ch] = [bw / k, bh / k]
    rc.globalCompositeOperation = 'copy'
    rc.drawImage(src, (src.width - cw) / 2, (src.height - ch) / 2, cw, ch, x, y, bw, bh)
    rc.globalCompositeOperation = 'destination-in'
    rc.beginPath()
    rc.roundRect(x, y, bw, bh, radius)
    rc.fill()
    // The halo is the same ring, blurred by CSS (on the GPU, not in this loop).
    const hc = m.halo.getContext('2d')
    if (hc) {
      hc.globalCompositeOperation = 'copy'
      hc.drawImage(m.ring, 0, 0)
    }
    if (!el.classList.contains('is-metal')) el.classList.add('is-metal')
  }

  let frame = 0
  let last = 0
  let moving = false
  const tick = (t: number) => {
    frame = 0
    const src = host.querySelector('canvas')
    if (t - last >= 1000 / FPS && src?.width) {
      last = t
      visible.forEach((el) => { const m = metals.get(el); if (m) draw(el, m, src) })
      if (still) { setSpeed(0); return } // one still frame of chrome
    }
    frame = requestAnimationFrame(tick)
  }
  // Runs only while a metal button is on screen and the board is still.
  function wake() {
    const run = visible.size > 0 && !moving && !document.hidden
    setSpeed(run && !still ? 1 : 0)
    if (run && !frame) frame = requestAnimationFrame(tick)
    if (!run && frame) { cancelAnimationFrame(frame); frame = 0 }
  }
  window.addEventListener('fisheye-motion', (e) => { moving = (e as CustomEvent<boolean>).detail; wake() }, true)
  document.addEventListener('visibilitychange', wake)

  // Buttons come and go with sheets and case studies: pick up new ones, drop removed ones.
  const fit = (el: HTMLElement) => {
    if (metals.has(el)) return
    const fx = document.createElement('span')
    fx.className = 'metal-fx'
    fx.setAttribute('aria-hidden', 'true')
    const halo = document.createElement('canvas')
    halo.className = 'metal-halo'
    const ring = document.createElement('canvas')
    ring.className = 'metal-ring'
    const glass = document.createElement('span')
    glass.className = 'metal-glass'
    fx.append(halo, ring, glass)
    // First child, so React's own children (text, icons) keep their places.
    el.prepend(fx)
    const m: Metal = { ring, halo, glass, w: 0, h: 0, r: 0 }
    metals.set(el, m)
    size(el, m)
    resize.observe(el)
    seen.observe(el)
  }
  let scanQueued = false
  const scan = () => {
    scanQueued = false
    document.querySelectorAll<HTMLElement>(SELECTOR).forEach(fit)
    metals.forEach((_, el) => {
      if (el.isConnected) return
      metals.delete(el)
      visible.delete(el)
      resize.unobserve(el)
      seen.unobserve(el)
    })
    wake()
  }
  // Batched: the code wall and morph cards change the DOM all the time, so at most one scan per 300ms.
  new MutationObserver(() => { if (!scanQueued) { scanQueued = true; window.setTimeout(scan, 300) } }).observe(document.body, { childList: true, subtree: true })
  scan()
}
