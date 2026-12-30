// node probe.mjs <port> <url> <outjson> <waitms> [hook]
import { writeFileSync, readFileSync } from 'node:fs';
const [port, url, outf, waitms, hook] = process.argv.slice(2);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const t = list.find(t => t.type === 'page'); const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const sleep = ms => new Promise(r => setTimeout(r, ms));
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
if (hook) await send('Page.addScriptToEvaluateOnNewDocument', { source: `Object.defineProperty(Object.prototype,'isScene',{configurable:true,set(v){Object.defineProperty(this,'isScene',{value:v,writable:true,configurable:true});if(v&&!window.__hisScene)window.__hisScene=this;},get(){return undefined}});` });
await send('Page.navigate', { url }); await sleep(+waitms);
const r = await send('Runtime.evaluate', { expression: readFileSync(new URL('./dump.js', import.meta.url), 'utf8'), returnByValue: true });
const v = r.result?.result?.value; writeFileSync(outf, JSON.stringify(v ?? r.result, null, 0)); console.log(Array.isArray(v) ? 'meshes ' + v.length : JSON.stringify(r.result).slice(0, 600));
ws.close(); process.exit(0);
