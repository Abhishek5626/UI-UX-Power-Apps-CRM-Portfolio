import { useEffect } from 'react'

// One curtain of light per plain section, built with the same model as the work section's silk aurora (work-section/branch.js, silkAurora):
// a single meandering ribbon made of rays at three scales, each with its own height, light flowing down them, a bright border with a soft bloom,
// folds where the ribbon turns away, colour that follows altitude. Lighter than the aurora, and placed differently in each section:
//   hero         hangs from the top edge, lilac to pink
//   services     rises from behind the board, blue to violet
//   how I work   rises from behind the terminal, peach to pink to lilac
//   about        a low horizon along the bottom edge, aqua to lilac
// `at` gives the border's height in CSS px from the section top; dir -1 hangs the rays downward.
type Fx = { sel: string; dir: number; len: number; amp: number; seed: number; cols: number[]; at: (host: Element) => number }
const below = (q: string, off: number) => (host: Element) => { const e = host.querySelector(q); return e ? e.getBoundingClientRect().top - host.getBoundingClientRect().top + off : host.clientHeight * .5 }
const TARGETS: Fx[] = [
  { sel: '.hs', dir: -1, len: 1, amp: .8, seed: 3.1, cols: [1, .64, .84, .76, .58, 1, .55, .5, 1], at: () => 6 },
  { sel: '.sv.sf', dir: 1, len: .85, amp: .85, seed: 11.7, cols: [.76, .6, 1, .5, .56, 1, .32, .64, 1], at: below('.sf-fit', 70) },
  { sel: '.sv:not(.sf):not(.pr):not(.ab)', dir: 1, len: .85, amp: .8, seed: 23.4, cols: [.82, .58, 1, 1, .5, .68, 1, .58, .4], at: below('.sv-term', 70) },
  { sel: '.sv.ab', dir: 1, len: .7, amp: .85, seed: 37.9, cols: [.76, .62, 1, .45, .62, 1, .22, .72, .92], at: h => h.clientHeight + 14 },
]
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision highp float;
uniform vec2 uR; uniform float uT, uS, uY, uU, uDir, uLen, uAmp, uSeed; uniform vec3 uC0, uC1, uC2;
float hash(float n) { return fract(sin(n) * 43758.5453); }
float qn(float x) { float i = floor(x), f = fract(x); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(hash(i), hash(i + 1.), f); }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
vec3 pal(float k) { return k < .5 ? mix(uC2, uC1, k * 2.) : mix(uC1, uC0, k * 2. - 1.); }
void main() {
  vec2 px = vec2(gl_FragCoord.x, uR.y * uS - gl_FragCoord.y) / uS;        // CSS px from the top left
  vec2 w = vec2(px.x / uU + uSeed, (uY - px.y) / uU * uDir);              // curtain units; y = height above its border
  float t = uT, s = w.x;
  s += w.y * .1 * sin(s * .21 + t * .07);                                  // the rays lean, differently along the arc
  float ph = s * 1.05 + t * .09, ph2 = ph * 1.87 + 2.1 - t * .05;
  float u = s + .5 * sin(ph) + .28 * sin(ph2);                             // position along the ribbon
  float du = 1. + .525 * cos(ph) + .55 * cos(ph2);                         // near 0 = the ribbon runs away from us
  float near = .5 * cos(ph) + .3 * cos(ph2), sc = (1. + .3 * near) * uLen; // nearer = taller and higher
  float fold = .6 / (abs(du) * .85 + .32);
  float edge = near * .24 + (qn(u * .17 + t * .012) - .5) * .55;
  float h = w.y - edge, hp = max(h, 0.);
  float len = sc * (1.9 + 4.1 * qn(u * .9 + 3. + t * .03) * (.55 + .45 * qn(u * 3.3 - t * .05)));
  float broad = .55 + .75 * qn(u * .42 - t * .045);                        // slow surges travelling along the arc
  float r2 = qn(u * 2.6 + t * .06), r3 = qn(u * 9. - t * .1), r4 = qn(u * 17. + t * .14);
  float rays = .3 + .62 * r2 * r2 + .5 * r3 * r3 * r3 + .1 * r4; // more contrast than the aurora's: these sit on a pale wash
  float flow = .82 + .36 * n2(vec2(u * 1.7, h * .45 + t * .22));           // light flowing down the rays
  float body = exp(-hp / len), base = 1.15 * exp(-hp / (.5 * sc)), veil = .26 * exp(-hp / (len * 2.6));
  rays = mix(rays, .8, smoothstep(0., len * 1.6, hp) * .65);               // the tops are diffuse, the rays live low down
  float hn = min(h, 0.), sharp = exp(hn / .16);
  float gain = mix(.8, rays, sharp) * flow * broad * fold;
  float I = (body * 1.2 + base + veil) * (sharp * .92 + exp(hn / .7) * .08) * gain; // under the border: a quick soft falloff, then a faint bloom
  vec3 c = pal(clamp(hp / (sc * 5.2) + (len - 3.4 * uLen) * -.03, 0., 1.)); // colour follows altitude
  c = mix(vec3(dot(c, vec3(.3, .59, .11))), c, 1.7);
  float a = (1. - exp(-I * 1.6)) * uAmp;
  a += (h2(gl_FragCoord.xy) - .5) / 128.;                                  // dither: no banding in the soft falloff
  a = clamp(a, 0., 1.);
  gl_FragColor = vec4(c * a, a);
}`

export function SectionFx() {
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const S = Math.min(devicePixelRatio || 1, 1.5) // sharp enough for the finest rays without drawing every phone pixel
    type Item = { fx: Fx; host: Element; cv: HTMLCanvasElement; gl: WebGLRenderingContext; u: Record<string, WebGLUniformLocation | null>; on: boolean; w: number; h: number }
    const items: Item[] = []
    const draw = (it: Item, now: number) => {
      const { gl, u, fx } = it
      gl.uniform2f(u.uR, it.w, it.h); gl.uniform1f(u.uT, still ? 20 : now / 1000); gl.uniform1f(u.uY, fx.at(it.host)); gl.uniform1f(u.uU, it.w < 700 ? 72 : 112)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    const io = new IntersectionObserver(es => es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) it.on = e.isIntersecting }))
    const ro = new ResizeObserver(es => es.forEach(e => {
      const it = items.find(i => i.cv === e.target); if (!it) return
      it.w = e.contentRect.width; it.h = e.contentRect.height; it.cv.width = Math.max(1, Math.round(it.w * S)); it.cv.height = Math.max(1, Math.round(it.h * S))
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
      const u: Item['u'] = {}; for (const n of ['uR', 'uT', 'uS', 'uY', 'uU', 'uDir', 'uLen', 'uAmp', 'uSeed', 'uC0', 'uC1', 'uC2']) u[n] = gl.getUniformLocation(pr, n)
      gl.uniform1f(u.uS, S); gl.uniform1f(u.uDir, fx.dir); gl.uniform1f(u.uLen, fx.len); gl.uniform1f(u.uAmp, fx.amp); gl.uniform1f(u.uSeed, fx.seed)
      gl.uniform3fv(u.uC0, fx.cols.slice(0, 3)); gl.uniform3fv(u.uC1, fx.cols.slice(3, 6)); gl.uniform3fv(u.uC2, fx.cols.slice(6, 9))
      host.prepend(cv); items.push({ fx, host, cv, gl, u, on: false, w: 1, h: 1 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); for (const it of items) if (it.on) draw(it, now) }
    if (!still) raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
