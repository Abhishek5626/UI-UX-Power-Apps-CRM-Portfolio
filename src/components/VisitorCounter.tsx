import { useEffect, useState } from 'react'
import './visitor-counter.css'

type Visits = { total: number; number: number | null; countries: Record<string, number> }
const flag = (cc: string) => (cc === 'XX' ? '🌐' : String.fromCodePoint(...[...cc].map((c) => 0x1f1a5 + c.charCodeAt(0))))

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
        <span aria-hidden="true">👁</span> {visits.total.toLocaleString()}
      </button>
      <div className="visitor-panel glass-control" role="status">
        <strong>{visits.total.toLocaleString()} visitors</strong>
        {visits.number ? <span>You’re visitor #{visits.number.toLocaleString()}</span> : null}
        <span className="visitor-flags">{top.map(([cc, n]) => <span key={cc}>{flag(cc)} {n}</span>)}</span>
      </div>
    </div>
  )
}
