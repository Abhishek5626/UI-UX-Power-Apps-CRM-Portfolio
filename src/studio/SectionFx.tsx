import { useEffect } from 'react'

// One calm haze per plain section, made of the quiet parts of the work section's aurora: a soft glow, four layered veils with
// slowly drifting edges, a faint lit rim on each, colour that changes with depth. No rays. Each section rests it on a different edge:
//   0 hero  hangs from the top     1 services  drifts in from the top left corner     2 how I work  rises behind the terminal     3 about  along the bottom
type Fx = { sel: string; k: number; amp: number; at: (host: Element) => number }
// 23 Dec: the user chose plain washes for hero, services and how I work; only About keeps its haze (effect 3). The shader still holds 0 to 2 in case one comes back.
const TARGETS: Fx[] = [
  { sel: '.sv.ab', k: 3, amp: .8, at: () => 0 },
]
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision highp float;
uniform vec2 uR; uniform float uT, uS, uK, uY, uU, uAmp, uIn, uD;
float hash(float n) { return fract(sin(n) * 43758.5453); }
float qn(float x) { float i = floor(x), f = fract(x); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(hash(i), hash(i + 1.), f); }
float f1(float x) { return qn(x) * .5 + qn(x * 2.1 + 3.) * .3 + qn(x * 4.3 + 7.) * .2; }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
float fb(vec2 p) { return n2(p) * .5 + n2(p * 2.03 + 7.) * .3 + n2(p * 4.1 + 13.) * .2; }
void main() {
  vec2 px = vec2(gl_FragCoord.x, uR.y * uS - gl_FragCoord.y) / uS;        // CSS px from the top left
  float t = uT, H = uR.y, x = px.x, e = H - px.y, sc = uU;                 // e = distance from the edge the haze rests on
  vec3 glow = vec3(1., .72, .6), far = vec3(.72, .6, 1.), near = vec3(.35, .75, .98);
  if (uK < .5) { e = px.y; glow = vec3(1., .76, .86); far = vec3(.74, .62, 1.); near = vec3(1., .62, .86); }                       // hangs from the top
  else if (uK < 1.5) { e = px.x * .5 + px.y * .866; x = px.x * .866 - px.y * .5; sc = uU * 1.5; glow = vec3(.82, .86, 1.); far = vec3(.68, .6, 1.); near = vec3(.42, .68, 1.); } // drifts in from the top left corner
  else if (uK < 2.5) { e = uY - px.y; glow = vec3(1., .78, .62); far = vec3(1., .58, .8); near = vec3(1., .68, .5); }             // rises from behind the terminal
  e /= mix(.3, 1., uIn);                                                    // intro: the haze grows out of its edge
  float a = .5 * exp(-max(e, 0.) / (260. * sc)); vec3 c = glow;
  for (int i = 0; i < 4; i++) {
    float fi = float(i), xx = x / (sc * (520. - fi * 90.)) + fi * 7.3 + uK * 11. + t * .012 * (fi + 1.) * (mod(fi, 2.) < .5 ? 1. : -1.);
    float dy = sc * (230. - fi * 55.) + sc * 90. * (f1(xx * 2.) - .5) * 2. - e;   // > 0 inside the band
    float la = smoothstep(0., sc * (70. - fi * 8.), dy) * (.3 + fi * .06) * (.8 + .3 * n2(vec2(x / (140. * sc) + t * .03 * (fi + 1.), e / (40. * sc) + fi * 3.)));
    if (uK < 2.5) { float r2 = qn(xx * 9. + t * .04), r3 = qn(xx * 31. - t * .06); la *= .72 + .4 * r2 * r2 + .3 * r3 * r3 * r3; } // soft aurora rays running through the veil
    la += exp(-abs(dy - sc * 12.) / (sc * 14.)) * .22;                     // the edge of each band catches the light
    la = clamp(la, 0., 1.);
    vec3 lc = mix(far, near, fi / 3.);
    c = mix(c, lc, la / (la + a * (1. - la) + 1e-4)); a = la + a * (1. - la);
  }
  if (uK > 1.5 && uK < 2.5) a *= exp(min(e, 0.) / (140. * sc));            // fades out under the terminal
  a = a * uAmp * smoothstep(0., .5, uIn) + (h2(gl_FragCoord.xy) - .5) / 128.;                        // dither: no banding in the soft falloff
  a = clamp(a, 0., 1.) * mix(1., .32, uD);                                  // dark theme: the same haze as a dim glow
  gl_FragColor = vec4(c * a, a);
}`

// The user's picks from the background board (public/studio/bg-lab-2.html), one per plain section, no two neighbours alike:
// hero E1 dawn, Services K4 tall waves, How I Work E3 higher sun, Testimonials K3 warm mist, Contact K5 crossing layers. (K1 is mode 2, unused: five sections, six picks.)
const BG: [string, number][] = [['.hs', 0], ['.sv.sf', 4], ['.sv:not(.sf):not(.pr):not(.ab):not(.tm):not(.ct)', 1], ['.sv.tm', 3], ['.sv.ct', 5]]
const BG_FS = `precision highp float; uniform vec2 r; uniform float t, k;
float h(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * n(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
const vec3 V = vec3(.49, .36, 1.), B = vec3(.56, .75, 1.), P = vec3(1., .79, .66), M = vec3(.6, .9, .85);
vec3 dawnV(vec2 uv, vec2 p, vec3 bg, vec3 c1, vec3 c2, float cy, float ring, float rays){ vec2 c0 = vec2(sin(t * .12) * .25, cy + sin(t * .17) * .06); vec2 v = p - c0; float d = length(v) + (fbm(p * 2. + t * .08) - .5) * .12;
  float glow = exp(-d * 1.8) * k; float a = atan(v.y, v.x); float ry = pow(n(vec2(a * 5. + t * .15, 1.)), 2.) * rays; return mix(bg, mix(c1, c2, smoothstep(.2, 1.2, d)), glow * (.7 + ry) + (sin(d * 14. - t * .9) * .5 + .5) * glow * ring); }
vec3 mistV(vec2 uv, vec2 p, vec3 bg, vec3 c1, vec3 c2, float nl, float sp, float amp, float alt){ vec3 col = bg; for (int i = 0; i < 6; i++) { float fi = nl - 1. - float(i); if (fi < 0.) break; float dir = mix(1., mod(fi, 2.) * 2. - 1., alt);
  float y = uv.y - (.12 + fi * .7 / nl) * k - sin(t * (.18 + fi * .05) + fi * 1.7) * .025 - (fbm(vec2(p.x * (1. + fi * .4) + dir * t * sp * (fi + 1.), fi * 3. + t * .04)) - .5) * amp;
  col = mix(col, mix(mix(c1, c2, fi / nl), vec3(1.), .55 + .08 * fi), smoothstep(.03, -.03, y) * .62); } return col; }
uniform float m, d; // d: 1 in the dark theme
void main(){ vec2 uv = gl_FragCoord.xy / r; vec2 p = (uv - .5) * vec2(r.x / r.y, 1.); vec3 bg = mix(vec3(.985, .98, 1.), vec3(.94, .95, 1.), uv.y); vec3 col = bg;
  if (m < .5) col = dawnV(uv, p, bg, P, V, -.75, .2, 0.);
  else if (m < 1.5) col = dawnV(uv, p, bg, P, V, -.45, .2, 0.);
  else if (m < 2.5) col = mistV(uv, p, bg, B, V, 4., .09, .3, 0.);
  else if (m < 3.5) col = mistV(uv, p, bg, P, V, 4., .09, .3, 0.);
  else if (m < 4.5) col = mistV(uv, p, bg, B, V, 4., .045, .55, 0.);
  else col = mistV(uv, p, bg, B, V, 4., .09, .3, 1.);
  if (d > .5) { vec3 nb = mix(vec3(.066, .06, .1), vec3(.05, .046, .075), uv.y); float amt = clamp(length(bg - col) * 2.2, 0., 1.); // dark: the same shapes as deep colour on a violet-black floor
    vec3 deep = mix(vec3(dot(col, vec3(.333))), col, 2.4) * vec3(.3, .27, .46); col = mix(nb, deep, amt * .85); }
  col += (h(gl_FragCoord.xy + fract(t)) - .5) * .012; gl_FragColor = vec4(col, 1.); }`

export function SectionFx() {
  useEffect(() => { // faint drifting colour in the sections with no background of their own (CSS only: .st-blob in studio-system.css)
    const made = ['.st-frame .hs', '.st-frame .sv.sf', '.st-frame .sv:not(.sf):not(.pr):not(.ab):not(.tm):not(.ct)', '.st-frame .sv.tm', '.st-frame .sv.ct'].flatMap((q, k) => {
      const host = document.querySelector(q); if (!host) return []
      const el = document.createElement('i'); el.className = 'st-blob'; el.setAttribute('aria-hidden', 'true'); el.style.setProperty('--k', String(k))
      if (k === 4) el.innerHTML = '<b class="st-beam"></b><b class="st-beam"></b><b class="st-beam"></b>' // from the old wiza.co: light beams, on Contact only (the user's pick; the squares grid and card shimmer were rejected)
      host.prepend(el); return [el]
    })
    return () => made.forEach(el => el.remove())
  }, [])
  useEffect(() => { // the embedded work section has its own light and dark looks, picked by its URL hash (it listens for hashchange, so no reload)
    const root = document.documentElement, sync = () => { const f = document.querySelector<HTMLIFrameElement>('.st-frame iframe.st-work'); if (f) f.src = f.src.replace(/#silk-\w+$/, `#silk-${root.dataset.theme === 'dark' ? 'dark' : 'light'}`) }
    sync(); const mo = new MutationObserver(sync); mo.observe(root, { attributes: true, attributeFilter: ['data-theme'] })
    return () => mo.disconnect()
  }, [])
  useEffect(() => { // the picked gradient backgrounds. One WebGL context draws every visible section in turn and copies it to that section's 2D canvas: phones allow only a few contexts.
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const glc = document.createElement('canvas'), gl = glc.getContext('webgl', { alpha: false, antialias: false }); if (!gl) return
    const sh = (type: number, src: string) => { const x = gl.createShader(type)!; gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) console.warn('SectionFx bg', gl.getShaderInfoLog(x)); return x }
    const pr = gl.createProgram()!; gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, BG_FS)); gl.bindAttribLocation(pr, 0, 'p'); gl.linkProgram(pr)
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return
    gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    const U = (n: string) => gl.getUniformLocation(pr, n), uR = U('r'), uT = U('t'), uK = U('k'), uM = U('m'), uD = U('d')
    const items = BG.flatMap(([q, m]) => {
      const host = document.querySelector(`.st-frame ${q}`), cv = document.createElement('canvas'), ctx = cv.getContext('2d'); if (!host || !ctx) return []
      cv.className = 'st-bg'; cv.setAttribute('aria-hidden', 'true'); host.prepend(cv); return [{ cv, ctx, m, on: false, t0: 0, cw: 0, ch: 0 }]
    })
    let raf = 0
    // Sizes come from a ResizeObserver: reading clientWidth in the frame loop forced a restyle per canvas per frame.
    const ro = new ResizeObserver(es => { es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) { it.cw = e.contentRect.width; it.ch = e.contentRect.height } }); if (!raf) raf = requestAnimationFrame(frame) })
    items.forEach(it => ro.observe(it.cv))
    const frame = (now: number) => {
      raf = 0; let any = false
      for (const it of items) {
        if (!it.on) continue
        any = true
        const w = Math.max(2, Math.round(it.cw / 2)), h = Math.max(2, Math.round(it.ch / 2)) // half the CSS pixels: these are soft gradients
        if (it.cv.width !== w || it.cv.height !== h) { it.cv.width = w; it.cv.height = h }
        if (glc.width < w || glc.height < h) { glc.width = Math.max(glc.width, w); glc.height = Math.max(glc.height, h) }
        const k = still ? 1 : Math.min(1, (now - it.t0) / 1800)
        gl.viewport(0, 0, w, h); gl.uniform2f(uR, w, h); gl.uniform1f(uT, still ? 20 : now / 1000 * 1.3 /* user, 24 Dec: 2.5 was too fast */); gl.uniform1f(uK, k * k * (3 - 2 * k)); gl.uniform1f(uM, it.m); gl.uniform1f(uD, document.documentElement.dataset.theme === 'dark' ? 1 : 0)
        gl.drawArrays(gl.TRIANGLES, 0, 3); it.ctx.drawImage(glc, 0, glc.height - h, w, h, 0, 0, w, h)
      }
      if (any && !still) raf = requestAnimationFrame(frame)
    }
    const io = new IntersectionObserver(es => { es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) { it.on = e.isIntersecting; if (it.on && !it.t0) it.t0 = performance.now() } }); if (!raf) raf = requestAnimationFrame(frame) })
    items.forEach(it => io.observe(it.cv))
    const mo = new MutationObserver(() => { if (!raf) raf = requestAnimationFrame(frame) }); mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }) // theme switch: redraw even when the loop is resting
    return () => { mo.disconnect(); io.disconnect(); ro.disconnect(); cancelAnimationFrame(raf); items.forEach(it => it.cv.remove()) }
  }, [])
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const S = .5 // the haze is soft: a quarter of the CSS pixels is enough, and it is what keeps scrolling smooth
    type Item = { fx: Fx; host: Element; cv: HTMLCanvasElement; gl: WebGLRenderingContext; u: Record<string, WebGLUniformLocation | null>; on: boolean; w: number; h: number; y: number; t0: number }
    const items: Item[] = []
    const draw = (it: Item, now: number) => {
      const { gl, u } = it
      gl.uniform2f(u.uR, it.w, it.h); gl.uniform1f(u.uT, still ? 20 : now / 1000); gl.uniform1f(u.uY, it.y); gl.uniform1f(u.uD, document.documentElement.dataset.theme === 'dark' ? 1 : 0); const k = still ? 1 : it.t0 ? Math.min(1, (now - it.t0) / 2400) : 0; gl.uniform1f(u.uIn, 1 - (1 - k) ** 3); gl.uniform1f(u.uU, it.w < 700 ? 1 : 1.5)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    const io = new IntersectionObserver(es => es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) { it.on = e.isIntersecting; if (!it.t0 && e.intersectionRect.height > 160) it.t0 = performance.now() } }), { threshold: [0, .1, .2, .3, .5] }) // the intro starts once a good strip of the section is on screen
    const ro = new ResizeObserver(es => es.forEach(e => {
      const it = items.find(i => i.cv === e.target); if (!it) return
      it.w = e.contentRect.width; it.h = e.contentRect.height; it.y = it.fx.at(it.host); it.cv.width = Math.max(1, Math.round(it.w * S)); it.cv.height = Math.max(1, Math.round(it.h * S))
      it.gl.viewport(0, 0, it.cv.width, it.cv.height); draw(it, performance.now())
    }))
    for (const fx of TARGETS) {
      const host = document.querySelector(`.st-frame ${fx.sel}`); if (!host) continue
      const cv = document.createElement('canvas'); cv.className = 'st-fx'; cv.setAttribute('aria-hidden', 'true')
      const gl = cv.getContext('webgl', { alpha: true, antialias: false }); if (!gl) continue
      const sh = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) console.warn('SectionFx shader', gl.getShaderInfoLog(s)); return s }
      const pr = gl.createProgram()!; gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr)
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) continue
      gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
      const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
      const u: Item['u'] = {}; for (const n of ['uR', 'uT', 'uS', 'uK', 'uY', 'uU', 'uAmp', 'uIn', 'uD']) u[n] = gl.getUniformLocation(pr, n)
      gl.uniform1f(u.uS, S); gl.uniform1f(u.uK, fx.k); gl.uniform1f(u.uAmp, fx.amp)
      host.prepend(cv); items.push({ fx, host, cv, gl, u, on: false, w: 1, h: 1, y: 0, t0: 0 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0, last = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); if (now - last < 48) return; last = now; for (const it of items) if (it.on) draw(it, now) } // about 20 fps: the drift is slow
    if (!still) raf = requestAnimationFrame(tick)
    const mo = new MutationObserver(() => items.forEach(it => draw(it, performance.now()))); mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })
    return () => { mo.disconnect(); cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
