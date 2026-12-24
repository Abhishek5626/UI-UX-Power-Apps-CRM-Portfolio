/* The footer game's world, art and loop (used by FooterArcade.tsx).
   Studied from simile.com's footer game (24 Dec): 16px tiles shown about 3x, every object has a dark warm outline and a soft ground
   shadow, peach plank sidewalks with white curbs, grey speckled roads with double yellow lines and ladder crosswalks, a park with an
   orange scalloped edge, tall townhouses with framed windows, cornices, railings and roof units, chibi people (big head, 14x20).
   Everything here is drawn in code for this site: no image files, none of their sprites. Sprites are painted once into small
   canvases, outlined automatically (mk) and cached. */

export const VW = 240, VH = 176
const T = 16, MW = 60, MH = 40
const GRASS = 0, SAND = 1, PAVE = 2, ROAD = 3, CROSS = 4, WATER = 5
const VR = [14, 15, 44, 45], HR = [11, 12, 27, 28] // road columns and rows
type C = CanvasRenderingContext2D
type Cv = HTMLCanvasElement
export const LINKEDIN = 'https://www.linkedin.com/in/abhishekkkashidd/'
/** The Instagram profile for the travel photos. Empty = the stop shows its line without a button. */
export const INSTAGRAM = ''
export type Spot = { id: string; x: number; y: number; say: string; href?: string; cta?: string; scroll?: boolean }
type Obj = { s: Cv[]; x: number; y: number; w: number; h: number; id?: string; label?: string; tag?: string; under?: boolean; sync?: boolean }

const R = (c: C, col: string, x: number, y: number, w: number, h: number) => { c.fillStyle = col; c.fillRect(x, y, w, h) }
const disc = (c: C, col: string, cx: number, cy: number, r: number) => { c.fillStyle = col; for (let y = -r; y <= r; y++) { const w = Math.floor(Math.sqrt(r * r - y * y) + .5); c.fillRect(cx - w, cy + y, w * 2, 1) } }
/** Lighter (k > 0) or darker (k < 0) version of a #rrggbb colour. */
const tint = (hex: string, k: number) => { const n = parseInt(hex.slice(1), 16), f = (v: number) => Math.max(0, Math.min(255, Math.round(k < 0 ? v * (1 + k) : v + (255 - v) * k))); return `rgb(${f(n >> 16)},${f(n >> 8 & 255)},${f(n & 255)})` }
const rng = (a: number) => () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296 }

const cache = new Map<string, Cv>()
/** Paint a sprite once, then add a 1px dark outline around everything that was painted. The canvas is 2px larger than w x h. */
function mk(key: string, w: number, h: number, draw: (c: C) => void): Cv {
  let cv = cache.get(key); if (cv) return cv
  cv = document.createElement('canvas'); cv.width = w + 2; cv.height = h + 2
  const c = cv.getContext('2d')!; c.translate(1, 1); draw(c); c.setTransform(1, 0, 0, 1, 0, 0)
  const W = w + 2, H = h + 2, im = c.getImageData(0, 0, W, H), d = im.data, src = new Uint8Array(W * H)
  for (let i = 0; i < W * H; i++) src[i] = d[i * 4 + 3] ? 1 : 0
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x; if (!src[i] && ((x && src[i - 1]) || (x < W - 1 && src[i + 1]) || (y && src[i - W]) || (y < H - 1 && src[i + W]))) { d[i * 4] = 0x4b; d[i * 4 + 1] = 0x35; d[i * 4 + 2] = 0x42; d[i * 4 + 3] = 255 } }
  c.putImageData(im, 0, 0); cache.set(key, cv); return cv
}

/* ---------- art from a free pack ----------
   People and cars come from Kenney's "RPG Urban Pack" (CC0, see public/studio/arcade/CREDITS.txt): one 27 x 18 sheet of 16px tiles.
   If the sheet fails to load, the code-drawn people and cars below are used instead. */
let sheet: HTMLImageElement | null = null
export const loadArt = () => new Promise<void>(done => { if (sheet) return done(); const im = new Image(); im.onload = () => { sheet = im; done() }; im.onerror = () => done(); im.src = '/studio/arcade/kenney-rpg-urban.png' })
/** A w x h block of tiles from the sheet, starting at tile number i. dark = turn grey hair dark (the player). */
function tl(i: number, w = 1, h = 1, flip = false, dark = false): Cv {
  const key = `k${i}.${w}.${h}.${flip}.${dark}`; let cv = cache.get(key); if (cv) return cv
  cv = document.createElement('canvas'); cv.width = w * T; cv.height = h * T
  const c = cv.getContext('2d')!; if (flip) { c.translate(w * T, 0); c.scale(-1, 1) }
  c.drawImage(sheet!, (i % 27) * T, ((i / 27) | 0) * T, w * T, h * T, 0, 0, w * T, h * T)
  if (dark) { const im = c.getImageData(0, 0, w * T, h * T), d = im.data; for (let p = 0; p < d.length; p += 4) { const r = d[p], g = d[p + 1], b = d[p + 2], l = (r + g + b) / 3; const x = (p / 4) % T, y = ((p / 4) / T) | 0; if (d[p + 3] && b > r + 6 && b >= g && l > 95) { const v = l / 190; d[p] = 62 * v; d[p + 1] = 46 * v; d[p + 2] = 42 * v } else if (d[p + 3] && y > 9 && y < 14 && x > 4 && x < 11 && l > 105) { const v = l / 165; d[p] = 109 * v; d[p + 1] = 79 * v; d[p + 2] = 224 * v } /* purple hoodie */ } c.putImageData(im, 0, 0) }
  cache.set(key, cv); return cv
}
/** A pack person: who = 0 to 5 (rows of three frames), dir: 0 down, 1 right, 2 left, 3 up. On the sheet: column 23 faces left, 24 front, 25 back, 26 right. */
const kperson = (who: number, dir: number, f: number, dark = false) => tl((who * 3 + f) * 27 + [24, 26, 23, 25][dir], 1, 1, false, dark)

/* ---------- people ---------- */
type Look = { skin: string; hair: string; top: string; legs: string; style: number; beard?: boolean } // style: 0 short, 1 long, 2 bun, 3 cap, 4 ponytail
function person(l: Look, id: string, dir: number, f: number): Cv { // dir: 0 down, 1 right, 2 left, 3 up. f: 0 stand, 1 and 2 = steps
  return mk(`p${id}.${dir}.${f}`, 14, 20, c => {
    const { skin, hair, top, legs } = l, td = tint(top, -.2), eye = '#2a1c26', shoe = '#3a2c35', side = dir === 1 || dir === 2
    if (dir === 2) { c.translate(14, 0); c.scale(-1, 1) }
    if (side) {
      if (f === 1) { R(c, legs, 4, 17, 2, 2); R(c, legs, 8, 17, 2, 2); R(c, shoe, 4, 19, 3, 1); R(c, shoe, 8, 19, 3, 1) } else { R(c, legs, 6, 17, 3, f ? 1 : 2); R(c, shoe, 6, f ? 18 : 19, 4, 1) }
      R(c, top, 5, 12, 5, 5); R(c, td, 5, 16, 5, 1); R(c, td, 7, 13, 2, 3); R(c, skin, 7, 16, 2, 1)
    } else {
      R(c, legs, 4, 17, 2, f === 1 ? 1 : 2); R(c, shoe, 4, f === 1 ? 18 : 19, 2, 1); R(c, legs, 8, 17, 2, f === 2 ? 1 : 2); R(c, shoe, 8, f === 2 ? 18 : 19, 2, 1)
      R(c, top, 4, 12, 6, 5); R(c, td, 4, 16, 6, 1); R(c, top, 3, 12, 1, 3); R(c, top, 10, 12, 1, 3); R(c, skin, 3, 15, 1, 1); R(c, skin, 10, 15, 1, 1)
    }
    R(c, hair, 3, 2, 8, 1); R(c, hair, 2, 3, 10, 1); R(c, hair, 1, 4, 12, 6); R(c, hair, 2, 10, 10, 1); R(c, hair, 3, 11, 8, 1); R(c, tint(hair, .22), 4, 3, 4, 1)
    if (dir === 0) {
      R(c, skin, 3, 6, 8, 5); R(c, skin, 4, 11, 6, 1); R(c, hair, 3, 6, 2, 1); R(c, hair, 9, 6, 2, 1); R(c, eye, 5, 8, 1, 2); R(c, eye, 8, 8, 1, 2)
      if (l.beard) { R(c, hair, 3, 10, 2, 1); R(c, hair, 9, 10, 2, 1); R(c, hair, 4, 11, 6, 1) } else { R(c, '#f3a0a0', 4, 10, 1, 1); R(c, '#f3a0a0', 9, 10, 1, 1) }
    } else if (side) { R(c, skin, 6, 6, 6, 5); R(c, skin, 6, 11, 5, 1); R(c, hair, 6, 6, 3, 1); R(c, eye, 10, 8, 1, 2); if (l.beard) { R(c, hair, 7, 10, 5, 1); R(c, hair, 7, 11, 4, 1) } }
    if (l.style === 1) { R(c, hair, 1, 10, 2, 4); if (!side) R(c, hair, 11, 10, 2, 4) }
    if (l.style === 2) R(c, hair, 5, 0, 4, 2)
    if (l.style === 3) { const cap = tint(top, -.1); R(c, cap, 3, 2, 8, 1); R(c, cap, 2, 3, 10, 1); R(c, cap, 1, 4, 12, 2); if (side) R(c, td, 8, 6, 6, 1); else if (dir === 0) R(c, td, 2, 6, 10, 1) }
    if (l.style === 4) R(c, hair, side ? 0 : 12, 6, 2, 5)
  })
}
const GLINT = ['....hhhhhh....', '..hhhhhhhhhh..', '.hhhffffffhhh.', '.hhffffffffhh.', 'hhffffffffffhh', 'hhffeffffeffhh', 'hhffeffffeffhh', 'hhfcffffffcfhh', '.hhffffffffhh.', '.hhhffffffhhh.', '..hhhhhhhhhh..', '....hhhhhh....']
function glint(hood: string, dir: number, f: number): Cv { // the site mascot as a townsperson
  return mk(`g${hood}.${dir}.${f}`, 14, 15, c => {
    R(c, hood, 4, 12, 2, f === 1 ? 2 : 3); R(c, hood, 8, 12, 2, f === 2 ? 2 : 3)
    const sh = dir === 1 ? 1 : dir === 2 ? -1 : 0
    for (let r = 0; r < 12; r++) for (let q = 0; q < 14; q++) { let ch = GLINT[r][q]; if (ch === '.') continue; if (dir === 3 || (sh && (ch === 'e' || ch === 'c'))) ch = dir === 3 ? 'h' : 'f'; R(c, ch === 'h' ? hood : ch === 'f' ? '#f6dff9' : ch === 'e' ? '#1d1733' : '#f7a8c8', q, r, 1, 1) }
    if (sh) { R(c, '#1d1733', 4 + sh * 2, 5, 1, 2); R(c, '#1d1733', 9 + sh * 2, 5, 1, 2) }
  })
}
function dog(dir: number, f: number): Cv {
  return mk(`dog${dir === 2 ? 2 : 1}.${f}`, 12, 9, c => {
    if (dir === 2) { c.translate(12, 0); c.scale(-1, 1) }
    const b = '#c98a4b', d = '#8f5a2c'
    R(c, b, 2, 3, 8, 4); R(c, '#f3e3cf', 4, 6, 4, 1); R(c, b, 8, 1, 4, 4); R(c, d, 8, 0, 1, 2); R(c, '#2a1c26', 11, 3, 1, 1); R(c, '#2a1c26', 10, 2, 1, 1); R(c, d, 1, 2, 1, 2)
    if (f) { R(c, d, 3, 7, 1, 2); R(c, d, 8, 7, 1, 2) } else { R(c, d, 2, 7, 1, 2); R(c, d, 9, 7, 1, 2) }
  })
}
const bird = (f: number) => mk(`bird${f}`, 6, 5, c => { // f: 0 stand, 1 peck, 2 and 3 = flying
  if (f < 2) { R(c, '#8d93a6', 1, 1 + f, 4, 3); R(c, '#6c7186', 4, f * 2, 2, 2); R(c, '#f2a03d', 5, 1 + f * 2, 1, 1); R(c, '#e8734a', 2, 4, 1, 1) }
  else { R(c, '#8d93a6', 2, 2, 3, 2); R(c, '#6c7186', 0, f === 2 ? 0 : 3, 6, 1); R(c, '#6c7186', 1, f === 2 ? 1 : 2, 4, 1) }
})

/* ---------- props ---------- */
const tree = (v: number) => mk('tree' + v, 22, 30, c => {
  const [d, m, l] = [['#2f8f52', '#46ab63', '#74cf83'], ['#d9739f', '#f09cc0', '#fbd0e1'], ['#3a9a78', '#58bd96', '#8fdcb9'], ['#d98a2b', '#f0ab45', '#fbd27c']][v]
  R(c, '#8a5a3c', 9, 21, 4, 9); R(c, '#6b432b', 12, 21, 1, 9); R(c, '#6b432b', 8, 29, 6, 1)
  disc(c, d, 11, 12, 10); disc(c, m, 10, 11, 8); disc(c, l, 8, 8, 4); disc(c, m, 15, 15, 3)
  for (const [x, y] of [[4, 14], [7, 17], [14, 8], [16, 12], [11, 19], [6, 6]]) R(c, d, x, y, 2, 1); for (const [x, y] of [[13, 5], [5, 10], [15, 17]]) R(c, l, x, y, 2, 1)
})
const cypress = () => mk('cyp', 12, 34, c => { R(c, '#8a5a3c', 5, 29, 2, 5); for (let y = 0; y < 30; y++) { const h = 1 + Math.round(y * 4.6 / 29 + Math.sin(y * 1.3) * .5); R(c, '#2c7c4c', 6 - h, y, h * 2, 1); R(c, '#49a565', 6 - h, y, Math.max(1, h - 1), 1); if (y % 4 === 1) R(c, '#7ccb85', 6 - h + 1, y, 2, 1) } })
const bush = (v: number) => mk('bush' + v, 16, 11, c => { disc(c, '#2f8f52', 5, 6, 4); disc(c, '#2f8f52', 11, 6, 4); disc(c, '#46ab63', 8, 5, 5); disc(c, '#74cf83', 6, 3, 2); if (v) for (const [x, y] of [[4, 5], [9, 3], [12, 6], [7, 8]]) R(c, v === 1 ? '#ff8fb8' : '#ffd257', x, y, 2, 2) })
const tulips = (v: number) => mk('tul' + v, 14, 12, c => { const col = ['#ff7fb1', '#ffd257', '#ff8a5c'][v]; for (const [x, y] of [[2, 4], [6, 1], [10, 5], [4, 7]]) { R(c, '#3f9b57', x + 1, y + 3, 1, 12 - y - 3); R(c, '#3f9b57', x + 2, y + 5, 2, 1); R(c, col, x, y, 3, 3); R(c, tint(col, .4), x, y, 1, 1) } })
const rock = () => mk('rock', 8, 6, c => { R(c, '#b9ada8', 1, 1, 6, 5); R(c, '#b9ada8', 0, 3, 8, 3); R(c, '#ded5d1', 2, 1, 3, 2); R(c, '#978b87', 1, 5, 6, 1) })
const bench = () => mk('bench', 30, 15, c => { R(c, '#b0683a', 0, 0, 30, 3); R(c, '#cf8a55', 0, 1, 30, 1); R(c, '#b0683a', 0, 4, 30, 3); R(c, '#cf8a55', 0, 5, 30, 1); R(c, '#e7a877', 0, 8, 30, 4); R(c, '#f5c39a', 0, 8, 30, 1); R(c, '#7d4a27', 2, 12, 2, 3); R(c, '#7d4a27', 26, 12, 2, 3); R(c, '#7d4a27', 0, 0, 1, 12); R(c, '#7d4a27', 29, 0, 1, 12) })
const lamp = () => mk('lamp', 10, 30, c => { R(c, '#5d6470', 4, 6, 2, 22); R(c, '#454b55', 2, 28, 6, 2); R(c, '#454b55', 1, 0, 8, 2); R(c, '#454b55', 2, 6, 6, 1); R(c, '#ffe9a6', 2, 2, 6, 4); R(c, '#fff7d6', 3, 2, 2, 2) })
const hydrant = () => mk('hyd', 8, 10, c => { R(c, '#e0483e', 2, 1, 4, 9); R(c, '#e0483e', 1, 3, 6, 2); R(c, '#f2786f', 2, 1, 1, 8); R(c, '#a8302a', 1, 9, 6, 1); R(c, '#e0483e', 3, 0, 2, 1) })
const mailbox = () => mk('mail', 12, 16, c => { R(c, '#2d6fb8', 1, 0, 10, 12); R(c, '#4f90d6', 1, 0, 10, 2); R(c, '#fff', 2, 4, 8, 2); R(c, '#1d4f8a', 2, 8, 8, 1); R(c, '#1d4f8a', 2, 12, 2, 4); R(c, '#1d4f8a', 8, 12, 2, 4) })
const bin = () => mk('bin', 10, 13, c => { R(c, '#2f9a7a', 1, 2, 8, 11); R(c, '#49b896', 0, 0, 10, 3); R(c, '#1f6f58', 3, 5, 4, 1); R(c, '#1f6f58', 2, 8, 6, 1); R(c, '#1f6f58', 2, 10, 6, 1) })
const light = (f: number) => mk('tl' + f, 8, 28, c => { R(c, '#8a8f98', 3, 12, 2, 14); R(c, '#666b74', 2, 26, 4, 2); R(c, '#d9544a', 0, 0, 8, 12); R(c, '#3a2c35', 1, 1, 6, 10); R(c, f ? '#5a2420' : '#ff6b5e', 2, 2, 4, 3); R(c, f ? '#7dff9a' : '#245a33', 2, 7, 4, 3) })
const pole = () => mk('pole', 6, 26, c => { R(c, '#9aa0aa', 2, 0, 2, 24); R(c, '#c5cad2', 2, 0, 1, 24); R(c, '#777d87', 0, 24, 6, 2) })
const pot = (v: number) => mk('pot' + v, 12, 13, c => { R(c, '#cfd3d8', 2, 7, 8, 6); R(c, '#e9ecef', 1, 6, 10, 2); R(c, '#a7adb5', 3, 12, 6, 1); disc(c, '#2f8f52', 6, 4, 4); disc(c, '#52b56c', 5, 3, 2); if (v) { R(c, '#ff8fb8', 3, 2, 2, 2); R(c, '#ff8fb8', 8, 4, 2, 2); R(c, '#ffd257', 6, 0, 2, 2) } })
const bike = (col: string) => mk('bike' + col, 20, 12, c => { for (const x of [4, 15]) { disc(c, '#3a2c35', x, 8, 4); disc(c, '#fbe4da', x, 8, 2) } R(c, col, 4, 7, 6, 1); R(c, col, 9, 3, 1, 5); R(c, col, 9, 3, 6, 1); R(c, col, 14, 2, 1, 6); R(c, '#3a2c35', 7, 2, 4, 1); R(c, '#3a2c35', 13, 1, 3, 1) })
const car = (col: string, dir: number) => mk(`car${col}${dir}`, 30, 14, c => {
  if (dir < 0) { c.translate(30, 0); c.scale(-1, 1) }
  R(c, col, 0, 5, 30, 6); R(c, col, 6, 0, 16, 6); R(c, tint(col, .3), 6, 0, 16, 1); R(c, tint(col, -.2), 0, 9, 30, 2); R(c, '#bfe3f2', 8, 1, 5, 4); R(c, '#bfe3f2', 15, 1, 6, 4); R(c, '#e9f6fb', 8, 1, 5, 1); R(c, '#e9f6fb', 15, 1, 6, 1)
  R(c, '#ffe9a6', 29, 6, 1, 2); R(c, '#e0564a', 0, 6, 1, 2); R(c, tint(col, -.3), 14, 6, 1, 4); for (const x of [7, 23]) { disc(c, '#3a2c35', x, 11, 2); R(c, '#c5cad2', x - 1, 11, 2, 1) }
})
const cart = () => mk('cart', 28, 30, c => { for (let i = 0; i < 7; i++) R(c, i % 2 ? '#fff' : '#f0635a', i * 4, 4, 4, 5); R(c, '#f0635a', 4, 2, 20, 2); R(c, '#f0635a', 10, 0, 8, 2); for (let i = 0; i < 7; i++) R(c, i % 2 ? '#fff' : '#f0635a', i * 4 + 1, 9, 2, 1); R(c, '#8a8f98', 13, 9, 2, 10); R(c, '#f6d27a', 3, 17, 22, 9); R(c, '#fbe7a8', 3, 17, 22, 2); R(c, '#c99a3c', 3, 25, 22, 1); R(c, '#ff8fb8', 6, 14, 3, 3); R(c, '#8fd0ff', 11, 14, 3, 3); R(c, '#b8e986', 18, 14, 3, 3); disc(c, '#3a2c35', 8, 27, 2); disc(c, '#3a2c35', 20, 27, 2) })
const table = (col: string) => mk('tbl' + col, 24, 26, c => { for (let i = 0; i < 6; i++) R(c, i % 2 ? '#fff' : col, i * 4, 3, 4, 4); R(c, col, 4, 1, 16, 2); R(c, col, 9, 0, 6, 1); R(c, '#8a8f98', 11, 7, 2, 14); R(c, '#f4ece6', 5, 16, 14, 3); R(c, '#d5c9c1', 5, 19, 14, 1); R(c, '#8a8f98', 11, 20, 2, 5); R(c, '#b0683a', 1, 19, 4, 2); R(c, '#b0683a', 2, 21, 1, 4); R(c, '#b0683a', 19, 19, 4, 2); R(c, '#b0683a', 21, 21, 1, 4) })
const fountain = (f: number) => mk('fnt' + f, 32, 26, c => {
  c.fillStyle = '#cfc6c1'; for (let y = 0; y < 14; y++) { const w = Math.floor(Math.sqrt(1 - ((y - 6.5) / 7) ** 2) * 16); c.fillRect(16 - w, 11 + y, w * 2, 1) }
  c.fillStyle = '#6ec4ea'; for (let y = 0; y < 9; y++) { const w = Math.floor(Math.sqrt(1 - ((y - 4) / 4.6) ** 2) * 13); c.fillRect(16 - w, 12 + y, w * 2, 1) }
  R(c, '#a79d98', 4, 23, 24, 2); R(c, '#bfe9fb', f ? 8 : 10, 15, 4, 1); R(c, '#bfe9fb', f ? 21 : 19, 18, 4, 1); R(c, '#cfc6c1', 14, 9, 4, 9); R(c, '#e9e2de', 12, 7, 8, 3); R(c, '#a79d98', 14, 17, 4, 1)
  R(c, '#bfe9fb', 15, f ? 1 : 2, 2, 6); R(c, '#eaf8fe', 13 - f, 3 + f, 1, 4); R(c, '#eaf8fe', 18 + f, 3 + f, 1, 4); R(c, '#eaf8fe', 11, 6 + f, 1, 2); R(c, '#eaf8fe', 20, 6 + f, 1, 2)
})
const FLAGS: Record<string, (x: number, y: number) => string> = {
  thailand: (_, y) => ['#A51931', '#fff', '#2D2A4A', '#2D2A4A', '#2D2A4A', '#2D2A4A', '#fff', '#A51931'][y],
  vietnam: (x, y) => ((y === 2 && x === 6) || (y === 3 && x > 4 && x < 8) || (y === 4 && x > 3 && x < 9) || (y === 5 && (x === 5 || x === 7)) ? '#FFEB3B' : '#DA251D'),
  azerbaijan: (x, y) => (y > 2 && y < 5 && (x === 6 || x === 7) ? '#fff' : y < 3 ? '#00B5E2' : y < 5 ? '#EF3340' : '#509E2F'),
  india: (x, y) => ((y === 3 || y === 4) && x === 6 ? '#000080' : y < 3 ? '#FF9933' : y < 5 ? '#fff' : '#138808'),
  russia: (_, y) => (y < 3 ? '#fff' : y < 5 ? '#0039A6' : '#D52B1E'),
}
const flag = (id: string, f: number) => mk(`flag${id}${f}`, 20, 32, c => { R(c, '#c5cad2', 2, 1, 2, 29); R(c, '#eef0f3', 2, 1, 1, 29); R(c, '#f2c94c', 1, 0, 4, 2); R(c, '#777d87', 0, 30, 6, 2); for (let x = 0; x < 13; x++) { const dy = Math.round(Math.sin((x + f * 3) / 2.1) * 1.2); for (let y = 0; y < 8; y++) R(c, FLAGS[id](x, y), 5 + x, 4 + y + dy, 1, 1) } })
const globe = () => mk('globe', 24, 30, c => { R(c, '#cfc6c1', 6, 24, 12, 6); R(c, '#e9e2de', 4, 22, 16, 3); R(c, '#a79d98', 6, 29, 12, 1); R(c, '#c99a3c', 11, 19, 2, 4); disc(c, '#4aa3df', 12, 10, 9); disc(c, '#7cc4f0', 9, 7, 4); for (const [x, y, w, h] of [[6, 5, 5, 3], [5, 8, 3, 4], [12, 9, 6, 4], [14, 13, 4, 3], [9, 14, 3, 3], [15, 4, 3, 2]]) R(c, '#5fbf72', x, y, w, h) })
const suitcase = (col: string) => mk('case' + col, 10, 10, c => { R(c, col, 0, 2, 10, 8); R(c, tint(col, .3), 0, 2, 10, 1); R(c, tint(col, -.25), 0, 6, 10, 1); R(c, '#3a2c35', 3, 0, 4, 1); R(c, '#3a2c35', 3, 0, 1, 2); R(c, '#3a2c35', 6, 0, 1, 2); R(c, '#f2c94c', 4, 5, 2, 2) })
const kiosk = () => mk('kiosk', 32, 30, c => { for (let i = 0; i < 8; i++) R(c, i % 2 ? '#fff' : '#8f6ff0', i * 4, 0, 4, 7); for (let i = 0; i < 8; i++) R(c, i % 2 ? '#fff' : '#8f6ff0', i * 4 + 1, 7, 2, 1); R(c, '#efe6ff', 2, 8, 28, 22); R(c, '#6b4fd0', 2, 19, 28, 2); R(c, '#d9ccfa', 2, 21, 28, 9); R(c, '#3a2c35', 4, 10, 24, 8); for (let i = 0; i < 4; i++) { R(c, '#fff', 6 + i * 6, 11, 4, 6); R(c, '#9aa0aa', 7 + i * 6, 12, 2, 1); R(c, '#c5cad2', 7 + i * 6, 14, 2, 1) } R(c, '#fff', 12, 23, 8, 5); R(c, '#6b4fd0', 13, 24, 6, 1); R(c, '#c5cad2', 13, 26, 5, 1) })

/* ---------- buildings ---------- */
type B = { w: number; floors: number; wall: string; kind?: 'home' | 'shop' | 'office' | 'post'; awn?: string; trim?: string; roof?: string; seed: number }
function building(b: B): Cv {
  const W = b.w * T, RH = 12, FH = 18, GH = 24, H = RH + b.floors * FH + GH
  return mk('b' + JSON.stringify(b), W, H, c => {
    const r = rng(b.seed), trim = b.trim || '#fff1e2', roof = b.roof || '#8d8794', wall = b.wall, wd = tint(wall, -.14), glass = '#40607c', gy = H - GH, kind = b.kind || 'home'
    R(c, roof, 0, 0, W, RH); R(c, tint(roof, .2), 0, 0, W, 2); R(c, tint(roof, -.22), 0, RH - 2, W, 2)
    for (let i = 0; i < b.w - 1; i++) { const x = 4 + i * T + (r() * 6 | 0), k = r(); if (k < .4) { R(c, '#d5dbe1', x, 3, 8, 6); R(c, '#8f99a3', x + 1, 5, 6, 1); R(c, '#8f99a3', x + 1, 7, 6, 1) } else if (k < .6) { R(c, '#a8664f', x + 2, 1, 5, 8); R(c, '#6d4334', x + 2, 1, 5, 2) } else if (k < .78) { R(c, '#9fd0e6', x, 4, 9, 5); R(c, '#e3f3fa', x + 1, 5, 3, 1) } }
    R(c, wall, 0, RH, W, H - RH)
    if (kind !== 'office') for (let i = 0; i < W * H / 26; i++) R(c, wd, r() * (W - 3) | 0, RH + 4 + (r() * (H - RH - 8) | 0), 3, 1)
    R(c, trim, 0, RH, W, 3); for (let x = 1; x < W; x += 4) R(c, tint(trim, -.22), x, RH + 3, 2, 1)
    const win = (x: number, y: number, w: number, h: number) => {
      const lit = r() < .2
      R(c, tint(wall, -.3), x - 1, y - 2, w + 2, 1); R(c, trim, x - 1, y - 1, w + 2, h + 2); R(c, lit ? '#ffd98a' : glass, x, y, w, h); R(c, lit ? '#fff0c4' : '#6d93ae', x, y, w, 3)
      R(c, trim, x, y + (h >> 1), w, 1); R(c, trim, x + (w >> 1), y, 1, h); R(c, tint(trim, -.2), x - 2, y + h + 1, w + 4, 1)
      if (kind !== 'office' && r() < .3) { R(c, '#7a4a35', x - 1, y + h - 1, w + 2, 2); R(c, '#46ab63', x - 1, y + h - 3, w + 2, 2); R(c, '#ff8fb8', x, y + h - 3, 1, 1); R(c, '#ffd257', x + 4, y + h - 3, 1, 1) }
    }
    for (let f = 0; f < b.floors; f++) { const y = RH + 7 + f * FH; R(c, wd, 0, y + FH - 4, W, 1); for (let i = 0; i < b.w; i++) kind === 'office' ? win(i * T + 2, y, 11, 10) : win(i * T + 5, y, 7, 10) }
    R(c, tint(wall, -.07), 0, gy, W, GH); R(c, tint(wall, -.34), 0, H - 3, W, 3)
    const door = (x: number, col: string) => { R(c, trim, x - 1, gy + 4, 12, 18); R(c, col, x, gy + 5, 10, 17); R(c, '#6d93ae', x + 1, gy + 6, 8, 4); R(c, tint(col, -.25), x + 5, gy + 10, 1, 12); R(c, '#ffd257', x + 7, gy + 15, 1, 2); R(c, '#e6dbd4', x - 2, H - 2, 14, 2) }
    if (kind === 'shop') {
      const awn = b.awn || '#f0635a'
      for (let x = 0; x < W; x += 4) { const col = (x / 4) % 2 ? '#fff' : awn; R(c, col, x, gy + 1, 4, 6); R(c, col, x + 1, gy + 7, 2, 1) }
      R(c, trim, 2, gy + 9, W - 18, 13); R(c, glass, 3, gy + 10, W - 20, 11); R(c, '#6d93ae', 3, gy + 10, W - 20, 3)
      for (let x = 6; x < W - 22; x += 7) { R(c, ['#ffd257', '#ff8fb8', '#b8e986', '#8fd0ff'][r() * 4 | 0], x, gy + 16, 4, 4); R(c, '#fff1e2', x, gy + 20, 4, 1) }
      door(W - 14, '#5a7d6a')
    } else if (kind === 'office') {
      R(c, trim, 2, gy + 5, W - 4, 17); R(c, glass, 3, gy + 6, W - 6, 16); R(c, '#6d93ae', 3, gy + 6, W - 6, 4); for (let x = 3 + 12; x < W - 6; x += 12) R(c, trim, x, gy + 6, 1, 16)
      R(c, trim, (W >> 1) - 9, gy + 8, 18, 14); R(c, '#2a4a66', (W >> 1) - 8, gy + 9, 16, 13); R(c, trim, (W >> 1) - 1, gy + 9, 1, 13); R(c, '#e6dbd4', (W >> 1) - 11, H - 2, 22, 2)
      const sx = (W >> 1) - 6, sy = RH + 1; R(c, '#fff', sx - 1, sy - 1, 13, 13); R(c, '#0a66c2', sx, sy, 11, 11); R(c, '#fff', sx + 2, sy + 2, 2, 1); R(c, '#fff', sx + 2, sy + 4, 2, 5); R(c, '#fff', sx + 5, sy + 4, 2, 5); R(c, '#fff', sx + 7, sy + 4, 1, 1); R(c, '#fff', sx + 8, sy + 5, 1, 4)
    } else {
      const di = kind === 'post' ? (b.w >> 1) : (r() * b.w | 0)
      for (let i = 0; i < b.w; i++) { if (i === di) { door(i * T + 3, kind === 'post' ? '#c9452f' : ['#3f6f8a', '#7a4a35', '#3f7a5c', '#5b4a8a'][r() * 4 | 0]); continue } win(i * T + 5, gy + 6, 7, 10); for (let x = i * T + 1; x < i * T + 15; x += 2) R(c, '#4b3542', x, H - 8, 1, 5); R(c, '#4b3542', i * T + 1, H - 8, 14, 1) }
      if (kind === 'post') { const sx = di * T + 1, sy = gy - 7; R(c, '#fff', sx, sy, 14, 9); R(c, '#c9452f', sx, sy, 14, 1); for (let i = 0; i < 7; i++) { R(c, '#c9452f', sx + i, sy + 1 + (i >> 1), 1, 1); R(c, '#c9452f', sx + 13 - i, sy + 1 + (i >> 1), 1, 1) } }
    }
  })
}

const insta = () => mk('insta', 14, 22, c => { // a photo board on a post, for the Instagram stop
  R(c, '#9aa0aa', 6, 13, 2, 9); R(c, '#777d87', 4, 21, 6, 1); R(c, '#fff', 0, 0, 14, 13)
  for (let y = 0; y < 11; y++) R(c, ['#f9ce34', '#f7a13a', '#ee5a3f', '#e2336b', '#c92d8f', '#a033b5', '#6a3fd0'][Math.min(6, y * 7 / 11 | 0)], 1, 1 + y, 12, 1)
  R(c, '#fff', 3, 3, 8, 1); R(c, '#fff', 3, 9, 8, 1); R(c, '#fff', 3, 3, 1, 7); R(c, '#fff', 10, 3, 1, 7); R(c, '#fff', 6, 5, 2, 1); R(c, '#fff', 5, 6, 1, 1); R(c, '#fff', 8, 6, 1, 1); R(c, '#fff', 6, 7, 2, 1); R(c, '#fff', 9, 4, 1, 1)
})
const duck = (d: number) => mk('duck' + d, 8, 6, c => { if (!d) { c.translate(8, 0); c.scale(-1, 1) } R(c, '#fdfaf2', 0, 2, 6, 4); R(c, '#fdfaf2', 4, 0, 3, 3); R(c, '#e3ddd0', 1, 3, 3, 1); R(c, '#f2a03d', 7, 1, 1, 1); R(c, '#2a1c26', 5, 1, 1, 1) })
const heart = () => mk('heart', 5, 5, c => { R(c, '#ff5d8f', 0, 0, 2, 2); R(c, '#ff5d8f', 3, 0, 2, 2); R(c, '#ff5d8f', 0, 1, 5, 2); R(c, '#ff5d8f', 1, 3, 3, 1); R(c, '#ff5d8f', 2, 4, 1, 1); R(c, '#ffc2d6', 1, 1, 1, 1) })

/* ---------- the town ---------- */
const SPOTS: Spot[] = [
  { id: 'travels', x: 21, y: 19, say: 'Travels are to the west, across the road. Use the crosswalk.' },
  { id: 'work', x: 38, y: 19, say: 'Work is to the east: LinkedIn and my resume.' },
  { id: 'up', x: 30, y: 15, say: 'Contact is the post office to the north.' },
  { id: 'thailand', x: 2, y: 17, say: 'Thailand. One of the five countries I have visited so far.' }, { id: 'vietnam', x: 4, y: 17, say: 'Vietnam. Two of five.' }, { id: 'azerbaijan', x: 6, y: 17, say: 'Azerbaijan. Three of five.' }, { id: 'india', x: 8, y: 17, say: 'India. Four of five.' }, { id: 'russia', x: 10, y: 17, say: 'Russia. Five of five, for now.' },
  { id: 'next', x: 10, y: 24, say: 'I love exploring. Plenty of the map is still blank.' },
  { id: 'instagram', x: 9, y: 22, say: 'The fun side of these trips is on Instagram. Come say hi.', href: INSTAGRAM || undefined, cta: INSTAGRAM ? 'Open Instagram' : undefined },
  { id: 'linkedin', x: 50, y: 20, say: 'I am open to new work. Find me on LinkedIn.', href: LINKEDIN, cta: 'Open LinkedIn' },
  { id: 'resume', x: 55, y: 20, say: 'My resume, as a PDF.', href: '/resume.pdf', cta: 'Open resume' },
  { id: 'contact', x: 30, y: 10, say: 'Have a project? The ways to reach me are on the page.', cta: 'Go to Contact', scroll: true },
]
const ME: Look = { skin: '#dba67c', hair: '#1f1a17', top: '#6d4fe0', legs: '#2b2a3a', style: 0, beard: true }
const LOOKS: Look[] = [
  { skin: '#f2c9a5', hair: '#7a4a2b', top: '#e0564a', legs: '#3b4a6b', style: 4 }, { skin: '#e0ac7e', hair: '#2a2330', top: '#f4f2ee', legs: '#2b2a3a', style: 0 }, { skin: '#f6d7bd', hair: '#e8b04a', top: '#58c98f', legs: '#6b4a3a', style: 1 },
  { skin: '#a8714a', hair: '#1f1a17', top: '#f7b23b', legs: '#3b4a6b', style: 2 }, { skin: '#f2c9a5', hair: '#b5432e', top: '#4f90d6', legs: '#2b2a3a', style: 3 }, { skin: '#d9a57a', hair: '#3a2c35', top: '#f58ac0', legs: '#f4f2ee', style: 1 },
  { skin: '#8a5a3c', hair: '#1f1a17', top: '#2f9a7a', legs: '#3a2c35', style: 0, beard: true }, { skin: '#f6d7bd', hair: '#cfd3d8', top: '#8f6ff0', legs: '#6b4a3a', style: 2 }, { skin: '#e0ac7e', hair: '#5a3a26', top: '#ff8a5c', legs: '#3b4a6b', style: 3 },
]

function makeTown() {
  const g = new Uint8Array(MW * MH).fill(PAVE), block = new Uint8Array(MW * MH), objs: Obj[] = [], decals: [Cv, number, number][] = []
  const rect = (x0: number, y0: number, x1: number, y1: number, t: number) => { for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) g[y * MW + x] = t }
  rect(0, 0, MW - 1, 2, GRASS); rect(0, 36, MW - 1, MH - 1, GRASS)                                  // back gardens, north and south
  rect(23, 15, 36, 24, GRASS); rect(23, 19, 36, 20, SAND); rect(29, 15, 30, 24, SAND)              // the plaza
  rect(1, 14, 12, 25, GRASS); rect(1, 19, 12, 20, SAND)                                            // the travel park
  rect(47, 22, 58, 25, GRASS); rect(1, 30, 12, 35, GRASS); rect(4, 32, 9, 34, WATER)               // work lawn, pond park
  for (const x of VR) rect(x, 0, x, MH - 1, ROAD); for (const y of HR) rect(0, y, MW - 1, y, ROAD)
  for (const y of [10, 19, 20, 29]) for (const x of VR) g[y * MW + x] = CROSS
  for (const x of [6, 7, 29, 30, 52, 53]) for (const y of HR) g[y * MW + x] = CROSS
  const put = (s: Cv | Cv[], x: number, y: number, w = 1, h = 1, o: Partial<Obj> = {}) => { objs.push({ s: Array.isArray(s) ? s : [s], x, y, w, h, ...o }); for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) block[j * MW + i] = 1 }
  const house = (x: number, bottom: number, b: B, o: Partial<Obj> = {}) => { const h = b.floors + 3; put(building(b), x, bottom - h + 1, b.w, h, o) }
  const P = { pink: '#f08f8a', brick: '#cf7a62', teal: '#6fc0b4', cream: '#f6dfb4', lav: '#b9a6ec', blue: '#8fb8e6', mint: '#a6dcb4', sun: '#f0a35e', rose: '#e9a9c8' }
  // north street (doors face south onto the row-10 sidewalk)
  house(1, 9, { w: 5, floors: 2, wall: P.pink, seed: 1 }); house(6, 9, { w: 4, floors: 3, wall: P.brick, seed: 2 }); house(10, 9, { w: 3, floors: 2, wall: P.teal, kind: 'shop', awn: '#3f9b7a', seed: 3 })
  house(17, 9, { w: 5, floors: 3, wall: P.cream, kind: 'shop', seed: 4 }); house(22, 9, { w: 4, floors: 2, wall: P.lav, seed: 5 })
  house(27, 9, { w: 6, floors: 2, wall: P.sun, kind: 'post', roof: '#a8664f', seed: 6 }, { id: 'contact', label: 'Contact', tag: 'house' })
  house(34, 9, { w: 5, floors: 3, wall: P.blue, kind: 'shop', awn: '#f7b23b', seed: 7 }); house(39, 9, { w: 4, floors: 2, wall: P.rose, seed: 8 })
  house(47, 9, { w: 5, floors: 2, wall: P.mint, seed: 9 }); house(52, 9, { w: 4, floors: 3, wall: P.pink, kind: 'shop', awn: '#8f6ff0', seed: 10 }); house(56, 9, { w: 3, floors: 2, wall: P.cream, seed: 11 })
  // south street
  house(17, 34, { w: 5, floors: 2, wall: P.teal, kind: 'shop', awn: '#f0635a', seed: 12 }); house(22, 34, { w: 5, floors: 2, wall: P.brick, seed: 13 }); house(28, 34, { w: 4, floors: 2, wall: P.cream, seed: 14 }); house(33, 34, { w: 5, floors: 2, wall: P.lav, kind: 'shop', awn: '#58c98f', seed: 15 }); house(38, 34, { w: 5, floors: 2, wall: P.pink, seed: 16 })
  house(47, 35, { w: 5, floors: 3, wall: P.blue, seed: 17 }); house(53, 34, { w: 6, floors: 2, wall: P.sun, kind: 'shop', awn: '#4f90d6', seed: 18 })
  // east block: work
  house(48, 19, { w: 5, floors: 3, wall: '#7fa9d6', kind: 'office', trim: '#eaf3fb', roof: '#5f6f86', seed: 19 }, { id: 'linkedin', label: 'LinkedIn', tag: 'house' })
  put(kiosk(), 55, 18, 2, 2, { id: 'resume', label: 'Resume', tag: 'house' })
  put(table('#f0635a'), 48, 23); put(table('#4f90d6'), 51, 23); put(tree(0), 57, 22); put(tree(3), 54, 24); put(bike('#e0564a'), 46, 15); put(bike('#2f9a7a'), 46, 16); put(lamp(), 53, 13); put(mailbox(), 58, 16); put(bush(1), 47, 25); put(bush(2), 58, 25); put(hydrant(), 46, 25)
  // plaza
  put(pole(), 21, 18, 1, 1, { id: 'travels', label: '← Travels', tag: 'sign' }); put(pole(), 38, 18, 1, 1, { id: 'work', label: 'Work →', tag: 'sign' }); put(pole(), 31, 15, 1, 1, { id: 'up', label: '↑ Contact', tag: 'sign' })
  put(bench(), 24, 16, 2, 1); put(bench(), 33, 16, 2, 1); put(bench(), 24, 23, 2, 1); put([fountain(0), fountain(1)], 33, 22, 2, 2)
  put(cypress(), 23, 15); put(cypress(), 36, 15); put(cypress(), 23, 24); put(cypress(), 36, 24); put(tree(1), 27, 16); put(tree(0), 27, 23); put(tree(2), 32, 17)
  put(bin(), 35, 18); put(mailbox(), 24, 21); put(cart(), 25, 13, 2, 1); put(pot(1), 22, 25); put(pot(0), 37, 25); put(pot(1), 22, 14); put(pot(0), 37, 14); put(bike('#f7b23b'), 18, 16); put(bush(1), 19, 22); put(bush(2), 40, 16); put(tree(3), 41, 23); put(tree(0), 17, 24)
  for (const [x, y] of [[16, 21], [43, 21], [28, 26], [8, 13], [31, 13], [54, 13], [5, 26], [51, 26], [28, 10]]) if (!block[y * MW + x] && g[y * MW + x] === PAVE) put([light(0), light(1)], x, y, 1, 1, { sync: true }) // green = the cars may go put(lamp(), 21, 13); put(lamp(), 38, 13); put(lamp(), 21, 26); put(lamp(), 38, 26); put(hydrant(), 33, 13)
  // travel park
  ;['thailand', 'vietnam', 'azerbaijan', 'india', 'russia'].forEach((id, i) => put([flag(id, 0), flag(id, 1)], 2 + i * 2, 16, 1, 1, { id, label: id[0].toUpperCase() + id.slice(1), tag: 'flag', under: true }))
  put(globe(), 5, 22, 2, 2); put(insta(), 9, 21, 1, 1, { id: 'instagram', label: 'Instagram', tag: 'house' }); put(pole(), 10, 23, 1, 1, { id: 'next', label: 'Next?', tag: 'sign' }); put(suitcase('#e0564a'), 3, 22); put(suitcase('#4f90d6'), 8, 23); put(suitcase('#f7b23b'), 4, 24)
  put(tree(2), 1, 14); put(tree(0), 12, 14); put(tree(3), 1, 25); put(tree(1), 12, 25); put(bench(), 2, 21, 2, 1); put(bush(1), 7, 14); put(bush(2), 11, 21)
  // pond park and the gardens
  put(tree(0), 1, 30); put(tree(1), 12, 30); put(tree(2), 2, 35); put(tree(0), 11, 35); put(bench(), 6, 30, 2, 1); put(bush(1), 3, 31); put(bush(0), 10, 31)
  for (let x = 1; x < MW; x += 3) { if (VR.includes(x) || VR.includes(x + 1)) continue; put(x % 2 ? tree((x * 7) % 4) : cypress(), x, 0); put(x % 2 ? cypress() : tree((x * 5) % 4), x, 38); if (x % 4 === 1) put(bush(x % 3), x + 1, 37) }
  for (const x of [3, 9, 20, 25, 36, 41, 49, 57]) put(x % 2 ? lamp() : pot(x % 3 ? 1 : 0), x, 10)
  for (const x of [2, 10, 19, 26, 32, 37, 42, 46, 52, 58]) put(x % 2 ? pot(1) : lamp(), x, 29); put(hydrant(), 13, 29); put(mailbox(), 16, 35); put(bike('#4f90d6'), 43, 35); put(bin(), 46, 29); put(bin(), 13, 10)
  if (sheet) { // street furniture from the pack: market stands by the shops, hedges, barriers, cones, bins
    for (const [i, x, y] of [[276, 11, 10], [277, 18, 10], [304, 35, 10], [301, 53, 10], [276, 18, 35], [277, 34, 35], [304, 54, 35], [221, 44, 9], [222, 45, 9], [307, 43, 10], [307, 46, 10], [279, 24, 29], [253, 39, 10], [305, 8, 29], [251, 37, 29], [381, 5, 10], [381, 31, 29], [381, 50, 29]]) if (!block[y * MW + x] && g[y * MW + x] === PAVE) put(tl(i), x, y)
    for (const [x, y] of [[17, 15], [17, 20], [40, 20], [40, 24], [47, 21], [55, 21]]) if (!block[y * MW + x] && !block[y * MW + x + 1] && !block[y * MW + x + 2]) put(tl(328, 3, 1), x, y, 3, 1)
  }
  // ground decals: no collision
  const r = rng(11)
  for (let i = 0; i < 90; i++) { const x = r() * MW | 0, y = r() * MH | 0, t = g[y * MW + x]; if (block[y * MW + x]) continue; if (t === GRASS) decals.push([r() < .75 ? tulips(r() * 3 | 0) : rock(), x * T + 1, y * T + 3]); else if (t === SAND && r() < .4) decals.push([rock(), x * T + 4, y * T + 6]) }

  const ok = (x: number, y: number) => x >= 0 && y >= 0 && x < MW && y < MH && g[y * MW + x] !== ROAD && g[y * MW + x] !== WATER && !block[y * MW + x]
  const path = (sx: number, sy: number, tx: number, ty: number) => { // breadth-first: the town is 2,400 tiles
    if (!ok(tx, ty)) return null
    const prev = new Int32Array(MW * MH).fill(-1), q = [sy * MW + sx]; prev[q[0]] = q[0]
    for (let h = 0; h < q.length; h++) { const c = q[h]; if (c === ty * MW + tx) break; const cx = c % MW, cy = (c / MW) | 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = cx + dx, ny = cy + dy, n = ny * MW + nx; if (ok(nx, ny) && prev[n] < 0) { prev[n] = c; q.push(n) } } }
    if (prev[ty * MW + tx] < 0) return null
    const out: number[][] = []; for (let c = ty * MW + tx; c !== sy * MW + sx; c = prev[c]) out.push([c % MW, (c / MW) | 0]); return out.reverse()
  }
  const near = (x: number, y: number) => { for (let r = 0; r < 8; r++) for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) if (Math.max(Math.abs(dx), Math.abs(dy)) === r && ok(x + dx, y + dy)) return [x + dx, y + dy]; return null }

  // the ground, painted once
  const ground = document.createElement('canvas'); ground.width = MW * T; ground.height = MH * T
  const c = ground.getContext('2d')!, at = (x: number, y: number) => (x < 0 || y < 0 || x >= MW || y >= MH ? -1 : g[y * MW + x]), road = (t: number) => t === ROAD || t === CROSS
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) {
    const t = g[y * MW + x], X = x * T, Y = y * T, p = () => r() * 14 | 0
    if (t === GRASS) { R(c, (x + y) % 2 ? '#a3dd72' : '#a9e079', X, Y, T, T); if (r() < .22) { const a = X + 2 + (p() * .7 | 0), b = Y + 3 + (p() * .6 | 0); R(c, '#6fb24c', a, b + 1, 1, 2); R(c, '#6fb24c', a + 1, b + 2, 1, 1); R(c, '#6fb24c', a + 2, b, 1, 3) } for (let i = 0; i < 3; i++) R(c, '#8ccc5f', X + p(), Y + p(), 2, 1); R(c, '#bdec92', X + p(), Y + p(), 1, 1); if (r() < .07) R(c, r() < .5 ? '#fff' : '#ffe27a', X + p(), Y + p(), 1, 1) }
    else if (t === SAND) { R(c, '#fbd49c', X, Y, T, T); R(c, '#f1c084', X + p(), Y + p(), 2, 1); R(c, '#fde3bb', X + p(), Y + p(), 1, 1) }
    else if (t === PAVE) { R(c, '#fbe4da', X, Y, T, T); for (let k = 0; k < 4; k++) { R(c, '#eecbc0', X, Y + k * 4 + 3, T, 1); R(c, '#f1d3c9', X + (r() * 16 | 0), Y + k * 4, 1, 3) } const q = r(); if (q < .05) { const a = X + 3 + (p() >> 1); R(c, '#e3bdb1', a, Y + 2, 1, 5); R(c, '#e3bdb1', a + 1, Y + 6, 1, 4) } else if (q < .09) { const a = X + p(), b = Y + p(); R(c, '#e9962f', a, b, 2, 1); R(c, '#c9731f', a + 1, b + 1, 1, 1) } }
    else if (t === WATER) { R(c, '#6ec4ea', X, Y, T, T); R(c, '#a6def6', X + p(), Y + p(), 3, 1); R(c, '#58b2dc', X + p(), Y + p(), 4, 1) }
    else {
      R(c, '#bfbcbb', X, Y, T, T); for (let i = 0; i < 3; i++) R(c, '#b3b0af', X + p(), Y + p(), 1, 1); R(c, '#cbc8c7', X + p(), Y + p(), 1, 1)
      const v = VR.includes(x), h = HR.includes(y)
      if (t === CROSS) { for (let i = 1; i < T; i += 4) v ? R(c, '#f6f4f1', X + i, Y + 1, 2, 14) : R(c, '#f6f4f1', X + 1, Y + i, 14, 2) }
      else if (v && !h && (x === 14 || x === 44) && !(at(x, y - 1) === CROSS || at(x, y + 1) === CROSS)) { R(c, '#f3c642', X + 14, Y, 1, T); R(c, '#f3c642', X + 17, Y, 1, T) }
      else if (h && !v && (y === 11 || y === 27) && !(at(x - 1, y) === CROSS || at(x + 1, y) === CROSS)) { R(c, '#f3c642', X, Y + 14, T, 1); R(c, '#f3c642', X, Y + 17, T, 1) }
    }
  }
  for (let y = 0; y < MH; y++) for (let x = 0; x < MW; x++) { // edges: park borders, curbs, pond rim
    const t = g[y * MW + x], X = x * T, Y = y * T
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const n = at(x + dx, y + dy); if (n < 0 || n === t) continue
      const edge = (col: string, inset: number) => dx ? R(c, col, dx > 0 ? X + 15 - inset : X + inset, Y, 1, T) : R(c, col, X, dy > 0 ? Y + 15 - inset : Y + inset, T, 1)
      if (t === GRASS && n !== WATER) { edge('#e9962f', 0); for (let i = 1; i < T; i += 4) dx ? R(c, '#7fbf58', dx > 0 ? X + 13 : X + 1, Y + i, 2, 2) : R(c, '#7fbf58', X + i, dy > 0 ? Y + 13 : Y + 1, 2, 2) }
      else if (t === SAND && n === PAVE) edge('#e9962f', 0)
      else if (t === PAVE && road(n)) { edge('#a3948f', 0); edge('#ffffff', 1) }
      else if (t === WATER) { edge('#3f97c4', 0); edge('#c9ecfa', 1) }
    }
  }
  for (const [x, y] of [[9, 11], [22, 28], [36, 12], [50, 27], [14, 5], [45, 33], [15, 23], [44, 16]]) { disc(c, '#8f8b8a', x * T + 8, y * T + 8, 5); disc(c, '#aaa6a5', x * T + 8, y * T + 8, 4); R(c, '#8f8b8a', x * T + 5, y * T + 6, 7, 1); R(c, '#8f8b8a', x * T + 5, y * T + 9, 7, 1) } // manholes
  for (const cx of [6, 29, 52]) for (const y of HR) R(c, '#f6f4f1', y === 12 || y === 28 ? cx * T - 4 : (cx + 2) * T + 2, y * T + 1, 2, T - 2) // stop lines before the crosswalks
  for (const [s, x, y] of decals) c.drawImage(s, x, y)
  c.fillStyle = 'rgba(75,53,66,.2)'
  for (const o of objs) { const w = Math.min(o.s[0].width - 2, o.w * T + 6), cx = (o.x + o.w / 2) * T, by = (o.y + o.h) * T; if (o.h > 2) c.fillRect(o.x * T + 3, by - 1, o.w * T, 3); else { c.fillRect(cx - w / 2 + 2, by - 4, w - 4, 1); c.fillRect(cx - w / 2, by - 3, w, 2); c.fillRect(cx - w / 2 + 2, by - 1, w - 4, 1) } }
  return { ok, path, near, ground, objs, g }
}

/* ---------- the running game ---------- */
type Walker = { x: number; y: number; dir: number; path: number[][]; t: number; rest: number; speed: number; spr: (dir: number, f: number) => Cv; kind: 'me' | 'person' | 'glint' | 'dog'; wait?: boolean }
const FLAG_IDS = ['thailand', 'vietnam', 'azerbaijan', 'india', 'russia']
const CHAT = {
  person: ['Lovely day for a walk.', 'The flags are west, past the crosswalk.', 'Wait for the green light. Drivers here shout.', 'The dog loves snacks. Just saying.', 'LinkedIn is the blue tower to the east.', 'The post office up north takes project briefs.', 'Nice hoodie.', 'Five flags so far. I wonder where he goes next.', 'The fountain is my favourite spot.'],
  glint: ['I am Glint. I live on this page.', 'Psst. Keep tapping me on the page above.', 'Just out for a float.', 'Beep.'],
}
const BF: [number, number, string][] = [[6, 17.5, '#fff'], [8, 23, '#ffd257'], [28, 17, '#f58ac0'], [33, 21, '#fff'], [52, 23.5, '#ffd257'], [6, 31, '#f58ac0'], [30, 1, '#fff'], [40, 37, '#ffd257']]
export function createGame(cv: Cv, labels: HTMLElement, hooks: { say: (s: Spot | null) => void; moved: () => void; muted: () => boolean; stamps: (n: number) => void }) {
  const ctx = cv.getContext('2d')!; cv.width = VW; cv.height = VH; ctx.imageSmoothingEnabled = false
  const W = makeTown(), PX = MW * T, PY = MH * T
  const walker = (x: number, y: number, speed: number, spr: Walker['spr'], kind: Walker['kind'] = 'person'): Walker => ({ x, y, dir: 0, path: [], t: 0, rest: 400 + Math.random() * 3000, speed, spr, kind })
  const me = walker(29, 19, 5.5, (d, f) => (sheet ? kperson(2, d, f, true) : person(ME, 'me', d, f)), 'me')
  if (import.meta.env.DEV) for (const sp of SPOTS) console.assert(!!W.path(29, 19, sp.x, sp.y), `footer game: cannot walk to ${sp.id}`) // self-check: every story stop is reachable
  const spawn = (i: number) => W.near(3 + (i * 13) % (MW - 6), [10, 19, 29, 22, 13, 35][i % 6])!
  const dogW = (() => { const p = W.near(27, 20)!; return walker(p[0], p[1], 3.4, dog, 'dog') })() // the dog starts in the plaza, close to the player
  const npcs: Walker[] = [
    ...LOOKS.map((l, i) => { const p = spawn(i); return walker(p[0], p[1], 2 + (i % 3) * .5, (d, f) => (sheet ? kperson([0, 1, 3, 4, 5, 2][i % 6], d, f) : person(l, 'n' + i, d, f))) }),
    ...['#8fc4f7', '#f7b23b', '#58c98f', '#f58ac0'].map((h, i) => { const p = spawn(i + 9); return walker(p[0], p[1], 2.2, (d, f) => glint(h, d, f), 'glint') }),
    dogW,
  ]
  const cars = [[11, -1, '#e0564a', 60], [12, 1, '#4f90d6', 300], [27, -1, '#f7b23b', 700], [28, 1, '#58c98f', 120], [12, 1, '#f4f2ee', 760], [27, -1, '#8f6ff0', 260]].map(([row, dir, col, x], i) => ({ row: row as number, dir: dir as number, x: x as number, v: 0, shout: 0, s: sheet ? tl([393, 447, 453][i % 3], 2, 2, (dir as number) < 0) : car(col as string, dir as number) }))
  const birds = Array.from({ length: 7 }, (_, i) => ({ x: (24 + i * 1.7) * T, y: (15.5 + (i * 37 % 9)) * T, fly: 0, t: i * 300 }))
  const clouds = [{ x: 80, y: 120, r: 46 }, { x: 520, y: 380, r: 60 }, { x: 800, y: 200, r: 38 }]
  // things to do at props: sit on a bench, buy a snack at the cart, wish at the fountain, coffee at a table, browse a market stand
  type Act = { x: number; y: number; kind: 'sit' | 'snack' | 'wish' | 'coffee' | 'shop'; o: Obj }
  const kindOf = (o: Obj): Act['kind'] | null => { const s = o.s[0]; return s === bench() || (sheet && s === tl(381)) ? 'sit' : s === cart() ? 'snack' : s === fountain(0) ? 'wish' : s === table('#f0635a') || s === table('#4f90d6') ? 'coffee' : sheet && [276, 277, 301, 304].some(i => s === tl(i)) ? 'shop' : null }
  const acts: Act[] = W.objs.flatMap(o => { const kind = kindOf(o); return kind ? [{ x: o.x + (o.w - 1) / 2, y: o.y + o.h - 1, kind, o }] : [] })
  const LABEL = { sit: 'Sit', snack: 'Buy a snack', wish: 'Make a wish', coffee: 'Coffee break', shop: 'Browse' }
  const tip = document.createElement('span'); tip.className = 'fa-tip'; tip.hidden = true; labels.append(tip)
  let sitting = false, seat = [0, 0], sat = 0
  const hearts: { x: number; y: number; t: number }[] = []
  const got = new Set<string>()
  let time = 0, hx = 0, hy = 0, target: Walker | null = null, follow = 0, fed = 0, chat = 0
  let audio: AudioContext | null = null
  const beep = (f: number, d: number, v = .035) => { if (hooks.muted()) return; audio ||= new AudioContext(); const o = audio.createOscillator(), gn = audio.createGain(); o.type = 'square'; o.frequency.value = f; gn.gain.value = v; gn.gain.exponentialRampToValueAtTime(.0001, audio.currentTime + d); o.connect(gn).connect(audio.destination); o.start(); o.stop(audio.currentTime + d) }
  const tags = W.objs.filter(o => o.label).map(o => { const el = document.createElement('span'); el.className = `fa-tag fa-tag-${o.tag}`; el.textContent = o.label!; labels.append(el); const by = (o.y + o.h) * T; return { el, wx: (o.x + o.w / 2) * T, wy: o.under ? by + 15 : by - o.s[0].height - 1 } })
  // speech bubbles: small HTML notes that follow a person, the dog or a car for a few seconds
  let bubs: { el: HTMLElement; at: () => number[]; until: number }[] = []
  const bubble = (text: string, at: () => number[], ms = 2600, cls = '') => { const el = document.createElement('span'); el.className = `fa-bub ${cls}`; el.textContent = text; labels.append(el); bubs.push({ el, at, until: time + ms }) }
  const over = (w: Walker) => () => [w.x * T + 8, w.y * T - 7]
  const dist = (w: Walker) => Math.hypot(w.x - me.x, w.y - me.y)
  const cam = () => [Math.max(0, Math.min(PX - VW, me.x * T + 8 - VW / 2)), Math.max(0, Math.min(PY - VH, me.y * T + 8 - VH / 2))]
  const fit = () => { const r = cv.getBoundingClientRect(), s = Math.max(r.width / VW, r.height / VH); return { r, s, ox: (r.width - VW * s) / 2, oy: (r.height - VH * s) / 2 } } // the canvas is shown with object-fit: cover
  /** The lights: cars on the two main streets have green for 7.5s, then people get 4.5s to cross. */
  const carsGo = () => time % 12000 < 7500
  const facing = (dx: number, dy: number, w: Walker) => (Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? 1 : 2) : w.kind === 'dog' ? w.dir || 1 : dy < 0 ? 3 : 0)

  const walk = (w: Walker, dt: number) => { // true on the frame he arrives
    if (!w.path.length) return false
    const [tx, ty] = w.path[0], dx = tx - w.x, dy = ty - w.y, d = Math.hypot(dx, dy), st = w.speed * dt / 1000
    w.dir = facing(dx, dy, w)
    w.wait = w !== me && d > .95 && HR.includes(ty) && !HR.includes(Math.round(w.y)) && carsGo() // townsfolk wait at the curb for the walk light; the player may jaywalk
    if (w.wait) return false
    w.t += dt
    if (d <= st) { w.x = tx; w.y = ty; w.path.shift(); if (w === me) beep(180, .04); return !w.path.length }
    w.x += dx / d * st; w.y += dy / d * st; return false
  }
  const arrive = (sp: Spot) => {
    beep(660, .08); setTimeout(() => beep(880, .12), 80); hooks.say(sp)
    if (FLAG_IDS.includes(sp.id) && !got.has(sp.id)) { got.add(sp.id); hooks.stamps(got.size); if (got.size === 5) { bubble('Passport full! Five of five.', over(me), 3600); [523, 659, 784, 1047].forEach((f, i) => setTimeout(() => beep(f, .14), 200 + i * 130)) } }
  }
  const meet = (n: Walker) => { // talk to a person, or feed the dog
    n.path = []; n.rest = 3600; n.dir = facing(me.x - n.x, me.y - n.y, n); me.dir = facing(n.x - me.x, n.y - me.y, me)
    if (n.kind === 'dog') {
      fed++; follow = time + 20000; n.speed = 5; for (let i = 0; i < 3; i++) hearts.push({ x: n.x * T + 2 + i * 4, y: n.y * T + 2, t: -i * 260 })
      bubble(fed === 1 ? 'Woof! He ate the snack. Now he follows you.' : 'Woof woof!', over(n), 3000); beep(520, .06); setTimeout(() => beep(700, .08), 90)
    } else { const lines = CHAT[n.kind === 'glint' ? 'glint' : 'person']; bubble(lines[chat++ % lines.length], over(n), 3400); beep(440, .05) }
  }
  const stand = () => { if (sitting) { sitting = false; me.x = seat[0]; me.y = seat[1] } }
  const use = (a: Act) => {
    if (a.kind === 'sit') { seat = [me.x, me.y]; sitting = true; me.path = []; me.x = a.x; me.y = a.o.y - .12; me.dir = 0; bubble(['Ahh. Nice view.', 'A minute off the feet.', 'Good spot to watch the town.'][sat++ % 3], over(me), 2600); beep(330, .08) }
    else if (a.kind === 'snack') { bubble('One snack, please!', over(me), 1300); beep(500, .05); setTimeout(() => { hearts.push({ x: me.x * T + 5, y: me.y * T - 4, t: 1 }); bubble('Yum. Still warm.', over(me), 2200); beep(700, .08) }, 1400) }
    else if (a.kind === 'wish') { bubble('Plink. Wish made.', over(me), 2400); beep(1300, .05); setTimeout(() => beep(1700, .1), 70) }
    else { bubble(a.kind === 'coffee' ? 'A quick coffee break.' : 'Just looking, thanks.', over(me), 2400); beep(420, .06) }
  }
  /** What the A button would do right now, nearest first: a person or the dog, then a prop, then a sign. */
  const aim = (): { label: string; run: () => void } | null => {
    if (sitting) return null
    const n = npcs.filter(n => dist(n) < 2.1).sort((a, b) => dist(a) - dist(b))[0]; if (n) return { label: n.kind === 'dog' ? 'Feed' : 'Talk', run: () => meet(n) }
    const d = (q: { x: number; y: number }) => Math.hypot(q.x - me.x, q.y - me.y)
    const a = acts.filter(q => d(q) < 1.9).sort((p, q) => d(p) - d(q))[0]; if (a) return { label: LABEL[a.kind], run: () => use(a) }
    const sp = SPOTS.filter(q => d(q) < 1.9).sort((p, q) => d(p) - d(q))[0]; return sp ? { label: 'Read', run: () => arrive(sp) } : null
  }
  const draw = () => {
    const [cx, cy] = cam(), ox = -Math.round(cx), oy = -Math.round(cy), fr = Math.floor(time / 450), go = carsGo()
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.drawImage(W.ground, -ox, -oy, VW, VH, 0, 0, VW, VH); ctx.setTransform(1, 0, 0, 1, ox, oy)
    // on the pond: glints on the water and two ducks
    for (let i = 0; i < 4; i++) { const k = (fr + i * 3) % 7; R(ctx, '#eaf8fe', 70 + ((k * 37 + i * 29) % 84), 516 + ((k * 13 + i * 17) % 40), 2, 1) }
    for (let i = 0; i < 2; i++) { const a = time / 2600 + i * 2.4, x = Math.round((6.2 + Math.sin(a) * 1.9) * T), y = Math.round((32.4 + i * .9 + Math.sin(a * 2) * .15) * T); R(ctx, '#a6def6', x - 1, y + 7, 11, 1); ctx.drawImage(duck(Math.cos(a) > 0 ? 1 : 0), x, y) }
    const things: [number, Cv, number, number][] = []
    for (const o of W.objs) { const s = o.sync ? o.s[go ? 1 : 0] : o.s[fr % o.s.length], x = (o.x + o.w / 2) * T - s.width / 2, by = (o.y + o.h) * T; if (x > cx + VW || x + s.width < cx || by < cy || by - s.height > cy + VH) continue; things.push([by, s, Math.round(x), by - s.height]) }
    for (const w of [...npcs, me]) { const s = w.spr(w.dir, w.path.length && !w.wait ? 1 + (Math.floor(w.t / 140) % 2) : 0), by = Math.round(w.y * T + 15); things.push([by + (w === me && sitting ? 8 : 0), s, Math.round(w.x * T + 8 - s.width / 2), by - s.height + 1]) }
    for (const k of cars) { const by = (k.row + 1) * T - 1; things.push([by, k.s, Math.round(k.x), by - k.s.height]) }
    for (const b of birds) { const s = bird(b.fly ? 2 + (Math.floor(time / 90) % 2) : Math.floor((time + b.t) / 600) % 3 === 0 ? 1 : 0); things.push([b.fly ? 1e9 : b.y + 5, s, Math.round(b.x), Math.round(b.y)]) }
    things.sort((a, b) => a[0] - b[0]); for (const t of things) ctx.drawImage(t[1], t[2], t[3])
    // small life on top: steam from the food cart, butterflies, hearts from a fed dog
    for (let i = 0; i < 3; i++) { const p = (time / 1500 + i / 3) % 1; ctx.globalAlpha = .6 * (1 - p); R(ctx, '#fff', 414 + Math.round(Math.sin(p * 6 + i) * 2), 192 - Math.round(p * 12), 2, 2) } ctx.globalAlpha = 1
    BF.forEach(([bx, by, col], i) => { const a = time / 1400 + i * 1.7, x = Math.round(bx * T + Math.sin(a) * 22 + Math.sin(a * 2.3) * 6), y = Math.round(by * T + Math.cos(a * .8) * 12), open = Math.floor(time / 130 + i) % 2; R(ctx, col, x - (open ? 2 : 1), y, open ? 2 : 1, 2); R(ctx, col, x + 1, y, open ? 2 : 1, 2); R(ctx, '#4b3542', x, y, 1, 2) })
    for (const h of hearts) if (h.t > 0) ctx.drawImage(heart(), Math.round(h.x), Math.round(h.y - h.t / 45))
    ctx.fillStyle = 'rgba(70,50,110,.05)'; for (const k of clouds) for (let y = -k.r >> 1; y <= k.r >> 1; y++) { const w = Math.floor(Math.sqrt(1 - (y / (k.r / 2)) ** 2) * k.r); ctx.fillRect(Math.round(k.x) - w, Math.round(k.y) + y, w * 2, 1) }
    const { s, ox: fx, oy: fy, r } = fit()
    for (const t of tags) { const X = (t.wx + ox) * s + fx, Y = (t.wy + oy) * s + fy; t.el.style.transform = `translate(${X}px, ${Y}px) translate(-50%, -100%)`; t.el.hidden = X < -40 || X > r.width + 40 || Y < 0 || Y > r.height + 30 }
    const a = me.path.length ? null : sitting ? { label: 'D-pad to stand up' } : aim() // the prompt over the player: what A does here
    tip.hidden = !a; if (a) { tip.textContent = sitting ? a.label : `A · ${a.label}`; tip.style.transform = `translate(${(me.x * T + 8 + ox) * s + fx}px, ${(me.y * T - 8 + oy) * s + fy}px) translate(-50%, -100%)` }
    for (const b of bubs) { const [wx, wy] = b.at(), X = Math.max(60, Math.min(r.width - 60, (wx + ox) * s + fx)), Y = Math.max(34, (wy + oy) * s + fy); b.el.style.transform = `translate(${X}px, ${Y}px) translate(-50%, -100%)` }
  }
  let raf = 0, last = 0, on = false
  const frame = (now: number) => {
    raf = 0; const dt = Math.max(0, Math.min(now - last, 60)); last = now; time += dt // never negative: the first frame's clock can sit just before run()'s
    const arrived = walk(me, dt)
    if ((hx || hy) && !me.path.length) { // a held direction: step tile by tile, or just turn when the way is shut
      stand(); const nx = Math.round(me.x) + hx, ny = Math.round(me.y) + hy; me.dir = hx > 0 ? 1 : hx < 0 ? 2 : hy < 0 ? 3 : 0
      if (W.ok(nx, ny)) { me.path = [[nx, ny]]; target = null; hooks.say(null); hooks.moved() }
    }
    if (arrived && !me.path.length) { if (target) { const n = target; target = null; if (dist(n) < 2.4) meet(n) } else { const sp = SPOTS.find(q => Math.abs(q.x - me.x) + Math.abs(q.y - me.y) < .5); if (sp) arrive(sp) } }
    if (follow && follow < time) { follow = 0; dogW.speed = 3.4 }
    for (const n of npcs) {
      if (n.path.length) { if (walk(n, dt)) n.rest = n === dogW && follow ? 0 : 1200 + Math.random() * 4000 }
      else if (n === dogW && follow && n.rest < 3000) { if (dist(n) > 1.7) n.path = (W.path(Math.round(n.x), Math.round(n.y), Math.round(me.x), Math.round(me.y)) || []).slice(0, -1) } // a fed dog trots after the player
      else if ((n.rest -= dt) < 0) { const to = W.near(Math.round(n.x) + ((Math.random() * 24) | 0) - 12, Math.round(n.y) + ((Math.random() * 20) | 0) - 10); n.path = (to && W.path(Math.round(n.x), Math.round(n.y), to[0], to[1])) || []; n.rest = 800 }
    }
    const go = carsGo()
    for (const k of cars) { // cars stop at the line on red, and for anyone on the road ahead. If that is the player on their green, the driver shouts
      const front = k.dir > 0 ? k.x + 32 : k.x, top = k.row - (k.row === 12 || k.row === 28 ? 1 : 0)
      const ahead = (w: Walker) => { const wy = Math.round(w.y), wx = w.x * T + 8, a = (wx - front) * k.dir; return (wy === top || wy === top + 1) && a > -4 && a < 30 }
      const line = !go && [6, 29, 52].some(c => { const a = k.dir > 0 ? c * T - 3 - front : front - ((c + 2) * T + 3); return a >= 0 && a < 14 })
      const wait = line || ahead(me) || npcs.some(ahead) || cars.some(o => o !== k && o.row === k.row && (o.x - k.x) * k.dir > 0 && (o.x - k.x) * k.dir < 46)
      if (go && ahead(me) && time > k.shout) { k.shout = time + 5000; bubble(['Hey! The light is green!', 'Wait for the walk light, friend!', 'Beep beep! My green, not yours!'][(Math.random() * 3) | 0], () => [k.x + 16, (k.row + 1) * T - 30], 2400, 'fa-bub-car'); beep(233, .16, .05); setTimeout(() => beep(233, .28, .05), 220) }
      k.v += ((wait ? 0 : 46) - k.v) * Math.min(1, dt / 220); k.x += k.v * k.dir * dt / 1000; if (k.x > PX + 40) k.x = -40; if (k.x < -40) k.x = PX + 40
    }
    for (const b of birds) { if (b.fly) { b.x += 55 * dt / 1000; b.y -= 70 * dt / 1000; if ((b.fly -= dt) <= 0) { b.fly = 0; const p = W.near(23 + (Math.random() * 14 | 0), 15 + (Math.random() * 10 | 0))!; b.x = p[0] * T + 5; b.y = p[1] * T + 6 } } else if (Math.hypot(b.x - me.x * T - 8, b.y - me.y * T - 8) < 22) { b.fly = 2600; beep(1200, .03, .015) } }
    for (const k of clouds) { k.x += 5 * dt / 1000; if (k.x - k.r > PX) k.x = -k.r }
    for (const h of hearts) h.t += dt; while (hearts.length && hearts[0].t > 1300) hearts.shift()
    if (bubs.some(b => b.until < time)) bubs = bubs.filter(b => b.until >= time || (b.el.remove(), false))
    draw(); if (on) raf = requestAnimationFrame(frame)
  }
  const goTo = (tx: number, ty: number, sp?: Spot) => {
    const to = sp ? [sp.x, sp.y] : W.near(tx, ty); if (!to) return
    stand()
    const sx = me.path.length ? me.path[0][0] : Math.round(me.x), sy = me.path.length ? me.path[0][1] : Math.round(me.y), p = W.path(sx, sy, to[0], to[1]); if (!p) return
    target = null; me.path = me.path.length ? [me.path[0], ...p] : p; hooks.say(null); hooks.moved(); if (!p.length && sp) arrive(sp)
  }
  draw()
  if (import.meta.env.DEV) (window as unknown as { faLook: (x: number, y: number) => void }).faLook = (x, y) => { me.x = x; me.y = y; me.path = []; draw() } // dev only: jump the camera to check the art
  return {
    tap: (clientX: number, clientY: number) => {
      const { r, s, ox, oy } = fit(), [cx, cy] = cam(), wx = (clientX - r.left - ox) / s + cx, wy = (clientY - r.top - oy) / s + cy
      const n = npcs.find(n => Math.abs(n.x * T + 8 - wx) < 10 && wy > n.y * T - 8 && wy < n.y * T + 18)
      if (n) { // tap a person or the dog: walk up, then talk or feed
        n.path = []; n.rest = 9000
        const side = [[0, 1], [1, 0], [-1, 0], [0, -1]].map(([dx, dy]) => [Math.round(n.x) + dx, Math.round(n.y) + dy]).find(([x, y]) => W.ok(x, y)) || [Math.round(n.x), Math.round(n.y)]
        goTo(side[0], side[1]); if (me.path.length) target = n; else meet(n); return
      }
      const hit = W.objs.find(o => { if (!o.id) return false; const sw = o.s[0].width, x = (o.x + o.w / 2) * T - sw / 2, by = (o.y + o.h) * T; return wx >= x - 6 && wx <= x + sw + 6 && wy >= by - o.s[0].height - 14 && wy <= by + (o.under ? 16 : 2) })
      goTo(Math.floor(wx / T), Math.floor(wy / T), hit && SPOTS.find(q => q.id === hit.id))
    },
    /** D-pad and arrow keys: walk while a direction is held. (0, 0) = released. */
    hold: (dx: number, dy: number) => { hx = dx; hy = dy },
    /** The A button: talk to the nearest person, feed the dog, or read the sign you are standing at. */
    act: () => {
      const a = aim(); if (a) return a.run(); if (sitting) return
      bubble('Nobody close by.', over(me), 1500); beep(160, .06)
    },
    /** The B button: whistle, and the dog comes to you. */
    whistle: () => { bubble('Fweet!', over(me), 1200); beep(1400, .08); setTimeout(() => beep(1800, .12), 90); follow = Math.max(follow, time + 12000); dogW.speed = 5; dogW.rest = 0; dogW.path = dogW.path.slice(0, 1) },
    run: (v: boolean) => { on = v; if (!v) hx = hy = 0; if (v && !raf) { last = performance.now(); raf = requestAnimationFrame(frame) } },
    still: () => cv.toDataURL(),
    destroy: () => { on = false; cancelAnimationFrame(raf); tags.forEach(t => t.el.remove()); tip.remove(); bubs.forEach(b => b.el.remove()); audio?.close() },
  }
}
