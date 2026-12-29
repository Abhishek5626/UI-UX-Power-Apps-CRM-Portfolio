const OUT = 'C:/Users/Kuki/Downloads/portfolio-studio/city-src/final/parity/';
const TAG = process.env.TAG || 'd3';
export default async ({ ev, shot, sleep, send }) => {
  const U = 'http://127.0.0.1:5207/city-src/island/index.html';
  await send('Page.navigate', { url: U }); await sleep(1500);
  await ev('localStorage.clear()'); await send('Page.navigate', { url: U });
  for (let i = 0; i < 40 && !(await ev('!!(window.__rt&&__rt.world&&__rt.world()&&__rt.cut)')); i++) await sleep(500);
  await sleep(3000);
  if (process.env.FDPR) await ev(`__rt.gl.setPixelRatio(${process.env.FDPR}); __rt.gl.setSize(innerWidth, innerHeight, false); 1`);
  await ev('__rt.goHero && __rt.goHero(); 1'); await sleep(1500);
  // spots: [label, game x, y, ground z, distance behind along view]
  const spots = JSON.parse(process.env.SPOTS);
  const res = [];
  for (const [lab, gx, gy, gz, d] of spots) {
    const r = await ev(`(() => { const F = new (__rt.camera.position.constructor)(); __rt.camera.getWorldDirection(F); F.y = 0; F.normalize();
      const h = __rt.G.hero; h.x = ${gx} + F.x * ${d}; h.y = ${gy} - F.z * ${d}; h.z = ${gz}; h.vx = h.vy = h.vz = 0; h.speed = 0; return [h.x, h.y]; })()`);
    await sleep(2500);
    const c = await ev('JSON.stringify({cut: __rt.cut, h: [__rt.G.hero.x, __rt.G.hero.y, __rt.G.hero.z].map(v => +v.toFixed(2)), dpr: __rt.gl.getPixelRatio(), fps: __rt.stats.fps})');
    res.push(lab + ' ' + c);
    await shot(`${OUT}_cut_${TAG}_${lab}.jpg`, 0.5);
  }
  console.log(res.join('\n'));
};
