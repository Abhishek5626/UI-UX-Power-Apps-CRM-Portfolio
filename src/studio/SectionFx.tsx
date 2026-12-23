import { useEffect } from 'react'

// One light, code-drawn natural effect per plain section (the work section has the aurora, pricing has the sky):
// 0 hero = shafts of light falling from above, 1 services = water caustics, 2 how I work = warm drifting mist, 3 about = drifting bokeh.
// Each is a small fragment shader on its own canvas behind the section's content; drawn at half size and only while on screen.
const TARGETS: [string, number][] = [['.hs', 0], ['.sv.sf', 1], ['.sv:not(.sf):not(.pr):not(.ab)', 2], ['.sv.ab', 3]]
const S = 0.5 // canvas pixels per CSS pixel: the shapes are soft, so half size is enough
const VS = 'attribute vec2 p; void main() { gl_Position = vec4(p, 0., 1.); }'
const FS = `precision mediump float;
uniform vec2 uR; uniform float uT, uK;
float h(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1., 0.)), f.x), mix(h(i + vec2(0., 1.)), h(i + vec2(1., 1.)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * n(p); p = p * 2.03 + 17.; a *= .5; } return s; }
void main() {
  vec2 px = vec2(gl_FragCoord.x, uR.y * ${S.toFixed(1)} - gl_FragCoord.y) / ${S.toFixed(1)}; // CSS px from the top left
  vec2 q = px / 600.; float t = uT, a = 0.; vec3 c = vec3(0.);
  if (uK < .5) { // shafts of light: two widths of vertical streak that sway and fade out down the section
    float x = q.x * 2.2 + sin(q.y * 1.3 + t * .12) * .18;
    float sh = smoothstep(.42, .85, n(vec2(x * 2.4 + t * .05, t * .07))) * .75 + smoothstep(.5, .9, n(vec2(x * 6. - t * .04, 3. + t * .09))) * .45;
    a = min(sh * exp(-px.y / 900.), .62); c = mix(vec3(.52, .4, 1.), vec3(1., .46, .76), n(vec2(x * 1.2, t * .05)));
  } else if (uK < 1.5) { // caustics: where two warped ridges of noise cross, a net of light as on a pool floor
    vec2 p = q * 3.2, w = vec2(fbm(p + t * .06), fbm(p + 9. - t * .05));
    float r1 = 1. - abs(n(p * 1.6 + w * 1.8 + t * .05) * 2. - 1.), r2 = 1. - abs(n(p * 2.3 - w * 1.5 - t * .04 + 5.) * 2. - 1.);
    a = pow(r1 * r2, 3.5) * .55; c = mix(vec3(.45, .62, 1.), vec3(.7, .6, 1.), w.x);
  } else if (uK < 2.5) { // mist: noise pushed around by more noise, drifting
    vec2 p = q * 1.6; float w = fbm(p + vec2(t * .03, -t * .02)), m = fbm(p * 1.3 + w * 2.2 + vec2(-t * .025, t * .015));
    a = smoothstep(.34, .66, m) * .7; c = mix(vec3(1., .52, .32), vec3(1., .42, .68), w);
  } else { // bokeh: two layers of soft out-of-focus discs of light drifting slowly upward, each with a slightly brighter rim
    for (int L = 0; L < 2; L++) {
      float fl = float(L), cell = 190. - fl * 70.;
      vec2 g = px / cell + vec2(fl * 3.7 + sin(t * .05 + fl) * .3, t * (.035 + fl * .02)), id = floor(g), f = fract(g) - .5;
      float r = .1 + .12 * h(id + 3.), d = length(f - (vec2(h(id), h(id + 7.)) - .5) * .5), k = .3 + .5 * h(id + 5.);
      float disc = smoothstep(r, r * .35, d) * k * .5 + smoothstep(r * .6, r * .93, d) * smoothstep(r * 1.05, r * .93, d) * k * .12; // well out of focus: soft body, faint rim
      vec3 col = mix(vec3(.3, .7, .95), vec3(.62, .55, 1.), h(id + 11.));
      c = mix(c, col, disc / max(a + disc, .001)); a += disc * (.55 - fl * .15);
    }
    a = min(a, .6);
  }
  gl_FragColor = vec4(c * a, a);
}`

export function SectionFx() {
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    const items: { cv: HTMLCanvasElement; gl: WebGLRenderingContext; uR: WebGLUniformLocation | null; uT: WebGLUniformLocation | null; on: boolean; w: number; h: number }[] = []
    const io = new IntersectionObserver(es => es.forEach(e => { const it = items.find(i => i.cv === e.target); if (it) it.on = e.isIntersecting }))
    const ro = new ResizeObserver(es => es.forEach(e => {
      const it = items.find(i => i.cv === e.target); if (!it) return
      it.w = e.contentRect.width; it.h = e.contentRect.height; it.cv.width = Math.max(1, Math.round(it.w * S)); it.cv.height = Math.max(1, Math.round(it.h * S))
      it.gl.viewport(0, 0, it.cv.width, it.cv.height); draw(it, performance.now())
    }))
    const draw = (it: typeof items[number], now: number) => { it.gl.uniform2f(it.uR, it.w, it.h); it.gl.uniform1f(it.uT, still ? 20 : now / 1000); it.gl.drawArrays(it.gl.TRIANGLES, 0, 3) }
    for (const [sel, kind] of TARGETS) {
      const host = document.querySelector(`.st-frame ${sel}`); if (!host) continue
      const cv = document.createElement('canvas'); cv.className = 'st-fx'; cv.setAttribute('aria-hidden', 'true')
      const gl = cv.getContext('webgl', { alpha: true, antialias: false }); if (!gl) continue
      const sh = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); return s }
      const pr = gl.createProgram()!; gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr)
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) continue
      gl.useProgram(pr); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
      const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)
      gl.uniform1f(gl.getUniformLocation(pr, 'uK'), kind)
      host.prepend(cv); items.push({ cv, gl, uR: gl.getUniformLocation(pr, 'uR'), uT: gl.getUniformLocation(pr, 'uT'), on: false, w: 1, h: 1 }); io.observe(cv); ro.observe(cv)
    }
    let raf = 0, last = 0
    const tick = (now: number) => { raf = requestAnimationFrame(tick); if (now - last < 33) return; last = now; for (const it of items) if (it.on) draw(it, now) } // about 30 a second
    if (!still) raf = requestAnimationFrame(tick)
    return () => { cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); items.forEach(i => i.cv.remove()) }
  }, [])
  return null
}
