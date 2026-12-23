import type { CSSProperties } from 'react'

/* A few leaves drifting down behind Hero, Services and How I Work: one viewport-sized layer under the page content,
   so it costs the same however long the page is. The work section and Pricing are opaque and keep their own backgrounds. */
const LEAVES = Array.from({ length: 16 }, (_, i) => ({
  kind: i % 3,
  style: { left: `${(i * 41 + 7) % 100}%`, '--s': `${[24, 16, 30, 18, 26, 14, 20][i % 7]}px`, '--d': `${17 + (i % 6) * 2.6}s`, '--w': `${-(i * 3.1) % 30}s`,
    '--sw': `${4.2 + (i % 4) * .9}s`, '--x': `${[38, -30, 52, -44][i % 4]}px`, '--r': `${(i * 67) % 360}deg`, '--o': [.9, .6, .75][i % 3] } as CSSProperties,
}))
const SHAPES = [
  'M12 1C5 6 3 12 5 18c1 3 4 5 7 5s6-2 7-5c2-6 0-12-7-17z',
  'M12 1c-4 3-9 8-8 14 1 4 4 7 8 8 4-1 7-4 8-8 1-6-4-11-8-14z',
  'M12 2C8 4 3 9 4 15c1 5 5 7 8 7s7-2 8-7c1-6-4-11-8-13z',
]

export function Leaves() {
  return <div className="st-leaves" aria-hidden="true">
    <svg width="0" height="0"><defs>
      {[['#b9e6a6', '#57b877'], ['#d9eb9c', '#86c267'], ['#a6dcc0', '#3fa583']].map(([a, b], i) => <linearGradient key={i} id={`st-leaf-${i}`} x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor={a} /><stop offset="1" stopColor={b} /></linearGradient>)}
    </defs></svg>
    {LEAVES.map((l, i) => <i key={i} style={l.style}><b><svg viewBox="0 0 24 24"><path d={SHAPES[l.kind]} fill={`url(#st-leaf-${l.kind})`} /><path d="M12 3v19M12 9l-4 3M12 9l4 3M12 14l-4.5 3M12 14l4.5 3" stroke="rgba(255,255,255,.55)" strokeWidth=".7" strokeLinecap="round" fill="none" /></svg></b></i>)}
  </div>
}
