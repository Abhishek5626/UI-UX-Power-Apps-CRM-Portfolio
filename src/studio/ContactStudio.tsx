import { useEffect, useState } from 'react'
import { Sparkle, Particles } from './HeroStudio.tsx'
import './contact-studio.css'

// Layout after the user's reference (three picture cards under a centred heading), in this page's type and colours, then one Contact now button.
const CAL = 'https://cal.com/abhishek-kashid-nqthrz/15min' // same booking link as AboutStudio; no email address on the page
const ME = '/landing/about-me-portrait.webp'
const I = ({ d, c }: { d: string; c: string }) => <span className="ct-app"><svg viewBox="0 0 24 24" fill="none" stroke={c} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d} /></svg></span>

const K = ({ d, end }: { d: string; end?: boolean }) => <i className={end ? 'is-end' : undefined}><svg viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d={d} /></svg></i>

function Timer() { // the call clock really counts, from 02:15
  const [s, set] = useState(135)
  useEffect(() => { if (matchMedia('(prefers-reduced-motion: reduce)').matches) return; const id = setInterval(() => set(v => v + 1), 1000); return () => clearInterval(id) }, [])
  return <small>{String(Math.floor(s / 60) % 60).padStart(2, '0')}:{String(s % 60).padStart(2, '0')}</small>
}

export function ContactStudio() {
  return <section className="sv ct" id="contact" aria-label="Contact">
    <div className="sv-head">
      <p className="hs-chip"><span className="hs-chip-lead"><span className="hs-chip-dot"><Sparkle /></span></span><span className="hs-chip-text">Contact</span></p>
      <h2 className="sv-h2">Text, call or meet with me</h2>
      <p className="sv-body">Reach me the way you reach the rest of your team.</p>
    </div>
    <ul className="ct-grid">
      <li>
        <div className="ct-pic is-apps" aria-hidden="true"><div className="ct-apps">
          <I c="#7c5cff" d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z" />
          <I c="#2f7df6" d="M3 6h18v12H3zM3 7l9 6 9-6" />
          <I c="#e8590c" d="M3 7h12v10H3zM15 10.5l6-3.5v10l-6-3.5" />
          <I c="#1faa59" d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z" />
        </div></div>
        <h3>Message me wherever you work</h3>
        <p>Chat, email or your team&apos;s own workspace. I reply within a working day.</p>
      </li>
      <li>
        <div className="ct-pic is-call" aria-hidden="true">
          <img src={ME} alt="" /><Timer /><b>Abhishek</b>
          <div className="ct-keys"><K d="M4 9v6h4l5 4V5L8 9zM17 9a4 4 0 0 1 0 6" /><K d="M7 6h.01M12 6h.01M17 6h.01M7 12h.01M12 12h.01M17 12h.01M7 18h.01M12 18h.01M17 18h.01" /><K end d="M3 14c5-5 13-5 18 0l-2 2-3-1v-2.5a9 9 0 0 0-8 0V15l-3 1z" /></div>
        </div>
        <h3>I make and take calls</h3>
        <p>A short call is often the fastest way to sort out a brief.</p>
      </li>
      <li>
        <div className="ct-pic is-meet" aria-hidden="true"><div className="ct-win">
          <small>Intro call · Your project</small>
          <div className="ct-tiles"><span><u>Y</u><em>You</em></span><span><img src={ME} alt="" /><em>Abhishek</em></span></div>
          <div className="ct-note"><b>Notes sent</b>Scope by Friday, kickoff next week, weekly check-in on Tuesdays.</div>
        </div></div>
        <h3>I join your meetings</h3>
        <p>Invite me to a Zoom or Meet. I take the notes and send the follow-up.</p>
      </li>
    </ul>
    <a className="hs-wiza ct-cta" href={CAL} target="_blank" rel="noreferrer">
      <i className="hs-wiza-ring" /><i className="hs-wiza-cover" /><i className="hs-wiza-glow" />
      <span className="hs-wiza-fx"><Particles /></span>
      <span className="hs-wiza-label">Contact now</span>
    </a>
  </section>
}
