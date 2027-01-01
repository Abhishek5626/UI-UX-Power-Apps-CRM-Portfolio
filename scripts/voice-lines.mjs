// Lists every line Ann can speak (the say() calls in MascotGuide.tsx) and the ones with no clip in public/voice/voice.json.
// Run: node --experimental-strip-types scripts/voice-lines.mjs [--json]
import { readFileSync } from 'node:fs'
const L = await import('../src/components/mascot/mascotLines.ts')
const lines = [...new Set([
  `${L.helloLine} ${L.introLine}`, L.helloLine, L.introLine, L.eggLine, L.chatLine, L.goodbyeLine, L.furyLine, L.dareLine,
  ...L.crackLines, ...L.angryLines, ...L.annoyedLines, ...Object.values(L.outfitLines),
])]
const have = JSON.parse(readFileSync(new URL('../public/voice/voice.json', import.meta.url)))
const missing = lines.filter((t) => !have[t])
const stale = Object.keys(have).filter((t) => !lines.includes(t))
if (process.argv.includes('--json')) console.log(JSON.stringify({ missing, stale }))
else console.log(`${lines.length} lines, ${missing.length} missing, ${stale.length} stale\nMISSING:\n${missing.join('\n')}\nSTALE:\n${stale.join('\n')}`)
