// Adds the 3D islands page to the main dist: vite build of city-src/island into dist (no emptying), then the runtime files it fetches.
import { execSync } from 'node:child_process'
import { cpSync, readdirSync, statSync, existsSync } from 'node:fs'
import { join } from 'node:path'

const list = d => readdirSync(d, { recursive: true }).filter(f => statSync(join(d, f)).isFile())
const before = new Map(list('dist').map(f => [f, statSync(join('dist', f)).mtimeMs]))
execSync('npx vite build --config city-src/island/vite.island.config.mjs', { stdio: 'inherit', env: { ...process.env, ISL_OUT: 'dist' } })
// The island build re-copies public/ (same files); anything else it overwrote would be a clash with the main app.
const clobbered = [...before].filter(([f, t]) => existsSync(join('dist', f)) && statSync(join('dist', f)).mtimeMs !== t && !existsSync(join('public', f)))
if (clobbered.length) throw new Error('island build overwrote main dist files: ' + clobbered.map(c => c[0]).join(', '))

const src = 'city-src/island/assets', out = 'dist/city-src/island/assets'
cpSync(src, out, { recursive: true, filter: f => !/_raw\.glb$|\.md$/i.test(f) })
for (const f of ['config.js', 'core.js', 'audio.js']) cpSync(join('city-src/web', f), join('dist/city-src/web', f))
for (const f of ['dist/city-src/island/index.html', 'dist/src/content/site-content.json', out + '/island.json']) if (!existsSync(f)) throw new Error('missing ' + f)
console.log('islands added to dist')
