import { useCallback, useEffect, useRef, useState } from 'react'
import { LiquidMetal } from '@paper-design/shaders-react'
import { MASCOT_NAME, cardLines, introLine, outfitLines, projectLines } from './mascotLines.ts'
import './mascot-guide.css'

/**
 * The site's guide (user, 19 Dec 2026, after adamperlis.com's Buddy): a liquid-metal head in the portfolio's
 * green, born from the hero card. When the board settles he flies to a seat beside the card in the middle
 * and says its line, word by word. Tap him for an outfit. Text only for now; voice comes once the lines are final.
 * Loaded lazily after the cards land, so it costs the first load nothing.
 */
const WORD_MS = 230
const SETTLE_MS = 350
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
let born = false
let projectTurn = 0

type Seat = { x: number; y: number; side: 'left' | 'right' | 'below' }

function lineFor(card: Element): string {
  for (const [selector, line] of cardLines) if (card.matches(selector) || card.querySelector(selector)) return line
  const title = card.querySelector('.project-card-title')?.textContent?.trim()
  const line = projectLines[projectTurn++ % projectLines.length]
  return title ? `${title}. ${line}` : line
}

function focusedTile(): HTMLElement | null {
  const cx = innerWidth / 2
  const cy = innerHeight / 2
  const hit = document.elementFromPoint(cx, cy)?.closest<HTMLElement>('[data-fisheye-tile]')
  if (hit) return hit
  let best: HTMLElement | null = null
  let bestD = Infinity
  for (const tile of document.querySelectorAll<HTMLElement>('[data-fisheye-tile]')) {
    const r = tile.getBoundingClientRect()
    if (r.width < 2) continue
    const d = Math.hypot(r.left + r.width / 2 - cx, r.top + r.height / 2 - cy)
    if (d < bestD) [best, bestD] = [tile, d]
  }
  return best
}

const BUBBLE = 292 // bubble width + gap

/** Perched on the card's top-right corner; the bubble goes where there's room for it. */
function seatBeside(rect: DOMRect, size: number): Seat {
  const x = Math.min(Math.max(rect.right - size * 0.6, 12), innerWidth - size - 12)
  const y = Math.min(Math.max(rect.top - size * 0.35, 80), innerHeight - size - 160)
  const side = innerWidth - x - size >= BUBBLE ? 'right' : x >= BUBBLE ? 'left' : 'below'
  return { x, y, side }
}

export default function MascotGuide() {
  const size = innerWidth <= 760 ? 64 : 88
  const [seat, setSeat] = useState<Seat>(() => {
    const hero = document.querySelector('.hero-introduction')?.getBoundingClientRect()
    return hero && !born ? seatBeside(hero, size) : { x: innerWidth - size - 24, y: 96, side: 'left' }
  })
  const [line, setLine] = useState('')
  const [shown, setShown] = useState(0)
  const [moving, setMoving] = useState(false)
  const [outfit, setOutfit] = useState(0)
  const [blink, setBlink] = useState(false)
  const [birth] = useState(() => !born)
  const orbRef = useRef<HTMLButtonElement>(null)
  const eyesRef = useRef<SVGGElement>(null)
  const lastTile = useRef<Element | null>(null)
  const words = line ? line.split(' ') : []
  const talking = shown < words.length

  const say = useCallback((text: string) => {
    setLine(text)
    setShown(reduced() ? text.split(' ').length : 0)
  }, [])

  // Words light up one by one, the way a voiced line would.
  useEffect(() => {
    if (!line || shown >= words.length) return
    const t = window.setTimeout(() => setShown((n) => n + 1), WORD_MS)
    return () => window.clearTimeout(t)
  }, [line, shown, words.length])

  const settle = useCallback(() => {
    const tile = focusedTile()
    if (!tile || tile === lastTile.current) return
    lastTile.current = tile
    setSeat(seatBeside(tile.getBoundingClientRect(), size))
    say(lineFor(tile))
  }, [say, size])

  // Born from the hero card, says hello, then takes his first seat.
  useEffect(() => {
    if (!birth) {
      settle()
      return
    }
    born = true
    say(introLine)
    const t = window.setTimeout(settle, introLine.split(' ').length * WORD_MS + 1400)
    return () => window.clearTimeout(t)
  }, [birth, say, settle])

  // The board says when it moves; he waits for it to settle, then moves seats.
  useEffect(() => {
    const field = document.querySelector('.project-fisheye-field')
    if (!field) return
    let timer = 0
    const onMotion = (event: Event) => {
      const next = (event as CustomEvent<boolean>).detail
      window.clearTimeout(timer)
      if (next) setMoving(true)
      else timer = window.setTimeout(() => {
        setMoving(false)
        settle()
      }, SETTLE_MS)
    }
    field.addEventListener('fisheye-motion', onMotion)
    return () => {
      field.removeEventListener('fisheye-motion', onMotion)
      window.clearTimeout(timer)
    }
  }, [settle])

  // Eyes follow the pointer.
  useEffect(() => {
    let frame = 0
    let px = 0
    let py = 0
    const draw = () => {
      frame = 0
      const orb = orbRef.current?.getBoundingClientRect()
      if (!orb || !eyesRef.current) return
      const dx = px - (orb.left + orb.width / 2)
      const dy = py - (orb.top + orb.height / 2)
      const d = Math.hypot(dx, dy) || 1
      const reach = Math.min(d / 120, 1) * 4
      eyesRef.current.style.transform = `translate(${(dx / d) * reach}px, ${(dy / d) * reach}px)`
    }
    const onMove = (event: PointerEvent) => {
      px = event.clientX
      py = event.clientY
      if (!frame) frame = requestAnimationFrame(draw)
    }
    window.addEventListener('pointermove', onMove, { passive: true })
    return () => {
      window.removeEventListener('pointermove', onMove)
      cancelAnimationFrame(frame)
    }
  }, [])

  // An occasional blink, at uneven times.
  useEffect(() => {
    if (reduced()) return
    let t = 0
    const next = () => {
      t = window.setTimeout(() => {
        setBlink(true)
        window.setTimeout(() => setBlink(false), 140)
        next()
      }, 3500 + Math.random() * 4000)
    }
    next()
    return () => window.clearTimeout(t)
  }, [])

  const tap = () => {
    const next = (outfit + 1) % outfitLines.length
    if (!reduced())
      orbRef.current?.animate(
        [{ transform: 'rotate(0) scale(1)' }, { transform: 'rotate(200deg) scale(0.86)', offset: 0.45 }, { transform: 'rotate(360deg) scale(1)' }],
        { duration: 620, easing: 'cubic-bezier(.34,1.4,.5,1)' },
      )
    window.setTimeout(() => setOutfit(next), reduced() ? 0 : 280)
    say(outfitLines[next])
  }

  return (
    <div
      className={['mascot', `is-${seat.side}`, moving ? 'is-moving' : '', birth ? 'is-born' : ''].filter(Boolean).join(' ')}
      style={{ transform: `translate3d(${seat.x}px, ${seat.y}px, 0)`, ['--mascot-size' as string]: `${size}px` }}
    >
      <button
        ref={orbRef}
        type="button"
        className="mascot-orb"
        aria-label={`${MASCOT_NAME}, the site's guide: tap for a change of outfit`}
        onClick={tap}
      >
        <LiquidMetal
          className="mascot-metal"
          width={size}
          height={size}
          shape="circle"
          scale={1}
          colorBack="#00000000"
          colorTint="#b8f3d2"
          repetition={2}
          softness={0.35}
          shiftRed={0.3}
          shiftBlue={0.3}
          distortion={0.1}
          contour={0.5}
          angle={70}
          speed={moving || reduced() ? 0 : 0.8}
          maxPixelCount={size * size * 4}
        />
        <svg className="mascot-face" viewBox="0 0 100 100" aria-hidden="true">
          <g ref={eyesRef} className="mascot-eyes">
            <g className={blink ? 'is-blink' : ''}>
              <ellipse cx="38" cy="46" rx="7.5" ry="11" />
              <ellipse cx="62" cy="46" rx="7.5" ry="11" />
              <circle cx="40.5" cy="41" r="3" fill="#fff" />
              <circle cx="64.5" cy="41" r="3" fill="#fff" />
            </g>
          </g>
          {talking && shown % 2 ? <ellipse className="mascot-mouth" cx="50" cy="66" rx="5" ry="4" /> : <path className="mascot-mouth is-smile" d="M43 64 Q50 70 57 64" />}
          {outfit === 1 ? (
            <g className="mascot-wear">
              <rect x="27" y="38" width="20" height="13" rx="6" fill="#111" />
              <rect x="53" y="38" width="20" height="13" rx="6" fill="#111" />
              <rect x="46" y="42" width="8" height="3" rx="1.5" fill="#111" />
            </g>
          ) : outfit === 2 ? (
            <g className="mascot-wear" fill="none" stroke="#1d1d1f" strokeLinecap="round">
              <path d="M18 52 Q18 12 50 12 Q82 12 82 52" strokeWidth="6" />
              <rect x="10" y="46" width="14" height="22" rx="7" fill="#1d1d1f" stroke="none" />
              <rect x="76" y="46" width="14" height="22" rx="7" fill="#1d1d1f" stroke="none" />
            </g>
          ) : outfit === 3 ? (
            <g className="mascot-wear" transform="rotate(-14 50 12)">
              <path d="M36 20 L50 -14 L64 20 Z" fill="#ffd0e4" />
              <path d="M41 8 L59 8 M45 -2 L55 -2" stroke="#9ad7ff" strokeWidth="4" />
              <circle cx="50" cy="-15" r="5" fill="#ffe27a" />
            </g>
          ) : null}
        </svg>
      </button>
      {line ? (
        <p className="mascot-line" key={line} aria-hidden="true">
          {words.map((word, i) => (
            <span key={i} className={i < shown ? 'is-said' : undefined}>
              {word}{' '}
            </span>
          ))}
        </p>
      ) : null}
      <p className="visually-hidden" aria-live="polite">{line}</p>
    </div>
  )
}
