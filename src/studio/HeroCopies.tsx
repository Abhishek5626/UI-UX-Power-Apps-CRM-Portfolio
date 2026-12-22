// Faithful copies of the hero references the user liked (round 1), with the studio's own words and work.
// No new design: each block follows its reference's layout, type, colour and effect. Art the reference drew
// itself is a marked slot (the user makes the art; I place it). Weave's yarn characters → Glint.
import type { ReactNode } from 'react'
import './hero-copies.css'

const Ph = ({ children }: { children: string }) => <span className="st-ph">[{children}]</span>
const H1 = 'A senior designer for teams that don’t have one yet.'
const SUB = 'I design and build websites and product UI for small teams of 10 to 50 people: research, Figma and front-end code, from one person.'
const LINKS = ['Services', 'How I work', 'Work', 'Plans', 'About']
const Art = ({ what, cls = '' }: { what: string; cls?: string }) => <div className={`hc-art ${cls}`} role="img" aria-label={`Art slot: ${what}`}><span>Art slot · {what}</span></div>
const Shot = ({ src = '/case-study-19/shot-patients.webp', cls = '' }: { src?: string; cls?: string }) => <img className={cls} src={src} alt="Client project screen, designed and built by Abhishek" />
const Brand = ({ cls = '' }: { cls?: string }) => <a className={`hc-brand ${cls}`} href="#/studio"><i />Abhishek Kashid</a>
const Nav = ({ cls, end }: { cls: string; end: ReactNode }) => (
  <header className={`hc-nav ${cls}`}><Brand /><nav>{LINKS.map(l => <a key={l} href="#offer">{l}</a>)}</nav><div className="hc-end">{end}</div></header>
)

export function HeroCopy({ n, glint }: { n: number; glint?: ReactNode }) {
  switch (n) {
    case 1: return ( // Reflect
      <section className="hc hc-reflect">
        <Nav cls="is-pill" end={<><a href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
        <div className="hc-center">
          <span className="hc-chip"><b>✦</b> Taking <Ph>N</Ph> clients for <Ph>MONTH</Ph></span>
          <h1>{H1}</h1><p>{SUB}</p>
          <div className="hc-row"><a className="hc-btn" href="#contact">Book an intro call</a><a className="hc-btn is-2" href="#work">See the work</a></div>
          <small>Free site audit. No call needed.</small>
        </div>
        <div className="hc-stage"><div className="hc-hole" /><Shot cls="hc-app" /></div>
      </section>
    )
    case 2: return ( // Wope
      <section className="hc hc-wope">
        <Nav cls="" end={<><a href="#contact">Free audit</a><a className="hc-btn is-ghost" href="#contact">Book a call</a></>} />
        <div className="hc-center">
          <h1>Design <span className="hc-key">+</span> code<br /><span className="hc-key">=</span> <em>one person.</em></h1>
          <p>{SUB}</p>
          <div className="hc-row"><a className="hc-btn is-ghost" href="#contact">Book an intro call</a><a className="hc-btn is-ghost" href="#work">See the work</a></div>
          <small>Free site audit <b>✦</b> No call needed</small>
        </div>
        <div className="hc-stage"><div className="hc-beams" /><div className="hc-window"><div className="hc-tabs"><i /><i /><i /><span>studio.abhishek</span></div><Shot src="/case-study-20/home.webp" /></div></div>
      </section>
    )
    case 3: return ( // Firecrawl
      <section className="hc hc-fire">
        <div className="hc-gridlines" aria-hidden="true"><i /><i /></div>
        <Nav cls="" end={<a className="hc-btn is-dark" href="#contact">Book a call</a>} />
        <div className="hc-center">
          <span className="hc-chip">Taking <Ph>N</Ph> clients for <Ph>MONTH</Ph> ›</span>
          <h1>A senior designer for teams that <em>don’t have one yet</em></h1>
          <p>{SUB}</p>
          <div className="hc-row"><a className="hc-btn" href="#contact">Book an intro call</a><a className="hc-btn is-dark" href="#work">See the work</a></div>
          <form className="hc-search" onSubmit={e => e.preventDefault()}><input placeholder="yourcompany.com" aria-label="Your website" /><div><span className="is-on">Audit</span><span>Redesign</span><span>Product UI</span><span>System</span><button aria-label="Send">→</button></div></form>
        </div>
      </section>
    )
    case 4: return ( // Havu
      <section className="hc hc-havu">
        <Nav cls="" end={<a className="hc-btn is-line" href="#contact">Get in touch</a>} />
        <h1 className="hc-type">I don’t just design it.</h1>
        <div className="hc-icons"><Art what="pixel icon" cls="is-tiny" /><Art what="pixel icon" cls="is-tiny" /><Art what="pixel icon" cls="is-tiny" /></div>
        <div className="hc-split"><p>Come to me before the problem is fully defined. Research, UX/UI design, front-end code and launch, from one person.</p><a className="hc-btn is-white" href="#contact">Talk to me about your project →</a></div>
        <div className="hc-marquee"><div>Design with code, research with evidence — I design the way your product solves problems. ⁄ Connecting craft with evidence, design with code. ⁄ </div></div>
        <Art what="illustration strip" cls="is-strip" />
      </section>
    )
    case 5: return ( // Hoplite
      <section className="hc hc-hop">
        <Nav cls="" end={<><a href="#contact">Free audit</a><a className="hc-btn is-dark" href="#contact">Book a call</a></>} />
        <div className="hc-ribbons" aria-hidden="true" />
        <div className="hc-left">
          <span className="hc-chip">Previously at <b>KPMG</b></span>
          <h1>{H1}</h1><p>Design and code from one person, for teams of 10 to 50.</p>
          <div className="hc-row"><a className="hc-btn is-dark" href="#contact">Book an intro call</a><a className="hc-btn is-white" href="#work">See the work</a></div>
        </div>
        <div className="hc-frame"><Shot src="/case-study-18/alerts.webp" /><Shot src="/case-study-19/shot-phone.webp" cls="hc-phone" /></div>
      </section>
    )
    case 6: return ( // Telli
      <section className="hc hc-telli">
        <Nav cls="" end={<><a className="hc-btn is-white" href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
        <div className="hc-center">
          <h1>A senior designer, for teams that don’t have one yet.</h1>
          <p>Websites and product UI for small teams of 10 to 50 — designed and built by one person.</p>
          <a className="hc-pill" href="#contact"><i /><span><b>Get a free site audit</b><small>What I’d fix first, in writing</small></span></a>
          <a className="hc-link" href="#contact">Or book an intro call →</a>
        </div>
        <Art what="painted landscape with two people, soft blue mist (Telli style)" cls="is-scene" />
      </section>
    )
    case 7: return ( // Arcade
      <section className="hc hc-arcade">
        <div className="hc-panel">
          <Nav cls="" end={<><a className="hc-btn is-white" href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
          <div className="hc-center"><h1>Senior design, without the hire.</h1><p>Websites and product UI, designed and built by one person.</p>
            <div className="hc-row"><a className="hc-btn" href="#contact">Book an intro call</a><a className="hc-btn is-white" href="#work">See the work</a></div></div>
        </div>
        <div className="hc-device"><div className="hc-bar"><i /><span /></div><Shot /></div>
      </section>
    )
    case 8: return ( // Runlayer
      <section className="hc hc-run">
        <Nav cls="" end={<a className="hc-btn is-dark" href="#contact">Book a call</a>} />
        <div className="hc-rings" aria-hidden="true" />
        <Art what="halftone hand, left" cls="is-hand-l" /><Art what="halftone hand, right" cls="is-hand-r" />
        <div className="hc-center"><h1>Any screen. Any stack.<br />One designer.</h1><p>Websites and product UI, designed in Figma and built in code.</p></div>
      </section>
    )
    case 9: return ( // ReadMe
      <section className="hc hc-readme">
        <Nav cls="is-centre" end={<><a href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
        <div className="hc-blueprint" aria-hidden="true" />
        <span className="hc-mono">01. TAKING CLIENTS</span>
        <div className="hc-box"><h1>Your product is better<br /><em>with a designer</em></h1></div>
        <form className="hc-email" onSubmit={e => e.preventDefault()}><input placeholder="yourcompany.com" aria-label="Your website" /><button className="hc-btn">Get a free audit →</button></form>
        <span className="hc-mono is-2">02. HOW I WORK</span>
        <div className="hc-box is-left"><h2>Design that works,<br /><em>built into your product</em></h2></div>
      </section>
    )
    case 10: return ( // Weave
      <section className="hc hc-weave">
        <Nav cls="" end={<><a className="hc-btn is-white" href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
        <div className="hc-contours" aria-hidden="true" />
        <div className="hc-center"><div className="hc-chars">{glint ?? <Art what="3D characters" />}</div>
          <h1>Abhishek is the design team you don’t have yet</h1>
          <p>Websites and product UI for small teams, designed and built by one person.</p>
          <a className="hc-btn" href="#contact">Book an intro call</a></div>
      </section>
    )
    case 11: return ( // Cap
      <section className="hc hc-cap">
        <Nav cls="is-pill" end={<><a className="hc-btn is-grey" href="#contact">Free audit</a><a className="hc-btn is-dark" href="#contact">Book a call</a></>} />
        <div className="hc-clouds" aria-hidden="true"><i /><i /><i /><i /><i /></div>
        <div className="hc-center">
          <span className="hc-chip">Taking clients for <Ph>MONTH</Ph>: <b>free site audit</b> ›</span>
          <span className="hc-eyebrow">Research. Design. Code.</span>
          <h1>Beautiful websites and product UI, owned by you.</h1>
          <p>{SUB}</p>
          <div className="hc-row"><a className="hc-btn is-white" href="#contact">Book an intro call</a><a className="hc-btn" href="#work">See the work</a></div>
          <small>First audit free. No call needed.</small>
        </div>
      </section>
    )
    default: return ( // 12 Finta
      <section className="hc hc-finta">
        <Nav cls="is-narrow" end={<><a href="#contact">Free audit</a><a className="hc-btn" href="#contact">Book a call</a></>} />
        <div className="hc-center">
          <span className="hc-chip">Taking <Ph>N</Ph> new clients for <Ph>MONTH</Ph> →</span>
          <h1>Senior design and code for small teams</h1>
          <p>Research, Figma and front-end code from one person. Live on a preview link in <Ph>N DAYS</Ph>.</p>
          <div className="hc-row"><a className="hc-btn" href="#contact">Book an intro call</a><a className="hc-link" href="#plans">Plans →</a></div>
          <small>For teams of 10 to 50 people.</small>
        </div>
        <div className="hc-card"><Shot src="/case-study-20/home.webp" /></div>
      </section>
    )
  }
}
export const HERO_COPIES = ['Reflect', 'Wope', 'Firecrawl', 'Havu', 'Hoplite', 'Telli', 'Arcade', 'Runlayer', 'ReadMe', 'Weave', 'Cap', 'Finta']
