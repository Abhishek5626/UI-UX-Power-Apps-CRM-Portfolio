import { useEffect, useRef } from 'react'

/* The work section's particles (work-section/branch.js: "dust" and "motes"), carried behind Hero, Services and How I Work:
   many fine ink specks at different depths, a few brighter ones, and soft coloured motes that rise and fade.
   One viewport-sized WebGL layer over the page content (user, 24 Dec: never behind a container), with depth of field like a game's dust; the field moves exactly with the page when it scrolls, so it reads as part of the page, not an overlay. */
const VERT = `attribute vec3 aP; attribute float aR, aK; uniform float uT, uS, uV, uPx, uD; varying float vA, vK, vB; varying vec3 vC;
void main(){
  float depth = aP.z, x, y, size;
  if (aK < .5) {                                                   // dust: a quiet field, a handful of bright points
    // each speck wanders in a small loop around its own spot (about 10 px), on top of a slow drift, so the field is visibly alive even mid-scroll;
    // while the page scrolls the nearer specks trail a little behind it (uV), like things floating in the page, not a sheet sliding past
    // user, 24 Dec: the dust is a real 3D field. Each speck has a place in a box that turns slowly round the vertical axis and is seen in perspective,
    // so near specks are larger, softer and move faster than far ones, and specks cross in front of each other. Small dust only, no discs.
    float w = .5 + depth;
    float fx = fract(aP.x - uT * (.002 + aR * .003) + sin(uT * (.5 + aR * .6) + aR * 50.) * .006 * w);
    float fy = fract(aP.y + uT * (.0025 + aR * .004) + cos(uT * (.4 + aR * .7) + aR * 31.) * .011 * w + uS / 1.7 - uV * depth);
    float px3 = (fx * 2. - 1.) * 1.5, pz3 = (depth * 2. - 1.) * 1.5, ang = uT * .03, ca = cos(ang), sa = sin(ang);
    float xr = px3 * ca - pz3 * sa, zr = px3 * sa + pz3 * ca, persp = 3. / (3. - zr);
    x = xr * persp * .5 + .5; y = (fy * 2. - 1.) * 1.7 * persp * .5 + .5;
    size = min((1.5 + pow(aR, 7.) * 2.2) * persp, 7.);
    vB = smoothstep(1.3, 2.6, persp);
    vA = (.3 + pow(aR, 3.) * .7) * smoothstep(.5, 1.1, persp) * (1. - vB * .45) * (1. - smoothstep(1.7, 2.1, zr)) * .8;
    vC = mix(vec3(.26, .2, .58), vec3(.84, .86, 1.), uD);
  } else {                                                         // motes: rise, glow, fade, shifting colour as they go
    float life = fract(aP.y + uT * (.022 + aR * .03));
    x = fract(aP.x + sin(uT * .21 + aR * 40.) * .008);
    y = fract(fract(aR * 7.31) + life * (.16 + fract(aR * 13.7) * .24) + uS - uV * depth * 2.);
    size = (3.5 + aR * 6.) * (.9 + depth * 1.3) * 1.5;
    vA = sin(life * 3.14159) * (.22 + fract(aR * 5.3) * .5);
    vB = smoothstep(.75, 1., depth); size *= 1. + vB * 2.2; vA /= 1. + vB * 3.;
    vec3 c0 = vec3(.50, .70, 1.), c1 = vec3(.64, .56, 1.), c2 = vec3(1., .60, .82);
    vC = life < .5 ? mix(c2, c1, life * 2.) : mix(c1, c0, life * 2. - 1.);
  }
  vK = aK; gl_Position = vec4(x * 2. - 1., y * 2. - 1., 0., 1.); gl_PointSize = size * uPx;
}`
const FRAG = `precision mediump float; varying float vA, vK, vB; varying vec3 vC;
void main(){
  float d = length(gl_PointCoord - .5);
  float sharp = vK < .5 ? exp(-d * d * mix(60., 20., vB)) + exp(-d * d * 14.) * .22 : exp(-d * d * 16.) * (1. - smoothstep(.4, .5, d));
  float bokeh = (1. - smoothstep(.2, .5, d)) * (.8 + .2 * smoothstep(.2, .45, d));   // an out-of-focus disc, a touch brighter at its rim, like a lens
  float a = min(mix(sharp, bokeh, vB * vK) * vA, 1.);
  vec3 c = mix(vC, vec3(1.), vK * (1. - vB) * exp(-d * d * 190.) * .85);               // in-focus motes carry a small hot core
  gl_FragColor = vec4(c * a, a);
}`

export function Specks() {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const c = ref.current!, gl = c.getContext('webgl', { premultipliedAlpha: true, antialias: false })
    if (!gl) return
    const sh = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); return s }
    const pr = gl.createProgram()!
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FRAG)); gl.linkProgram(pr)
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return
    gl.useProgram(pr)
    const phone = innerWidth < 768, dust = phone ? 420 : 950, motes = 0 /* glowing motes removed with the bubbles */, n = dust + motes
    const data = new Float32Array(n * 5)
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 // fixed seed: the same field on every load
    for (let i = 0; i < n; i++) data.set([rnd(), rnd(), rnd(), rnd(), i < dust ? 0 : 1], i * 5)
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW)
    const attr = (name: string, size: number, off: number) => { const l = gl.getAttribLocation(pr, name); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, size, gl.FLOAT, false, 20, off) }
    attr('aP', 3, 0); attr('aR', 1, 12); attr('aK', 1, 16)
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
    const uT = gl.getUniformLocation(pr, 'uT'), uS = gl.getUniformLocation(pr, 'uS'), uV = gl.getUniformLocation(pr, 'uV'), uPx = gl.getUniformLocation(pr, 'uPx'), uD = gl.getUniformLocation(pr, 'uD')
    // Soft dots: drawn at 1x (0.75 on phones) and scaled up by the browser, they look the same at a fraction of the fill cost.
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let raf = 0, last = scrollY, vel = 0, cw = c.clientWidth, ch = c.clientHeight
    // Size from a ResizeObserver: reading clientWidth every frame forced a style + layout pass mid-scroll.
    const sizer = new ResizeObserver(([e]) => { cw = e.contentRect.width; ch = e.contentRect.height })
    sizer.observe(c)
    c.dataset.ok = 'true'
    const draw = (now: number) => {
      const px = Math.min(phone ? .75 : 1, devicePixelRatio || 1), w = Math.round(cw * px), h = Math.round(ch * px)
      if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h) }
      gl.uniform1f(uT, still ? 20 : now / 1000); vel += ((scrollY - last) / innerHeight - vel) * .12; last = scrollY; gl.uniform1f(uV, still ? 0 : vel); gl.uniform1f(uS, scrollY / innerHeight); gl.uniform1f(uPx, px); gl.uniform1f(uD, document.documentElement.dataset.theme === 'dark' ? 1 : 0)
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.POINTS, 0, n)
      if (!still && !document.hidden) raf = requestAnimationFrame(draw)
    }
    const wake = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(draw) }
    wake(); document.addEventListener('visibilitychange', wake); if (still) addEventListener('scroll', wake, { passive: true })
    return () => { cancelAnimationFrame(raf); sizer.disconnect(); document.removeEventListener('visibilitychange', wake); removeEventListener('scroll', wake) }
  }, [])
  return <div className="st-specks" aria-hidden="true"><canvas ref={ref} /></div>
}
