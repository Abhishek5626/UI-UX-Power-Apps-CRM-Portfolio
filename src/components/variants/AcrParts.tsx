import { useState } from 'react'
import { Ico } from './parts.tsx'

/** Agent Control Room components, built live (not cropped screenshots), in the prototype's look. Styles: .acr-* in pages/case-v10.css. */

export function AcrNav() {
  const [on, setOn] = useState('Alerts')
  return (
    <div className="acr-seg" role="tablist">
      {[{ n: 'Review', i: 'inbox', c: 3 }, { n: 'Alerts', i: 'bell', c: 2 }].map((x) => (
        <button key={x.n} role="tab" aria-selected={on === x.n} className={on === x.n ? 'on' : ''} onClick={() => setOn(x.n)}>
          <Ico n={x.i} s />
          {x.n}
          <span className="acr-ct">{x.c}</span>
        </button>
      ))}
    </div>
  )
}

export function AcrSearch() {
  return (
    <label className="acr-search">
      <Ico n="search" s />
      <input placeholder="Search runs, agents" aria-label="Search runs, agents" />
      <kbd>⌘K</kbd>
    </label>
  )
}

export function AcrFilters() {
  const [on, setOn] = useState('All')
  return (
    <div className="acr-seg sm" role="tablist">
      {[{ n: 'All', c: 14 }, { n: 'Firing', c: 2, dot: true }, { n: 'Resolved', c: 12 }].map((x) => (
        <button key={x.n} role="tab" aria-selected={on === x.n} className={on === x.n ? 'on' : ''} onClick={() => setOn(x.n)}>
          {x.dot && <i className="acr-dot" />}
          {x.n}
          <span className="acr-n">{x.c}</span>
        </button>
      ))}
    </div>
  )
}

export function AcrPills() {
  return (
    <div className="acr-pills">
      <span className="acr-pill crit">Critical</span>
      <span className="acr-pill warn">Warning</span>
      <span className="acr-pill crit"><i className="acr-dot" />Firing</span>
      <span className="acr-pill ok"><i className="acr-dot" />Resolved</span>
    </div>
  )
}

export function AcrRange() {
  const [on, setOn] = useState('30d')
  return (
    <div className="acr-seg sm" role="tablist">
      {['24h', '7d', '30d'].map((x) => (
        <button key={x} role="tab" aria-selected={on === x} className={on === x ? 'on' : ''} onClick={() => setOn(x)}>{x}</button>
      ))}
    </div>
  )
}

export function AcrIncident() {
  return (
    <div className="acr-inc">
      <i className="acr-dot" />
      <span className="acr-t">Today · 9:14 AM</span>
      <b>Refunds API rate limited</b>
      <span className="acr-t">Firing for 4 min</span>
    </div>
  )
}
