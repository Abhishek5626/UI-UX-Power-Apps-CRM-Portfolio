import { useEffect, useState, type MouseEvent } from 'react'
import './view-links.css'

/** The second site's two views (user, 28 Dec): the 3D city and the one-man design agency page show the same content.
 *  shortcut: dev builds only, because the city stays private until it is finished; change the gate when the user picks the real entry. */
export const CITY_URL = '/city-src/island/index.html'
export const STUDIO_URL = '/#/studio'

/** Two buttons beside the visitor counter on the portfolio home. */
export function ViewLinks() {
  const [left, setLeft] = useState(16)
  useEffect(() => {
    // The counter loads its numbers late and changes width, so follow its right edge (16px when it is hidden).
    const place = () => {
      const r = [...document.querySelectorAll('.visitor-counter .visitor-panel, .visitor-counter .visitor-badge')].map(e => e.getBoundingClientRect()).find(b => b.width > 0)
      setLeft(r ? Math.round(r.right + 8) : 16)
    }
    place()
    const mo = new MutationObserver(place)
    mo.observe(document.body, { childList: true, subtree: true })
    addEventListener('resize', place)
    return () => { mo.disconnect(); removeEventListener('resize', place) }
  }, [])
  return (
    <nav className="view-links" aria-label="Other views" style={{ left }}>
      <a className="glass-control" href={CITY_URL}>3D view city</a>
    </nav>
  )
}

const ICON = {
  city: 'M2.5 13.5h11M4 13.5V7l4-3 4 3v6.5M6.5 13.5v-3h3v3',
  classic: 'M2.5 3h11v10h-11zM2.5 6h11M6 6v7',
}
const Icon = ({ d }: { d: string }) => (
  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d} /></svg>
)

const prefetch = (href: string) => {
  if (document.querySelector(`link[rel=prefetch][href="${href}"]`)) return
  document.head.append(Object.assign(document.createElement('link'), { rel: 'prefetch', href }))
}
const preCity = () => prefetch(CITY_URL)

/** Agency -> islands: the page sinks under the islands' sky with their loading line in the same spot, then the islands page
 *  (which shows the same cover on arrival, see city-src/island/index.html) takes over. Under 700 ms; transform + opacity only. */
function goCity(e: MouseEvent<HTMLAnchorElement>) {
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return
  e.preventDefault()
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  try { sessionStorage.setItem('view-swap', 'city') } catch { /* private mode: islands just load without the cover */ }
  const cover = document.createElement('div')
  cover.className = 'view-cover'
  cover.setAttribute('aria-hidden', 'true')
  cover.innerHTML = '<div class="view-cover__load"><span class="ann" style="--ann-d:' + -(Date.now() % 5200) + 'ms"><b><i></i></b></span><p>Abhishek</p><p>Ann is taking you to the islands</p><i></i></div>'
  document.body.append(cover)
  ;(window as unknown as { __annSync?: () => void }).__annSync?.()
  requestAnimationFrame(() => requestAnimationFrame(() => { document.documentElement.dataset.leaving = 'city' }))
  setTimeout(() => { location.href = CITY_URL }, reduce ? 0 : 440)
}
// Back from the islands restores this page from the back/forward cache with the cover still on: take it off.
if (typeof window !== 'undefined') addEventListener('pageshow', e => {
  if (!e.persisted) return
  delete document.documentElement.dataset.leaving
  document.querySelectorAll('.view-cover').forEach(n => n.remove())
})

/** City | Classic switch on the agency page (the city page has its own copy in city-src/rt).
 *  Takes turns with SiteSwitch in the bottom spot (user, 29 Dec): scrolling down brings this in, scrolling up brings the site switch back. */
export function ViewToggle() {
  useEffect(() => { document.documentElement.dataset.view = 'classic'; return () => { delete document.documentElement.dataset.view } }, [])
  // Arriving from the islands (index.html put a cream cover up at first paint): lift it once this page has painted.
  useEffect(() => {
    const root = document.documentElement
    if (root.dataset.arrive !== 'classic') return
    requestAnimationFrame(() => requestAnimationFrame(() => { root.dataset.arrive = 'in' }))
    const t = setTimeout(() => { delete root.dataset.arrive }, 520)
    return () => clearTimeout(t)
  }, [])
  return (
    <nav className="view-toggle glass-control" aria-label="Switch view">
      <span className="view-ring" aria-hidden="true"><i /></span>
      <a href={CITY_URL} onClick={goCity} onPointerEnter={preCity} onFocus={preCity} onTouchStart={preCity}><Icon d={ICON.city} />3D</a>
      <a href={STUDIO_URL} aria-current="page"><Icon d={ICON.classic} />Classic</a>
    </nav>
  )
}

/** Portfolio | One-man design agency (user, 29 Dec): takes the Ask bar's bottom spot whenever the bar is away (scrolling up).
 *  The portfolio reads the Ask dock's state; the agency page, which has no dock, follows its own scroll direction. */
export function SiteSwitch({ studio = false }: { studio?: boolean }) {
  const [away, setAway] = useState(false)
  useEffect(() => {
    if (!studio) return
    let lastY = scrollY, travelled = 0
    const onScroll = () => {
      const d = scrollY - lastY; lastY = scrollY
      travelled = Math.sign(d) === Math.sign(travelled) ? travelled + d : d
      if (Math.abs(travelled) >= 24) setAway(travelled > 0 && scrollY > 80)
    }
    addEventListener('scroll', onScroll, { passive: true })
    return () => removeEventListener('scroll', onScroll)
  }, [studio])
  // The agency page's 3D | Classic switch reads this to take the spot while this one is away.
  useEffect(() => {
    if (!studio) return
    const root = document.documentElement
    if (away) root.dataset.studioBar = 'views'
    return () => { delete root.dataset.studioBar }
  }, [studio, away])
  return (
    <nav className={`site-switch glass-control${away ? ' is-away' : ''}`} aria-label="Portfolio or design agency">
      <span className="view-ring" aria-hidden="true"><i /></span>
      <a href="/#/" aria-current={studio ? undefined : 'page'}>Portfolio</a>
      <a href={STUDIO_URL} aria-current={studio ? 'page' : undefined}>One-man design agency</a>
    </nav>
  )
}
