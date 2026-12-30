// node nav.mjs <port> <url> <WxH> [hook]
const [port, url, size, hook] = process.argv.slice(2);
const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
const t = list.find(t => t.type === 'page'); const ws = new WebSocket(t.webSocketDebuggerUrl); let id = 0; const wait = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && wait[m.id]) { wait[m.id](m); delete wait[m.id]; } };
await new Promise(r => { ws.onopen = r; });
const send = (method, params = {}) => new Promise(r => { const i = ++id; wait[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
const [w, h] = size.split('x').map(Number), mobile = w < 700;
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 2, mobile });
await send('Emulation.setTouchEmulationEnabled', { enabled: mobile, maxTouchPoints: mobile ? 5 : 0 });
// hook: catch his Scene and every camera
if (hook) await send('Page.addScriptToEvaluateOnNewDocument', { source: `Object.defineProperty(Object.prototype,'isScene',{configurable:true,set(v){Object.defineProperty(this,'isScene',{value:v,writable:true,configurable:true});if(v&&!window.__hisScene)window.__hisScene=this;},get(){return undefined}});window.__cams=[];Object.defineProperty(Object.prototype,'isPerspectiveCamera',{configurable:true,set(v){Object.defineProperty(this,'isPerspectiveCamera',{value:v,writable:true,configurable:true});if(v)window.__cams.push(this);},get(){return undefined}});` });
await send('Page.navigate', { url }); console.log('nav ok'); ws.close(); process.exit(0);
