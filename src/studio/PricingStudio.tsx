import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { LINKEDIN } from '../components/mascot/mascotLines.ts'
import { Particles, Sparkle } from './HeroStudio.tsx'
import './pricing-studio.css'

/* Pricing, built from the user's Figma frame "Pricing Version 2" (23 Dec): two cards, each with a pass standing inside its panel.
   The pass carries the plan's bullet points: a white paper ticket for the one-off project, a holographic ticket for the subscription
   (after the user's two pins). Tap a pass: it is pulled out of the card and swings to the middle of the screen over a blurred page.
   The sky behind is a WebGL shader (CloudSky). Draft copy; prices are placeholders. */
const PLANS = [
  { key: 'project', mat: 'is-paper', name: 'One project', sub: 'Fixed scope, fixed price', unit: '/ project', tag: 'One-off', cta: 'Start a project', pass: 'Project pass',
    feats: ['One flow, page or site, scoped up front', 'Designed in Figma', 'Built in front-end code if you need it', 'Figma files and code are yours', 'You work with me directly'] },
  { key: 'sub', mat: 'is-holo', name: 'Subscription', sub: 'Design and code, every month', unit: '/ month', tag: 'Monthly', cta: 'Start a subscription', pass: 'Design pass',
    feats: ['Unlimited requests in your queue', 'One or two active requests at a time', 'Design and front-end code', 'A design system kept up to date', 'AI skills set up for your team', 'Pause or stop any month'] },
]

const FRAG = `precision highp float;
uniform vec2 r; uniform float t, k;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float n(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 6; i++) { s += a * n(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
void main(){
  vec2 uv = gl_FragCoord.xy / r; vec2 p = vec2(uv.x * r.x / r.y, uv.y);
  // sky: white at both ends so the section blends into its neighbours, pale blue above, pink below
  vec3 sky = mix(vec3(.985, .88, .94), vec3(.82, .89, 1.), smoothstep(.18, .62, uv.y));
  sky = mix(vec3(1.), sky, smoothstep(0., .2, uv.y) * (1. - smoothstep(.72, .98, uv.y)));
  // two layers of cloud drifting right at different speeds; the far one is slower and softer
  float slide = (1. - k) * .9;
  vec2 q = p * vec2(1.25, 2.3) + vec2(-t * .022 + slide, 0.);
  float warp = fbm(q * .6 + 4.);
  float far = fbm(q * .8 + vec2(-t * .008, 7.) + warp * .5);
  float near = fbm(q * 1.5 + vec2(-t * .03, 2.) + warp * .9);
  float band = 1. - abs(uv.y - .36) * 1.9;                       // clouds gather in the lower middle
  float dFar = smoothstep(.5, .86, far + band * .28);
  float dNear = smoothstep(.52, .8, near * .75 + far * .2 + band * .3);
  float lit = fbm(q * 1.5 + vec2(-t * .03 + .06, 2.09) + warp * .9); // the same layer, nudged: where it is thicker towards the light
  vec3 col = mix(sky, vec3(.97, .975, 1.), dFar * .7);
  vec3 cloud = mix(vec3(.9, .9, .98), vec3(1.), smoothstep(-.06, .08, near - lit) * .6 + .5);
  col = mix(col, cloud, dNear * .96);
  // arrival: everything fills in from left to right
  float reveal = smoothstep(0., .45, k * 1.5 - uv.x);
  gl_FragColor = vec4(mix(vec3(1.), col, reveal), 1.);
}`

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
      gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, still ? 40 : (now - t0) / 1000); gl.uniform1f(uK, k)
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
  const show = (i: number, from: HTMLElement) => { // the big pass starts exactly over the small one: same place, size and angle
    const d = dlg.current, r = from.getBoundingClientRect(); if (!d) return
    d.style.setProperty('--fx', `${r.left + r.width / 2 - innerWidth / 2}px`); d.style.setProperty('--fy', `${r.top + r.height / 2 - innerHeight / 2}px`)
    d.style.setProperty('--fs', `${from.offsetWidth / Math.min(360, innerWidth - 48)}`)
    setSel(i); setOpen(true); d.classList.remove('is-out'); d.showModal()
  }
  const shut = () => dlg.current?.classList.add('is-out') // plays the way back, then closes (onAnimationEnd)
  const tilt = (e: React.PointerEvent<HTMLElement>) => { const r = e.currentTarget.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height, c = e.currentTarget.style; c.setProperty('--ry', `${(x - 0.5) * 14}deg`); c.setProperty('--rx', `${(0.5 - y) * 10}deg`); c.setProperty('--sx', `${x * 100}%`) }
  const big = PLANS[sel]
  return (
    <section className="sv pr" ref={root} aria-labelledby="pr-h">
      <CloudSky go={seen} />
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
                  <span className="pr-pass-top">{p.pass}</span>
                  <span className="pr-pass-name">{p.name}</span>
                  <span className="pr-pass-sub">Tap to open</span>
                  <span className="pr-bar" />
                </span>
              </button>
            </div>
            {i ? <a className="hs-wiza pp-wiza" href={LINKEDIN} target="_blank" rel="noreferrer"><i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" /><span className="hs-wiza-fx"><Particles /></span><span className="hs-wiza-label">{p.cta}</span></a>
              : <a className="pp-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{p.cta}</a>}
          </article>
        ))}
      </div>
      <dialog className="pr-dlg" ref={dlg} aria-label={`${big.name} pass`} onClick={e => { if (e.target === e.currentTarget) shut() }} onCancel={e => { e.preventDefault(); shut() }}
        onAnimationEnd={e => { if (e.animationName === 'pr-fly-out') { e.currentTarget.close(); e.currentTarget.classList.remove('is-out'); setOpen(false) } }}>
        <div className={`pr-fly ${big.mat}`}>
          <div className="pr-big" onPointerMove={tilt} onPointerLeave={e => e.currentTarget.removeAttribute('style')}>
            <p className="pr-big-top"><span>{big.pass}</span><span>Abhishek Kashid</span></p>
            <h3 className="pr-big-name">{big.name}</h3>
            <p className="pr-big-line">{big.sub}</p>
            <ul className="pr-big-list">{big.feats.map(f => <li key={f}>{f}</li>)}</ul>
            <div className="pr-big-foot">
              <p className="pr-big-price"><span>Price</span>$0,000<small>{big.unit}</small></p>
              <a className="pr-big-cta" href={LINKEDIN} target="_blank" rel="noreferrer">{big.cta}</a>
            </div>
            <span className="pr-bar" aria-hidden="true" />
          </div>
        </div>
        <button type="button" className="pr-x" onClick={shut}>Close</button>
      </dialog>
    </section>
  )
}
