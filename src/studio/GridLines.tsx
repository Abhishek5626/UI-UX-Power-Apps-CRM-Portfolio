import { useEffect, useRef, useState } from 'react'
import './studio-system.css'

/* Hairline page grid after firecrawl.dev: two lines down the page at the side padding, a line where each section starts,
   a small cross where they meet and a numbered label. One overlay on top of the page; it measures the sections, so they stay untouched. */
export function GridLines() {
  const ref = useRef<HTMLDivElement>(null)
  const [box, setBox] = useState({ top: 0, height: 0, rows: [] as { y: number; label: string }[] })
  useEffect(() => {
    const el = ref.current, frame = el?.parentElement
    if (!el || !frame) return
    const kids = [...frame.children].filter(k => k !== el && (k.tagName === 'SECTION' || k.tagName === 'IFRAME'))
    const read = () => {
      const top = frame.getBoundingClientRect().top
      setBox({ top: Math.round(top + scrollY), height: frame.scrollHeight,
        rows: kids.slice(1).map((k, i) => ({ y: Math.round(k.getBoundingClientRect().top - top), label: `${String(i + 1).padStart(2, '0')} · ${k.querySelector('h2')?.textContent ?? 'Work'}` })) })
    }
    const ro = new ResizeObserver(read)
    kids.forEach(k => ro.observe(k)); read()
    return () => ro.disconnect()
  }, [])
  return <div className="st-lines" ref={ref} aria-hidden="true" style={{ top: box.top, height: box.height }}>{box.rows.map(r => <i key={r.label} style={{ top: r.y }}><b>{r.label}</b></i>)}</div>
}
