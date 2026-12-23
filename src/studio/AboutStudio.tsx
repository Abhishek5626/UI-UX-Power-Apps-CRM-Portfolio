import { useEffect, useRef, useState, type ReactNode } from 'react'
import './about-studio.css'

/* About me, after adamperlis.com's quiet statement: two centred lines that light up word by word as they scroll into view,
   then Glint underneath with a remark and the one link out (a call). Glint is passed in, so the mascot code stays untouched. */
const CAL = 'https://cal.com/abhishek-kashid-nqthrz/15min' // the same booking link the main portfolio's Ask dock uses
const LINES = ['I’m Abhishek, a UX/UI designer and design engineer.', 'I worked at KPMG, and now design and build products as a freelancer and contractor.']
const TOTAL = LINES.join(' ').split(' ').length

export function AboutStudio({ glint }: { glint: ReactNode }) {
  const ref = useRef<HTMLParagraphElement>(null)
  const [lit, setLit] = useState(0)
  useEffect(() => {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { setLit(TOTAL); return }
    let raf = 0
    const read = () => { raf = 0; const r = ref.current!.getBoundingClientRect(); setLit(Math.round(Math.min(1, Math.max(0, (innerHeight * .86 - r.top) / (innerHeight * .42))) * TOTAL)) }
    const on = () => { raf ||= requestAnimationFrame(read) }
    read(); addEventListener('scroll', on, { passive: true }); addEventListener('resize', on)
    return () => { cancelAnimationFrame(raf); removeEventListener('scroll', on); removeEventListener('resize', on) }
  }, [])
  let n = 0
  return <section className="sv ab" id="about" aria-label="About me">
    <p className="ab-say" ref={ref}>{LINES.map(l => <span key={l}>{l.split(' ').map(w => <span key={n} data-on={n++ < lit}>{w} </span>)}</span>)}</p>
    <div className="ab-glint">
      {glint}
      <p>His words. The longer version takes a call: fifteen minutes, your product on screen, and he tells you what he would fix first. <a href={CAL} target="_blank" rel="noreferrer">Book a call</a></p>
    </div>
  </section>
}
