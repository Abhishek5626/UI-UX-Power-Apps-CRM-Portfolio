/* "Services I Offer": built 1:1 from the Figma export (Service I Offer.json, frame 1306 × 812).
   Five service tabs; under them a terminal where Glint types the selected service, and his card (skills + connected tools) beside it.
   Glint himself is the hero's Glint: the grey box holds a [data-glint-stop] seat he flies to (HeroStudio.tsx). */
import { mountMac3D } from './mac3d.ts'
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

// Service names: the user's reference. Commands, skills and steps describe what each service is; no claims about clients or results.
const SERVICES = [
  { name: 'Business & Product Design', icon: <I><rect x="3" y="7" width="18" height="13" rx="2" /><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 13h18" /></I>,
    skills: ['business.md', 'design.md'], tools: ['Figma', 'Claude'],
    lines: ['reading your goals, users and constraints', 'mapping the product: scope, flows, priorities', 'output: product brief + first flows in Figma'] },
  { name: 'UI/UX Design', icon: <I><rect x="3" y="4" width="18" height="16" rx="2" /><path d="M3 9h18M9 9v11" /></I>,
    skills: ['ux.md', 'ui.md'], tools: ['Figma', 'Claude'],
    lines: ['studying how real products solve this screen', 'wireframes, then hi-fi screens, then a prototype', 'output: Figma file + clickable prototype'] },
  { name: 'AI Experience Design', icon: <I><path d="M11 4l1.7 4.8L17.5 10.5l-4.8 1.7L11 17l-1.7-4.8L4.5 10.5l4.8-1.7z" /><path d="M18.5 15.5v4M16.5 17.5h4" /></I>,
    skills: ['ai-ux.md', 'prompts.md'], tools: ['Claude', 'ChatGPT'],
    lines: ['designing how the AI talks, waits and fails', 'states: empty, thinking, answer, error, hand-off', 'output: conversation flows + every UI state'] },
  { name: 'Design Engineering', icon: <I><path d="M8 8l-4 4 4 4M16 8l4 4-4 4M14 5l-4 14" /></I>,
    skills: ['frontend.md', 'motion.md'], tools: ['GitHub', 'Claude'],
    lines: ['building the design in React + TypeScript', 'motion, 3D and responsive passes', 'output: working front end in your GitHub repo'] },
  { name: 'Design Operations & AI Enablement', icon: <I><path d="M12 3l9 5-9 5-9-5z" /><path d="M3 13l9 5 9-5" /></I>,
    skills: ['system.md', 'workflow.md'], tools: ['Figma', 'GitHub'],
    lines: ['setting up tokens, components and docs', 'teaching your team’s AI your design rules', 'output: design system + skill files for your team'] },
]

// What each service produces, as a small drawing in three steps (data-s = the step that reveals it).
const Bar = ({ w, c }: { w: string; c?: string }) => <i className="vg-bar" style={{ width: w, background: c }} />
const ART: ReactNode[] = [
  <>
    <div className="vg-row" data-s="1"><span className="vg-chip">Goal</span><span className="vg-chip">Users</span><span className="vg-chip">Constraints</span></div>
    <div className="vg-row is-flow" data-s="2"><span className="vg-chip">Discover</span><i className="vg-link" /><span className="vg-chip is-on">Scope</span><i className="vg-link" /><span className="vg-chip">Flows</span><i className="vg-link" /><span className="vg-chip">Ship</span></div>
    <div className="vg-card" data-s="3"><b className="vg-t">Product brief</b><span className="vg-check"><Bar w="62%" /></span><span className="vg-check"><Bar w="78%" /></span><span className="vg-check"><Bar w="48%" /></span></div>
  </>,
  <>
    <div className="vg-row is-screens">
      <div className="vg-phone" data-s="1"><i className="vg-blk" style={{ height: 14, width: '55%' }} /><i className="vg-blk" style={{ height: 58 }} /><i className="vg-blk" style={{ height: 8 }} /><i className="vg-blk" style={{ height: 8, width: '70%' }} /><i className="vg-blk" style={{ height: 22, marginTop: 'auto' }} /></div>
      <i className="vg-link is-arrow" data-s="2" />
      <div className="vg-phone is-hi" data-s="2"><b className="vg-t">Trips</b><i className="vg-blk is-img" style={{ height: 58 }} /><Bar w="100%" /><Bar w="70%" /><i className="vg-blk is-cta" style={{ height: 22, marginTop: 'auto' }} /></div>
    </div>
    <div className="vg-row" data-s="3"><span className="vg-chip is-on">Clickable prototype</span><span className="vg-chip">Figma file</span></div>
  </>,
  <>
    <span className="vg-me" data-s="1">Where is my order?</span>
    <span className="vg-ai is-dots" data-s="1"><i /><i /><i /></span>
    <div className="vg-row is-wrap" data-s="2"><span className="vg-chip">Empty</span><span className="vg-chip is-on">Thinking</span><span className="vg-chip">Answer</span><span className="vg-chip">Error</span><span className="vg-chip">Hand-off</span></div>
    <div className="vg-ai" data-s="3"><Bar w="180px" /><Bar w="130px" /><span className="vg-row is-left"><span className="vg-chip">Source</span><span className="vg-chip">Talk to a person</span></span></div>
  </>,
  <>
    <div className="vg-card is-code" data-s="1"><Bar w="46%" c="#c792ea" /><Bar w="72%" c="#82aaff" /><Bar w="58%" c="#c3e88d" /><Bar w="34%" c="#5c5f66" /></div>
    <div className="vg-row is-apart" data-s="2"><span className="vg-btn">Start a project</span>
      <svg className="vg-curve" viewBox="0 0 40 32" aria-hidden="true"><path d="M2 30 C 16 30, 12 2, 38 2" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" /><circle cx="2" cy="30" r="2" fill="currentColor" /><circle cx="38" cy="2" r="2" fill="currentColor" /></svg>
    </div>
    <div className="vg-row is-devices" data-s="3"><i className="vg-dev" style={{ width: 96, height: 60 }} /><i className="vg-dev" style={{ width: 44, height: 60 }} /><i className="vg-dev" style={{ width: 26, height: 52 }} /><span className="vg-chip is-on">In your repo</span></div>
  </>,
  <>
    <div className="vg-row is-apart" data-s="1"><span className="vg-row">{['#5236c4', '#8f7bf0', '#d6ccfb', '#161616', '#e4e4ea'].map(c => <i className="vg-dot" key={c} style={{ background: c }} />)}</span><span className="vg-type"><b>Aa</b><span>Aa</span><small>Aa</small></span></div>
    <div className="vg-row is-apart" data-s="2"><span className="vg-btn">Button</span><span className="vg-input"><Bar w="60%" /></span><i className="vg-toggle" /><i className="vg-tick" /></div>
    <div className="vg-card" data-s="3"><b className="vg-t"><File />design-rules.md</b><Bar w="84%" /><Bar w="66%" /><span className="vg-row is-left"><span className="vg-chip is-on">Read by your team’s AI</span></span></div>
  </>,
]
const cmdOf = (i: number) => `glint run "${SERVICES[i].name.toLowerCase()}"` // a Mac shell, so no .exe

export function ServicesStudio() {
  const [sel, setSel] = useState(0)
  const [look, setLook] = useState('m') // for picking: m = workspace on a 3D MacBook, w = workspace alone, 0 = the Figma build
  const gl = useRef<HTMLCanvasElement>(null)
  useEffect(() => { if (look === 'm') return mountMac3D(gl.current!) }, [look])
  const [run, setRun] = useState(false)      // typing starts once Glint lands on his seat (or the section has been on screen a moment)
  const [cmd, setCmd] = useState('')         // the command typed so far
  const [stage, setStage] = useState(0)      // 0 typing the command · 1 skills loading · 2+ output lines shown (stage - 1 of them)
  const root = useRef<HTMLElement>(null), seat = useRef<HTMLSpanElement>(null), keys = useRef<HTMLSpanElement>(null)

  useEffect(() => {
    const el = root.current!
    let t = 0
    const go = () => setRun(true)
    const onAt = (e: Event) => { if ((e as CustomEvent).detail === seat.current) go() }
    const io = new IntersectionObserver(([en]) => { clearTimeout(t); if (en.isIntersecting) t = window.setTimeout(go, 1400) }, { threshold: 0.45 })
    io.observe(el); addEventListener('glint-at', onAt)
    return () => { clearTimeout(t); io.disconnect(); removeEventListener('glint-at', onAt) }
  }, [])

  useEffect(() => {
    const full = cmdOf(sel)
    if (!run) { setCmd(''); setStage(0); return }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setCmd(full); setStage(1 + SERVICES[sel].lines.length); return }
    setCmd(''); setStage(0)
    let n = 0, t = 0, dead = false
    const press = () => { // one key on Glint's keyboard dips, and he reacts
      const ks = keys.current?.children; if (!ks) return
      const k = ks[Math.floor(Math.random() * ks.length)] as HTMLElement
      k.classList.add('is-down'); window.setTimeout(() => k.classList.remove('is-down'), 110)
      window.dispatchEvent(new Event('glint-key'))
    }
    const type = () => {
      if (dead) return
      if (n < full.length) { n++; setCmd(full.slice(0, n)); press(); t = window.setTimeout(type, full[n - 1] === ' ' ? 90 : 38 + Math.random() * 46) }
      else { let k = 1; const next = () => { if (dead) return; setStage(k); if (k++ <= SERVICES[sel].lines.length) t = window.setTimeout(next, k === 2 ? 900 : 520) }; t = window.setTimeout(next, 320) }
    }
    t = window.setTimeout(type, 350)
    return () => { dead = true; clearTimeout(t) }
  }, [sel, run])

  const s = SERVICES[sel]
  const onKeys = (e: React.KeyboardEvent) => {
    const d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0
    if (!d) return
    e.preventDefault()
    const i = (sel + d + SERVICES.length) % SERVICES.length
    setSel(i); e.currentTarget.querySelectorAll<HTMLElement>('[role=tab]')[i].focus()
  }
  return (
    <section className="sv" ref={root} aria-labelledby="sv-h" data-look={look}>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="sv-h">Services I Offer</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="sv-looks" role="group" aria-label="Look (for picking)">
        {[['m', 'MacBook'], ['w', 'Workspace'], ['0', 'Figma build']].map(([k, n]) => <button key={k} type="button" aria-pressed={look === k} onClick={() => setLook(k)}>{n}</button>)}
      </div>
      {look !== '0' ? (
        <div className="mb"><canvas className="mb-gl" ref={gl} aria-hidden="true" /><div className="mb-screen">
        <div className="sw" data-glint-frame="">
          <div className="sw-bar"><span className="sv-dots" aria-hidden="true"><i /><i /><i /></span><span className="sw-title">Glint — Abhishek’s studio</span><span className="sv-dots is-ghost" aria-hidden="true" /></div>
          <div className="sw-body">
            <aside className="sw-side">
              <p className="sw-label">Services</p>
              <div className="sw-list" role="tablist" aria-label="Services" aria-orientation="vertical" onKeyDown={onKeys}>
                {SERVICES.map((x, i) => (
                  <button key={x.name} type="button" role="tab" id={`sv-tab-${i}`} aria-selected={i === sel} aria-controls="sv-panel" tabIndex={i === sel ? 0 : -1} className="sw-item" onClick={() => { setSel(i); setRun(true) }}>
                    <span className="sv-ico">{x.icon}</span><span>{x.name}</span>
                  </button>
                ))}
              </div>
              <div className="sw-me">
                <span className="sv-box sw-box"><span className="sv-seat" ref={seat} data-glint-stop="" /><span className="sv-keys" ref={keys} aria-hidden="true">{Array.from({ length: 24 }, (_, k) => <i key={k} />)}</span></span>
                <div className="sw-who"><p className="sw-ai">Abhishek’s AI Assistant</p>
                  <p className="sw-conn">Connected<span className="sv-tools" key={sel}>{s.tools.map(k => <i key={k} title={k} style={{ color: TOOL[k].color }}>{TOOL[k].el}</i>)}</span></p>
                </div>
              </div>
            </aside>
            <div className="sw-term" role="tabpanel" id="sv-panel" aria-labelledby={`sv-tab-${sel}`}>
              {/* The skills he loads open like files in an editor. */}
              <div className="sw-files" aria-hidden="true">{stage >= 1 ? s.skills.map(k => <span className="sw-file" key={`${sel}${k}`}><File />{k}</span>) : <span className="sw-file is-idle">zsh</span>}</div>
              <p className="sv-sr">{`${cmdOf(sel)}. Loading skills ${s.skills.join(', ')}. ${s.lines.join('. ')}.`}</p>
              <div className="sv-out" aria-hidden="true">
                <p className="sv-line"><span className="sv-prompt">%</span>{cmd}{stage === 0 && <i className="sv-caret" />}</p>
                {stage >= 1 && <p className="sv-line is-in" key={`l${sel}`}>loading skills {s.skills.join(', ')}</p>}
                {s.lines.slice(0, Math.max(0, stage - 1)).map(l => <p className="sv-line is-in is-step" key={`${sel}${l}`}><span className="sv-arrow">→</span>{l}</p>)}
              </div>
            </div>
            {/* The canvas: what this service produces, drawn one step at a time as the terminal reports it. */}
            <div className="sw-canvas" aria-hidden="true">
              <span className="sw-tag">Preview</span>
              <div className={`vg vg-${sel}`} data-n={Math.max(0, stage - 1)} key={sel}>{ART[sel]}</div>
            </div>
          </div>
        </div>
        </div></div>
      ) : (
      <div className="sv-main">
        <div className="sv-tabs" role="tablist" aria-label="Services" style={{ '--i': sel } as React.CSSProperties} onKeyDown={onKeys}>
          <i className="sv-pill" aria-hidden="true" />
          {SERVICES.map((x, i) => (
            <button key={x.name} type="button" role="tab" id={`sv-tab-${i}`} aria-selected={i === sel} aria-controls="sv-panel" tabIndex={i === sel ? 0 : -1} className="sv-tab" onClick={() => { setSel(i); setRun(true) }}>
              <span className="sv-ico">{x.icon}</span><span className="sv-name">{x.name}</span>
            </button>
          ))}
        </div>
        <div className="sv-stage" role="tabpanel" id="sv-panel" aria-labelledby={`sv-tab-${sel}`}>
          <div className="sv-term">
            <div className="sv-bar"><span className="sv-dots" aria-hidden="true"><i /><i /><i /></span><span className="sv-title"><i className="sv-live" />agent<i className="sv-sep" />~/Glint — zsh</span><span className="sv-dots is-ghost" aria-hidden="true" /></div>
            {/* Screen readers get the whole script at once; the typed copy is visual. */}
            <p className="sv-sr">{`${cmdOf(sel)}. Loading skills ${s.skills.join(', ')}. ${s.lines.join('. ')}.`}</p>
            <div className="sv-out" aria-hidden="true">
              <p className="sv-line"><span className="sv-prompt">%</span>{cmd}{stage === 0 && <i className="sv-caret" />}</p>
              {stage >= 1 && <p className="sv-line is-in" key={`l${sel}`}>loading skills {s.skills.join(', ')}</p>}
              {s.lines.slice(0, Math.max(0, stage - 1)).map(l => <p className="sv-line is-in is-step" key={`${sel}${l}`}><span className="sv-arrow">→</span>{l}</p>)}
            </div>
          </div>
          <div className="sv-card">
            <span className="sv-box"><span className="sv-seat" ref={seat} data-glint-stop="" /><span className="sv-keys" ref={keys} aria-hidden="true">{Array.from({ length: 24 }, (_, k) => <i key={k} />)}</span></span>
            <div className="sv-info">
              <div className="sv-who">
                <p className="sv-ai">Abhishek’s AI Assistant</p>
                <div className="sv-skills" key={stage >= 1 ? `s${sel}` : 'idle'} data-on={stage >= 1}>
                  {s.skills.map(k => <span className="sv-skill" key={k}><File />{k}</span>)}
                </div>
              </div>
              <div className="sv-conn"><span>Connected</span>
                <span className="sv-tools" key={sel}>{s.tools.map(k => <i key={k} title={k} style={{ color: TOOL[k].color }}>{TOOL[k].el}</i>)}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      )}
    </section>
  )
}
