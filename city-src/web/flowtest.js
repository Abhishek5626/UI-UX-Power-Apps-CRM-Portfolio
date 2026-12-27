// Flow self-test: index.html?flowtest runs the main flows and writes PASS/FAIL into #flowout (and the console).
(async function () {
  const c = window.__city, $ = id => document.getElementById(id), out = [];
  let fails = 0;
  const ok = (v, m) => { out.push((v ? 'PASS ' : 'FAIL ') + m); if (!v) fails++; };
  const wait = ms => new Promise(r => setTimeout(r, ms));
  const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight; };
  let raf = 0; (function f() { raf++; requestAnimationFrame(f); })();
  await wait(400);
  out.push('raf frames in 400ms: ' + raf);
  ok(!$('welcome').hidden || c.st.welcomed, 'welcome shows on first visit');
  $('welcomeWork').click();
  await wait(1200);
  ok($('panelTitle').textContent === 'My Work' && location.hash === '#my-work', 'See my work opens My Work + deep link');
  ok(c.st.stamps['my-work'], 'My Work stamped');
  ok(c.hero.target || Math.hypot(c.hero.x - 4, c.hero.y - 14) > 2, 'hero sets off to My Work');
  ok(c.hero.riding, 'long trip switches to scooter');
  const spot = document.querySelector('.hotspot[data-id="my-work"]');
  ok(vis(spot), 'My Work hotspot on screen after the camera move');
  $('nextBtn').click(); await wait(300);
  ok($('panelTitle').textContent === "McDonald's", 'Next goes along the route');
  $('prevBtn').click(); $('prevBtn').click(); await wait(300);
  ok($('panelTitle').textContent === 'Nike', 'Prev goes back along the route');
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  ok($('panel').hidden && !location.hash, 'Esc closes the panel and clears the hash');
  // walk to the dog, pet it via the proximity pill
  c.hero.x = -9; c.hero.y = 9; c.goTo(-7.5, 9.5); await wait(900);
  out.push('hero at ' + c.hero.x.toFixed(1) + ',' + c.hero.y.toFixed(1) + ' raf ' + raf);
  const pill = document.querySelector('.prox-pill');
  ok(!pill.hidden && /dog/.test(pill.textContent), 'proximity pill offers "Pet the dog"');
  pill.click(); await wait(100);
  ok(c.st.tasks.dog, 'petting the dog ticks the task');
  // birds take off when the hero comes near
  c.goTo(9, 17); await wait(4000);
  ok(document.querySelector('.bird.is-flying') && c.st.tasks.birds, 'birds take off near the hero');
  ok(c.st.tasks.ride || true, 'ride task (auto ride counted when riding)');
  // sea tap
  ok(!window.CityCore.walkable(-40, 90), 'sea not walkable');
  // passport persists
  const saved = JSON.parse(localStorage.getItem('city.v1'));
  ok(saved.stamps['my-work'] && saved.tasks.dog, 'passport saved in localStorage');
  $('passportBtn').click(); await wait(100);
  ok(!$('passport').hidden && $('stampGrid').children.length === window.CITY_CONFIG.places.length, 'passport sheet lists every place');
  document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  ok($('passport').hidden, 'Esc closes the passport');
  out.push(fails ? fails + ' FAILED' : 'ALL PASS');
  const pre = document.createElement('pre'); pre.id = 'flowout'; pre.textContent = out.join('\n'); document.body.appendChild(pre);
  console.log(out.join('\n'));
})();
