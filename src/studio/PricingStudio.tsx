import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

/* Pricing, built from the user's Figma frame "Pricing Version 2" (23 Dec): two cards, each with a pass standing inside its panel.
   The pass carries the plan's bullet points: a white paper ticket for the one-off project, a golden pass for the subscription
   (after the user's pins). Tap a pass: it is pulled out of the card and swings to the middle of the screen over a blurred page.
   The sky behind is a WebGL shader (CloudSky). Draft copy; prices are placeholders. */
const PLANS = [
  { key: 'project', mat: 'is-paper', name: 'One project', sub: 'Fixed scope, fixed price', unit: '/ project', tag: 'One-off', cta: 'Start a project', pass: 'Project pass', top: ['One flow, page or site, scoped up front', 'Designed in Figma, built in code', 'Figma files and code are yours'],
    feats: ['One flow, page or site, scoped up front', 'Designed in Figma', 'Built in front-end code if you need it', 'Figma files and code are yours', 'You work with me directly'] },
  { key: 'sub', mat: 'is-gold', name: 'Subscription', sub: 'Design and code, every month', unit: '/ month', tag: 'Monthly', cta: 'Start a subscription', pass: 'Design pass', top: ['Unlimited requests in your queue', 'Design and front-end code', 'Pause or stop any month'],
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
  vec3 sky = mix(vec3(.965, .975, 1.), vec3(.8, .885, 1.), smoothstep(0., .4, uv.y));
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
  vec3 col = mix(sky, vec3(.9, .95, 1.), dFar * .45); // only a far haze now: the clouds themselves are the Blender sprites above this canvas
  vec3 cloud = mix(vec3(.91, .945, 1.), vec3(1.), clamp(.72 + (near - lit) * 9., 0., 1.));
  col = mix(col, cloud, dNear * .22);
  col = mix(edge, col, smoothstep(0., .14, uv.y) * (1. - smoothstep(mix(.7, .88, narrow), mix(.97, 1., narrow), uv.y)));
  // arrival: everything fills in from left to right
  gl_FragColor = vec4(mix(edge, col, smoothstep(0., .45, k * 1.5 - uv.x)), 1.);
}`

// Small glowing stars that float up through the sky (after the user's pin): mixed sizes, the tiny ones are plain dots. Spread by fixed steps, so no randomness between renders.
/* which sprite, left %, top %, width %, opacity, seconds for one sway */
const CLOUDS = [[2, -6, 14, 30, .5, 150], [1, 70, 8, 34, .55, 170], [5, 30, 30, 44, .7, 130], [4, -14, 44, 40, .85, 110], [3, 78, 40, 38, .85, 120], [1, 22, 74, 62, .95, 90], [2, 60, 80, 56, .9, 100]] as const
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
      {/* Blender volume renders, far to near: smaller, fainter and slower at the back so the sky has depth */}
      <div className="pr-clouds" data-on={seen} aria-hidden="true">{CLOUDS.map(([n, x, y, w, o, d], i) => <img key={i} src={`/studio/clouds/cloud-${n}.webp`} alt="" loading="lazy" style={{ left: `${x}%`, top: `${y}%`, width: `${w}%`, '--o': o, '--from': `${x < 40 ? -1 : 1}${Math.round(o * 46)}%`, '--dl': `${(.5 + i * .28).toFixed(2)}s`, '--b': `${((1 - o) * 4).toFixed(1)}px`, animationDuration: `${d}s`, animationDelay: `${-d * (i * .17 % 1)}s` } as CSSProperties} />)}</div>
      <div className="pr-stars" aria-hidden="true">{STARS.map((st, i) => <i key={i} className={st.dot ? 'is-dot' : undefined} style={st.style}><b /></i>)}</div>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">Plans</span></p>
        <h2 className="sv-h2" id="pr-h">Pricing</h2>
        <p className="sv-body">One project at a fixed price, <br />or design and code every month.</p>
      </div>
      <div className="pp-row">
        {PLANS.map((p, i) => (
          <article className={`pp-card ${p.mat}`} key={p.key}>
            <div className="pp-panel">
              <div className="pp-info">
                <div className="pp-id"><i className="pp-orb" aria-hidden="true" /><div><h3 className="pp-name">{p.name}</h3><p className="pp-sub">{p.sub}</p></div></div>
                <p className="pp-price"><span>$</span><b>0,000</b><small>{p.unit}</small></p>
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
              {p.top.map(f => <li key={f}><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="10" /><path d="M6 10.4l2.7 2.7L14.2 7.4" /></svg>{f}</li>)}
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
