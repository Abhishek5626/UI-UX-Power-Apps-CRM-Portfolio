import { useEffect, useRef, useState } from 'react'
import { useSwitchFx } from './switchFx.ts'
import './view-links.css'

/** The second site's two views (user, 28 Dec): the 3D city and the design agency page show the same content.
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

const prefetch = (href: string) => {
  if (document.querySelector(`link[rel=prefetch][href="${href}"]`)) return
  document.head.append(Object.assign(document.createElement('link'), { rel: 'prefetch', href }))
}
const preCity = () => prefetch(CITY_URL)

/** Agency -> islands: the page sinks under the islands' sky with their loading line in the same spot, then the islands page
 *  (which shows the same cover on arrival, see city-src/island/index.html) takes over. Under 700 ms; transform + opacity only. */
function goCity() {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
  try { sessionStorage.setItem('view-swap', 'city') } catch { /* private mode: islands just load without the cover */ }
  const cover = document.createElement('div')
  cover.className = 'view-cover'
  cover.setAttribute('aria-hidden', 'true')
  cover.innerHTML = '<div class="view-cover__load"><span class="ann" style="--ann-d:' + -(Date.now() % 5200) + 'ms"><b><i></i></b></span><p>Abhishek</p><p>Ann is taking you to the islands</p><span class="view-cover__bar"><i><b></b></i></span><p class="view-cover__n">0%</p></div>'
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

const goView = (a: HTMLAnchorElement) => { if (a.getAttribute('href') === CITY_URL) goCity(); else location.href = a.href }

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
  const ref = useRef<HTMLElement>(null)
  useSwitchFx(ref, goView)
  // One-time hint (user, 1 Jan): the first time this switch slides in per session, say what 3D is for ~3.5 s; any tap closes it.
  const [hint, setHint] = useState(false)
  // The window's island frames (~56 KB) load the first time the switch slides in, not with the page.
  const [shown, setShown] = useState(false)
  useEffect(() => {
    const root = document.documentElement
    let t = 0
    const off = () => { setHint(false); clearTimeout(t); removeEventListener('pointerdown', off, true) }
    const mo = new MutationObserver(() => {
      if (root.dataset.studioBar !== 'views') return
      mo.disconnect()
      setShown(true)
      try { if (sessionStorage.getItem('vt-hint')) return; sessionStorage.setItem('vt-hint', '1') } catch { return }
      setHint(true)
      t = window.setTimeout(off, 3500)
      addEventListener('pointerdown', off, true)
    })
    mo.observe(root, { attributes: true, attributeFilter: ['data-studio-bar'] })
    return () => { mo.disconnect(); off() }
  }, [])
  return (
    <nav ref={ref} className="view-toggle sfx" aria-label="Switch view">
      <a className="vt-win" href={CITY_URL} onPointerEnter={preCity} onFocus={preCity} onTouchStart={preCity}>
        <span className="vt-film" aria-hidden="true">{shown && [1, 2, 3, 4].map(n => <img key={n} src={`/views/isle-${n}.webp`} alt="" decoding="async" />)}<i className="vt-edge" /></span>3D world
      </a>
      <a href={STUDIO_URL} aria-current="page">
        <svg className="vt-ico" viewBox="0 0 16 16" width={16} height={16} aria-hidden="true" fill="none" stroke="currentColor" strokeWidth={1.4} strokeLinejoin="round"><rect x="2" y="2.5" width="12" height="11" rx="2.5" /><path d="M2 6h12M6.5 6v7.5" /></svg>Classic
      </a>
      <div className={`vt-hint${hint ? ' is-on' : ''}`} role="status" aria-hidden={!hint}>Walk around my studio in 3D</div>
    </nav>
  )
}

/** Portfolio | Design agency (user, 29 Dec): takes the Ask bar's bottom spot whenever the bar is away (scrolling up).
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
  const ref = useRef<HTMLElement>(null)
  useSwitchFx(ref)
  return (
    <nav ref={ref} className={`site-switch sfx${away ? ' is-away' : ''}`} aria-label="Portfolio or design agency">
      <a href="/#/" aria-current={studio ? undefined : 'page'}>Portfolio</a>
      <a href={STUDIO_URL} aria-current={studio ? 'page' : undefined}>Design agency</a>
    </nav>
  )
}
