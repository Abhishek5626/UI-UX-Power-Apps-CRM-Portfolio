import { ChipIcon } from './ChipIcon.tsx'
import { SectionFx } from './SectionFx.tsx'
import { FooterStudio } from './FooterStudio'
import { ThemeToggle } from './ThemeToggle'
import { PortfolioNav } from '../components/PortfolioNav.tsx'
// shortcut: How I Work and All Projects are sheets that live on the home page, so from here they go home; open them directly when the sheets are shared.
const home = () => { location.hash = '#/' }
import { ContactStudio } from './ContactStudio.tsx'
import { TestimonialsStudio } from './TestimonialsStudio.tsx'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import type { Head, Outfit } from '../components/mascot/buddyHead.ts'
import '../design-system/design-system.css'
import './studio.css'
import { HeroCopy, HeroMix } from './HeroCopies.tsx'
import { HeroStudio } from './HeroStudio.tsx'
import { ServicesStudio, PROCESS } from './ServicesStudio.tsx'
import { ServicesFlow } from './ServicesFlow.tsx'
import { PricingStudio } from './PricingStudio.tsx'
import { AboutStudio } from './AboutStudio.tsx'
import { Specks } from './Specks.tsx'
import './studio-system.css'
import './art-studio.css'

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

// Round 2 versions (v1–v3 per section), built from the round-1 references the user liked.
const links = ['Offer', 'Process', 'Work', 'Plans', 'FAQ']
const menu = [
  ['Website', 'Redesign and build', offer[0][2]],
  ['Product UI', 'Screens customers use daily', offer[1][2]],
  ['Design system', 'Tokens and components', offer[2][2]],
  ['Prototype', 'Clickable, on Vercel', offer[3][2]],
] as const
const Brand = () => <a className="st-brand ds-title-md" href="#/studio"><span className="st-mark" aria-hidden="true" />Abhishek Kashid <span>Studio</span></a>

function Nav({ v, shot }: { v: number; shot: boolean }) {
  const [open, setOpen] = useState(shot)
  if (!v) return null
  const trigger = <button className="st-trigger" aria-expanded={open} onClick={() => setOpen(o => !o)}>Services <I d="M6 9l6 6 6-6" /></button>
  const rest = links.slice(1).map(l => <a key={l} href={`#${l.toLowerCase()}`}>{l}</a>)
  const items = menu.map(([t, b, d]) => (
    <a className="st-mi" href="#offer" key={t}><span className="st-mi-ic"><I d={d} /></span><span><b className="ds-title-md">{t}</b><span className="ds-label">{b}</span></span></a>
  ))
  const panel = v === 1 ? (
    <div className="st-panel is-v1">
      <div className="st-panel-list">{items}</div>
      <a className="st-pic" href="#/case-study-19"><img src="/case-study-19/shot-patients.webp" alt="" /><span className="st-pic-cap"><span className="ds-label">Latest work</span><b className="ds-title-md">Clinic Copilot</b></span></a>
    </div>
  ) : v === 2 ? (
    <div className="st-panel is-v2">
      {work.map(([id, t, b, img]) => <a className="st-pic is-card" href={`#/${id}`} key={id}><img src={img} alt="" /><span className="st-pic-cap"><b className="ds-title-md">{t}</b><span className="ds-label">{b}</span></span></a>)}
      <div className="st-panel-list">{items}</div>
    </div>
  ) : (
    <div className="st-panel is-v3">
      <nav className="st-panel-big" aria-label="Pages">{['Services', ...links.slice(1), 'Contact'].map(l => <a key={l} href={`#${l.toLowerCase()}`} className="ds-title-lg">{l}</a>)}</nav>
      <div className="st-panel-list">{items}</div>
      <a className="st-pic" href="#/case-study-20"><img src="/case-study-20/home.webp" alt="" /><span className="st-pic-cap"><span className="ds-label">Latest work</span><b className="ds-title-md">Keel</b></span></a>
    </div>
  )
  return (
    <div className={`st-navwrap is-v${v}`}>
      <header className={`st-nav is-v${v}`}>
        <Brand />
        <nav className="st-links-row" aria-label="Sections">{trigger}{rest}</nav>
        <a className="ds-button is-sm" href="#contact">Book a call</a>
      </header>
      {open ? panel : null}
    </div>
  )
}

const Chip = () => <span className="st-chip"><i aria-hidden="true" />Taking <Ph>N</Ph> new clients for <Ph>MONTH</Ph></span>
const Ribbon = ({ cls = '' }: { cls?: string }) => {
  const w = ['Research', 'Figma', 'Design systems', 'React', 'Vercel', 'Websites', 'Product UI', 'Prototypes']
  return <div className={`st-ribbon ${cls}`} aria-hidden="true"><div>{[...w, ...w].map((t, i) => <span key={i}>{t}</span>)}</div></div>
}
const Bg = ({ kind }: { kind: string }) => (
  <div className={`st-bg is-${kind}`} aria-hidden="true">
    {kind === 'photo' ? <img src="/case-study-20/home.webp" alt="" /> : kind === 'portrait' ? <img src="/landing/about-me-portrait.webp" alt="" /> : <><i /><i /><i /><i /><i /></>}
  </div>
)
/* temporary: the artwork versions (oil, pixel, hand-drawn). Adds one blurred, slowly drifting art layer to each section; styles in art-studio.css.
   The work section's aurora lives in an iframe, so its layer is added inside that document. */
const ART_W = 'https://upload.wikimedia.org/wikipedia/commons/thumb/'
const art = (p: string) => `${ART_W}${p}/1280px-${p.slice(p.lastIndexOf('/') + 1)}`
const ART_SEL = { hs: '.hs', sf: '.sv.sf', hw: '.sv:not(.sf, .pr, .ab, .tm, .ct)', pr: '.sv.pr', ab: '.sv.ab', tm: '.sv.tm', ct: '.sv.ct' } as const
type ArtKey = keyof typeof ART_SEL | 'wk'
const ART_OIL: Record<ArtKey, string> = { // the user's vote picks (24 Dec), ordered so neighbours differ in colour: green, blue, orange, green, pink, gold, blue, orange
  hs: '8/84/Martin_Johnson_Heade_-_Sunlight_and_Shadow-_The_Newbury_Marshes_-_Google_Art_Project.jpg', sf: '3/3c/John_William_Casilear%2C_Ullswater_Lake_%281867%29.jpg', hw: 'd/dd/Sanford_Robinson_Gifford_-_Indian_Summer_in_the_White_Mountains_-_Google_Art_Project.jpg', wk: '5/56/Martin_Johnson_Heade_-_Newburyport_Meadows_ATC.jpg', pr: 'f/f2/Clouds_over_Olana_Frederic_Edwin_Church.jpg', ab: 'f/f1/Autumnal_River_Landscape_by_John_Frederick_Kensett.jpg', tm: '6/6a/John_William_Casilear_-_Lake_George.jpg', ct: '0/08/Martin_Johnson_Heade_-_Marsh_Sunset%2C_Newburyport%2C_Massachusetts_-_Google_Art_Project.jpg',
}
const ART_HAND: Record<ArtKey, string> = {
  hs: 'a/a2/KawaseHasuiFrostyMorningInNagaoka.jpg', sf: '1/12/Hiroshi_Landschaft.jpg', hw: 'd/d8/Fuji_vanaf_het_dorp_Narusawa_Narusawa_no_Fuji_%%28titel_op_object%%29%%2C_RP-P-1968-276.jpg', wk: '4/4d/Kawase_Hasui_-_Lake_Toya%2C_Hokkaido.jpg',
  pr: 'a/a4/Fuji_vanaf_het_dorp_Narusawa_Narusawa_no_Fuji_%28titel_op_object%29%2C_RP-P-1968-276_%28cropped%29.jpg', ab: '1/1a/Hikawa_park_in_Omiya_Omiya_Hikawa_no_koen_%28titel_op_object%29%2C_RP-P-1994-49_%28cropped%29.jpg',
  tm: '9/98/Herfst_in_Oirase_Autumn_in_Oirase_%28titel_op_object%29%2C_AK-MAK-1631_%28cropped%29.jpg', ct: '1/1d/Miyajima_in_de_mist_Kiri_no_Miyajima_%28titel_op_object%29%2C_AK-MAK-1629_%28cropped%29.jpg',
}
const ART_MODES = ['off', 'clear', 'soft', 'pixel', 'hand'] as const
/** Loads a painting and gives back its url and width/height. For the pixel look it is redrawn 112 px wide with six levels per colour channel. */
const loadArt = (url: string, pixel: boolean) => new Promise<{ url: string; ar: number }>(done => {
  const im = new Image(); im.crossOrigin = 'anonymous'
  im.onload = () => {
    const ar = im.naturalWidth / im.naturalHeight; if (!pixel) return done({ url, ar })
    const c = document.createElement('canvas'); c.width = 112; c.height = Math.round(112 / ar)
    const x = c.getContext('2d')!; x.drawImage(im, 0, 0, c.width, c.height)
    const d = x.getImageData(0, 0, c.width, c.height)
    for (let i = 0; i < d.data.length; i++) if (i % 4 !== 3) d.data[i] = Math.round(d.data[i] / 51) * 51
    x.putImageData(d, 0, 0); done({ url: c.toDataURL(), ar })
  }
  im.onerror = () => done({ url, ar: 1.45 }); im.src = url
})
function ArtToggle() {
  const [mode, setMode] = useState<(typeof ART_MODES)[number]>('off')
  useEffect(() => {
    if (mode === 'off') return
    const root = document.documentElement, f = document.querySelector<HTMLIFrameElement>('.st-work'), made: Element[] = []
    let live = true
    root.setAttribute('data-art', mode)
    const src = mode === 'hand' ? ART_HAND : ART_OIL
    const img = (k: ArtKey) => loadArt(art(src[k]), mode === 'pixel')
    // one layer = the painting twice at its own proportions: its sky along the section's top, its land along the bottom
    const layer = (d: Document, a: { url: string; ar: number }) => {
      const w = d.createElement('div'); w.className = 'st-artbg'; w.setAttribute('aria-hidden', 'true'); w.style.setProperty('--ar', String(a.ar))
      for (const c of ['st-artbg-hi', 'st-artbg-lo']) { const i = d.createElement('i'); i.className = c; i.style.backgroundImage = `url("${a.url}")`; w.appendChild(i) }
      made.push(w); return w
    }
    for (const k of Object.keys(ART_SEL) as (keyof typeof ART_SEL)[]) img(k).then(a => { const s = document.querySelector(`.st-frame ${ART_SEL[k]}`); if (live && s) s.appendChild(layer(document, a)) })
    const work = () => img('wk').then(a => {
      const d = f?.contentDocument; if (!live || !d?.body) return
      d.querySelectorAll('.st-artbg, #st-art').forEach(e => e.remove())
      const p = root.dataset.theme === 'dark' ? '13,13,19' : '255,255,255', st = d.createElement('style'); st.id = 'st-artbg'
      st.textContent = `html{background:rgb(${p}) !important}body,.stage{background:none !important}canvas.gl{opacity:0 !important}.st-artbg{position:fixed;inset:0;overflow:hidden;pointer-events:none}`
        + `.st-artbg i{position:absolute;left:-3%;width:106%;aspect-ratio:var(--ar);max-height:78%;background:50% 100%/cover no-repeat;${mode === 'pixel' ? 'image-rendering:pixelated' : mode === 'clear' ? '' : 'filter:blur(5px) saturate(1.06)'};will-change:transform;animation:d 38s ease-in-out infinite alternate}`
        + `.st-artbg-lo{bottom:-2%;-webkit-mask-image:linear-gradient(0deg,#000 25%,#0000 64%);mask-image:linear-gradient(0deg,#000 25%,#0000 64%)}.st-artbg-hi{top:-2%;opacity:.5;max-height:48%;background-position:50% 0;-webkit-mask-image:linear-gradient(180deg,#000 0,#0000 30%);mask-image:linear-gradient(180deg,#000 0,#0000 30%)}`
        + `.st-artbg::after{content:'';position:absolute;inset:0;background:rgba(${p},.16)}`
        + `@keyframes d{from{transform:scale(1) translate3d(-1%,0,0)}to{transform:scale(1.04) translate3d(1%,-.6%,0)}}@media (prefers-reduced-motion:reduce){.st-artbg i{animation:none}}@media (max-width:767px){.st-artbg i{left:-40%;width:180%}}`
      made.push(st); d.head.appendChild(st); d.body.prepend(layer(d, a))
    })
    work(); f?.addEventListener('load', work)
    const mo = new MutationObserver(work); mo.observe(root, { attributes: true, attributeFilter: ['data-theme'] }) // the iframe's wash follows the theme
    return () => { live = false; mo.disconnect(); f?.removeEventListener('load', work); root.removeAttribute('data-art'); made.forEach(e => e.remove()) }
  }, [mode])
  return <button type="button" className="st-wrap-toggle st-art-toggle" onClick={() => setMode(ART_MODES[(ART_MODES.indexOf(mode) + 1) % ART_MODES.length])}>Artwork: {mode === 'hand' ? 'hand-drawn' : mode}</button>
}
/** Glint, the portfolio mascot, as this page's guide. Read-only use of the mascot module. */
const GUIDE_OUTFIT: Outfit = 'hoodie'
/* temporary: switches between the open page and the version with each section in its own soft container, until one is picked */
function WrapToggle() {
  const [on, setOn] = useState(true)
  useEffect(() => { document.documentElement.toggleAttribute('data-wrap', on); return () => document.documentElement.removeAttribute('data-wrap') }, [on])
  return <button type="button" className="st-wrap-toggle" aria-pressed={on} onClick={() => setOn(!on)}>Section containers: {on ? 'on' : 'off'}</button>
}

function Glint({ size = 160, cls = '' }: { size?: number; cls?: string }) {
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    let head: Head | null = null, off = false
    void Promise.all([import('../components/mascot/buddyHead.ts'), import('../components/mascot/chrome.ts')]).then(([{ mountHead }, { SKIN }]) => {
      if (off || !ref.current) return
      head = mountHead(ref.current, () => null, matchMedia('(prefers-reduced-motion: reduce)').matches, SKIN)
      head.spin(GUIDE_OUTFIT)
    })
    return () => { off = true; head?.dispose() }
  }, [])
  return <div ref={ref} className={`st-glint ${cls}`} style={{ width: size, height: size }} aria-hidden="true" />
}
const Say = ({ children, cls = '' }: { children: ReactNode; cls?: string }) => <p className={`st-say ds-body-md ${cls}`}>{children}</p>
const GUIDE: Partial<Record<Key, string>> = {
  nav: 'Pick what you need. I’ll take you there.',
  today: 'Most teams try one of these first. Here’s where each falls short.',
  offer: 'This is what you get. One person does all four.',
  steps: 'Five steps. The first one is free.',
  work: 'Real client work. Open one to see how it was made.',
  plans: 'Start free. Pay only when there’s something to build.',
  who: 'That’s Abhishek. He made me too.',
  faq: 'These come up most. Ask the rest on a call.',
  cta: 'Send your site. I’ll pass it straight to Abhishek.',
}
const Glass = ({ src, alt, cls = '' }: { src: string; alt: string; cls?: string }) => <div className={`st-glass ${cls}`}><img src={src} alt={alt} /></div>

function Hero({ v }: { v: number }) {
  const text = (
    <div className="st-hero-text">
      <Chip />
      <h1 className="ds-display">A senior designer for teams that don’t have one yet.</h1>
      <p className="ds-body-lg">I’m Abhishek. I design and build websites and product UI for small teams of 10 to 50 people: research, Figma and front-end code, from one person.</p>
      <Ctas />
    </div>
  )
  if (v === 27) return <><Specks /><WrapToggle /><ArtToggle /><ThemeToggle /><HeroStudio /><ServicesFlow /><ServicesStudio uid="hw" title="How I Work" items={PROCESS} numbered /><section className="st-workwrap"><div className="sv-head st-workhead"><p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="work" /></span></span><span className="hs-chip-text">Selected work</span></p><h2 className="sv-h2">Recent Work</h2><p className="sv-body">A few of the products I&apos;ve designed and built.</p></div><iframe className="st-work" src="/work-section/branch.html?embed#silk-light" title="Selected work" data-glint-stop="" loading="lazy" /><i data-glint-stop="" data-glint-fixed="" aria-hidden="true" /></section><PricingStudio /><AboutStudio photo="/landing/about-me-portrait.webp" /><TestimonialsStudio /><ContactStudio /><FooterStudio /><SectionFx /></> // shortcut: the aurora work section is the workshop build in an iframe; port it into the app when its design is final
  if (v >= 23) return <HeroMix n={v - 22} glint={size => <Glint size={size} />} />
  if (v >= 11) return <HeroCopy n={v - 10} glint={<Glint size={300} />} />
  if (v >= 7) return (
    <section className={`st-hero is-v${v}`}>
      <Bg kind={v === 7 ? 'hills' : v === 8 ? 'blobs' : 'orb'} />
      {v === 7 ? <div className="st-guide-hero"><Glint size={260} /><Say cls="is-up">Hi, I’m Glint. Abhishek sent me to show you around.</Say></div> : null}
      {v === 9 ? <div className="st-guide-core"><Glint size={300} /></div> : null}
      {v === 8 ? <div className="st-hero8">{text}<div className="st-hero8-art"><Glint size={200} cls="is-perch" /><Say cls="is-left">Psst. This screen is real client work.</Say><Glass src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" /></div></div> : text}
      {v === 9 ? <><Say cls="is-center">I’m Glint. Scroll, and I’ll walk you through it.</Say><Ribbon /></> : null}
    </section>
  )
  if (v >= 4) return (
    <section className={`st-hero is-v${v}`}>
      <Bg kind={v === 4 ? 'blobs' : v === 5 ? 'hills' : 'orb'} />
      {v === 4 ? <div className="st-frost-card">{text}</div> : text}
      {v === 6 ? <Ribbon /> : null}
      <div className="st-hero-stage">
        <Glass src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" cls="st-hero-glass" />
        {v === 5 ? ['Designed in Figma', 'Built in React', 'Live on Vercel'].map((t, i) => <span key={t} className={`st-fchip is-c${i}`}><I d={CHECK} />{t}</span>) : null}
      </div>
    </section>
  )
  if (v === 3) return (
    <section className="st-hero is-v3">
      <div className="st-grid-bg" aria-hidden="true" />
      {text}
      <div className="st-stack">
        <Glass src="/case-study-20/home.webp" alt="Keel home screen, designed and built by Abhishek" cls="is-back" />
        <Glass src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" cls="is-front" />
      </div>
      <Ribbon cls="is-tilt" />
    </section>
  )
  return (
    <section className={`st-hero is-v${v}`}>
      {v === 1 ? <div className="st-clouds" aria-hidden="true"><i /><i /><i /><i /></div> : <><div className="st-grid-bg" aria-hidden="true" /><div className="st-horizon" aria-hidden="true" /></>}
      {text}
      {v === 2 ? <Ribbon /> : null}
      <Glass src="/case-study-19/shot-patients.webp" alt="Clinic Copilot patients screen, designed and built by Abhishek" cls="st-hero-glass" />
    </section>
  )
}

const rows = ['Starts this month', 'Senior design every time', 'Design and code from one person', 'Priced for a small team', 'Pause when the work does']
const marks: Record<string, boolean[]> = { 'Freelance marketplaces': [true, false, false, true, true], 'A design agency': [false, true, false, false, false], 'A full-time hire': [false, true, false, false, false], 'This studio': [true, true, true, true, true] }

function Today({ v }: { v: number }) {
  const [after, setAfter] = useState(false)
  const head = <Head tag="Today" title="What small teams use today, and where it falls short." />
  if (v === 2) return (
    <section className="st-sec is-v2">{head}
      <div className="st-glass st-cmp-wrap"><table className="st-cmp">
        <thead><tr><th />{Object.keys(marks).map(k => <th key={k} className={`ds-title-md${k === 'This studio' ? ' is-us' : ''}`}>{k}</th>)}</tr></thead>
        <tbody>{rows.map((r, i) => <tr key={r}><td className="ds-body-md">{r}</td>{Object.entries(marks).map(([k, m]) => <td key={k} className={k === 'This studio' ? 'is-us' : ''}>{m[i] ? <I d={CHECK} /> : <span className="st-dash">–</span>}</td>)}</tr>)}</tbody>
      </table></div>
    </section>
  )
  if (v === 3) return (
    <section className="st-sec is-v3">{head}
      <div className="st-toggle-wrap"><div className="ds-glass-tabs" role="tablist">{['Today', 'With this studio'].map((t, i) => <button key={t} role="tab" aria-selected={after === !!i} onClick={() => setAfter(!!i)}>{t}</button>)}</div></div>
      <div className="st-grid is-4">{today.map(([t, b, d, u]) => (
        <article className={`st-vcard${after ? ' is-after' : ''}`} key={t}>
          <span className="st-ic"><I d={after ? CHECK : d} /></span>
          <h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{after ? u : b}</p>
        </article>
      ))}</div>
    </section>
  )
  return (
    <section className="st-sec is-v1"><div className="st-grid-bg is-soft" aria-hidden="true" />{head}
      <div className="st-ba">
        <div className="st-ba-col"><span className="ds-label">Today</span>{today.map(([t, b, d]) => <article className="st-vcard is-muted" key={t}><span className="st-ic"><I d={d} /></span><h3 className="ds-title-md">{t}</h3><p className="ds-body-md">{b}</p></article>)}</div>
        <div className="st-ba-arrow" aria-hidden="true"><I d="M5 12h14M13 6l6 6-6 6" /></div>
        <div className="st-ba-col is-us"><span className="ds-label">With this studio</span>{today.map(([t, , , u]) => <article className="st-vcard" key={t}><span className="st-ic"><I d={CHECK} /></span><h3 className="ds-title-md">{u}</h3></article>)}</div>
      </div>
    </section>
  )
}

/** Small live UI drawn inside each offer card. */
const Mini = ({ k }: { k: number }) => k === 0 ? (
  <div className="st-mini is-web"><i className="st-bar"><b /><b /><b /></i><i className="st-line is-l" /><i className="st-line" /><i className="st-btnm" /></div>
) : k === 1 ? (
  <div className="st-mini is-app"><i className="st-side" /><div><i className="st-line is-l" /><i className="st-rowm" /><i className="st-rowm" /><i className="st-rowm" /></div></div>
) : k === 2 ? (
  <div className="st-mini is-ds"><div className="st-sw">{['#2A45C8', '#8aa0ff', '#ffc2d9', '#bfe8d6', '#161615'].map(c => <b key={c} style={{ background: c }} />)}</div><span className="st-aa">Aa</span><i className="st-btnm" /><i className="st-btnm is-2" /></div>
) : (
  <div className="st-mini is-proto"><i className="st-line is-l" /><i className="st-btnm" /><svg className="st-cursor" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3l14 8-6 2-2 6L5 3Z" /></svg></div>
)

function Offer({ v }: { v: number }) {
  const [tab, setTab] = useState(0)
  const head = <Head tag="The offer" title="One person, from first sketch to shipped code." body="You get a designer who also builds, so what you approve in Figma is what goes live." />
  if (v === 6) return (
    <section className="st-sec is-v6" id="offer">
      <span className="st-3d is-a" aria-hidden="true" /><span className="st-3d is-b" aria-hidden="true" /><span className="st-3d is-c" aria-hidden="true" />
      {head}
      <div className="st-grid is-2 st-narrow">{offer.map(([t, b, d]) => <article className="st-vcard" key={t}><span className="st-ic"><I d={d} /></span><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></article>)}</div>
    </section>
  )
  if (v === 2) return (
    <section className="st-sec is-v2" id="offer">{head}
      <div className="st-show">
        <div className="st-show-list" role="tablist">{offer.map(([t, b, d], i) => (
          <button key={t} role="tab" aria-selected={tab === i} onClick={() => setTab(i)} className="st-show-tab"><span className="st-ic"><I d={d} /></span><span><b className="ds-title-md">{t}</b><span className="ds-body-md">{b}</span></span></button>
        ))}</div>
        <div className="st-show-stage"><div className="st-aura" aria-hidden="true" /><Glass src={offer[tab][3]} alt={`${offer[tab][0]} example from a client project`} /></div>
      </div>
    </section>
  )
  if (v === 3) return (
    <section className="st-sec is-v3" id="offer">{head}
      <div className="st-grid is-2">{offer.map(([t, b, , img], i) => (
        <article className={`st-pcard is-h${i}`} key={t}>
          <div className="st-pcard-art"><Glass src={img} alt="" /><span className="st-float ds-label">{['Built and live', 'Used every day', 'Your team keeps it', 'Test before you commit'][i]}</span></div>
          <div className="st-copy"><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div>
        </article>
      ))}</div>
    </section>
  )
  return (
    <section className="st-sec is-v1" id="offer"><div className="st-aura is-top" aria-hidden="true" />{head}
      <div className="st-grid is-bento2">{offer.map(([t, b], i) => (
        <article className="st-glass st-ocard" key={t}><Mini k={i} /><div className="st-copy"><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div></article>
      ))}</div>
    </section>
  )
}

const stepArt = [
  <ul className="st-note"><li>1. Hero says what you do in 4 words, not 40</li><li>2. Pricing is three clicks deep</li><li>3. Buttons use five different styles</li></ul>,
  <ul className="st-note is-check">{['Goal agreed', 'Screens listed', 'Timeline set'].map(x => <li key={x}><I d={CHECK} />{x}</li>)}</ul>,
  <img src="/case-study-18/figma-screens.webp" alt="" />,
  <pre className="st-code">{'<Button tone="primary">\n  Book a call\n</Button>'}</pre>,
  <ul className="st-note is-files">{['React code', 'Figma file', 'Design system'].map(x => <li key={x}><I d="M6 3h8l4 4v14H6z" />{x}</li>)}</ul>,
]

function Steps({ v }: { v: number }) {
  const [on, setOn] = useState(0)
  const head = <Head tag="How it works" title="Five steps, starting with a free look at your site." />
  if (v === 6) return (
    <section className="st-sec is-v6" id="process">{head}
      <div className="st-hub">
        <ol className="st-hub-side">{steps.slice(0, 3).map(([t, b], i) => <li key={t} className="st-vcard"><span className="ds-label st-num">0{i + 1}</span><b className="ds-title-md">{t}</b><span className="ds-body-md">{b}</span></li>)}</ol>
        <div className="st-glass st-hub-core">
          <div className="st-hub-half"><span className="ds-label">Design</span><img src="/case-study-18/figma-screens.webp" alt="" /></div>
          <span className="st-hub-link" aria-hidden="true"><I d="M7 8l-4 4 4 4M17 8l4 4-4 4M3 12h18" /></span>
          <div className="st-hub-half"><span className="ds-label">Code</span><pre className="st-code">{'<Button tone="primary">\n  Book a call\n</Button>'}</pre></div>
        </div>
        <ol className="st-hub-side" start={4}>{steps.slice(3).map(([t, b], i) => <li key={t} className="st-vcard"><span className="ds-label st-num">0{i + 4}</span><b className="ds-title-md">{t}</b><span className="ds-body-md">{b}</span></li>)}</ol>
      </div>
    </section>
  )
  if (v === 2) return (
    <section className="st-sec is-v2 is-left" id="process">{head}
      <div className="st-glass st-flow">
        <ol className="st-flow-list">{steps.map(([t, b], i) => (
          <li key={t}><button aria-pressed={on === i} onClick={() => setOn(i)}><span className="ds-label st-num">0{i + 1}</span><span><b className="ds-title-md">{t}</b>{on === i ? <span className="ds-body-md">{b}</span> : null}</span></button></li>
        ))}</ol>
        <div className="st-flow-stage" aria-hidden="true"><div className="st-aura" />{stepArt[on]}</div>
      </div>
    </section>
  )
  return (
    <section className={`st-sec is-v${v} is-left`} id="process">{head}
      <ol className={`st-pastel is-v${v}`}>{steps.map(([t, b], i) => (
        <li key={t} className={`is-h${i}`}>
          <div className="st-pastel-top" aria-hidden="true"><span className="st-num ds-label">0{i + 1}</span></div>
          <div className="st-step"><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p></div>
        </li>
      ))}</ol>
    </section>
  )
}

function Work({ v }: { v: number }) {
  const [on, setOn] = useState(0)
  const head = <Head tag="Work" title="Recent client work." body="Paid freelance projects for small teams, shared under NDA." />
  const linksFor = (id: string, live: string) => <div className="st-links"><a className="ds-button is-secondary is-sm" href={`#/${id}`}>Case study</a><a className="ds-button is-ghost is-sm" href={live} target="_blank" rel="noreferrer">Live prototype</a></div>
  if (v === 2) return (
    <section className="st-sec is-v2" id="work">{head}
      <div className="st-acc">{work.map(([id, t, b, img, live], i) => (
        <article className={`st-acc-item${on === i ? ' is-on' : ''}`} key={id}>
          <button className="st-acc-head" aria-expanded={on === i} onClick={() => setOn(i)}><b className="ds-title-lg">{t}</b><span className="ds-body-md">{b}</span><span className="st-plus" aria-hidden="true">{on === i ? '–' : '+'}</span></button>
          {on === i ? <div className="st-acc-body"><Glass src={img} alt={`${t} screen`} />{linksFor(id, live)}</div> : null}
        </article>
      ))}</div>
    </section>
  )
  if (v === 3) return (
    <section className="st-sec is-v3" id="work">{head}
      <div className="st-marquee" aria-hidden="true"><div>{[...work, ...work].map(([, , , img], i) => <Glass key={i} src={img} alt="" />)}</div></div>
      <div className="st-grid is-3">{work.map(([id, t, b, , live]) => <div className="st-wcard" key={id}><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>{linksFor(id, live)}</div>)}</div>
    </section>
  )
  return (
    <section className="st-sec is-v1" id="work">{head}
      <div className="st-wrows">{work.map(([id, t, b, img, live], i) => (
        <article className="st-wrow" key={id}>
          <div className="st-copy"><span className="ds-label">0{i + 1}</span><h3 className="ds-title-lg">{t}</h3><p className="ds-body-md">{b}</p>{linksFor(id, live)}</div>
          <div className={`st-wrow-art is-h${i}`}><Glass src={img} alt={`${t} screen`} /></div>
        </article>
      ))}</div>
    </section>
  )
}

function Plans({ v }: { v: number }) {
  const [mode, setMode] = useState(1)
  const head = <Head tag="Plans" title="Start with a free audit. Pay only when we build." />
  const card = (p: typeof plans[number], i: number) => (
    <article className={`st-plan2 is-p${i}${p.main ? ' is-main' : ''}`} key={p.t}>
      {p.main ? <span className="st-pattern" aria-hidden="true" /> : null}
      <div className="st-copy">
        <span className="ds-label">{p.t}</span><p className="st-price">{p.p}</p><p className="ds-body-md">{p.b}</p>
        <ul className="st-inc">{p.inc.map(x => <li key={x} className="ds-body-md st-check"><I d={CHECK} />{x}</li>)}</ul>
        <a className={`ds-button${p.main ? '' : ' is-secondary'}`} href="#contact">{p.cta}</a>
      </div>
    </article>
  )
  if (v === 3) return (
    <section className="st-sec is-v3" id="plans">{head}
      <div className="st-glass st-path">
        <div className="st-path-art" aria-hidden="true">{['Free audit', 'Project', 'Monthly'].map((t, i) => <span key={t} className={`st-node is-n${i}${mode === i ? ' is-on' : ''}`}>{t}</span>)}</div>
        <div className="st-copy">
          <div className="ds-glass-tabs" role="tablist">{plans.map((p, i) => <button key={p.t} role="tab" aria-selected={mode === i} onClick={() => setMode(i)}>{p.t}</button>)}</div>
          <p className="st-price">{plans[mode].p}</p><p className="ds-body-md">{plans[mode].b}</p>
          <ul className="st-inc">{plans[mode].inc.map(x => <li key={x} className="ds-body-md st-check"><I d={CHECK} />{x}</li>)}</ul>
          <a className="ds-button" href="#contact">{plans[mode].cta}</a>
        </div>
      </div>
    </section>
  )
  return (
    <section className={`st-sec is-v${v}`} id="plans">{v === 1 ? <div className="st-grid-bg is-soft" aria-hidden="true" /> : null}
      {v === 2 ? <div className="st-split is-plans"><div className="st-split-head">{head}</div><div className="st-grid is-plans2">{plans.map(card)}</div></div> : <>{head}<div className="st-grid is-3">{plans.map(card)}</div></>}
    </section>
  )
}

const principles = [
  ['You talk to the person doing the work', 'No account managers and no hand-offs between people.', 'M4 6h16v10H8l-4 4V6Z'],
  ['Design and code in one pass', 'What you approve in Figma is what I build.', 'M8 9l-4 3 4 3M16 9l4 3-4 3'],
  ['Small scope, shipped', 'One flow at a time, live before the next one starts.', 'M5 12.5l4.5 4.5L19 7.5'],
] as const

function Who({ v }: { v: number }) {
  const tags = <div className="st-tags">{['Research', 'Figma', 'React', 'Vercel'].map(t => <span className="ds-tag" key={t}>{t}</span>)}</div>
  const head = <Head tag="Who" title="Who you work with." />
  if (v === 6) return (
    <section className="st-sec is-v6">{head}
      <article className="st-glass st-idcard">
        <img src="/landing/about-me-portrait.webp" alt="Abhishek on a city street" />
        <div className="st-copy">
          <div className="st-id-top"><h3 className="ds-title-lg">Abhishek Kashid</h3><span className="ds-badge is-success">Taking <Ph>N</Ph> clients</span></div>
          <p className="ds-body-md">UX/UI designer and design engineer. You talk to the person doing the work, every time.</p>
          <ol className="st-timeline"><li><span className="ds-label">Before</span><b className="ds-title-md">KPMG</b></li><li><span className="ds-label">Now</span><b className="ds-title-md">Freelance and contract</b></li></ol>
          {tags}
        </div>
      </article>
    </section>
  )
  if (v === 2) return (
    <section className="st-sec is-v2">{head}
      <p className="st-story">
        I’m Abhishek, a UX/UI designer and design engineer. I used to work at <span className="st-hl">KPMG</span> and now work <span className="st-hl is-2">freelance and on contract</span> with small teams. I do the research, design it in <span className="st-sticker">Figma</span>, build it in <span className="st-sticker is-2">React</span> and ship it on <span className="st-sticker is-3">Vercel</span>. You talk to the person doing the work, every time.
      </p>
    </section>
  )
  if (v === 3) return (
    <section className="st-sec is-v3">{head}
      <div className="st-who3">
        <div className="st-glass st-prof"><img src="/landing/about-me-portrait.webp" alt="Abhishek on a city street" /><div className="st-copy"><span className="ds-badge is-success">Taking <Ph>N</Ph> clients</span><h3 className="ds-title-lg">Abhishek Kashid</h3><p className="ds-body-md">Previously KPMG. Now freelance and contract.</p></div></div>
        <div className="st-princ">{principles.map(([t, b, d]) => <article className="st-vcard" key={t}><span className="st-ic"><I d={d} /></span><h3 className="ds-title-md">{t}</h3><p className="ds-body-md">{b}</p></article>)}</div>
      </div>
    </section>
  )
  return (
    <section className="st-sec is-v1">{head}
      <div className="st-who1">
        <div className="st-who1-art"><div className="st-aura" aria-hidden="true" /><Glass src="/landing/about-me-portrait.webp" alt="Abhishek on a city street" /></div>
        <div className="st-copy">
          <h3 className="ds-title-lg">Abhishek Kashid</h3>
          <p className="ds-body-md">UX/UI designer and design engineer. You talk to the person doing the work, every time.</p>
          <ol className="st-timeline"><li><span className="ds-label">Before</span><b className="ds-title-md">KPMG</b></li><li><span className="ds-label">Now</span><b className="ds-title-md">Freelance and contract</b></li></ol>
          {tags}
        </div>
      </div>
    </section>
  )
}

function Faq({ v }: { v: number }) {
  const head = <Head tag="FAQ" title="Questions teams ask first." />
  const more = <div className="st-glass st-more2"><div className="st-copy"><h3 className="ds-title-md">Still have a question?</h3><p className="ds-body-md">Ask it on a short call, or by email.</p><a className="ds-button is-secondary is-sm" href="#contact">Book an intro call</a></div></div>
  const list = (cls: string) => <div className={`st-faq ${cls}`}>{faq.map(([q, a], i) => <details key={q} open={i === 0}><summary className="ds-title-md">{q}</summary><p className="ds-body-md">{a}</p></details>)}</div>
  if (v === 3) return <section className="st-sec is-v3" id="faq">{head}{list('is-pills')}</section>
  return (
    <section className={`st-sec is-v${v}`} id="faq">
      <div className="st-split">
        <div className="st-split-head">{head}{v === 1 ? more : (
          <div className="st-chat-art" aria-hidden="true"><span className="st-bub">Can you sign an NDA?</span><span className="st-bub is-me">Yes, before you share anything.</span><span className="st-bub">Do you also build?</span></div>
        )}</div>
        {list(v === 1 ? 'is-cards' : '')}
      </div>
    </section>
  )
}

function Close({ v }: { v: number }) {
  const h = <h2 className="ds-headline">Send me your site. I’ll tell you what I’d fix first.</h2>
  const p = <p className="ds-body-lg">Free, and no call needed.</p>
  const go = <a className="ds-button" href="#contact">Get a free audit <Ph>EMAIL OR BOOKING LINK</Ph></a>
  if (v === 6) return (
    <section className="st-sec st-close3 is-v6" id="contact">
      <div className="st-close-text"><h2 className="ds-headline">Send me your site. <span className="st-gtext">I’ll tell you what I’d fix first.</span></h2>{p}{go}</div>
      <div className="st-glass st-chat" aria-label="Example of an audit reply">
        <span className="ds-label">Example</span>
        <span className="st-bub is-me">Hi, here’s our site: yourcompany.com</span>
        <span className="st-bub">Thanks. Three things I’d fix first: 1. say what you do in the first line, 2. put pricing one click away, 3. use one button style.</span>
      </div>
    </section>
  )
  if (v === 2) return (
    <section className="st-sec st-close2" id="contact">
      <h2 className="ds-display">Let’s talk.</h2>
      <div className="st-glass st-talk"><img src="/landing/about-me-portrait.webp" alt="" /><div className="st-copy"><h3 className="ds-title-lg">Send me your site</h3><p className="ds-body-md">I’ll reply with what I’d fix first. Free, and no call needed.</p><div className="st-links"><a className="ds-button is-sm" href="#contact">Get a free audit</a><a className="ds-button is-secondary is-sm" href="#contact">Book a call</a></div></div></div>
    </section>
  )
  if (v === 3) return (
    <section className="st-sec st-close3" id="contact">
      <div className="st-close-text">{h}{p}{go}</div>
      <div className="st-glass st-chat" aria-label="Example of an audit reply">
        <span className="ds-label">Example</span>
        <span className="st-bub is-me">Hi, here’s our site: yourcompany.com</span>
        <span className="st-bub">Thanks. Three things I’d fix first: 1. say what you do in the first line, 2. put pricing one click away, 3. use one button style.</span>
      </div>
    </section>
  )
  return (
    <section className="st-sec st-close st-close1" id="contact">
      <div className="st-horizon is-up" aria-hidden="true" />
      <div className="st-close-text">{h}{p}</div><Audit />
    </section>
  )
}

const SECTIONS: Record<string, (p: { v: number; shot: boolean }) => ReactNode> = { nav: Nav, hero: Hero, today: Today, offer: Offer, steps: Steps, work: Work, plans: Plans, who: Who, faq: Faq, cta: Close }
type Key = 'nav' | 'hero' | 'today' | 'offer' | 'steps' | 'work' | 'plans' | 'who' | 'faq' | 'cta'
// Default version of each section; the vote board's picks go here.
const PICK: Record<Key, number> = { nav: 0, hero: 27, today: 0, offer: 0, steps: 0, work: 0, plans: 0, who: 0, faq: 0, cta: 0 }

// v4–v6: frosted remixes. [base version, background]; versions not listed draw themselves.
const FX: Partial<Record<Key, Record<number, [number, string]>>> = {
  nav: { 4: [1, 'blobs'], 5: [2, 'hills'], 6: [3, 'photo'], 7: [1, 'hills'] },
  today: { 4: [3, 'blobs'], 5: [1, 'hills'], 6: [2, 'orb'], 7: [3, 'hills'] },
  offer: { 4: [1, 'blobs'], 5: [2, 'photo'], 6: [6, 'aurora'], 7: [1, 'aurora'] },
  steps: { 4: [1, 'blobs'], 5: [3, 'aurora'], 6: [6, 'hills'], 7: [1, 'hills'] },
  work: { 4: [1, 'blobs'], 5: [3, 'orb'], 6: [2, 'hills'], 7: [1, 'aurora'] },
  plans: { 4: [1, 'blobs'], 5: [2, 'aurora'], 6: [3, 'hills'], 7: [1, 'hills'] },
  who: { 4: [1, 'portrait'], 5: [3, 'orb'], 6: [6, 'blobs'], 7: [6, 'aurora'] },
  faq: { 4: [1, 'blobs'], 5: [2, 'hills'], 6: [3, 'aurora'], 7: [1, 'hills'] },
  cta: { 4: [3, 'blobs'], 5: [2, 'hills'], 6: [6, 'orb'], 7: [3, 'aurora'] },
}

export default function StudioPage() {
  // The first-visit intro gate (index.html) hides #root; this page has no intro, so open it.
  useEffect(() => { delete document.documentElement.dataset.gate }, [])
  // Phone fps: a section's looping CSS animations pause while it is off screen (studio.css .st-off), and carry on where they were.
  useEffect(() => {
    const io = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('st-off', !e.isIntersecting)), { rootMargin: '200px 0px' })
    document.querySelectorAll('main.studio section, main.studio footer').forEach(s => io.observe(s))
    return () => io.disconnect()
  }, [])
  // Vote board shots: #/studio?s=<section>&v=<n> renders that one section in that version.
  const q = new URLSearchParams(location.hash.split('?')[1] ?? '')
  const only = q.get('s') as Key | null
  // 22 Dec: the user designs every section in Figma; only the built hero shows until the next frame arrives.
  const keys = (only && only in SECTIONS ? [only] : ['hero']) as Key[]
  return (
    <>{only ? null : <PortfolioNav phone={matchMedia('(max-width: 767px)').matches} onHowIWork={home} onAllProjects={home} />}
    <main className={`studio${only ? ' is-shot' : ''}`}>
      <div className="st-frame">
        {keys.map(k => {
          const S = SECTIONS[k], v = only ? Number(q.get('v') ?? 0) : PICK[k], fx = FX[k]?.[v]
          const guide = v === 7 && GUIDE[k], side = Object.keys(SECTIONS).indexOf(k) % 2 ? 'is-l' : 'is-r'
          return fx ? <div className={`st-fx is-${k}${guide ? ` has-guide ${side}` : ''}`} key={k}><Bg kind={fx[1]} />{guide ? <div className="st-guide"><i className="st-trail" aria-hidden="true" /><Glint size={120} /><Say>{guide}</Say></div> : null}<S v={fx[0]} shot={!!only} /></div> : <S key={k} v={v} shot={!!only} />
        })}
      </div>
    </main></>
  )
}
