import { useEffect, useState, type ReactNode } from 'react'
import '../design-system/design-system.css'
import './studio.css'

/** Placeholder: a fact only Abhishek can fill in. Shown tinted so it cannot ship unnoticed. */
const Ph = ({ children }: { children: string }) => <span className="st-ph">[{children}]</span>

const I = ({ d }: { d: string }) => <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d} /></svg>
const CHECK = 'M5 12.5l4.5 4.5L19 7.5'

const today = [
  ['Freelance marketplaces', 'Quick to start, but you brief someone new each time, and the design rarely reaches working code.', 'M4 7h16M4 12h16M4 17h10', 'One person who stays, from brief to code.'],
  ['A design agency', 'Strong teams, priced and paced for bigger budgets. Your project shares them with many others.', 'M4 20V8l8-4 8 4v12M9 20v-6h6v6', 'Senior work at a small-team size and pace.'],
  ['A full-time hire', 'Right once design work never stops. Before that it means a long search and a full salary for part-time need.', 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM5 20a7 7 0 0 1 14 0', 'Start this month, pause when the work does.'],
  ['Templates and DIY', 'Cheap and fast. The site ends up looking like everyone else’s, and the product screens stay unsolved.', 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z', 'A site and product that look like you.'],
] as const

const offer = [
  ['Website', 'A redesigned site that says what you do in one read, built and ready to launch.', 'M3 5h18v14H3zM3 9h18', '/case-study-20/home.webp'],
  ['Product UI', 'The screens your customers use every day, made clear and consistent.', 'M4 4h16v16H4zM9 4v16', '/case-study-18/alerts.webp'],
  ['Design system', 'Colours, type, spacing and components your team can keep building with.', 'M12 3l9 5-9 5-9-5 9-5ZM3 13l9 5 9-5', '/case-study-21/onboarding.webp'],
  ['Working prototype', 'A clickable build on Vercel, so you can test with real people before you commit.', 'M8 5l11 7-11 7V5Z', '/case-study-19/shot-patients.webp'],
] as const

const steps = [
  ['Free site audit', 'I go through your current site or product and send what I would fix first, before any call.'],
  ['Scope', 'A short call to agree on the goal, the screens and the timeline.'],
  ['Design', 'A few directions in Figma, then the chosen one refined with you.'],
  ['Build', 'I code it in React or your stack and share a preview link.'],
  ['Hand-off', 'Code, the Figma file and a small design system your team owns.'],
] as const

const work = [
  ['case-study-18', 'Agent Control Room', 'Operations dashboard for AI agents', '/case-study-18/alerts.webp', 'https://agentcontrolroom.vercel.app'],
  ['case-study-19', 'Clinic Copilot', 'Front-desk tool for a small clinic', '/case-study-19/shot-patients.webp', 'https://clinic-copilot-concept.vercel.app'],
  ['case-study-20', 'Keel', 'Money hub for personal finances', '/case-study-20/home.webp', 'https://keel-hub.vercel.app'],
] as const

const plans = [
  { t: 'Site audit', p: <>Free</>, b: 'What I would fix first on your site, sent as a short write-up.', cta: 'Ask for an audit', main: false, inc: ['Written review of your site', 'Top fixes, in order', 'No call needed'] },
  { t: 'Project', p: <>from <Ph>PRICE</Ph></>, b: 'A fixed scope, like a website redesign or one product flow, designed and built.', cta: 'Scope a project', main: true, inc: ['Research and Figma design', 'Front-end build and preview link', 'Hand-off with design system'] },
  { t: 'Monthly', p: <><Ph>PRICE</Ph> / month</>, b: 'Ongoing design and front-end, one request at a time. Pause when you need to.', cta: 'Book an intro call', main: false, inc: ['One request at a time', 'Design and code', 'Pause any month'] },
]

const faq: [string, ReactNode][] = [
  ['Do you work with teams outside India?', <>Yes. I work with teams in Canada, the UK, Germany, Australia and the US, async first, with call hours that overlap yours: <Ph>CALL HOURS</Ph>.</>],
  ['Can you sign an NDA?', <>Yes, before you share anything.</>],
  ['How soon do I see work?', <>First directions arrive within <Ph>N DAYS</Ph> of the scope call.</>],
  ['Do you only design, or also build?', <>Both. I design in Figma and ship the front-end code, so nothing gets lost between the two.</>],
  ['What do I need to prepare?', <>A link to your current site or product, and half an hour to talk about your customers.</>],
]

const Head = ({ tag, title, body }: { tag: string; title: string; body?: string }) => (
  <header className="st-head">
    <span className="ds-tag is-accent">{tag}</span>
    <h2 className="ds-headline">{title}</h2>
    {body ? <p className="ds-body-lg">{body}</p> : null}
  </header>
)
const Audit = () => (
  <form className="ds-field st-audit" onSubmit={e => e.preventDefault()}>
    <input type="url" placeholder="yourcompany.com" aria-label="Your website address" />
    <button className="ds-button is-sm" type="submit">Get a free audit</button>
  </form>
)
const Ctas = () => (
  <div className="st-ctas">
    <a className="ds-button" href="#contact">Book an intro call</a>
    <a className="ds-button is-secondary" href="#work">See the work</a>
  </div>
)
const Shot = ({ cls = '' }: { cls?: string }) => (
  <div className={`st-bezel st-hero-shot ${cls}`}><img src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" /></div>
)

const links = ['Offer', 'Process', 'Work', 'Plans', 'FAQ']
function Nav({ v }: { v: number }) {
  if (!v) return null
  const brand = <a className="st-brand ds-title-md" href="#/studio">Abhishek Kashid <span>Studio</span></a>
  const book = <a className={`ds-button is-sm${v === 5 ? ' is-secondary' : ''}`} href="#contact">Book a call</a>
  const ls = <nav className="st-links-row" aria-label="Sections">{links.map(l => <a key={l} href={`#${l.toLowerCase()}`}>{l}</a>)}</nav>
  return (
    <header className={`st-nav is-v${v}`}>
      {brand}
      {v === 3 ? null : v === 4 ? <nav className="ds-glass-tabs" aria-label="Sections">{links.map((l, i) => <a key={l} href={`#${l.toLowerCase()}`} aria-pressed={i === 0}>{l}</a>)}</nav> : ls}
      <div className="st-nav-end">{v === 4 ? <span className="ds-badge is-success">Taking clients</span> : null}{book}</div>
    </header>
  )
}

function Hero({ v }: { v: number }) {
  return (
    <section className={`st-hero is-v${v}`}>
      <div className="st-hero-text">
        <span className="ds-tag is-accent">Design as a service · a one-person studio</span>
        <h1 className="ds-display">A senior designer for teams that don’t have one yet.</h1>
        <p className="ds-body-lg">I’m Abhishek. I design and build websites and product UI for small teams of 10 to 50 people: research, Figma and front-end code, from one person.</p>
        {v === 4 ? <Audit /> : <Ctas />}
        {v === 5 ? <ol className="st-chips">{['Free audit', 'Design in Figma', 'Built in code'].map((t, i) => <li key={t} className="ds-tag"><b>{i + 1}</b>{t}</li>)}</ol> : null}
        <p className="ds-label">Taking <Ph>N</Ph> new clients for <Ph>MONTH</Ph></p>
      </div>
      {v === 2 ? null : <Shot cls={v === 3 ? 'is-tilt' : ''} />}
    </section>
  )
}

function Today({ v }: { v: number }) {
  const head = <Head tag="Today" title="What small teams use today, and where it falls short." />
  if (v === 4) return (
    <section className="st-sec is-v4">{head}
      <div className="st-vs">
        <div className="st-bezel"><div className="st-copy"><span className="ds-label">Today</span>{today.map(([t, b]) => <p key={t} className="ds-body-md"><b>{t}.</b> {b}</p>)}</div></div>
        <div className="st-bezel is-us"><div className="st-copy"><span className="ds-label">With this studio</span>{today.map(([t, , , u]) => <p key={t} className="ds-body-md st-check"><I d={CHECK} />{u}</p>)}</div></div>
      </div>
    </section>
  )
  return (
    <section className={`st-sec is-v${v}`}>{head}
      <div className={`st-grid ${v === 2 ? 'is-list' : v === 3 ? 'is-2' : 'is-4'}`}>
        {today.map(([t, b, d], i) => (
          <article className={`st-bezel st-card${v === 2 || v === 3 ? ' is-row' : ''}`} key={t}>
            {v === 1 ? null : <div className="st-art" aria-hidden="true"><I d={d} /></div>}
            <div className="st-copy">
              {v === 1 ? <span className="ds-label st-num">0{i + 1}</span> : null}
              {v === 5 ? <span className="ds-badge is-warning">Falls short</span> : null}
              <h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}

function Offer({ v }: { v: number }) {
  const [tab, setTab] = useState(0)
  const head = <Head tag="The offer" title="One person, from first sketch to shipped code." body="You get a designer who also builds, so what you approve in Figma is what goes live." />
  if (v === 3) return (
    <section className="st-sec is-v3" id="offer">{head}
      <ul className="st-checklist">{offer.map(([t, b]) => <li key={t}><I d={CHECK} /><div><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div></li>)}</ul>
    </section>
  )
  if (v === 4) return (
    <section className="st-sec is-v4" id="offer">{head}
      <div className="st-tabs-wrap">
        <div className="ds-glass-tabs" role="tablist">{offer.map(([t], i) => <button key={t} role="tab" aria-selected={tab === i} onClick={() => setTab(i)}>{t}</button>)}</div>
        <article className="st-bezel st-card is-row is-tabpanel">
          <div className="st-art is-shot"><img src={offer[tab][3]} alt="" /></div>
          <div className="st-copy"><h3 className="ds-title-lg">{offer[tab][0]}</h3><p className="ds-body-md">{offer[tab][1]}</p></div>
        </article>
      </div>
    </section>
  )
  return (
    <section className={`st-sec is-v${v}`} id="offer">{head}
      <div className={`st-grid ${v === 1 ? 'is-bento' : v === 2 ? 'is-4' : 'is-2'}`}>
        {offer.map(([t, b, d, img], i) => (
          <article className="st-bezel st-card" key={t}>
            {v === 2 ? <div className="st-art" aria-hidden="true"><I d={d} /></div> : null}
            {v === 5 || (v === 1 && i === 0) ? <div className="st-art is-shot"><img src={img} alt="" loading="lazy" /></div> : null}
            <div className="st-copy">{v === 0 ? <span className="ds-label">0{i + 1}</span> : null}<h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div>
          </article>
        ))}
      </div>
    </section>
  )
}

function Steps({ v }: { v: number }) {
  const list = (
    <ol className={`st-steps is-v${v}`}>
      {steps.map(([t, b], i) => (
        <li key={t} className={v === 2 ? 'st-bezel' : ''}>
          <div className={v === 2 ? 'st-copy' : 'st-step'}>
            <span className={v === 5 ? 'st-bignum' : 'ds-label st-num'}>{v === 5 ? `0${i + 1}` : `0${i + 1} / 05`}</span>
            <h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>
          </div>
        </li>
      ))}
    </ol>
  )
  const head = <Head tag="How it works" title="Five steps, starting with a free look at your site." />
  return (
    <section className={`st-sec is-v${v}`} id="process">
      {v === 3 ? <div className="st-split"><div className="st-split-head">{head}</div>{list}</div> : <>{head}{list}</>}
    </section>
  )
}

function Work({ v }: { v: number }) {
  const head = <Head tag="Work" title="Recent client work." body="Paid freelance projects for small teams, shared under NDA." />
  const linksFor = (id: string, live: string) => <div className="st-links"><a className="ds-button is-secondary is-sm" href={`#/${id}`}>Case study</a><a className="ds-button is-ghost is-sm" href={live} target="_blank" rel="noreferrer">Live prototype</a></div>
  if (v === 5) return (
    <section className="st-sec is-v5" id="work">{head}
      <div className="st-rows">{work.map(([id, t, b, , live]) => <div className="st-row" key={id}><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>{linksFor(id, live)}</div>)}</div>
    </section>
  )
  return (
    <section className={`st-sec is-v${v}`} id="work">{head}
      <div className={`st-grid ${v === 1 ? 'is-feature' : v === 2 ? 'is-list' : 'is-3'}`}>
        {work.map(([id, t, b, img, live], i) => (
          <article className={`st-bezel st-card${v === 2 ? ` is-row${i % 2 ? ' is-flip' : ''}` : ''}${v === 3 ? ' is-overlay' : ''}`} key={id}>
            <div className="st-art is-shot"><img src={img} alt={`${t} screen`} loading="lazy" /></div>
            <div className="st-copy">
              {v === 4 ? <div className="st-tags">{['Design', 'Prototype', 'Vercel'].map(x => <span className="ds-tag" key={x}>{x}</span>)}</div> : null}
              <h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>
              {v === 3 ? null : linksFor(id, live)}
            </div>
          </article>
        ))}
      </div>
    </section>
  )
}

function Plans({ v }: { v: number }) {
  const [mode, setMode] = useState(1)
  const head = <Head tag="Plans" title="Start with a free audit. Pay only when we build." />
  const card = (p: typeof plans[number], filled = false, list = false) => (
    <article className={`st-bezel st-card st-plan${p.main ? ' is-main' : ''}${filled && p.main ? ' is-filled' : ''}`} key={p.t}>
      <div className="st-copy">
        <h3 className="ds-title-lg">{p.t}</h3><p className="st-price">{p.p}</p><p className="ds-body-md">{p.b}</p>
        {list ? <ul className="st-inc">{p.inc.map(x => <li key={x} className="ds-body-md st-check"><I d={CHECK} />{x}</li>)}</ul> : null}
        <a className={`ds-button${p.main ? '' : ' is-secondary'}`} href="#contact">{p.cta}</a>
      </div>
    </article>
  )
  if (v === 3) return (
    <section className="st-sec is-v3" id="plans">{head}
      <div className="st-bezel st-strip"><div className="st-copy"><h3 className="ds-title-lg">Site audit · Free</h3><p className="ds-body-md">{plans[0].b}</p><a className="ds-button is-secondary is-sm" href="#contact">Ask for an audit</a></div></div>
      <div className="st-grid is-2">{plans.slice(1).map(p => card(p))}</div>
    </section>
  )
  if (v === 4) return (
    <section className="st-sec is-v4" id="plans">{head}
      <div className="st-tabs-wrap">
        <div className="ds-glass-tabs" role="tablist">{['Project', 'Monthly'].map((t, i) => <button key={t} role="tab" aria-selected={mode === i + 1} onClick={() => setMode(i + 1)}>{t}</button>)}</div>
        <div className="st-one">{card({ ...plans[mode], main: true }, false, true)}</div>
      </div>
    </section>
  )
  if (v === 5) return (
    <section className="st-sec is-v5" id="plans">{head}
      <div className="st-bezel"><table className="st-table">
        <thead><tr><th /><>{plans.map(p => <th key={p.t} className="ds-title-md">{p.t}<div className="st-price">{p.p}</div></th>)}</></tr></thead>
        <tbody>{['Written review of your site', 'Research and Figma design', 'Front-end build and preview link', 'Hand-off with design system', 'Pause any month'].map((r, i) => (
          <tr key={r}><td className="ds-body-md">{r}</td>{[i === 0, i > 0 && i < 4, i > 0].map((on, j) => <td key={j} className="st-check">{on ? <I d={CHECK} /> : '–'}</td>)}</tr>
        ))}</tbody>
      </table></div>
    </section>
  )
  return <section className={`st-sec is-v${v}`} id="plans">{head}<div className="st-grid is-3">{plans.map(p => card(p, v === 1, v === 2))}</div></section>
}

function Who({ v }: { v: number }) {
  const bio = 'UX/UI designer and design engineer. I used to work at KPMG and now work freelance and on contract with small teams. You talk to the person doing the work, every time.'
  const tags = <div className="st-tags">{['Research', 'Figma', 'React', 'Vercel'].map(t => <span className="ds-tag" key={t}>{t}</span>)}</div>
  const avatar = <span className={`ds-avatar${v === 5 ? ' is-xl' : ''}`} aria-hidden="true">AK</span>
  return (
    <section className={`st-sec is-v${v}`}>
      <Head tag="Who" title="Who you work with." />
      {v === 1 ? (
        <div className="st-bezel st-card is-row st-who-wide"><div className="st-art is-shot"><img src="/landing/about-me-portrait.webp" alt="Abhishek on a city street" /></div><div className="st-copy"><h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">{bio}</p>{tags}</div></div>
      ) : v === 2 ? (
        <figure className="st-quote"><blockquote className="ds-headline">“You talk to the person doing the work, every time.”</blockquote><figcaption className="ds-body-md">{avatar} Abhishek Kashid · previously KPMG, now freelance and contract</figcaption></figure>
      ) : v === 3 ? (
        <div className="st-bezel st-who"><div className="st-copy">{avatar}<h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">UX/UI designer and design engineer.</p>
          <ol className="st-timeline"><li><span className="ds-label">Before</span><b className="ds-title-md">KPMG</b></li><li><span className="ds-label">Now</span><b className="ds-title-md">Freelance and contract</b></li></ol>{tags}</div></div>
      ) : v === 4 ? (
        <div className="st-bezel st-who-wide"><div className="st-copy st-who-row">{avatar}<div><h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">{bio}</p></div>{tags}</div></div>
      ) : v === 5 ? (
        <div className="st-who st-plain">{avatar}<h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">{bio}</p>{tags}</div>
      ) : (
        <div className="st-bezel st-who"><div className="st-copy">{avatar}<h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">{bio}</p>{tags}</div></div>
      )}
    </section>
  )
}

function Faq({ v }: { v: number }) {
  const head = <Head tag="FAQ" title="Questions teams ask first." />
  const items = v === 2
    ? <div className="st-grid is-2">{faq.map(([q, a]) => <div className="st-bezel" key={q}><div className="st-copy"><h3 className="ds-title-md">{q}</h3><p className="ds-body-md">{a}</p></div></div>)}</div>
    : <div className={`st-faq is-v${v}`}>{faq.map(([q, a], i) => <details key={q} open={i === 0} className={v === 3 ? 'st-bezel' : ''}><summary className="ds-title-md">{v === 5 ? <span className="ds-label st-num">0{i + 1}</span> : null}{q}</summary><p className="ds-body-md">{a}</p></details>)}</div>
  return (
    <section className={`st-sec is-v${v}`} id="faq">
      {v === 1 ? <div className="st-split"><div className="st-split-head">{head}</div>{items}</div> : <>{head}{items}</>}
      {v === 4 ? <div className="st-bezel st-more"><div className="st-copy"><h3 className="ds-title-md">Still have a question?</h3><p className="ds-body-md">Ask it on a short call, or by email.</p><a className="ds-button is-secondary is-sm" href="#contact">Book an intro call</a></div></div> : null}
    </section>
  )
}

function Close({ v }: { v: number }) {
  return (
    <section className={`st-sec st-close is-v${v}`} id="contact">
      <div className="st-close-text">
        {v === 5 ? <span className="ds-avatar" aria-hidden="true">AK</span> : null}
        <h2 className={v === 4 ? 'ds-display' : 'ds-headline'}>Send me your site. I’ll tell you what I’d fix first.</h2>
        <p className="ds-body-lg">Free, and no call needed.{v === 5 ? <> I usually reply within <Ph>N HOURS</Ph>.</> : null}</p>
      </div>
      {v === 2 ? <Audit /> : <a className="ds-button" href="#contact">Get a free audit <Ph>EMAIL OR BOOKING LINK</Ph></a>}
    </section>
  )
}

const SECTIONS = { nav: Nav, hero: Hero, today: Today, offer: Offer, steps: Steps, work: Work, plans: Plans, who: Who, faq: Faq, cta: Close }
type Key = keyof typeof SECTIONS
// Default version of each section; the vote board's picks go here.
const PICK: Record<Key, number> = { nav: 0, hero: 0, today: 0, offer: 0, steps: 0, work: 0, plans: 0, who: 0, faq: 0, cta: 0 }

export default function StudioPage() {
  // The first-visit intro gate (index.html) hides #root; this page has no intro, so open it.
  useEffect(() => { delete document.documentElement.dataset.gate }, [])
  // Vote board shots: #/studio?s=<section>&v=<n> renders that one section in that version.
  const q = new URLSearchParams(location.hash.split('?')[1] ?? '')
  const only = q.get('s') as Key | null
  const keys = (only && only in SECTIONS ? [only] : Object.keys(SECTIONS)) as Key[]
  return (
    <main className={`studio${only ? ' is-shot' : ''}`}>
      <div className="st-frame">
        {keys.map(k => { const S = SECTIONS[k]; return <S key={k} v={only ? Number(q.get('v') ?? 0) : PICK[k]} /> })}
      </div>
    </main>
  )
}
