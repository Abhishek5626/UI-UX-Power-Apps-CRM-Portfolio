/**
 * His temper breaks the portfolio into pixels (user, 20 Dec; ref: the second click effect, 0:13, in
 * youtube.com/watch?v=XN6FcnIU07Y, softer and slower): a slow front travels out from him, lighting frosted red
 * pixel tiles that pop and fade; each card it reaches is jerked away hard, lifted
 * and tipped, flickers as if breaking up, then slowly comes home.
 * Light by design: one canvas only while the wave runs (a few thousand rects a frame at most); cards animate
 * `transform` only (an opacity dip cost ~10 fps: it re-rendered each card with its films, 21 Dec).
 */
const SPEED = 0.9 // px per ms the front travels: a little slow, so it can be watched

// Anger reds, deep to rose.
const COLOURS = ['#b91c1c', '#dc2626', '#ef4444', '#f87171', '#e11d48', '#dc2626', '#ef4444', '#fb7185', '#991b1b', '#ef4444']

/** From the point (x, y) on screen: where he stands, centre stage, when he blows. */
/** `reach` 0..1: how far the shockwave travels (user, 22 Dec: a few cards first, wider with every click). */
// The field skips its off-screen tiles (content-visibility: hidden); measuring a card in one forced that tile's whole
// layout, ~3 ms a card and ~80 ms a tap, only to find it off screen (phone audit, 23 Dec).
const offstage = (el: Element) => el.closest<HTMLElement>('.project-fisheye-tile')?.style.contentVisibility === 'hidden'

export function quake(x: number, y: number, strength: 1 | 2, reach = 1) {
  const far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y)) * reach
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const force = 0.3 + 0.7 * reach // the first blow is gentle; each click hits harder (user, 22 Dec)

  // The cards: jerked away as the front hits (fast), lifted and tipped, a breaking-up flicker, then home (slow).
  const push = (strength === 2 ? 90 : 60) * force // px outward
  const lift = (strength === 2 ? 60 : 40) * force // px toward the viewer
  const tip = (strength === 2 ? 12 : 9) * force // deg
  // Under an open case study the board's cards can't be seen: shaking them would only cost frames.
  const covered = !!document.querySelector('.project-drawer')
  // Every box is read before anything is written: a read after an animate() or the pixel canvas forced a full
  // style and layout pass per card (≈200 ms a tap on a phone-speed CPU, 22 Dec).
  const cards = (covered ? [] : [...document.querySelectorAll<HTMLElement>('[data-repel]')]).filter((c) => !offstage(c)).map((card) => [card, card.getBoundingClientRect()] as const)
  const bits = looseRead(x, y, far)
  pixels(x, y, far, strength)
  for (const [card, r] of cards) {
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue
    const cx = r.left + r.width / 2 - x
    const cy = r.top + r.height / 2 - y
    const d = Math.hypot(cx, cy) || 1
    if (d > far) continue
    const [ux, uy] = [cx / d, cy / d]
    const k = Math.max(0.5, 1 - d / (far * 1.5))
    const spin = (ux * uy >= 0 ? 1 : -1) * (strength === 2 ? 3 : 2) * k
    const at = (p: number, z: number, t: number, s: number) =>
      `perspective(1000px) translate3d(${(ux * push * k * p).toFixed(2)}px, ${(uy * push * k * p).toFixed(2)}px, ${(lift * k * z).toFixed(2)}px) rotateX(${(-uy * tip * k * t).toFixed(2)}deg) rotateY(${(ux * tip * k * t).toFixed(2)}deg) rotate(${(spin * s).toFixed(2)}deg)`
    card.animate(
      [
        { transform: at(0, 0, 0, 0), easing: 'cubic-bezier(0.05, 0.9, 0.2, 1)' },
        { transform: at(1, 1, 1, 1), offset: 0.1, easing: 'cubic-bezier(0.3, 0, 0.5, 1)' }, // the jerk
        { transform: at(0.86, 0.7, 0.2, 0.7), offset: 0.3, easing: 'cubic-bezier(0.45, 0, 0.3, 1)' },
        { transform: at(-0.06, 0, -0.08, -0.1), offset: 0.78, easing: 'ease-in-out' }, // a soft overshoot
        { transform: at(0, 0, 0, 0) },
      ],
      { duration: strength === 2 ? 1700 : 1400, delay: d / SPEED, easing: 'linear' },
    )
  }
  looseWrite(bits, x, y, far, strength, force)
}

// The small things shake loose too (user, 20 Dec): headings, body text, badges, the corner controls and the ask bar.
// Added on top of whatever transform they (and their card) already have, so nothing jumps out of place.
const LOOSE = [
  '.hero-headline', '.hero-role-row', '.hero-current-badge', '.hero-summary',
  '.corner-theme-toggle', '.ask-dock', '.portfolio-nav button',
  '[data-repel] :is(h2, h3, [class*="badge"], [class*="chip"], [class*="pill"], [class*="tag"])',
].join(',')

function looseRead(x: number, y: number, far: number) {
  const study = document.querySelector('.project-drawer')
  let n = 0
  const done = new Set<HTMLElement>()
  const jobs: [HTMLElement, number, DOMRect][] = []
  for (const found of document.querySelectorAll<HTMLElement>(LOOSE)) {
    if (n >= 80) break // shortcut: caps the work per wave; raise if bigger pages need every piece
    if (found.closest('.mascot, .mascot-chat') || offstage(found)) continue
    if (study && !found.closest('.project-drawer')) continue // the board under a case study can't be seen
    // Inline boxes can't move (the phone headline is inline, 20 Dec): shake the block that holds them.
    let el = found
    while (el.parentElement && getComputedStyle(el).display === 'inline') el = el.parentElement
    if (done.has(el)) continue
    done.add(el)
    const base = parseFloat(getComputedStyle(el).rotate) || 0 // keep a piece's own tilt (the Ex-Real badge)
    const r = el.getBoundingClientRect()
    if (Math.hypot(r.left + r.width / 2 - x, r.top + r.height / 2 - y) > far) continue
    if (!r.width || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue
    n++
    jobs.push([el, base, r])
  }
  return jobs
}

// Writes only after every read (perf, 20 Dec: reading between animate() calls forced ~35 ms of layout).
function looseWrite(jobs: [HTMLElement, number, DOMRect][], x: number, y: number, far: number, strength: 1 | 2, force: number) {
  const push = (strength === 2 ? 30 : 20) * force // px: big enough to read on a phone (18/12 looked still, 20 Dec)
  for (const [el, base, r] of jobs) {
    const cx = r.left + r.width / 2 - x
    const cy = r.top + r.height / 2 - y
    const d = Math.hypot(cx, cy) || 1
    const k = Math.max(0.4, 1 - d / (far * 1.4)) * push
    const [ux, uy] = [cx / d, cy / d]
    // A slight tilt, not a wobble: the big random turns and the back-and-forth read cartoonish (user, 22 Dec).
    const turn = (Math.random() < 0.5 ? -1 : 1) * (strength === 2 ? 3 : 2) * force
    // The translate/rotate properties stack on an element's own transform without composite:'add', which iOS
    // Safari ignored (the headline stood still on a phone, 20 Dec).
    const at = (p: number, t: number) => ({ translate: `${(ux * k * p).toFixed(1)}px ${(uy * k * p).toFixed(1)}px`, rotate: `${(base + turn * t).toFixed(2)}deg` })
    el.animate(
      [
        { ...at(0, 0), easing: 'cubic-bezier(0.2, 0.7, 0.3, 1)' },
        { ...at(1, 1), offset: 0.18, easing: 'cubic-bezier(0.45, 0, 0.25, 1)' },
        { ...at(-0.08, -0.08), offset: 0.7, easing: 'ease-in-out' },
        at(0, 0),
      ],
      { duration: strength === 2 ? 1500 : 1250, delay: d / SPEED + Math.random() * 40, easing: 'linear' },
    )
  }
}

/**
 * The blocky pixel reveal: frosted red square tiles on a grid light up as the front reaches them (a jagged pixel
 * edge, each tile a little early or late), pop to full size, hold a moment and fade, so a band of pixels travels out.
 */
function pixels(x: number, y: number, far: number, strength: 1 | 2) {
  const dpr = 1 // square tiles need no extra sharpness; a 1.25–2× full-screen canvas cost frames (perf, 21 Dec)
  document.querySelector('.mascot-pixels')?.remove() // one wave at a time: each blow stacked another full-screen canvas
  const canvas = document.createElement('canvas')
  canvas.className = 'mascot-pixels'
  canvas.width = Math.ceil(innerWidth * dpr)
  canvas.height = Math.ceil(innerHeight * dpr)
  document.body.append(canvas)
  const ctx = canvas.getContext('2d')
  if (!ctx) return canvas.remove()
  ctx.scale(dpr, dpr)

  const CELL = 12 // tile pitch, px: small, for a finer ripple
  const JAG = 70 // px a tile may light early or late: the ragged pixel edge
  const LIFE = strength === 2 ? 560 : 440 // ms a tile lives
  const PEAK = strength === 2 ? 0.78 : 0.6 // its strongest opacity: present, not a wall
  type Tile = { x: number; y: number; at: number; c: string; a: number }
  const tiles: Tile[] = []
  for (let gy = 0; gy * CELL < innerHeight; gy++)
    for (let gx = 0; gx * CELL < innerWidth; gx++) {
      const cx = gx * CELL + CELL / 2
      const cy = gy * CELL + CELL / 2
      const d = Math.hypot(cx - x, cy - y)
      if (Math.random() < 0.18 + (d / far) * 0.35) continue // sparser as it travels, so it breaks apart
      tiles.push({
        x: gx * CELL,
        y: gy * CELL,
        at: (d + (Math.random() - 0.5) * JAG) / SPEED,
        c: COLOURS[(Math.random() * COLOURS.length) | 0],
        a: (0.55 + Math.random() * 0.45) * PEAK * Math.max(0.45, 1 - d / (far * 1.3)),
      })
    }
  tiles.sort((a, b) => (a.c < b.c ? -1 : a.c > b.c ? 1 : 0)) // one fillStyle change per colour, not per tile
  const end = tiles.reduce((m, t) => Math.max(m, t.at), 0) + LIFE
  const start = performance.now()
  let drawn = -1e9
  const tick = (now: number) => {
    const t = now - start
    if (t > end || !canvas.isConnected) return canvas.remove()
    // Thousands of tiles: at most ~72 redraws a second (every other frame at 144 Hz, every frame at 60), so the rest of
    // the page keeps its frames.
    if (now - drawn < 12) return void requestAnimationFrame(tick)
    drawn = now
    ctx.clearRect(0, 0, canvas.width, canvas.height) // not innerWidth: read in a frame, it forced a full restyle (33x a tantrum)
    // Two passes so the colour is set ~once per frame per colour, not twice per tile (thousands of tiles).
    const lit: [number, number, number, number][] = []
    let fill = ''
    for (const p of tiles) {
      const age = (t - p.at) / LIFE
      if (age < 0 || age >= 1) continue
      const pop = Math.min(1, age / 0.14) // grow in quick
      const s = (CELL - 1.5) * (0.45 + 0.55 * (1 - (1 - pop) ** 3))
      const o = (CELL - s) / 2
      const a = p.a * (age < 0.14 ? pop : (1 - (age - 0.14) / 0.86) ** 1.4)
      if (fill !== p.c) ctx.fillStyle = fill = p.c
      ctx.globalAlpha = a
      ctx.fillRect(p.x + o, p.y + o, s, s)
      lit.push([p.x + o, p.y + o, s, a * 0.6])
    }
    // A lit top edge, so each tile reads as a frosted glass pixel, not a flat swatch.
    ctx.fillStyle = '#ffffff'
    for (const [lx, ly, ls, la] of lit) {
      ctx.globalAlpha = la
      ctx.fillRect(lx, ly, ls, 1)
    }
    requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
