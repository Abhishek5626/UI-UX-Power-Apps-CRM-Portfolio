import { useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import type { KeyboardEvent } from 'react'
import { CardIcon } from './CardIcon.tsx'
import { DrawerTools, useSheetKeys } from './ProjectDrawer.tsx'
import { howIWorkContent } from './howIWorkContent.ts'
import './how-i-work.css'

const tabs = ['process', 'method', 'bestWhere', 'certificates'] as const
const RESIZE_MS = 320

export function HowIWorkDialog({
  opener,
  onClose,
}: {
  opener: HTMLElement
  onClose: () => void
}) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const shellRef = useRef<HTMLDivElement>(null)
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([])
  const fromHeightRef = useRef<string | null>(null)
  const resizeRef = useRef<Animation | null>(null)
  const [active, setActive] = useState(0)
  const [leaving, setLeaving] = useState<number | null>(null)
  const [certFilter, setCertFilter] = useState(0)
  const [openCert, setOpenCert] = useState<string | null>(null)
  const certDialogRef = useRef<HTMLDialogElement>(null)
  const id = useId()
  const { process, method, bestWhere, certificates } = howIWorkContent
  const certArea = certificates.filters[certFilter]
  const shownCert = certificates.items.find((item) => item.id === openCert)

  // Not modal: like the project drawer, the nav and chat stay on top, and useSheetKeys keeps focus in scope.
  useEffect(() => {
    dialogRef.current?.show()
    closeRef.current?.focus({ preventScroll: true })
  }, [])

  // A certificate opens as a modal over the sheet, so the page behind blurs and focus stays inside it.
  useEffect(() => {
    if (openCert) certDialogRef.current?.showModal()
  }, [openCert])

  // Tweens the shell between the two panels' heights, then hands back to auto
  // so it keeps fitting its content (and the viewport cap) after any resize.
  useLayoutEffect(() => {
    const shell = shellRef.current
    const from = fromHeightRef.current
    if (!shell || from === null) return
    fromHeightRef.current = null
    resizeRef.current?.cancel()
    const resize = shell.animate(
      { height: [from, getComputedStyle(shell).height] },
      { duration: RESIZE_MS, easing: 'cubic-bezier(0.4, 0, 0.2, 1)' },
    )
    resizeRef.current = resize
    // A cancel means a newer switch took over, and that one clears `leaving`.
    resize.finished.then(
      () => setLeaving(null),
      () => {},
    )
  }, [active])

  const selectTab = (next: number) => {
    if (next === active) return
    if (
      shellRef.current &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches
    ) {
      // Read mid-flight too, so a quick switch back continues from here.
      fromHeightRef.current = getComputedStyle(shellRef.current).height
      setLeaving(active)
    }
    setActive(next)
    // On a phone the tab row scrolls sideways: bring the picked tab fully into view.
    tabRefs.current[next]?.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'smooth' })
  }

  const panelClass = (index: number, name: string) =>
    [
      'how-i-work-panel',
      name,
      leaving === index ? 'is-leaving' : '',
      leaving !== null && active === index ? 'is-entering' : '',
    ]
      .filter(Boolean)
      .join(' ')

  // Plays the exit animation first; with reduced motion there is none to wait on.
  const requestClose = () => {
    const dialog = dialogRef.current
    if (!dialog) return
    dialog.classList.add('is-closing')
    void Promise.allSettled(
      dialog
        .getAnimations({ subtree: true })
        .map((animation) => animation.finished),
    ).then(() => dialog.close())
  }

  useSheetKeys(dialogRef, requestClose)

  const onTabKeyDown = (event: KeyboardEvent<HTMLButtonElement>) => {
    const last = tabs.length - 1
    const next = {
      ArrowRight: active === last ? 0 : active + 1,
      ArrowLeft: active === 0 ? last : active - 1,
      Home: 0,
      End: last,
    }[event.key]
    if (next === undefined) return
    event.preventDefault()
    selectTab(next)
    tabRefs.current[next]?.focus()
  }

  return (
    <dialog
      ref={dialogRef}
      className="sheet-dialog how-i-work"
      aria-labelledby={`${id}-title`}
      onClose={(event) => {
        // React passes the certificate modal's close up to here too; only the sheet's own close counts.
        if (event.target !== event.currentTarget) return
        opener.focus({ preventScroll: true })
        onClose()
      }}
    >
      <DrawerTools closeLabel="Close How I Work" onClose={requestClose} closeRef={closeRef} />
      <div ref={shellRef} className="how-i-work-shell">
        {/* No visible header in the sheet; the title stays for screen readers and the tab list's label. */}
        <h2 id={`${id}-title`} className="visually-hidden">
          {howIWorkContent.title}
        </h2>

        <div
          className="how-i-work-tabs"
          role="tablist"
          aria-labelledby={`${id}-title`}
        >
          {tabs.map((tab, index) => (
            <button
              key={tab}
              ref={(node) => {
                tabRefs.current[index] = node
              }}
              type="button"
              role="tab"
              id={`${id}-tab-${tab}`}
              className="how-i-work-tab"
              aria-selected={active === index}
              aria-controls={`${id}-panel-${tab}`}
              tabIndex={active === index ? 0 : -1}
              onClick={() => selectTab(index)}
              onKeyDown={onTabKeyDown}
            >
              {howIWorkContent[tab].tab}
            </button>
          ))}
        </div>

        <div className="how-i-work-stage">
          <div
            role="tabpanel"
            id={`${id}-panel-process`}
            className={panelClass(0, 'is-process')}
            aria-labelledby={`${id}-tab-process`}
            tabIndex={0}
            hidden={active !== 0 && leaving !== 0}
            inert={leaving === 0}
          >
            <div className="how-i-work-intro">
              <h3 className="how-i-work-heading">{process.heading}</h3>
              <p className="how-i-work-summary">{process.summary}</p>
            </div>
            <ul className="how-i-work-list" role="list">
              {process.items.map((item) => (
                <li key={item.id} className="how-i-work-item">
                  <div className="how-i-work-item-top">
                    <h4 className="how-i-work-item-title">{item.title}</h4>
                    <span className="how-i-work-tag">{item.id}</span>
                  </div>
                  <p className="how-i-work-item-body">{item.body}</p>
                </li>
              ))}
            </ul>
          </div>

          <div
            role="tabpanel"
            id={`${id}-panel-method`}
            className={panelClass(1, 'is-method')}
            aria-labelledby={`${id}-tab-method`}
            tabIndex={0}
            hidden={active !== 1 && leaving !== 1}
            inert={leaving === 1}
          >
            <div className="how-i-work-intro">
              <h3 className="how-i-work-heading">{method.heading}</h3>
              <p className="how-i-work-summary">{method.summary}</p>
            </div>
            {/* One row per phase; a flowing line joins the rows (CSS: .process-step + .process-step::before). */}
            <ol className="process-steps" role="list">
              {method.steps.map((step) => (
                <li key={step.title} className="process-step">
                  <div className="process-card">
                    <span className="process-marker"><CardIcon name={step.icon} /></span>
                    <div className="process-card-text">
                      <div className="process-card-head">
                        <h4 className="process-card-title">{step.title}</h4>
                        <span className="process-shift">{step.shift}</span>
                        <span className="process-timing">{step.timing}</span>
                      </div>
                      <p className="process-card-body">{step.body}</p>
                    </div>
                  </div>
                  <div className="process-card">
                    <span className="process-marker"><CardIcon name="sparkle" /></span>
                    <div className="process-card-text">
                      <h5 className="process-card-title">{method.aiHeading}</h5>
                      <p className="process-card-body">{step.ai}</p>
                    </div>
                  </div>
                  <div className="process-card">
                    <span className="process-marker"><CardIcon name="ring" /></span>
                    <div className="process-card-text">
                      <h5 className="process-card-title">{method.getHeading}</h5>
                      <ul className="process-card-list">
                        {step.get.map((item) => <li key={item}>{item}</li>)}
                      </ul>
                    </div>
                  </div>
                </li>
              ))}
            </ol>
          </div>

          <div
            role="tabpanel"
            id={`${id}-panel-bestWhere`}
            className={panelClass(2, 'is-best-where')}
            aria-labelledby={`${id}-tab-bestWhere`}
            tabIndex={0}
            hidden={active !== 2 && leaving !== 2}
            inert={leaving === 2}
          >
            <h3 className="how-i-work-heading">{bestWhere.heading}</h3>
            <ul className="how-i-work-list" role="list">
              {bestWhere.items.map((item) => (
                <li key={item.id} className="how-i-work-item">
                  <span className="how-i-work-tag">{item.id}</span>
                  <h4 className="how-i-work-item-title">{item.title}</h4>
                  <p className="how-i-work-item-body">{item.body}</p>
                </li>
              ))}
            </ul>
          </div>

          <div
            role="tabpanel"
            id={`${id}-panel-certificates`}
            className={panelClass(3, 'is-certificates')}
            aria-labelledby={`${id}-tab-certificates`}
            tabIndex={0}
            hidden={active !== 3 && leaving !== 3}
            inert={leaving === 3}
          >
            {/* Sub-tabs sit straight under the main tabs, as in All Projects. */}
            <div className="how-i-work-tabs all-projects-filters" role="group" aria-label="Certificate area">
              {certificates.filters.map((filter, index) => (
                <button
                  key={filter}
                  type="button"
                  className="how-i-work-tab"
                  aria-pressed={index === certFilter}
                  onClick={() => setCertFilter(index)}
                >
                  {filter}
                </button>
              ))}
            </div>
            <div className="how-i-work-intro">
              <h3 className="how-i-work-heading">{certificates.heading}</h3>
              <p className="how-i-work-summary">{certificates.summary}</p>
            </div>
            <ul className="cert-grid" role="list" aria-live="polite">
              {certificates.items
                .filter((item) => certFilter === 0 || item.area === certArea)
                .map((item) => (
                  <li key={item.id} className="cert-card">
                    <div className="cert-card-top">
                      <CertLogo logo={item.logo} area={item.area} />
                      <span className="cert-chip">{item.status}</span>
                    </div>
                    <div className="cert-card-body">
                      <div className="cert-names">
                        <p className="cert-code">{item.code}</p>
                        <h4 className="cert-name">{item.name}</h4>
                        <p className="cert-issuer">{item.issuer}</p>
                      </div>
                      {item.score ? (
                        <p className="cert-score">
                          {certificates.passed} <strong>{item.score}</strong>
                        </p>
                      ) : null}
                      <div className="cert-benefit">
                        <p className="cert-benefit-title">{item.benefit.title}</p>
                        <p className="cert-benefit-body">{item.benefit.body}</p>
                      </div>
                      <button type="button" className="cert-view" onClick={() => setOpenCert(item.id)}>
                        {certificates.view}
                        <span className="visually-hidden">: {item.name}</span>
                      </button>
                    </div>
                  </li>
                ))}
            </ul>
          </div>
        </div>
      </div>

      {shownCert ? (
        <dialog
          ref={certDialogRef}
          className="cert-modal"
          aria-label={shownCert.name}
          onClose={() => setOpenCert(null)}
          // Its keys stay with it: Escape closes only the modal, not the sheet behind it.
          onKeyDown={(event) => event.stopPropagation()}
          // A click on the blurred backdrop (the dialog box itself, outside its panels) closes it.
          onClick={(event) => {
            if (event.target === event.currentTarget) event.currentTarget.close()
          }}
        >
          <div className="cert-modal-image">
            {shownCert.image ? (
              <img src={shownCert.image} alt={`${shownCert.name} certificate`} />
            ) : (
              <div className="cert-placeholder" role="img" aria-label="Certificate image coming soon">
                <span className="cert-placeholder-seal" />
                <span className="cert-placeholder-line is-title" />
                <span className="cert-placeholder-line" />
                <span className="cert-placeholder-line is-short" />
                <p className="cert-modal-placeholder">Certificate image coming soon</p>
              </div>
            )}
          </div>
          <div className="cert-modal-details">
            <CertLogo logo={shownCert.logo} area={shownCert.area} />
            <div className="cert-modal-names">
              <p className="cert-code">{shownCert.code}</p>
              <h4 className="cert-name">{shownCert.name}</h4>
              <div className="cert-modal-chips">
                <span className="cert-chip">{shownCert.status}</span>
                {shownCert.score ? <span className="cert-chip">{`${certificates.passed} ${shownCert.score}`}</span> : null}
              </div>
              <p className="cert-issuer">{shownCert.detail}</p>
            </div>
            <div className="cert-modal-covers">
              <p className="cert-benefit-title">{certificates.covers}</p>
              <ul>
                {shownCert.topics.map((topic, index) => <li key={index}>{topic}</li>)}
              </ul>
            </div>
          </div>
          <form method="dialog" className="cert-modal-close">
            <button type="submit" aria-label="Close certificate">
              <svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true">
                <path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" />
              </svg>
            </button>
          </form>
        </dialog>
      ) : null}
    </dialog>
  )
}

/** A certificate's issuer logo in its 77px tile; the area's name (initials when it would wrap in the tile) stands in until a logo exists. */
function CertLogo({ logo, area }: { logo: string | null; area: string }) {
  return (
    <span className="cert-logo-tile">
      {logo ? <img src={logo} alt="" width={77} height={77} /> : <span aria-hidden="true">{area.length > 6 ? area.split(' ').map((w) => w[0]).join('').toUpperCase() : area}</span>}
    </span>
  )
}
