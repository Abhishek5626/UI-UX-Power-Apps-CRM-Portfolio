// two fingers: hold + drag the joystick, then tap Ride with a 2nd finger; ride must turn on while walking
export default async ({ send, ev, sleep }) => {
  await send('Page.navigate', { url: 'http://127.0.0.1:5207/city-src/island/index.html' }); await sleep(10000);
  await ev(`[...document.querySelectorAll('button')].find(b=>/look around/i.test(b.innerText))?.click()`); await sleep(2500);
  const pos = JSON.parse(await ev(`JSON.stringify([...document.querySelectorAll('.u-joy,.u-round--m')].map(e=>{const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}))`));
  const [J, B] = pos, T = (type, pts) => send('Input.dispatchTouchEvent', { type, touchPoints: pts });
  const f1 = { x: J[0], y: J[1], id: 1 };
  await T('touchStart', [f1]); for (let i = 1; i <= 6; i++) { await T('touchMove', [{ ...f1, y: J[1] - i * 8 }]); await sleep(40); }
  await sleep(600); const sp = await ev('__rt.G.hero.speed.toFixed(1)');
  const f1b = { ...f1, y: J[1] - 48 };
  await T('touchStart', [f1b, { x: B[0], y: B[1], id: 2 }]); await sleep(60); await T('touchEnd', [f1b]); await sleep(1500);
  console.log('walking speed', sp, '| ride after 2nd-finger tap:', await ev('__rt.ui.getState().ride'), '| speed now', await ev('__rt.G.hero.speed.toFixed(1)'));
  await T('touchEnd', []);
};
