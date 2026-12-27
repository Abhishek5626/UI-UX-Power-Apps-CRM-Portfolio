// City page: map camera, places + panel, passport, hero (walk / scooter), ambient life, controls.
(function () {
  const C = window.CITY_CONFIG, K = window.CityCore, A = window.CityAudio;
  const $ = id => document.getElementById(id);
  const RM = matchMedia('(prefers-reduced-motion: reduce)');
  const COARSE = matchMedia('(hover: none) and (pointer: coarse)');
  if (/[?&]flowtest/.test(location.search)) localStorage.removeItem('city.v1');   // test run starts as a first visit
  const store = K.makeStore('city.v1', localStorage);
  const st = store.load();
  const save = () => store.save(st);
  const vib = p => { if (navigator.vibrate) try { navigator.vibrate(p); } catch (e) { /* not allowed before a gesture */ } };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const PLACES = K.built();   // route order, built only

  // ---------------------------------------------------------------- icons (small line SVGs)
  const P = {
    stamp: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.3 2.3 4.7-4.9"/>',
    check: '<path d="M6 12.5l4 4 8-9"/>',
    soundOn: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/>',
    soundOff: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
    expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>',
    close: '<path d="M6 6l12 12M18 6L6 18"/>',
    left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>',
    arrow: '<path d="M7 17L17 7M9 7h8v8"/>',
    scooter: '<circle cx="6" cy="17" r="2.5"/><circle cx="18" cy="17" r="2.5"/><path d="M8.5 17h7M15 6h2.5l.5 8.5M18 14.5L15.5 17M6 14.5h5.5l1.5-3"/>',
    walk: '<circle cx="13" cy="4.5" r="1.8"/><path d="M10 21l2.5-6 2.5 2.5V21M12.5 15l.5-6.5-3.5 2-1.5 3M13 8.5l2.5 3 2.5.5"/>',
  };
  const icon = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${P[k]}</svg>`;
  document.querySelectorAll('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });

  // ---------------------------------------------------------------- map camera
  const map = $('map'), world = $('world'), overlay = $('overlay'), img = $('cityImg');
  const W = C.image.w, H = C.image.h;
  const cam = { x: 0, y: 0, s: 1 };
  let vw = innerWidth, vh = innerHeight, minS = 1, maxS = 3, dirty = true, tween = null;
  const vel = { x: 0, y: 0 };
  img.width = W; img.height = H;

  function limits() { vw = innerWidth; vh = innerHeight; minS = Math.max(vw / W, vh / H); maxS = Math.max(2.4, minS * 4); }
  function clampCam() {
    cam.s = clamp(cam.s, minS, maxS);
    cam.x = clamp(cam.x, vw - W * cam.s, 0);
    cam.y = clamp(cam.y, vh - H * cam.s, 0);
  }
  function applyCam() { clampCam(); world.style.transform = `translate3d(${cam.x}px,${cam.y}px,0) scale(${cam.s})`; dirty = true; }
  const toScreen = (px, py) => [cam.x + px * cam.s, cam.y + py * cam.s];
  const toImage = (sx, sy) => [(sx - cam.x) / cam.s, (sy - cam.y) / cam.s];
  function zoomAt(sx, sy, s) {
    const [ix, iy] = toImage(sx, sy);
    cam.s = clamp(s, minS, maxS); cam.x = sx - ix * cam.s; cam.y = sy - iy * cam.s; applyCam();
  }
  // focus point on screen: leave room for the open panel (right side on desktop, bottom sheet on phones)
  function focusPoint() {
    if (!panelOpen()) return [vw / 2, vh / 2];
    return vw <= 640 ? [vw / 2, (vh - $('panel').offsetHeight) / 2] : [(vw - $('panel').offsetWidth - 32) / 2, vh / 2];
  }
  function flyTo(px, py, s, ms = 900) {
    s = clamp(s == null ? cam.s : s, minS, maxS);
    const [fx, fy] = focusPoint();
    const to = { x: fx - px * s, y: fy - py * s, s };
    vel.x = vel.y = 0;
    if (RM.matches || ms === 0) { Object.assign(cam, to); applyCam(); tween = null; return; }
    tween = { from: { ...cam }, to, t0: performance.now(), ms };
  }
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  // ---------------------------------------------------------------- pointer: drag, pinch, wheel, tap
  const pts = new Map();
  let drag = null, pinch = null;
  map.addEventListener('pointerdown', e => {
    if (e.target.closest('button, a')) return;
    map.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    tween = null; follow = false;
    if (pts.size === 1) drag = { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now(), moved: 0, lt: performance.now() };
    if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), s: cam.s }; drag = null; }
  });
  map.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return;
    pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pinch && pts.size === 2) {
      const [a, b] = [...pts.values()];
      zoomAt((a.x + b.x) / 2, (a.y + b.y) / 2, pinch.s * Math.hypot(a.x - b.x, a.y - b.y) / pinch.d);
    } else if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y, now = performance.now(), dt = Math.max(1, now - drag.lt);
      drag.moved = Math.max(drag.moved, Math.hypot(e.clientX - drag.sx, e.clientY - drag.sy));
      if (drag.moved > 6) map.classList.add('is-dragging');
      cam.x += dx; cam.y += dy; applyCam();
      vel.x = 0.8 * (dx / dt * 1000) + 0.2 * vel.x; vel.y = 0.8 * (dy / dt * 1000) + 0.2 * vel.y;
      drag.x = e.clientX; drag.y = e.clientY; drag.lt = now;
    }
  });
  function up(e) {
    if (!pts.has(e.pointerId)) return;
    pts.delete(e.pointerId);
    map.classList.remove('is-dragging');
    if (pinch) { if (pts.size < 2) pinch = null; drag = null; vel.x = vel.y = 0; return; }
    if (drag) {
      const quick = performance.now() - drag.t < 600;
      if (drag.moved < 8 && quick && e.type === 'pointerup') { vel.x = vel.y = 0; tapMap(e.clientX, e.clientY); }
      else if (performance.now() - drag.lt > 80 || RM.matches) { vel.x = vel.y = 0; }   // held still before release: no throw
      drag = null;
    }
  }
  map.addEventListener('pointerup', up);
  map.addEventListener('pointercancel', up);
  map.addEventListener('wheel', e => { e.preventDefault(); tween = null; zoomAt(e.clientX, e.clientY, cam.s * Math.exp(-e.deltaY * 0.0015)); }, { passive: false });

  function tapMap(sx, sy) {
    unlockSound();
    const [gx, gy] = K.unproject(...toImage(sx, sy));
    if (!K.walkable(gx, gy)) {
      toast(gy > C.seaY ? "That's the sea. My scooter doesn't float." : "Can't get there from here.");
      return;
    }
    A.play('tap', { vol: 0.6 });
    goTo(gx, gy);
  }

  // ---------------------------------------------------------------- toast
  let toastT = 0;
  function toast(msg, ms = 2600) {
    const t = $('toast'); t.textContent = msg; t.classList.add('is-on');
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), ms);
  }

  // ---------------------------------------------------------------- sound toggle (off until the first tap; then on unless muted before)
  const soundBtn = $('soundBtn');
  function setSound(on, user) {
    A.setOn(on); soundBtn.setAttribute('aria-pressed', String(on));
    soundBtn.setAttribute('aria-label', on ? 'Mute sound' : 'Turn sound on');
    soundBtn.innerHTML = icon(on ? 'soundOn' : 'soundOff');
    if (user) { st.sound = on; save(); }
  }
  let unlocked = false;
  function unlockSound() {
    if (unlocked) return; unlocked = true;
    A.unlock();
    if (st.sound !== false) setSound(true);
  }
  soundBtn.addEventListener('click', () => { unlocked = true; setSound(!A.on, true); vib(10); A.play('tap'); });
  addEventListener('pointerdown', unlockSound, { once: true, capture: true });
  addEventListener('keydown', unlockSound, { once: true, capture: true });

  // ---------------------------------------------------------------- hotspots (on each rendered 3D pin)
  const spots = PLACES.map(p => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'hotspot'; b.dataset.id = p.id;
    b.setAttribute('aria-label', `${p.name}: open`);
    b.innerHTML = `<span class="hotspot__label">${p.name}</span>`;
    b.addEventListener('click', () => { unlockSound(); vib(12); A.play('tap'); openPlace(p.id, { walk: true }); });
    b.addEventListener('focus', () => {   // keyboard users: bring an off-screen pin into view
      const [sx, sy] = toScreen(...K.pinPx(p));
      if (sx < 0 || sy < 0 || sx > vw || sy > vh) flyTo(...K.pinPx(p), null, 500);
    });
    overlay.appendChild(b);
    return { p, b, px: K.pinPx(p) };
  });

  // ---------------------------------------------------------------- passport
  const progressNow = () => K.progress(st);
  function renderPassport() {
    const pr = progressNow();
    $('passportCount').textContent = `${pr.done}/${pr.total}`;
    $('passportBtn').setAttribute('aria-label', `Passport, ${pr.done} of ${pr.total} done`);
    $('stampGrid').innerHTML = C.places.map(p => p.built
      ? `<li class="stamp ${st.stamps[p.id] ? 'is-stamped' : ''}"><button type="button" data-go="${p.id}" aria-label="${p.name}${st.stamps[p.id] ? ', stamped' : ', not visited yet'}"><span class="stamp__mark">${icon('check')}</span><span>${p.name}</span></button></li>`
      : `<li class="stamp is-soon"><span class="stamp__mark"></span><span>${p.name}</span><span class="stamp__soon">Coming soon</span></li>`).join('');
    $('taskList').innerHTML = C.tasks.map(t =>
      `<li class="task ${st.tasks[t.id] ? 'is-done' : ''}"><span class="task__box">${icon('check')}</span><span class="task__label">${t.label}</span><span class="sr-only">${st.tasks[t.id] ? '(done)' : ''}</span></li>`).join('');
    $('passportDone').hidden = !pr.complete;
    spots.forEach(s => s.b.classList.toggle('is-stamped', !!st.stamps[s.p.id]));
  }
  $('stampGrid').addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { closePassport(); openPlace(b.dataset.go, { walk: true }); } });
  $('helpText').textContent = COARSE.matches
    ? 'Tap anywhere to walk. Long trips go by scooter. Drag to look around, pinch to zoom. Use the stick to steer and Ride to hop on the scooter.'
    : 'Click anywhere to walk, or use WASD / arrow keys. Long trips go by scooter, or press R to ride. E to interact. Drag to look around, scroll to zoom.';

  function bump() {
    const c = $('passportCount'); c.classList.add('is-bump');
    setTimeout(() => c.classList.remove('is-bump'), 280);
  }
  function award(kind, id, label) {
    const bag = kind === 'stamp' ? st.stamps : st.tasks;
    if (bag[id]) return;
    bag[id] = Date.now(); save(); renderPassport(); bump();
    A.play('stamp'); vib([12, 40, 12]);
    const pr = progressNow();
    toast(`${kind === 'stamp' ? 'Stamped' : 'Done'}: ${label} · ${pr.done}/${pr.total}`);
    if (pr.complete && !st.completeSeen) { st.completeSeen = true; save(); setTimeout(() => openPassport(), 1400); }
  }
  const task = id => { const t = C.tasks.find(t => t.id === id); if (t) award('task', id, t.label); };

  let lastFocus = null;
  function openPassport() {
    lastFocus = document.activeElement; renderPassport();
    $('passport').hidden = $('passportScrim').hidden = false; document.body.classList.add('sheet-open');
    $('passportTitle').focus();
  }
  function closePassport() {
    if ($('passport').hidden) return;
    $('passport').hidden = $('passportScrim').hidden = true; document.body.classList.remove('sheet-open');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  $('passportBtn').addEventListener('click', () => { vib(10); A.play('tap'); openPassport(); });
  $('passportClose').addEventListener('click', closePassport);
  $('passportScrim').addEventListener('click', closePassport);
  $('doneHello').addEventListener('click', () => { closePassport(); openPlace('say-hello', { walk: true }); });

  // ---------------------------------------------------------------- place panel
  const panel = $('panel');
  let current = null, panelFocusBack = null;
  const panelOpen = () => !panel.hidden;
  function openPlace(id, o = {}) {
    const p = PLACES.find(p => p.id === id); if (!p) return;
    const i = PLACES.indexOf(p);
    if (!panelOpen()) panelFocusBack = document.activeElement;
    current = p;
    $('panelKind').textContent = p.kind; $('panelTitle').textContent = p.name; $('panelStory').textContent = p.story;
    const link = $('panelLink');
    link.hidden = !p.link; $('panelSoon').hidden = !!p.link;
    if (p.link) { link.href = new URL(p.link, C.portfolio).href; $('panelLinkLabel').textContent = p.linkLabel || 'View case study'; }
    $('panelStep').textContent = `${i + 1} of ${PLACES.length}`;
    if (panel.hidden) { panel.hidden = false; panel.classList.add('is-entering'); requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.remove('is-entering'))); }
    if (vw <= 640) document.body.classList.add('sheet-open');
    history.replaceState(null, '', '#' + p.id);
    const [px, py] = K.pinPx(p);
    flyTo(px, py + 60, Math.max(cam.s, minS * 1.6, 1.15), o.instant ? 0 : 900);
    award('stamp', p.id, p.name);
    if (o.walk && dist(hero, K.door(p)) > 4) goTo(...K.door(p), { keepCam: true });
    $('panelTitle').focus({ preventScroll: true });
  }
  function closePanel() {
    if (!panelOpen()) return;
    panel.hidden = true; current = null; document.body.classList.remove('sheet-open');
    history.replaceState(null, '', location.pathname + location.search);
    if (panelFocusBack && panelFocusBack.focus && document.contains(panelFocusBack)) panelFocusBack.focus();
  }
  $('panelClose').addEventListener('click', closePanel);
  const step = d => { const i = PLACES.indexOf(current); openPlace(PLACES[(i + d + PLACES.length) % PLACES.length].id, { walk: true }); A.play('tap'); vib(8); };
  $('prevBtn').addEventListener('click', () => step(-1));
  $('nextBtn').addEventListener('click', () => step(1));
  addEventListener('hashchange', () => { const id = location.hash.slice(1); if (PLACES.some(p => p.id === id)) openPlace(id); });

  // ---------------------------------------------------------------- hero (walk / scooter)
  const DIRS = ['e', 'se', 's', 'sw', 'w', 'nw', 'n', 'ne'];
  const hero = { x: C.heroStart[0], y: C.heroStart[1], target: null, riding: false, forceRide: false, dir: 's', moving: false, phase: 0, keepCam: false };
  const dist = (a, b) => Math.hypot(a.x - (b.x != null ? b.x : b[0]), a.y - (b.y != null ? b.y : b[1]));
  const heroEl = document.createElement('div'); heroEl.className = 'sprite hero';
  heroEl.innerHTML = '<div class="hero__shadow"></div><div class="hero__img" id="heroImg"></div>';
  world.appendChild(heroEl);
  const heroImg = heroEl.querySelector('.hero__img');

  // placeholder hero: a simple silhouette in the city palette (replaced by Blender sprite sheets when they exist)
  const SVG_WALK = `<svg viewBox="0 0 40 56" aria-hidden="true"><g class="hero__body">
    <circle cx="20" cy="9" r="6" fill="#8a5a44"/><path d="M14.5 7.5c1-4 10-4 11 0-3-1.5-8-1.5-11 0z" fill="#2c2825"/>
    <path d="M12 18c0-2.5 3-3.5 8-3.5s8 1 8 3.5l-1 15H13z" fill="#d89282"/>
    <path d="M13.5 33h13l-1 18h-4l-1.5-12-1.5 12h-4z" fill="#6f7a42"/><path d="M14 51h5v2.5h-6zM21 51h5l1 2.5h-6z" fill="#2c2825"/></g></svg>`;
  const SVG_SCOOT = `<svg viewBox="0 0 40 56" aria-hidden="true"><g class="hero__body">
    <circle cx="20" cy="7" r="5.5" fill="#8a5a44"/><path d="M15 5.5c1-3.6 9-3.6 10 0-2.8-1.3-7.2-1.3-10 0z" fill="#2c2825"/>
    <path d="M13 15c0-2 3-3 7-3s7 1 7 3l-1 13H14z" fill="#d89282"/><path d="M14 28h12l1 8H13z" fill="#6f7a42"/>
    <path d="M8 40h22c2 0 4 1.5 4 4H6c0-2.5 1-4 2-4z" fill="#e8e2d8" stroke="#6b625b" stroke-width="1"/><path d="M29 40l2-16h4" fill="none" stroke="#6b625b" stroke-width="2" stroke-linecap="round"/>
    <circle cx="10" cy="48" r="4" fill="#2c2825"/><circle cx="31" cy="48" r="4" fill="#2c2825"/></g></svg>`;

  const sheets = {};   // 'walk_s' -> {src, frames}
  let useSheets = false;
  // Real sprites: web/sprites/hero_walk_<dir>.png + hero_scooter_<dir>.png, 8 dirs, frames in one row (square frames).
  // shortcut: frame count = width / height; add a manifest.json if frames stop being square.
  (function loadSheets() {
    const probe = new Image();
    probe.onload = () => {
      ['walk', 'scooter'].forEach(m => DIRS.forEach(d => {
        const im = new Image(), key = `${m}_${d}`;
        im.onload = () => { sheets[key] = { src: im.src, frames: Math.max(1, Math.round(im.naturalWidth / im.naturalHeight)) }; useSheets = Object.keys(sheets).length === 16; drawHero(); };
        im.src = `sprites/hero_${key}.png`;
      }));
    };
    probe.src = 'sprites/hero_walk_s.png';
  })();

  let heroKey = '';
  function drawHero() {
    const mode = hero.riding ? 'scooter' : 'walk';
    if (useSheets) {
      const sh = sheets[`${mode}_${hero.dir}`];
      const f = hero.moving ? Math.floor(hero.phase * (hero.riding ? 10 : 8)) % sh.frames : 0;
      if (heroKey !== sh.src) { heroImg.innerHTML = ''; heroImg.style.backgroundImage = `url("${sh.src}")`; heroImg.style.backgroundSize = `${sh.frames * 100}% 100%`; heroKey = sh.src; }
      heroImg.style.backgroundPosition = `${sh.frames > 1 ? f / (sh.frames - 1) * 100 : 0}% 0`;
      heroImg.style.transform = '';
    } else {
      if (heroKey !== mode) { heroImg.innerHTML = hero.riding ? SVG_SCOOT : SVG_WALK; heroKey = mode; }
      const west = /w/.test(hero.dir) && hero.dir !== 'n';
      const bob = hero.moving && !hero.riding && !RM.matches ? -Math.abs(Math.sin(hero.phase * Math.PI * 2)) * 1.6 : 0;
      heroImg.style.transform = `translateY(${bob}px) scaleX(${west ? -1 : 1})`;
    }
  }

  function setRide(on) {
    hero.riding = on;
    const b = $('rideBtn'); b.setAttribute('aria-pressed', String(on));
    b.querySelector('.ride-btn__label').textContent = on ? 'Walk' : 'Ride';
    b.querySelector('.ride-btn__icon').innerHTML = icon(on ? 'walk' : 'scooter');
    b.setAttribute('aria-label', on ? 'Get off the scooter and walk' : 'Ride the scooter');
    drawHero();
  }
  function toggleRide() { unlockSound(); hero.forceRide = !hero.riding; setRide(hero.forceRide); vib(10); A.play('tap'); }
  $('rideBtn').addEventListener('click', toggleRide);

  function goTo(x, y, o = {}) {
    hero.target = [x, y]; hero.keepCam = !!o.keepCam; follow = true;
    if (!hero.forceRide) setRide(dist(hero, hero.target) > C.rideAfter);
  }

  // ---------------------------------------------------------------- input: keyboard + joystick
  const keys = new Set(), joy = { x: 0, y: 0 };
  const KEYMAP = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
  addEventListener('keydown', e => {
    if (e.key === 'Escape') { if (!$('welcome').hidden) closeWelcome(); else if (!$('passport').hidden) closePassport(); else closePanel(); return; }
    if (e.target.closest && e.target.closest('input, textarea')) return;
    if (!$('welcome').hidden) { if (e.key === 'Enter' && e.target === document.body) { e.preventDefault(); $('welcomeWork').click(); } return; }
    if (KEYMAP[e.code]) { keys.add(e.code); e.preventDefault(); hero.target = null; follow = true; }
    else if (e.code === 'KeyE' && !e.repeat) interact();
    else if (e.code === 'KeyR' && !e.repeat) toggleRide();
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());

  const joyEl = $('joystick'), knob = $('knob');
  let joyId = null;
  function joyMove(e) {
    const r = joyEl.getBoundingClientRect(), R = r.width / 2;
    let dx = e.clientX - (r.left + R), dy = e.clientY - (r.top + R);
    const m = Math.hypot(dx, dy), lim = R - 12;
    if (m > lim) { dx *= lim / m; dy *= lim / m; }
    knob.style.transform = `translate(${dx}px,${dy}px)`;
    joy.x = dx / lim; joy.y = dy / lim;
  }
  joyEl.addEventListener('pointerdown', e => { unlockSound(); joyId = e.pointerId; joyEl.setPointerCapture(e.pointerId); hero.target = null; follow = true; joyMove(e); vib(8); });
  joyEl.addEventListener('pointermove', e => { if (e.pointerId === joyId) joyMove(e); });
  const joyEnd = e => { if (e.pointerId !== joyId) return; joyId = null; joy.x = joy.y = 0; knob.style.transform = ''; };
  joyEl.addEventListener('pointerup', joyEnd); joyEl.addEventListener('pointercancel', joyEnd);

  // ---------------------------------------------------------------- proximity: places + dog
  const pill = document.createElement('button');
  pill.type = 'button'; pill.className = 'prox-pill'; pill.hidden = true;
  pill.innerHTML = '<kbd>E</kbd><span></span>';
  overlay.appendChild(pill);
  let near = null;
  pill.addEventListener('click', () => { unlockSound(); interact(); });
  function interact() { if (!near) return; vib(10); near.act(); }
  function findNear() {
    let best = null, bd = 1e9;
    PLACES.forEach(p => { const d = dist(hero, K.door(p)); if (d < 6.5 && d < bd) { bd = d; best = { label: `Open ${p.name}`, act: () => openPlace(p.id) }; } });
    const dd = dist(hero, C.dog.xy);
    if (dd < 4.5 && dd < bd) best = { label: 'Pet the dog', act: () => dogPet() };
    return best;
  }

  // ---------------------------------------------------------------- dog
  const dog = document.createElement('button');
  dog.type = 'button'; dog.className = 'sprite dog'; dog.setAttribute('aria-label', 'Street dog. Tap to say hi');
  dog.innerHTML = `<svg viewBox="0 0 34 26" aria-hidden="true"><ellipse cx="17" cy="24" rx="12" ry="2.2" fill="rgba(40,30,20,.25)"/>
    <path class="dog__tail" d="M7 11c-3-1-4-4-3-6" stroke="#b88552" stroke-width="2.2" fill="none" stroke-linecap="round"/>
    <path d="M7 10c0-3 4-4 10-4h5c2 0 3 1 3 3v4H7z" fill="#c99561"/><path d="M8 13h3v10H9zM20 13h3v10h-2z" fill="#b88552"/>
    <path d="M22 4c1-2 4-3 7-2l2 3c1 1 1 3-1 3h-4l-2 4h-3z" fill="#c99561"/><path d="M25 2l1-2 2 2z" fill="#8f6640"/><circle cx="28" cy="4.2" r=".8" fill="#2c2825"/></svg>`;
  world.appendChild(dog);
  const [dpx, dpy] = K.project(...C.dog.xy);
  dog.style.transform = `translate(${dpx}px,${dpy}px)`; dog.style.zIndex = Math.round(dpy);
  function bubble(text, gx, gy, z) {
    const b = document.createElement('div'); b.className = 'bubble'; b.textContent = text; overlay.appendChild(b);
    const at = K.project(gx, gy, z);
    const place = () => { const [sx, sy] = toScreen(...at); b.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; };
    place(); bubbles.push(place);
    setTimeout(() => { b.style.opacity = '0'; setTimeout(() => { b.remove(); bubbles.splice(bubbles.indexOf(place), 1); }, 300); }, 1600);
  }
  const bubbles = [];
  function dogAnim() { dog.classList.remove('is-wag'); void dog.offsetWidth; dog.classList.add('is-wag'); }
  function dogBark() { if (A.play('bark', { gap: 0.8 }) || !A.on) { bubble('Bhow! Bhow!', C.dog.xy[0], C.dog.xy[1], 2.6); dogAnim(); } vib([20, 30, 20]); task('dog'); }
  function dogPet() { A.play('whine', { gap: 0.8 }); bubble('Happy tail', C.dog.xy[0], C.dog.xy[1], 2.6); dogAnim(); task('dog'); }
  dog.addEventListener('click', () => { unlockSound(); dist(hero, C.dog.xy) < 4.5 ? dogPet() : dogBark(); });

  // ---------------------------------------------------------------- birds (take off when the hero comes near, land again later)
  const NAME = { koel: 'Koel', crow: 'Crow', myna: 'Myna' };
  const birds = C.birds.map((b, i) => {
    const el = document.createElement('div'); el.className = `sprite bird bird--${b.kind}`;
    const col = b.kind === 'crow' ? '#3a3633' : b.kind === 'koel' ? '#2f3a44' : '#6b4a35';
    el.innerHTML = `<svg viewBox="0 0 14 10" aria-hidden="true"><ellipse cx="7" cy="7" rx="4" ry="2.4" fill="${col}"/><circle cx="10.6" cy="5.4" r="1.7" fill="${col}"/>
      <path d="M12 5.2l1.8.5-1.8.5z" fill="${b.kind === 'myna' ? '#e2b43a' : '#c9a24a'}"/><path class="bird__wing" d="M5 6.5L2.5 2 8 5.5z" fill="${col}"/></svg>`;
    world.appendChild(el);
    const [px, py] = K.project(...b.xy);
    const home = `translate(${px}px,${py}px)${i % 2 ? ' scaleX(-1)' : ''}`;
    el.style.transform = home; el.style.zIndex = Math.round(py);
    return { ...b, el, home, px, py, away: false };
  });
  let lastFlap = 0;
  function startle(b) {
    b.away = true;
    const dx = (b.px > K.project(hero.x, hero.y)[0] ? 1 : -1) * (180 + Math.random() * 120);
    b.el.classList.remove('is-back');
    b.el.classList.add('is-flying');
    b.el.style.transform = `translate(${b.px + dx}px,${b.py - 260 - Math.random() * 80}px)${dx < 0 ? ' scaleX(-1)' : ''}`;
    const d = dist(hero, b.xy), vol = clamp(1.2 - d / 10, 0.3, 1);
    const pan = clamp((b.px - toImage(vw / 2, 0)[0]) / 600, -0.8, 0.8);
    const now = performance.now();
    if (now - lastFlap > 1200) { lastFlap = now; A.play('flap', { vol: vol * 0.7, pan }); setTimeout(() => { if (A.play(b.kind, { vol, pan, gap: 1.2 }) && b.kind === 'koel') task('koel'); }, 180); }
    if (A.on && b.kind !== 'koel') toast(`${NAME[b.kind]} took off`, 1400);
    task('birds');
    setTimeout(() => {   // land again, out of sight of a jump: fade in at home
      b.el.classList.remove('is-flying'); b.el.classList.add('is-back'); b.el.style.transform = b.home;
      b.away = false; b.cool = performance.now() + 4000;
    }, 22000 + Math.random() * 8000);
  }

  // ---------------------------------------------------------------- ambient: far-off rickshaw, temple bell, koel, crow
  (function ambient() {
    setTimeout(() => {
      if (A.on && !document.hidden) {
        const r = Math.random(), pan = Math.random() * 1.6 - 0.8;
        if (r < 0.4) A.play('rickshaw', { vol: 0.35, pan, gap: 10 });
        else if (r < 0.6) A.play('bell', { vol: 0.3, pan, gap: 10 });
        else if (r < 0.85) { if (A.play('koel', { vol: 0.35, pan, gap: 6 })) task('koel'); }
        else A.play('crow', { vol: 0.3, pan, gap: 6 });
      }
      ambient();
    }, 18000 + Math.random() * 30000);
  })();

  // ---------------------------------------------------------------- welcome
  function showWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = false; document.body.classList.add('sheet-open'); $('welcomeWork').focus(); }
  function closeWelcome() {
    $('welcome').hidden = $('welcomeScrim').hidden = true; document.body.classList.remove('sheet-open');
    if (!st.welcomed) { st.welcomed = true; save(); }
  }
  $('welcomeWork').addEventListener('click', () => { unlockSound(); vib(12); closeWelcome(); openPlace(C.welcomeTarget, { walk: true }); });
  $('welcomeLook').addEventListener('click', () => {
    unlockSound(); vib(10); closeWelcome();
    toast(COARSE.matches ? 'Tap anywhere to walk. Drag to look, pinch to zoom.' : 'Click to walk or use WASD. E to interact, R to ride.', 4200);
  });

  // ---------------------------------------------------------------- top controls
  $('overviewBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = false; flyTo(W / 2, H / 2, minS, 900); });
  $('meBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = true; flyTo(...K.project(hero.x, hero.y), Math.max(cam.s, minS * 1.6), 700); });

  // ---------------------------------------------------------------- frame loop
  let follow = true, prev = performance.now(), proxT = 0;
  function frame(now) {
    const dt = Math.min(0.05, (now - prev) / 1000); prev = now;

    if (tween) {
      const k = Math.min(1, (now - tween.t0) / tween.ms), e = ease(k), a = tween.from, b = tween.to;
      cam.x = a.x + (b.x - a.x) * e; cam.y = a.y + (b.y - a.y) * e; cam.s = a.s + (b.s - a.s) * e; applyCam();
      if (k >= 1) tween = null;
    } else if (!drag && !pinch && (Math.abs(vel.x) > 5 || Math.abs(vel.y) > 5)) {
      if (RM.matches) { vel.x = vel.y = 0; }
      else { cam.x += vel.x * dt; cam.y += vel.y * dt; const f = Math.exp(-dt * 5); vel.x *= f; vel.y *= f; applyCam(); }
    }

    // hero movement: direct (keys / stick) or toward a tapped target
    let ix = joy.x, iy = joy.y;
    keys.forEach(c => { ix += KEYMAP[c][0]; iy += KEYMAP[c][1]; });
    const im = Math.min(1, Math.hypot(ix, iy));
    const speed = hero.riding ? C.rideSpeed : C.walkSpeed;
    let mx = 0, my = 0, moving = false;
    if (im > 0.12) {
      // screen right = +u, screen up = +v_ground; back to ground x/y
      const du = ix / (Math.hypot(ix, iy) || 1), dv = -iy / (Math.hypot(ix, iy) || 1);
      mx = (du - dv) / Math.SQRT2 * speed * im * dt; my = (du + dv) / Math.SQRT2 * speed * im * dt;
      moving = true;
    } else if (hero.target) {
      const dx = hero.target[0] - hero.x, dy = hero.target[1] - hero.y, d = Math.hypot(dx, dy), s = speed * dt;
      if (d <= s) { mx = dx; my = dy; hero.target = null; if (!hero.forceRide && hero.riding) setRide(false); }
      else { mx = dx / d * s; my = dy / d * s; }
      moving = true;
    }
    if (moving && (mx || my)) {
      if (K.walkable(hero.x + mx, hero.y + my)) { hero.x += mx; hero.y += my; }
      else if (K.walkable(hero.x + mx, hero.y)) hero.x += mx;
      else if (K.walkable(hero.x, hero.y + my)) hero.y += my;
      else { hero.target = null; moving = false; }
      const [ax, ay] = K.project(0, 0), [bx, by] = K.project(mx, my);
      const ang = Math.atan2(by - ay, bx - ax);
      hero.dir = DIRS[((Math.round(ang / (Math.PI / 4)) % 8) + 8) % 8];
      if (hero.riding) task('ride');
    }
    hero.moving = moving;
    if (moving) hero.phase += dt * (hero.riding ? 1.2 : 1.9);
    A.humSet(moving && hero.riding ? (im > 0.12 ? im : 1) : 0);

    const [hx, hy] = K.project(hero.x, hero.y);
    heroEl.style.transform = `translate(${hx}px,${hy}px)`; heroEl.style.zIndex = Math.round(hy);
    drawHero();

    // camera follows the hero when it nears the edge of the view
    if (moving && follow && !hero.keepCam && !tween && !drag && !pinch) {
      const [sx, sy] = toScreen(hx, hy), mxp = vw * 0.28, myp = vh * 0.28;
      const ox = sx < mxp ? sx - mxp : sx > vw - mxp ? sx - (vw - mxp) : 0;
      const oy = sy < myp ? sy - myp : sy > vh - myp ? sy - (vh - myp) : 0;
      if (ox || oy) { const k = RM.matches ? 1 : Math.min(1, dt * 4); cam.x -= ox * k; cam.y -= oy * k; applyCam(); }
    }

    // birds near the hero take off; pier end
    if (moving) {
      birds.forEach(b => { if (!b.away && !(b.cool > now) && dist(hero, b.xy) < 7) startle(b); });
      if (dist(hero, C.pierEnd) < 3) { if (!st.tasks.pier) toast('End of the pier. A lighthouse goes up here soon.'); task('pier'); }
    }

    if (now - proxT > 120) {
      proxT = now;
      const n = findNear();
      if ((n && n.label) !== (near && near.label)) { near = n; pill.hidden = !n; if (n) pill.querySelector('span').textContent = n.label; }
      near = n;
    }
    if (near) { const [sx, sy] = toScreen(hx, hy - 62); pill.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; }

    if (dirty) {
      dirty = false;
      spots.forEach(s => { const [sx, sy] = toScreen(...s.px); s.b.style.transform = `translate(${sx}px,${sy}px)`; });
      bubbles.forEach(f => f());
    }
    requestAnimationFrame(frame);
  }

  // ---------------------------------------------------------------- boot
  addEventListener('resize', () => { limits(); applyCam(); });
  limits();
  renderPassport();
  setSound(false);
  img.addEventListener('load', () => { img.classList.add('is-ready'); $('loading').hidden = true; }, { once: true });
  img.addEventListener('error', () => { $('loading').textContent = "The city didn't load. Try a refresh."; }, { once: true });
  img.src = C.image.src;

  const startPx = K.project(...C.heroStart);
  cam.s = minS; flyTo(startPx[0], startPx[1] - 80, minS, 0);
  const deep = location.hash.slice(1);
  if (PLACES.some(p => p.id === deep)) openPlace(deep, { instant: true });
  else if (!st.welcomed) showWelcome();
  requestAnimationFrame(frame);

  window.__city = { cam, hero, st, openPlace, closePanel, goTo, project: K.project };   // for the console self-test
  if (/[?&]flowtest/.test(location.search)) { const t = document.createElement('script'); t.src = 'flowtest.js'; document.body.appendChild(t); }
})();
