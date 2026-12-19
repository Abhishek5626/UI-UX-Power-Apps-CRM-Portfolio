// Fails the build if a CSS rule keyed on the board's drag/pan state would restyle the whole board.
// data-dragging / data-moving flip at every drag start and end; a `*` under them, or an inherited
// property (cursor, pointer-events, ...) set on the field itself, restyled ~2,000 elements: 20-31ms hitches (20 Dec).
import { readdirSync, readFileSync } from 'node:fs'

const dir = 'dist/assets'
const css = readdirSync(dir).filter((f) => f.endsWith('.css')).map((f) => readFileSync(`${dir}/${f}`, 'utf8')).join('\n')
const inherited = /(^|;|\{)\s*(cursor|pointer-events|color|font[\w-]*|visibility|user-select|-webkit-user-select)\s*:/
const bad = []
for (const [, selectors, body] of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
  for (const sel of selectors.split(',').map((s) => s.trim())) {
    const at = sel.search(/\[data-(dragging|moving)/)
    if (at < 0) continue
    const after = sel.slice(sel.indexOf(']', at) + 1).trim()
    if (/(^|\s|>)\*/.test(after)) bad.push(`${sel}  (matches every descendant)`)
    else if (after === '' && inherited.test(body)) bad.push(`${sel}  (inherited property on the field)`)
  }
}
if (bad.length) {
  console.error('check-pan-css: these rules restyle the whole board on every drag:\n  ' + bad.join('\n  '))
  process.exit(1)
}
console.log('check-pan-css: ok')
