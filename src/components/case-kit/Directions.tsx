import { useState, type CSSProperties } from 'react'
import { Icon } from './Icon.tsx'
import './case-kit.css'

/** A block in a direction's sketch: x, y, w, h in % of the sketch, and what it stands for. */
export type Sketch = [number, number, number, number, 'panel' | 'line' | 'alert' | 'bubble' | 'me' | 'accent' | 'input'][]
export type Direction = { name: string; idea: string; good: string; bad: string; chosen?: boolean; sketch: Sketch }

/** The directions compared, side by side as quick sketches. Hover or focus one to read its trade-off; the chosen one is marked. */
export function Directions({ items }: { items: Direction[] }) {
  const [on, setOn] = useState(items.findIndex((d) => d.chosen))
  return (
    <div className="ck-dirs">
      {items.map((d, i) => (
        <button key={d.name} className="ck-dir" data-on={i === on || undefined} data-chosen={d.chosen || undefined} onMouseEnter={() => setOn(i)} onFocus={() => setOn(i)} onClick={() => setOn(i)}>
          <span className="ck-dir-sketch" aria-hidden="true">
            {d.sketch.map(([x, y, w, h, k], j) => (
              <i key={j} data-k={k} style={{ left: `${x}%`, top: `${y}%`, width: `${w}%`, height: `${h}%`, '--j': j } as CSSProperties} />
            ))}
          </span>
          <span className="ck-dir-body">
            <span className="ck-dir-top"><span className="ck-kicker">Direction {String.fromCharCode(65 + i)}</span>{d.chosen && <span className="ck-dir-pick"><Icon name="check" size={12} />Taken forward</span>}</span>
            <b>{d.name}</b>
            <span className="ck-dir-idea">{d.idea}</span>
            <span className="ck-dir-tr"><span data-t="good">+</span>{d.good}</span>
            <span className="ck-dir-tr"><span data-t="bad">−</span>{d.bad}</span>
          </span>
        </button>
      ))}
    </div>
  )
}
