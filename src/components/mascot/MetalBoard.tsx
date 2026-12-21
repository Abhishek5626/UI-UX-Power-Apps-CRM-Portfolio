import { useRef, useState } from 'react'
import { LiquidMetal } from '@paper-design/shaders-react'
import { maskImage, webgl } from './EntryGate.tsx'
import { MetalButton } from './MetalButton.tsx'
import './metal-board.css'

/**
 * Staging-only marking board (open /?metal-board): ten takes on the intro's chrome in the portfolio's own
 * colours, each one change from its neighbour. The window and its Run button share one shader per take.
 * Remove once a take is picked.
 */
type Take = { id: string; name: string; change: string; tint: string; shiftRed: number; shiftBlue: number }
const TAKES: Take[] = [
  { id: 'A', name: 'Original chrome', change: 'adamperlis.com as it is', tint: '#ffffff', shiftRed: 0.35, shiftBlue: 0.35 },
  { id: 'B', name: 'Mint chrome', change: 'tint: our mint', tint: '#b8f3d2', shiftRed: 0.35, shiftBlue: 0.35 },
  { id: 'C', name: 'Mint, loud fringe', change: 'B, colour split ×2', tint: '#b8f3d2', shiftRed: 0.8, shiftBlue: 0.8 },
  { id: 'D', name: 'Mint, no fringe', change: 'B, colour split off', tint: '#b8f3d2', shiftRed: 0, shiftBlue: 0 },
  { id: 'E', name: 'Mint, flipped fringe', change: 'B, red and blue swap sides', tint: '#b8f3d2', shiftRed: -0.5, shiftBlue: -0.5 },
  { id: 'F', name: 'Mint, split fringe', change: 'B, red out, blue in', tint: '#b8f3d2', shiftRed: 0.7, shiftBlue: -0.4 },
  { id: 'G', name: 'Emerald', change: 'tint: deeper green', tint: '#5fd9a2', shiftRed: 0.35, shiftBlue: 0.35 },
  { id: 'H', name: 'Lilac pastel', change: 'tint: lilac', tint: '#e2d3ff', shiftRed: 0.45, shiftBlue: 0.45 },
  { id: 'I', name: 'Sky glass', change: 'tint: pale blue', tint: '#cde6ff', shiftRed: 0.45, shiftBlue: 0.45 },
  { id: 'J', name: 'Champagne', change: 'tint: warm gold', tint: '#f5e9c8', shiftRed: 0.3, shiftBlue: 0.3 },
]
const KEY = 'metal-board-picks'

function TakeCard({ take, mask, picked, onPick }: { take: Take; mask: string; picked: boolean; onPick: () => void }) {
  const metalRef = useRef<HTMLDivElement>(null)
  return (
    <figure className={picked ? 'take is-picked' : 'take'}>
      <div className="take-stage">
        <div ref={metalRef} className="take-metal">
          {webgl ? (
            <LiquidMetal
              width="100%"
              height="100%"
              image={mask}
              colorBack="#00000000"
              colorTint={take.tint}
              shiftRed={take.shiftRed}
              shiftBlue={take.shiftBlue}
              repetition={2.2}
              softness={0.14}
              distortion={0.09}
              contour={0.6}
              angle={70}
              scale={1}
              speed={1}
              webGlContextAttributes={{ preserveDrawingBuffer: true }}
            />
          ) : null}
        </div>
        <div className="take-term">
          <div className="take-text">
            <p className="is-dim">abhishek@kashid ~ zsh</p>
            <p>
              <span className="is-faint">~ $ </span>npx hello @abhishek
            </p>
          </div>
          <div className="take-hint">
            <span>Press <kbd>enter ⏎</kbd> to run</span>
            <MetalButton from={metalRef}>Run ⏎</MetalButton>
          </div>
        </div>
      </div>
      <figcaption>
        <span className="take-id">{take.id}</span>
        <span className="take-name">
          {take.name}
          <small>{take.change}</small>
        </span>
        <button type="button" className="take-pick" aria-pressed={picked} onClick={onPick}>
          {picked ? 'Kept' : 'Keep'}
        </button>
      </figcaption>
    </figure>
  )
}

export default function MetalBoard() {
  const [mask] = useState(() => maskImage('window'))
  const [picks, setPicks] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem(KEY) ?? '[]')
    } catch {
      return []
    }
  })
  const toggle = (id: string) =>
    setPicks((now) => {
      const next = now.includes(id) ? now.filter((p) => p !== id) : [...now, id].sort()
      localStorage.setItem(KEY, JSON.stringify(next))
      return next
    })

  return (
    <main className="metal-board">
      <header>
        <h1>Intro chrome: ten takes</h1>
        <p>Each take changes one thing. Keep the ones you like, then tell me the letters.</p>
        <p className="metal-board-picks">Kept: {picks.length ? picks.join(', ') : 'none yet'}</p>
      </header>
      <div className="metal-board-grid">
        {TAKES.map((take) => (
          <TakeCard key={take.id} take={take} mask={mask} picked={picks.includes(take.id)} onPick={() => toggle(take.id)} />
        ))}
      </div>
    </main>
  )
}
