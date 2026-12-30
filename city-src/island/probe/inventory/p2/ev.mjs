// node ev.mjs <port> <js file or -e expr> [out.json] ; evaluates in the already-open page (no navigation)
import { writeFileSync, readFileSync, existsSync } from 'node:fs';
const [port, src, outf] = process.argv.slice(2);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const t = list.find(t => t.type === 'page'); const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const code = existsSync(src) ? readFileSync(src, 'utf8') : src;
const r = await send('Runtime.evaluate', { expression: code, returnByValue: true, awaitPromise: true });
const v = r.result?.result?.value ?? r.result;
const s = JSON.stringify(v);
if (outf) { writeFileSync(outf, s); console.log('wrote', outf, s.length); } else console.log(s.slice(0, 3000));
ws.close(); process.exit(0);
