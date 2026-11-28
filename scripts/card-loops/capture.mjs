// Renders scene.html frame by frame over CDP: render(t) at exact times, one JPEG per frame.
// usage: node capture.mjs <scene> <outDir> [seconds=8] [fps=30]
import { spawn } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const [scene, out, secs = '8', fps = '30'] = process.argv.slice(2)
mkdirSync(out, { recursive: true })
const port = 9300 + Math.floor(Math.random() * 500)
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', [
  '--headless=new', `--remote-debugging-port=${port}`, '--allow-file-access-from-files', '--hide-scrollbars',
  '--force-device-scale-factor=1', `--user-data-dir=${join(import.meta.dirname, '.chrome', scene)}`, '--window-size=960,818', 'about:blank',
], { stdio: 'ignore' })

let target
for (let i = 0; i < 50 && !target; i++) {
  await new Promise((r) => setTimeout(r, 200))
  try { target = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page') } catch {}
}
const ws = new WebSocket(target.webSocketDebuggerUrl)
await new Promise((r) => (ws.onopen = r))
let id = 0
const pending = new Map()
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id && pending.has(d.id)) { pending.get(d.id)(d); pending.delete(d.id) } }
const send = (method, params = {}) => new Promise((r) => { pending.set(++id, r); ws.send(JSON.stringify({ id, method, params })) })
const evaluate = async (expression) => {
  const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
  if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails))
  return r.result.result.value
}

await send('Emulation.setDeviceMetricsOverride', { width: 960, height: 818, deviceScaleFactor: 1, mobile: false })
await send('Page.enable')
await send('Page.navigate', { url: 'file:///' + join(import.meta.dirname, 'scene.html').replace(/\\/g, '/') + '?scene=' + scene })
for (let i = 0; i < 100; i++) {
  await new Promise((r) => setTimeout(r, 100))
  if (await evaluate('typeof window.ready !== "undefined"').catch(() => false)) break
}
await evaluate('window.ready')

const n = Math.round(+secs * +fps)
for (let f = 0; f < n; f++) {
  await evaluate(`render(${f / +fps})`)
  const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 92 })
  writeFileSync(join(out, String(f).padStart(4, '0') + '.jpg'), Buffer.from(r.result.data, 'base64'))
}
ws.close()
chrome.kill()
console.log(scene, n, 'frames')
