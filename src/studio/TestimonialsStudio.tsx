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

// Small friendly cartoon faces (own drawing, not Apple Memoji): skin, hair colour and hair shape per card.
const FACES = [
  { skin: '#F2C7A5', hair: '#3B2A22', cut: 'short' }, { skin: '#D9A87E', hair: '#1F1A17', cut: 'side' }, { skin: '#8D5B3E', hair: '#151210', cut: 'curly' },
  { skin: '#F5D2B8', hair: '#B5651D', cut: 'long' }, { skin: '#C68B5E', hair: '#2B2420', cut: 'bun' }, { skin: '#E8B894', hair: '#6B4A35', cut: 'short' },
]
const HAIR: Record<string, string> = {
  short: 'M9 18c0-7 5-11 11-11s11 4 11 11c-2-3-6-5-11-5s-9 2-11 5z',
  side: 'M8 19c0-8 6-12 12-12 7 0 12 4 12 11-4-4-9-5-15-3-4 1-7 2-9 4z',
  curly: 'M8 19c-1-5 2-10 6-11 2-2 6-2 8-1 3-1 7 1 8 4 2 2 2 5 1 8-2-3-6-5-11-5s-9 2-12 5z',
  long: 'M8 30c-2-9-1-17 4-21 4-3 12-3 16 0 5 4 6 12 4 21l-3-1c1-5 0-9-2-12-3 2-7 3-12 3-2 3-3 6-2 10z',
  bun: 'M9 18c0-7 5-11 11-11s11 4 11 11c-2-3-6-5-11-5s-9 2-11 5zM16 6a4 4 0 1 1 8 0 4 4 0 0 1-8 0z',
}
function Face({ k }: { k: number }) {
  const f = FACES[k % FACES.length], id = `tmf${k}`
  return <svg className="tm-ava" viewBox="0 0 40 40" aria-hidden="true">
    <defs><radialGradient id={id} cx="38%" cy="32%" r="70%"><stop offset="0" stopColor="#fff" stopOpacity=".45" /><stop offset=".55" stopColor="#fff" stopOpacity="0" /></radialGradient></defs>
    <circle cx="20" cy="21" r="11" fill={f.skin} />
    <circle cx="20" cy="21" r="11" fill={`url(#${id})`} />
    <path d={HAIR[f.cut]} fill={f.hair} />
    <ellipse cx="16" cy="21" rx="1.3" ry="1.7" fill="#2a211c" /><ellipse cx="24" cy="21" rx="1.3" ry="1.7" fill="#2a211c" />
    <path d="M16.5 25.5q3.5 3 7 0" fill="none" stroke="#2a211c" strokeWidth="1.3" strokeLinecap="round" />
    <circle cx="13.5" cy="24.5" r="1.6" fill="#ff8a8a" opacity=".35" /><circle cx="26.5" cy="24.5" r="1.6" fill="#ff8a8a" opacity=".35" />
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
