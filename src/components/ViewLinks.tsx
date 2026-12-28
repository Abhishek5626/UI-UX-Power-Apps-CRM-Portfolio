import { useEffect, useState } from 'react'
import './view-links.css'

/** The second site's two views (user, 28 Dec): the 3D city and the one-man design agency page show the same content.
 *  shortcut: dev builds only, because the city stays private until it is finished; change the gate when the user picks the real entry. */
export const CITY_URL = '/city-src/rt/index.html'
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
  if (!import.meta.env.DEV) return null
  return (
    <nav className="view-links" aria-label="Other views" style={{ left }}>
      <a className="glass-control" href={CITY_URL}>3D view city</a>
      <a className="glass-control" href={STUDIO_URL}>Simple one-man design agency page</a>
    </nav>
  )
}

/** City | Classic switch on the agency page (the city page has its own copy in city-src/rt). */
export function ViewToggle() {
  // The agency page puts its nav button at the top so this switch can take the bottom (user, 28 Dec): view-links.css.
  useEffect(() => { document.documentElement.dataset.view = 'classic'; return () => { delete document.documentElement.dataset.view } }, [])
  if (!import.meta.env.DEV) return null
  return (
    <nav className="view-toggle glass-control" aria-label="Switch view">
      <a href={CITY_URL}>City</a>
      <a href={STUDIO_URL} aria-current="page">Classic</a>
    </nav>
  )
}
