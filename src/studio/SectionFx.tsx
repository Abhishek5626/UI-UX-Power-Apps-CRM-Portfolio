import { useEffect } from 'react'

// One calm haze per plain section, made of the quiet parts of the work section's aurora: a soft glow, four layered veils with
// slowly drifting edges, a faint lit rim on each, colour that changes with depth. No rays. Each section rests it on a different edge:
//   0 hero  hangs from the top     1 services  drifts in from the top left corner     2 how I work  rises behind the terminal     3 about  along the bottom
type Fx = { sel: string; k: number; amp: number; at: (host: Element) => number }
const TARGETS: Fx[] = [
  { sel: '.hs', k: 0, amp: .8, at: () => 0 },
  { sel: '.sv.sf', k: 1, amp: 1, at: () => 0 },
  { sel: '.sv:not(.sf):not(.pr):not(.ab)', k: 2, amp: .8, at: host => { const e = host.querySelector('.sv-term'); return e ? e.getBoundingClientRect().top - host.getBoundingClientRect().top + 40 : 300 } },
  { sel: '.sv.ab', k: 3, amp: .8, at: host => { const e = host.querySelector('.hs-chip'); return e ? e.getBoundingClientRect().top - host.getBoundingClientRect().top : 300 } },
]
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision highp float;
uniform vec2 uR; uniform float uT, uS, uK, uY, uU, uAmp, uIn;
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
  if (uK > 2.5) {                                                          // spire of light above the About badge (after reflect.app's hero): concave sides running up to a hairline tip
    float B = uY - 14. * sc, Ht = max(B - 30. * sc, 1.) * uIn, hh = B - px.y, hn = clamp(hh / Ht, 0., 1.), dx = px.x - uR.x * .5;
    float w = uR.x * .62 * pow(1. - hn, 2.7) + 1.2, q = abs(dx) / w, low = smoothstep(1., .15, hn);
    float fill = smoothstep(1., .82, q) * (1. - q * q * .55), core = exp(-q * q * 3.2) * low, rim = exp(-pow((q - 1.) * w / (2.2 * sc), 2.));
    float rays = 1. + .16 * (qn(dx / w * 11. + 3.) - .5) + .1 * (qn(dx / w * 37. + t * .05) - .5);   // faint rays converging on the tip
    float I = ((fill * .68 + core * .5) * (.3 + .7 * low) * rays + rim * .7 * (.4 + .6 * low)) * step(0., hh) * step(hh, Ht);
    I += (fill * .68 + core * .5) * exp(min(hh, 0.) / (70. * sc)) * (1. - step(0., hh));                      // melts away under the base
    I += exp(-abs(dx) / (1.1 * sc)) * exp(-max(hh - Ht, 0.) / (70. * sc)) * step(Ht, hh) * .55;       // the hairline above the tip
    vec3 sc3 = mix(vec3(.36, .44, 1.), vec3(.42, .74, 1.), smoothstep(1., .45, q)); sc3 = mix(sc3, vec3(1.), core * .9);
    float sa = clamp(I, 0., 1.) * smoothstep(0., .3, uIn);
    c = mix(c, sc3, sa / (sa + a * (1. - sa) + 1e-4)); a = sa + a * (1. - sa);
  }
  a = a * uAmp * smoothstep(0., .5, uIn) + (h2(gl_FragCoord.xy) - .5) / 128.;                        // dither: no banding in the soft falloff
  a = clamp(a, 0., 1.);
  gl_FragColor = vec4(c * a, a);
}`

export function SectionFx() {
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const S = .5 // the haze is soft: a quarter of the CSS pixels is enough, and it is what keeps scrolling smooth
    type Item = { fx: Fx; host: Element; cv: HTMLCanvasElement; gl: WebGLRenderingContext; u: Record<string, WebGLUniformLocation | null>; on: boolean; w: number; h: number; y: number; t0: number }
    const items: Item[] = []
    const draw = (it: Item, now: number) => {
      const { gl, u } = it
      gl.uniform2f(u.uR, it.w, it.h); gl.uniform1f(u.uT, still ? 20 : now / 1000); gl.uniform1f(u.uY, it.y); const k = still ? 1 : it.t0 ? Math.min(1, (now - it.t0) / 2400) : 0; gl.uniform1f(u.uIn, 1 - (1 - k) ** 3); gl.uniform1f(u.uU, it.w < 700 ? 1 : 1.5)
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
      const u: Item['u'] = {}; for (const n of ['uR', 'uT', 'uS', 'uK', 'uY', 'uU', 'uAmp', 'uIn']) u[n] = gl.getUniformLocation(pr, n)
      gl.uniform1f(u.uS, S); gl.uniform1f(u.uK, fx.k); gl.uniform1f(u.uAmp, fx.amp)
      host.prepend(cv); items.push({ fx, host, cv, gl, u, on: false, w: 1, h: 1, y: 0, t0: 0 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0, last = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); if (now - last < 48) return; last = now; for (const it of items) if (it.on) draw(it, now) } // about 20 fps: the drift is slow
    if (!still) raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
