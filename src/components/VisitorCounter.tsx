import { useEffect, useId, useState } from 'react'
import './visitor-counter.css'

type Visits = { total: number; number: number | null; countries: Record<string, number> }
const flag = (cc: string) => (cc === 'XX' ? '🌐' : String.fromCodePoint(...[...cc].map((c) => 0x1f1a5 + c.charCodeAt(0))))

/** Monochrome glass eye (user, 20 Dec): drawn in the text colour, a see-through body, a shaded iris and a white catch-light. */
function GlassEye() {
  const id = useId()
  return (
    <svg className="visitor-eye" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
      <defs>
        <linearGradient id={`${id}b`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="currentColor" stopOpacity="0.08" />
          <stop offset="1" stopColor="currentColor" stopOpacity="0.28" />
        </linearGradient>
        <radialGradient id={`${id}i`} cx="0.38" cy="0.34" r="0.8">
          <stop offset="0" stopColor="currentColor" stopOpacity="0.35" />
          <stop offset="1" stopColor="currentColor" stopOpacity="0.95" />
        </radialGradient>
      </defs>
      <path d="M12 5.2c-5.2 0-8.9 4-10.1 5.9a1.6 1.6 0 0 0 0 1.8C3.1 14.8 6.8 18.8 12 18.8s8.9-4 10.1-5.9a1.6 1.6 0 0 0 0-1.8C20.9 9.2 17.2 5.2 12 5.2Z" fill={`url(#${id}b)`} stroke="currentColor" strokeOpacity="0.75" strokeWidth="1.3" />
      <path d="M4.6 9.6C6.4 7.9 8.9 6.5 12 6.5s5.6 1.4 7.4 3.1" fill="none" stroke="#fff" strokeOpacity="0.7" strokeWidth="1" strokeLinecap="round" />
      <circle cx="12" cy="12" r="4.1" fill={`url(#${id}i)`} />
      <circle cx="12" cy="12" r="1.7" fill="currentColor" />
      <ellipse cx="10.5" cy="10.4" rx="1.3" ry="1" fill="#fff" fillOpacity="0.9" />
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
        <GlassEye /> {visits.total.toLocaleString()}
      </button>
      <div className="visitor-panel glass-control" role="status">
        <strong>{visits.total.toLocaleString()} visitors</strong>
        {visits.number ? <span>You’re visitor #{visits.number.toLocaleString()}</span> : null}
        <span className="visitor-flags">{top.map(([cc, n]) => <span key={cc}><span aria-hidden="true">{flag(cc)}</span>{n}</span>)}</span>
      </div>
    </div>
  )
}
