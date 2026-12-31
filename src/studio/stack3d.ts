import * as THREE from 'three'
import { SVGLoader } from 'three/examples/jsm/loaders/SVGLoader.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { CLAUDE, GITHUB, OPENAI } from './stackIcons.ts'

/* The hero's stack in real 3D: four lacquered tiles with raised logos, and the timeline card as a machined tray with a
   pocket per tool. One scene, drawn twice: a canvas under the card's text (tray, pockets, shadows) and one over it (the
   tiles), so a tile in flight passes in front of the ruler while the ruler still reads on the tray.
   HeroStudio keeps driving every tile's flight; this only gives each pose depth, tilt, light and shadow. */

type Rect = { x: number; y: number; w: number; h: number }
type Mark = { bg: string; vb: [number, number]; size: [number, number]; paths: { d: string; fill: string }[] }

const MARKS: Mark[] = [
  { bg: '#d97757', vb: [24, 24], size: [0.46, 0.46], paths: [{ d: CLAUDE, fill: '#ffffff' }] },
  { bg: '#1e1e1e', vb: [38, 57], size: [0.3, 0.45], paths: [
    { fill: '#1ABCFE', d: 'M19 28.5a9.5 9.5 0 1 1 19 0 9.5 9.5 0 0 1-19 0z' },
    { fill: '#0ACF83', d: 'M0 47.5A9.5 9.5 0 0 1 9.5 38H19v9.5a9.5 9.5 0 1 1-19 0z' },
    { fill: '#FF7262', d: 'M19 0v19h9.5a9.5 9.5 0 1 0 0-19H19z' },
    { fill: '#F24E1E', d: 'M0 9.5A9.5 9.5 0 0 0 9.5 19H19V0H9.5A9.5 9.5 0 0 0 0 9.5z' },
    { fill: '#A259FF', d: 'M0 28.5A9.5 9.5 0 0 0 9.5 38H19V19H9.5A9.5 9.5 0 0 0 0 28.5z' },
  ] },
  { bg: '#0d1117', vb: [24, 24], size: [0.46, 0.46], paths: [{ d: GITHUB, fill: '#ffffff' }] },
  { bg: '#10a37f', vb: [24, 24], size: [0.46, 0.46], paths: [{ d: OPENAI, fill: '#ffffff' }] },
]

const DIST = 1500           // camera distance in px: sets how strong the perspective is
const EYE = 0.3             // the eye sits 30% down the section, so we look slightly down into the tray
const TH = 0.16             // tile thickness, as a share of its width
const FIT = 0.94           // a tile is a little smaller than its pocket, so the pocket's wall shows around it
const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v))

// Figma-smoothed corners (radius 26%) are close to a superellipse of power 4.
const squircle = (w: number, h: number, cx = 0, cy = 0, n = 4, seg = 80) =>
  Array.from({ length: seg }, (_, i) => {
    const a = (i / seg) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a)
    return new THREE.Vector2(cx + Math.sign(c) * Math.abs(c) ** (2 / n) * w / 2, cy + Math.sign(s) * Math.abs(s) ** (2 / n) * h / 2)
  })

export function mountStack3D(el: HTMLElement) {
  const canvas = (cls: string) => { const c = document.createElement('canvas'); c.className = `hs-gl ${cls}`; c.setAttribute('aria-hidden', 'true'); return c }
  const back = canvas('hs-gl-back'), front = canvas('hs-gl-front')
  const renderer = (c: HTMLCanvasElement, shadows: boolean) => {
    const r = new THREE.WebGLRenderer({ canvas: c, alpha: true, antialias: true })
    r.toneMapping = THREE.NeutralToneMapping
    r.shadowMap.enabled = shadows; r.shadowMap.type = THREE.PCFSoftShadowMap
    return r
  }
  const rb = renderer(back, true), rf = renderer(front, false) // throws without WebGL: the caller keeps the flat tiles
  el.prepend(back); el.append(front)
  const room = (r: THREE.WebGLRenderer) => { const p = new THREE.PMREMGenerator(r), t = p.fromScene(new RoomEnvironment(), 0.03).texture; p.dispose(); return t }
  const envB = room(rb), envF = room(rf)

  const scene = new THREE.Scene()
  const camera = new THREE.PerspectiveCamera(30, 1, 100, 6000)
  const key = new THREE.DirectionalLight(0xffffff, 1.5)
  key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 7; key.shadow.bias = -0.0005; key.shadow.normalBias = 1.2
  const pool = new THREE.PointLight(0xffffff, 1.1, 0, 0)   // a soft pool of studio light across the tray, so its top is not one flat tone
  scene.add(key, key.target, pool)
  scene.environmentIntensity = 0.62

  // ---- tiles ----
  const body = (() => {
    const g = new THREE.ExtrudeGeometry(new THREE.Shape(squircle(FIT, FIT)), { depth: TH - 0.07, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.035, bevelOffset: -0.035, bevelSegments: 6 })
    g.translate(0, 0, -(TH - 0.07) / 2)
    return g
  })()
  const loader = new SVGLoader()
  const tiles = MARKS.map((m, i) => {
    const g = new THREE.Group()
    const base = new THREE.Mesh(body, new THREE.MeshPhysicalMaterial({ color: m.bg, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.14, envMapIntensity: 1.5 }))
    base.castShadow = true; base.receiveShadow = true
    g.add(base)
    const k = Math.min(m.size[0] / m.vb[0], m.size[1] / m.vb[1])
    for (const p of m.paths) {
      const shapes = loader.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${p.d}"/></svg>`).paths.flatMap(sp => SVGLoader.createShapes(sp))
      const lg = new THREE.ExtrudeGeometry(shapes, { depth: 0.6, bevelEnabled: true, bevelThickness: 0.35, bevelSize: 0.3, bevelOffset: -0.3, bevelSegments: 4, curveSegments: 10 })
      lg.translate(-m.vb[0] / 2, -m.vb[1] / 2, 0)
      const logo = new THREE.Mesh(lg, new THREE.MeshPhysicalMaterial({ color: p.fill, roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08 }))
      logo.scale.set(k, -k, k)          // SVG's y runs down
      logo.position.z = TH / 2 - 0.004
      logo.castShadow = true
      g.add(logo)
    }
    scene.add(g)
    return { g, f: 0, cx: 0, cy: 0, w: 1, rot: 0, dir: i % 2 ? -1 : 1 }
  })

  // ---- tray, pockets, page ----
  const trayMat = new THREE.MeshPhysicalMaterial({ color: '#131316', roughness: 0.42, metalness: 0.4, clearcoat: 0.6, clearcoatRoughness: 0.3 })
  const floorMat = new THREE.MeshStandardMaterial({ color: '#232327', roughness: 0.8 })
  // Light theme: the tray is frosted lavender glass with a fine dot grid. Extruded caps take world px as UVs, so the repeat is the dot pitch.
  const dots = document.createElement('canvas'); dots.width = dots.height = 64
  { const x = dots.getContext('2d')!; x.fillStyle = '#fff'; x.fillRect(0, 0, 64, 64); x.fillStyle = '#d3c8f3'; x.beginPath(); x.arc(32, 32, 5, 0, 7); x.fill() }
  const dotMap = new THREE.CanvasTexture(dots); dotMap.colorSpace = THREE.SRGBColorSpace; dotMap.wrapS = dotMap.wrapT = THREE.RepeatWrapping; dotMap.repeat.set(1 / 14, 1 / 14); dotMap.anisotropy = 8
  const skin = () => {
    const dk = document.documentElement.dataset.theme === 'dark'
    trayMat.color.set(dk ? '#131316' : '#f1ecff'); trayMat.metalness = dk ? 0.4 : 0; trayMat.roughness = dk ? 0.42 : 0.55; trayMat.clearcoat = dk ? 0.6 : 0.35
    trayMat.map = dk ? null : dotMap; trayMat.needsUpdate = true; floorMat.color.set(dk ? '#232327' : '#ddd4f7'); dirty = 4
  }
  const themeMo = new MutationObserver(skin); themeMo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
  const tray = new THREE.Mesh(new THREE.BufferGeometry(), trayMat); tray.castShadow = true; tray.receiveShadow = true
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), floorMat); floor.receiveShadow = true
  const page = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShadowMaterial({ opacity: 0.2 })); page.receiveShadow = true
  scene.add(tray, floor, page)

  let W = 1, H = 1, R: Rect = { x: 0, y: 0, w: 1, h: 1 }, pocket = 12, dirty = 4, raf = 0, seen = true, dead = false
  const layout = (card: Rect, wells: Rect[], top: number) => {
    W = el.clientWidth; H = el.clientHeight
    const u = card.w / 1372, d = 44 * u, bt = 3.4 * u   // a thick slab: its far edge and its shadow show past the top
    pocket = 19 * u
    // Tray: the card's outline with a squircle pocket cut for each tool. World units are px, y up.
    const r = Math.max(30 * u, 12), x0 = card.x, x1 = card.x + card.w, y0 = -card.y, y1 = -(card.y + card.h)
    const s = new THREE.Shape()
    s.moveTo(x0 + r, y0); s.lineTo(x1 - r, y0); s.absarc(x1 - r, y0 - r, r, Math.PI / 2, 0, true)
    s.lineTo(x1, y1 + r); s.absarc(x1 - r, y1 + r, r, 0, -Math.PI / 2, true)
    s.lineTo(x0 + r, y1); s.absarc(x0 + r, y1 + r, r, -Math.PI / 2, -Math.PI, true)
    s.lineTo(x0, y0 - r); s.absarc(x0 + r, y0 - r, r, Math.PI, Math.PI / 2, true)
    const inC = wells.filter(w => w.y + w.h / 2 > card.y) // a seat outside the card (Glint's, on phones) gets no pocket
    for (const w of inC) s.holes.push(new THREE.Path(squircle(w.w, w.h, w.x + w.w / 2, -(w.y + w.h / 2)).reverse()))
    tray.geometry.dispose()
    tray.geometry = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelThickness: bt, bevelSize: bt, bevelOffset: -bt, bevelSegments: 5, curveSegments: 24 })
    tray.position.z = -(d + bt)                                  // its top face is the page plane, so the card's text sits on it
    // The floor only has to sit under the pockets; kept inside the card's rounded corners so it never peeks out.
    const fx0 = Math.min(...inC.map(w => w.x)), fx1 = Math.max(...inC.map(w => w.x + w.w)), fy0 = Math.min(...inC.map(w => w.y)), fy1 = Math.max(...inC.map(w => w.y + w.h))
    floor.scale.set(fx1 - fx0 + 8 * u, fy1 - fy0 + 8 * u, 1); floor.position.set((fx0 + fx1) / 2, -(fy0 + fy1) / 2, -pocket)
    // Both canvases cover the same block: from the badge down past the card, with room for shadows.
    const pad = 80
    R = { x: clamp(card.x - pad, 0, W), y: clamp(top - pad, 0, H), w: 0, h: 0 }
    R.w = clamp(card.x + card.w + pad, 0, W) - R.x; R.h = clamp(card.y + card.h + pad * 1.4, 0, H) - R.y
    // The page catches tile shadows only above the card (the card has its own CSS shadow), right at the page's surface.
    const ph = Math.max(1, card.y - R.y)
    page.scale.set(R.w, ph, 1); page.position.set(R.x + R.w / 2, -(R.y + ph / 2), -1)
    const dpr = Math.min(matchMedia('(pointer: coarse)').matches ? 1.5 : 2, devicePixelRatio || 1) // phones: 1.5x backing store, the tiles stay crisp and fill cost drops ~45%
    for (const [c, rr] of [[back, rb], [front, rf]] as const) {
      c.style.left = `${R.x}px`; c.style.top = `${R.y}px`
      rr.setPixelRatio(dpr); rr.setSize(R.w, R.h)
    }
    camera.position.set(W / 2, -H * EYE, DIST)
    const mx = R.x + R.w / 2, my = -(R.y + R.h / 2), sc = key.shadow.camera
    key.target.position.set(mx, my, 0)
    pool.position.set(card.x + card.w * 0.3, -(card.y - card.h * 0.5), 620)
    sc.left = -R.w * 0.62; sc.right = R.w * 0.62; sc.top = R.h * 0.62; sc.bottom = -R.h * 0.62; sc.near = 200; sc.far = 3200; sc.updateProjectionMatrix()
    aim()
    dirty = 4
  }
  const aim = () => { const t = key.target.position; key.position.set(t.x - 420, t.y + 620, 1250) }
  // Small moments: every few seconds one docked tile does a little move of its own (its tilt rolls once round in a small circle, with a slight lift), then it rests.
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
  let mo: { i: number; t0: number; dur: number; kind: number; sgn: number } | null = null, nextAt = 0, lastI = -1

  const tile = (i: number, b: Rect & { rot: number }, f: number) => {
    const t = tiles[i]
    t.f = clamp(f, 0, 1); t.cx = b.x + b.w / 2; t.cy = b.y + b.h / 2; t.w = b.w; t.rot = b.rot
    dirty = Math.max(dirty, 2)
  }
  const pose = (now: number) => {
    const docked = tiles.every(t => t.f > 0.98)
    if (!docked || calm) { mo = null; nextAt = now + 1800 }
    else if (!mo && now > nextAt) {
      let i = Math.floor(Math.random() * tiles.length); if (i === lastI) i = (i + 1) % tiles.length
      mo = { i: lastI = i, t0: now, dur: 1200 + Math.random() * 500, kind: Math.random() * 6.28, sgn: Math.random() < 0.5 ? -1 : 1 } // kind = the angle the roll starts at
    }
    const p = mo ? (now - mo.t0) / mo.dur : 0
    if (mo && p >= 1) { mo = null; nextAt = now + 350 + Math.random() * 900 }
    tiles.forEach((t, i) => {
      const arc = Math.sin(Math.PI * t.f), th = TH * t.w
      const e = mo && mo.i === i ? Math.sin(Math.PI * p) : 0, a = mo ? mo.kind + mo.sgn * 2 * Math.PI * p : 0
      // In the badge a tile rests on the page; docked it sits on the pocket's floor; between the two it lifts toward the eye.
      t.g.position.set(t.cx, -t.cy, th / 2 - pocket * t.f + arc * t.w * 1.05 + e * t.w * 0.07)
      t.g.scale.setScalar(t.w)
      t.g.rotation.set(e * 0.2 * Math.cos(a) - arc * 0.5, e * 0.24 * Math.sin(a) + arc * 0.6 * t.dir, (-t.rot * Math.PI) / 180 + e * 0.05 * Math.sin(a))
    })
    return !!mo
  }
  const render = () => {
    aim()
    const FH = 2 * Math.max(H * EYE, H * (1 - EYE))
    camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(FH / 2 / DIST)); camera.aspect = W / FH
    camera.setViewOffset(W, FH, R.x, R.y - (H * EYE - FH / 2), R.w, R.h)
    tray.visible = floor.visible = page.visible = true; scene.environment = envB; rb.render(scene, camera)
    tray.visible = floor.visible = page.visible = false; scene.environment = envF; rf.render(scene, camera)
  }
  const loop = () => {
    if (dead) return
    raf = requestAnimationFrame(loop)
    if (!seen) return
    const moving = pose(performance.now())
    if (dirty > 0 || moving) { render(); dirty-- }
  }
  const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) dirty = 2 })
  skin()
  io.observe(el)
  raf = requestAnimationFrame(loop)

  return {
    layout, tile,
    dispose: () => {
      dead = true; cancelAnimationFrame(raf); io.disconnect()
      rb.dispose(); rf.dispose(); back.remove(); front.remove()
    },
  }
}
