import { useEffect, useRef, useState } from 'react'
import { mountHead, type Finish, type Head, type Outfit } from './buddyHead.ts'
import { OUTFITS as WARDROBE } from './mascotLines.ts'
import './metal-board.css'

/**
 * Staging-only marking board (open /?mascot-board): ten soft gradient skins for the guide in place of the chrome,
 * each live in 3D. Tap one to spin him into the next outfit. Remove once a take is picked.
 */
type Take = { id: string; name: string; change: string; finish: Finish }
const TAKES: Take[] = [
  { id: 'A', name: 'Lilac dawn', change: 'our lilac, light to deep', finish: { top: '#fbf4ff', mid: '#dccbff', bot: '#b39cff', rim: '#ffffff', rimAmt: 0.45, gloss: 0.6 } },
  { id: 'B', name: 'Aurora', change: 'pink → lilac → sky, on a slant', finish: { top: '#ffd9ea', mid: '#d9c8ff', bot: '#b9dcff', rim: '#ffffff', rimAmt: 0.5, gloss: 0.55, angle: -0.6 } },
  { id: 'C', name: 'Peach sorbet', change: 'warm cream to coral pink', finish: { top: '#fff4ea', mid: '#ffcdb8', bot: '#ff9fb4', rim: '#fff6f0', rimAmt: 0.4, gloss: 0.55 } },
  { id: 'D', name: 'Mint milk', change: 'cool cream to sea mint', finish: { top: '#f2fff8', mid: '#c2f0dd', bot: '#8ed6c6', rim: '#ffffff', rimAmt: 0.4, gloss: 0.5 } },
  { id: 'E', name: 'Sky pearl', change: 'white to periwinkle', finish: { top: '#f6faff', mid: '#cddfff', bot: '#a5b4ff', rim: '#ffffff', rimAmt: 0.45, gloss: 0.6 } },
  { id: 'F', name: 'Sunset', change: 'butter → rose → lilac', finish: { top: '#ffeab8', mid: '#ffb8c8', bot: '#c3b2ff', rim: '#fff3e0', rimAmt: 0.4, gloss: 0.5 } },
  { id: 'G', name: 'Lilac clay', change: 'A, matte: no gloss, deeper shade', finish: { top: '#efe4ff', mid: '#d6c4ff', bot: '#b7a2f5', rim: '#f3ecff', rimAmt: 0.25, gloss: 0, shade: 0.24 } },
  { id: 'H', name: 'Frost glass', change: 'white body, pastel rim glow', finish: { top: '#ffffff', mid: '#f3f1fb', bot: '#e3e0f2', rim: '#c9b6ff', rimAmt: 0.75, gloss: 0.7 } },
  { id: 'I', name: 'Lavender night', change: 'A, deeper: violet to indigo', finish: { top: '#c9b5ff', mid: '#8f78f0', bot: '#5a49c9', rim: '#e6dcff', rimAmt: 0.5, gloss: 0.6 } },
  { id: 'J', name: 'Pearl', change: 'quiet white to soft grey', finish: { top: '#ffffff', mid: '#ececf2', bot: '#c9c9d6', rim: '#ffffff', rimAmt: 0.35, gloss: 0.65 } },
]
const OUTFITS: readonly Outfit[] = WARDROBE
const KEY = 'mascot-board-picks'

function TakeCard({ take, picked, onPick }: { take: Take; picked: boolean; onPick: () => void }) {
  const stage = useRef<HTMLDivElement>(null)
  const head = useRef<Head | null>(null)
  useEffect(() => {
    if (!stage.current) return
    const h = mountHead(stage.current, () => null, matchMedia('(prefers-reduced-motion: reduce)').matches, take.finish)
    head.current = h
    return () => h.dispose()
  }, [take])
  const tap = () => {
    const h = head.current
    if (h) h.spin(OUTFITS[(OUTFITS.indexOf(h.outfit) + 1) % OUTFITS.length])
  }
  return (
    <figure className={picked ? 'take is-picked' : 'take'}>
      <button type="button" className="take-stage take-head" onClick={tap} aria-label={`Take ${take.id}: tap to change outfit`}>
        <div ref={stage} className="take-head-canvas" />
      </button>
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

export default function MascotBoard() {
  const [picks, setPicks] = useState<string[]>(() => {
    try {
      return JSON.parse(localStorage.getItem(KEY) ?? '[]') as string[]
    } catch {
      return []
    }
  })
  const toggle = (id: string) => {
    const next = picks.includes(id) ? picks.filter((p) => p !== id) : [...picks, id].sort()
    setPicks(next)
    try {
      localStorage.setItem(KEY, JSON.stringify(next))
    } catch {
      /* fine */
    }
  }
  return (
    <main className="metal-board">
      <header>
        <h1>Glint, gradient skins</h1>
        <p>Ten soft gradients in place of the chrome. Tap a head to spin him into the next outfit; Keep the ones you like.</p>
        <p className="metal-board-picks">{picks.length ? `Kept: ${picks.join(', ')}` : 'Nothing kept yet'}</p>
      </header>
      <div className="metal-board-grid">
        {TAKES.map((take) => (
          <TakeCard key={take.id} take={take} picked={picks.includes(take.id)} onPick={() => toggle(take.id)} />
        ))}
      </div>
    </main>
  )
}
