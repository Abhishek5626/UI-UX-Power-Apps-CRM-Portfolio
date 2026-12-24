import { ChipIcon } from './ChipIcon.tsx'
import './testimonials-studio.css'

// Layout after reflect.app's "Wall of love": two faint arcs, badge, heading, then two rows of cards sliding in opposite directions.
// shortcut: the cards are placeholders, there are no real client quotes yet; replace QUOTES with real ones (name, role, words) before this goes live.
const QUOTES = Array.from({ length: 6 }, (_, k) => ({ name: 'Client name', role: 'Role, Company', text: `Placeholder ${k + 1}. A real quote from a client goes here, in their own words.` }))

function Row({ items, back }: { items: typeof QUOTES; back?: boolean }) {
  // the set is repeated once so the slide loops without a jump; the copy is hidden from screen readers
  return <div className="tm-row"><div className={`tm-track${back ? ' is-back' : ''}`}>
    {[0, 1].map(copy => items.map((q, k) => <figure className="tm-card" key={`${copy}-${k}`} aria-hidden={copy ? true : undefined}>
      <figcaption><span className="tm-ava" aria-hidden="true" /><span className="tm-who"><b>{q.name}</b><span>{q.role}</span></span></figcaption>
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
