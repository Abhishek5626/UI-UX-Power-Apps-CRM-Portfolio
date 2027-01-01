import { ChipIcon } from './ChipIcon.tsx'
import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

/* Pricing, built from the user's Figma frame "Pricing Version 2" (23 Dec): two cards, each with a pass standing inside its panel.
   The pass carries the plan's bullet points: a white paper ticket for the one-off project, a golden pass for the subscription
   (after the user's pins). Tap a pass: it is pulled out of the card and swings to the middle of the screen over a blurred page.
   The sky behind is a WebGL shader (CloudSky). Draft copy; prices are placeholders. */
const PLANS = [
  { key: 'project', price: '799', mat: 'is-paper', name: 'One project', sub: 'Fixed scope, fixed price', unit: '/ project', tag: 'One-off', cta: 'Start a project', pass: 'Project pass', top: ['One flow, page or site, scoped up front', 'Designed in Figma, built in code', 'Figma files and code are yours'],
    feats: ['One flow, page or site, scoped up front', 'Designed in Figma', 'Built in front-end code if you need it', 'Figma files and code are yours', 'You work with me directly'] },
  { key: 'sub', price: '1,799', mat: 'is-gold', name: 'Subscription', sub: 'Design and code, every month', unit: '/ month', tag: 'Monthly', cta: 'Start a subscription', pass: 'Design pass', top: ['Unlimited requests in your queue', 'Design and front-end code', 'Pause or stop any month'],
    feats: ['Unlimited requests in your queue', 'One or two active requests at a time', 'Design and front-end code', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
]

// One rolling cloud bank (after the user's reference): four layers from far to near, each lit from the upper left, wispy along the top.
const FRAG = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec2 r; uniform float t, k, dk; // dk: 1 in the dark theme (night sky, dim moonlit clouds)
float h(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++) { s += a * n(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
// how deep inside one cloud layer a point is: above 0 = inside. A rolling ridge line, broken up by billowing detail so the top edge is wispy.
float bank(vec2 q, float z, float yb){
  float ridge = yb + (fbm(vec2(q.x * .4, z * 5.3)) - .5) * 1.7 + (fbm(vec2(q.x * 1.5, z * 9.1)) - .5) * .4;
  vec2 w = q * vec2(1., 1.5);
  float det = fbm(w * 1.2 + vec2(z * 3.7, t * .04) + fbm(w * .55 + z + vec2(t * .02, 0.)) * 1.3) - .5;
  return (ridge - q.y) / .5 + det * 1.7;
}
void main(){
  vec2 uv = gl_FragCoord.xy / r; float narrow = 1. - smoothstep(220., 450., r.x);
  float u = mix(150., 95., narrow);                    // canvas pixels per cloud unit (the canvas is half the page's pixels)
  vec2 P = gl_FragCoord.xy / u;
  vec3 edge = mix(mix(vec3(1.), vec3(.961, .961, .969), smoothstep(.5, 1., uv.y)), vec3(.055, .051, .078), dk);   // joins the grey section above and the white below
  // sky: pale at the top, a clear blue just above the clouds so their white edge reads against it
  vec3 col = mix(mix(vec3(.64, .79, 1.), vec3(.1, .13, .3), dk), mix(vec3(.92, .95, 1.), vec3(.055, .055, .11), dk), smoothstep(.45, .97, uv.y)); // light blue: the user found the deeper sky too blue
  float arrive = smoothstep(0., .6, k * 1.6 - uv.x);   // the bank rises into place from left to right
  for (int i = 0; i < 4; i++) {
    float f = float(i) / 3., s = mix(1.7, .85, f);     // far layers: smaller, higher, slower, hazier
    vec2 q = P * s + vec2(t * mix(.015, .05, f) + float(i) * 13.7, 0.);
    float yb = (mix(.6, .36, f) * r.y / u - (1. - arrive) * 2.2) * s;
    float d = bank(q, float(i), yb), dl = bank(q + vec2(-.1, .16), float(i), yb);  // dl: the same cloud a step towards the light (up and left)
    float lit = clamp(.2 + (d - dl) * 1.9, 0., 1.); lit = lit * lit * (3. - 2. * lit);
    vec3 c = mix(mix(vec3(.63, .76, .98), vec3(.09, .11, .24), dk), mix(vec3(1.), vec3(.4, .44, .68), dk), lit);
    c = mix(c, mix(vec3(.86, .92, 1.), vec3(.15, .18, .36), dk), smoothstep(2.5, 7., d) * .7);   // deep inside it thins to pale blue, like the base of the reference
    c = mix(c, mix(vec3(.74, .85, 1.), vec3(.1, .13, .28), dk), (1. - f) * .4);                 // distance haze
    col = mix(col, c, smoothstep(0., .7, d) * mix(.8, 1., f));
  }
  col = mix(edge, col, smoothstep(0., .12, uv.y) * (1. - smoothstep(.8, .99, uv.y)));
  col += (h(gl_FragCoord.xy + fract(t)) - .5) * .01;
  gl_FragColor = vec4(mix(edge, col, smoothstep(0., .3, k)), 1.);
}`

const STARS = Array.from({ length: 22 }, (_, i) => {
  const s = [30, 6, 20, 5, 24, 7, 16, 5, 36, 6, 22][i % 11]
  return { dot: s < 12, style: { left: `${(i * 37 + 5) % 100}%`, top: `${(i * 53 + 11) % 92}%`, '--s': `${s}px`, '--d': `${9 + (i % 5) * 2.3}s`, '--w': `${-(i * 1.7) % 14}s`, '--c': ['#ffbe2e', '#ffd257', '#ff9d5c'][i % 3] } as CSSProperties }
})

// The sky is drawn at half the pixels (clouds are soft) and only while the section is on screen.
function CloudSky({ go }: { go: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null), goRef = useRef(go)
  goRef.current = go
  useEffect(() => {
    const c = ref.current, gl = c?.getContext('webgl', { antialias: false, alpha: false })
    if (!c || !gl) return
    const sh = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); return s }
    const pr = gl.createProgram()!
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 a; void main(){ gl_Position = vec4(a, 0., 1.); }')); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FRAG))
    gl.bindAttribLocation(pr, 0, 'a'); gl.linkProgram(pr)
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return // the CSS gradient under the canvas stays
    gl.useProgram(pr); c.dataset.ok = 'true'
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW)
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0)
    const uR = gl.getUniformLocation(pr, 'r'), uT = gl.getUniformLocation(pr, 't'), uK = gl.getUniformLocation(pr, 'k'), uDk = gl.getUniformLocation(pr, 'dk')
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let raf = 0, on = false, t0 = 0, start = 0
    const size = () => { const w = Math.max(2, Math.round(c.clientWidth / 2)), h = Math.max(2, Math.round(c.clientHeight / 2)); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h) } }
    const frame = (now: number) => {
      raf = 0; size()
      if (!t0) t0 = now
      if (goRef.current && !start) start = now
      const k = still ? 1 : start ? 1 - Math.pow(1 - Math.min(1, (now - start) / 3600), 3) : 0
      c.dataset.k = k.toFixed(2)
      gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, still ? 40 : (now - t0) / 1000 * .8) /* a clear, calm drift */; gl.uniform1f(uK, k); gl.uniform1f(uDk, document.documentElement.dataset.theme === 'dark' ? 1 : 0)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      if (on && !still) raf = requestAnimationFrame(frame)
    }
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting; if (on && !raf) raf = requestAnimationFrame(frame) })
    io.observe(c)
    const mo = new MutationObserver(() => { if (!raf) raf = requestAnimationFrame(frame) }); mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }) // theme switch: redraw even when off screen or still
    return () => { mo.disconnect(); io.disconnect(); cancelAnimationFrame(raf) }
  }, [])
  return <canvas className="pr-sky" ref={ref} aria-hidden="true" />
}

export function PricingStudio() {
  const [sel, setSel] = useState(0)                    // the plan whose pass is open
  const [open, setOpen] = useState(false)
  const [seen, setSeen] = useState(false)              // the clouds roll in once the section is on screen
  const root = useRef<HTMLElement>(null), dlg = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect() } }, { threshold: 0.25 })
    if (root.current) io.observe(root.current)
    return () => io.disconnect()
  }, [])
  // The big pass starts exactly over the small one and ends exactly on it. Frame by frame:
  //   open  0-26%  it slides up out of the pocket, still cut off by the card's panel (the dialog is clipped to the panel's box)
  //         18-50% that box opens out to the whole screen, so nothing ever pops over the panel's edge
  //         30-58% the small face fades into the big one while the pass turns; 88-100% it settles
  //   close runs the same steps backwards onto wherever the small pass is at that moment.
  const tuck = useRef<HTMLElement | null>(null)
  const seen0 = (from: HTMLElement) => { const pass = from.querySelector<HTMLElement>('.pr-pass') ?? from, r = pass.getBoundingClientRect(); return { r, rot: parseFloat(getComputedStyle(pass).rotate) || 0 } }
  const pose = useRef<ReturnType<typeof seen0> | null>(null) // the small pass as it was at the tap (mid-wiggle, lifted by hover)
  const aim = (d: HTMLDialogElement, from: HTMLElement, at = seen0(from)) => {
    const { r, rot } = at
    const fly = d.querySelector<HTMLElement>('.pr-fly')!, was = fly.style.animation
    fly.style.animation = 'none'; const rest = fly.getBoundingClientRect(); fly.style.animation = was // where the big pass rests (the button under it pushes it above centre)
    const z = rest.width / (fly.offsetWidth || 1) || 1, p = (from.closest('.pp-panel') ?? from).getBoundingClientRect() // z: the pass is zoomed on narrow phones, and its translate with it
    const set = (k: string, v: string) => d.style.setProperty(k, v)
    set('--fx', `${(r.left + r.width / 2 - rest.left - rest.width / 2) / z}px`); set('--fy', `${(r.top + r.height / 2 - rest.top - rest.height / 2) / z}px`)
    set('--fs', `${from.offsetWidth / rest.width}`); set('--fr', `${-11.56 + rot}deg`) // the idle wiggle's angle at this moment
    set('--ct', `${Math.max(0, p.top)}px`); set('--cl', `${Math.max(0, p.left)}px`); set('--cr', `${Math.max(0, innerWidth - p.right)}px`); set('--cb', `${Math.max(0, innerHeight - p.bottom)}px`)
  }
  const show = (i: number, from: HTMLElement) => { tuck.current = from; pose.current = seen0(from); setSel(i); setOpen(true) }
  useLayoutEffect(() => { // after the right pass is in the dialog, so its resting place is measured on the real thing
    const d = dlg.current, from = tuck.current; if (!open || !d || !from || d.open) return
    d.classList.remove('is-out'); d.showModal(); aim(d, from, pose.current ?? undefined)
  }, [open, sel])
  const shut = () => { const d = dlg.current; if (!d || d.classList.contains('is-out')) return; if (tuck.current) aim(d, tuck.current); d.classList.add('is-out') } // re-aimed: the page may have moved
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--ry', `${(x - 0.5) * 14}deg`); c.setProperty('--rx', `${(0.5 - y) * 10}deg`); c.setProperty('--sx', `${x * 100}%`) }
  const big = PLANS[sel]
  return (
    <section className="sv pr" ref={root} data-in={seen} aria-labelledby="pr-h">
      <CloudSky go={seen} />
      <div className="pr-stars" aria-hidden="true">{STARS.map((st, i) => <i key={i} className={st.dot ? 'is-dot' : undefined} style={st.style}><b /></i>)}</div>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="plans" /></span></span><span className="hs-chip-text">Plans</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">One project at a fixed price, <br />or design and code every month.</p>
      </div>
      <div className="pp-row">
        {PLANS.map((p, i) => (
          <article className={`pp-card ${p.mat}`} key={p.key}>
            <div className="pp-panel">
              <div className="pp-info">
                <div className="pp-id"><i className="pp-orb" aria-hidden="true" /><div><h3 className="pp-name">{p.name}</h3><p className="pp-sub">{p.sub}</p></div></div>
                <p className="pp-price"><span>$</span><b>{p.price}</b><small>{p.unit}</small></p>
              </div>
              <span className="pp-badge">{i ? <Sparkle /> : <i />}{p.tag}</span>
              <button type="button" className={`pr-tuck ${p.mat}`} data-out={open && sel === i} style={{ '--w': `${i * 1.3}s` } as CSSProperties} onClick={e => show(i, e.currentTarget)} aria-haspopup="dialog" aria-label={`Open the ${p.name} pass to see what is included`}>
                <span className="pr-pass">
                  <span className="pr-pass-face"><i className="pp-orb" /><span className="pr-pass-top">{p.name}</span><span className="pr-pass-name">{i ? <>Design<br />pass</> : p.name}</span><span className="pr-pass-sub">Tap to open</span></span>
                  <span className="pr-pass-row"><span>Includes</span><b>{p.feats.length} things</b></span>
                  <span className="pr-bar" />
                </span>
              </button>
            </div>
            <ul className="pp-pts">
              {p.top.map(f => <li key={f}><svg viewBox="3 3 14 14" aria-hidden="true"><path d="M6 10.4l2.7 2.7L14.2 7.4" /></svg>{f}</li>)}
            </ul>
            <a className={`pp-cta${i ? ' is-primary' : ''}`} href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>
          </article>
        ))}
      </div>
      <dialog className="pr-dlg" ref={dlg} aria-label={`${big.name} pass`} onClick={e => { if (e.target === e.currentTarget) shut() }} onCancel={e => { e.preventDefault(); shut() }}
        onAnimationEnd={e => { if (e.animationName === 'pr-fly-out') { e.currentTarget.close(); e.currentTarget.classList.remove('is-out'); setOpen(false) } }}>
        <div className={`pr-fly ${big.mat}`}>
          <div className="pr-big" onPointerMove={tilt} onPointerLeave={e => { const c = e.currentTarget.style; c.removeProperty('--rx'); c.removeProperty('--ry'); c.removeProperty('--sx') }}>
            <div className="pr-big-panel">
              <div className="pr-big-head"><i className="pp-orb" aria-hidden="true" /><p className="pr-big-top">{big.pass}</p><h3 className="pr-big-name">{big.name}</h3><p className="pr-big-line">{big.sub}</p></div>
              <ul className="pr-big-list">{big.feats.map(f => <li key={f}>{f}</li>)}</ul>
            </div>
            <div className="pr-big-foot">
              <p className="pr-big-price"><span>Price</span>${big.price}<small>{big.unit}</small></p>
              <p className="pr-big-price pr-big-tag"><span>Plan</span>{big.tag}</p>
            </div>
            <span className="pr-bar" aria-hidden="true" />
          </div>
        </div>
        <a className="pr-go" href={LINKEDIN} target="_blank" rel="noreferrer">{big.cta}</a>
        <button type="button" className="pr-x" onClick={shut} aria-label="Close" />
      </dialog>
    </section>
  )
}
