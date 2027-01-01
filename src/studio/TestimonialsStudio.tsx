import { ChipIcon } from './ChipIcon.tsx'
import './testimonials-studio.css'

// Layout after reflect.app's "Wall of love": two faint arcs, badge, heading, then two rows of cards sliding in opposite directions.
// The user's clients' words as the user recalls them (1 Jan 2027). Names are withheld (NDA work); roles are the people who hired him.
const QUOTES = [
  { name: 'Name withheld', role: 'VP of Marketing', face: 0, text: 'He didn\u2019t just design what we asked for. He looked at where we were heading, questioned it, and steered us onto a better direction.' },
  { name: 'Name withheld', role: 'VP of Product', face: 1, text: 'The new experience is far more intuitive. Our customers got value from it straight away, and it showed up in our ARR.' },
  { name: 'Name withheld', role: 'Product Design Lead', face: 2, text: 'I loved the thought process behind every screen. Each decision started from the user, and he could explain why.' },
  { name: 'Name withheld', role: 'Director of Marketing', face: 3, text: 'The visuals lifted the whole platform. It finally looks as good as the product is, and people notice.' },
  { name: 'Name withheld', role: 'Head of Product', face: 4, text: 'His designs made sense to our customers, not just to us. The UX changed how people feel about the product.' },
  { name: 'Name withheld', role: 'Design Lead', face: 5, text: 'User-centred from the first sketch. He changed our course early, and it was the right call.' },
]

// Soft glass orbs in the site's pastel palette, each with a faint person mark: calm, anonymous (names are withheld), one hue pair per card.
const ORBS = [['#c9b8ff', '#8fb4ff'], ['#ffc7e0', '#c9b8ff'], ['#a9e4ff', '#b9c6ff'], ['#ffd9b8', '#ffb8d2'], ['#b8f0da', '#9fd0ff'], ['#e0c8ff', '#ffc2cf']]
function Face({ k }: { k: number }) {
  const [a, b] = ORBS[k % ORBS.length], id = `tmo${k}`
  return <svg className="tm-ava" viewBox="0 0 40 40" aria-hidden="true">
    <defs>
      <linearGradient id={`${id}g`} x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></linearGradient>
      <radialGradient id={`${id}h`} cx="32%" cy="26%" r="60%"><stop offset="0" stopColor="#fff" stopOpacity=".75" /><stop offset=".6" stopColor="#fff" stopOpacity="0" /></radialGradient>
      <clipPath id={`${id}c`}><circle cx="20" cy="20" r="20" /></clipPath>
    </defs>
    <g clipPath={`url(#${id}c)`}>
      <rect width="40" height="40" fill={`url(#${id}g)`} />
      <circle cx="20" cy="16" r="6" fill="#fff" opacity=".78" />
      <path d="M7 40c1.5-8 6.6-12 13-12s11.5 4 13 12z" fill="#fff" opacity=".78" />
      <rect width="40" height="40" fill={`url(#${id}h)`} />
    </g>
  </svg>
}

function Row({ items, back }: { items: typeof QUOTES; back?: boolean }) {
  // the set is repeated once so the slide loops without a jump; the copy is hidden from screen readers
  return <div className="tm-row"><div className={`tm-track${back ? ' is-back' : ''}`}>
    {[0, 1].map(copy => items.map((q, k) => <figure className="tm-card" key={`${copy}-${k}`} aria-hidden={copy ? true : undefined}>
      <figcaption><Face k={q.face} /><span className="tm-who"><b>{q.name}</b><span>{q.role}</span></span></figcaption>
      <blockquote>{q.text}</blockquote>
    </figure>))}
  </div></div>
}

export function TestimonialsStudio() {
  return <section className="sv tm" id="testimonials" aria-label="What clients say">
    <div className="sv-head tm-head">
      <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="heart" /></span></span><span className="hs-chip-text">Kind words</span></p>
      <h2 className="sv-h2">What clients say</h2>
      <p className="sv-body">Notes from people I&apos;ve worked with.</p>
    </div>
    <div className="tm-rows"><Row items={QUOTES.slice(0, 3).concat(QUOTES.slice(0, 3))} /><Row items={QUOTES.slice(3).concat(QUOTES.slice(3))} back /></div>
  </section>
}
