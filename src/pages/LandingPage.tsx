import {
  Suspense,
  lazy,
  useCallback,
  useEffect,
  useId,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
} from 'react'
import type { CSSProperties, MouseEvent, ReactNode, RefObject } from 'react'
import { createPortal } from 'react-dom'
import { gatePassed, gateWanted } from '../components/mascot/entryGate.ts'
import { AboutMeCard } from '../components/AboutMeCard.tsx'
import { DesignStrategyCard } from '../components/DesignStrategyCard.tsx'
import { ShippedBadge } from '../components/ShippedBadge.tsx'
import { MusicCard } from '../components/MusicCard.tsx'
import { TestimonialCard } from '../components/TestimonialCard.tsx'
import { WorkExperienceCard } from '../components/WorkExperienceCard.tsx'
import { AskDock, askStudies, type AskStudy } from '../components/AskDock.tsx'
import { PortfolioNav } from '../components/PortfolioNav.tsx'
import { VisitorCounter } from '../components/VisitorCounter.tsx'
import { SiteSwitch, ViewLinks } from '../components/ViewLinks.tsx'
import { ProgressiveBlur } from '../components/ProgressiveBlur.tsx'
import { howIWorkContent } from '../components/howIWorkContent.ts'
import { DrawerTools, ProjectDrawer, useSheetKeys } from '../components/ProjectDrawer.tsx'
import {
  projectFromHash,
  projectTitles,
  useProjectDrawer,
  type ProjectId,
} from '../components/useProjectDrawer.ts'
import { usePlayInView } from '../components/InViewVideo.tsx'
import { TextCycle } from '../components/TextCycle.tsx'
import { isLowPower, perfOn } from '../perf.ts'
import { domainKey, portfolio, portfolioKey } from '../portfolio.ts'
import { PixelThemeToggle } from '../components/PixelThemeToggle.tsx'
import { useTheme } from '../theme.tsx'
import {
  ProjectFisheyeField,
  type FisheyeLayout,
} from '../components/ProjectFisheyeField.tsx'
import { aboutMeCard, heroContent, landingCards, allProjectsContent, shownCaseStudies } from './landingContent.ts'
import type { LandingCardContent, LandingTool, ProjectCardKey } from './landingContent.ts'
// The All Projects sheet shares How I Work's sheet styles, so they load with the page, not with that lazy sheet.
import '../components/how-i-work.css'
import './landing.css'
import { CardIcon } from '../components/CardIcon.tsx'
import './landing-type.css'

const cursorLabel = 'View project'

// Loaded on first open: most visits never open the sheet, so it stays out of the first download.
const HowIWorkDialog = lazy(() =>
  import('../components/HowIWorkDialog.tsx').then((module) => ({ default: module.HowIWorkDialog })),
)

/** The card's blurred edge: each video frame copied to a tiny canvas, so the video downloads and decodes once. */
function ProjectCardVideo({ src, covered }: { src: string; covered: boolean }) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const edgeRef = useRef<HTMLCanvasElement>(null)
  const [fieldMoving, setFieldMoving] = useState(false)
  const [held, setHeld] = useState(false)
  const [wanted, setWanted] = useState(false)
  // A still of the first frame (public/project-assets/*-poster.webp) shows before any video loads.
  const poster = src.replace(/\.mp4$/, '-poster.webp')
  // Held while a case study drawer covers the page (even as it slides in on a direct link),
  // while a sheet covers it, and while the field pans, when decoding competes for frames.
  // Pointing at or touching the card plays it at once.
  const preload = usePlayInView(videoRef, !covered && !fieldMoving && !held, perfOn('videoFocus'), wanted)

  useEffect(() => {
    const card = videoRef.current?.closest<HTMLElement>('.project-card')
    if (!card) return
    const on = () => setWanted(true)
    const off = (event: PointerEvent) => {
      if (event.pointerType !== 'touch') setWanted(false)
    }
    card.addEventListener('pointerenter', on)
    card.addEventListener('pointerdown', on)
    card.addEventListener('pointerleave', off)
    return () => {
      card.removeEventListener('pointerenter', on)
      card.removeEventListener('pointerdown', on)
      card.removeEventListener('pointerleave', off)
    }
  }, [])

  useEffect(() => {
    const field = videoRef.current?.closest('.project-fisheye-field')
    const onMotion = (event: Event) => {
      const moving = (event as CustomEvent<boolean>).detail
      setFieldMoving(moving)
      // A touch carries no hover to end it: panning away hands the video back to focus.
      if (moving) setWanted(false)
    }
    // The hold is for the page under a sheet; cards inside the All Projects sheet itself keep playing.
    const onHold = (event: Event) => setHeld((event as CustomEvent<boolean>).detail && !videoRef.current?.closest('.all-projects'))
    field?.addEventListener('fisheye-motion', onMotion)
    window.addEventListener('landing-hold', onHold)
    return () => {
      field?.removeEventListener('fisheye-motion', onMotion)
      window.removeEventListener('landing-hold', onHold)
    }
  }, [])

  useEffect(() => {
    const video = videoRef.current
    const context = edgeRef.current?.getContext('2d')
    if (!video || !context) return
    const canvas = context.canvas
    const baked = perfOn('bakedVideoEdge')
    let frame = 0
    let box = { width: 1, height: 1 }
    let mask: HTMLCanvasElement | null = null
    const sizer = new ResizeObserver(([entry]) => {
      box = { width: entry.contentRect.width || 1, height: entry.contentRect.height || 1 }
      mask = null
    })
    if (baked) sizer.observe(canvas)

    let drawnAt = -Infinity
    const draw = () => {
      // Copying a video frame into the canvas costs ~1 ms on the main thread; under the 10px blur 15 fps reads the same.
      const now = performance.now()
      if (now - drawnAt < 60) {
        frame = video.requestVideoFrameCallback(draw)
        return
      }
      drawnAt = now
      if (!baked) {
        // 64px wide is plenty under a 10px blur; the canvas keeps the video's ratio so object-fit crops alike.
        if (video.videoWidth && canvas.height !== Math.round((64 * video.videoHeight) / video.videoWidth)) {
          canvas.width = 64
          canvas.height = Math.round((64 * video.videoHeight) / video.videoWidth)
        }
        context.drawImage(video, 0, 0, canvas.width, canvas.height)
      } else if (video.videoWidth) {
        // Baked: the canvas takes the card's own shape, so the CSS blur and edge mask can be drawn
        // into it once per frame instead of being composited every frame the card moves.
        const width = 96
        const height = Math.max(1, Math.round((width * box.height) / box.width))
        if (!mask || canvas.width !== width || canvas.height !== height) {
          canvas.width = width
          canvas.height = height
          mask = edgeMask(width, height)
        }
        const scale = Math.max(box.width / video.videoWidth, box.height / video.videoHeight)
        const sw = box.width / scale
        const sh = box.height / scale
        context.clearRect(0, 0, width, height)
        context.filter = `blur(${(10 * width) / box.width}px)`
        context.drawImage(video, (video.videoWidth - sw) / 2, (video.videoHeight - sh) / 2, sw, sh, 0, 0, width, height)
        context.filter = 'none'
        context.globalCompositeOperation = 'destination-in'
        context.drawImage(mask, 0, 0)
        context.globalCompositeOperation = 'source-over'
      }
      frame = video.requestVideoFrameCallback(draw)
    }
    video.addEventListener('loadeddata', draw, { once: true })
    // Until the video has a frame, the edge blurs the poster, so the border is there from the start.
    const still = new Image()
    still.onload = () => {
      if (video.readyState >= 2 || !baked) return
      const width = 96
      const height = Math.max(1, Math.round((width * box.height) / box.width))
      canvas.width = width
      canvas.height = height
      mask = edgeMask(width, height)
      const scale = Math.max(box.width / still.width, box.height / still.height)
      const sw = box.width / scale
      const sh = box.height / scale
      context.filter = `blur(${(10 * width) / box.width}px)`
      context.drawImage(still, (still.width - sw) / 2, (still.height - sh) / 2, sw, sh, 0, 0, width, height)
      context.filter = 'none'
      context.globalCompositeOperation = 'destination-in'
      context.drawImage(mask, 0, 0)
      context.globalCompositeOperation = 'source-over'
    }
    requestAnimationFrame(() => (still.src = video.poster))
    return () => {
      sizer.disconnect()
      video.removeEventListener('loadeddata', draw)
      video.cancelVideoFrameCallback(frame)
    }
  }, [])

  return (
    <span className="project-card-media is-fill is-video">
      {/* Decorative: the card's own title says what it is. */}
      <video ref={videoRef} className="is-sharp" src={src} poster={poster} muted loop playsInline preload={preload} aria-hidden="true" />
      {/* Masked to the edges for the blurred border; Chrome ignores masks on backdrop-filter here. */}
      <canvas ref={edgeRef} className="is-edge" width={0} height={0} aria-hidden="true" />
    </span>
  )
}

/**
 * The edge mask the CSS draws (two linear ramps, full at the edge and gone 24% in,
 * added together), as alpha in a canvas the size of the edge canvas.
 */
function edgeMask(width: number, height: number) {
  const ramp = (t: number) => (t < 0.24 ? 1 - t / 0.24 : t > 0.76 ? (t - 0.76) / 0.24 : 0)
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  const context = canvas.getContext('2d')!
  const image = context.createImageData(width, height)
  for (let y = 0; y < height; y += 1) {
    const b = ramp((y + 0.5) / height)
    for (let x = 0; x < width; x += 1) {
      const a = ramp((x + 0.5) / width)
      image.data[(y * width + x) * 4 + 3] = Math.round((a + b - a * b) * 255)
    }
  }
  context.putImageData(image, 0, 0)
  return canvas
}

function ProjectCardMedia({ card, covered = false }: { card: LandingCardContent; covered?: boolean }) {
  if (card.videoSrc) return <ProjectCardVideo src={card.videoSrc} covered={covered} />

  if (card.imageFrame && card.imageSrc) {
    return (
      <span className="project-card-media is-fill">
        <img
          src={card.imageSrc}
          alt={card.imageAlt ?? ''}
          loading="lazy"
          decoding="async"
          style={{
            left: card.imageFrame.left,
            top: card.imageFrame.top,
            width: card.imageFrame.width,
            height: card.imageFrame.height,
            borderRadius: card.imageRadius,
          }}
        />
      </span>
    )
  }

  if (!card.mediaSlot || !card.mediaHeight) {
    return null
  }

  return (
    <span
      className="project-card-media"
      data-media-slot={card.mediaSlot}
      style={{ height: card.mediaHeight }}
    >
      {card.imageSrc ? (
        <img src={card.imageSrc} alt={card.imageAlt ?? ''} />
      ) : null}
    </span>
  )
}

/*
  Tools logos fly in from above the viewport (Butter-style void entry), then
  settle into the grid. Flight clones live in a page-level layer so travel is
  visible above the Tools card; in-grid faces stay opacity 0 until landing.
  Timing matches the homepage card entrance (soft decelerate + short stagger).
  The clones' targets are viewport coordinates measured at take-off, so they
  are only valid while the grid stays put: if the page pans (wheel, drag,
  keys) or resizes mid-flight, the flight is dropped and the real logos fade
  in where the grid actually is.
*/
const toolEnterDurationMs = 1250
const toolEnterStaggerMs = 55
const toolEnterBaseDelayMs = 40
const toolEnterEasing = 'cubic-bezier(0.16, 1, 0.3, 1)'
const toolInterruptFadeMs = 160
const toolMoveTolerancePx = 1

function settleToolMotions(root: HTMLElement) {
  root
    .querySelectorAll<HTMLElement>('[data-tool-motion]')
    .forEach((el) => el.classList.add('is-settled'))
}

function ToolGrid({ tools }: { tools: readonly LandingTool[] }) {
  const rootRef = useRef<HTMLDivElement>(null)
  const [entered, setEntered] = useState(false)

  useEffect(() => {
    const root = rootRef.current
    if (!root || entered) return

    if (window.matchMedia(reducedMotionQuery).matches) {
      setEntered(true)
      settleToolMotions(root)
      return
    }

    const page = root.closest<HTMLElement>('.landing-page')
    const target =
      root.closest<HTMLElement>('.project-card-tools-shipped') ?? root
    let done = false
    let observer: IntersectionObserver | null = null
    let mo: MutationObserver | null = null

    const play = () => {
      if (done) return
      done = true
      setEntered(true)
      observer?.disconnect()
      mo?.disconnect()
    }

    const watch = () => {
      observer = new IntersectionObserver(
        ([entry]) => {
          if (entry.isIntersecting) play()
        },
        { threshold: 0.2, rootMargin: '0px 0px -8% 0px' },
      )
      observer.observe(target)
    }

    // Page-load swoop moves cards through the viewport — wait until it settles.
    if (page?.classList.contains('is-entrance-pending')) {
      mo = new MutationObserver(() => {
        if (!page.classList.contains('is-entrance-done')) return
        mo?.disconnect()
        watch()
      })
      mo.observe(page, { attributes: true, attributeFilter: ['class'] })
    } else {
      watch()
    }

    return () => {
      observer?.disconnect()
      mo?.disconnect()
    }
  }, [entered])

  useLayoutEffect(() => {
    const root = rootRef.current
    if (!root || !entered) return

    const motions = Array.from(
      root.querySelectorAll<HTMLElement>('[data-tool-motion]'),
    )
    const faces = Array.from(
      root.querySelectorAll<HTMLElement>('.tool-tile-face'),
    )
    if (motions.length === 0 || faces.length === 0) {
      settleToolMotions(root)
      return
    }

    if (window.matchMedia(reducedMotionQuery).matches) {
      settleToolMotions(root)
      return
    }

    let cancelled = false
    let layer: HTMLDivElement | null = null
    const animations: Animation[] = []
    const failSafe = window.setTimeout(() => {
      if (cancelled) return
      stopWatching()
      settleToolMotions(root)
      layer?.remove()
      layer = null
    }, toolEnterDurationMs + toolEnterBaseDelayMs + faces.length * toolEnterStaggerMs + 400)

    try {
      layer = document.createElement('div')
      layer.className = 'tool-flight-layer'
      layer.setAttribute('aria-hidden', 'true')
      document.body.appendChild(layer)

      // Read every logo's box before adding any clone: reading after each append forced a layout per logo.
      const rects = faces.map((face) => face.getBoundingClientRect())
      for (let index = 0; index < faces.length; index += 1) {
        const face = faces[index]
        const rect = rects[index]!
        if (rect.width < 1 || rect.height < 1) continue

        const clone = face.cloneNode(true) as HTMLElement
        clone.classList.add('tool-flight-item')
        clone.style.left = `${rect.left}px`
        clone.style.top = `${rect.top}px`
        clone.style.width = `${rect.width}px`
        clone.style.height = `${rect.height}px`
        // Start fully above the viewport — long travel through open page space.
        const startY = -rect.top - rect.height - 32
        layer.appendChild(clone)

        animations.push(
          clone.animate(
            [
              { transform: `translate3d(0, ${startY}px, 0)` },
              { transform: 'translate3d(0, 0, 0)' },
            ],
            {
              duration: toolEnterDurationMs,
              delay: toolEnterBaseDelayMs + index * toolEnterStaggerMs,
              easing: toolEnterEasing,
              fill: 'both',
            },
          ),
        )
      }

      if (animations.length === 0) {
        settleToolMotions(root)
        layer.remove()
        layer = null
        window.clearTimeout(failSafe)
        return
      }
    } catch {
      settleToolMotions(root)
      layer?.remove()
      layer = null
      window.clearTimeout(failSafe)
      return
    }

    // Watch the grid's on-screen origin for the length of the flight.
    const takeOff = root.getBoundingClientRect()
    let finished = false

    const stopWatching = () => {
      finished = true
      window.removeEventListener('fisheye-motion', interrupt, true)
      window.removeEventListener('wheel', checkMoved)
      window.removeEventListener('keydown', checkMoved)
      window.removeEventListener('pointermove', checkMoved)
      window.removeEventListener('resize', interrupt)
    }

    // The grid moved under the clones: drop the flight and show the real
    // logos in place with a short crossfade instead of a detached landing.
    const interrupt = () => {
      if (finished || cancelled) return
      stopWatching()
      window.clearTimeout(failSafe)
      settleToolMotions(root)
      const flight = layer
      layer = null
      if (!flight) return
      for (const motion of root.querySelectorAll<HTMLElement>('[data-tool-motion]')) {
        motion.animate([{ opacity: 0 }, { opacity: 1 }], {
          duration: toolInterruptFadeMs,
          easing: 'ease-out',
        })
      }
      flight
        .animate([{ opacity: 1 }, { opacity: 0 }], {
          duration: toolInterruptFadeMs,
          easing: 'ease-out',
          fill: 'forwards',
        })
        .finished.catch(() => undefined)
        .then(() => flight.remove())
    }

    function checkMoved() {
      if (finished || cancelled) return
      const now = root!.getBoundingClientRect()
      if (
        Math.abs(now.left - takeOff.left) > toolMoveTolerancePx ||
        Math.abs(now.top - takeOff.top) > toolMoveTolerancePx ||
        Math.abs(now.width - takeOff.width) > toolMoveTolerancePx
      ) {
        interrupt()
      }
    }

    // The board announces every move (drag, wheel, keys, glide), so no per-frame layout reads:
    // polling the grid's position every frame cost up to 15ms a frame during the flight (20 Dec).
    // Input events still check (the phone lens follows the finger without moving the board),
    // but only when something happens, never every frame.
    window.addEventListener('fisheye-motion', interrupt, true)
    window.addEventListener('wheel', checkMoved, { passive: true })
    window.addEventListener('keydown', checkMoved)
    window.addEventListener('pointermove', checkMoved, { passive: true })
    window.addEventListener('resize', interrupt)

    void Promise.all(
      animations.map((anim) => anim.finished.catch(() => undefined)),
    ).then(() => {
      window.clearTimeout(failSafe)
      if (cancelled || finished) return
      stopWatching()
      settleToolMotions(root)
      layer?.remove()
      layer = null
    })

    return () => {
      cancelled = true
      stopWatching()
      window.clearTimeout(failSafe)
      for (const anim of animations) anim.cancel()
      layer?.remove()
      layer = null
    }
  }, [entered])

  return (
    <div
      ref={rootRef}
      className={entered ? 'tool-enter is-in' : 'tool-enter'}
    >
      <ul className="tool-grid">
        {tools.map((tool, index) => (
          <li key={`${tool.name}-${index}`} className="tool-tile">
            <span className="tool-tile-motion" data-tool-motion="">
              <span className="tool-tile-face">
                {tool.logoSrc ? (
                  <img
                    className={
                      tool.preserveColor ? 'tool-logo is-color' : 'tool-logo'
                    }
                    src={tool.logoSrc}
                    alt={tool.name}
                    width={55}
                    height={55}
                  />
                ) : (
                  <span className="tool-name">{tool.name}</span>
                )}
              </span>
            </span>
          </li>
        ))}
      </ul>
    </div>
  )
}

/** Showcase cards get the same glass shape icon as every other card; the id picks a steady shape. */
const SHOWCASE_SHAPES = ['star', 'heart', 'twinkle', 'sparkle', 'flower', 'pinwheel', 'compass', 'ring', 'dots'] as const
const showcaseShape = (id: string) => SHOWCASE_SHAPES[[...id].reduce((h, c) => h + c.charCodeAt(0), 0) % SHOWCASE_SHAPES.length]

function ProjectCardHeader({ card }: { card: LandingCardContent }) {
  if (card.imageFrame || card.showcaseTone) {
    const light = card.showcaseTone === 'light'
    return (
      <span className="project-card-header is-overlay">
        <span className="project-card-copy">
          <span
            className={
              light
                ? 'project-card-label is-display is-on-light'
                : 'project-card-label is-display'
            }
          >
            <CardIcon name={card.icon ?? showcaseShape(card.id)} />
            <span className="project-card-title">{card.label}</span>
          </span>
          {card.summary ? <p className="project-card-summary">{card.summary}</p> : null}
        </span>
        {/* On a light showcase the badge sits on white, so it takes the light look. */}
        {card.status ? <ShippedBadge onMedia={!light}>{card.status}</ShippedBadge> : null}
      </span>
    )
  }

  return (
    <span className="project-card-header">
      <span className="project-card-label">
        <CardIcon name={card.icon ?? showcaseShape(card.id)} />
        {card.label}
      </span>
      {card.status ? <ShippedBadge>{card.status}</ShippedBadge> : null}
    </span>
  )
}

/** Keyword pills scrolling along the card's bottom edge; the second copy only closes the loop. */
function ProjectCardBadges({ badges }: { badges: readonly string[] }) {
  return (
    <span className="project-card-badges">
      <span className="project-card-badges-track">
        {[0, 1].map((copy) => (
          <span key={copy} className="project-card-badges-set" aria-hidden={copy === 1 || undefined}>
            {badges.map((badge) => (
              <span key={badge} className="project-card-badge">{badge}</span>
            ))}
          </span>
        ))}
      </span>
    </span>
  )
}

function projectIdFromHref(href: string): ProjectId | null {
  return projectFromHash(`#${href.replace(/^\//, '')}`)
}

/* Real code for the Building in Code text wall, coloured like an IDE. */
const designSnippets = [
  `import { useState } from 'react'

export function ProjectCard({ title, tags }) {
  const [open, setOpen] = useState(false)

  return (
    <article className="card" onClick={() => setOpen(!open)}>
      <h3>{title}</h3>
      {open && (
        <ul>
          {tags.map((tag) => (
            <li key={tag}>{tag}</li>
          ))}
        </ul>
      )}
    </article>
  )
}`,
  `.card {
  display: grid;
  gap: 12px;
  padding: 14px;
  border-radius: 18px;
  background: var(--glass);
  backdrop-filter: blur(25px);
}

.card:hover {
  transform: translateY(-2px);
  transition: transform 200ms ease;
}

@media (max-width: 760px) {
  .card { padding: 10px; }
}`,
  `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Abhishek Kashid</title>
    <link rel="stylesheet" href="/styles.css" />
  </head>
  <body>
    <main id="main">
      <section class="hero">
        <h1>Design, Code & AI Workflows.</h1>
        <a href="/work" class="button">View work</a>
      </section>
    </main>
    <script type="module" src="/main.js"></script>
  </body>
</html>`,
  `// Ship the build once the checks pass
async function deploy(project) {
  const checks = await runChecks(project)
  if (checks.some((check) => !check.passed)) {
    throw new Error('Fix the failing checks first')
  }

  const build = await bundle({ minify: true, target: 'es2022' })
  const url = await upload(build, { region: 'ap-south-1' })

  console.log(\`Live at \${url}\`)
  return { url, size: build.size, time: Date.now() }
}

deploy({ name: 'portfolio', branch: 'main' })`,
]

/* Power Platform: Power Fx and an MCP tool, from the kind of apps and agents on this site. */
const powerSnippets = [
  `// Overdue tasks for the signed-in user (delegable)
ClearCollect(
  colOverdue,
  Filter(
    Tasks,
    Owner.Email = User().Email,
    'Due Date' < Today(),
    Status <> "Done"
  )
);
Notify(
  CountRows(colOverdue) & " tasks overdue",
  NotificationType.Warning
)`,
  `// Approve the selected requests in one batch
Patch(
  Requests,
  ForAll(
    Filter(galRequests.AllItems, chkSelect.Value),
    {
      ID: ID,
      Status: "Approved",
      'Approved By': User().FullName
    }
  )
)`,
  `// A tool the Copilot agent can call through MCP
server.tool(
  'get_order_status',
  { orderId: z.string() },
  async ({ orderId }) => {
    const order = await erp.orders.get(orderId)
    return {
      status: order.status,
      eta: order.eta,
    }
  }
)`,
  `{
  "trigger": "When a claim is submitted",
  "actions": {
    "Read_invoice": {
      "type": "AI Builder",
      "model": "Invoice processing"
    },
    "Route_approval": {
      "type": "Condition",
      "if": "total is over the limit",
      "then": "Two approvers",
      "else": "One approver"
    }
  }
}`,
]

/* RELEX: the data work behind the rollout, as SQL and Python. */
const relexSnippets = [
  `-- Carry sales history across to the new SKU codes
INSERT INTO sales_history (sku, store, day, units)
SELECT map.new_sku, h.store, h.day, h.units
FROM sales_history h
JOIN sku_recode map
  ON map.old_sku = h.sku;`,
  `-- Flag last summer's promotions in the history
UPDATE sales_history h
SET promo_flag = 1
FROM promotions p
WHERE p.sku = h.sku
  AND h.day BETWEEN p.start_day AND p.end_day;`,
  `# Weekly KPI review: forecast accuracy and bias
def forecast_kpis(df):
    error = (df.forecast - df.sales).abs().sum()
    accuracy = 1 - error / df.sales.sum()
    bias = (df.forecast - df.sales).sum() / df.sales.sum()
    return {'accuracy': round(accuracy, 3),
            'bias': round(bias, 3)}`,
  `# Auto-order: within 30% of normal goes out,
# everything else goes to a planner
def route(proposal, normal):
    if abs(proposal - normal) <= 0.3 * normal:
        return 'auto-order'
    return 'planner review'`,
]

const wallSnippets = domainKey === 'relex' ? relexSnippets : domainKey === 'power-apps' ? powerSnippets : designSnippets

type WallToken = { text: string; kind?: string }

const wallKeyword = /^(?:import|export|from|const|let|function|return|async|await|if|throw|new)$/

const wallTokenPattern =
  /(\/\/.*$|--\s.*$|#\s.*$|'[^']*'|"[^"]*"|`[^`]*`|[{}()[\]]|<\/?[\w-]+|(?<!=)\/?>|\b(?:import|export|from|const|let|function|return|async|await|if|throw|new)\b|\b\d+(?:px|ms)?\b)/g

/** Splits a snippet into coloured tokens; bracket colour follows nesting depth across lines, as editors do. */
function wallTokens(snippet: string): WallToken[][] {
  let depth = 0
  return snippet.split('\n').map((line) =>
    line.split(wallTokenPattern).filter(Boolean).map((text) => {
      if (/^[{([]$/.test(text)) return { text, kind: `bracket-${depth++ % 3}` }
      if (/^[})\]]$/.test(text)) return { text, kind: `bracket-${--depth % 3}` }
      if (/^(\/\/|--\s|#\s)/.test(text)) return { text, kind: 'comment' }
      if (/^['"`]/.test(text)) return { text, kind: 'string' }
      if (/^<\/?[\w-]|^\/?>$/.test(text)) return { text, kind: 'tag' }
      if (/^\d/.test(text)) return { text, kind: 'number' }
      if (wallKeyword.test(text)) return { text, kind: 'keyword' }
      return { text }
    }),
  )
}

const wallSnippetTokens = wallSnippets.map(wallTokens)
// Waves: one ripple every wallWaveEveryMs, travelling from the centre past the corners in wallWaveMs.
const wallWaveEveryMs = 2000
const wallWaveMs = 1400
/** How far the front travels, in card half-widths: past the corners (about 1.41) plus the band. */
const wallWaveReach = 1.6
/** Width of the scrambling, glowing band at the wave front. */
const wallWaveBand = 0.22
/** Every snippet gets this many waves; the first decrypts it into place from the centre. */
const wallWavesPerSnippet = 4
const wallTickMs = 50
/** Chance per tick that a settled character flickers to a random glyph. */
const wallShimmer = 0.008
const wallGlyphs = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz0123456789+/=:.'

function wallGlyph() {
  return wallGlyphs[Math.floor(Math.random() * wallGlyphs.length)]
}

/**
 * One character as the wave passes. `distance` is how far it sits from the card's
 * centre (1 = the edge). Ahead of the front it shows its code, or nothing while a
 * new snippet decrypts; in the band it scrambles; behind it the code settles.
 */
function wallChar(char: string, distance: number, front: number, decrypting: boolean, shimmer: number) {
  if (char === ' ') return char
  if (distance > front) return decrypting ? ' ' : char
  if (distance > front - wallWaveBand) return wallGlyph()
  return Math.random() < shimmer ? wallGlyph() : char
}

/**
 * Text wall after reflect.app's hero: code that ripples. Waves start at the centre;
 * where the front passes, characters scramble and tokens glow, then settle back.
 * Text is written straight to the DOM on a timer (no React render per tick) and
 * pauses while the card is off-screen. Decorative, so hidden from screen readers.
 */
let wallMetrics: { viewW: number; width: number; height: number; charWidth: number } | null = null

function TextWall() {
  const rootRef = useRef<HTMLSpanElement>(null)
  const [snippet, setSnippet] = useState(() => Math.floor(Math.random() * wallSnippetTokens.length))
  const lines = wallSnippetTokens[snippet]
  // A few tokens stay lit between waves, picked again for each snippet.
  const glowing = useMemo(
    () => lines.map((line) => line.map((token) => /\S/.test(token.text) && Math.random() < 0.06)),
    [lines],
  )

  useEffect(() => {
    const root = rootRef.current
    if (!root) return
    // [layer][line][token] elements, so every layer gets the same text.
    const layers = [...root.querySelectorAll('.project-card-text-wall-layer')].map((layer) =>
      [...layer.children].map((line) => [...line.children] as HTMLElement[]),
    )

    // Each character's distance from the card's centre, in half-widths and half-heights,
    // so the wave front is an ellipse that matches the card. offset* ignores fisheye scaling.
    // Every copy of the card is the same size at one window width, so measure once per width:
    // measuring on each copy's mount forced two layouts mid-pan.
    if (wallMetrics?.viewW !== window.innerWidth) {
      const probe = document.createElement('span')
      probe.textContent = 'M'.repeat(20)
      root.querySelector('.project-card-text-wall-layer')?.append(probe)
      wallMetrics = { viewW: window.innerWidth, width: root.offsetWidth, height: root.offsetHeight, charWidth: probe.offsetWidth / 20 || 6 }
      probe.remove()
    }
    const { width, height, charWidth } = wallMetrics
    const lineHeight = 16
    const padding = 14
    const top = (height - lines.length * lineHeight) / 2
    const distances = lines.map((line, row) => {
      let column = 0
      return line.map((token) => {
        const out = Array.from(token.text, (_, i) => {
          const x = padding + (column + i + 0.5) * charWidth
          const y = top + (row + 0.5) * lineHeight
          return Math.hypot((x - width / 2) / (width / 2), (y - height / 2) / (height / 2))
        })
        column += token.text.length
        return out
      })
    })

    const paint = (front: number, decrypting: boolean, shimmer: number) => {
      lines.forEach((line, row) => {
        line.forEach((token, index) => {
          const near = distances[row][index]
          let text = ''
          let inWave = false
          for (let i = 0; i < token.text.length; i += 1) {
            const char = token.text[i]
            if (char !== ' ' && near[i] <= front && near[i] > front - wallWaveBand) inWave = true
            text += wallChar(char, near[i], front, decrypting, shimmer)
          }
          // Only the sharp layer animates; the blurred edge copy keeps the finished code, since
          // re-blurring it on every tick cost more than the whole rest of the card.
          const element = layers[0][row][index]
          if (element.textContent !== text) element.textContent = text
          element.classList.toggle('is-wave', inWave)
        })
      })
    }

    // Low-power devices get the finished code at rest, like reduced motion.
    if (isLowPower() || window.matchMedia(reducedMotionQuery).matches) {
      paint(Infinity, false, 0)
      return
    }

    let visible = true
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting
    })
    observer.observe(root)

    const begin = performance.now()
    const timer = window.setInterval(() => {
      const elapsed = performance.now() - begin
      const wave = Math.floor(elapsed / wallWaveEveryMs)
      if (wave >= wallWavesPerSnippet) {
        window.clearInterval(timer)
        setSnippet((current) => (current + 1) % wallSnippetTokens.length)
        return
      }
      // Off screen, or the field is panning: repainting every glyph would cost the pan its frames.
      if (!visible || root.closest('[data-moving], [data-hold]')) return
      // Adaptive quality switched this visit to calmer cards: settle on the finished code.
      if (isLowPower()) {
        window.clearInterval(timer)
        paint(Infinity, false, 0)
        return
      }
      const front = ((elapsed - wave * wallWaveEveryMs) / wallWaveMs) * wallWaveReach
      paint(front, wave === 0, wallShimmer)
    }, wallTickMs)

    return () => {
      window.clearInterval(timer)
      observer.disconnect()
    }
  }, [lines])

  return (
    <span ref={rootRef} className="project-card-text-wall" aria-hidden="true">
      {['is-sharp', 'is-soft'].map((layer) => (
        <span key={layer} className={`project-card-text-wall-layer ${layer}`}>
          {lines.map((line, index) => (
            <span key={`${snippet}-${index}`}>
              {line.length === 0 ? ' ' : null}
              {line.map((token, at) => (
                <i
                  key={at}
                  className={[token.kind ? `is-${token.kind}` : '', glowing[index][at] ? 'is-glow' : ''].filter(Boolean).join(' ') || undefined}
                >
                  {layer === 'is-sharp' ? token.text.replace(/\S/g, ' ') : token.text}
                </i>
              ))}
            </span>
          ))}
        </span>
      ))}
    </span>
  )
}

/*
  Node graph behind "Designing AI Product", after reflect.app's "connected" card:
  the centre pops in, lines draw out to each tool, and the tools pop in with their
  labels, on a 468-wide canvas whose y runs 0–100 (% of the space between header and title, so the graph sits centred there). Delays follow the reference; the
  nodes fan out above the title so every label has room. The centre is an AI blob.
*/
const aiGraphCentre = { x: 234, y: 64, rgb: '164, 121, 255' }
const aiGraphTools = [
  { name: 'Claude', x: 104, y: 40, rgb: '217, 119, 87', node: '0.25s', line: '0.5s', flow: '2.5s', logo: '/landing/tools/claude.webp' },
  { name: 'ChatGPT', x: 290, y: 16, rgb: '16, 163, 127', node: '1s', line: '1s', flow: '3.1s', logo: '/landing/tools/chatgpt.webp' },
  { name: 'Gemini', x: 364, y: 40, rgb: '66, 133, 244', node: '1.5s', line: '1.2s', flow: '3.7s', logo: null },
] as const

/** Gemini's four-point sparkle, drawn here since the project has no Gemini logo file. */
function GeminiMark({ id }: { id: string }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <defs>
        <linearGradient id={id} x1="2" y1="22" x2="22" y2="2" gradientUnits="userSpaceOnUse">
          <stop stopColor="#4285f4" />
          <stop offset="0.55" stopColor="#9b72cb" />
          <stop offset="1" stopColor="#d96570" />
        </linearGradient>
      </defs>
      <path d="M12 2c.6 5.4 4.6 9.4 10 10-5.4.6-9.4 4.6-10 10-.6-5.4-4.6-9.4-10-10 5.4-.6 9.4-4.6 10-10Z" fill={`url(#${id})`} />
    </svg>
  )
}

function AiGraph() {
  const rootRef = useRef<HTMLSpanElement>(null)
  const id = useId()

  // Plays each time the card comes into view, like the reference's on-scroll build.
  useEffect(() => {
    const root = rootRef.current
    if (!root) return
    if (window.matchMedia(reducedMotionQuery).matches) {
      root.classList.add('is-playing')
      return
    }
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.intersectionRatio >= 0.5) root.classList.add('is-playing')
        // Calmer cards build once: replaying the pop-ins mid-scroll repainted every frame.
        else if (!entry.isIntersecting && !isLowPower()) root.classList.remove('is-playing')
      },
      { threshold: [0, 0.5] },
    )
    observer.observe(root)
    return () => observer.disconnect()
  }, [])

  const at = (x: number, y: number) => ({ left: `${(x / 468) * 100}%`, top: `${y}%` })

  return (
    <span ref={rootRef} className="ai-graph" aria-hidden="true">
      <svg className="ai-graph-lines" viewBox="0 0 468 100" preserveAspectRatio="none">
        <defs>
          {aiGraphTools.map((tool) => (
            <linearGradient
              key={tool.name}
              id={`${id}-${tool.name}`}
              x1={tool.x}
              y1={tool.y}
              x2={aiGraphCentre.x}
              y2={aiGraphCentre.y}
              gradientUnits="userSpaceOnUse"
            >
              <stop stopColor={`rgb(${tool.rgb})`} />
              <stop offset="1" stopColor={`rgb(${aiGraphCentre.rgb})`} />
            </linearGradient>
          ))}
        </defs>
        {aiGraphTools.map((tool) => {
          const mid = aiGraphCentre.x + (tool.x - aiGraphCentre.x) / 2
          const d = `M${aiGraphCentre.x} ${aiGraphCentre.y}C${mid} ${aiGraphCentre.y} ${mid} ${tool.y} ${tool.x} ${tool.y}`
          return (
            <g key={tool.name}>
              <path d={d} pathLength={1} stroke={`url(#${id}-${tool.name})`} style={{ animationDelay: tool.line }} />
              {/* A bright pulse running from the tool into the orb, on repeat once the line has drawn. */}
              <path
                className="ai-graph-flow"
                d={d}
                pathLength={1}
                stroke={`url(#${id}-${tool.name})`}
                style={{ color: `rgb(${tool.rgb})`, animationDelay: tool.flow }}
              />
            </g>
          )
        })}
      </svg>
      <span
        className="ai-graph-node is-centre"
        style={{ ...at(aiGraphCentre.x, aiGraphCentre.y), '--rgb': aiGraphCentre.rgb, '--delay': '0s' } as CSSProperties}
      >
        <span className="ai-graph-node-inner">
          <span className="ai-graph-blob" />
        </span>
      </span>
      {aiGraphTools.map((tool) => (
        <span
          key={tool.name}
          className="ai-graph-node"
          style={{ ...at(tool.x, tool.y), '--rgb': tool.rgb, '--delay': tool.node } as CSSProperties}
        >
          <span className="ai-graph-node-inner">
            {tool.logo ? <img src={tool.logo} alt="" /> : <GeminiMark id={`${id}-gemini-mark`} />}
          </span>
          <span className="ai-graph-label">{tool.name}</span>
        </span>
      ))}
    </span>
  )
}

const MORPH_EVERY_MS = 7000 // each slot changes every 7s (user: 9s stayed too long), the slots apart
const MORPH_OUT_MS = 560
// The new card starts once the old one has mostly gone, so the two never pass through each other.
const MORPH_IN_DELAY_MS = 460
const MORPH_IN_MS = 1100

// The board tells everyone when it moves; no slot starts a change mid-drag.
let boardMoving = false
if (typeof window !== 'undefined') window.addEventListener('fisheye-motion', (e) => { boardMoving = (e as CustomEvent<boolean>).detail }, true)

/**
 * Morph (user's vote, 19 Dec), now with the page's opening swoop (user, 19 Dec): the old card flies out
 * past the nearest screen edge and the next one flies in from there, the same move and easing as the entrance.
 * The slot keeps its size, so no other card moves; the swoop rides inside the tile, so a drag carries it along.
 */
function MorphProjectCard({ slot, slots, pool, ...rest }: { slot: number; slots: number; pool: readonly ProjectCardKey[] } & Omit<Parameters<typeof ProjectCard>[0], 'card'>) {
  const [index, setIndex] = useState(slot)
  const [previous, setPrevious] = useState<number | null>(null)
  const indexRef = useRef(slot)
  const ref = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (window.matchMedia(reducedMotionQuery).matches) return
    let timer = 0
    const tick = () => {
      const el = ref.current
      const busy =
        document.hidden ||
        boardMoving ||
        !el?.closest('.is-entrance-done') ||
        // Phones keep :hover on the last-tapped card, which would freeze it.
        (el.matches(':hover') && window.matchMedia('(hover: hover)').matches) ||
        document.querySelector('.project-drawer, dialog[open]') !== null
      if (!busy) {
        const r = el!.getBoundingClientRect()
        const seen = r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight
        if (seen) setPrevious(indexRef.current)
        indexRef.current = (indexRef.current + slots) % pool.length
        setIndex(indexRef.current)
      }
      timer = window.setTimeout(tick, MORPH_EVERY_MS)
    }
    timer = window.setTimeout(tick, 4000 + slot * (MORPH_EVERY_MS / 3))
    return () => window.clearTimeout(timer)
  }, [pool.length, slot, slots])
  useLayoutEffect(() => {
    const el = ref.current
    if (previous === null || !el) return
    const r = el.getBoundingClientRect()
    const narrow = innerWidth < 768
    let [ox, oy] = entranceOffset(r, innerWidth / 2, innerHeight / 2, narrow ? 0.55 : entranceOffsetFactor,
      narrow ? Math.min(innerWidth, innerHeight) * 0.55 : Math.max(innerWidth, innerHeight) * 0.7, narrow ? 96 : 160)
    // Phones: the column is dead centre, so cards leave and arrive from alternating sides, like the entrance.
    if (narrow && Math.abs(r.left + r.width / 2 - innerWidth / 2) < r.width / 4) [ox, oy] = [(slot % 2 ? 1 : -1) * innerWidth * 0.6, oy * 0.3]
    // A curve, not a diagonal (user, 20 Dec): sideways and vertical travel run as separate animations
    // (`transform` and `translate` compose) with different easings, so the path bends; scale gives depth,
    // a small tilt that settles gives it personality.
    const tilt = (ox >= 0 ? 1 : -1) * 7
    const outEl = el.querySelector<HTMLElement>('.morph-slot-out')
    const inEl = el.querySelector<HTMLElement>('.morph-slot-in')
    const outOpts = { duration: MORPH_OUT_MS, fill: 'both' } as const
    const inOpts = { duration: MORPH_IN_MS, delay: MORPH_IN_DELAY_MS, fill: 'backwards' } as const
    const anims = [
      // Leaving: sinks back first, then sweeps sideways — an arc away.
      outEl?.animate([{ translate: '0 0' }, { translate: `0 ${oy * 0.45}px` }], { ...outOpts, easing: 'cubic-bezier(0.2, 0.6, 0.4, 1)' }),
      outEl?.animate([{ transform: 'none' }, { transform: `translateX(${ox * 0.45}px) rotate(${tilt * 0.6}deg)` }], { ...outOpts, easing: 'cubic-bezier(0.75, 0, 0.9, 0.35)' }),
      outEl?.animate([{ scale: '1', opacity: 1 }, { opacity: 0.15, offset: 0.7 }, { scale: '0.92', opacity: 0 }], { ...outOpts, easing: 'ease-in' }),
      // Arriving: sweeps in sideways fast, drops into place later — an arc in, with a soft overshoot on scale.
      inEl?.animate([{ transform: `translateX(${ox}px) rotate(${tilt}deg)` }, { transform: 'none' }], { ...inOpts, easing: 'cubic-bezier(0.16, 1, 0.3, 1)' }),
      inEl?.animate([{ translate: `0 ${oy}px` }, { translate: '0 0' }], { ...inOpts, easing: 'cubic-bezier(0.55, 0, 0.25, 1)' }),
      inEl?.animate([{ scale: '0.9', opacity: 0 }, { opacity: 1, offset: 0.35 }, { scale: '1.015', offset: 0.7 }, { scale: '1', opacity: 1 }], { ...inOpts, easing: 'ease-out' }),
    ]
    const done = window.setTimeout(() => setPrevious(null), MORPH_IN_DELAY_MS + MORPH_IN_MS)
    return () => {
      window.clearTimeout(done)
      for (const anim of anims) anim?.cancel()
    }
  }, [previous, slot])
  return (
    <div ref={ref} className="morph-slot">
      {/* Keyed by pool index, so the leaving card keeps its DOM (and playing video) and only changes role;
          re-creating it for the exit doubled the work of every swap. The new card comes after, so nothing moves. */}
      {(previous === null ? [index] : [previous, index]).map((i) =>
        i === index ? (
          <div className="morph-slot-in" key={i}>
            <ProjectCard card={landingCards[pool[i]!]} {...rest} />
          </div>
        ) : (
          <div className="morph-slot-out" aria-hidden="true" key={i}>
            <ProjectCard card={landingCards[pool[i]!]} />
          </div>
        ),
      )}
    </div>
  )
}

function ProjectCard({
  card,
  activeProject,
  onOpenProject,
}: {
  card: LandingCardContent
  activeProject?: ProjectId | null
  onOpenProject?: (id: ProjectId, opener: HTMLAnchorElement) => void
}) {
  const projectId = card.href ? projectIdFromHref(card.href) : null
  const showcase = Boolean(card.imageFrame || card.showcaseTone)
  const showcaseTone = card.showcaseTone ?? (showcase ? 'dark' : undefined)
  const className = [
    'project-card',
    `project-card-${card.id}`,
    card.href ? 'project-card-link' : '',
    card.statement ? 'project-card-statement-layout' : '',
    showcase ? 'is-showcase' : '',
    showcaseTone ? `is-showcase-${showcaseTone}` : '',
  ]
    .filter(Boolean)
    .join(' ')

  const style = !showcase && card.height ? { height: card.height } : undefined
  const surfaceClass = showcase
    ? showcaseTone === 'light'
      ? 'project-card-surface is-media is-light'
      : 'project-card-surface is-media is-dark'
    : card.surfacePadding === 14
      ? 'project-card-surface is-spacious'
      : 'project-card-surface'

  const openProject = (event: MouseEvent<HTMLAnchorElement>) => {
    if (!projectId || !onOpenProject) return
    if (
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      event.button !== 0
    ) {
      return
    }
    event.preventDefault()
    onOpenProject(projectId, event.currentTarget)
  }

  const body = (
    <span className={surfaceClass}>
      {card.textWall ? <TextWall /> : null}
      {card.aiGraph ? <AiGraph /> : null}
      <ProjectCardHeader card={card} />
      {card.statement ? (
        <p className="project-card-statement">{card.statement}</p>
      ) : card.tools ? (
        <ToolGrid tools={card.tools} />
      ) : (
        <ProjectCardMedia card={card} covered={Boolean(activeProject)} />
      )}
      {card.badges ? <ProjectCardBadges badges={card.badges} /> : null}
      {card.href ? <span className="visually-hidden">{cursorLabel}</span> : null}
    </span>
  )

  return (
    <HoverCard
      className={className}
      href={card.href}
      style={style}
      ariaExpanded={projectId ? activeProject === projectId : undefined}
      ariaControls={projectId ? 'project-drawer' : undefined}
      onClick={projectId ? openProject : undefined}
    >
      {body}
    </HoverCard>
  )
}

/** Slim card under the projects (Figma 352-825); its button opens the All Projects sheet. */
function AllProjectsCard({ onOpen }: { onOpen: (opener: HTMLElement) => void }) {
  return (
    <HoverCard className="project-card all-projects-card">
      <span className="all-projects-flow is-stroke" aria-hidden="true" />
      <span className="all-projects-flow is-glow" aria-hidden="true" />
      <span className="project-card-surface all-projects-card-surface">
        <span className="all-projects-card-title">{allProjectsContent.title}</span>
        <button
          type="button"
          className="all-projects-card-action"
          aria-haspopup="dialog"
          onClick={(event) => onOpen(event.currentTarget)}
        >
          {allProjectsContent.action}
        </button>
      </span>
    </HoverCard>
  )
}

/** Plays the sheet's slide-down before closing; with reduced motion there is nothing to wait on. */
function closeSheet(dialog: HTMLDialogElement | null) {
  if (!dialog) return
  dialog.classList.add('is-closing')
  void Promise.allSettled(dialog.getAnimations().map((animation) => animation.finished)).then(() => dialog.close())
}

/** Full-screen sheet of every project, filtered by category tab and type chip (Figma 352-843). */
function AllProjectsDialog({
  opener,
  onClose,
  onOpenProject,
}: {
  opener: HTMLElement
  onClose: () => void
  onOpenProject: (id: ProjectId, opener: HTMLElement) => void
}) {
  const dialogRef = useRef<HTMLDialogElement>(null)
  const closeRef = useRef<HTMLButtonElement>(null)
  const [categoryIndex, setCategoryIndex] = useState(0)
  const [filterIndex, setFilterIndex] = useState(0)
  const category = allProjectsContent.categories[categoryIndex]
  const filter = category.filters[filterIndex]

  // Not modal: like the project drawer, the nav and chat stay on top, and useSheetKeys keeps focus in scope.
  useEffect(() => {
    dialogRef.current?.show()
    closeRef.current?.focus({ preventScroll: true })
  }, [])
  const requestClose = useCallback(() => closeSheet(dialogRef.current), [])
  useSheetKeys(dialogRef, requestClose)

  return (
    <dialog
      ref={dialogRef}
      // Shares How I Work's sheet classes: same padding, tabs on the controls row, same tab buttons.
      className="sheet-dialog how-i-work all-projects"
      aria-labelledby="all-projects-title"
      onClose={() => {
        if (opener.isConnected) opener.focus({ preventScroll: true })
        onClose()
      }}
    >
      <DrawerTools closeLabel="Close All Projects" onClose={requestClose} closeRef={closeRef} />
      <div className="how-i-work-shell">
        <h2 id="all-projects-title" className="visually-hidden">
          {allProjectsContent.title}
        </h2>
        <div className="how-i-work-tabs" role="group" aria-label="Project category">
          {allProjectsContent.categories.map((item, index) => (
            <button
              key={item.label}
              type="button"
              className="how-i-work-tab"
              aria-pressed={index === categoryIndex}
              onClick={() => {
                setCategoryIndex(index)
                setFilterIndex(0)
              }}
            >
              {item.label}
            </button>
          ))}
        </div>
        {category.filters.length > 0 ? (
          <div className="how-i-work-tabs all-projects-filters" role="group" aria-label="Project type">
            {category.filters.map((item, index) => (
              <button
                key={item.label}
                type="button"
                className="how-i-work-tab"
                aria-pressed={index === filterIndex}
                onClick={() => setFilterIndex(index)}
              >
                {item.label}
              </button>
            ))}
          </div>
        ) : null}
        <div key={`${categoryIndex}-${filterIndex}`} className="all-projects-grid" aria-live="polite">
          {filter ? (
            filter.projects.map((key) => (
              <ProjectCard
                key={key}
                card={landingCards[key]}
                onOpenProject={(id) => {
                  // The project sheet slides over this one, so it closes without its own slide.
                  dialogRef.current?.close()
                  onOpenProject(id, opener)
                }}
              />
            ))
          ) : (
            <p className="all-projects-empty">{allProjectsContent.empty}</p>
          )}
        </div>
      </div>
    </dialog>
  )
}

/** The hero's roles, first word italic as in the Figma frame. Built once, so the cycle never restarts. */
const heroRoles = heroContent.roles.map(([lead, rest]) => (
  <>
    <span className="hero-role-design">{lead}</span> <span className="hero-role-engineer">{rest}</span>
  </>
))

/** "Currently at" with the current and past employer: beside the role on desktop, under the summary on phones. */
function CurrentlyAt() {
  return (
    <p className="hero-current">
      {heroContent.current.label}
      <span className="hero-current-badge is-now">{heroContent.current.now}</span>
      <span className="hero-current-badge is-past">{heroContent.current.past}</span>
    </p>
  )
}

function HeroIntroduction() {
  return (
    <header className="hero-introduction" data-repel="">
      <div className="hero-heading-block">
        <h1 className="hero-headline">{heroContent.headline}</h1>
        <div className="hero-role-row">
          <p className="hero-role">
            <TextCycle items={heroRoles} />
          </p>
          <CurrentlyAt />
        </div>
      </div>
      <p className="hero-summary">{heroContent.summary}</p>
    </header>
  )
}

/**
 * Hero text for assistive tech; the visible
 * copies live inside the aria-hidden fisheye field.
 */
function AccessibleHero() {
  return (
    <header>
      <h1 className="visually-hidden">{heroContent.headline}</h1>
      <p className="visually-hidden">
        {heroContent.roles.map((role) => role.join(' ')).join(', ')}.{' '}
        {heroContent.current.label} {heroContent.current.now}, {heroContent.current.past}.{' '}
        {heroContent.summary}
      </p>
    </header>
  )
}

/**
 * Figma "Portfolio 2026", node 2-14 (Desktop 1440 × 1313): card rects in
 * design px, relative to the content frame at gutters 35 / 34. Item numbers
 * follow the field's child order (0 is the hero). The left group and the
 * case-study column loop vertically on their own heights.
 */
const fisheyeLayout: FisheyeLayout = {
  rowInsetX: 0,
  width: 1370,
  gutterX: 35,
  gutterY: 34,
  minScale: 0.85,
  maxScale: 1.2,
  strips: [
    {
      height: 1372,
      items: [
        { item: 0, x: 0, y: 0, w: 584, h: 188 }, // the hero text's own height, so Design Strategy sits one gap below it (heights: user's Figma file, 27 Dec)
        { item: 1, x: 0, y: 212, w: 584, h: 297 },
        { item: 2, x: 0, y: 533, w: 281, h: 317 }, // 20 taller so the left column still ends level with the middle one
        { item: 3, x: 303, y: 533, w: 281, h: 317 },
        { item: 4, x: 608, y: 0, w: 315, h: 351 },
        { item: 5, x: 608, y: 375, w: 315, h: 255 }, // Tools: tall enough for 6px-gap squares at the widest scale (user, 20 Dec)
        { item: 6, x: 608, y: 654, w: 315, h: 196 }, // Storytelling + Play gives Tools those 46px; the column still ends level with the left one, at 850
        { item: 7, x: 0, y: 874, w: 449.5, h: 243 },
        { item: 8, x: 473.5, y: 874, w: 449.5, h: 243 },
        { item: 9, x: 0, y: 1141, w: 923, h: 231 },
      ],
    },
    {
      // Projects column: Quik, Agentic AI, Power Apps + CRM, then View All. The rest live in the All Projects sheet.
      height: 1204,
      items: [
        { item: 10, x: 947, y: 0, w: 423, h: 360 },
        { item: 11, x: 947, y: 384, w: 423, h: 360 },
        { item: 12, x: 947, y: 768, w: 423, h: 360 },
        { item: 13, x: 947, y: 1152, w: 423, h: 52 }, // All Projects
      ],
    },
  ],
}

/**
 * Phone sheet, drawn at 393px. One 361px column, centred with 16px each side
 * and an 8px gap so both neighbours peek in equally, in the exact top-to-bottom
 * order of Figma node 92-2, repeated across the sheet with each repeat shifted
 * vertically, so every column reads in that order. Rows start 61px down so the
 * first clears the nav, yet the loop seam stays 18px. Design Strategy isn't in
 * the frame; it sits last so it never interrupts the Figma sequence. Agentic AI
 * and Quik aren't either; they join the other projects.
 */
const phoneFisheyeLayout: FisheyeLayout = {
  viewWidth: 393,
  rowInsetX: 16,
  staggerColumns: true,
  width: 369,
  gutterX: 0,
  gutterY: 9,
  minScale: 0.8,
  maxScale: 1.45,
  strips: [
    {
      height: 3587,
      items: [
        { item: 0, x: 16, y: 61, w: 361, h: 220 }, // 1 Hero, with Currently at under the summary; About Me 22px below it
        { item: 1, x: 16, y: 303, w: 361, h: 303 }, // 2 About Me
        { item: 2, x: 16, y: 624, w: 361, h: 323 }, // 3 Quik assistant
        { item: 3, x: 16, y: 965, w: 361, h: 323 }, // 4 Agentic AI
        { item: 4, x: 16, y: 1306, w: 361, h: 323 }, // 5 Power Apps + CRM
        { item: 13, x: 16, y: 1647, w: 361, h: 44 }, // All Projects
        { item: 5, x: 16, y: 1709, w: 361, h: 243 }, // Tools: tall enough for 6px-gap squares across a 430px phone (user, 20 Dec)
        { item: 6, x: 16, y: 1970, w: 361, h: 158 }, // Building in Code
        { item: 7, x: 16, y: 2146, w: 361, h: 158 }, // Designing AI Product
        { item: 8, x: 16, y: 2322, w: 361, h: 158 }, // Storytelling + Play
        { item: 9, x: 16, y: 2498, w: 361, h: 306 }, // Testimonial
        { item: 10, x: 16, y: 2822, w: 361, h: 182 }, // Current
        { item: 11, x: 16, y: 3022, w: 361, h: 204 }, // Music: small turntable beside controls
        { item: 12, x: 16, y: 3244, w: 361, h: 282 }, // Design Strategy: wheel only
      ],
    },
  ],
}

/**
 * The project column (user's vote, 19 Dec: "Morph"). On the main site its 3 slots stay put and take turns
 * changing to the next case study, from every case study shuffled on each visit (MorphProjectCard).
 * Domain sites keep their own 1 to 3 cards from src/portfolio.ts, still.
 */
const caseStudyCards = (Object.keys(landingCards) as ProjectCardKey[]).filter((key) => {
  const card = landingCards[key] as LandingCardContent
  return Boolean(card.videoSrc && card.href?.startsWith('/case-study'))
})
const shuffled = <T,>(list: readonly T[]) => {
  const out = [...list]
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[out[i], out[j]] = [out[j]!, out[i]!]
  }
  return out
}
const designCards = new Set(
  allProjectsContent.categories.find((category) => category.label === 'Product Design / UI UX')?.filters.flatMap((filter) => filter.projects) ?? [],
)
// Domain sites morph too (user, 19 Dec): their own cards first, then the rest of their All Projects.
const siteCards = new Set(allProjectsContent.categories.flatMap((category) => category.filters.flatMap((filter) => filter.projects)))
const morphPool: readonly ProjectCardKey[] =
  portfolioKey === 'master'
    ? // Design projects only on the main site (user, 20 Dec): no RELEX or Power Apps cards in the column.
      shuffled(caseStudyCards.filter((key) => designCards.has(key)))
    : [
        ...portfolio.projects,
        ...shuffled(
          (Object.keys(landingCards) as ProjectCardKey[]).filter(
            (key) => siteCards.has(key) && !portfolio.projects.includes(key) && (landingCards[key] as LandingCardContent).href?.startsWith('/case-study'),
          ),
        ),
      ]
const projectSlots: readonly ProjectCardKey[] = portfolioKey === 'master' ? morphPool.slice(0, 3) : portfolio.projects
const morphColumn = morphPool.length > projectSlots.length
const phoneSlots = projectSlots
const slotCount = projectSlots.length
/** Desktop: the right-hand strip holds the projects 384px apart, then View All; it loops on its own height. */
const desktopLayout: FisheyeLayout = (() => {
  const [left, projects] = fisheyeLayout.strips
  const first = projects!.items[0]!
  const allProjects = projects!.items.find((rect) => rect.item === 13)!
  return {
    ...fisheyeLayout,
    strips: [
      left!,
      {
        height: slotCount * 384 + allProjects.h,
        items: [
          ...projectSlots.map((_, i) => ({ ...first, item: 10 + i, y: i * 384 })),
          { ...allProjects, item: 10 + slotCount, y: slotCount * 384 },
        ],
      },
    ],
  }
})()
/** Phone: the 3 Figma project slots (items 2 to 4, 341px apart) become slotCount slots; everything after moves along. */
const phoneLayout: FisheyeLayout = (() => {
  const strip = phoneFisheyeLayout.strips[0]!
  const slot = strip.items.find((rect) => rect.item === 2)!
  const step = 341
  const count = phoneSlots.length
  const shift = (count - 3) * step
  const after = strip.items.filter((rect) => rect.item >= 5)
  return {
    ...phoneFisheyeLayout,
    strips: [
      {
        height: strip.height + shift,
        items: [
          ...strip.items.filter((rect) => rect.item < 2),
          ...phoneSlots.map((_, i) => ({ ...slot, item: 2 + i, y: slot.y + i * step })),
          ...after.map((rect) => ({ ...rect, item: rect.item + count - 3, y: rect.y + shift })),
        ],
      },
    ],
  }
})()

const badgeSize = 96
const finePointerQuery = '(hover: hover) and (pointer: fine)'
const reducedMotionQuery = '(prefers-reduced-motion: reduce)'
const followStiffness = 800
const followDamping = 35
const fadeStiffness = 500
const fadeDamping = 30

function stepSpring(
  value: number,
  velocity: number,
  target: number,
  stiffness: number,
  damping: number,
  dt: number,
) {
  const acceleration = stiffness * (target - value) - damping * velocity
  return [value + (velocity + acceleration * dt) * dt, velocity + acceleration * dt] as const
}

function ProjectPointerBadge() {
  const badgeRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const badge = badgeRef.current
    if (!badge) return

    const finePointer = window.matchMedia(finePointerQuery)
    const reducedMotion = window.matchMedia(reducedMotionQuery)
    if (!finePointer.matches) return

    const half = badgeSize / 2
    const edge = 10
    let x = -100
    let y = -100
    let velocityX = 0
    let velocityY = 0
    let opacity = 0
    let velocityOpacity = 0
    let scale = 0.8
    let velocityScale = 0
    let targetX = -100
    let targetY = -100
    let shown = false
    let frame = 0
    let last = performance.now()

    const clampToViewport = (clientX: number, clientY: number) => ({
      x: Math.min(window.innerWidth - half - edge, Math.max(half + edge, clientX)),
      y: Math.min(window.innerHeight - half - edge, Math.max(half + edge, clientY)),
    })

    const cardFrom = (target: EventTarget | null) =>
      target instanceof Element
        ? target.closest<HTMLElement>('.project-card-link')
        : null

    const paint = (now: number) => {
      const dt = Math.min(0.032, (now - last) / 1000)
      last = now
      const targetOpacity = shown ? 1 : 0
      const targetScale = shown ? 1 : 0.8

      if (reducedMotion.matches) {
        x = targetX
        y = targetY
        opacity = targetOpacity
        scale = targetScale
        velocityX = 0
        velocityY = 0
        velocityOpacity = 0
        velocityScale = 0
      } else {
        ;[x, velocityX] = stepSpring(x, velocityX, targetX, followStiffness, followDamping, dt)
        ;[y, velocityY] = stepSpring(y, velocityY, targetY, followStiffness, followDamping, dt)
        ;[opacity, velocityOpacity] = stepSpring(
          opacity,
          velocityOpacity,
          targetOpacity,
          fadeStiffness,
          fadeDamping,
          dt,
        )
        ;[scale, velocityScale] = stepSpring(
          scale,
          velocityScale,
          targetScale,
          fadeStiffness,
          fadeDamping,
          dt,
        )
      }

      // Fully faded out, it only needs to wait under the pointer: jump there and skip the writes.
      if (!shown && opacity <= 0.01 && Math.abs(velocityOpacity) < 0.01) {
        x = targetX
        y = targetY
        velocityX = 0
        velocityY = 0
        if (badge.style.opacity !== '0') badge.style.opacity = '0'
        frame = 0
        return
      }
      badge.style.opacity = String(Math.max(0, Math.min(1, opacity)))
      badge.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%) scale(${scale})`

      const settled =
        Math.hypot(x - targetX, y - targetY) < 0.4 &&
        Math.abs(opacity - targetOpacity) < 0.01 &&
        Math.abs(scale - targetScale) < 0.01 &&
        Math.hypot(velocityX, velocityY) < 0.4
      frame = settled ? 0 : requestAnimationFrame(paint)
    }

    const ensureFrame = () => {
      if (!frame) {
        last = performance.now()
        frame = requestAnimationFrame(paint)
      }
    }

    const place = (clientX: number, clientY: number) => {
      const next = clampToViewport(clientX, clientY)
      targetX = next.x
      targetY = next.y
      ensureFrame()
    }

    const revealAt = (clientX: number, clientY: number) => {
      const wasHidden = !shown
      shown = true
      place(clientX, clientY)
      if (wasHidden && Math.hypot(targetX - x, targetY - y) > 48) {
        x = targetX
        y = targetY
        velocityX = 0
        velocityY = 0
        badge.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%) scale(${scale})`
      }
    }

    const onPointerMove = (event: PointerEvent) => {
      if (event.pointerType === 'touch' || !finePointer.matches) return
      const card = cardFrom(event.target)
      if (card && !shown) {
        revealAt(event.clientX, event.clientY)
        return
      }
      shown = Boolean(card)
      place(event.clientX, event.clientY)
    }

    const onPointerOut = (event: PointerEvent) => {
      if (event.pointerType === 'touch') return
      const card = cardFrom(event.target)
      if (!card || cardFrom(event.relatedTarget)) return
      if (card.matches(':focus-visible')) return
      shown = false
      ensureFrame()
    }

    // Keyboard users reach projects through the fisheye field's link list
    // (the panned tiles are out of tab order); point the badge at the
    // matching card that is on screen, the nearest one to the centre.
    const onScreenCardFor = (link: Element) => {
      const href = link.getAttribute('href')
      if (!href || !link.closest('.project-fisheye-links')) return null
      let best: HTMLElement | null = null
      let bestDistance = Infinity
      document
        .querySelectorAll<HTMLElement>('.project-card-link')
        .forEach((candidate) => {
          if (candidate.getAttribute('href') !== href) return
          const rect = candidate.getBoundingClientRect()
          const x = rect.left + rect.width / 2
          const y = rect.top + rect.height / 2
          if (x < 0 || y < 0 || x > window.innerWidth || y > window.innerHeight) return
          const distance = Math.hypot(
            x - window.innerWidth / 2,
            y - window.innerHeight / 2,
          )
          if (distance < bestDistance) {
            best = candidate
            bestDistance = distance
          }
        })
      return best as HTMLElement | null
    }

    const onFocusIn = (event: FocusEvent) => {
      const target = event.target
      if (!(target instanceof Element) || !target.matches(':focus-visible')) return
      const card = cardFrom(target) ?? onScreenCardFor(target)
      if (!card) return
      const rect = card.getBoundingClientRect()
      revealAt(rect.left + rect.width / 2, rect.top + rect.height / 2)
    }

    const onFocusOut = (event: FocusEvent) => {
      const next = event.relatedTarget
      if (
        cardFrom(next) ||
        (next instanceof Element && next.closest('.project-fisheye-links'))
      ) {
        return
      }
      shown = Boolean(document.querySelector('.project-card-link:hover'))
      ensureFrame()
    }

    window.addEventListener('pointermove', onPointerMove)
    window.addEventListener('pointerout', onPointerOut)
    window.addEventListener('focusin', onFocusIn)
    window.addEventListener('focusout', onFocusOut)

    return () => {
      if (frame) cancelAnimationFrame(frame)
      window.removeEventListener('pointermove', onPointerMove)
      window.removeEventListener('pointerout', onPointerOut)
      window.removeEventListener('focusin', onFocusIn)
      window.removeEventListener('focusout', onFocusOut)
    }
  }, [])

  return createPortal(
    <div ref={badgeRef} className="view-project-badge" aria-hidden="true">
      <span className="view-project-badge-label">
        <span>View</span>
        <span>project</span>
      </span>
    </div>,
    document.body,
  )
}

/*
  dousanmiao.com entrance (from their bundle):
  ox/oy = (cardCenter - viewportCenter) * 0.6
  soft decelerate; delay = 0.25s + index * 0.04s
  Animates the fisheye field's [data-entrance] layers only: the tile above
  keeps the lens transform and the card below keeps hover/repel, so the three
  transforms never overwrite each other.
*/
const entranceOffsetFactor = 0.6
const entranceBaseDelayMs = 250
const entranceStaggerMs = 40
const entranceDurationMs = 1150
const entranceEasing = 'cubic-bezier(0.16, 1, 0.3, 1)'

function entranceOffset(
  rect: DOMRect,
  cx: number,
  cy: number,
  factor: number,
  maxTravel: number,
  minTravel: number,
) {
  const dx = rect.left + rect.width / 2 - cx
  const dy = rect.top + rect.height / 2 - cy
  let ox = dx * factor
  let oy = dy * factor
  const mag = Math.hypot(ox, oy)
  if (mag > maxTravel && mag > 0) {
    const scale = maxTravel / mag
    ox *= scale
    oy *= scale
  } else if (mag < minTravel) {
    const dir = Math.hypot(dx, dy) || 1
    ox = (dx / dir) * minTravel
    oy = (dy / dir) * minTravel
  }
  return [ox, oy] as const
}

/** Cards render hidden behind this class until the swoop starts. */
const entrancePendingOnLoad = () =>
  !window.matchMedia(reducedMotionQuery).matches

function useCardEntrance(
  rootRef: RefObject<HTMLElement | null>,
  onDone: () => void,
) {
  // A passive effect runs after the fisheye field has painted its tiles, so
  // every card is measured at its real (lens-warped) Figma position.
  useEffect(() => {
    const root = rootRef.current
    if (!root) return

    const runEntrance = () => {
      const stage = root.closest<HTMLElement>('.landing-stage')
      const reducedMotion = window.matchMedia(reducedMotionQuery)
      const viewW = window.innerWidth
      const viewH = window.innerHeight
      // Only cards on screen at load swoop; off-screen copies just appear.
      const seen = new Map<Element, DOMRect>()
      const tiles = Array.from(
        root.querySelectorAll<HTMLElement>('[data-entrance]'),
      ).filter((el) => {
        // Off-screen field tiles are skipped (content-visibility: hidden): measuring one forced its whole layout.
        if (el.closest<HTMLElement>('.project-fisheye-tile')?.style.contentVisibility === 'hidden') return false
        const rect = el.getBoundingClientRect()
        seen.set(el, rect)
        return (
          rect.right > 0 && rect.bottom > 0 && rect.left < viewW && rect.top < viewH
        )
      })

      const markDone = () => {
        root.classList.remove('is-entrance-pending')
        root.classList.add('is-entrance-done')
        stage?.classList.remove('is-entrance-pending')
        onDone()
      }

      // Windows "Animation effects" off → prefers-reduced-motion: reduce → skip swoop.
      if (reducedMotion.matches || tiles.length === 0) {
        markDone()
        return
      }

      const cx = viewW / 2
      const cy = viewH / 2
      const narrow = window.innerWidth < 768
      const factor = narrow ? 0.55 : entranceOffsetFactor
      const maxTravel = narrow
        ? Math.min(window.innerWidth, window.innerHeight) * 0.55
        : Math.max(window.innerWidth, window.innerHeight) * 0.7
      const minTravel = narrow ? 96 : 160

      root.classList.remove('is-entrance-done')
      root.classList.add('is-entrance-pending')
      stage?.classList.add('is-entrance-pending')

      // Read every card's box before starting any animation: measuring after each animate() forced a full style
      // pass per card, and froze the page for most of a second as the intro handed over.
      // The boxes from the visibility check: the pending classes don't move anything, and measuring again after
      // them forced a second whole-page style pass right as the intro handed over (phone trace, 22 Dec).
      const rects = tiles.map((el) => seen.get(el)!)
      // Gathered first, then cancelled: each getAnimations() after a cancel() forced a restyle (13 a load).
      for (const anim of tiles.flatMap((el) => el.getAnimations())) anim.cancel()
      const animations: Animation[] = tiles.map((el, index) => {
        const rect = rects[index]!
        let [ox, oy] = entranceOffset(rect, cx, cy, factor, maxTravel, minTravel)
        // Phones: the main column sits dead centre, so it would only rise and fall. Its cards come in from alternating sides, like desktop.
        if (narrow && Math.abs(rect.left + rect.width / 2 - cx) < rect.width / 4) ox = (index % 2 ? 1 : -1) * viewW * 0.6
        return el.animate(
          [
            { transform: `translate3d(${ox}px, ${oy}px, 0)`, opacity: 0 },
            { transform: 'translate3d(0px, 0px, 0)', opacity: 1 },
          ],
          {
            duration: entranceDurationMs,
            delay: entranceBaseDelayMs + index * entranceStaggerMs,
            easing: entranceEasing,
            fill: 'both',
          },
        )
      })

      let cancelled = false
      const finish = () => {
        if (cancelled) return
        cancelled = true
        window.clearTimeout(failsafe)
        // Final keyframe is identity, so cancelling lands exactly in place.
        for (const anim of animations) anim.cancel()
        markDone()
      }
      // Never leave cards hidden if an animation stalls (e.g. a hidden tab).
      const failsafe = window.setTimeout(
        finish,
        entranceBaseDelayMs +
          tiles.length * entranceStaggerMs +
          entranceDurationMs +
          800,
      )
      void Promise.all(
        animations.map((anim) => anim.finished.catch(() => undefined)),
      ).then(finish)

      return () => {
        // Strict Mode remount: cancel and let the next run replay from hidden
        // (the pending class keeps the final layout from flashing early).
        cancelled = true
        window.clearTimeout(failsafe)
        for (const anim of animations) anim.cancel()
      }
    }

    // The entry terminal is the loading screen; the cards start swooping once it lets the page through.
    let stopEntrance: (() => void) | undefined
    let disposed = false
    void gatePassed.then(() => {
      if (!disposed) stopEntrance = runEntrance()
    })
    return () => {
      disposed = true
      stopEntrance?.()
    }
  }, [rootRef, onDone])
}

function useTileHover(rootRef: RefObject<HTMLElement | null>) {
  useEffect(() => {
    const root = rootRef.current
    if (!root) {
      return
    }

    const finePointer = window.matchMedia(finePointerQuery)
    const reducedMotion = window.matchMedia(reducedMotionQuery)
    let pointerTile: HTMLElement | null = null
    let focusTile: HTMLElement | null = null
    let activeTile: HTMLElement | null = null

    const tileOf = (node: EventTarget | null) =>
      node instanceof Element
        ? node.closest<HTMLElement>('[data-hover-tile]')
        : null

    const centerOf = (tile: HTMLElement) => {
      const rect = tile.getBoundingClientRect()
      return [rect.left + rect.width / 2, rect.top + rect.height / 2]
    }

    const clearRepel = () => {
      root.querySelectorAll<HTMLElement>('[data-repel]').forEach((tile) => {
        tile.style.removeProperty('--repel-x')
        tile.style.removeProperty('--repel-y')
      })
    }

    const sync = () => {
      const next = focusTile ?? pointerTile
      if (next === activeTile) {
        return
      }
      activeTile?.classList.remove('is-tile-active')
      activeTile = next

      // Prefer CSS transitions driven by custom props — never React state per move.
      // Skip decorative repel/scale work when the OS asks for reduced motion.
      if (reducedMotion.matches) {
        clearRepel()
        next?.classList.add('is-tile-active')
        return
      }

      next?.classList.add('is-tile-active')
      // Once per frame, however many tiles the pointer crossed: measuring and moving every tile
      // on each crossing cost 10-30ms per event (perf sweep, 20 Dec).
      if (!repelFrame) repelFrame = requestAnimationFrame(repel)
    }

    let repelFrame = 0
    const setRepel = (tile: HTMLElement, x: string, y: string) => {
      if (tile.style.getPropertyValue('--repel-x') === x && tile.style.getPropertyValue('--repel-y') === y) return
      tile.style.setProperty('--repel-x', x)
      tile.style.setProperty('--repel-y', y)
    }
    const repel = () => {
      repelFrame = 0
      const next = activeTile
      const tiles = [...root.querySelectorAll<HTMLElement>('[data-repel]')]
      const origin = next ? centerOf(next) : null
      // Every read before any write: interleaving them forced a layout per tile.
      const rects = origin ? tiles.map((tile) => tile.getBoundingClientRect()) : []
      const width = window.innerWidth
      const height = window.innerHeight

      tiles.forEach((tile, index) => {
        if (!origin || !next || tile.contains(next)) {
          setRepel(tile, '', '')
          return
        }
        const rect = rects[index]
        // Off-screen copies stay put: nobody sees them move, and each one cost a restyle.
        if (rect.right < 0 || rect.bottom < 0 || rect.left > width || rect.top > height) {
          setRepel(tile, '', '')
          return
        }
        const dx = rect.left + rect.width / 2 - origin[0]
        const dy = rect.top + rect.height / 2 - origin[1]
        const distance = Math.hypot(dx, dy)
        if (!distance) {
          return
        }
        const push = Math.min(5000 / distance, 30)
        setRepel(tile, `${((dx / distance) * push).toFixed(1)}px`, `${((dy / distance) * push).toFixed(1)}px`)
      })
    }

    const onPointerOver = (event: PointerEvent) => {
      // A held button means a pan: tiles slide under the cursor, and repelling them each time cost layouts.
      if (event.pointerType === 'touch' || !finePointer.matches || event.buttons !== 0) {
        return
      }
      pointerTile = tileOf(event.target)
      sync()
    }

    const onPointerOut = (event: PointerEvent) => {
      // Same rule as pointerover: during a pan every tile slides out from under the cursor, and
      // re-repelling then measured all 36 tiles and restyled them, 15-27ms per tile crossed (perf sweep, 20 Dec).
      if (event.pointerType === 'touch' || event.buttons !== 0) {
        return
      }
      const next = tileOf(event.relatedTarget)
      if (next !== pointerTile) {
        pointerTile = next
        sync()
      }
    }

    const onFocusIn = (event: FocusEvent) => {
      const target = event.target
      if (target instanceof Element && target.matches(':focus-visible')) {
        focusTile = tileOf(target)
        sync()
      }
    }

    const onFocusOut = () => {
      focusTile = null
      sync()
    }

    const onMotionChange = () => {
      clearRepel()
      activeTile?.classList.remove('is-tile-active')
      activeTile = null
      sync()
    }

    root.addEventListener('pointerover', onPointerOver)
    root.addEventListener('pointerout', onPointerOut)
    root.addEventListener('focusin', onFocusIn)
    root.addEventListener('focusout', onFocusOut)
    reducedMotion.addEventListener('change', onMotionChange)

    return () => {
      root.removeEventListener('pointerover', onPointerOver)
      root.removeEventListener('pointerout', onPointerOut)
      root.removeEventListener('focusin', onFocusIn)
      root.removeEventListener('focusout', onFocusOut)
      reducedMotion.removeEventListener('change', onMotionChange)
      cancelAnimationFrame(repelFrame)
      activeTile?.classList.remove('is-tile-active')
      clearRepel()
    }
  }, [rootRef])
}

function HoverCard({
  className,
  href,
  style,
  tag = 'article',
  ariaExpanded,
  ariaControls,
  onClick,
  children,
}: {
  className: string
  href?: string
  style?: CSSProperties
  tag?: 'article' | 'div'
  ariaExpanded?: boolean
  ariaControls?: string
  onClick?: (event: MouseEvent<HTMLAnchorElement>) => void
  children: ReactNode
}) {
  const surfaceProps = {
    className,
    style,
    'data-hover-tile': '',
    'data-repel': tag === 'div' ? undefined : '',
    children,
  }

  if (href) {
    return (
      <a
        href={href}
        aria-haspopup={onClick ? 'dialog' : undefined}
        aria-expanded={ariaExpanded}
        aria-controls={ariaControls}
        onClick={onClick}
        {...surfaceProps}
      />
    )
  }

  if (tag === 'div') {
    return <div {...surfaceProps} />
  }

  return <article {...surfaceProps} />
}

/*
  Phone layout, Figma "Portfolio 2026" node 92-2 (iPhone 16, 393px): the same
  cards in the Figma order down every column of a two-axis fisheye sheet that
  loops every way, with the menu top-left and the toggle top-right.
*/
const mobileLayoutQuery = '(max-width: 760px)'

function subscribeMobileLayout(onChange: () => void) {
  const query = window.matchMedia(mobileLayoutQuery)
  query.addEventListener('change', onChange)
  return () => query.removeEventListener('change', onChange)
}

function useMobileLayout() {
  return useSyncExternalStore(
    subscribeMobileLayout,
    () => window.matchMedia(mobileLayoutQuery).matches,
  )
}

function MobileHero() {
  return (
    <header className="mobile-hero">
      <div className="mobile-hero-title">
        <h1 className="hero-headline">{heroContent.headline}</h1>{' '}
        <p className="hero-role">
          <TextCycle items={heroRoles} />
        </p>
      </div>
      <p className="hero-summary">{heroContent.summary}</p>
      <CurrentlyAt />
    </header>
  )
}

/** Theme switch in the top-right corner, at every width. */
function CornerThemeToggle() {
  const { theme, toggleTheme } = useTheme()
  const isDark = theme === 'dark'

  return (
    <button
      type="button"
      className="corner-theme-toggle"
      aria-pressed={isDark}
      aria-label={isDark ? 'Dark Mode' : heroContent.themeLabel}
      onClick={toggleTheme}
    >
      <PixelThemeToggle dark={isDark} />
    </button>
  )
}

/** The site's guide: loaded only once the cards have landed. */
const MascotGuide = lazy(() => import('../components/mascot/MascotGuide.tsx'))
/** The terminal intro, once per tab on the home page; he hatches from it. */
const EntryGate = lazy(() => import('../components/mascot/EntryGate.tsx'))

export function LandingPage() {
  const pageRef = useRef<HTMLDivElement>(null)
  const openerRef = useRef<HTMLElement | null>(null)
  const { projectId, open, close } = useProjectDrawer()
  const askStudy = projectId && projectId in askStudies ? (projectId as AskStudy) : null
  // Locks the document scroll (CSS). An html:has() rule did this, but made every card's text change re-check the whole page's styles.
  useLayoutEffect(() => {
    document.documentElement.toggleAttribute('data-fisheye-page', true)
    return () => document.documentElement.removeAttribute('data-fisheye-page')
  }, [])
  const [drawerPresent, setDrawerPresent] = useState(
    () => projectFromHash(window.location.hash) !== null,
  )
  useTileHover(pageRef)
  const [entrancePending] = useState(entrancePendingOnLoad)
  // Held in state so a later className change (crossing the phone breakpoint)
  // can't bring back the hidden entrance state.
  const [entranceDone, setEntranceDone] = useState(false)
  const markEntranceDone = useCallback(() => setEntranceDone(true), [])
  useCardEntrance(pageRef, markEntranceDone)
  const isMobile = useMobileLayout()
  // The intro's steps: the page shows through (cards swoop), then he hatches from its metal, then it's gone.
  const [gate, setGate] = useState<'open' | 'reveal' | 'hatch' | 'done' | 'none'>(() => (gateWanted ? 'open' : 'none'))
  const revealGate = useCallback(() => setGate('reveal'), [])
  const hatchGate = useCallback(() => setGate('hatch'), [])
  const closeGate = useCallback(() => setGate('done'), [])
  const [howIWorkOpener, setHowIWorkOpener] = useState<HTMLElement | null>(null)
  const [allProjectsOpener, setAllProjectsOpener] = useState<HTMLElement | null>(null)
  // The sheets bring their own theme toggle and close, so the page's floating ones step aside.
  const sheetOpen = allProjectsOpener !== null || howIWorkOpener !== null

  // A case study link opens straight into the drawer: the cards under it are built only once it first closes,
  // so phones spend their start-up on the case study. The deep-link skip (index.html) ends then too.
  const [homeReady, setHomeReady] = useState(() => !document.documentElement.dataset.deep)
  useEffect(() => {
    if (projectId) return
    delete document.documentElement.dataset.deep
    setHomeReady(true)
  }, [projectId])

  // A sheet's frosted glass shows the page blurred: its loops and videos hold until it closes.
  useEffect(() => {
    if (!perfOn('holdBehindSheets')) return
    const page = pageRef.current
    if (sheetOpen) page?.setAttribute('data-hold', '')
    else page?.removeAttribute('data-hold')
    window.dispatchEvent(new CustomEvent('landing-hold', { detail: sheetOpen }))
  }, [sheetOpen])

  useEffect(() => {
    if (drawerPresent) return
    const opener = openerRef.current
    openerRef.current = null
    if (opener?.isConnected) {
      opener.focus({ preventScroll: true })
    }
  }, [drawerPresent])

  // Closing a case study goes back where it was opened from (user, 20 Dec): All Projects if from there, else home.
  const fromAllProjects = useRef(false)
  const openProject = (id: ProjectId, opener: HTMLElement) => {
    openerRef.current = opener
    fromAllProjects.current = false
    open(id)
  }
  const openFromAllProjects = (id: ProjectId, opener: HTMLElement) => {
    openProject(id, opener)
    fromAllProjects.current = true
  }

  const closeProject = () => {
    const back = fromAllProjects.current
    fromAllProjects.current = false
    if (back) openerRef.current = null
    close()
    if (back) setAllProjectsOpener(document.querySelector<HTMLElement>('.all-projects-card-action') ?? document.body)
  }

  const fieldLinks = [
    {
      href: landingCards.titleColumnTop.href!,
      label: landingCards.titleColumnTop.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-1', opener),
    },
    {
      href: landingCards.titleColumnMiddle.href!,
      label: landingCards.titleColumnMiddle.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-2', opener),
    },
    {
      href: landingCards.titleColumnBottom.href!,
      label: landingCards.titleColumnBottom.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-3', opener),
    },
    {
      href: landingCards.agenticAi.href,
      label: landingCards.agenticAi.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-4', opener),
    },
    {
      href: landingCards.quikAssistant.href,
      label: landingCards.quikAssistant.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-5', opener),
    },
    {
      href: landingCards.pmApp.href,
      label: landingCards.pmApp.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-6', opener),
    },
    {
      href: landingCards.relexRollout.href,
      label: landingCards.relexRollout.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-7', opener),
    },
    {
      href: landingCards.relexAi.href,
      label: landingCards.relexAi.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-8', opener),
    },
    {
      href: landingCards.relexExceptions.href,
      label: landingCards.relexExceptions.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-9', opener),
    },
    {
      href: landingCards.complexApp.href,
      label: landingCards.complexApp.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-10', opener),
    },
    {
      href: landingCards.claimApp.href,
      label: landingCards.claimApp.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-11', opener),
    },
    {
      href: landingCards.mcpAgent.href,
      label: landingCards.mcpAgent.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-12', opener),
    },
    {
      href: landingCards.erpSync.href,
      label: landingCards.erpSync.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-13', opener),
    },
    {
      href: landingCards.relexWaste.href,
      label: landingCards.relexWaste.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-14', opener),
    },
    {
      href: landingCards.relexSku.href,
      label: landingCards.relexSku.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-15', opener),
    },
    {
      href: landingCards.officeSupply.href,
      label: landingCards.officeSupply.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-16', opener),
    },
    {
      href: landingCards.relexHypercare.href,
      label: landingCards.relexHypercare.label,
      onOpen: (opener: HTMLAnchorElement) => openProject('case-study-17', opener),
    },
  ].filter((link) => shownCaseStudies.has(link.href.slice(1)))


  return (
    <>
      <div className="landing-stage">
        <div
          className={[
            'landing-stage-canvas',
            projectId ? 'is-covered' : drawerPresent ? 'is-revealing' : '',
          ]
            .filter(Boolean)
            .join(' ')}
          inert={drawerPresent || sheetOpen}
        >
      <a className="skip-link" href="#main">
        Skip to content
      </a>
      <div
        ref={pageRef}
        className={[
          'landing-page',
          'is-fisheye-page',
          isMobile ? 'is-mobile-stack' : '',
          entranceDone
            ? 'is-entrance-done'
            : entrancePending
              ? 'is-entrance-pending'
              : '',
        ]
          .filter(Boolean)
          .join(' ')}
      >
        <AccessibleHero />
        {!homeReady ? null : isMobile ? (
        <main
          id={drawerPresent ? undefined : 'main'}
          className="landing-fisheye-main"
        >
          <ProjectFisheyeField
            phone
            aria-label="Portfolio — drag in any direction to explore"
            layout={phoneLayout}
            links={fieldLinks}
          >
            <MobileHero />
            <div id="about">
              <AboutMeCard
                content={aboutMeCard}
                onHowIWork={setHowIWorkOpener}
              />
            </div>
            {phoneSlots.map((key, slot) =>
              morphColumn ? (
                <MorphProjectCard key={slot} slot={slot} slots={slotCount} pool={morphPool} activeProject={projectId} onOpenProject={openProject} />
              ) : (
                <ProjectCard key={slot} card={landingCards[key]} activeProject={projectId} onOpenProject={openProject} />
              ),
            )}
            <ProjectCard card={landingCards.toolsShipped} />
            <ProjectCard card={landingCards.buildingInCode} />
            <ProjectCard card={landingCards.designingAiProduct} />
            <ProjectCard card={landingCards.storytellingPlay} />
            <TestimonialCard />
            <WorkExperienceCard />
            <MusicCard />
            <DesignStrategyCard />
            <AllProjectsCard onOpen={setAllProjectsOpener} />
          </ProjectFisheyeField>
        </main>
        ) : (
        <main
          id={drawerPresent ? undefined : 'main'}
          className="landing-fisheye-main"
        >
          <ProjectFisheyeField
            aria-label="Portfolio — drag to explore"
            layout={desktopLayout}
            links={[
              ...fieldLinks,
              // The card's own button is out of tab order, like every panned tile.
              {
                href: '#about',
                label: howIWorkContent.title,
                onOpen: setHowIWorkOpener,
              },
            ]}
          >
            <div className="fisheye-hero-tile">
              <HeroIntroduction />
            </div>
            <DesignStrategyCard />
            <ProjectCard card={landingCards.buildingInCode} />
            <ProjectCard card={landingCards.designingAiProduct} />
            <div id="about">
              <AboutMeCard
                content={aboutMeCard}
                onHowIWork={setHowIWorkOpener}
              />
            </div>
            <ProjectCard card={landingCards.toolsShipped} />
            <ProjectCard card={landingCards.storytellingPlay} />
            <WorkExperienceCard />
            <MusicCard />
            <TestimonialCard />
            {projectSlots.map((key, slot) =>
              morphColumn ? (
                <MorphProjectCard key={slot} slot={slot} slots={slotCount} pool={morphPool} activeProject={projectId} onOpenProject={openProject} />
              ) : (
                <ProjectCard key={slot} card={landingCards[key]} activeProject={projectId} onOpenProject={openProject} />
              ),
            )}
            <AllProjectsCard onOpen={setAllProjectsOpener} />
          </ProjectFisheyeField>
        </main>
        )}
      </div>
        </div>
      </div>
      <ProjectPointerBadge />
      {!drawerPresent ? <ProgressiveBlur mode="fixed" /> : null}
      {!drawerPresent && !sheetOpen ? <CornerThemeToggle /> : null}
      {!drawerPresent && !sheetOpen ? <VisitorCounter /> : null}
      {!drawerPresent && !sheetOpen ? <><ViewLinks /><SiteSwitch /></> : null}
      {/* Kept mounted once shown (hidden after): unmounting their WebGL canvases froze the page for ~1 s. */}
      {gate !== 'none' ? (
        <Suspense fallback={null}>
          <EntryGate onReveal={revealGate} onHatch={hatchGate} onDone={closeGate} gone={gate === 'done'} />
        </Suspense>
      ) : null}
      {(gate === 'none' ? entranceDone : gate === 'hatch' || gate === 'done') ? (
        <Suspense fallback={null}>
          <MascotGuide fromGate={gate !== 'none'} hidden={sheetOpen} study={drawerPresent} />
        </Suspense>
      ) : null}
      {allProjectsOpener ? (
        <AllProjectsDialog
          opener={allProjectsOpener}
          onClose={() => setAllProjectsOpener(null)}
          onOpenProject={openFromAllProjects}
        />
      ) : null}
      {howIWorkOpener ? (
        <Suspense fallback={null}>
          <HowIWorkDialog
            opener={howIWorkOpener}
            onClose={() => setHowIWorkOpener(null)}
          />
        </Suspense>
      ) : null}
      <AskDock
        // A new key on opening a sheet resets the dock, so the nav button shows rather than the chat bar left over from panning.
        key={howIWorkOpener ? 'how-i-work' : allProjectsOpener ? 'all-projects' : (projectId ?? 'site')}
        study={howIWorkOpener ? 'how-i-work' : askStudy}
        page={howIWorkOpener || askStudy ? undefined : projectId ? projectTitles[projectId] : allProjectsOpener ? null : undefined}
        // Every case study has it; those without their own questions answer from the whole site.
        hidden={false}
      />
      <PortfolioNav
        phone={isMobile && !drawerPresent}
        // From inside a case study, the sheet opens once the study has closed.
        onHowIWork={(opener) => {
          if (drawerPresent) close()
          setHowIWorkOpener(opener)
        }}
        onAllProjects={(opener) => {
          if (drawerPresent) close()
          setAllProjectsOpener(opener)
        }}
      />
      <ProjectDrawer
        projectId={projectId}
        onClose={closeProject}
        onSelect={open}
        onPresenceChange={setDrawerPresent}
      />
    </>
  )
}
