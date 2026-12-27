// Self-test: projection + walkable + saved progress. Browser: open test.html. Node: node selftest.js
(function (root) {
  if (typeof window === 'undefined') {   // node: load config + core into this global
    const fs = require('fs'), vm = require('vm'), path = require('path');
    root.window = root;
    ['config.js', 'core.js'].forEach(f => vm.runInThisContext(fs.readFileSync(path.join(__dirname, f), 'utf8')));
  }
  const C = root.CITY_CONFIG, K = root.CityCore, out = [];
  let fails = 0;
  const ok = (cond, msg) => { out.push((cond ? 'PASS ' : 'FAIL ') + msg); if (!cond) fails++; };

  C.places.forEach(p => {
    const [px, py] = K.project(p.xy[0], p.xy[1], C.pinZ);
    ok(px >= 0 && py >= 0 && px <= C.image.w && py <= C.image.h, `${p.name} pin inside image (${px.toFixed(0)}, ${py.toFixed(0)})`);
    if (p.pinPx) {
      const e = Math.hypot(px - p.pinPx[0], py - p.pinPx[1]);
      ok(e < 48 && p.pinPx[1] < C.image.h, `${p.name} projection within 48 px of the rendered pin (off ${e.toFixed(1)} px)`);
    }
    const [dx, dy] = K.door(p);
    ok(K.walkable(dx, dy), `${p.name} door point is walkable`);
  });
  const [ux, uy] = K.unproject(...K.project(12.3, -45.6));
  ok(Math.abs(ux - 12.3) < 1e-6 && Math.abs(uy + 45.6) < 1e-6, 'unproject(project(p)) == p');
  ok(K.walkable(...C.pierEnd), 'pier end walkable');
  ok(!K.walkable(-40, 90), 'open sea not walkable');
  ok(K.walkable(...C.heroStart), 'hero start walkable');
  C.dog && ok(K.walkable(...C.dog.xy), 'dog spot walkable');

  const mem = { d: {}, getItem(k) { return this.d[k] ?? null; }, setItem(k, v) { this.d[k] = String(v); } };
  const s = K.makeStore('t', mem), a = s.load();
  ok(K.progress(a).done === 0 && !a.welcomed, 'fresh state empty');
  a.stamps['my-work'] = 1; a.tasks.dog = 1; a.welcomed = true; s.save(a);
  const b = K.makeStore('t', mem).load();
  ok(b.stamps['my-work'] && b.tasks.dog && b.welcomed && K.progress(b).done === 2, 'passport saves and loads');
  mem.d.t = '{broken';
  ok(K.makeStore('t', mem).load().welcomed === false, 'corrupt storage falls back to empty');
  const all = K.makeStore('t', mem).load();
  K.built().forEach(p => all.stamps[p.id] = 1); C.tasks.forEach(t => all.tasks[t.id] = 1);
  ok(K.progress(all).complete, `complete at ${K.progress(all).total}/${K.progress(all).total}`);

  out.push(fails ? `${fails} FAILED` : 'ALL PASS');
  root.CITY_SELFTEST = { fails, out };
  if (typeof document !== 'undefined') { document.title = fails ? 'FAIL' : 'PASS'; document.getElementById('out').textContent = out.join('\n'); }
  else { console.log(out.join('\n')); process.exitCode = fails ? 1 : 0; }
})(typeof window !== 'undefined' ? window : globalThis);
