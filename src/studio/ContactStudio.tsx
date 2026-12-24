import { ChipIcon } from './ChipIcon.tsx'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Particles } from './HeroStudio.tsx'
import './contact-studio.css'

// Layout after the user's reference (three picture cards under a centred heading), in this page's type and colours, then one Contact now button.
// The pictures are small toys: app tiles answer with their own motion and a tooltip, the call can be muted and hung up, the meeting takes its notes when it comes into view.
const CAL = 'https://cal.com/abhishek-kashid-nqthrz/15min' // same booking link as AboutStudio; no email address on the page
const ME = '/landing/about-me-portrait.webp'
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches

const APPS: [string, string, string, ReactNode][] = [
  ['chat', 'Chat', '#8f6bff,#5b3fd6', <><path d="M12 3.5c5 0 9 3.4 9 7.7s-4 7.7-9 7.7c-1.1 0-2.2-.2-3.2-.5L4 20l1.2-3.7C3.8 14.9 3 13.1 3 11.2c0-4.3 4-7.7 9-7.7z" /><g fill="#fff"><circle cx="8.3" cy="11.2" r="1.15" /><circle cx="12" cy="11.2" r="1.15" /><circle cx="15.7" cy="11.2" r="1.15" /></g></>],
  ['mail', 'Email', '#5aa9ff,#1f6fe6', <><rect x="2.5" y="5" width="19" height="14" rx="3.5" /><path d="M5.5 8.8l6.5 4.7 6.5-4.7" fill="none" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></>],
  ['video', 'Video call', '#ffa24a,#f0611a', <><rect x="2.5" y="6" width="13" height="12" rx="3.5" /><path d="M17 10.3l3.3-2.2c.5-.3 1.2 0 1.2.7v6.4c0 .7-.7 1-1.2.7L17 13.7z" /><circle className="ct-rec" cx="6.3" cy="9.7" r="1.3" fill="#fff" /></>],
  ['phone', 'Phone', '#4ad68a,#17a35a', <path d="M7.1 3.2h2.3c.5 0 .9.3 1 .8l.8 3.3c.1.4 0 .8-.4 1.1L9.2 9.7c1.1 2.2 2.9 4 5.1 5.1l1.3-1.6c.3-.3.7-.5 1.1-.4l3.3.8c.5.1.8.5.8 1v2.3c0 1.2-1 2.1-2.2 2-7.4-.5-13.2-6.3-13.7-13.7-.1-1.2.9-2 2.2-2z" />],
]

const fmt = (s: number) => `${String(Math.floor(s / 60) % 60).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`
const Key = ({ d, cls, on, label }: { d: ReactNode; cls?: string; on: () => void; label: string }) =>
  <button type="button" tabIndex={-1} className={cls} title={label} onClick={on}><svg viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">{d}</svg></button>

function Call() { // a call you can mute and hang up; calling back starts the clock again
  const [s, setS] = useState(135), [live, setLive] = useState(true), [mute, setMute] = useState(false), [pad, setPad] = useState('')
  useEffect(() => { if (!live || still()) return; const id = setInterval(() => setS(v => v + 1), 1000); return () => clearInterval(id) }, [live])
  return <div className={`ct-pic is-call${live ? '' : ' is-over'}${mute ? ' is-mute' : ''}`} aria-hidden="true">
    <span className="ct-ava"><img src={ME} alt="" /></span>
    <small><span className="ct-eq"><i /><i /><i /></span>{live ? (pad || fmt(s)) : 'Call ended'}</small><b>Abhishek</b>
    <div className="ct-keys">
      <Key label="Mute" cls="is-mutekey" on={() => live && setMute(m => !m)} d={<><path d="M4 9v6h4l5 4V5L8 9z" /><path className="ct-wave" d="M17 9a4 4 0 0 1 0 6" /><path className="ct-slash" d="M16 9l5 6M21 9l-5 6" /></>} />
      <Key label="Keypad" on={() => live && setPad(p => (p + '123456789'[p.length % 9]).slice(-6))} d={<path d="M7 6h.01M12 6h.01M17 6h.01M7 12h.01M12 12h.01M17 12h.01M7 18h.01M12 18h.01M17 18h.01" />} />
      <Key label={live ? 'Hang up' : 'Call back'} cls="is-end" on={() => { setLive(l => !l); setS(0); setMute(false); setPad('') }} d={<path d="M3 14c5-5 13-5 18 0l-2 2-3-1v-2.5a9 9 0 0 0-8 0V15l-3 1z" />} />
    </div>
  </div>
}

function Meet() { // the notes write themselves once when the card comes into view, and again on a click
  const ref = useRef<HTMLDivElement>(null), [run, setRun] = useState(0)
  useEffect(() => { const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setRun(1); io.disconnect() } }, { threshold: .6 }); io.observe(ref.current!); return () => io.disconnect() }, [])
  return <div className={`ct-pic is-meet${run ? ' is-run' : ''}`} ref={ref} aria-hidden="true" onClick={() => setRun(r => r + 1)}><div className="ct-win" key={run}>
    <small>Intro call · Your project<span className="ct-live">REC</span></small>
    <div className="ct-tiles"><span><u>Y</u><em>You</em></span><span className="is-talk"><img src={ME} alt="" /><em>Abhishek</em></span></div>
    <div className="ct-note"><b><svg viewBox="0 0 12 12" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M2.5 6.5l2.5 2.5 4.5-5.5" /></svg><span className="ct-n1">Taking notes</span><span className="ct-n2">Notes sent</span></b><span className="ct-lines"><span>Scope by Friday, kickoff next week,</span><span>weekly check-in on Tuesdays.</span></span></div>
  </div></div>
}

export function ContactStudio() {
  return <section className="sv ct" id="contact" aria-label="Contact">
    <div className="sv-head">
      <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><ChipIcon k="contact" /></span></span><span className="hs-chip-text">Contact</span></p>
      <h2 className="sv-h2">Text, call or meet with me</h2>
      <p className="sv-body">Reach me the way you reach the rest of your team.</p>
    </div>
    <ul className="ct-grid">
      <li>
        <div className="ct-pic is-apps" aria-hidden="true"><div className="ct-apps">
          {APPS.map(([id, tip, grad, art]) => <span className={`ct-app is-${id}`} key={id} data-tip={tip}><svg viewBox="0 0 24 24">
            <defs><linearGradient id={`ct-${id}`} x1="0" y1="0" x2="0" y2="1"><stop stopColor={grad.split(',')[0]} /><stop offset="1" stopColor={grad.split(',')[1]} /></linearGradient></defs>
            <g fill={`url(#ct-${id})`}>{art}</g></svg><i>1</i></span>)}
        </div></div>
        <h3>Message me wherever you work</h3>
        <p>Chat, email or your team&apos;s own workspace. I reply within a working day.</p>
      </li>
      <li><Call /><h3>I make and take calls</h3><p>A short call is often the fastest way to sort out a brief.</p></li>
      <li><Meet /><h3>I join your meetings</h3><p>Invite me to a Zoom or Meet. I take the notes and send the follow-up.</p></li>
    </ul>
    <a className="hs-wiza ct-cta" href={CAL} target="_blank" rel="noreferrer">
      <i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" />
      <span className="hs-wiza-fx"><Particles /></span>
      <span className="hs-wiza-label">Contact now<svg className="ct-arrow" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4" /></svg></span>
    </a>
  </section>
}
