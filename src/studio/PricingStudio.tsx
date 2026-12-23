import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

/* Pricing, built from the user's Figma frame "Pricing Version 2" (23 Dec): two cards, each with a pass standing inside its panel.
   The pass carries the plan's bullet points: a white paper ticket for the one-off project, a golden pass for the subscription
   (after the user's pins). Tap a pass: it is pulled out of the card and swings to the middle of the screen over a blurred page.
   The sky behind is a WebGL shader (CloudSky). Draft copy; prices are placeholders. */
const PLANS = [
  { key: 'project', mat: 'is-paper', name: 'One project', sub: 'Fixed scope, fixed price', unit: '/ project', tag: 'One-off', cta: 'Start a project', pass: 'Project pass',
    feats: ['One flow, page or site, scoped up front', 'Designed in Figma', 'Built in front-end code if you need it', 'Figma files and code are yours', 'You work with me directly'] },
  { key: 'sub', mat: 'is-gold', name: 'Subscription', sub: 'Design and code, every month', unit: '/ month', tag: 'Monthly', cta: 'Start a subscription', pass: 'Design pass',
    feats: ['Unlimited requests in your queue', 'One or two active requests at a time', 'Design and front-end code', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
]

const FRAG = `#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform vec2 r; uniform float t, k;
float h(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 6; i++) { s += a * n(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
void main(){
  vec2 uv = gl_FragCoord.xy / r; float narrow = 1. - smoothstep(150., 300., r.x);                  // a phone: smaller clouds, and more of them higher up, because the cards cover the low sky
  vec2 p = gl_FragCoord.xy / mix(105., 58., narrow);  // the canvas is a third of the page's pixels: one unit is about 315 px
  // what the section fades to at its edges: the work section's grey (#f5f5f7) at the top so the two join without a line, white at the bottom
  vec3 edge = mix(vec3(1.), vec3(.961, .961, .969), smoothstep(.5, 1., uv.y));
  // sky: light blue, a little warmer low down
  vec3 sky = mix(vec3(.93, .95, 1.), vec3(.74, .86, 1.), smoothstep(.05, .7, uv.y));
  // two layers of cloud drifting right at different speeds. Billowed noise (folded around its middle) gives rounded puffs, not fog.
  vec2 q = p * vec2(.8, 1.5) + vec2(-t * .04 + (1. - k) * 1.4, 0.);
  float warp = fbm(q * .5 + 4.);
  float far = fbm(q * .7 + vec2(-t * .012, 7.) + warp * .4);
  float puff = 1. - abs(2. * n(q * 2.2 + warp * 1.5 + vec2(-t * .04, 0.)) - 1.);
  float near = fbm(q * 1.1 + vec2(-t * .04, 2.) + warp * .8) * .82 + puff * .1;
  float low = 1. - smoothstep(.1, mix(.8, 1.15, narrow), uv.y);                      // clouds pile up low down and at the two sides
  float cover = low * (.3 + .04 * narrow) + .07 * narrow + smoothstep(.2, .5, abs(uv.x - .5)) * .12;
  float dFar = smoothstep(.5, .72, far + cover * .8);
  float dNear = smoothstep(.56, .66, near + cover);
  float lit = fbm(q * 1.1 + vec2(-t * .04 + .07, 2.14) + warp * .8) * .82 + puff * .1; // the same layer, nudged: thicker towards the light = brighter
  vec3 col = mix(sky, vec3(.9, .95, 1.), dFar * .8);
  vec3 cloud = mix(vec3(.83, .89, 1.), vec3(1.), clamp(.72 + (near - lit) * 9., 0., 1.));
  col = mix(col, cloud, dNear);
  col = mix(edge, col, smoothstep(0., .14, uv.y) * (1. - smoothstep(mix(.7, .88, narrow), mix(.97, 1., narrow), uv.y)));
  // arrival: everything fills in from left to right
  gl_FragColor = vec4(mix(edge, col, smoothstep(0., .45, k * 1.5 - uv.x)), 1.);
}`

// Small glowing stars that float up through the sky (after the user's pin): mixed sizes, the tiny ones are plain dots. Spread by fixed steps, so no randomness between renders.
/* five ways to display the pass on desktop: name, then the small line written on the prop */
const FRAMES = [['Mat', ''], ['Gilded frame', ''], ['Leather pouch', 'Click to explore'], ['Spotlight shelf', 'Tap the pass to open'], ['Ticket slot', 'Tap to take your pass']] as const
const STARS = Array.from({ length: 22 }, (_, i) => {
  const s = [30, 6, 20, 5, 24, 7, 16, 5, 36, 6, 22][i % 11]
  return { dot: s < 12, style: { left: `${(i * 37 + 5) % 100}%`, top: `${(i * 53 + 11) % 92}%`, '--s': `${s}px`, '--d': `${9 + (i % 5) * 2.3}s`, '--w': `${-(i * 1.7) % 14}s`, '--c': ['#ffbe2e', '#ffd257', '#ff9d5c'][i % 3] } as CSSProperties }
})

// The sky is drawn at a third of the pixels (clouds are soft) and only while the section is on screen.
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
    const uR = gl.getUniformLocation(pr, 'r'), uT = gl.getUniformLocation(pr, 't'), uK = gl.getUniformLocation(pr, 'k')
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let raf = 0, on = false, t0 = 0, start = 0
    const size = () => { const w = Math.max(2, Math.round(c.clientWidth / 3)), h = Math.max(2, Math.round(c.clientHeight / 3)); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; gl.viewport(0, 0, w, h) } }
    const frame = (now: number) => {
      raf = 0; size()
      if (!t0) t0 = now
      if (goRef.current && !start) start = now
      const k = still ? 1 : start ? 1 - Math.pow(1 - Math.min(1, (now - start) / 3600), 3) : 0
      c.dataset.k = k.toFixed(2)
      gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, still ? 40 : (now - t0) / 1000 * .3) /* slow drift: the sky should barely move */; gl.uniform1f(uK, k)
      gl.drawArrays(gl.TRIANGLES, 0, 3)
      if (on && !still) raf = requestAnimationFrame(frame)
    }
    const io = new IntersectionObserver(([e]) => { on = e.isIntersecting; if (on && !raf) raf = requestAnimationFrame(frame) })
    io.observe(c)
    return () => { io.disconnect(); cancelAnimationFrame(raf) }
  }, [])
  return <canvas className="pr-sky" ref={ref} aria-hidden="true" />
}

export function PricingStudio() {
  const [sel, setSel] = useState(0)                    // the plan whose pass is open
  const [open, setOpen] = useState(false)
  const [frame, setFrame] = useState(3) // temporary: which way the pass is displayed on desktop, until one is picked
  const [seen, setSeen] = useState(false)              // the clouds roll in once the section is on screen
  const root = useRef<HTMLElement>(null), dlg = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setSeen(true); io.disconnect() } }, { threshold: 0.25 })
    if (root.current) io.observe(root.current)
    return () => io.disconnect()
  }, [])
  const show = (i: number, from: HTMLElement) => { // the big pass starts exactly over the small one: same place, size and angle
    const d = dlg.current, r = from.getBoundingClientRect(); if (!d) return
    d.style.setProperty('--fx', `${r.left + r.width / 2 - innerWidth / 2}px`); d.style.setProperty('--fy', `${r.top + r.height / 2 - innerHeight / 2}px`)
    d.style.setProperty('--fs', `${from.offsetWidth / 340}`)
    setSel(i); setOpen(true); d.classList.remove('is-out'); d.showModal()
  }
  const shut = () => dlg.current?.classList.add('is-out') // plays the way back, then closes (onAnimationEnd)
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--ry', `${(x - 0.5) * 14}deg`); c.setProperty('--rx', `${(0.5 - y) * 10}deg`); c.setProperty('--sx', `${x * 100}%`) }
  const big = PLANS[sel]
  return (
    <section data-frame={frame} className="sv pr" ref={root} data-in={seen} aria-labelledby="pr-h">
      <CloudSky go={seen} />
      <div className="pr-stars" aria-hidden="true">{STARS.map((st, i) => <i key={i} className={st.dot ? 'is-dot' : undefined} style={st.style}><b /></i>)}</div>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">Plans</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">One project at a fixed price, <br />or design and code every month.</p>
      </div>
      <div className="pr-pick" role="group" aria-label="Pass display">{FRAMES.map(([n], k) => <button key={n} type="button" aria-pressed={frame === k + 1} onClick={() => setFrame(k + 1)}>{k + 1} · {n}</button>)}</div>
      <div className="pp-row">
        {PLANS.map((p, i) => (
          <article className={`pp-card ${p.mat}`} key={p.key}>
            <div className="pp-main">
            <div className="pp-panel">
              <div className="pp-info">
                <div className="pp-id"><i className="pp-orb" aria-hidden="true" /><div><h3 className="pp-name">{p.name}</h3><p className="pp-sub">{p.sub}</p></div></div>
                <p className="pp-price"><span>$</span><b>0,000</b><small>{p.unit}</small></p>
              </div>
              <span className="pp-badge">{i ? <Sparkle /> : <i />}{p.tag}</span>
            </div>
            <a className={`pp-cta${i ? ' is-primary' : ''}`} href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>
            </div>
            {/* the display side: on desktop a framed stage for the pass, on phones it lies over the panel exactly as before */}
            <div className="pp-show">
              <span className="pp-prop" aria-hidden="true" /><span className="pp-hint" aria-hidden="true">{FRAMES[frame - 1][1]}</span>
              <button type="button" className={`pr-tuck ${p.mat}`} data-out={open && sel === i} style={{ '--w': `${i * 1.3}s` } as CSSProperties} onClick={e => show(i, e.currentTarget)} aria-haspopup="dialog" aria-label={`Open the ${p.name} pass to see what is included`}>
                <span className="pr-pass">
                  <span className="pr-pass-face"><i className="pp-orb" /><span className="pr-pass-top">{p.name}</span><span className="pr-pass-name">{i ? <>Design<br />pass</> : p.name}</span><span className="pr-pass-sub">Tap to open</span></span>
                  <span className="pr-pass-row"><span>Includes</span><b>{p.feats.length} things</b></span>
                  <span className="pr-bar" />
                </span>
              </button>
            </div>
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
              <p className="pr-big-price"><span>Price</span>$0,000<small>{big.unit}</small></p>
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
