import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { Icon } from './Icon.tsx'
import type { Ref } from './types.ts'
import './case-kit.css'

/** The Mobbin references as a ledger: filter by screen, each row says what I took and which part it became; open one to see it large. */
export function MoodBoard({ refs, base }: { refs: Ref[]; base: string }) {
  // The product's own screens first, the shared house style last.
  const groups = [...new Set(refs.map((r) => r.group))].sort((a, b) => Number(a === 'Your style') - Number(b === 'Your style'))
  const [group, setGroup] = useState(groups[0])
  const [open, setOpen] = useState<number | null>(null)
  const shown = refs.filter((r) => group === 'All' || r.group === group)
  const dialog = useRef<HTMLDialogElement>(null)

  useEffect(() => {
    const d = dialog.current
    if (!d) return
    if (open != null && !d.open) d.showModal()
    if (open == null && d.open) d.close()
  }, [open])

  const step = (d: number) => setOpen((i) => (i == null ? i : (i + d + shown.length) % shown.length))
  const cur = open != null ? shown[open] : null

  return (
    <div className="ck-board">
      <div className="ck-lseg" role="tablist" aria-label="Reference group">
        {['All', ...groups].map((g) => (
          <button key={g} role="tab" aria-selected={g === group} onClick={() => setGroup(g)}>
            {g}
            <em>{g === 'All' ? refs.length : refs.filter((r) => r.group === g).length}</em>
          </button>
        ))}
      </div>
      <ol className="ck-ledger" key={group}>
        {shown.map((r, i) => (
          <li key={r.id} style={{ '--i': i } as CSSProperties}>
            <button className="ck-lrow" onClick={() => setOpen(i)} aria-label={`Open ${r.app} reference`}>
              <span className="ck-lrow-shot"><img src={`${base}/refs/${r.id}.webp`} alt="" loading="lazy" width={r.w} height={r.h} /></span>
              <span className="ck-lrow-text"><b>{r.app}</b><span>{r.take}</span></span>
              <span className="ck-lrow-used">
                {r.usedIn.length
                  ? r.usedIn.map((u) => <span key={u.screen + u.n} className="ck-tagn"><em>{u.n}</em>{u.screen} · {u.part}</span>)
                  : <small>Kept as mood, no single part</small>}
              </span>
            </button>
          </li>
        ))}
      </ol>

      <dialog ref={dialog} className="ck-light" onClose={() => setOpen(null)} onClick={(e) => e.target === e.currentTarget && setOpen(null)}
        onKeyDown={(e) => { if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1) }}>
        {cur && (
          <div className="ck-light-body" key={cur.id}>
            <img src={`${base}/refs/${cur.id}.webp`} alt={`${cur.app} screen used as a ${cur.group} reference`} width={cur.w} height={cur.h} />
            <aside>
              <small className="ck-kicker">{cur.group} · {open! + 1} of {shown.length}</small>
              <h4>{cur.app}</h4>
              <p className="ck-label-sm">What I took</p>
              <p>{cur.take}</p>
              {cur.usedIn.length > 0 && (
                <>
                  <p className="ck-label-sm">Where it went</p>
                  <ul className="ck-used">
                    {cur.usedIn.map((u) => (
                      <li key={u.screen + u.n}><span className="ck-num-sm">{u.n}</span>{u.screen} · {u.part}</li>
                    ))}
                  </ul>
                </>
              )}
              <div className="ck-light-nav">
                <button onClick={() => step(-1)} aria-label="Previous reference"><Icon name="chevron-left" /></button>
                <button onClick={() => step(1)} aria-label="Next reference"><Icon name="chevron-right" /></button>
                <button onClick={() => setOpen(null)} className="ck-light-x" aria-label="Close"><Icon name="x" /></button>
              </div>
            </aside>
          </div>
        )}
      </dialog>
    </div>
  )
}
