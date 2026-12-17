/* Calm reading motion for v10 case studies (16 Dec): each block rises in once as it scrolls into view, the cards inside it
   follow a beat apart, and a stand-alone number counts up once. No loops; nothing moves with prefers-reduced-motion. */
const NUM = /^(\D*?)(\d[\d,]*(?:\.\d+)?)(\D*)$/

function countUp(el: HTMLElement) {
  const text = el.textContent ?? ''
  const m = text.trim().match(NUM)
  if (!m || el.children.length > 1) return
  const [, pre, raw, post] = m
  const end = parseFloat(raw.replace(/,/g, ''))
  if (!isFinite(end) || end === 0) return
  const dec = (raw.split('.')[1] ?? '').length
  const fmt = (v: number) => pre + v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: raw.includes(',') }) + post
  const node = [...el.childNodes].find((n) => n.nodeType === 3 && n.textContent?.trim()) as Text | undefined
  if (!node) return
  const t0 = performance.now(), dur = 700, orig = node.textContent
  let last = orig
  const step = (t: number) => {
    if (node.textContent !== last) return // React changed it (a live demo): stop, never write a stale value
    const k = Math.min(1, (t - t0) / dur)
    last = node.textContent = k < 1 ? fmt(end * (1 - Math.pow(1 - k, 3))) : orig
    if (k < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

export function watchReading(root: HTMLElement, scroller: Element | null) {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return () => {}
  const blocks = [...root.querySelectorAll<HTMLElement>('.cs-content .cs-block, .cs-content .v10-open')]
  const io = new IntersectionObserver((list) => {
    for (const x of list) {
      if (!x.isIntersecting) continue
      const b = x.target as HTMLElement
      io.unobserve(b)
      b.querySelectorAll<HTMLElement>('.vx :is(.a-card, .a-panel, .a-glass)').forEach((c, i) => c.style.setProperty('--d', `${Math.min(i, 6) * 60}ms`))
      b.classList.add('v10-in')
      b.querySelectorAll<HTMLElement>('.vx .a-big').forEach(countUp)
    }
  }, { root: scroller, rootMargin: '0px 0px -12% 0px', threshold: 0.05 })
  blocks.forEach((b) => { b.classList.add('v10-wait'); io.observe(b) })
  return () => io.disconnect()
}
