import { useEffect, useState } from 'react'

const NAMES = ['Aurora', 'Sky', 'Star dust', 'Dot grid', 'Silk lines', 'Rings']

/* Temporary: switches the background option for Hero, Services and How I Work (see "section backgrounds" in studio-system.css). Remove once one is picked. */
export function BgPicker() {
  const [bg, setBg] = useState(1)
  useEffect(() => { document.documentElement.dataset.bg = String(bg); return () => { delete document.documentElement.dataset.bg } }, [bg])
  return <div className="st-bgpick" role="group" aria-label="Section background">
    <span>Background</span>
    {NAMES.map((n, i) => <button key={n} aria-pressed={bg === i + 1} onClick={() => setBg(i + 1)}>{i + 1}<b> · {n}</b></button>)}
  </div>
}
