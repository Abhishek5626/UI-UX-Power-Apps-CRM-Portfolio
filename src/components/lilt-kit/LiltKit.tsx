import { useEffect, useId, useRef, useState, type KeyboardEvent, type ReactNode } from 'react'
import './lilt-kit.css'

/** Lilt's case-study figures, laid out like slides: Mira's statement headlines and colours, Brainly's walkthrough with
 *  connecting lines, NERVA's UI parts floating on a dashed canvas. Every phone screen and cropped part is a real capture of
 *  portfolio-outreach/p4-prototype (case_assets.py writes them). Controls are plain and labelled: tabs and a slider. */
const BASE = '/case-study-21'
const SCREEN: Record<string, string> = { onboarding: 'Goals', today: 'Today', practice: 'Practice', streak: 'Streak' }
const Ico = ({ n }: { n: string }) => <i className="lt-i" style={{ ['--i' as string]: `url(${BASE}/icons/${n}.svg)` }} aria-hidden="true" />
const safari = () => /^((?!chrome|android).)*safari/i.test(navigator.userAgent)
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches || safari()

const Phone = ({ src, alt, className = '' }: { src: string; alt: string; className?: string }) => (
  <div className={`lt-phone ${className}`}><img src={`${BASE}/${src}.webp`} alt={alt} loading="lazy" /></div>
)
const Part = ({ screen, n, alt }: { screen: string; n: number; alt: string }) => (
  <img className="lt-part" src={`${BASE}/parts/${screen}-${n}.webp`} alt={alt} loading="lazy" />
)
/** The Blender loops as the prototype plays them; Safari and reduced motion get the still frame. */
function Loop({ name, poster, label }: { name: string; poster: string; label: string }) {
  const [frozen] = useState(still)
  return frozen
    ? <img className="lt-loop" src={`${BASE}/media/${poster}.png`} alt={label} />
    : <video className="lt-loop" src={`${BASE}/media/${name}.webm`} poster={`${BASE}/media/${poster}.png`} autoPlay loop muted playsInline aria-label={label || undefined} aria-hidden={label ? undefined : true} />
}
/** "4 of 7" → the number in Geist, the rest in Newsreader italic, the way Mira sets its figures. */
const Num = ({ v }: { v: string }) => { const [n, ...rest] = v.split(' '); return <span className="lt-num">{n}{rest.length ? <em> {rest.join(' ')}</em> : null}</span> }
const Quote = ({ text, who }: { text: string; who: string }) => <blockquote className="lt-quote"><p>“{text}”</p><cite>{who}</cite></blockquote>

/** Labelled tabs with arrow keys between them (WAI-ARIA tabs pattern). */
function Tabs({ labels, i, set, label }: { labels: ReactNode[]; i: number; set: (j: number) => void; label: string }) {
  const id = useId()
  const refs = useRef<(HTMLButtonElement | null)[]>([])
  const keys = (e: KeyboardEvent) => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
    if (!d) return
    e.preventDefault()
    const j = (i + d + labels.length) % labels.length
    set(j)
    refs.current[j]?.focus()
  }
  return (
    <div className="lt-tabs" role="tablist" aria-label={label} onKeyDown={keys}>
      {labels.map((l, j) => (
        <button key={j} ref={(el) => { refs.current[j] = el }} id={`${id}-${j}`} type="button" role="tab" aria-selected={i === j} tabIndex={i === j ? 0 : -1} onClick={() => set(j)}>{l}</button>
      ))}
    </div>
  )
}

/** Mira's slide frame: the orb and name top left, a note top right. */
const SlideTop = ({ note }: { note: string }) => (
  <div className="lt-slide-top"><span className="lt-mark"><span className="lt-mark-orb"><Loop name="orb" poster="orb" label="" /></span>Lilt</span><span>{note}</span></div>
)
const n2 = (j: number) => String(j + 1).padStart(2, '0')

/* ---------------------------------------------------------------- hero and at a glance */
export function Cover() {
  return (
    <div className="lt">
      <figure className="lt-cover">
        <SlideTop note="Speaking coach · concept" />
        <h4 className="lt-st">Two minutes a day <br />to <em>speak up,</em> <span>calmly</span></h4>
        <div className="lt-cover-phones">
          <Phone src="goals-picked" alt="Goals: pick up to three things to get better at" className="is-side" />
          <Phone src="today" alt="Today: this week’s practice and one daily warm-up card" />
          <Phone src="streak" alt="Streak: the flame and a twelve-day count" className="is-side" />
        </div>
      </figure>
    </div>
  )
}

export function KeyFigures({ items }: { items: { v: string; k: string }[] }) {
  return (
    <div className="lt lt-span">
      <dl className="lt-stats">{items.map(({ v, k }) => <div key={k}><dt>{k}</dt><dd><Num v={v} /></dd></div>)}</dl>
    </div>
  )
}

/* ---------------------------------------------------------------- warm-up: one session */
const SESSION: { t: string; s: string; built: boolean }[] = [
  { t: 'Pick your goals', s: 'Once, at the start. Up to three.', built: true },
  { t: 'Question 1', s: 'Read a short paragraph out loud.', built: true },
  { t: 'Question 2', s: 'Answer in your own words.', built: false },
  { t: 'Question 3', s: 'Your goal, in a real setting.', built: false },
  { t: 'Light the flame', s: 'Today counts. See you tomorrow.', built: true },
]
export function Session() {
  return (
    <div className="lt">
      <ol className="lt-session">
        {SESSION.map((s, j) => (
          <li key={s.t} className={s.built ? 'is-built' : undefined}>
            <span className="lt-n">{n2(j)}</span>
            <b>{s.t}</b>
            <p>{s.s}</p>
            <span className="lt-chip">{s.built ? 'In the prototype' : 'Planned'}</span>
          </li>
        ))}
      </ol>
    </div>
  )
}

/* ---------------------------------------------------------------- listening: references by screen */
export type Ref = { img: string; app: string; took: string; screen: string; n: number }
export function References({ items }: { items: Ref[] }) {
  const screens = [...new Set(items.map((x) => x.screen))]
  const [i, setI] = useState(0)
  return (
    <div className="lt">
      <div className="lt-panel lt-stack">
        <Tabs label="Lilt screens" i={i} set={setI} labels={screens.map((s) => <>{SCREEN[s]} <span className="lt-count">{items.filter((x) => x.screen === s).length}</span></>)} />
        <ul className="lt-stack" role="tabpanel" aria-label={`References for ${SCREEN[screens[i]]}`}>
          {items.filter((x) => x.screen === screens[i]).map((r) => (
            <li key={r.img} className="lt-item lt-ref">
              <figure><div className="lt-frame is-shot"><img src={`${BASE}/refs/${r.img}.webp`} alt={`${r.app} screen`} loading="lazy" /></div><figcaption>{r.app}, from Mobbin</figcaption></figure>
              <figure><div className="lt-frame"><Part screen={r.screen} n={r.n} alt={`The part of Lilt’s ${SCREEN[r.screen]} screen it shaped`} /></div><figcaption>Lilt, {SCREEN[r.screen]}</figcaption></figure>
              <div className="lt-ref-copy"><h4 className="lt-title">{r.app}</h4><p>{r.took}</p></div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- run-through: Brainly's flow, every step open */
export type Moment = { title: string; text: string; shots: { img: string; alt: string }[] }
export function Journey({ moments }: { moments: Moment[] }) {
  return (
    <div className="lt">
      <ol className="lt-journey">
        {moments.map((m, j) => (
          <li key={m.title} className={j % 2 ? 'is-flip' : undefined}>
            <div className="lt-journey-copy">
              <span className="lt-n">{n2(j)}</span>
              <h4 className="lt-title">{m.title}</h4>
              <p>{m.text}</p>
            </div>
            <span className="lt-node" aria-hidden="true" />
            <div className="lt-journey-shots">{m.shots.map((s) => <Phone key={s.img} src={s.img} alt={s.alt} />)}</div>
          </li>
        ))}
      </ol>
    </div>
  )
}

/* ---------------------------------------------------------------- coach's notes: NERVA's dashed canvas */
export type Note = { screen: string; n: number; title: string; text: string; from: string }
export function CoachNotes({ items }: { items: Note[] }) {
  return (
    <div className="lt">
      <ul className="lt-canvas">
        {items.map((x) => (
          <li key={x.title}>
            <div className="lt-float"><Part screen={x.screen} n={x.n} alt={`The part of the ${SCREEN[x.screen]} screen this note explains`} /></div>
            <h4 className="lt-title">{x.title}</h4>
            <p>{x.text}</p>
            <p className="lt-meta">From {x.from}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}

/* ---------------------------------------------------------------- finding the motion: Mira's wave of rounds */
export type Round = { title: string; short: string; what: string; imgs?: string[]; video?: boolean; verdict: string }
export function MotionRounds({ rounds }: { rounds: Round[] }) {
  const xs = rounds.map((_, j) => 125 + j * 250), ys = rounds.map((_, j) => (j % 2 ? 78 : 34))
  const d = `M0,56 C60,56 70,${ys[0]} ${xs[0]},${ys[0]}` + xs.slice(1).map((x, j) => ` C${xs[j] + 125},${ys[j]} ${x - 125},${ys[j + 1]} ${x},${ys[j + 1]}`).join('') + ` C${xs[xs.length - 1] + 70},${ys[ys.length - 1]} 940,56 1000,56`
  return (
    <div className="lt">
      <div className="lt-panel lt-stack lt-gap-24">
        <div className="lt-wave" aria-hidden="true">
          <svg viewBox="0 0 1000 112" preserveAspectRatio="none"><path d={d} /></svg>
          {rounds.map((r, j) => <span key={r.title} style={{ left: `${xs[j] / 10}%`, top: `${(ys[j] / 112) * 100}%` }} />)}
        </div>
        <ol className="lt-wave-labels">
          {rounds.map((r, j) => <li key={r.title}><span className="lt-chip">Round {j + 1}</span><b>{r.title}</b><small>{r.short}</small></li>)}
        </ol>
        <ol className="lt-stack">
          {rounds.map((r, j) => (
            <li key={r.title} className="lt-item lt-round">
              <div className={`lt-frame lt-round-art ${r.video ? 'is-sky' : ''}`}>
                {r.video ? (
                  <>
                    <div className="lt-round-orb"><Loop name="orb" poster="orb" label="The Blender orb" /></div>
                    <div className="lt-round-flame"><Loop name="flame-loop" poster="flame" label="The Blender flame" /></div>
                  </>
                ) : r.imgs!.map((src) => <img key={src} src={`${BASE}/rounds/${src}.webp`} alt={`Round ${j + 1}: ${r.title}`} loading="lazy" />)}
              </div>
              <div className="lt-round-copy">
                <h4 className="lt-title">Round {j + 1}: {r.title}</h4>
                <p>{r.what}</p>
                <Quote text={r.verdict} who="The reviewer, on this round" />
              </div>
            </li>
          ))}
        </ol>
      </div>
    </div>
  )
}

/** Both final loops, played and paused together, with a labelled frame slider. Both are 120 frames, 4 seconds at 30 fps. */
export function FilmStrip() {
  const orb = useRef<HTMLVideoElement>(null), flame = useRef<HTMLVideoElement>(null)
  const [f, setF] = useState(0)
  const [play, setPlay] = useState(false)
  const [frozen] = useState(safari)
  useEffect(() => {
    const vids = [orb.current, flame.current]
    if (!play) { vids.forEach((v) => v?.pause()); return }
    vids.forEach((v) => v?.play())
    let raf = 0
    const tick = () => { if (orb.current) setF(Math.floor(orb.current.currentTime * 30) % 120); raf = requestAnimationFrame(tick) }
    tick()
    return () => cancelAnimationFrame(raf)
  }, [play])
  const seek = (n: number) => { setPlay(false); setF(n); [orb.current, flame.current].forEach((v) => { if (v) v.currentTime = n / 30 }) }
  if (frozen) return <div className="lt"><div className="lt-panel"><img className="lt-strip-still" src={`${BASE}/rounds/blender-flame.webp`} alt="Eight frames of the Blender flame across its loop" /></div></div>
  return (
    <div className="lt">
      <div className="lt-panel lt-stack">
        <div className="lt-pair">
          <figure><div className="lt-frame is-sky is-tall"><video ref={orb} src={`${BASE}/media/orb.webm`} muted loop playsInline preload="auto" aria-label="The Blender orb" /></div><figcaption>The orb</figcaption></figure>
          <figure><div className="lt-frame is-sky is-tall"><video ref={flame} src={`${BASE}/media/flame-loop.webm`} muted loop playsInline preload="auto" aria-label="The Blender flame" /></div><figcaption>The flame</figcaption></figure>
        </div>
        <div className="lt-film-ctl">
          <button type="button" className="lt-btn is-primary" onClick={() => setPlay((p) => !p)}><Ico n={play ? 'pause-fill' : 'play-fill'} />{play ? 'Pause' : 'Play'}</button>
          <label className="lt-slider">
            <span>Frame <b>{f + 1}</b> of 120</span>
            <input type="range" min={0} max={119} value={f} onChange={(e) => seek(+e.target.value)} />
          </label>
        </div>
      </div>
    </div>
  )
}

export function Recipe({ items }: { items: { name: string; steps: [string, string][] }[] }) {
  return (
    <div className="lt">
      <div className="lt-panel lt-two">
        {items.map((x) => (
          <section key={x.name} className="lt-item">
            <h4 className="lt-title">{x.name}</h4>
            <ol className="lt-numbered">{x.steps.map(([t, p], j) => <li key={t}><span className="lt-n">{n2(j)}</span><div><b>{t}</b><p>{p}</p></div></li>)}</ol>
          </section>
        ))}
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- takes: each review round */
export type Take = { tag: string; screen: string; said: string; did: string; before: string; after: string; wide?: boolean }
export function Takes({ items }: { items: Take[] }) {
  const [i, setI] = useState(0)
  const t = items[i]
  return (
    <div className="lt">
      <div className="lt-panel lt-stack">
        <Tabs label="Review rounds" i={i} set={setI} labels={items.map((x) => x.tag)} />
        <div className="lt-item lt-take" role="tabpanel" aria-label={t.tag} key={t.tag}>
          <Quote text={t.said} who={`The reviewer, on ${t.screen}`} />
          <p><b>What changed.</b> {t.did}</p>
          <div className={`lt-pair ${t.wide ? 'is-wide' : ''}`}>
            <figure><div className="lt-frame is-tall"><img src={`${BASE}/${t.before}.webp`} alt={`Before: ${t.tag}`} loading="lazy" /></div><figcaption>Before</figcaption></figure>
            <figure><div className="lt-frame is-tall"><img src={`${BASE}/${t.after}.webp`} alt={`After: ${t.tag}`} loading="lazy" /></div><figcaption>After</figcaption></figure>
          </div>
        </div>
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- voice kit: Mira's type and colour slide */
// name, values shown, use, swatch (defaults to the value)
const COLOURS: [string, string, string, string?][] = [
  ['Blue', '#3B6FE0', 'The one main button, ticks and links'], ['Ink', '#141414', 'Words and today’s marker'],
  ['Pastels', 'Peach, butter, aqua, lilac', 'Goals, days and progress', 'linear-gradient(90deg, #FFD6BE, #FFECB4, #B8EEE5, #D8CDFF)'],
  ['Flame', '#FFC03D to #E9631E', 'The streak, nothing else', 'linear-gradient(160deg, #FFC03D, #E9631E)'],
]
const RULES: [string, string][] = [
  ['Still objects, inner flow', 'The orb never bounces. Only the colour inside it moves.'],
  ['Motion answers something', 'The orb speeds up while you speak; the flame lights when today counts.'],
  ['One moment at a time', 'The flame, then the number, then Thursday. Never all at once.'],
]
export function VoiceKit() {
  return (
    <div className="lt">
      <div className="lt-stack">
        <section className="lt-kit-slide">
          <SlideTop note="Type and colour" />
          <div className="lt-kit-body">
            <div className="lt-kit-type">
              <span className="lt-kit-aa" aria-hidden="true">Aa</span>
              <p><em>Newsreader</em>, for headings you read slowly</p>
              <p><b>Geist</b>, for every number, label and line of text</p>
            </div>
            <div className="lt-kit-colour">
              <h4 className="lt-st is-small">One blue, <em>bright</em> <span>pastels</span></h4>
              <ul>
                {COLOURS.map(([n, hex, use, sw], j) => (
                  <li key={n} style={{ ['--c' as string]: sw ?? hex, ['--x' as string]: j }}><span className="lt-kit-dot" aria-hidden="true" /><b>{n}</b><small>{hex}</small><em>{use}</em></li>
                ))}
                <li className="is-sky" style={{ ['--x' as string]: COLOURS.length }}><span className="lt-kit-dot" aria-hidden="true" /><b>Sky</b><small>#C2C4FF to #FFD3C4</small><em>Behind the coach</em></li>
              </ul>
            </div>
          </div>
        </section>
        <div className="lt-two">
          <section className="lt-item">
            <h4 className="lt-title">Icons</h4>
            <div className="lt-kit-icons">{['home-5-fill', 'mic-fill', 'bar-chart-box-line', 'user-line', 'fire-fill'].map((n) => <span key={n}><Ico n={n} /></span>)}</div>
            <p>Remix Icon, filled for the current tab and line for the rest. Content icons stay small and one colour.</p>
          </section>
          <section className="lt-item">
            <h4 className="lt-title">Motion rules</h4>
            <ol className="lt-rules">{RULES.map(([t, p]) => <li key={t}><b>{t}</b><p>{p}</p></li>)}</ol>
          </section>
        </div>
      </div>
    </div>
  )
}

/* ---------------------------------------------------------------- next session */
export function Targets({ items }: { items: { v: string; k: string; how: string }[] }) {
  return (
    <div className="lt lt-span">
      <ul className="lt-targets">
        {items.map((t) => (
          <li key={t.k}>
            <Num v={t.v} />
            <p className="lt-target-k">{t.k}</p>
            <p className="lt-target-how"><b>How a pilot checks it.</b> {t.how}</p>
          </li>
        ))}
      </ul>
    </div>
  )
}

export function DemoPath({ steps }: { steps: { img: string; t: string }[] }) {
  return (
    <div className="lt">
      <ol className="lt-demo">
        {steps.map((s, j) => <li key={s.t}><Phone src={s.img} alt={s.t} /><p><span className="lt-n">{n2(j)}</span>{s.t}</p></li>)}
      </ol>
    </div>
  )
}

export function Limits({ items }: { items: { icon: string; t: string; p: string; tag: string }[] }) {
  return (
    <div className="lt">
      <ul className="lt-panel lt-stack">
        {items.map((x) => (
          <li key={x.t} className="lt-item lt-limit"><span className="lt-icon"><Ico n={x.icon} /></span><div><b>{x.t}</b><p>{x.p}</p></div><span className="lt-chip">{x.tag}</span></li>
        ))}
      </ul>
    </div>
  )
}

export function Tests({ items }: { items: [string, string][] }) {
  return (
    <div className="lt">
      <ol className="lt-panel lt-three">
        {items.map(([t, p], j) => (
          <li key={t} className="lt-item"><span className="lt-n">{n2(j)}</span><h4 className="lt-title">{t}</h4><p>{p}</p></li>
        ))}
      </ol>
    </div>
  )
}
