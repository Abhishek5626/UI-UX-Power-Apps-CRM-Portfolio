/* The footer game's console as a real 3D model (three.js), used by FooterArcade.tsx.
   Form studied from a late-80s handheld (reference: an ArtStation model study, artwork d8gPrQ): 90 x 148 x 32 mm body with one big
   bottom-right corner, periwinkle lens, black D-pad, two magenta buttons, two slanted rubber pills, six speaker slots, ribbed back with a
   battery door, cartridge, side wheels and grips. Everything is built here from primitives and painted canvases: no downloaded mesh or
   texture, no brand marks.
   Units: the model is in millimetres, origin at the body centre, +y up, +z toward the viewer. The scene is in CSS pixels with the camera
   at the CSS perspective distance, so the game's DOM screen (rotated by CSS with the same angles) sits exactly on the lens. */
import * as THREE from 'three'
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'

export const BODY = { w: 90, h: 148, d: 32 }
/** The LCD window in mm from the body centre: the DOM screen is laid over this. z is how far it floats in front of the centre. */
export const LCD = { w: 64, h: 47, top: 55, z: 17 }
export const PERSPECTIVE = 1400
type Act = 'u' | 'd' | 'l' | 'r' | 'a' | 'b' | 'sound' | 'exit'
export type Hooks = { dir: (dx: number, dy: number) => void; a: () => void; b: () => void; sound: () => void; exit: () => void; drag: (dx: number, dy: number) => void; reset: () => void }

const INK = '#2c3270', K = 8 // K = texture pixels per mm
/* Openings cut into the front face, each a capsule in model mm: [centre x, centre y, angle, half length of its core, radius]. */
const DISH = [-24, -30, 0, 0, 15.5], AB = [26.5, -27.5, .44, 7.6, 8.6], PILLS = [[-6.5, -50.5, .44, 3.7, 2.9], [8, -50.5, .44, 3.7, 2.9]]
/** Six speaker slots leaning 20 degrees to the right; each is shortened from its lower end until it clears the big corner and the bottom edge. */
const SLOTS = Array.from({ length: 6 }, (_, i) => {
  const a = -.35 - Math.PI / 2, dx = Math.cos(a), dy = Math.sin(a), x = (i - 2.5) * 4.4, tx = 28 + x * Math.cos(.35), ty = -61.5 - x * Math.sin(.35); let hl = 7.4 - Math.abs(i - 2) * .25
  const topX = tx - dx * hl, topY = ty - dy * hl, clear = (px: number, py: number) => px <= 42 && py >= -70.3 && (px <= 24.4 || py >= -53.4 || Math.hypot(px - 24.4, py + 53.4) <= 16.9)
  while (hl > 2 && !clear(topX + dx * hl * 2, topY + dy * hl * 2)) hl -= .2
  return [topX + dx * hl, topY + dy * hl, a, hl, 1.05]
})
const capsule = ([cx, cy, a, hl, r]: number[], cw = false) => {
  const p = new THREE.Path(), dx = Math.cos(a) * hl, dy = Math.sin(a) * hl, q = Math.PI / 2
  if (cw) { p.absarc(cx + dx, cy + dy, r, a + q, a - q, true); p.absarc(cx - dx, cy - dy, r, a - q, a - 3 * q, true) } else { p.absarc(cx + dx, cy + dy, r, a - q, a + q, false); p.absarc(cx - dx, cy - dy, r, a + q, a + 3 * q, false) }
  p.closePath(); return p
}
const paint = (w: number, h: number, draw: (c: CanvasRenderingContext2D) => void, k = K) => {
  const cv = document.createElement('canvas'); cv.width = w * k; cv.height = h * k
  const c = cv.getContext('2d')!; c.scale(k, k); draw(c)
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t
}
const rr = (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => { c.beginPath(); c.roundRect(x, y, w, h, r) }
/** Engraved line: a dark line with a light one just under it. */
const groove = (c: CanvasRenderingContext2D, x0: number, y0: number, x1: number, y1: number, w = .35) => {
  c.lineWidth = w; c.strokeStyle = 'rgba(40,36,28,.34)'; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke()
  c.strokeStyle = 'rgba(255,255,255,.55)'; c.beginPath(); c.moveTo(x0 + (y0 === y1 ? 0 : w), y0 + (y0 === y1 ? w : 0)); c.lineTo(x1 + (y0 === y1 ? 0 : w), y1 + (y0 === y1 ? w : 0)); c.stroke()
}
const emboss = (c: CanvasRenderingContext2D, text: string, x: number, y: number, size: number, k = 1) => { c.font = `700 ${size}px Inter, system-ui, sans-serif`; c.textAlign = 'center'; c.fillStyle = `rgba(255,255,255,${Math.min(1, .6 * k)})`; c.fillText(text, x, y + .18); c.fillStyle = `rgba(40,36,28,${.3 * k})`; c.fillText(text, x, y) } // k = contrast
/** Per-pixel noise of +/- amt over what is painted: real plastic is never one flat tone or one flat gloss. */
const speckle = (c: CanvasRenderingContext2D, amt: number) => { const cv = c.canvas, im = c.getImageData(0, 0, cv.width, cv.height), d = im.data; for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - .5) * 2 * amt; d[i] += n; d[i + 1] += n; d[i + 2] += n } c.putImageData(im, 0, 0) }
/** Aged plastic for a w x h mm surface: a colour map that multiplies the shell colour (yellowed patches, dirt, rubbed pale spots, hairlines) and a
    roughness map (handled patches go shinier, scuffs duller). tile = the pattern wraps, for surfaces that repeat it. dirt = extra painting on the colour map,
    wear = extra painting on the roughness map (dark = polished). */
const aged = (w: number, h: number, seed: number, tile = false, dirt?: (c: CanvasRenderingContext2D) => void, wear?: (c: CanvasRenderingContext2D) => void) => {
  const rng = (s: number) => () => (s = (s * 16807) % 2147483647) / 2147483647, k = w * h / 8000
  const blobs = (c: CanvasRenderingContext2D, r: () => number, n: number, rgb: string, r0: number, r1: number, a0: number, a1: number) => {
    for (let i = 0; i < n; i++) {
      const x = r() * w, y = r() * h, rad = Math.min(w * .45, r0 + r() * (r1 - r0)), a = a0 + r() * (a1 - a0) // capped so a wrapped tile stays seamless
      for (const ox of tile ? [-w, 0, w] : [0]) for (const oy of tile ? [-h, 0, h] : [0]) { const g = c.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, rad); g.addColorStop(0, `rgba(${rgb},${a})`); g.addColorStop(1, `rgba(${rgb},0)`); c.fillStyle = g; c.fillRect(x + ox - rad, y + oy - rad, rad * 2, rad * 2) }
    }
  }
  const lines = (c: CanvasRenderingContext2D, r: () => number, n: number, tones: string[], a0: number, a1: number) => { c.lineWidth = .09; for (let i = 0; i < n; i++) { const x = r() * w, y = r() * h, a = r() * 6.28, l = .8 + r() * r() * 7, bend = (r() - .5) * l * .3; c.strokeStyle = `rgba(${tones[i % tones.length]},${a0 + r() * (a1 - a0)})`; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * l / 2 - Math.sin(a) * bend, y + Math.sin(a) * l / 2 + Math.cos(a) * bend, x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke() } } // short, slightly bent scratches
  const map = paint(w, h, c => {
    const r = rng(seed); c.fillStyle = '#f3f3f1'; c.fillRect(0, 0, w, h)
    blobs(c, r, 10 * k, '206,188,140', 24, 60, .03, .07); blobs(c, r, 5 * k, '84,70,48', 18, 40, .015, .04) // broad uneven yellowing and a faint grey cast; nothing small and round, which reads as airbrush
    for (let i = 0; i < 16 * k; i++) { // streaks running down the shell
      const x = r() * w, y = r() * h, sw = .5 + r() * 2.2, len = 14 + r() * 50, a = .025 + r() * .05
      for (const oy of tile ? [-h, 0, h] : [0]) { const g = c.createLinearGradient(0, y + oy, 0, y + oy + len); g.addColorStop(0, 'rgba(78,64,42,0)'); g.addColorStop(.25, `rgba(78,64,42,${a})`); g.addColorStop(1, 'rgba(78,64,42,0)'); c.fillStyle = g; c.fillRect(x, y + oy, sw, len) }
    }
    lines(c, rng(seed + 1), 60 * k, ['255,255,255', '60,52,36'], .12, .3); dirt?.(c); speckle(c, 7)
  })
  const rough = paint(w, h, c => { const r = rng(seed + 2); c.fillStyle = '#9c9c9c'; c.fillRect(0, 0, w, h); blobs(c, r, 10 * k, '70,70,70', 8, 26, .2, .5); blobs(c, r, 8 * k, '215,215,215', 4, 14, .2, .45); lines(c, rng(seed + 1), 60 * k, ['230,230,230'], .3, .6); wear?.(c); speckle(c, 26) })
  rough.colorSpace = THREE.NoColorSpace
  for (const t of [map, rough]) { t.repeat.set(1 / w, 1 / h); if (tile) t.wrapS = t.wrapT = THREE.RepeatWrapping; else t.offset.set(.5, .5) } // UVs are in mm (see flat() and the extrusions)
  return { map, roughnessMap: rough, roughness: 1 }
}
/** Dirt that gathers in the front face's grooves and wells, and a grubby rim. Same layout as frontArt. */
const faceDirt = (c: CanvasRenderingContext2D) => {
  const soft = (a: number, blur: number) => { c.shadowColor = c.strokeStyle = c.fillStyle = `rgba(74,60,38,${a})`; c.shadowBlur = blur * K }
  for (const [a, blur, lw] of [[.14, 2.4, 1], [.5, .4, .35]]) { soft(a, blur); c.lineWidth = lw; c.beginPath(); c.roundRect(6, 11, 78, 60, [2.5, 2.5, 13, 2.5]); c.stroke() }                                                   // round the lens
  soft(.3, .8); c.lineWidth = .4; c.beginPath(); c.moveTo(0, 5); c.lineTo(90, 5); c.moveTo(12, 0); c.lineTo(12, 5); c.moveTo(78, 0); c.lineTo(78, 5); c.stroke() // top grooves
  soft(.2, 3); c.beginPath(); c.arc(21, 104, 9, 0, 7); c.fill(); soft(.34, .9); c.lineWidth = .45; c.beginPath(); c.arc(21, 104, 15.3, 0, 7); c.stroke()                                                                                                // under the D-pad
  c.save(); c.translate(71.5, 101.5); c.rotate(-.44); soft(.34, .9); c.lineWidth = .45; rr(c, -16, -8.4, 32, 16.8, 8.4); c.stroke(); c.restore()                    // A/B well
  for (const x of [38.5, 53]) { c.save(); c.translate(x, 124.5); c.rotate(-.44); soft(.36, 1.4); rr(c, -6.9, -3.2, 13.8, 6.4, 3.2); c.fill(); c.restore() }           // pill wells
  for (const [x, y, a, hl, r] of SLOTS) { c.save(); c.translate(x + 45, 74 - y); c.rotate(-a); soft(.22, 1.2); rr(c, -hl - r, -r, (hl + r) * 2, r * 2, r); c.fill(); c.restore() }                // speaker
  c.shadowBlur = 0; c.shadowColor = 'transparent'
  { const y = c.createLinearGradient(0, 0, 90, 148); y.addColorStop(0, 'rgba(206,184,128,.14)'); y.addColorStop(.65, 'rgba(206,184,128,0)'); c.fillStyle = y; c.fillRect(0, 0, 90, 148) } // uneven yellowing: strongest at one corner, gone by the other
  held(c, [[3, 100, 26, .11], [88, 96, 24, .1], [8, 143, 24, .12], [70, 147, 26, .1], [45, 1, 30, .06]]); grub(c, [[18, 130, 16], [58, 122, 13], [42, 141, 15], [84, 112, 11], [6, 118, 11]], 5)
  const e = c.createRadialGradient(45, 70, 50, 45, 70, 92); e.addColorStop(0, 'rgba(84,70,48,0)'); e.addColorStop(1, 'rgba(84,70,48,.25)'); c.fillStyle = e; c.fillRect(0, 0, 90, 148)
}
/** Gloss of the front face: polished where thumbs and palms rub (round the D-pad and A/B, the lower corners), dull where dirt sits round the lens. */
const faceWear = (c: CanvasRenderingContext2D) => {
  for (const [x, y, r, a] of [[21, 104, 25, .6], [71.5, 101.5, 25, .6], [3, 122, 24, .5], [87, 118, 24, .5], [45, 138, 28, .3]]) { const g = c.createRadialGradient(x, y, r * .3, x, y, r); g.addColorStop(0, `rgba(40,40,40,${a})`); g.addColorStop(1, 'rgba(40,40,40,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2) }
  { const g = c.createLinearGradient(0, 86, 0, 124); g.addColorStop(0, 'rgba(40,40,40,0)'); g.addColorStop(.5, 'rgba(40,40,40,.28)'); g.addColorStop(1, 'rgba(40,40,40,0)'); c.fillStyle = g; c.fillRect(0, 86, 90, 38) } // the band the thumbs sweep across
  c.strokeStyle = 'rgba(235,235,235,.7)'; c.lineWidth = .8; c.beginPath(); c.roundRect(6, 11, 78, 60, [2.5, 2.5, 13, 2.5]); c.stroke()
}
/** Grubby patches: at each [x, y, radius] spot, a cluster of darker blotches and specks. */
const grub = (c: CanvasRenderingContext2D, spots: number[][], seed: number) => {
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647
  for (const [x, y, rad] of spots) {
    for (let i = 0; i < 7; i++) { const px = x + (r() - .5) * rad * 1.6, py = y + (r() - .5) * rad * 1.6, pr = rad * (.25 + r() * .5), g = c.createRadialGradient(px, py, 0, px, py, pr); g.addColorStop(0, `rgba(72,60,42,${.04 + r() * .06})`); g.addColorStop(1, 'rgba(72,60,42,0)'); c.fillStyle = g; c.fillRect(px - pr, py - pr, pr * 2, pr * 2) }
    c.fillStyle = 'rgba(58,48,34,.3)'; for (let i = 0; i < rad * 2.5; i++) { c.beginPath(); c.arc(x + (r() - .5) * rad * 2.4, y + (r() - .5) * rad * 2.4, .05 + r() * r() * .3, 0, 7); c.fill() } // mostly pin-pricks, a few larger
  }
}
/** Yellow-brown patches where hands hold the shell: [x, y, radius, strength]. */
const held = (c: CanvasRenderingContext2D, spots: number[][]) => { for (const [x, y, r, a] of spots) { const g = c.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, `rgba(150,118,58,${a * .7})`); g.addColorStop(1, 'rgba(150,118,58,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2) } }
/** The back half's own face: grime between the ribs and round the door, dirt along the panel and slot edges. Layout as the front, seen from behind. */
const backDirt = (c: CanvasRenderingContext2D) => {
  c.fillStyle = 'rgba(52,48,42,.3)'; c.fillRect(0, 72.5, 90, 76) // the floor between the ribs sits in their shadow
  for (const [a, blur, lw] of [[.12, 2, 1], [.45, .4, .35]]) { // contact shadows: wide and faint, then tight, round the panel, the cartridge slot, the door and the screw wells
    c.shadowColor = c.strokeStyle = `rgba(66,56,40,${a})`; c.shadowBlur = blur * K; c.lineWidth = lw; c.strokeRect(13, 28.5, 64, 44.5); c.strokeRect(16.5, -2, 57, 30); c.strokeRect(15.1, 76.4, 59.8, 69.2)
    for (const x of [8, 82]) for (const y of [16, 66]) { c.beginPath(); c.arc(x, y, 2.9, 0, 7); c.stroke() }
  }
  c.shadowBlur = 0; c.shadowColor = 'transparent'
  held(c, [[5, 108, 28, .1], [85, 108, 28, .1], [45, 150, 30, .08]]); grub(c, [[20, 100, 16], [66, 112, 18], [45, 134, 16], [10, 86, 10], [80, 90, 10]], 9)
}
/* Side walls, laid out as the extrusions map them (see walls()): x = distance along the wall (model y + 74 on the left and right walls, model x + 74 on the top and bottom), y = z + 15. */
/** Dirt packed along the seam, which sits at z = .4 all the way round. */
const sideDirt = (c: CanvasRenderingContext2D) => { for (const [a, blur, lw] of [[.12, 1.6, .8], [.42, .35, .3]]) { c.shadowColor = c.strokeStyle = `rgba(66,56,40,${a})`; c.shadowBlur = blur * K; c.lineWidth = lw; c.beginPath(); c.moveTo(-5, 15.4); c.lineTo(153, 15.4); c.stroke() } c.shadowBlur = 0; c.shadowColor = 'transparent' }
/** Gloss of the sides: polished along the lower two thirds, where the fingers grip. */
const sideWear = (c: CanvasRenderingContext2D) => { const g = c.createLinearGradient(6, 0, 94, 0); g.addColorStop(0, 'rgba(40,40,40,0)'); g.addColorStop(.5, 'rgba(40,40,40,.55)'); g.addColorStop(1, 'rgba(40,40,40,0)'); c.fillStyle = g; c.fillRect(6, 0, 88, 32) }
/** Gloss of the back: polished where the fingers wrap round the lower sides and rest across the ribs. */
const backWear = (c: CanvasRenderingContext2D) => { for (const [x, y, r, a] of [[5, 108, 28, .55], [85, 108, 28, .55], [45, 112, 32, .3]]) { const g = c.createRadialGradient(x, y, r * .3, x, y, r); g.addColorStop(0, `rgba(40,40,40,${a})`); g.addColorStop(1, 'rgba(40,40,40,0)'); c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2) } }

/* In the painters below, (0,0) is the top-left of the face and y runs down, in mm. X = x + 45, Y = 74 - y. */
const frontArt = () => paint(BODY.w, BODY.h, c => {
  rr(c, 13.5, 1.25, 21, 3.2, 1.6); c.lineWidth = .3; c.strokeStyle = 'rgba(40,36,28,.34)'; c.stroke(); rr(c, 13.7, 1.5, 21, 3.2, 1.6); c.strokeStyle = 'rgba(255,255,255,.5)'; c.stroke(); emboss(c, '◂ OFF · ON ▸', 24, 3.6, 1.9, 1.4) // moulded tab by the power switch
  c.textAlign = 'left'; c.fillStyle = INK; c.font = 'italic 800 5px Inter, system-ui, sans-serif'; (c as unknown as { letterSpacing: string }).letterSpacing = '.15px'; c.fillText('GAME BOY', 23.6, 78.3); c.font = '700 1.3px Inter, system-ui, sans-serif'; c.fillText('TM', 50.9, 76); c.font = '800 3.3px Inter, system-ui, sans-serif'; c.fillText('Nintendo', 6.5, 78.2); (c as unknown as { letterSpacing: string }).letterSpacing = '0px'
  const slant = (text: string, x: number, y: number, size: number, sp = 0) => { c.save(); c.translate(x, y); c.rotate(-.44); c.font = `700 ${size}px Inter, system-ui, sans-serif`; c.textAlign = 'center'; c.fillStyle = INK; (c as unknown as { letterSpacing: string }).letterSpacing = `${sp}px`; c.fillText(text, 0, 0); c.restore() }
  slant('A', 85.3, 107.8, 3.4); slant('B', 70.6, 114.2, 3.4)
  for (const [x, y, t] of [[38.5, 124.5, 'SOUND'], [53, 124.5, 'EXIT']] as const) { slant(t, x + 2.6, y + 7.4, 2.2, .25) }
  rr(c, 36.5, 143.2, 17, 3.6, 1.6); c.lineWidth = .3; c.strokeStyle = 'rgba(40,36,28,.34)'; c.stroke(); rr(c, 36.7, 143.45, 17, 3.6, 1.6); c.strokeStyle = 'rgba(255,255,255,.5)'; c.stroke(); emboss(c, '◂ PHONES ▸', 45, 145.6, 1.8, 1.4)
})
const lensArt = () => paint(78, 60, c => {
  c.beginPath(); c.roundRect(0, 0, 78, 60, [2.5, 2.5, 13, 2.5]); c.clip() // keep the sheen inside the lens's big corner
  const line = (x0: number, x1: number) => { c.fillStyle = '#9c2a55'; c.fillRect(x0, 3.6, x1 - x0, .45); c.fillStyle = INK; c.fillRect(x0, 4.9, x1 - x0, .45) }
  line(3.5, 24.5); line(65, 74.5)
  c.fillStyle = '#fff'; c.textAlign = 'center'; c.font = '700 1.95px Inter, system-ui, sans-serif'; (c as unknown as { letterSpacing: string }).letterSpacing = '.2px'; c.fillText('DOT MATRIX WITH STEREO SOUND', 44.8, 5.15)
  c.font = '700 1.45px Inter, system-ui, sans-serif'; (c as unknown as { letterSpacing: string }).letterSpacing = '0px'; c.font = '700 .82px Inter, system-ui, sans-serif'; c.textAlign = 'center'; c.fillText('BATTERY', 2.5, 26.3) // the margin left of the screen frame is 5 mm wide: the word is about 3.6 mm
  const g = c.createLinearGradient(0, 0, 78, 60); g.addColorStop(0, 'rgba(255,255,255,.07)'); g.addColorStop(.4, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(20,20,60,.1)'); c.fillStyle = g; c.fillRect(0, 0, 78, 60)
  c.lineWidth = .06; let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647
  for (let i = 0; i < 14; i++) { const x = r() * 78, y = r() * 60, a = r() * 6.28, l = 3 + r() * 10; c.strokeStyle = 'rgba(255,255,255,.05)'; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke() }
}, 14)
/* The moulded panel on the back, under the cartridge: 64 x 44.5 mm. */
const labelArt = () => paint(64, 44.5, c => {
  c.fillStyle = '#eceae6'; c.fillRect(18, 4, 28, 4.2); c.strokeStyle = '#8f97c9'; c.lineWidth = .3; c.strokeRect(18, 4, 28, 4.2); c.fillStyle = '#5b63a8'; c.textAlign = 'center'; c.font = '600 2.7px Inter, system-ui, sans-serif'; c.fillText('AK-PT 2026 0001', 32, 7.1) // serial sticker
  rr(c, 9, 12, 46, 15, .6); c.strokeStyle = 'rgba(40,36,28,.42)'; c.lineWidth = .22; c.stroke(); c.strokeStyle = 'rgba(255,255,255,.5)'; rr(c, 9.2, 12.2, 46, 15, .6); c.stroke()
  emboss(c, 'GAME BOY', 32, 16.2, 2.4, 2.7); for (const [i, t] of ['MODEL AK-01 · A PORTFOLIO FOOTER GAME', 'DESIGNED AND BUILT BY ABHISHEK KASHID', 'MADE WITH CODE · NO BATTERIES NEEDED'].entries()) emboss(c, t, 32, 19.7 + i * 2.6, 1.62, 2.7)
  groove(c, 9, 31, 55, 31, .25); emboss(c, 'OPEN ▾', 32, 41.5, 1.8, 2.7)
})
/* The part of the cartridge that shows above the shell: 56 x 27.2 mm, y from the cartridge's top edge. */
const cartArt = () => paint(56, 27.2, c => {
  for (const x of [3.5, 5.5, 48.5, 50.5]) { c.fillStyle = 'rgba(0,0,0,.22)'; c.fillRect(x, 1.2, .9, 5); c.fillStyle = 'rgba(255,255,255,.16)'; c.fillRect(x + .9, 1.2, .35, 5) }
  rr(c, 13, 1.6, 30, 4.4, 2.2); c.fillStyle = 'rgba(0,0,0,.16)'; c.fill(); c.strokeStyle = 'rgba(255,255,255,.2)'; c.lineWidth = .25; c.stroke(); c.fillStyle = 'rgba(255,255,255,.5)'; c.textAlign = 'center'; c.font = '700 2.4px Inter, system-ui, sans-serif'; c.fillText('POCKET TOWN', 28, 4.7)
  rr(c, 5.5, 8, 45, 30, 1.4); c.fillStyle = 'rgba(0,0,0,.25)'; c.fill(); rr(c, 6, 8.5, 44, 30, 1.2); c.fillStyle = '#f3ead8'; c.fill(); c.fillStyle = '#3a2590'; c.fillRect(6, 9.6, 44, 5.4); c.fillStyle = '#fff'; c.font = '700 2.9px Inter, system-ui, sans-serif'; c.fillText('POCKET TOWN', 28, 13.5)
  c.fillStyle = '#a3dd72'; c.fillRect(9, 16.5, 38, 11); c.fillStyle = '#fbd49c'; c.fillRect(9, 21, 38, 2.6); c.fillRect(26.5, 16.5, 3.2, 11); c.fillStyle = '#6d4fe0'; c.fillRect(27.2, 19, 1.8, 2.3); c.fillStyle = '#f0635a'; c.fillRect(13, 17.6, 6, 2.6); c.fillStyle = '#4f90d6'; c.fillRect(37, 24.2, 7, 2.6)
})
const grain = () => { // moulded plastic texture (spark-eroded mould): a fine speckle over a slightly larger mottle, used as a bump map
  const N = 512, cv = document.createElement('canvas'); cv.width = cv.height = N; const c = cv.getContext('2d')!
  const noise = (n: number) => { const t = document.createElement('canvas'); t.width = t.height = n; const tc = t.getContext('2d')!, im = tc.createImageData(n, n); for (let i = 0; i < im.data.length; i += 4) { im.data[i] = im.data[i + 1] = im.data[i + 2] = Math.random() * 255; im.data[i + 3] = 255 } tc.putImageData(im, 0, 0); return t }
  c.fillStyle = '#808080'; c.fillRect(0, 0, N, N); c.globalAlpha = .55; c.drawImage(noise(N), 0, 0); c.globalAlpha = .4; c.drawImage(noise(N / 4), 0, 0, N, N); c.globalAlpha = .2; c.drawImage(noise(N / 8), 0, 0, N, N)
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(.025, .025); t.anisotropy = 8; return t // 40 mm tile: one texel is about 0.08 mm
}
/** Normal map of the front face (90 x 148 mm, same layout as frontArt): plastic grain and the grooves under the top edge. The wells and slots are real geometry. */
const frontRelief = () => {
  const R = 6, W = BODY.w * R, H = BODY.h * R, h = new Float32Array(W * H)
  /** Sink a capsule (centre, angle, half length of its core, radius) by d mm. w = width of its wall; 0 makes a bowl. */
  const sink = (cx: number, cy: number, a: number, hl: number, r: number, d: number, w = 0) => {
    const c = Math.cos(a), s = Math.sin(a), e = hl + r
    for (let y = Math.max(0, Math.floor((cy - e) * R)); y < Math.min(H, (cy + e) * R); y++) for (let x = Math.max(0, Math.floor((cx - e) * R)); x < Math.min(W, (cx + e) * R); x++) {
      const dx = x / R - cx, dy = y / R - cy, u = Math.max(-hl, Math.min(hl, dx * c + dy * s)), t = Math.min(1, (r - Math.hypot(dx - u * c, dy - u * s)) / (w || r))
      if (t > 0) h[y * W + x] -= d * (w ? t * t * (3 - 2 * t) : 1 - (1 - t) ** 2)
    }
  }
  sink(45, 5, 0, 45, .3, .3, .3); sink(12, 2.5, Math.PI / 2, 2.5, .3, .3, .3); sink(78, 2.5, Math.PI / 2, 2.5, .3, .3, .3)                                         // grooves under the top edge
  { const S = 3, gw = Math.ceil(W / S) + 2, gh = Math.ceil(H / S) + 2, n = Float32Array.from({ length: gw * gh }, Math.random) // plastic grain: fine speckle over a 0.5 mm mottle, which still shows when the speckle is smaller than a screen pixel
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const fx = x / S, fy = y / S, ix = fx | 0, iy = fy | 0, tx = fx - ix, ty = fy - iy, i = iy * gw + ix; h[y * W + x] += Math.random() * .008 + ((n[i] * (1 - tx) + n[i + 1] * tx) * (1 - ty) + (n[i + gw] * (1 - tx) + n[i + gw + 1] * tx) * ty) * .02 } }
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const c = cv.getContext('2d')!, im = c.createImageData(W, H)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4, nx = (h[y * W + Math.max(0, x - 1)] - h[y * W + Math.min(W - 1, x + 1)]) * R / 2, ny = (h[Math.min(H - 1, y + 1) * W + x] - h[Math.max(0, y - 1) * W + x]) * R / 2, l = Math.hypot(nx, ny, 1)
    im.data[i] = (nx / l + 1) * 127.5; im.data[i + 1] = (ny / l + 1) * 127.5; im.data[i + 2] = (1 / l + 1) * 127.5; im.data[i + 3] = 255
  }
  c.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(cv); t.repeat.set(1 / BODY.w, 1 / BODY.h); t.offset.set(.5, .5); t.anisotropy = 8; return t // an extrusion's face UVs are its x and y in mm
}
/** A rounded rectangle outline with its own radius per corner (tl, tr, br, bl), centred on (0, 0). */
const outline = (w: number, h: number, tl: number, tr: number, br: number, bl: number, nw = 0, nd = 0) => { // nw / nd: half width and depth of a notch cut into the top edge
  const s = new THREE.Shape(), x = w / 2, y = h / 2
  s.moveTo(-x + tl, y); if (nw) { s.lineTo(-nw, y); s.lineTo(-nw, y - nd); s.lineTo(nw, y - nd); s.lineTo(nw, y) } s.lineTo(x - tr, y); s.absarc(x - tr, y - tr, tr, Math.PI / 2, 0, true); s.lineTo(x, -y + br); s.absarc(x - br, -y + br, br, 0, -Math.PI / 2, true)
  s.lineTo(-x + bl, -y); s.absarc(-x + bl, -y + bl, bl, -Math.PI / 2, -Math.PI, true); s.lineTo(-x, y - tl); s.absarc(-x + tl, y - tl, tl, Math.PI, Math.PI / 2, true); return s
}

export function createHandheld(canvas: HTMLCanvasElement, hooks: Hooks) {
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .92
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(40, 1, 50, 6000)
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .4
  // key: a warm spot from the upper left whose cone is all penumbra, so the light falls off softly down the body (its angle follows the console's size in layout).
  // Two cool rims from behind pick out the edges; ambient is kept low so the key and the relief do the modelling.
  const key = new THREE.SpotLight('#fff8f0', 2.25, 0, .33, 1, 0); key.position.set(-700, 1000, 1700); scene.add(key)
  const rim = new THREE.DirectionalLight('#eef2ff', 1.55); rim.position.set(700, 900, -1700); scene.add(rim) // mirrors the key behind the console: a rim from the front, the back's own key when it is turned round
  const rim2 = new THREE.DirectionalLight('#dfe6ff', .7); rim2.position.set(-900, -150, -800); scene.add(rim2); scene.add(new THREE.AmbientLight('#ffffff', .22))

  const g = new THREE.Group(); g.rotation.order = 'XYZ'; scene.add(g); key.target.position.set(0, 28, 0); g.add(key.target) // aimed at the lens
  const bump = grain()
  const plastic = (color: string, rough = .6) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: 0, bumpMap: bump, bumpScale: .9 })
  const SHELL = '#cfd0cd', age = aged(64, 64, 23, true), shell = new THREE.MeshStandardMaterial({ color: SHELL, bumpMap: bump, bumpScale: .9, ...age }), doorMat = new THREE.MeshStandardMaterial({ color: '#d6d6d2', bumpMap: bump, bumpScale: .9, ...age }), dark = plastic('#26272c', .55), rubber = new THREE.MeshPhysicalMaterial({ color: '#6f6e76', roughness: .85, bumpMap: bump, bumpScale: .9, sheen: .6, sheenRoughness: .5, sheenColor: new THREE.Color('#c9c8d2') }) // sheen: the dusty bloom rubber shows at a glancing angle
  // A and B are glossy with a thumb-worn crown: the map runs from the dome's rim (bottom of the canvas) to its top, duller, paler and finely scuffed towards the top
  const crown = (tones: string[], noise: number) => paint(8, 32, c => { const g = c.createLinearGradient(0, 32, 0, 0); g.addColorStop(0, tones[0]); g.addColorStop(.5, tones[0]); g.addColorStop(1, tones[1]); c.fillStyle = g; c.fillRect(0, 0, 8, 32); speckle(c, noise) }, 4)
  const domeRough = crown(['#4c4c4c', '#8a8a8a'], 22); domeRough.colorSpace = THREE.NoColorSpace
  const magenta = new THREE.MeshPhysicalMaterial({ color: '#9a1c52', map: crown(['#ffffff', '#f6dfe6'], 4), roughness: 1, roughnessMap: domeRough, clearcoat: .35, clearcoatRoughness: .25 })
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, act?: Act) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); if (act) m.userData.act = act; g.add(m); return m }
  const decal = (tex: THREE.Texture, w: number, h: number, x: number, y: number, z: number, turn = 0, lit = true) => { const m = add(new THREE.PlaneGeometry(w, h), lit ? new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: .6, depthWrite: false }) : new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }), x, y, z); m.rotation.y = turn; m.renderOrder = 2; return m } // lit = false: print that stays crisp at any angle

  /** Give a geometry UVs in mm (its x and y), so the shell's aged maps run across separate parts at one scale. */
  const flat = <T extends THREE.BufferGeometry>(geo: T) => { const p = geo.attributes.position, uv = geo.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i), p.getY(i)); return geo }
  // body: a front and a back shell half that meet in a seam round the sides. Outlines are inset by the bevel, so the solid is exactly 90 x 148 x 32.
  const BV = 1.6, F = BODY.d / 2, SEAM = 1 // F = z of the front face; the seam sits just in front of the middle, as on the reference
  // side walls: their own wear layout (seam dirt, finger polish) and a finer grain than the faces, which read coarse at a glancing angle
  const fine = bump.clone(); fine.repeat.set(.05, .05); const wall = new THREE.MeshStandardMaterial({ color: SHELL, bumpMap: fine, bumpScale: .6, ...aged(BODY.h, BODY.d, 57, false, sideDirt, sideWear) })
  /** An extrusion maps its walls as (distance along, 1 - its own z); shift that by where the part sits, so every wall reads the side maps at v = 1 - model z. */
  const walls = <T extends THREE.BufferGeometry>(geo: T, z: number) => { const uv = geo.attributes.uv; for (const gr of geo.groups) if (gr.materialIndex === 1) for (let i = gr.start; i < gr.start + gr.count; i++) uv.setY(i, uv.getY(i) - z); return geo }
  const half = (shape: THREE.Shape, z0: number, z1: number, face?: THREE.Material) => { const geo = new THREE.ExtrudeGeometry(shape, { depth: z1 - z0 - BV * 2, bevelEnabled: true, bevelSize: BV, bevelThickness: BV, bevelSegments: 5, curveSegments: 24 }); geo.translate(0, 0, z0 + BV); return add(walls(geo, z0 + BV), (face ? [face, wall] : wall) as THREE.Material) } // an extrusion's material 0 is its two faces, 1 its walls
  // front half: the wells and speaker slots are holes wound against the outline, which leaves each a sharp rim and no walls of its own. The D-pad dish,
  // A/B well and pill wells get a cup set into them; each speaker slot opens onto a dark plate just inside the shell
  const face = new THREE.MeshStandardMaterial({ color: SHELL, normalMap: frontRelief(), ...aged(BODY.w, BODY.h, 7, false, faceDirt, faceWear) }), frontShape = outline(BODY.w - BV * 2, BODY.h - BV * 2, 2.5, 2.5, 19, 2.5)
  frontShape.holes.push(...[DISH, AB, ...PILLS, ...SLOTS].map(p => capsule(p, true)))
  half(frontShape, SEAM - .35, F, face)
  const cup = face.clone(), cupWall = shell.clone(); cup.side = cupWall.side = THREE.BackSide // a well is a little box seen from inside: its far face is the floor
  for (const [w, d] of [[DISH, 1.1], [AB, .4], [PILLS[0], .7], [PILLS[1], .7]] as const) { const geo = new THREE.ExtrudeGeometry(new THREE.Shape(capsule(w).getPoints(16)), { depth: d, bevelEnabled: false }); geo.translate(0, 0, F - d); add(geo, [cup, cupWall] as unknown as THREE.Material) }
  add(mergeGeometries(SLOTS.map(([x, y, a, hl, r]) => { const geo = new THREE.ShapeGeometry(new THREE.Shape(capsule([x, y, a, hl + .3, r + .9]).getPoints(8))); geo.translate(0, 0, F - .25); return geo })), new THREE.MeshStandardMaterial({ color: '#141316', roughness: .9 })) // dark just under each slot, wider than it, so no steep view sees past

  // seam: the front half ends in a square lip and the back half is .5 mm smaller all round, so the halves meet in a real step
  { const lip = new THREE.ExtrudeGeometry(outline(BODY.w, BODY.h, 2.5 + BV, 2.5 + BV, 19 + BV, 2.5 + BV), { depth: 1.9, bevelEnabled: false, curveSegments: 24 }); lip.translate(0, 0, SEAM - .6); add(walls(lip, SEAM - .6), [shell, wall] as unknown as THREE.Material) }
  { const dirt = new THREE.ExtrudeGeometry(outline(BODY.w - .7, BODY.h - .7, 3.75, 3.75, 20.25, 3.75), { depth: .5, bevelEnabled: false, curveSegments: 24 }); dirt.translate(0, 0, SEAM - 1.1); add(dirt, new THREE.MeshStandardMaterial({ color: '#6a6254', roughness: .95 })) } // a dark band in the corner of the step: dirt packed into the seam
  // back half: a notch in the top edge is the cartridge slot, four holes are the screw wells (wound like the front's wells, for a sharp rim); its face sits .5 mm in, and the ribs, panel and door stand on it
  const backShape = outline(BODY.w - BV * 2 - 1, BODY.h - BV * 2 - 1, 2.5, 2.5, 18.5, 2.5, 28.5 + BV, 28)
  for (const x of [-37, 37]) for (const y of [58, 8]) { // each well: a clean-cut hole, a shadowed cup 3.2 mm deep set into it, and a screw head at the bottom
    const p = new THREE.Path(); p.absarc(x, y, 2.7, 0, Math.PI * 2, true); backShape.holes.push(p)
    const well = new THREE.ExtrudeGeometry(new THREE.Shape().absarc(0, 0, 2.7, 0, Math.PI * 2, false), { depth: 3.2, bevelEnabled: false, curveSegments: 20 }); well.translate(x, y, -F + .5); add(well, new THREE.MeshStandardMaterial({ color: '#7d7b74', roughness: .85, side: THREE.BackSide }))
    add(new THREE.CylinderGeometry(2, 2, .6, 20), new THREE.MeshStandardMaterial({ color: '#6b675f', metalness: .8, roughness: .4 }), x, y, -F + 3.4).rotation.x = Math.PI / 2
  }
  const backAge = aged(BODY.w, BODY.h, 41, false, backDirt, backWear), ribMat = shell.clone(); ribMat.roughnessMap = doorMat.roughnessMap = backAge.roughnessMap // ribs and door keep their own colour but share the back's gloss, so the polish runs across them
  half(backShape, -F + .5, SEAM + .35, new THREE.MeshStandardMaterial({ color: SHELL, bumpMap: bump, bumpScale: .9, ...backAge }))
  decal(frontArt(), BODY.w, BODY.h, 0, 0, F + .03)
  // lens: a glossy periwinkle plate with a dark LCD frame; the game's DOM screen floats just above it
  const lens = new THREE.ExtrudeGeometry(outline(78 - .8, 60 - .8, 2.5, 2.5, 13, 2.5), { depth: .3, bevelEnabled: true, bevelSize: .4, bevelThickness: .3, bevelSegments: 3, curveSegments: 20 })
  add(lens, new THREE.MeshStandardMaterial({ color: '#747aa6', roughness: .28, metalness: .05 }), 0, 33, F)
  decal(lensArt(), 78, 60, 0, 33, F + .95, 0, false)
  // the clear plate over the print: an additive layer showing a window's reflection, two soft slanted bars that slide across as the console turns and fade out
  // front-on, so the caption stays crisp (see rot); its fine scratches light up only where a bar rakes across them
  const glare = paint(78, 60, c => { c.translate(39, 30); c.rotate(-.35); for (const [x, w] of [[-9, 13], [8, 6]]) { const g = c.createLinearGradient(x - w / 2 - 4, 0, x + w / 2 + 4, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.3, 'rgba(255,255,255,.9)'); g.addColorStop(.7, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(x - w / 2 - 4, -60, w + 8, 120) } })
  const scratch = paint(78, 60, c => { c.fillStyle = '#808080'; c.fillRect(0, 0, 78, 60); c.lineWidth = .1; let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647
    for (let i = 0; i < 150; i++) { const x = r() * 78, y = r() * 60, a = r() * 6.28, l = 1 + r() * r() * 12, bend = (r() - .5) * l * .25; c.strokeStyle = `rgba(255,255,255,${.35 + r() * .65})`; c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * l / 2 - Math.sin(a) * bend, y + Math.sin(a) * l / 2 + Math.cos(a) * bend, x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke() } }, 10)
  scratch.colorSpace = THREE.NoColorSpace; for (const t of [glare, scratch]) { t.repeat.set(1 / 78, 1 / 60); t.offset.set(.5, .5) }
  const glareMat = new THREE.MeshBasicMaterial({ map: glare, alphaMap: scratch, opacity: .04, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })
  add(new THREE.ShapeGeometry(outline(78 - .8, 60 - .8, 2.5, 2.5, 13, 2.5), 16), glareMat, 0, 33, F + .99).renderOrder = 3
  add(new THREE.ShapeGeometry(outline(LCD.w + 4, LCD.h + 4, 1, 1, 8, 1), 16), new THREE.MeshStandardMaterial({ color: '#30323f', roughness: .5 }), 0, LCD.top - LCD.h / 2, F + .93) // big bottom-right corner, concentric with the lens's
  add(new THREE.ShapeGeometry(outline(LCD.w, LCD.h, .5, .5, 6, .5), 16), new THREE.MeshBasicMaterial({ color: '#1b1918' }), 0, LCD.top - LCD.h / 2, F + .96)
  { // power light: a lit dome in a dark bezel, with a soft glow on the lens around it; centred in the 5 mm margin left of the screen
    const x = -36.5, y = 39.4
    const glow = paint(8, 8, c => { const g = c.createRadialGradient(4, 4, .5, 4, 4, 4); g.addColorStop(0, 'rgba(255,60,60,.55)'); g.addColorStop(.35, 'rgba(255,30,40,.16)'); g.addColorStop(1, 'rgba(255,30,40,0)'); c.fillStyle = g; c.fillRect(0, 0, 8, 8) }, 16)
    const halo = decal(glow, 5, 5, x, y, F + .97, 0, false); (halo.material as THREE.MeshBasicMaterial).blending = THREE.AdditiveBlending
    add(new THREE.TorusGeometry(.92, .2, 10, 28), new THREE.MeshStandardMaterial({ color: '#23242c', roughness: .35 }), x, y, F + .98)
    const face = paint(2, 2, c => { const g = c.createRadialGradient(.8, .75, .05, 1, 1, 1); g.addColorStop(0, '#fff1e6'); g.addColorStop(.16, '#ff7a6a'); g.addColorStop(.5, '#f3132b'); g.addColorStop(1, '#8a0616'); c.fillStyle = g; c.fillRect(0, 0, 2, 2) }, 32)
    add(new THREE.SphereGeometry(.82, 24, 16), new THREE.MeshPhysicalMaterial({ map: face, emissive: '#ff1626', emissiveMap: face, emissiveIntensity: 1.25, roughness: .12, clearcoat: 1, clearcoatRoughness: .08 }), x, y, F + .95).scale.z = .55 // a hot core, darker rim and a glossy skin that catches the key light
  }
  // D-pad: two bars and a centre dish; each arm is its own press target
  const arm = (w: number, h: number, x: number, y: number, act: Act) => add(new RoundedBoxGeometry(w, h, 4.6, 3, .7), dark, -24 + x, -30 + y, F + 1.2, act) // stands on the dish floor
  const marks: THREE.Mesh[] = [] // ridges and arrows on the D-pad: a press on one counts as a press on its arm
  const pads = [arm(7.4, 7.6, 0, 7.4, 'u'), arm(7.4, 7.6, 0, -7.4, 'd'), arm(7.6, 7.4, -7.4, 0, 'l'), arm(7.6, 7.4, 7.4, 0, 'r')]
  add(new RoundedBoxGeometry(7.4, 7.4, 4, 3, .5), dark, -24, -30, F + .9); { const bowl = add(new THREE.LatheGeometry([[0, -.6], [1.3, -.5], [2.5, -.22], [3.4, 0]].map(([r, y]) => new THREE.Vector2(r, y)), 28), new THREE.MeshStandardMaterial({ color: '#232429', roughness: .5, side: THREE.DoubleSide }), -24, -30, F + 3.5); bowl.rotation.x = Math.PI / 2 } // the hub sits lower than the arms and carries a shallow bowl up to their height
  for (const p of pads) { // each arm: three grip ridges toward the hub and a moulded arrow at its tip; a press on either counts as a press on the arm
    const [dx, dy] = ({ u: [0, 1], d: [0, -1], l: [-1, 0], r: [1, 0] } as Record<string, number[]>)[p.userData.act], on = (m: THREE.Mesh) => { m.userData.on = p; marks.push(m) }
    for (let i = 0; i < 3; i++) on(add(new THREE.BoxGeometry(dx ? .5 : 3.6, dx ? 3.6 : .5, .3), plastic('#17181b', .5), p.position.x + dx * (i - 2.1), p.position.y + dy * (i - 2.1), F + 3.55))
    const tri = new THREE.Shape(); tri.moveTo(-1.2, -.7); tri.lineTo(1.2, -.7); tri.lineTo(0, .9); tri.closePath()
    const arrow = add(new THREE.ExtrudeGeometry(tri, { depth: .25, bevelEnabled: false }), plastic('#3d3e45', .4), p.position.x + dx * 2.2, p.position.y + dy * 2.2, F + 3.45); arrow.rotation.z = Math.atan2(-dx, dy); on(arrow)
  }
  // A and B: magenta domes
  const dome = (x: number, y: number, act: Act) => { const m = add(new THREE.SphereGeometry(5.7, 40, 24, 0, Math.PI * 2, 0, Math.PI / 2), magenta, x, y, F - .4, act); m.rotation.x = Math.PI / 2; m.scale.y = .55; return m }
  const btnA = dome(33.4, -24.3, 'a'), btnB = dome(19.6, -30.7, 'b')
  // Sound and Exit: slanted rubber pills
  const pill = (x: number, y: number, act: Act) => { const m = add(new THREE.CapsuleGeometry(1.9, 7.6, 8, 20), rubber, x, y, F + .1, act); m.rotation.z = -Math.PI / 2 + .44; m.scale.z = .55; return m }
  const pillS = pill(-6.5, -50.5, 'sound'), pillE = pill(8, -50.5, 'exit')
  // back: the cartridge drops into the slot (its top edge shows from above), with the moulded panel under it
  add(flat(new RoundedBoxGeometry(57.4, 30, 7, 3, 1.5)), shell, 0, 58.5, -2); // slot floor; its rounded top edge carries the seam step across the slot
  { // cartridge: one top corner is notched, and a moulded lip runs along the top of its face. Its purple is kept dark: a bright one washes out to lavender
    const cs = new THREE.Shape(), cm = plastic('#3f2a96', .5); cs.moveTo(-27.6, -17.6); cs.lineTo(27.6, -17.6); cs.lineTo(27.6, 17.6); cs.lineTo(-24.7, 17.6); cs.lineTo(-24.7, 14); cs.lineTo(-27.6, 14); cs.closePath()
    const cg = new THREE.ExtrudeGeometry(cs, { depth: 6.7, bevelEnabled: true, bevelSize: .4, bevelThickness: .4, bevelSegments: 2 }); cg.translate(0, 55.2, -12.6); add(cg, cm); add(new RoundedBoxGeometry(47, 1.5, 1, 2, .4), cm, 1.5, 72.1, -13.1)
    const hi = plastic('#6b58cf', .45); for (const sx of [-1, 1]) for (let i = 0; i < 6; i++) add(new RoundedBoxGeometry(.7, .5, 5.2, 1, .2), hi, 1.5 + sx * (7 + i * 1.9), 73.3, -9.25) // top edge, seen from above: grip ridges either side of an arrow
    { const tri = new THREE.Shape(); tri.moveTo(-3.2, -2); tri.lineTo(3.2, -2); tri.lineTo(0, 2.4); tri.closePath(); add(new THREE.ExtrudeGeometry(tri, { depth: .6, bevelEnabled: false }), hi, 1.5, 73.2, -9.25).rotation.x = -Math.PI / 2 }
  }
  decal(cartArt(), 56, 27.2, 0, 59.6, -13.03, Math.PI)
  add(flat(new RoundedBoxGeometry(64, 44.5, 1.2, 2, .5)), shell, 0, 23.25, -F + .6); decal(labelArt(), 64, 44.5, 0, 23.25, -F - .03, Math.PI)
  // ribs across the lower back; the middle rows reach the corners and carry on down the sides as flat, nearly flush grips (the right side's run further down), and the battery door is its own piece with a gap round it
  const ribs: THREE.BufferGeometry[] = [], door: THREE.BufferGeometry[] = [], grips: THREE.BufferGeometry[] = []
  const bar = (list: THREE.BufferGeometry[], x0: number, x1: number, yc: number, h = 2.5) => { const geo = new RoundedBoxGeometry(x1 - x0, h, 1, 2, .5); geo.translate((x0 + x1) / 2, yc, -F + .5); list.push(geo) }
  for (let i = 0; i < 22; i++) {
    const top = 73.4 + i * 3.3, yc = 74 - top - 1.25, wrapL = i > 0 && i <= 15, wrapR = i > 0 && i <= 16, xr = wrapR ? 44.75 : yc < -53.4 ? 24 + Math.sqrt(Math.max(0, 342 - (-53.4 - yc) ** 2)) : 42.6, xl = wrapL ? -44.75 : -42.6
    if (i === 0) bar(ribs, xl, xr, yc); else { bar(ribs, xl, -30.7, yc); bar(ribs, 30.7, xr, yc); if (top < 112) bar(door, -29.9, 29.9, yc) }
    for (const sx of [-1, 1]) if (sx < 0 ? wrapL : wrapR) { const geo = new RoundedBoxGeometry(1.2, 2.5, SEAM + 15.1, 2, .35); geo.translate(sx * 44.15, yc, (SEAM - 15.3) / 2); grips.push(geo) } // a flat grip ridge only .25 mm proud of the back half's side, so it stays inside the front half's outline
  }
  bar(door, -29.9, 29.9, 74 - 129.25, 32.7) // the plain lower part of the door
  { const plate = new RoundedBoxGeometry(59.8, 69.2, .75, 2, .3); plate.translate(0, 74 - 111, -F + .625); door.push(plate) } // the door's own floor stands half proud of the shell's, so a groove outlines the whole door
  add(flat(mergeGeometries(ribs)), ribMat); add(flat(mergeGeometries(door)), doorMat); { const gm = shell.clone(); gm.color.set('#c4c2b9'); gm.roughnessMap = null; gm.roughness = .45; add(flat(mergeGeometries(grips)), gm) } // grips are grubbier than the shell
  add(flat(new RoundedBoxGeometry(13, 6.5, 1.4, 2, .5)), doorMat, 0, -1.75, -F + .55); add(new THREE.BoxGeometry(7, 1.5, .3), plastic('#3a3830', .7), 0, -3.4, -F - .08) // door latch
  // sides: a knurled wheel in a dark recess each side, link port on the right, power jack on the left; all sit on the back half, just behind the seam
  const knurl = (() => { const cv = document.createElement('canvas'); cv.width = 8; cv.height = 2; const c = cv.getContext('2d')!; c.fillStyle = '#fff'; c.fillRect(0, 0, 8, 2); c.fillStyle = '#000'; c.fillRect(4, 0, 4, 2); const t = new THREE.CanvasTexture(cv); t.wrapS = THREE.RepeatWrapping; t.repeat.set(46, 1); return t })()
  const black = plastic('#1c1c20', .5), metal = new THREE.MeshStandardMaterial({ color: '#8a8780', metalness: .85, roughness: .35 }), wheelMat = new THREE.MeshStandardMaterial({ color: '#2b2c31', roughness: .55, bumpMap: knurl, bumpScale: 2.5 })
  const ZS = SEAM - 4, tube = (r: number, len: number, mat: THREE.Material, x: number, y: number, z: number, axis: 'x' | 'y' | 'z') => { const m = add(new THREE.CylinderGeometry(r, r, len, 32), mat, x, y, z); if (axis === 'x') m.rotation.z = Math.PI / 2; if (axis === 'z') m.rotation.x = Math.PI / 2; return m }
  const grime = new THREE.MeshStandardMaterial({ color: '#6a6254', roughness: .95 }); add(new THREE.BoxGeometry(.5, 13.7, 8.7), grime, 44.27, 52, ZS) // dirt packed round each pocket: a dark plate .35 mm larger, just under it
  const pocket = plastic('#8b8982', .8); for (const sx of [-1, 1]) { add(new THREE.BoxGeometry(.5, 13.2, 5.1), grime, sx * 44.27, 32, ZS); add(new THREE.BoxGeometry(.5, 12.5, 4.4), pocket, sx * 44.3, 32, ZS); tube(5.6, 2.6, wheelMat, sx * 40.1, 32, ZS, 'z') }
  { // link port: a shadowed pocket in the shell, a dark opening with two cut corners, then the tongue and two contact rows
    add(new RoundedBoxGeometry(.5, 13, 8, 2, .2), pocket, 44.3, 52, ZS)
    const o = new THREE.Shape(); o.moveTo(-2.7, -4.8); o.lineTo(2.7, -4.8); o.lineTo(2.7, 3.4); o.lineTo(1.5, 4.8); o.lineTo(-1.5, 4.8); o.lineTo(-2.7, 3.4); o.closePath()
    add(new THREE.ExtrudeGeometry(o, { depth: .12, bevelEnabled: false }), black, 44.5, 52, ZS).rotation.y = Math.PI / 2
    add(new THREE.BoxGeometry(.2, 7, 1.5), plastic('#4b4b52', .4), 44.66, 51.6, ZS); for (const dz of [-1.7, 1.7]) add(new THREE.BoxGeometry(.2, 7, .35), new THREE.MeshStandardMaterial({ color: '#b9973f', metalness: .9, roughness: .3 }), 44.68, 51.6, ZS + dz)
  }
  tube(2.9, .6, black, -44.26, 53, ZS, 'x'); tube(1.9, .7, plastic('#0c0c0e', .3), -44.26, 53, ZS, 'x'); tube(.6, 1, metal, -44.2, 53, ZS, 'x')                                 // power jack
  // moulded words on the sides, reading upward, each on the front half beside its part
  const sideText = (text: string, sx: number, y: number) => decal(paint(4, 14, c => { c.translate(2.7, 7); c.rotate(-Math.PI / 2); emboss(c, text, 0, 0, 2, 2.6) }), 4, 14, sx * 45.04, y, SEAM + 6.5, sx * Math.PI / 2)
  sideText('VOLUME', 1, 32); sideText('LINK', 1, 52); sideText('CONTRAST', -1, 32); sideText('POWER IN', -1, 53)
  // top: the power switch slides in a slot on the front half; two hairline grooves carry the front face's notches over the edge
  add(new THREE.BoxGeometry(15, .5, 4.6), black, -27, 73.8, 9); add(new RoundedBoxGeometry(7, 1.5, 4, 2, .5), plastic('#a9a69d', .55), -23.6, 74.3, 9); for (let i = -2; i <= 2; i++) add(new THREE.BoxGeometry(.45, .5, 3.4), plastic('#8f8c84', .55), -23.6 + i * 1.3, 75.1, 9)
  for (const x of [-33, 33]) add(new THREE.BoxGeometry(.35, .2, 10), plastic('#8d8a82', .8), x, 73.93, 9.4)
  // bottom: headphone jack with a collar and a metal sleeve
  tube(3.2, .5, shell, 0, -73.9, 9, 'y'); tube(2.4, .6, black, 0, -73.9, 9, 'y'); tube(1.5, .7, metal, 0, -73.9, 9, 'y'); tube(1, .8, plastic('#0c0c0e', .3), 0, -73.9, 9, 'y')

  const raf = { id: 0 }
  const render = () => { if (!raf.id) raf.id = requestAnimationFrame(() => { raf.id = 0; renderer.render(scene, camera) }) }
  let S = 1
  /** Place the console: w / h = the layer's size in CSS px, cw = the body's width in px, top = the body's top edge in px. */
  const layout = (w: number, h: number, cw: number, top: number) => {
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = 2 * Math.atan(h / 2 / PERSPECTIVE) * 180 / Math.PI; camera.position.set(0, 0, PERSPECTIVE); camera.updateProjectionMatrix()
    S = cw / BODY.w; g.scale.setScalar(S); key.angle = Math.atan(BODY.h * S * 1.05 / 2100); g.position.set(0, h / 2 - (top + BODY.h * S / 2), -BODY.d / 2 * S); render() // pushed back by half its depth: the front face sits on the page plane, so it is drawn at true size
  }
  /** Angles in CSS terms (the DOM screen uses rotateX(rx) rotateY(ry)); CSS has y pointing down, so the X turn flips here. */
  const rot = (rx: number, ry: number) => { const a = rx * Math.PI / 180, b = ry * Math.PI / 180; g.rotation.set(-a, b, 0); glare.offset.set(.5 - Math.sin(b) * .55, .5 + Math.sin(a) * .4); glareMat.opacity = .04 + .75 * Math.min(1, (1 - Math.cos(a) * Math.cos(b)) * 3.5); render() } // the reflection slides with the turn and grows towards a glancing angle

  // pointer: a press on a button works it, a press anywhere else on the console drags it round
  const ray = new THREE.Raycaster(), targets = [...pads, btnA, btnB, pillS, pillE]
  // Pointer tests run against the buttons plus one plain block in the body's outline, not the detailed shell: a ray test on the shell took about 20 ms.
  const block = new THREE.ExtrudeGeometry(outline(BODY.w, BODY.h, 2.5 + BV, 2.5 + BV, 19 + BV, 2.5 + BV), { depth: BODY.d, bevelEnabled: false, curveSegments: 8 }); block.translate(0, 0, -F)
  const proxy = add(block, new THREE.MeshBasicMaterial({ visible: false })), quick = [proxy, ...targets, ...marks]
  const DIR: Record<string, number[]> = { u: [0, -1], d: [0, 1], l: [-1, 0], r: [1, 0] }
  let held: THREE.Mesh | null = null, drag: { x: number; y: number } | null = null
  const hit = (e: PointerEvent, list: THREE.Object3D[]) => { const r = canvas.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), camera); g.updateMatrixWorld(); return ray.intersectObjects(list, false)[0]?.object as THREE.Mesh | undefined } // matrices are refreshed here because a turn only reaches them on the next drawn frame
  const release = () => { if (held) { held.position.z += held.userData.sink; if (DIR[held.userData.act]) hooks.dir(0, 0); held = null; render() } drag = null; canvas.style.cursor = '' }
  const down = (e: PointerEvent) => {
    const all = hit(e, quick); if (!all) return
    try { canvas.setPointerCapture(e.pointerId) } catch { /* a scripted press has no live pointer to capture */ } const m = hit(e, targets), act = m && (all === m || all.userData.on === m) ? m.userData.act as Act : null
    if (!m || !act) { drag = { x: e.clientX, y: e.clientY }; canvas.style.cursor = 'grabbing'; return }
    held = m; m.userData.sink = DIR[act] ? .7 : 1.2; m.position.z -= m.userData.sink; render()
    if (DIR[act]) hooks.dir(DIR[act][0], DIR[act][1]); else hooks[act as 'a' | 'b' | 'sound' | 'exit']()
  }
  const move = (e: PointerEvent) => { if (drag) { hooks.drag(e.clientX - drag.x, e.clientY - drag.y); drag = { x: e.clientX, y: e.clientY } } else if (!held) { const top = hit(e, quick); canvas.style.cursor = !top ? '' : top === proxy ? 'grab' : 'pointer' } }
  const dbl = (e: MouseEvent) => { if (hit(e as PointerEvent, quick) === proxy) hooks.reset() }
  canvas.addEventListener('pointerdown', down); canvas.addEventListener('pointermove', move); canvas.addEventListener('pointerup', release); canvas.addEventListener('pointercancel', release); canvas.addEventListener('dblclick', dbl)

  return {
    layout, rot,
    destroy: () => {
      cancelAnimationFrame(raf.id); canvas.removeEventListener('pointerdown', down); canvas.removeEventListener('pointermove', move); canvas.removeEventListener('pointerup', release); canvas.removeEventListener('pointercancel', release); canvas.removeEventListener('dblclick', dbl)
      scene.traverse(o => { const m = o as THREE.Mesh; m.geometry?.dispose(); for (const mat of [m.material ?? []].flat() as THREE.MeshStandardMaterial[]) { mat.map?.dispose(); mat.normalMap?.dispose(); if (mat.bumpMap !== bump) mat.bumpMap?.dispose(); mat.roughnessMap?.dispose(); mat.alphaMap?.dispose(); mat.dispose() } }); bump.dispose(); pm.dispose(); renderer.dispose()
    },
  }
}
