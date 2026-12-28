import { useEffect, useId, useRef, useState } from 'react'
import { CITY_URL, STUDIO_URL } from './ViewLinks.tsx'
import type { CSSProperties } from 'react'
import type { ReactNode } from 'react'
import { howIWorkContent } from './howIWorkContent.ts'
import { menuLinks } from './AskDock.tsx'
import { ProgressiveBlur } from './ProgressiveBlur.tsx'
import './portfolio-nav.css'

type PortfolioNavProps = {
  /** Phone layout (Figma node 106-774): top blur, and the panel's empty space closes the menu. */
  phone?: boolean
  /** Each gets the element to refocus when its sheet closes. */
  onHowIWork: (opener: HTMLElement) => void
  onAllProjects: (opener: HTMLElement) => void
}

/** Open stagger from the Framer source, 0.05s apart; closing runs it backwards. */
const openDelays = ['0.05s', '0.1s', '0.15s', '0.2s', '0.25s'] as const
const closeDelays = ['0.2s', '0.15s', '0.1s', '0.05s', '0s'] as const

const icon = (d: string) => (
  <svg width="14" height="14" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
    <path d={d} />
  </svg>
)

type MenuItem = { id: string; label: string; icon: ReactNode } & ({ href: string; download?: boolean; external?: boolean } | { open: (opener: HTMLElement) => void })

/** The menu (user, 20 Dec): resume, design system, LinkedIn, How I Work, All Projects. */
export function PortfolioNav({ phone = false, onHowIWork, onAllProjects }: PortfolioNavProps) {
  const [open, setOpen] = useState(false)
  const toggleRef = useRef<HTMLButtonElement>(null)
  const titleId = useId()

  useEffect(() => {
    if (!open) return

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault()
        event.stopPropagation()
        setOpen(false)
        toggleRef.current?.focus()
      }
    }

    window.addEventListener('keydown', onKeyDown, true)
    return () => window.removeEventListener('keydown', onKeyDown, true)
  }, [open])

  useEffect(() => {
    if (!open) return
    const previous = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    return () => {
      document.body.style.overflow = previous
    }
  }, [open])

  const closeMenu = () => setOpen(false)

  const items: MenuItem[] = [
    { id: 'resume', label: 'Download resume', icon: icon('M8 2v8m0 0 3-3m-3 3L5 7M3 13h10'), href: menuLinks.resume, download: true },
    { id: 'design-system', label: 'View design system', icon: icon('M2.5 2.5h4.5v4.5H2.5zM9 2.5h4.5v4.5H9zM2.5 9h4.5v4.5H2.5zM9 9h4.5v4.5H9z'), href: '#/design-system' },
    { id: 'linkedin', label: 'Connect with me', icon: icon('M4 6.5v5.5M4 4v.01M7 12V6.5m0 2.5c0-1.4 1-2.5 2.4-2.5S12 7.6 12 9v3'), href: menuLinks.linkedIn, external: true },
    { id: 'how-i-work', label: howIWorkContent.title, icon: icon('M2.5 4h11M2.5 8h7M2.5 12h4'), open: onHowIWork },
    { id: 'all-projects', label: 'All Projects', icon: icon('M2 5.5h12v7.5H2zM4 3h8'), open: onAllProjects },
  ]
  // Phones only (desktop has the ViewLinks buttons by the visitor counter); dev only while the city is private.
  if (import.meta.env.DEV && matchMedia('(max-width: 760px)').matches) items.push(
    { id: 'city', label: '3D view city', icon: icon('M2.5 13.5h11M4 13.5V7l4-3 4 3v6.5M6.5 13.5v-3h3v3'), href: CITY_URL },
    { id: 'agency', label: 'Simple one-man design agency page', icon: icon('M2.5 5h11v8.5h-11zM6 5V3h4v2'), href: STUDIO_URL },
  )

  return (
    <div className={open ? 'portfolio-nav is-open' : 'portfolio-nav'}>
      <div
        className="portfolio-nav-scrim"
        aria-hidden={!open}
        onClick={closeMenu}
      />

      {/*
        Desktop open layout from Unusual Navi:
        bottom bar, row, circle then cards (gap 24px), padding 44px.
      */}
      <div className="portfolio-nav-bar">
        <button
          ref={toggleRef}
          type="button"
          className="portfolio-nav-toggle"
          aria-expanded={open}
          aria-controls="portfolio-nav-panel"
          aria-label={open ? 'Close navigation' : 'Open navigation'}
          onClick={() => setOpen((value) => !value)}
        >
          <span className="portfolio-nav-toggle-face" aria-hidden="true">
            <span className="portfolio-nav-toggle-icon">
              <svg width="12" height="12" viewBox="0 0 12 12">
                <path
                  d="M6 0c.552 0 1 .448 1 1v4h4c.552 0 1 .448 1 1s-.448 1-1 1H7v4c0 .552-.448 1-1 1s-1-.448-1-1V7H1C.448 7 0 6.552 0 6s.448-1 1-1h4V1c0-.552.448-1 1-1Z"
                  fill="currentColor"
                />
              </svg>
            </span>
          </span>
        </button>

        {phone ? (
          <ProgressiveBlur mode="absolute" className="portfolio-nav-top-blur" />
        ) : null}

        <nav
          id="portfolio-nav-panel"
          className="portfolio-nav-panel"
          aria-labelledby={titleId}
          aria-hidden={!open}
          {...(!open ? { inert: true } : {})}
          // The phone panel covers the scrim, so its empty space must close too.
          onClick={(event) => {
            if (
              phone &&
              event.target instanceof Element &&
              !event.target.closest('.portfolio-nav-card')
            ) {
              closeMenu()
            }
          }}
        >
          <p id={titleId} className="visually-hidden">
            Site navigation
          </p>
          <ul className="portfolio-nav-list">
            {items.map((item, index) => {
              const body = (
                <>
                  <span className="portfolio-nav-card-icon" aria-hidden="true">{item.icon}</span>
                  <span className="portfolio-nav-card-label">{item.label}</span>
                </>
              )
              return (
                <li
                  key={item.id}
                  className="portfolio-nav-item"
                  style={{ '--nav-open-delay': openDelays[index], '--nav-close-delay': closeDelays[index] } as CSSProperties}
                >
                  {'href' in item ? (
                    <a
                      className="portfolio-nav-card"
                      href={item.href}
                      tabIndex={open ? 0 : -1}
                      download={item.download ? '' : undefined}
                      target={item.external ? '_blank' : undefined}
                      rel={item.external ? 'noopener noreferrer' : undefined}
                      onClick={closeMenu}
                    >
                      {body}
                      {/* Links leave the page: a 45° arrow in the corner says so, in place of an underline. */}
                      <span className="portfolio-nav-card-arrow" aria-hidden="true">
                        {icon('M5 11 11 5M6 5h5v5')}
                      </span>
                    </a>
                  ) : (
                    <button
                      type="button"
                      className="portfolio-nav-card"
                      tabIndex={open ? 0 : -1}
                      onClick={() => {
                        closeMenu()
                        if (toggleRef.current) item.open(toggleRef.current)
                      }}
                    >
                      {body}
                    </button>
                  )}
                </li>
              )
            })}
          </ul>
        </nav>
      </div>
    </div>
  )
}
