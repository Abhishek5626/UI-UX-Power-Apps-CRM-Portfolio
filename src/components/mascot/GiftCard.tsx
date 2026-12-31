import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import type { CSSProperties, FormEvent, PointerEvent } from 'react'
import { MetalButton } from './MetalButton.tsx'
import { LINKEDIN } from './mascotLines.ts'
import './gift-card.css'

const ART = `${import.meta.env.BASE_URL}mascot/`
/** The stub's blank line on the render, as % of the card box (top-left, top-right, bottom-right, bottom-left): post.py's site.json. */
const SLOT = [[27.52, 84.23], [84.25, 81.47], [85.36, 87.21], [28.7, 89.79]]

/** matrix3d that lays a w×h box onto a quad (a projective map, so text sits in the render's perspective). */
function quadMatrix(w: number, h: number, q: number[][]) {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q
  const dx1 = x1 - x2, dx2 = x3 - x2, dx3 = x0 - x1 + x2 - x3
  const dy1 = y1 - y2, dy2 = y3 - y2, dy3 = y0 - y1 + y2 - y3
  const den = dx1 * dy2 - dx2 * dy1
  const g = (dx3 * dy2 - dx2 * dy3) / den
  const k = (dx1 * dy3 - dx3 * dy1) / den
  const a = x1 - x0 + g * x1, b = x3 - x0 + k * x3, d = y1 - y0 + g * y1, e = y3 - y0 + k * y3
  return `matrix3d(${[a / w, d / w, 0, g / w, b / h, e / h, 0, k / h, 0, 0, 1, 0, x0, y0, 0, 1].map((n) => +n.toFixed(6)).join(',')})`
}

const visitorNo = () => {
  try {
    const n = Number(localStorage.getItem('visitor-number'))
    return n > 0 ? String(n).padStart(4, '0') : null
  } catch {
    return null
  }
}

const GOLDS = ['#fff1b8', '#f6d27a', '#e8b04a', '#d89432', '#b9741f', '#ffe7a3']
/**
 * Gold confetti as in the medal pin's video (21 Dec): tiny flakes rain from the top edge across the whole width,
 * fluttering (transform + opacity only), then it unmounts itself. Rendered once per opening.
 */
function Confetti({ seed }: { seed: number }) {
  const [over, setOver] = useState(false)
  useEffect(() => {
    const t = window.setTimeout(() => setOver(true), 4800) // the last flake lands by ~4.4 s
    return () => window.clearTimeout(t)
  }, [])
  const bits = useMemo(() => {
    let s = seed * 9301 + 49297
    const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280)
    return Array.from({ length: 84 }, () => {
      const c = GOLDS[Math.floor(rnd() * GOLDS.length)]
      const w = 3 + rnd() * 4
      return {
        '--l': `${rnd() * 100}%`,
        '--d': `${Math.round(rnd() * rnd() * 1300)}ms`, // most early, a thinning tail
        '--t': `${Math.round(2300 + rnd() * 1100)}ms`,
        '--dx': `${Math.round((rnd() * 2 - 1) * 60)}px`,
        '--sw': `${Math.round(6 + rnd() * 16)}px`,
        '--ft': `${Math.round(380 + rnd() * 520)}ms`,
        '--r0': `${Math.round(rnd() * 360)}deg`,
        '--w': `${w.toFixed(1)}px`,
        '--h': `${(w * (1.3 + rnd() * 0.9)).toFixed(1)}px`,
        '--g': rnd() < 0.18 ? `linear-gradient(135deg, #fffbe8, ${c})` : c,
      } as CSSProperties
    })
  }, [seed])
  if (over) return null
  return (
    <span className="gift-confetti" aria-hidden="true">
      {bits.map((style, i) => (
        <i key={i} style={style}>
          <b />
        </i>
      ))}
    </span>
  )
}

type Claim = 'off' | 'form' | 'sending' | 'done' | 'failed'

/**
 * The gift (user, 20-21 Dec, after the Adidas, Boccherini, High-Ticket and medal pins): a polished gold slab ticket
 * (Blender renders, see blender/ticket) spins in, glows, lands under a shower of gold confetti and tilts under the
 * pointer; tap turns it over. "Claim your ticket" opens one full-screen field: their email, so he can reply.
 * Kept mounted once opened (its button is WebGL); `open` only shows it.
 */
export function GiftCard({ open, onClose }: { open: boolean; onClose: () => void }) {
  const cardRef = useRef<HTMLButtonElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const [flipped, setFlipped] = useState(false)
  const [claim, setClaim] = useState<Claim>('off')
  const [burst, setBurst] = useState(0)
  const [no] = useState(visitorNo)
  const stampRef = useRef<HTMLSpanElement>(null)
  // The ticket itself: the thick 3D gold slab (ticketGL), drawn in the card's box (user, 22 Dec: not a flat sheet).
  const glRef = useRef<HTMLSpanElement>(null)
  const ticket = useRef<import('./ticketGL.ts').Ticket | null>(null)
  const [glOn, setGlOn] = useState(false)
  const building = useRef<Promise<void> | null>(null)
  const alive = useRef(true)
  useEffect(() => () => void (alive.current = false), [])
  useEffect(() => {
    if (!glRef.current) return
    if (ticket.current) return open ? ticket.current.move(glRef.current) : undefined
    // Built ahead, while he talks (the card is mounted with the chat): building it on open (light map, shaders,
    // texture upload) stalled the fly-in to ~8 fps on a phone-speed CPU (audit, 22 Dec). One build only: opening
    // mid-build used to throw it away and start again, so the fly-in paid for it after all (23 Dec).
    const build = () =>
      void (building.current ??= import('./ticketGL.ts')
        .then((m) => m.mountTicket(glRef.current!, { number: no, reduced: matchMedia('(prefers-reduced-motion: reduce)').matches }))
        .then((t) => {
          if (!alive.current) return t.dispose()
          ticket.current = t
          if (glRef.current) t.move(glRef.current) // the box it was built in may have been remounted meanwhile
          setGlOn(true)
        })
        .catch(() => {})) // the stills stay
    let wait = 0
    if (open) build()
    else wait = window.setTimeout(() => (window.requestIdleCallback ?? setTimeout)(build), 1800) // after the chat's own entrance
    return () => window.clearTimeout(wait)
  }, [open, no])
  useEffect(() => ticket.current?.show(open), [open, glOn])
  useEffect(() => ticket.current?.flip(flipped), [flipped, glOn])
  useEffect(() => () => ticket.current?.dispose(), [])
  useLayoutEffect(() => {
    const card = cardRef.current
    const stamp = stampRef.current
    if (!card || !stamp || !open) return
    const lay = () => {
      const w = card.offsetWidth
      const h = card.offsetHeight
      stamp.style.transform = quadMatrix(stamp.offsetWidth, stamp.offsetHeight, SLOT.map(([x, y]) => [(x / 100) * w, (y / 100) * h]))
    }
    lay()
    const ro = new ResizeObserver(lay)
    ro.observe(card)
    return () => ro.disconnect()
  }, [open])

  useEffect(() => {
    if (!open) return
    setFlipped(false)
    setClaim('off')
    const t = window.setTimeout(() => setBurst((b) => b + 1), 1100) // confetti as the ticket lands
    return () => {
      window.clearTimeout(t)
      setBurst(0) // reset on close: reset on open left the last shower up for one frame on a reopen (21 Dec)
    }
  }, [open])
  useEffect(() => {
    if (claim === 'form') window.setTimeout(() => inputRef.current?.focus(), 350)
  }, [claim])

  const tilt = (event: PointerEvent) => {
    const card = cardRef.current
    if (!card) return
    const r = card.getBoundingClientRect()
    const x = Math.max(-1, Math.min(1, ((event.clientX - r.left) / r.width) * 2 - 1))
    const y = Math.max(-1, Math.min(1, ((event.clientY - r.top) / r.height) * 2 - 1))
    card.style.setProperty('--ry', `${x * 14}deg`)
    card.style.setProperty('--rx', `${-y * 10}deg`)
    card.style.setProperty('--sx', `${x * 22}%`) // the light slides across the polish as it turns
    ticket.current?.tilt(x, y)
  }
  const rest = () => {
    for (const v of ['--ry', '--rx', '--sx']) cardRef.current?.style.removeProperty(v)
    ticket.current?.tilt(null, null)
  }

  const send = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const email = inputRef.current?.value.trim() ?? ''
    if (!inputRef.current?.checkValidity()) return inputRef.current?.reportValidity()
    setClaim('sending')
    try {
      const res = await fetch('/api/lead', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email }) })
      if (!res.ok) throw new Error(String(res.status))
      setClaim('done') // no second confetti: it plays once per opening (21 Dec)
    } catch {
      setClaim('failed')
    }
  }

  // Him, small, above the title of the email screen (user, 20 Dec): a second small live head while it is open.
  const glintRef = useRef<HTMLSpanElement>(null)
  const claimOpen = claim !== 'off'
  const claimDone = claim === 'done'
  useEffect(() => {
    if (!claimOpen) return
    let head: { dispose(): void } | null = null
    let gone = false
    void Promise.all([import('./buddyHead.ts'), import('./chrome.ts')]).then(([{ mountHead }, { SKIN }]) => {
      if (gone || !glintRef.current) return
      head = mountHead(glintRef.current, () => null, matchMedia('(prefers-reduced-motion: reduce)').matches, SKIN)
    })
    return () => {
      gone = true
      head?.dispose()
    }
  }, [claimOpen, claimDone])

  return (
    <div className="gift" role="dialog" aria-modal="true" aria-label="A golden ticket for you" hidden={!open}>
      <div className="gift-sky" aria-hidden="true" />
      {/* Once, as the ticket lands (it also burst on open, so it played twice: 20 Dec). Outside the stage: its
          perspective made "fixed" mean the stage, so the flakes started mid-screen (user, 23 Dec). */}
      {open && burst > 0 ? <Confetti seed={burst} /> : null}
      <div className="gift-stage" onPointerMove={tilt} onPointerLeave={rest}>
        <div className="gift-fly" key={String(open)}>
          <img className={glOn ? 'gift-glow is-off' : 'gift-glow'} src={`${ART}ticket-glow.webp`} alt="" aria-hidden="true" decoding="async" />
          <button
            ref={cardRef}
            type="button"
            className={['gift-card', flipped ? 'is-flipped' : '', glOn ? 'is-gl' : ''].filter(Boolean).join(' ')}
            aria-label={flipped ? 'Turn the ticket back' : 'Turn the ticket over'}
            onClick={() => setFlipped((f) => !f)}
          >
            <span className="gift-gl-host" ref={glRef} aria-hidden="true" />
            <span className="gift-inner">
              <span className="gift-face gift-front">
                <img src={`${ART}ticket-front.webp`} alt="" draggable={false} />
                <span className="gift-stamp" ref={stampRef} aria-hidden="true">{no ? `No. ${no}` : 'With thanks'}</span>
                <span className="gift-sheen" style={{ '--shape': `url(${ART}ticket-front.webp)` } as CSSProperties}>
                  <span className="gift-shine" />
                </span>
                <span className="gift-sr">
                  Admit one. Golden Ticket. For you, for making it this far. {no ? `No. ${no}. ` : ''}Good for one personal reply.
                </span>
              </span>
              <span className="gift-face gift-back">
                <img src={`${ART}ticket-back.webp`} alt="" draggable={false} />
                <span className="gift-sr">
                  Thank you for checking out my work. I design and build websites, dashboards and SaaS apps, from the first
                  Figma frame to shipped code. If you liked what you saw, let&rsquo;s connect. Abhishek
                </span>
              </span>
            </span>
          </button>
        </div>
      </div>
      <div className="gift-actions">
        <MetalButton className="gift-cta" paused={!open} onClick={() => setClaim('form')}>
          Claim your ticket
        </MetalButton>
        {/* The chat's "Your gift" pill, beside Claim (user, 21 Dec). */}
        <button type="button" className="gift-keep" onClick={onClose}>
          Keep exploring
        </button>
      </div>

      {claim !== 'off' ? (
        <div className="gift-claim">
          {claim === 'done' ? (
            <div className="gift-claim-done" role="status">
              <span className="gift-claim-glint" ref={glintRef} aria-hidden="true" />
              <p className="gift-claim-big">Ticket claimed.</p>
              <p className="gift-claim-small">Thank you. I&rsquo;ll get in touch with you soon.</p>
              <button type="button" className="gift-later" onClick={onClose}>
                Back to the portfolio
              </button>
            </div>
          ) : (
            <form className="gift-claim-form" onSubmit={send} noValidate>
              <span className="gift-claim-glint" ref={glintRef} aria-hidden="true" />
              <label className="gift-claim-big" htmlFor="gift-email">
                Enter your email address
              </label>
              <p className="gift-claim-small">I&rsquo;ll get in touch with you. Only for that, nothing else.</p>
              <span className="gift-field">
                <input ref={inputRef} id="gift-email" type="email" name="email" autoComplete="email" inputMode="email" required placeholder="you@company.com" disabled={claim === 'sending'} />
                {/* The same chrome ring as his other buttons (user, 20 Dec). */}
                <MetalButton type="submit" className="gift-send" disabled={claim === 'sending'} paused={!open}>
                  Send
                  <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" /></svg>
                </MetalButton>
              </span>
              {claim === 'failed' ? (
                <p className="gift-claim-error" role="alert">
                  That didn&rsquo;t go through. Try again, or <a href={LINKEDIN} target="_blank" rel="noopener noreferrer">message me on LinkedIn</a>.
                </p>
              ) : null}
              <button type="button" className="gift-claim-back" onClick={() => setClaim('off')}>
                Back to the ticket
              </button>
            </form>
          )}
        </div>
      ) : null}
    </div>
  )
}
