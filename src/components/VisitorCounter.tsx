import { useEffect, useId, useState } from 'react'
import './visitor-counter.css'

type Visits = { total: number; number: number | null; countries: Record<string, number> }
const flag = (cc: string) => (cc === 'XX' ? '🌐' : String.fromCodePoint(...[...cc].map((c) => 0x1f1a5 + c.charCodeAt(0))))

/** Blinking eye (aicssanimations.com "Eye Icon Blink", user's pick 20 Dec): the lid squashes, then the pupil
 *  glances left and right. Loops on its own; black in light mode, white in dark (visitor-counter.css). */
function BlinkEye() {
  const id = useId()
  const eye = 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z'
  return (
    <svg className="visitor-eye" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <defs>
        {/* Frosted (user, 20 Dec): a see-through body, clearer at the top, in the theme's ink. */}
        <linearGradient id={`${id}body`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="currentColor" stopOpacity="0.38" />
          <stop offset="1" stopColor="currentColor" stopOpacity="0.78" />
        </linearGradient>
        <linearGradient id={`${id}sheen`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff" stopOpacity="0.75" />
          <stop offset="1" stopColor="#fff" stopOpacity="0" />
        </linearGradient>
        <radialGradient id={`${id}iris`} cx="0.4" cy="0.35" r="0.75">
          <stop offset="0" stopColor="var(--visitor-eye-ring)" stopOpacity="0.95" />
          <stop offset="1" stopColor="var(--visitor-eye-ring)" stopOpacity="0.6" />
        </radialGradient>
        <clipPath id={`${id}clip`}><path d={eye} /></clipPath>
      </defs>
      <g className="visitor-eye-lid">
        <path d={eye} fill={`url(#${id}body)`} />
        {/* Frost: a soft light across the upper lid, kept inside the eye. */}
        <ellipse cx="12" cy="6.4" rx="9" ry="4.6" fill={`url(#${id}sheen)`} clipPath={`url(#${id}clip)`} />
        <g className="visitor-eye-pupil">
          <circle cx="12" cy="12" r="3.6" fill={`url(#${id}iris)`} />
          <circle cx="12" cy="12" r="1.9" fill="var(--visitor-eye-pupil)" />
          <circle cx="11.2" cy="11.2" r="0.6" fill="#fff" fillOpacity="0.9" />
        </g>
        {/* Rim: a thin bright edge, like the light catching a glass lip. */}
        <path d={eye} fill="none" stroke="#fff" strokeOpacity="0.55" strokeWidth="0.8" />
        <path d={eye} fill="none" stroke="currentColor" strokeOpacity="0.55" strokeWidth="0.6" />
      </g>
    </svg>
  )
}

/** Glass counter: top-left on desktop, a badge that opens on tap on phones. Hidden if the store is not set up. */
export function VisitorCounter() {
  const [visits, setVisits] = useState<Visits | null>(null)
  const [open, setOpen] = useState(false)
  useEffect(() => {
    let mine: number | null = null
    try { mine = Number(localStorage.getItem('visitor-number')) || null } catch {}
    fetch('/api/visit', { method: mine ? 'GET' : 'POST' })
      .then((r) => (r.ok ? r.json() : null))
      .then((v: Visits | null) => {
        if (!v) return
        if (v.number) try { localStorage.setItem('visitor-number', String(v.number)) } catch {}
        setVisits({ ...v, number: v.number ?? mine })
      })
      .catch(() => {})
  }, [])
  if (!visits) return null
  const top = Object.entries(visits.countries).sort((a, b) => b[1] - a[1]).slice(0, 4)
  return (
    <div className={open ? 'visitor-counter is-open' : 'visitor-counter'}>
      <button type="button" className="visitor-badge glass-control" aria-label={`${visits.total.toLocaleString()} visitors`} aria-expanded={open} onClick={() => setOpen(!open)}>
        <BlinkEye /> {visits.total.toLocaleString()}
      </button>
      <div className="visitor-panel glass-control" role="status">
        <strong>{visits.total.toLocaleString()} visitors</strong>
        {visits.number ? <span>You’re visitor #{visits.number.toLocaleString()}</span> : null}
        <span className="visitor-flags">{top.map(([cc, n]) => <span key={cc}><span aria-hidden="true">{flag(cc)}</span>{n}</span>)}</span>
      </div>
    </div>
  )
}
