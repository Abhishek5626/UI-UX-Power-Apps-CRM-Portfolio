import { useEffect } from 'react'

// One natural light effect per plain section, each a different phenomenon, all held to the work section aurora's standard:
// one continuous form across the width, fine detail at three scales, slow movement, no scattered patches.
//   0 hero         sun rays fanning out of the top right corner, dust drifting along them
//   1 services     light on water: a fine net of bright lines over the whole section
//   2 how I work   ink in water: one ribbon of fine threads curling sideways behind the heading
//   3 about        dawn haze: layered bands of mist drifting along the bottom, each with a lit rim
type Fx = { sel: string; k: number; amp: number; at: (host: Element) => number }
const TARGETS: Fx[] = [
  { sel: '.hs', k: 0, amp: .8, at: () => 0 },
  { sel: '.sv.sf', k: 1, amp: .6, at: () => 0 },
  { sel: '.sv:not(.sf):not(.pr):not(.ab)', k: 2, amp: .8, at: host => { const e = host.querySelector('.sv-term'); return e ? e.getBoundingClientRect().top - host.getBoundingClientRect().top - 30 : 240 } },
  { sel: '.sv.ab', k: 3, amp: .8, at: () => 0 },
]
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision highp float;
uniform vec2 uR; uniform float uT, uS, uK, uY, uU, uAmp;
float hash(float n) { return fract(sin(n) * 43758.5453); }
float qn(float x) { float i = floor(x), f = fract(x); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(hash(i), hash(i + 1.), f); }
float f1(float x) { return qn(x) * .5 + qn(x * 2.1 + 3.) * .3 + qn(x * 4.3 + 7.) * .2; }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
float fb(vec2 p) { return n2(p) * .5 + n2(p * 2.03 + 7.) * .3 + n2(p * 4.1 + 13.) * .2; }
void main() {
  vec2 px = vec2(gl_FragCoord.x, uR.y * uS - gl_FragCoord.y) / uS;        // CSS px from the top left
  float t = uT, a = 0.; vec3 c = vec3(1.);
  if (uK < .5) {                                                           // sun rays
    vec2 d = px - vec2(uR.x + 40. * uU, -70. * uU); float r = length(d), th = atan(d.y, -d.x) + .04 * sin(t * .05), L = 620. * uU;
    float r2 = qn(th * 13. + t * .035), r3 = qn(th * 41. - t * .05), r4 = qn(th * 97. + t * .08);
    float rays = .3 + .62 * r2 * r2 + .5 * r3 * r3 * r3 + .1 * r4;
    float fan = smoothstep(.02, .3, th) * smoothstep(1.62, 1.2, th);
    float dust = .8 + .4 * n2(vec2(th * 26., r / (90. * uU) - t * .18));   // dust drifting outward along the rays
    float I = (exp(-r / L) * 1.5 + exp(-r / (L * .3)) * .9) * rays * dust * fan;
    c = mix(vec3(1., .72, .6), mix(vec3(1., .5, .8), vec3(.6, .5, 1.), smoothstep(.3, 1.3, r / L)), smoothstep(0., .45, r / L));
    a = 1. - exp(-I * 1.5);
  } else if (uK < 1.5) {                                                   // light on water
    vec2 p = px / (230. * uU) * 6.2831853 - 250., i = p; float cc = 1.;
    for (int n = 0; n < 5; n++) {
      float tt = t * .22 * (1. - 3.5 / float(n + 1));
      i = p + vec2(cos(tt - i.x) + sin(tt + i.y), sin(tt - i.y) + cos(tt + i.x));
      cc += 1. / length(vec2(p.x / (sin(i.x + tt) / .005), p.y / (cos(i.y + tt) / .005)));
    }
    cc = 1.17 - pow(cc / 5., 1.4);
    c = mix(vec3(.3, .62, 1.), vec3(.62, .5, 1.), n2(px / (260. * uU) + t * .03));
    a = clamp(pow(abs(cc), 8.), 0., 1.) * .9 + .06;
  } else if (uK < 2.5) {                                                   // ink in water
    vec2 q = px / (110. * uU);
    q += .45 * vec2(fb(q * .55 + vec2(t * .03, 0.)), fb(q * .55 + vec2(4., t * .025))) - .22;
    q += .18 * vec2(n2(q * 1.7 - t * .04), n2(q * 1.7 + 9. + t * .03));
    float y0 = uY / (110. * uU) + .55 * sin(q.x * .9 + t * .08) + .3 * sin(q.x * 2.1 - t * .05);
    float v = (q.y - y0) / (.55 + .45 * qn(q.x * .6 + t * .03));          // across the ribbon, in ribbon widths
    float s = v * 3. + fb(vec2(q.x * .35 - t * .05, v * 1.5)) * 3.;       // threads run along the ribbon and braid
    float th = .3 + .6 * pow(qn(s * 2.), 2.) + .5 * pow(qn(s * 6.3 + 3.), 3.) + .12 * qn(s * 15.);
    float I = (exp(-v * v * 1.4) + .35 * exp(-v * v * .25)) * th * (.8 + .4 * n2(vec2(q.x * 1.2 - t * .25, v * 2.)));
    c = mix(vec3(1., .6, .42), mix(vec3(1., .45, .7), vec3(.7, .55, 1.), smoothstep(0., 1.2, v)), smoothstep(-1.2, 0., v));
    a = 1. - exp(-I * 1.4);
  } else {                                                                 // dawn haze
    float H = uR.y; a = .5 * exp(-(H - px.y) / (260. * uU)); c = vec3(1., .72, .6);
    for (int i = 0; i < 4; i++) {
      float fi = float(i), x = px.x / (uU * (520. - fi * 90.)) + fi * 7.3 + t * .012 * (fi + 1.) * (mod(fi, 2.) < .5 ? 1. : -1.);
      float top = H - uU * (230. - fi * 55.) - uU * 90. * (f1(x * 2.) - .5) * 2., dy = px.y - top;
      float la = smoothstep(0., uU * (70. - fi * 8.), dy) * (.3 + fi * .06) * (.8 + .3 * n2(vec2(px.x / (140. * uU) + t * .03 * (fi + 1.), px.y / (40. * uU) + fi * 3.)));
      la += exp(-abs(dy - uU * 12.) / (uU * 14.)) * .22;                   // the top of each band catches the light
      la = clamp(la, 0., 1.);
      vec3 lc = mix(vec3(.72, .6, 1.), vec3(.35, .75, .98), fi / 3.);
      c = mix(c, lc, la / (la + a * (1. - la) + 1e-4)); a = la + a * (1. - la);
    }
  }
  a = a * uAmp + (h2(gl_FragCoord.xy) - .5) / 128.;                        // dither: no banding in the soft falloff
  a = clamp(a, 0., 1.);
  gl_FragColor = vec4(c * a, a);
}`

export function SectionFx() {
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const S = Math.min(devicePixelRatio || 1, 1.5) // sharp enough for the finest lines without drawing every phone pixel
    type Item = { fx: Fx; host: Element; cv: HTMLCanvasElement; gl: WebGLRenderingContext; u: Record<string, WebGLUniformLocation | null>; on: boolean; w: number; h: number }
    const items: Item[] = []
    const draw = (it: Item, now: number) => {
      const { gl, u, fx } = it
      gl.uniform2f(u.uR, it.w, it.h); gl.uniform1f(u.uT, still ? 20 : now / 1000); gl.uniform1f(u.uY, fx.at(it.host)); gl.uniform1f(u.uU, it.w < 700 ? 1 : 1.5)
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
      const u: Item['u'] = {}; for (const n of ['uR', 'uT', 'uS', 'uK', 'uY', 'uU', 'uAmp']) u[n] = gl.getUniformLocation(pr, n)
      gl.uniform1f(u.uS, S); gl.uniform1f(u.uK, fx.k); gl.uniform1f(u.uAmp, fx.amp)
      host.prepend(cv); items.push({ fx, host, cv, gl, u, on: false, w: 1, h: 1 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); for (const it of items) if (it.on) draw(it, now) }
    if (!still) raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
