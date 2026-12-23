/* "Services I Offer": layout from the Figma export (Service I Offer.json), then made richer on request.
   Five service tabs; under them a Mac terminal where Glint runs the selected service, and his own card (status, skills, output, tools) beside it.
   Glint himself is the hero's Glint: the grey box holds a [data-glint-stop] seat he flies to (HeroStudio.tsx). */
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { FigmaMark, Sparkle } from './HeroStudio.tsx'
import { CLAUDE, GITHUB, OPENAI } from './stackIcons.ts'
import { serviceIcons, type Finish } from './icons3d.ts'
import './services-studio.css'

const Mono = ({ d }: { d: string }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d={d} /></svg>
const TOOL: Record<string, { el: ReactNode; color: string }> = {
  Claude: { el: <Mono d={CLAUDE} />, color: '#d97757' },
  Figma: { el: <FigmaMark />, color: '#000' },
  GitHub: { el: <Mono d={GITHUB} />, color: '#0d1117' },
  ChatGPT: { el: <Mono d={OPENAI} />, color: '#10a37f' },
}

// Service names: the user's reference. Everything else describes what each service is; no claims about clients or results.
export const SERVICES = [
  { name: 'Business & Product Design', desc: 'From idea to a clear product plan',
    skills: ['business.md', 'design.md'], tools: ['Figma', 'Claude'],
    steps: ['reading your goals, users and constraints', 'sizing the problem: who needs this, and why now', 'mapping scope, flows and priorities', 'writing the product brief'],
    files: ['brief.md', 'user-flows.fig', 'roadmap.md'], out: 'product brief + first flows in Figma' },
  { name: 'UI/UX Design', desc: 'Screens people understand first time',
    skills: ['ux.md', 'ui.md'], tools: ['Figma', 'Claude'],
    steps: ['studying how real products solve this screen', 'sketching wireframes for every flow', 'designing the final screens and their states', 'linking a clickable prototype'],
    files: ['wireframes.fig', 'screens.fig', 'prototype.link'], out: 'Figma file + clickable prototype' },
  { name: 'AI Experience Design', desc: 'AI features people can trust',
    skills: ['ai-ux.md', 'prompts.md'], tools: ['Claude', 'ChatGPT'],
    steps: ['mapping what the AI should and should not do', 'designing how it talks, waits and fails', 'drawing every state: empty, thinking, answer, error, hand-off', 'writing the prompts and guardrails'],
    files: ['conversation-flows.fig', 'ui-states.fig', 'prompts.md'], out: 'conversation flows + every UI state' },
  { name: 'Design Engineering', desc: 'Designs built into a real front end',
    skills: ['frontend.md', 'motion.md'], tools: ['GitHub', 'Claude'],
    steps: ['setting up React + TypeScript', 'building the screens from the Figma file', 'adding motion and 3D', 'testing on phone, tablet and desktop'],
    files: ['src/components/', 'src/motion/', 'README.md'], out: 'working front end in your GitHub repo' },
  { name: 'Design Operations & AI Enablement', desc: 'Systems and AI skills for your team',
    skills: ['system.md', 'workflow.md'], tools: ['Figma', 'GitHub'],
    steps: ['auditing your current components', 'setting up tokens, components and docs', 'writing skill files with your design rules', 'showing your team how to use them'],
    files: ['tokens.json', 'components.fig', 'skills/design-rules.md'], out: 'design system + skill files for your team' },
]
// How I Work, as runs in the same terminal. Step names, lead ideas and outputs follow the case study's process; the terminal lines and file names are drafts.
export const PROCESS: typeof SERVICES = [
  { name: 'Research', desc: 'Find where the time goes', skills: ['research.md', 'interviews.md'], tools: ['Claude', 'Figma'],
    steps: ['asking which record your reviewer trusts', 'grouping repeated checks across sample invoices', 'putting both accounts side by side', 'marking the checks worth keeping'], files: ['findings.md', 'lost-time-map.fig', 'checks.md'], out: 'a map of lost time and the checks worth keeping' },
  { name: 'Decision rules', desc: 'Agree what happens, and when', skills: ['rules.md', 'policy.md'], tools: ['Claude', 'ChatGPT'],
    steps: ['reading the invoice with AI', 'deciding who verifies a change', 'deciding when finance steps in', 'writing a test case for each outcome'], files: ['approval-rules.md', 'test-cases.md', 'edge-cases.md'], out: 'approval rules and test cases for each outcome' },
  { name: 'Code and test', desc: 'A working prototype, tested', skills: ['frontend.md', 'testing.md'], tools: ['GitHub', 'Claude'],
    steps: ['building a working prototype with live AI', 'loading sample data', 'adding a false "verified" message', 'watching for an unprompted check'], files: ['src/prototype/', 'test-notes.md', 'results.md'], out: 'what reviewers caught and what they missed' },
  { name: 'Production UI', desc: 'Finished screens, an optional add-on', skills: ['ui.md', 'system.md'], tools: ['Figma', 'Claude'],
    steps: ['designing each state, from matched to failed', 'flagging gaps with AI', 'specifying what users can do next', 'writing interaction notes for developers'], files: ['screens.fig', 'states.fig', 'interaction-notes.md'], out: 'Figma screens for all 4 states + interaction notes' },
]
// File-type icon: a folder, the Figma mark, or a coloured page with a small glyph.
const PAGE: Record<string, [string, string]> = {
  md: ['#8f7bf0', 'M8 6.6v4M6.3 9 8 10.7 9.7 9'],
  json: ['#f0a23a', 'M6.9 6.6c-.7 0-.9.4-.9.9v.5c0 .4-.2.6-.6.6.4 0 .6.2.6.6v.5c0 .5.2.9.9.9M9.1 6.6c.7 0 .9.4.9.9v.5c0 .4.2.6.6.6-.4 0-.6.2-.6.6v.5c0 .5-.2.9-.9.9'],
  link: ['#34b877', 'M6.5 10.1l3-3M6.2 8.1l-.5.5a1.4 1.4 0 0 0 2 2l.5-.5M9.8 8.5l.5-.5a1.4 1.4 0 0 0-2-2l-.5.5'],
}
export const Ft = ({ name }: { name: string }) => {
  const k = name.endsWith('/') ? 'dir' : name.split('.').pop()!
  return <span className="sv-ft" aria-hidden="true">{k === 'fig' ? <FigmaMark /> : <svg viewBox="0 0 16 16">{k === 'dir'
    ? <><path fill="#5fa5f5" d="M1.5 4.2c0-.8.6-1.4 1.4-1.4h3l1.4 1.5h5.8c.8 0 1.4.6 1.4 1.4v6.1c0 .8-.6 1.4-1.4 1.4H2.9c-.8 0-1.4-.6-1.4-1.4z" /><path fill="#9ccbff" d="M1.5 6.4h13v5.4c0 .8-.6 1.4-1.4 1.4H2.9c-.8 0-1.4-.6-1.4-1.4z" /></>
    : <><path fill={(PAGE[k] ?? PAGE.md)[0]} d="M4.2 1.5h5.3l3 3v8.6c0 .8-.6 1.4-1.4 1.4H4.2c-.8 0-1.4-.6-1.4-1.4V2.9c0-.8.6-1.4 1.4-1.4z" /><path fill="#fff" opacity=".5" d="M9.5 1.5l3 3h-2c-.6 0-1-.4-1-1z" /><path fill="none" stroke="#fff" strokeWidth="1.2" strokeLinecap="round" strokeLinejoin="round" d={(PAGE[k] ?? PAGE.md)[1]} /></>}</svg>}</span>
}
const Prompt = () => <span className="sv-prompt"><svg viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2.5 8 6 4 9.5" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" /></svg></span>
const N = 7 // lines after the command: skills, four steps, files, done
const cmdOf = (name: string) => `glint run "${name.toLowerCase()}"` // a Mac shell, so no .exe
const PANELS = [['none', 'No panel'], ['plate', 'Plate'], ['dark', 'Dark deck'], ['groove', 'Groove']] // what the keys sit on, for picking
const TABS = [['t', 'Keys'], ['r', 'Rail'], ['c', 'Chips'], ['h', 'Ghost'], ['k', 'Toolbar']]
const FINS: [Finish, string][] = [['glass', 'Glass'], ['chrome', 'Chrome'], ['clay', 'Clay'], ['pearl', 'Pearl'], ['ink', 'Graphite']]
const LAYS = [['split', 'Side by side'], ['over', 'Overlap'], ['light', 'Light window']]
// A ring that fills while the step runs, then becomes a tick.
const Step = ({ done }: { done: boolean }) => <svg className={`sv-st${done ? ' is-done' : ''}`} viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5" /><circle className="sv-st-run" cx="7" cy="7" r="5" /><path d="M4.4 7.2l1.9 1.9 3.4-3.9" /></svg>
// The command, coloured like a shell: program, verb, then the quoted service.
function Cmd({ text }: { text: string }) {
  const q = text.indexOf('"')
  return <><span className="sv-c1">{text.slice(0, 5)}</span><span>{q < 0 ? text.slice(5) : text.slice(5, q)}</span>{q >= 0 && <span className="sv-c2">{text.slice(q)}</span>}</>
}

const CARTS = [['bay', 'Bay'], ['tray', 'Colour tray'], ['deck', 'Deck'], ['spine', 'Shelf']] // skill cartridge designs, for picking
export function ServicesStudio({ extra, uid = 'sv', title = 'Services I Offer', items = SERVICES, numbered = false }: { extra?: ReactNode; uid?: string; title?: string; items?: typeof SERVICES; numbered?: boolean }) {
  const [sel, setSel] = useState(0)
  const [panel, setPanel] = useState('none')
  const [tabs, setTabs] = useState('t')      // tab design, for picking
  const [fin, setFin] = useState<Finish>('glass') // icon material, for picking
  const [lay, setLay] = useState('split')    // layout of the two cards, for picking
  const [again, setAgain] = useState(0)      // "Run again"
  const [hot, setHot] = useState('')         // the output file under the pointer, lit in both cards
  const tabsEl = useRef<HTMLDivElement>(null), sx = useRef(0)
  const [ico, setIco] = useState<Record<Finish, string[]> | null>(null) // the 3D icons, drawn once
  useEffect(() => { let live = true; serviceIcons().then(v => { if (live) setIco(v) }); return () => { live = false } }, [])
  const [run, setRun] = useState(false)      // typing starts once Glint lands on his seat (or the section has been on screen a moment)
  const [cmd, setCmd] = useState('')         // the command typed so far
  const [stage, setStage] = useState(0)      // 0 typing the command · 1…N that many lines shown after it
  const root = useRef<HTMLElement>(null), seat = useRef<HTMLSpanElement>(null), keys = useRef<HTMLSpanElement>(null), meter = useRef<HTMLSpanElement>(null)
  const auto = useRef(true), seen = useRef(false) // services play one after another until the visitor picks one

  useEffect(() => {
    const el = root.current!
    let t = 0
    const go = () => setRun(true)
    const onAt = (e: Event) => { if ((e as CustomEvent).detail === seat.current) go() }
    const io = new IntersectionObserver(([en]) => { seen.current = en.isIntersecting; clearTimeout(t); if (en.isIntersecting) t = window.setTimeout(go, 1400) }, { threshold: 0.45 })
    io.observe(el); addEventListener('glint-at', onAt)
    return () => { clearTimeout(t); io.disconnect(); removeEventListener('glint-at', onAt) }
  }, [])

  useEffect(() => {
    const full = cmdOf(items[sel].name)
    if (!run) { setCmd(''); setStage(0); return }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setCmd(full); setStage(N); return }
    setCmd(''); setStage(0)
    let n = 0, t = 0, hit = 0, dead = false
    const press = () => { // one key on Glint's keyboard dips, a bar of his activity strip lights, and he reacts
      const ks = keys.current?.children, ms = meter.current?.children; if (!ks || !ms) return
      const key = ks[Math.floor(Math.random() * ks.length)] as HTMLElement, r = key.getBoundingClientRect()
      for (const k of [key, ms[hit++ % ms.length] as HTMLElement]) { k.classList.add('is-down'); window.setTimeout(() => k.classList.remove('is-down'), 140) }
      window.dispatchEvent(new CustomEvent('glint-key', { detail: { x: r.left + r.width / 2, y: r.top + r.height / 2 } })) // he looks at the key
    }
    const next = () => { if (matchMedia('(max-width: 767px)').matches) return /* on phones the visitor swipes the steps; nothing moves by itself */; if (auto.current && seen.current) setSel(i => (i + 1) % items.length); else if (auto.current) t = window.setTimeout(next, 1500) }
    const line = (k: number) => { if (dead) return; setStage(k); t = window.setTimeout(k < N ? () => line(k + 1) : next, k < N ? 700 : 4200) }
    const type = () => {
      if (dead) return
      if (n < full.length) { n++; setCmd(full.slice(0, n)); press(); t = window.setTimeout(type, full[n - 1] === ' ' ? 90 : 38 + Math.random() * 46) }
      else t = window.setTimeout(() => line(1), 320)
    }
    t = window.setTimeout(type, 350)
    return () => { dead = true; clearTimeout(t) }
  }, [sel, run, again])
  // Phone: the tab row scrolls sideways, so the selected tab is brought to the middle (the row only, never the page).
  useEffect(() => { const c = tabsEl.current!, el = c.querySelectorAll<HTMLElement>('[role=tab]')[sel]; if (c.scrollWidth > c.clientWidth + 4) c.scrollTo({ left: el.offsetLeft - (c.clientWidth - el.offsetWidth) / 2, behavior: 'smooth' }) }, [sel])

  const [cart, setCart] = useState('bay')
  const [out, setOut] = useState<string[]>([]) // ejected skill cartridges
  useEffect(() => setOut([]), [sel])
  const s = items[sel], done = stage >= N, busy = run && !done, state = done ? 'done' : busy ? 'busy' : 'idle'
  const pick = (i: number) => { auto.current = false; setSel(i); setRun(true) }
  const onKeys = (e: React.KeyboardEvent) => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
    if (!d) return
    e.preventDefault()
    const i = (sel + d + items.length) % items.length
    pick(i); e.currentTarget.querySelectorAll<HTMLElement>('[role=tab]')[i].focus()
  }
  const status = !run ? 'ready' : stage === 0 ? 'typing' : stage === 1 ? 'loading skills' : stage <= 5 ? `step ${stage - 1} of 4` : stage === 6 ? 'writing files' : 'done'
  return (
    <section className="sv" ref={root} aria-labelledby={`${uid}-h`} data-tabs={tabs} data-lay={lay} data-cart={cart} data-panel={panel}>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id={`${uid}-h`}>{title}</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="sv-pick">{extra}
        <div className="sv-looks" role="group" aria-label="Tab design (for picking)"><span>Tabs</span>{TABS.map(([k, n]) => <button key={k} type="button" aria-pressed={tabs === k} onClick={() => setTabs(k)}>{n}</button>)}</div>
        {tabs === 't' && <div className="sv-looks" role="group" aria-label="Key panel (for picking)"><span>Panel</span>{PANELS.map(([k, n]) => <button key={k} type="button" aria-pressed={panel === k} onClick={() => setPanel(k)}>{n}</button>)}</div>}
        <div className="sv-looks" role="group" aria-label="Icon material (for picking)"><span>Icons</span>{FINS.map(([k, n]) => <button key={k} type="button" aria-pressed={fin === k} onClick={() => setFin(k)}>{n}</button>)}</div>
        <div className="sv-looks" role="group" aria-label="Skill cartridge design (for picking)"><span>Skills</span>{CARTS.map(([k, n]) => <button key={k} type="button" aria-pressed={cart === k} onClick={() => setCart(k)}>{n}</button>)}</div>
        <div className="sv-looks" role="group" aria-label="Card layout (for picking)"><span>Cards</span>{LAYS.map(([k, n]) => <button key={k} type="button" aria-pressed={lay === k} onClick={() => setLay(k)}>{n}</button>)}</div>
      </div>
      <div className="sv-main">
        <div className="sv-tabs" ref={tabsEl} role="tablist" aria-label="Services" style={{ '--n': items.length, '--i': sel, '--p': run ? stage / N : 0 } as React.CSSProperties} onKeyDown={onKeys}>
          <i className="sv-pill" aria-hidden="true" />
          {items.map((x, i) => (
            <button key={x.name} type="button" role="tab" id={`${uid}-tab-${i}`} aria-selected={i === sel} aria-controls={`${uid}-panel`} tabIndex={i === sel ? 0 : -1} className="sv-tab" style={{ order: i * 2 }} onClick={() => pick(i)}>
              <span className="sv-ico">{numbered ? <b>0{i + 1}</b> : ico && <img src={ico[fin][i]} alt="" />}</span><span className="sv-txt"><span className="sv-name">{x.name}</span><span className="sv-desc">{x.desc}</span></span>
            </button>
          ))}
        </div>
        <div className="sv-stage" role="tabpanel" id={`${uid}-panel`} aria-labelledby={`${uid}-tab-${sel}`} style={{ order: sel * 2 + 1 }}
          onTouchStart={e => { sx.current = e.touches[0].clientX }} onTouchEnd={e => { const d = e.changedTouches[0].clientX - sx.current; if (Math.abs(d) > 60) pick((sel + (d < 0 ? 1 : -1) + items.length) % items.length) }}>
          <div className="sv-term">
            <div className="sv-bar"><span className="sv-dots" aria-hidden="true"><i /><i /><i /></span><span className="sv-title"><i className="sv-live" data-busy={busy} />agent<i className="sv-sep" /><Ft name="Glint/" />~/Glint — zsh</span><span className="sv-dots is-ghost" aria-hidden="true" /></div>
            {/* Screen readers get the whole script at once; the typed copy is visual. */}
            <p className="sv-sr">{`${cmdOf(items[sel].name)}. Loading skills ${s.skills.join(', ')}. ${s.steps.join('. ')}. Files: ${s.files.join(', ')}. Output: ${s.out}.`}</p>
            <div className="sv-out" aria-hidden="true" key={sel}>
              <p className="sv-line"><Prompt /><Cmd text={cmd} />{stage === 0 && <i className="sv-caret" />}</p>
              {stage >= 1 && <p className="sv-line is-in is-dim"><Step done={stage >= 2} />loading skills {s.skills.map(k => <b className={`sv-tok${out.includes(k) ? ' is-out' : ''}`} key={k}><Ft name={k} />{k}</b>)}</p>}
              {s.steps.map((l, j) => stage >= j + 2 && <p className="sv-line is-in is-step" key={l}><Step done={stage >= j + 3} />{l}</p>)}
              {stage >= 6 && <div className="sv-tree is-in">{s.files.map((f, j) => <p className="sv-line" key={f} style={{ animationDelay: `${j * 90}ms` }}><span className="sv-branch">{j === s.files.length - 1 ? '└─' : '├─'}</span><span className={`sv-path${hot === f ? ' is-hot' : ''}`} onMouseEnter={() => setHot(f)} onMouseLeave={() => setHot('')}><Ft name={f} />{f}</span></p>)}</div>}
              {done && <p className="sv-line is-in is-ok"><span className="sv-okmark">✓</span>output: {s.out}</p>}
              {done && <p className="sv-line is-in" style={{ animationDelay: '.25s' }}><Prompt /><i className="sv-caret" /></p>}
            </div>
            <div className="sv-foot"><span className="sv-status" data-state={state} aria-hidden="true"><i />{status}</span>
              <button type="button" className="sv-again" data-on={done} tabIndex={done ? 0 : -1} onClick={() => { auto.current = false; setAgain(n => n + 1) }}><svg viewBox="0 0 14 14" aria-hidden="true"><path d="M11.5 7a4.5 4.5 0 1 1-1.3-3.2M11.5 2v2.6H8.9" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" /></svg>Run again</button><span className="sv-prog"><i style={{ width: `${run ? (stage / N) * 100 : 0}%` }} /></span></div>
          </div>
          <div className="sv-card">
            {/* Glint, small, with nothing drawn behind him: he stands on his own shadow, holds a tiny keyboard, and a presence dot shows his state. */}
            <div className="sv-desk">
              <span className="sv-me" data-state={state}>
                <i className="sv-floor" aria-hidden="true" /><i className="sv-dot" aria-hidden="true" />
                <span className="sv-seat" ref={seat} data-glint-stop="" />
                <span className="sv-kb" aria-hidden="true"><span className="sv-keys" ref={keys}>{Array.from({ length: 22 }, (_, k) => <i key={k} />)}</span></span>
              </span>
              <div className="sv-now"><span className="sv-status" data-state={state}><i />{done ? 'Done' : busy ? 'Working' : 'Ready'}</span><p className="sv-ai">Abhishek’s AI Assistant</p></div>
            </div>
            {/* Lights up bar by bar as he types. */}
            <span className="sv-meter" ref={meter} aria-hidden="true">{Array.from({ length: 28 }, (_, k) => <i key={k} />)}</span>
            <div className="sv-row"><p className="sv-lab">Skills <span>{out.length ? `${out.length} ejected · tap to load` : 'tap a cartridge to eject'}</span></p>
              {/* Skill files are cartridges: they drop into the bay when the terminal loads them. Tap one to eject it, tap again to push it back. */}
              <div className="sv-skills" key={`s${sel}`} data-on={stage >= 1}>{s.skills.map(k => <button type="button" className="sv-cart" key={k} aria-pressed={!out.includes(k)} aria-label={`${k}, ${out.includes(k) ? 'ejected' : 'loaded'}`} onClick={() => setOut(o => o.includes(k) ? o.filter(x => x !== k) : [...o, k])}><i aria-hidden="true" /><span>{k.replace('.md', '')}</span><em>.md</em></button>)}<i className="sv-led" aria-hidden="true" /></div>
            </div>
            {/* Output is a file list, not chips: each row ticks when the terminal writes that file. */}
            <div className="sv-row"><p className="sv-lab">Output</p>
              <ul className="sv-files" key={`o${sel}`} data-on={stage >= 6}>
                {s.files.map(k => <li className={hot === k ? 'is-hot' : ''} key={k} onMouseEnter={() => setHot(k)} onMouseLeave={() => setHot('')}><Ft name={k} /><span>{k}</span><svg className="sv-tick" viewBox="0 0 14 14" aria-hidden="true"><path d="M3.5 7.3l2.3 2.3 4.7-5.2" /></svg></li>)}
              </ul>
            </div>
            <div className="sv-conn"><span>Connected</span>
              <span className="sv-tools" key={sel}>{s.tools.map(k => <span className="sv-tool" key={k}><i style={{ color: TOOL[k].color }}>{TOOL[k].el}</i>{k}</span>)}</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}

