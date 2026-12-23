import { useEffect } from 'react'

// One calm haze per plain section, made of the quiet parts of the work section's aurora: a soft glow, four layered veils with
// slowly drifting edges, a faint lit rim on each, colour that changes with depth. No rays. Each section rests it on a different edge:
//   0 hero  hangs from the top     1 services  drifts in from the top left corner     2 how I work  rises behind the terminal     3 about  along the bottom
type Fx = { sel: string; k: number; amp: number; q: string } // q = the element the effect is anchored to; its top, left and bottom go to the shader
const TARGETS: Fx[] = [
  { sel: '.hs', k: 0, amp: .8, q: '.hs-card' },
  { sel: '.sv.sf', k: 1, amp: .85, q: '.sf-board' },
  { sel: '.sv:not(.sf):not(.pr):not(.ab)', k: 2, amp: .8, q: '.sv-term' },
  { sel: '.sv.ab', k: 3, amp: .8, q: '.hs-chip' },
]
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision highp float;
uniform vec2 uR; uniform float uT, uS, uK, uU, uAmp, uIn; uniform vec3 uA;
float hash(float n) { return fract(sin(n) * 43758.5453); }
float qn(float x) { float i = floor(x), f = fract(x); f = f * f * f * (f * (f * 6. - 15.) + 10.); return mix(hash(i), hash(i + 1.), f); }
float f1(float x) { return qn(x) * .5 + qn(x * 2.1 + 3.) * .3 + qn(x * 4.3 + 7.) * .2; }
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y); }
float parts(vec2 p, float t, float sc) {                                  // small motes drifting slowly upward, two depths
  float acc = 0.;
  for (int L = 0; L < 2; L++) {
    float fl = float(L), cell = (54. + fl * 34.) * sc; vec2 g = (p + vec2(fl * 31., t * (5. + fl * 4.) * sc)) / cell, id = floor(g), f = fract(g);
    float r = (1.1 + 1.1 * h2(id + 3.)) * sc / cell;
    acc += smoothstep(r, r * .35, length(f - .15 - .7 * vec2(h2(id), h2(id + 7.)))) * step(.4, h2(id + 11.)) * (.5 + .5 * h2(id + 5.));
  }
  return acc;
}
float fb(vec2 p) { return n2(p) * .5 + n2(p * 2.03 + 7.) * .3 + n2(p * 4.1 + 13.) * .2; }
void main() {
  vec2 px = vec2(gl_FragCoord.x, uR.y * uS - gl_FragCoord.y) / uS;        // CSS px from the top left
  float t = uT, H = uR.y, x = px.x, e = H - px.y, sc = uU;                 // e = distance from the edge the haze rests on
  vec3 glow = vec3(1., .72, .6), far = vec3(.72, .6, 1.), near = vec3(.35, .75, .98);
  if (uK < .5) { e = px.y; glow = vec3(1., .76, .86); far = vec3(.74, .62, 1.); near = vec3(1., .62, .86); }                       // hangs from the top
  else if (uK < 1.5) { e = px.x * .5 + px.y * .866; x = px.x * .866 - px.y * .5; sc = uU * 1.5; glow = vec3(.82, .86, 1.); far = vec3(.68, .6, 1.); near = vec3(.42, .68, 1.); } // drifts in from the top left corner
  else if (uK < 2.5) { e = uA.x + 40. * uU - px.y; glow = vec3(1., .78, .62); far = vec3(1., .58, .8); near = vec3(1., .68, .5); }             // rises from behind the terminal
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
  if (uK < .5) {                                                           // the arch from reflect.app's footer, standing on the tech stack card: violet disc, white ring, streaked halo, all flaring out along a bright horizon line
    float up = uA.x - px.y, dx = px.x - uR.x * .5, R0 = 42. * sc * (.55 + .45 * uIn);
    float ex = dx / (1. + 2.4 * exp(-max(up, 0.) / (16. * sc)) * smoothstep(R0 * .95, R0 * 2.2, abs(dx)));   // the disc itself stays a true half-circle                    // near the horizon everything is swept sideways
    float d = length(vec2(ex, up)), th = atan(up, ex), o = d - R0;
    float st = fb(vec2(d / (5. * sc), th * 2.5 + t * .08));                         // fine concentric streaks, turning slowly
    float disc = smoothstep(0., -3. * sc, length(vec2(dx, up)) - R0), under = (1. - disc) * (1. - step(0., o)),   // under = the bright skirt between the disc and the flared ring
     ring = exp(-pow((o - 6. * sc) / (6. * sc), 2.)), ring2 = exp(-pow((o - 24. * sc) / (7. * sc), 2.)) * (.35 + .5 * st);
    float halo = exp(-max(o, 0.) / (34. * sc)) * (.5 + .75 * st) * step(0., o);
    float line = exp(-max(up, 0.) / (2. * sc)) * exp(-abs(dx) / (uR.x * .55)) + exp(-max(up, 0.) / (14. * sc)) * exp(-abs(dx) / (uR.x * .4)) * .5;
    float I = (disc * .95 + under * .9 + ring + ring2 + halo * .75 + line + parts(px, t, sc) * exp(-d / (200. * sc)) * .6) * uIn * smoothstep(-2. * sc, 2. * sc, up);
    vec3 col = mix(mix(vec3(.42, .22, 1.), vec3(.8, .52, 1.), halo), vec3(1.), clamp(ring + under * .75 + ring2 * .6 + line + halo * halo * .45, 0., 1.));
    col = mix(col, mix(vec3(.36, .18, .96), vec3(.52, .34, 1.), clamp(up / R0, 0., 1.)), disc * (1. - ring));
    float sa = clamp(I, 0., 1.);
    c = mix(c, col, sa / (sa + a * (1. - sa) + 1e-4)); a = sa + a * (1. - sa);
  } else if (uK < 1.5) {                                                   // beam of light standing on the services board, and a lit floor grid under it (after reflect.app)
    float hw = uR.x * .5 - uA.y - 10. * sc, dx = px.x - uR.x * .5, up = uA.x - px.y, dn = px.y - uA.z, above = step(0., up), under = step(0., dn);
    float inx = smoothstep(hw, hw - 3. * sc, abs(dx));
    float beam = inx * exp(-max(up, 0.) / (30. * sc * uIn + 1.)) * (.75 + .25 * n2(vec2(px.x / (26. * sc), up / (140. * sc) - t * .15)));
    float foot = inx * exp(-max(up, 0.) / ((8. + 12. * fb(vec2(px.x / (60. * sc) + t * .05, t * .1))) * sc));   // the bright, softly flickering base of the beam
    float edges = exp(-abs(abs(dx) - hw) / (1.2 * sc)) * exp(-max(up, 0.) / (36. * sc)) * .5;
    float fhw = hw + max(dn, 0.) * .9, lit = smoothstep(fhw, fhw - 4. * sc, abs(dx)) * exp(-max(dn, 0.) / (70. * sc));
    float persp = 1. + max(dn, 0.) / (110. * sc), gw = hw / 3.;
    float vl = smoothstep(1.4 * sc, 0., abs(fract(dx / persp / gw + .5) - .5) * gw * persp), hl = smoothstep(.07, 0., abs(fract(log(1. + max(dn, 0.) / (18. * sc)) * 1.6 - t * .08) - .5));
    float I = ((beam * .7 + foot * .9 + edges) * above + (lit * .8 + (vl + hl) * .22 * exp(-max(dn, 0.) / (120. * sc))) * under) * uIn;
    I += parts(px, t, sc) * inx * exp(-max(up, 0.) / (60. * sc)) * above * .5 * uIn;
    vec3 col = mix(vec3(.28, .5, 1.), vec3(.86, .96, 1.), clamp(foot * above + lit * exp(-max(dn, 0.) / (20. * sc)) * under, 0., 1.));
    float sa = clamp(I, 0., 1.);
    c = mix(c, col, sa / (sa + a * (1. - sa) + 1e-4)); a = sa + a * (1. - sa);
  }
  if (uK > 2.5) {                                                          // spire of light above the About badge (after reflect.app's hero): concave sides running up to a hairline tip
    float B = uA.x - 14. * sc, Ht = max(B - 44. * sc, 1.) * uIn, hh = B - px.y, hn = clamp(hh / Ht, 0., 1.), dx = px.x - uR.x * .5;
    float w = min(uR.x * .34, 190. * sc) * pow(1. - hn, 2.7) + 1.2, q = abs(dx) / w, low = smoothstep(1., .15, hn);
    float fill = smoothstep(1., .82, q) * (1. - q * q * .55), core = exp(-q * q * 3.2) * low, rim = exp(-pow((q - 1.) * w / (2.2 * sc), 2.));
    float rays = 1. + .16 * (qn(dx / w * 11. + 3.) - .5) + .1 * (qn(dx / w * 37. + t * .05) - .5);   // faint rays converging on the tip
    float I = ((fill * .68 + core * .5) * (.3 + .7 * low) * rays + rim * .7 * (.4 + .6 * low)) * step(0., hh) * step(hh, Ht);
    I += (fill * .68 + core * .5) * exp(min(hh, 0.) / (14. * sc)) * (1. - step(0., hh));                      // melts away under the base
    I += exp(-abs(dx) / (1.1 * sc)) * exp(-max(hh - Ht, 0.) / (70. * sc)) * step(Ht, hh) * .55;       // the hairline above the tip
    I += parts(px, t, sc) * fill * .6 * step(0., hh);                                               // motes inside the cone
    vec3 sc3 = mix(vec3(.3, .52, .98), vec3(.36, .8, .96), smoothstep(1., .45, q)); sc3 = mix(sc3, vec3(1.), core * .9);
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
    const S = .6 // .5 was enough for haze alone; rings, grid and hairlines need more // the haze is soft: a quarter of the CSS pixels is enough, and it is what keeps scrolling smooth
    type Item = { fx: Fx; host: Element; cv: HTMLCanvasElement; gl: WebGLRenderingContext; u: Record<string, WebGLUniformLocation | null>; on: boolean; w: number; h: number; a: number[]; t0: number }
    const items: Item[] = []
    const draw = (it: Item, now: number) => {
      const { gl, u } = it
      gl.uniform2f(u.uR, it.w, it.h); gl.uniform1f(u.uT, still ? 20 : now / 1000); gl.uniform3f(u.uA, it.a[0], it.a[1], it.a[2]); const k = still ? 1 : it.t0 ? Math.min(1, (now - it.t0) / 2400) : 0; gl.uniform1f(u.uIn, 1 - (1 - k) ** 3); gl.uniform1f(u.uU, it.w < 700 ? 1 : 1.5)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
    }
    const io = new IntersectionObserver(es => es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) { it.on = e.isIntersecting; if (!it.t0 && e.intersectionRect.height > 160) it.t0 = performance.now() } }), { threshold: [0, .1, .2, .3, .5] }) // the intro starts once a good strip of the section is on screen
    const ro = new ResizeObserver(es => es.forEach(e => {
      const it = items.find(i => i.cv === e.target); if (!it) return
      it.w = e.contentRect.width; it.h = e.contentRect.height; { const el = it.host.querySelector(it.fx.q), r = el?.getBoundingClientRect(), hr = it.host.getBoundingClientRect(); it.a = r ? [r.top - hr.top, r.left - hr.left, r.bottom - hr.top] : [300, 16, 600] } it.cv.width = Math.max(1, Math.round(it.w * S)); it.cv.height = Math.max(1, Math.round(it.h * S))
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
      const u: Item['u'] = {}; for (const n of ['uR', 'uT', 'uS', 'uK', 'uA', 'uU', 'uAmp', 'uIn']) u[n] = gl.getUniformLocation(pr, n)
      gl.uniform1f(u.uS, S); gl.uniform1f(u.uK, fx.k); gl.uniform1f(u.uAmp, fx.amp)
      host.prepend(cv); items.push({ fx, host, cv, gl, u, on: false, w: 1, h: 1, a: [0, 0, 0], t0: 0 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0, last = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); if (now - last < 48) return; last = now; for (const it of items) if (it.on) draw(it, now) } // about 20 fps: the drift is slow
    if (!still) raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
