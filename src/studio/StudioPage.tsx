import { useEffect } from 'react'
import '../design-system/design-system.css'
import './studio.css'

/** Placeholder: a fact only Abhishek can fill in. Shown tinted so it cannot ship unnoticed. */
const Ph = ({ children }: { children: string }) => <span className="st-ph">[{children}]</span>

const today = [
  ['Freelance marketplaces', 'Quick to start, but you brief someone new each time, and the design rarely reaches working code.', 'M4 7h16M4 12h16M4 17h10'],
  ['A design agency', 'Strong teams, priced and paced for bigger budgets. Your project shares them with many others.', 'M4 20V8l8-4 8 4v12M9 20v-6h6v6'],
  ['A full-time hire', 'Right once design work never stops. Before that it means a long search and a full salary for part-time need.', 'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM5 20a7 7 0 0 1 14 0'],
  ['Templates and DIY', 'Cheap and fast. The site ends up looking like everyone else’s, and the product screens stay unsolved.', 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z'],
] as const

const offer = [
  ['Website', 'A redesigned site that says what you do in one read, built and ready to launch.'],
  ['Product UI', 'The screens your customers use every day, made clear and consistent.'],
  ['Design system', 'Colours, type, spacing and components your team can keep building with.'],
  ['Working prototype', 'A clickable build on Vercel, so you can test with real people before you commit.'],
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

const faq = [
  ['Do you work with teams outside India?', <>Yes. I work with teams in Canada, the UK, Germany, Australia and the US, async first, with call hours that overlap yours: <Ph>CALL HOURS</Ph>.</>],
  ['Can you sign an NDA?', <>Yes, before you share anything.</>],
  ['How soon do I see work?', <>First directions arrive within <Ph>N DAYS</Ph> of the scope call.</>],
  ['Do you only design, or also build?', <>Both. I design in Figma and ship the front-end code, so nothing gets lost between the two.</>],
  ['What do I need to prepare?', <>A link to your current site or product, and half an hour to talk about your customers.</>],
] as const

const Head = ({ tag, title, body }: { tag: string; title: string; body?: string }) => (
  <header className="st-head">
    <span className="ds-tag is-accent">{tag}</span>
    <h2 className="ds-headline">{title}</h2>
    {body ? <p className="ds-body-lg">{body}</p> : null}
  </header>
)

export default function StudioPage() {
  // The first-visit intro gate (index.html) hides #root; this page has no intro, so open it.
  useEffect(() => { delete document.documentElement.dataset.gate }, [])
  return (
    <main className="studio">
      <div className="st-frame">
        <section className="st-hero">
          <span className="ds-tag is-accent">Design as a service · a one-person studio</span>
          <h1 className="ds-display">A senior designer for teams that don’t have one yet.</h1>
          <p className="ds-body-lg">I’m Abhishek. I design and build websites and product UI for small teams of 10 to 50 people: research, Figma and front-end code, from one person.</p>
          <div className="st-ctas">
            <a className="ds-button" href="#contact">Book an intro call</a>
            <a className="ds-button is-secondary" href="#work">See the work</a>
          </div>
          <p className="ds-label">Taking <Ph>N</Ph> new clients for <Ph>MONTH</Ph></p>
          <div className="st-bezel st-hero-shot">
            <img src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" />
          </div>
        </section>

        <section className="st-sec">
          <Head tag="Today" title="What small teams use today, and where it falls short." />
          <div className="st-grid is-4">
            {today.map(([t, b, d]) => (
              <article className="st-bezel st-card" key={t}>
                <div className="st-art" aria-hidden="true">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"><path d={d} /></svg>
                </div>
                <div className="st-copy"><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div>
              </article>
            ))}
          </div>
        </section>

        <section className="st-sec">
          <Head tag="The offer" title="One person, from first sketch to shipped code." body="You get a designer who also builds, so what you approve in Figma is what goes live." />
          <div className="st-grid is-2">
            {offer.map(([t, b], i) => (
              <article className="st-bezel st-card" key={t}>
                <div className="st-copy"><span className="ds-label">0{i + 1}</span><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div>
              </article>
            ))}
          </div>
        </section>

        <section className="st-sec">
          <Head tag="How it works" title="Five steps, starting with a free look at your site." />
          <ol className="st-steps">
            {steps.map(([t, b], i) => (
              <li key={t}><span className="ds-label">0{i + 1} / 05</span><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></li>
            ))}
          </ol>
        </section>

        <section className="st-sec" id="work">
          <Head tag="Work" title="Recent client work." body="Paid freelance projects for small teams, shared under NDA." />
          <div className="st-grid is-3">
            {work.map(([id, t, b, img, live]) => (
              <article className="st-bezel st-card" key={id}>
                <div className="st-art is-shot"><img src={img} alt={`${t} screen`} loading="lazy" /></div>
                <div className="st-copy">
                  <h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>
                  <div className="st-links"><a className="ds-button is-secondary is-sm" href={`#/${id}`}>Case study</a><a className="ds-button is-ghost is-sm" href={live} target="_blank" rel="noreferrer">Live prototype</a></div>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="st-sec">
          <Head tag="Plans" title="Start with a free audit. Pay only when we build." />
          <div className="st-grid is-3">
            {[
              ['Site audit', 'Free', 'What I would fix first on your site, sent as a short write-up.', 'Ask for an audit', false],
              ['Project', 'from PRICE', 'A fixed scope, like a website redesign or one product flow, designed and built.', 'Scope a project', true],
              ['Monthly', 'PRICE / month', 'Ongoing design and front-end, one request at a time. Pause when you need to.', 'Book an intro call', false],
            ].map(([t, p, b, cta, main]) => (
              <article className={`st-bezel st-card st-plan${main ? ' is-main' : ''}`} key={t as string}>
                <div className="st-copy">
                  <h3 className="ds-title-lg">{t}</h3>
                  <p className="st-price">{(p as string).includes('PRICE') ? <>{(p as string).split('PRICE')[0]}<Ph>PRICE</Ph>{(p as string).split('PRICE')[1]}</> : p}</p>
                  <p className="ds-body-md">{b}</p>
                  <a className={`ds-button${main ? '' : ' is-secondary'}`} href="#contact">{cta}</a>
                </div>
              </article>
            ))}
          </div>
        </section>

        <section className="st-sec">
          <Head tag="Who" title="Who you work with." />
          <div className="st-bezel st-who">
            <div className="st-copy">
              <span className="ds-avatar" aria-hidden="true">AK</span>
              <h3 className="ds-title-lg">Abhishek Kashid</h3>
              <p className="ds-body-md">UX/UI designer and design engineer. I used to work at KPMG and now work freelance and on contract with small teams. You talk to the person doing the work, every time.</p>
              <div className="st-tags">{['Research', 'Figma', 'React', 'Vercel'].map(t => <span className="ds-tag" key={t}>{t}</span>)}</div>
            </div>
          </div>
        </section>

        <section className="st-sec">
          <Head tag="FAQ" title="Questions teams ask first." />
          <div className="st-faq">
            {faq.map(([q, a]) => (
              <details key={q}><summary className="ds-title-md">{q}</summary><p className="ds-body-md">{a}</p></details>
            ))}
          </div>
        </section>

        <section className="st-sec st-close" id="contact">
          <h2 className="ds-headline">Send me your site. I’ll tell you what I’d fix first.</h2>
          <p className="ds-body-lg">Free, and no call needed.</p>
          <a className="ds-button" href="#contact">Get a free audit <Ph>EMAIL OR BOOKING LINK</Ph></a>
        </section>
      </div>
    </main>
  )
}
