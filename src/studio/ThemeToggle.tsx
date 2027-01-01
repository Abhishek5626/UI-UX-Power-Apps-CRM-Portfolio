import { useEffect, useRef } from 'react'
import './theme-toggle.css'

/* The pixel theme switch (rebuilt from the user's recording; first built as public/studio/toggle-lab.html): a pressed-in track, a glass knob,
   a pixel sun that scatters and re-forms as a moon, and a rim light that runs round the knob. Sets html[data-theme] while the Studio page is open. */
const G = 17, C = (G - 1) / 2, pts = (f: (x: number, y: number) => boolean) => { const o: number[][] = []; for (let y = 0; y < G; y++) for (let x = 0; x < G; x++) if (f(x - C, y - C)) o.push([x, y]); return o }
const SUN = pts((x, y) => { const d = Math.hypot(x, y); if (d <= 2.6) return true; const a = Math.atan2(y, x) / (Math.PI / 4), near = Math.abs(a - Math.round(a)) < .08 / Math.max(d / 5, .6); return near && d >= 4.2 && d <= 6.3 })
const MOON = pts((x, y) => (Math.hypot(x + .4, y - .4) <= 5.2 && Math.hypot(x - 2.6, y + 2.4) > 4.4) || (Math.abs(x - 5.5) + Math.abs(y + 5.5) <= 1 && (Math.abs(x - 5.5) < .6 || Math.abs(y + 5.5) < .6)))
const N = Math.max(SUN.length, MOON.length), rnd = (n: number) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s) }

export function ThemeToggle() {
  const btn = useRef<HTMLButtonElement>(null), cvRef = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const cv = cvRef.current, cx = cv?.getContext('2d'), b = btn.current, root = document.documentElement
    if (!cv || !cx || !b) return
    let p = 0, target = 0, last = 0, raf = 0 // p: 0 = sun (light), 1 = moon (dark)
    const at = (set: number[][], i: number) => set[i % set.length]
    const draw = () => {
      const S = cv.width, cell = S * .62 / G, off = (S - cell * G) / 2, e = p * p * (3 - 2 * p), burst = Math.sin(Math.PI * p)
      cx.clearRect(0, 0, S, S)
      const v = Math.round(40 + 215 * e); cx.fillStyle = `rgb(${v},${v},${v})` // dark dots on the light knob, white on the dark one
      for (let i = 0; i < N; i++) {
        const a = at(SUN, i), b = at(MOON, i), extra = i >= (e < .5 ? SUN.length : MOON.length) // spare pixels only show while everything is in the air
        const ang = rnd(i) * 6.283, far = (2 + rnd(i + 9) * 5) * burst
        const x = a[0] + (b[0] - a[0]) * e + Math.cos(ang) * far, y = a[1] + (b[1] - a[1]) * e + Math.sin(ang) * far, sz = cell * (.78 - .3 * burst * rnd(i + 3))
        cx.globalAlpha = extra ? burst * .8 : 1 - .25 * burst
        cx.fillRect(off + x * cell + (cell - sz) / 2, off + y * cell + (cell - sz) / 2, sz, sz)
      }
    }
    const tick = (now: number) => { const dt = Math.min(now - last, 50); last = now; const step = dt / 1100; p = target > p ? Math.min(target, p + step) : Math.max(target, p - step); draw(); raf = p === target ? 0 : requestAnimationFrame(tick) }
    const set = (dark: boolean, jump = false) => {
      root.dataset.theme = dark ? 'dark' : 'light'; b.setAttribute('aria-checked', String(dark)); target = dark ? 1 : 0
      try { localStorage.setItem('studio-theme', dark ? 'dark' : 'light') } catch { /* private mode: the choice just is not kept */ }
      if (jump || matchMedia('(prefers-reduced-motion: reduce)').matches) { p = target; draw() } else if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick) }
    }
    // The agency page is dark only (user, 1 Jan 2027): a tap explains instead of switching.
    let noteT = 0
    const note = document.createElement('p'); note.className = 'tg-note'; note.setAttribute('role', 'status'); note.textContent = 'Admin has disabled white mode'
    document.body.append(note)
    const click = () => { note.classList.add('is-on'); clearTimeout(noteT); noteT = window.setTimeout(() => note.classList.remove('is-on'), 2200) }
    const before = root.dataset.theme
    set(true, true)
    b.addEventListener('click', click)
    return () => { b.removeEventListener('click', click); cancelAnimationFrame(raf); clearTimeout(noteT); note.remove(); if (before) root.dataset.theme = before; else delete root.dataset.theme }
  }, [])
  return <button ref={btn} className="tg" type="button" role="switch" aria-checked="true" aria-label="Dark mode (light mode is turned off)"><span className="tg-kn"><canvas ref={cvRef} width={200} height={200} /></span></button>
}
