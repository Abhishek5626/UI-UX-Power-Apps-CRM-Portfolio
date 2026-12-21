/**
 * The terminal intro (EntryGate) shows once per tab, on the home page only; a case-study link skips it.
 * Tiny and eager so the card entrance can wait on it without loading the gate's shader up front.
 */
const KEY = 'entry-gate'
let seen = false
try {
  seen = sessionStorage.getItem(KEY) === 'seen' && !new URLSearchParams(location.search).has('intro')
} catch {
  /* storage blocked: show it */
}

export const gateWanted = !document.documentElement.dataset.deep && !seen
// index.html hid the page for the intro; if there is none after all, show it.
if (!gateWanted) delete document.documentElement.dataset.gate

let pass = () => {}
/** Resolves once the visitor has pressed Enter (or skipped): the cards' cue to swoop in. */
export const gatePassed = gateWanted ? new Promise<void>((resolve) => (pass = resolve)) : Promise.resolve()

export function passGate() {
  delete document.documentElement.dataset.gate // the page shows through, under the frost
  try {
    sessionStorage.setItem(KEY, 'seen')
  } catch {
    /* fine: it shows again next load */
  }
  pass()
}
