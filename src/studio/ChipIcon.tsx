import { useEffect, useRef } from 'react'
import './chip-icon.css'

/* Section badges: each section has its own small line icon (user, 24 Dec). The icon draws itself once when the badge scrolls into view,
   and makes one small move of its own while the badge is hovered or pressed. The hero badge keeps its sparkle. */
const P = { pathLength: 1 }
const ICONS = {
  do: <><rect x="2" y="2" width="5" height="5" rx="1.2" {...P} /><rect className="ci-a" x="9" y="2" width="5" height="5" rx="1.2" {...P} /><rect x="2" y="9" width="5" height="5" rx="1.2" {...P} /><rect x="9" y="9" width="5" height="5" rx="1.2" {...P} /></>,
  steps: <><path d="M4.3 10.9 6.7 8.9M9.3 6.9 11.7 4.9" {...P} /><circle className="ci-f" cx="3" cy="12" r="1.7" {...P} /><circle className="ci-f" cx="8" cy="7.9" r="1.7" {...P} /><circle className="ci-f" cx="13" cy="3.8" r="1.7" {...P} /></>,
  work: <><path className="ci-a" d="M8 2 14 5 8 8 2 5Z" {...P} /><path d="M2 8.2 8 11.2 14 8.2" {...P} /><path className="ci-b" d="M2 11.2 8 14.2 14 11.2" {...P} /></>,
  plans: <g className="ci-a"><path d="M2.5 8.6V3.5a1 1 0 0 1 1-1h5.1l5 5a1 1 0 0 1 0 1.4l-4.7 4.7a1 1 0 0 1-1.4 0Z" {...P} /><circle cx="5.7" cy="5.7" r=".9" {...P} /></g>,
  about: <><circle className="ci-a" cx="8" cy="5.2" r="2.6" {...P} /><path d="M2.8 13.8c.6-2.6 2.6-4 5.2-4s4.6 1.4 5.2 4" {...P} /></>,
  heart: <path className="ci-a ci-f" d="M8 13.4 2.9 8.4a3.1 3.1 0 0 1 4.4-4.4l.7.7.7-.7a3.1 3.1 0 0 1 4.4 4.4Z" {...P} />,
  contact: <path className="ci-a" d="M14 2 7.2 8.8M14 2 9.6 14 7.2 8.8 2 6.4Z" {...P} />,
}

export function ChipIcon({ k }: { k: keyof typeof ICONS }) {
  const ref = useRef<SVGSVGElement>(null)
  useEffect(() => { const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { ref.current!.classList.add('is-in'); io.disconnect() } }, { threshold: 0.5 }); io.observe(ref.current!); return () => io.disconnect() }, [])
  return <svg ref={ref} className={`ci ci-${k}`} width="15" height="15" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{ICONS[k]}</svg>
}
