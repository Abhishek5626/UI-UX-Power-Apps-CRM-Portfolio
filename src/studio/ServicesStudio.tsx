/* "Services I Offer": built 1:1 from the Figma export (Service I Offer.json, frame 1306 × 812).
   Five service tabs; under them a terminal where Glint types the selected service, and his card (skills + connected tools) beside it.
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
const cmdOf = (i: number) => `glint run "${SERVICES[i].name.toLowerCase()}"` // a Mac shell, so no .exe

export function ServicesStudio() {
  const [sel, setSel] = useState(0)
  const [look, setLook] = useState('a') // for picking: 0 = the flat Figma build, a/b/c = depth looks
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

  // Look A: the stage leans back a little until it reaches the middle of the screen (tied to scroll, never to the pointer).
  useEffect(() => {
    const el = root.current!, st = el.querySelector<HTMLElement>('.sv-stage')!
    if (look !== 'a' || matchMedia('(prefers-reduced-motion: reduce)').matches) { st.style.removeProperty('--t'); return }
    const on = () => { const r = st.getBoundingClientRect(); st.style.setProperty('--t', String(Math.max(-1, Math.min(1, (r.top + r.height / 2 - innerHeight / 2) / (innerHeight * 0.6))))) }
    on(); addEventListener('scroll', on, { passive: true }); addEventListener('resize', on)
    return () => { removeEventListener('scroll', on); removeEventListener('resize', on) }
  }, [look])

  const s = SERVICES[sel]
  const onKeys = (e: React.KeyboardEvent) => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0
    if (!d) return
    e.preventDefault()
    const i = (sel + d + SERVICES.length) % SERVICES.length
    setSel(i); (e.currentTarget.children[i + 1] as HTMLElement).focus()
  }
  return (
    <section className="sv" ref={root} aria-labelledby="sv-h" data-look={look}>
      <div className="sv-head">
        <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">One Man Design Agency</span></p>
        <h2 className="sv-h2" id="sv-h">Services I Offer</h2>
        <p className="sv-body">This will be the body text right now it’s gibberish <br />but later it will be good</p>
      </div>
      <div className="sv-looks" role="group" aria-label="Look (for picking)">
        {[['0', 'Now'], ['a', 'A · Slabs'], ['b', 'B · Glass'], ['c', 'C · Keycaps']].map(([k, n]) => <button key={k} type="button" aria-pressed={look === k} onClick={() => setLook(k)}>{n}</button>)}
      </div>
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
    </section>
  )
}
