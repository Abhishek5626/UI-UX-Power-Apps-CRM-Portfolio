import type { CSSProperties } from 'react'

/* Blender-rendered gold stars (the same three renders as Pricing) floating up behind Hero, Services and How I Work: one viewport-sized layer
   under the page content, so it costs the same however long the page is. The work section and Pricing are opaque and keep their own backgrounds. */
const STARS = Array.from({ length: 16 }, (_, i) => {
  const s = [30, 8, 22, 36, 7, 26, 18][i % 7]
  return { dot: s < 12, style: { left: `${(i * 41 + 7) % 100}%`, '--s': `${s}px`, '--d': `${19 + (i % 6) * 2.8}s`, '--w': `${-(i * 3.1) % 34}s`, '--sw': `${5 + (i % 4) * 1.1}s`,
    '--x': `${[26, -20, 34, -30][i % 4]}px`, '--r': `${(i * 67) % 60 - 30}deg`, '--o': [.95, .7, .85][i % 3], '--img': `url('/studio/stars/star-${i % 3 + 1}.webp')` } as CSSProperties }
})

export function StarField() {
  return <div className="st-stars" aria-hidden="true">{STARS.map((st, i) => <i key={i} className={st.dot ? 'is-dot' : undefined} style={st.style}><b /></i>)}</div>
}
