/* "Services I Offer": layout from the Figma export (Service I Offer.json), then made richer on request.
   Five service tabs; under them a Mac terminal where Glint runs the selected service, and his own card (status, skills, output, tools) beside it.
   Glint himself is the hero's Glint: the grey box holds a [data-glint-stop] seat he flies to (HeroStudio.tsx). */
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { FigmaMark, Sparkle } from './HeroStudio.tsx'
import { CLAUDE, GITHUB, OPENAI } from './stackIcons.ts'
import './services-studio.css'

const I = ({ children }: { children: ReactNode }) => <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{children}</svg>
const Mono = ({ d }: { d: string }) => <svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d={d} /></svg>
const TOOL: Record<string, { el: ReactNode; color: string }> = {
  Claude: { el: <Mono d={CLAUDE} />, color: '#d97757' },
  Figma: { el: <FigmaMark />, color: '#000' },
  GitHub: { el: <Mono d={GITHUB} />, color: '#0d1117' },
  ChatGPT: { el: <Mono d={OPENAI} />, color: '#10a37f' },
}
const File = () => <svg className="sv-file" viewBox="0 0 14 14" aria-hidden="true"><path fill="currentColor" d="M8.2 1.3c.1 0 .15.07.15.15v3.3c0 .24.2.44.43.44h2.63c.08 0 .14.06.14.14v5.75c0 .89-.72 1.6-1.6 1.6H4.08c-.88 0-1.6-.71-1.6-1.6V2.9c0-.88.72-1.6 1.6-1.6H8.2Zm1.2.24c-.08-.07-.2 0-.2.1v2.53c0 .08.07.14.15.14h1.92c.07 0 .11-.07.07-.13L9.58 1.74a1 1 0 0 0-.19-.2Z" /></svg>

// Service names: the user's reference. Everything else describes what each service is; no claims about clients or results.
const SERVICES = [
  { name: 'Business & Product Design', desc: 'From idea to a clear product plan', c: ['#ffc46b', '#ff8a3d', '#d9641c'],
    icon: <I><rect x="3" y="7" width="18" height="13" rx="2" /><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18" /></I>,
    skills: ['business.md', 'design.md'], tools: ['Figma', 'Claude'],
    steps: ['reading your goals, users and constraints', 'sizing the problem: who needs this, and why now', 'mapping scope, flows and priorities', 'writing the product brief'],
    files: ['brief.md', 'user-flows.fig', 'roadmap.md'], out: 'product brief + first flows in Figma' },
  { name: 'UI/UX Design', desc: 'Screens people understand first time', c: ['#a99bff', '#6a4fe0', '#4a31b8'],
    icon: <I><rect x="3" y="4" width="18" height="16" rx="2" /><path d="M3 9h18M9 9v11" /></I>,
    skills: ['ux.md', 'ui.md'], tools: ['Figma', 'Claude'],
    steps: ['studying how real products solve this screen', 'sketching wireframes for every flow', 'designing the final screens and their states', 'linking a clickable prototype'],
    files: ['wireframes.fig', 'screens.fig', 'prototype.link'], out: 'Figma file + clickable prototype' },
  { name: 'AI Experience Design', desc: 'AI features people can trust', c: ['#ffa3d1', '#ee5aa8', '#c23a86'],
    icon: <I><path d="M11 4l1.7 4.8L17.5 10.5l-4.8 1.7L11 17l-1.7-4.8L4.5 10.5l4.8-1.7z" /><path d="M18.5 15.5v4M16.5 17.5h4" /></I>,
    skills: ['ai-ux.md', 'prompts.md'], tools: ['Claude', 'ChatGPT'],
    steps: ['mapping what the AI should and should not do', 'designing how it talks, waits and fails', 'drawing every state: empty, thinking, answer, error, hand-off', 'writing the prompts and guardrails'],
    files: ['conversation-flows.fig', 'ui-states.fig', 'prompts.md'], out: 'conversation flows + every UI state' },
  { name: 'Design Engineering', desc: 'Designs built into a real front end', c: ['#8cc6ff', '#3f84ee', '#2a62c4'],
    icon: <I><path d="M8 8l-4 4 4 4M16 8l4 4-4 4M14 5l-4 14" /></I>,
    skills: ['frontend.md', 'motion.md'], tools: ['GitHub', 'Claude'],
    steps: ['setting up React + TypeScript', 'building the screens from the Figma file', 'adding motion and 3D', 'testing on phone, tablet and desktop'],
    files: ['src/components/', 'src/motion/', 'README.md'], out: 'working front end in your GitHub repo' },
  { name: 'Design Operations & AI Enablement', desc: 'Systems and AI skills for your team', c: ['#7fe3c0', '#22b08a', '#14876a'],
    icon: <I><path d="M12 3l9 5-9 5-9-5z" /><path d="M3 13l9 5 9-5" /></I>,
    skills: ['system.md', 'workflow.md'], tools: ['Figma', 'GitHub'],
    steps: ['auditing your current components', 'setting up tokens, components and docs', 'writing skill files with your design rules', 'showing your team how to use them'],
    files: ['tokens.json', 'components.fig', 'skills/design-rules.md'], out: 'design system + skill files for your team' },
]
const N = 7 // lines after the command: skills, four steps, files, done
const cmdOf = (i: number) => `glint run "${SERVICES[i].name.toLowerCase()}"` // a Mac shell, so no .exe
const TABS = [['b', 'A · 3D icons'], ['c', 'B · Cards'], ['d', 'C · Dock'], ['a', 'D · Figma']]
// A ring that fills while the step runs, then becomes a tick.
const Step = ({ done }: { done: boolean }) => <svg className={`sv-st${done ? ' is-done' : ''}`} viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5" /><circle className="sv-st-run" cx="7" cy="7" r="5" /><path d="M4.4 7.2l1.9 1.9 3.4-3.9" /></svg>
// The command, coloured like a shell: program, verb, then the quoted service.
function Cmd({ text }: { text: string }) {
  const q = text.indexOf('"')
  return <><span className="sv-c1">{text.slice(0, 5)}</span><span>{q < 0 ? text.slice(5) : text.slice(5, q)}</span>{q >= 0 && <span className="sv-c2">{text.slice(q)}</span>}</>
}

export function ServicesStudio() {
  const [sel, setSel] = useState(0)
  const [tabs, setTabs] = useState('b')      // tab design, for picking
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
    const full = cmdOf(sel)
    if (!run) { setCmd(''); setStage(0); return }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setCmd(full); setStage(N); return }
    setCmd(''); setStage(0)
    let n = 0, t = 0, hit = 0, dead = false
    const press = () => { // one key on Glint's keyboard dips, a bar of his activity strip lights, and he reacts
      const ks = keys.current?.children, ms = meter.current?.children; if (!ks || !ms) return
      for (const k of [ks[Math.floor(Math.random() * ks.length)], ms[hit++ % ms.length]] as HTMLElement[]) { k.classList.add('is-down'); window.setTimeout(() => k.classList.remove('is-down'), 140) }
      window.dispatchEvent(new Event('glint-key'))
    }
    const next = () => { if (auto.current && seen.current) setSel(i => (i + 1) % SERVICES.length); else if (auto.current) t = window.setTimeout(next, 1500) }
    const line = (k: number) => { if (dead) return; setStage(k); t = window.setTimeout(k < N ? () => line(k + 1) : next, k < N ? 700 : 4200) }
    const type = () => {
      if (dead) return
      if (n < full.length) { n++; setCmd(full.slice(0, n)); press(); t = window.setTimeout(type, full[n - 1] === ' ' ? 90 : 38 + Math.random() * 46) }
      else t = window.setTimeout(() => line(1), 320)
    }
    t = window.setTimeout(type, 350)
    return () => { dead = true; clearTimeout(t) }
  }, [sel, run])

  const s = SERVICES[sel], done = stage >= N, busy = run && !done, state = done ? 'done' : busy ? 'busy' : 'idle'
  const pick = (i: number) => { auto.current = false; setSel(i); setRun(true) }
  const onKeys = (e: React.KeyboardEvent) => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
    if (!d) return
    e.preventDefault()
    const i = (sel + d + SERVICES.length) % SERVICES.length
    pick(i); e.currentTarget.querySelectorAll<HTMLElement>('[role=tab]')[i].focus()
  }
  const status = !run ? 'ready' : stage === 0 ? 'typing' : stage === 1 ? 'loading skills' : stage <= 5 ? `step ${stage - 1} of 4` : stage === 6 ? 'writing files' : 'done'
  return (
    <section className="sv" ref={root} aria-labelledby="sv-h" data-tabs={tabs}>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="sv-h">Services I Offer</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="sv-looks" role="group" aria-label="Tab design (for picking)">
        {TABS.map(([k, n]) => <button key={k} type="button" aria-pressed={tabs === k} onClick={() => setTabs(k)}>{n}</button>)}
      </div>
      <div className="sv-main">
        <div className="sv-tabs" role="tablist" aria-label="Services" style={{ '--i': sel, '--p': run ? stage / N : 0 } as React.CSSProperties} onKeyDown={onKeys}>
          <i className="sv-pill" aria-hidden="true" />
          {SERVICES.map((x, i) => (
            <button key={x.name} type="button" role="tab" id={`sv-tab-${i}`} aria-selected={i === sel} aria-controls="sv-panel" tabIndex={i === sel ? 0 : -1} className="sv-tab"
              style={{ '--c1': x.c[0], '--c2': x.c[1], '--c3': x.c[2] } as React.CSSProperties} onClick={() => pick(i)}>
              <span className="sv-ico">{x.icon}</span><span className="sv-txt"><span className="sv-name">{x.name}</span><span className="sv-desc">{x.desc}</span></span>
            </button>
          ))}
        </div>
        <div className="sv-stage" role="tabpanel" id="sv-panel" aria-labelledby={`sv-tab-${sel}`}>
          <div className="sv-term">
            <div className="sv-bar"><span className="sv-dots" aria-hidden="true"><i /><i /><i /></span><span className="sv-title"><i className="sv-live" data-busy={busy} />agent<i className="sv-sep" />~/Glint — zsh</span><span className="sv-dots is-ghost" aria-hidden="true" /></div>
            {/* Screen readers get the whole script at once; the typed copy is visual. */}
            <p className="sv-sr">{`${cmdOf(sel)}. Loading skills ${s.skills.join(', ')}. ${s.steps.join('. ')}. Files: ${s.files.join(', ')}. Output: ${s.out}.`}</p>
            <div className="sv-out" aria-hidden="true" key={sel}>
              <p className="sv-line"><span className="sv-prompt">%</span><Cmd text={cmd} />{stage === 0 && <i className="sv-caret" />}</p>
              {stage >= 1 && <p className="sv-line is-in is-dim"><Step done={stage >= 2} />loading skills {s.skills.map(k => <b className="sv-tok" key={k}>{k}</b>)}</p>}
              {s.steps.map((l, j) => stage >= j + 2 && <p className="sv-line is-in is-step" key={l}><Step done={stage >= j + 3} />{l}</p>)}
              {stage >= 6 && <div className="sv-tree is-in">{s.files.map((f, j) => <p className="sv-line" key={f} style={{ animationDelay: `${j * 90}ms` }}><span className="sv-branch">{j === s.files.length - 1 ? '└─' : '├─'}</span><span className="sv-path">{f}</span></p>)}</div>}
              {done && <p className="sv-line is-in is-ok"><span className="sv-okmark">✓</span>output: {s.out}</p>}
              {done && <p className="sv-line is-in" style={{ animationDelay: '.25s' }}><span className="sv-prompt">%</span><i className="sv-caret" /></p>}
            </div>
            <div className="sv-foot" aria-hidden="true"><span className="sv-status" data-state={state}><i />{status}</span><span className="sv-prog"><i style={{ width: `${run ? (stage / N) * 100 : 0}%` }} /></span></div>
          </div>
          <div className="sv-card">
            <div className="sv-desk">
              <span className="sv-box"><span className="sv-seat" ref={seat} data-glint-stop="" /><span className="sv-keys" ref={keys} aria-hidden="true">{Array.from({ length: 24 }, (_, k) => <i key={k} />)}</span></span>
              <div className="sv-now"><span className="sv-status" data-state={state}><i />{done ? 'Done' : busy ? 'Working' : 'Ready'}</span><p className="sv-ai">Abhishek’s AI Assistant</p></div>
            </div>
            {/* Lights up bar by bar as he types. */}
            <span className="sv-meter" ref={meter} aria-hidden="true">{Array.from({ length: 28 }, (_, k) => <i key={k} />)}</span>
            <div className="sv-row"><p className="sv-lab">Skills</p>
              <div className="sv-skills" key={`s${sel}`} data-on={stage >= 2}>{s.skills.map(k => <span className="sv-skill" key={k}><File />{k}</span>)}</div>
            </div>
            <div className="sv-row"><p className="sv-lab">Output</p>
              <div className="sv-skills" key={`o${sel}`} data-on={stage >= 6}>{s.files.map(k => <span className="sv-skill" key={k}>{k}</span>)}</div>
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
