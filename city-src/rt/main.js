// Option B: the real-time 3D city. Assets from rt_export.py (rt/assets/*.glb, metres, Y-up); HUD markup, styles, config,
// store/progress and sounds are option A's (../web/). City metres: x east, y north, z up -> three: (x, z, -y).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const C = window.CITY_CONFIG, K = window.CityCore, A = window.CityAudio;
const $ = id => document.getElementById(id);
const RM = matchMedia('(prefers-reduced-motion: reduce)');
const COARSE = matchMedia('(hover: none) and (pointer: coarse)');
const PHONE = COARSE.matches || innerWidth < 700;
if (/[?&]flowtest/.test(location.search)) localStorage.removeItem('city.rt.v1');
const store = K.makeStore('city.rt.v1', localStorage);   // own key: option A progress stays separate
const st = store.load();
const save = () => store.save(st);
const vib = p => { if (navigator.vibrate) try { navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const PLACES = K.built();
const T = (x, y, z = 0) => new THREE.Vector3(x, z, -y);
const PAVE = 0.145;   // paving top (m), rt_export PAVE_Z
const t0 = performance.now();

// ---------------------------------------------------------------- icons (small line SVGs, option A set)
const P = {
  stamp: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.3 2.3 4.7-4.9"/>', check: '<path d="M6 12.5l4 4 8-9"/>',
  soundOn: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/>',
  soundOff: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
  expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>', left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>',
  arrow: '<path d="M7 17L17 7M9 7h8v8"/>',
  scooter: '<circle cx="6" cy="17" r="2.5"/><circle cx="18" cy="17" r="2.5"/><path d="M8.5 17h7M15 6h2.5l.5 8.5M18 14.5L15.5 17M6 14.5h5.5l1.5-3"/>',
  walk: '<circle cx="13" cy="4.5" r="1.8"/><path d="M10 21l2.5-6 2.5 2.5V21M12.5 15l.5-6.5-3.5 2-1.5 3M13 8.5l2.5 3 2.5.5"/>',
};
const icon = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${P[k]}</svg>`;
document.querySelectorAll('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });

// ---------------------------------------------------------------- renderer, scene, light (city.py rig: sun az -137, el 38, warm; AgX)
const canvas = $('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !PHONE || devicePixelRatio < 2, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, PHONE ? 1.5 : 2));
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.05;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#e9ddd0');
scene.fog = new THREE.Fog('#e9ddd0', 260, 520);
const camera = new THREE.PerspectiveCamera(28, innerWidth / innerHeight, 1, 900);
const SUN_DIR = new THREE.Vector3(-9.03, 9.65, 8.42).normalize();   // Blender (-9.03, -8.42, 9.65) -> Y-up
const sun = new THREE.DirectionalLight(new THREE.Color(1.0, 0.80, 0.60), 3.1);
sun.castShadow = true;
const SH = PHONE ? 1024 : 2048, SR = 60;   // shadow box follows the view: 120 m square
sun.shadow.mapSize.set(SH, SH);
Object.assign(sun.shadow.camera, { left: -SR, right: SR, top: SR, bottom: -SR, near: 1, far: 400 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
scene.add(sun, sun.target);
scene.add(new THREE.HemisphereLight(new THREE.Color('#dfe8f2'), new THREE.Color('#b9a48e'), 1.15));

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.08;
controls.enablePan = false;
controls.minDistance = 14; controls.maxDistance = 260;
controls.minPolarAngle = THREE.MathUtils.degToRad(28); controls.maxPolarAngle = THREE.MathUtils.degToRad(70);
const EL = THREE.MathUtils.degToRad(35), AZ = THREE.MathUtils.degToRad(-45);   // overview camera: from the south-east, el 35
function setView(target, distance) {
  controls.target.copy(target);
  const off = new THREE.Vector3(Math.cos(EL) * Math.sin(-AZ), Math.sin(EL), Math.cos(EL) * Math.cos(AZ)).multiplyScalar(distance);
  camera.position.copy(target).add(off);
}

// ---------------------------------------------------------------- materials by look (rt_export joins meshes per look)
const uTime = { value: 0 };
function sway(m, amp) {   // tree canopies: slow sway by world position (no loop pulse; wind is always moving)
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      float ph = position.x * 0.35 + position.z * 0.27;
      float h = max(position.y - 1.5, 0.0);
      transformed.x += sin(uTime * 1.1 + ph) * ${amp.toFixed(3)} * h;
      transformed.z += cos(uTime * 0.9 + ph * 1.3) * ${(amp * 0.7).toFixed(3)} * h;`);
  };
  return m;
}
function sea(m) {
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\nvarying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vW = (modelMatrix * vec4(position, 1.0)).xyz;`);
    s.fragmentShader = 'uniform float uTime;\nvarying vec3 vW;\n' + s.fragmentShader.replace('#include <dithering_fragment>', `
      float w = sin(vW.x * 0.42 + uTime * 0.9) * sin(vW.z * 0.31 - uTime * 0.7) + 0.5 * sin((vW.x + vW.z) * 1.3 + uTime * 1.7);
      float near = 1.0 - smoothstep(25.0, 70.0, length(vViewPosition));   // shimmer close by only: far off it banded into streaks
      gl_FragColor.rgb *= 1.0 + near * 0.06 * (w - 0.5);
      gl_FragColor.rgb += vec3(0.05, 0.05, 0.04) * smoothstep(1.1, 1.45, w) * near;
      #include <dithering_fragment>`);
  };
  return m;
}
const MAT = {
  solid: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.86, metalness: 0 }),
  leaf: sway(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, metalness: 0 }), RM.matches ? 0 : 0.012),
  glow: new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: true }),
  glass: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.08, metalness: 0, transparent: true, opacity: 0.42, depthWrite: false }),
  water: sea(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.6, metalness: 0 })),
  pin: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55, metalness: 0, emissive: new THREE.Color('#3a1810') }),
};

// ---------------------------------------------------------------- load (ground first, then the places nearest the start)
const draco = new DRACOLoader().setDecoderPath('/node_modules/three/examples/jsm/libs/draco/');
const loader = new GLTFLoader().setDRACOLoader(draco);
const ADIR = /[?&]src\b/.test(location.search) ? 'assets/src/' : 'assets/';   // ?src = rt_export.py output before rt_bake.py (A/B)
const KEYS = ['ground', 'my_studio', 'nike', 'starbucks', 'my_work', 'mcdonalds', 'travel', 'say_hello', ...(ADIR === 'assets/' ? ['ground_far'] : [])];   // ground_far: rt_bake.py tiles past 95 m from the start
const pins = {};       // place id -> { mesh, base }
const pickables = [];  // ground + places, for tap-to-walk
const props = [], PROP_FAR = PHONE ? 75 : 130;   // small loose parts (rt_bake.py): hidden past this camera distance
const stats = { bytes: 0, loadMs: 0, loaded: 0, failed: [] };
function adopt(key, gltf) {
  gltf.scene.traverse(o => {
    if (!o.isMesh) return;
    const look = (o.name.split('|')[1] || o.material.name.replace('rt_', '')).replace(/^pin_.*/, 'pin');
    o.material = MAT[look] || MAT.solid;
    o.castShadow = look === 'solid' || look === 'leaf' || look === 'pin' || (look === 'prop' && !PHONE);
    if (look === 'prop') { o.geometry.computeBoundingSphere(); props.push(o); }
    o.receiveShadow = look !== 'glow' && look !== 'pin';
    o.matrixAutoUpdate = false; o.updateMatrix();
    if (look === 'pin') {
      const id = key.replace(/_/g, '-');
      o.matrixAutoUpdate = true; o.userData.place = id;
      pins[id] = { mesh: o, base: o.position.y };
    } else pickables.push(o);
  });
  scene.add(gltf.scene);
}
async function loadAll() {
  for (const key of KEYS) {
    const url = `${ADIR}${key}.glb`;
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(res.status);
      const buf = await res.arrayBuffer();
      stats.bytes += buf.byteLength;
      adopt(key, await loader.parseAsync(buf, ''));
      stats.loaded++;
      if (key === 'ground') { $('loading').hidden = true; stats.groundMs = Math.round(performance.now() - t0); }
    } catch (e) { stats.failed.push(key); console.warn('city asset', key, e.message); }
  }
  stats.loadMs = Math.round(performance.now() - t0);
  if (!stats.loaded) $('loading').textContent = "The city didn't load. Try a refresh.";
}

// ---------------------------------------------------------------- walkable: city land, the pier, and not inside a building
const FOOT = { 'starbucks': [7.6, 5.2], 'my-studio': [7.0, 5.5], 'nike': [6.1, 5.9], 'my-work': [6.0, 4.4], 'mcdonalds': [7.6, 5.4], 'travel': [6.0, 4.4], 'say-hello': [6.0, 4.6] };   // layout_plan PLACES footprints
function walkable(x, y) {
  if (x < -165 || x > 115 || y < -95) return false;
  const [a, b, c, d] = C.pier;
  if (x >= a && x <= c && y >= b && y <= d) return true;
  if (y > C.seaY) return false;
  for (const p of C.places) {
    const f = FOOT[p.id]; if (!f) continue;
    if (Math.abs(x - p.xy[0]) < f[0] / 2 + 0.35 && Math.abs(y - p.xy[1]) < f[1] / 2 + 0.35) return false;
  }
  return true;
}

// ---------------------------------------------------------------- hero, scooter, dog: rigged glTF from rt/rig_export.py
// Clips: hero walk/idle/ride, dog walk/idle/wag. Walk clips are in place: timeScale = ground speed / the rig's no-slide speed
// (rig_report.json walk.v_mps), so planted feet stay planted. Walking is 2x the hero's natural pace (a brisk game walk).
const RIG_V = { hero: 1.1494, dog: 1.199 }, WALK_V = 2.3, DOG_MAX = 3.0;
const hero = { x: C.heroStart[0], y: C.heroStart[1], target: null, riding: false, forceRide: false, moving: false, phase: 0, yaw: 0, v: 0 };
const heroG = new THREE.Group(), scootG = new THREE.Group(), dog = new THREE.Group();
scootG.visible = false; heroG.add(scootG); heroG.userData = { scoot: scootG };
scene.add(heroG, dog);
const rig = {};   // name -> { mixer, act: { clip: action }, cur }
function play(r, name, scale = 1, fade = 0.22) {
  if (!r || !r.act[name]) return;
  r.act[name].timeScale = scale;
  if (r.cur === name) return;
  r.act[name].reset().fadeIn(fade).play();
  if (r.cur) r.act[r.cur].fadeOut(fade);
  r.cur = name;
}
async function loadRig(name, group) {
  const g = await loader.loadAsync(`assets/${name}.glb`);
  g.scene.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
  group.add(g.scene);
  if (g.animations.length) {
    const m = new THREE.AnimationMixer(g.scene);
    rig[name] = { mixer: m, act: Object.fromEntries(g.animations.map(c => [c.name, m.clipAction(c)])), cur: null };
    play(rig[name], 'idle', RM.matches ? 0 : 1, 0);
  }
}
const rigsReady = Promise.all([loadRig('hero', heroG), loadRig('scooter', scootG), loadRig('dog', dog)]).catch(e => console.warn('city rig', e.message));

// ---------------------------------------------------------------- toast, sound
let toastT = 0;
function toast(msg, ms = 2600) { const t = $('toast'); t.textContent = msg; t.classList.add('is-on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), ms); }
const soundBtn = $('soundBtn');
function setSound(on, user) {
  A.setOn(on); soundBtn.setAttribute('aria-pressed', String(on));
  soundBtn.setAttribute('aria-label', on ? 'Mute sound' : 'Turn sound on'); soundBtn.innerHTML = icon(on ? 'soundOn' : 'soundOff');
  if (user) { st.sound = on; save(); }
}
let unlocked = false;
function unlockSound() { if (unlocked) return; unlocked = true; A.unlock(); if (st.sound !== false) setSound(true); }
soundBtn.addEventListener('click', () => { unlocked = true; setSound(!A.on, true); vib(10); A.play('tap'); });
addEventListener('pointerdown', unlockSound, { once: true, capture: true });
addEventListener('keydown', unlockSound, { once: true, capture: true });

// ---------------------------------------------------------------- pin hotspots (option A .hotspot buttons, placed over the 3D pins)
const overlay = $('overlay');
const spots = PLACES.map(p => {
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'hotspot'; b.dataset.id = p.id; b.setAttribute('aria-label', `${p.name}: open`);
  b.innerHTML = `<span class="hotspot__label">${p.name}</span>`;
  b.addEventListener('click', () => { unlockSound(); vib(12); A.play('tap'); openPlace(p.id, { walk: true }); });
  b.addEventListener('pointerenter', () => { hoverPin = p.id; });
  b.addEventListener('pointerleave', () => { hoverPin = null; });
  overlay.appendChild(b);
  return { p, b, at: T(p.xy[0], p.xy[1], C.pinZ) };
});
let hoverPin = null;

// ---------------------------------------------------------------- passport (option A logic)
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
  ? 'Tap anywhere to walk. Long trips go by scooter. Drag to turn the city, pinch to zoom. Use the stick to steer and Ride to hop on the scooter.'
  : 'Click anywhere to walk, or use WASD / arrow keys. Long trips go by scooter, or press R to ride. E to interact. Drag to turn the city, scroll to zoom.';
function bump() { const c = $('passportCount'); c.classList.add('is-bump'); setTimeout(() => c.classList.remove('is-bump'), 280); }
function award(kind, id, label) {
  const bag = kind === 'stamp' ? st.stamps : st.tasks;
  if (bag[id]) return;
  bag[id] = Date.now(); save(); renderPassport(); bump(); A.play('stamp'); vib([12, 40, 12]);
  const pr = progressNow();
  toast(`${kind === 'stamp' ? 'Stamped' : 'Done'}: ${label} · ${pr.done}/${pr.total}`);
  if (pr.complete && !st.completeSeen) { st.completeSeen = true; save(); setTimeout(() => openPassport(), 1400); }
}
const task = id => { const t = C.tasks.find(t => t.id === id); if (t) award('task', id, t.label); };
let lastFocus = null;
function openPassport() { lastFocus = document.activeElement; renderPassport(); $('passport').hidden = $('passportScrim').hidden = false; document.body.classList.add('sheet-open'); $('passportTitle').focus(); }
function closePassport() {
  if ($('passport').hidden) return;
  $('passport').hidden = $('passportScrim').hidden = true; document.body.classList.remove('sheet-open');
  if (lastFocus && lastFocus.focus) lastFocus.focus();
}
$('passportBtn').addEventListener('click', () => { vib(10); A.play('tap'); openPassport(); });
$('passportClose').addEventListener('click', closePassport);
$('passportScrim').addEventListener('click', closePassport);
$('doneHello').addEventListener('click', () => { closePassport(); openPlace('say-hello', { walk: true }); });

// ---------------------------------------------------------------- shared content (one source for City + Classic: src/content/site-content.json)
let CONTENT = null;
const contentReady = fetch('/src/content/site-content.json').then(r => r.ok ? r.json() : null).then(j => { CONTENT = j; }).catch(() => {});
const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const abs = href => new URL(href, C.portfolio).href;
function cardHtml(id) {
  const pl = CONTENT && CONTENT.places[id]; if (!pl) return '';
  return pl.sections.map(k => {
    const s = CONTENT.sections[k]; let h = `<section class="pc-sec"><h3>${esc(s.title)}</h3>`;
    if (s.body) h += `<p>${esc(s.body)}</p>`;
    if (s.lines) h += s.lines.map(l => `<p>${esc(l)}</p>`).join('');
    if (k === 'plans') h += `<ul class="pc-list">${s.items.map(i => `<li class="pc-item"><b>${esc(i.name)}</b><span>${esc(i.sub)}</span><div class="pc-price">${esc(i.price)} <small>${esc(i.unit)}</small></div><ul class="pc-feats">${i.feats.map(f => `<li>${esc(f)}</li>`).join('')}</ul></li>`).join('')}</ul>`;
    else if (s.items) h += `<ul class="pc-list">${s.items.map(i => `<li class="pc-item"><b>${i.link ? `<a href="${esc(abs(i.link))}" target="_blank" rel="noopener">${esc(i.name)}</a>` : esc(i.name)}</b><span>${esc(i.desc)}</span></li>`).join('')}</ul>`;
    if (s.cta) h += `<p><a class="btn-primary" href="${esc(CONTENT.booking)}" target="_blank" rel="noopener">${esc(s.cta)}</a></p>`;
    return h + '</section>';
  }).join('');
}
// City | Classic: the two views of one agency site. Classic opens the studio view at the section that matches the open card (position kept both ways: Classic -> City uses #<place-id>)
function classicUrl() {
  const route = (CONTENT && CONTENT.classicRoute) || '#/studio';
  const at = current && CONTENT && CONTENT.places[current.id] && CONTENT.places[current.id].classic;
  return new URL(route + (at ? '?at=' + encodeURIComponent(at) : ''), (CONTENT && CONTENT.classicBase) || location.origin + '/').href;   // same agency site, other view
}
$('modeClassic').addEventListener('click', e => { e.preventDefault(); A.play('tap'); location.href = classicUrl(); });   // href /#/studio stays the no-JS fallback

// ---------------------------------------------------------------- place panel (option A logic; camera glides to the place)
const panel = $('panel');
let current = null, panelFocusBack = null;
const panelOpen = () => !panel.hidden;
const dist = (a, b) => Math.hypot(a.x - (b.x != null ? b.x : b[0]), a.y - (b.y != null ? b.y : b[1]));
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
  $('panelContent').innerHTML = cardHtml(p.id);
  if (panel.hidden) { panel.hidden = false; panel.classList.add('is-entering'); requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.remove('is-entering'))); }
  if (innerWidth <= 640) document.body.classList.add('sheet-open');
  history.replaceState(null, '', '#' + p.id);
  glide(T(p.xy[0], p.xy[1], 2), Math.min(camera.position.distanceTo(controls.target), 48), o.instant ? 0 : 1000);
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

// ---------------------------------------------------------------- camera glide + follow
let tween = null, follow = true;
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function glide(target, distance, ms = 900) {
  const dir = camera.position.clone().sub(controls.target).normalize();
  const to = { t: target.clone(), c: target.clone().add(dir.multiplyScalar(distance)) };
  if (!ms || RM.matches) { controls.target.copy(to.t); camera.position.copy(to.c); tween = null; return; }
  tween = { t0: performance.now(), ms, ft: controls.target.clone(), fc: camera.position.clone(), to };
}

// ---------------------------------------------------------------- ride, walk-to
function setRide(on) {
  hero.riding = on;
  const b = $('rideBtn'); b.setAttribute('aria-pressed', String(on));
  b.querySelector('.ride-btn__label').textContent = on ? 'Walk' : 'Ride';
  b.querySelector('.ride-btn__icon').innerHTML = icon(on ? 'walk' : 'scooter');
  b.setAttribute('aria-label', on ? 'Get off the scooter and walk' : 'Ride the scooter');
  heroG.userData.scoot.visible = on;
}
function toggleRide() { unlockSound(); hero.forceRide = !hero.riding; setRide(hero.forceRide); vib(10); A.play('tap'); }
$('rideBtn').addEventListener('click', toggleRide);
function goTo(x, y, o = {}) { hero.target = [x, y]; hero.keepCam = !!o.keepCam; follow = true; if (!hero.forceRide) setRide(dist(hero, hero.target) > C.rideAfter); }

// ---------------------------------------------------------------- input: tap/click (pins, ground), keys, joystick
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let down = null;
canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
canvas.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8 || performance.now() - down.t > 600) { down = null; return; }
  down = null;
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const pinHit = ray.intersectObjects(Object.values(pins).map(p => p.mesh), false)[0];
  if (pinHit) { A.play('tap'); openPlace(pinHit.object.userData.place, { walk: true }); return; }
  const hit = ray.intersectObjects(pickables, false)[0];
  if (!hit) return;
  const x = hit.point.x, y = -hit.point.z;
  if (hit.object.name.includes('|water|') || y > C.seaY && !walkable(x, y)) { toast("That's the sea. The pier goes out to the lighthouse."); return; }
  if (!walkable(x, y)) { toast("Can't walk in there. Try the door."); return; }
  goTo(x, y);
});
const keys = new Set(), joy = { x: 0, y: 0 };
const KEYMAP = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('welcome').hidden) closeWelcome(); else if (!$('passport').hidden) closePassport(); else closePanel(); return; }
  if (e.target.closest && e.target.closest('input, textarea')) return;
  if (!$('welcome').hidden) { if (e.key === 'Enter' && e.target === document.body) { e.preventDefault(); $('welcomeWork').click(); } return; }
  if (KEYMAP[e.code]) { keys.add(e.code); e.preventDefault(); hero.target = null; follow = true; }
  else if (e.code === 'KeyE' && !e.repeat) interact();
  else if (e.code === 'KeyR' && !e.repeat) toggleRide();
  else if (e.code === 'Backquote') $('stats').classList.toggle('is-on');
}, true);   // capture: OrbitControls' own arrow-key pan never sees the keys
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());
const joyEl = $('joystick'), knob = $('knob');
let joyId = null;
function joyMove(e) {
  const r = joyEl.getBoundingClientRect(), R = r.width / 2;
  let dx = e.clientX - (r.left + R), dy = e.clientY - (r.top + R);
  const m = Math.hypot(dx, dy), lim = R - 12;
  if (m > lim) { dx *= lim / m; dy *= lim / m; }
  knob.style.transform = `translate(${dx}px,${dy}px)`; joy.x = dx / lim; joy.y = dy / lim;
}
joyEl.addEventListener('pointerdown', e => { unlockSound(); joyId = e.pointerId; joyEl.setPointerCapture(e.pointerId); hero.target = null; follow = true; joyMove(e); vib(8); });
joyEl.addEventListener('pointermove', e => { if (e.pointerId === joyId) joyMove(e); });
const joyEnd = e => { if (e.pointerId !== joyId) return; joyId = null; joy.x = joy.y = 0; knob.style.transform = ''; };
joyEl.addEventListener('pointerup', joyEnd); joyEl.addEventListener('pointercancel', joyEnd);

// ---------------------------------------------------------------- proximity pill + dog + birds
const pill = document.createElement('button');
pill.type = 'button'; pill.className = 'prox-pill'; pill.hidden = true; pill.style.pointerEvents = 'auto';
pill.innerHTML = '<kbd>E</kbd><span></span>';
overlay.appendChild(pill);
let near = null;
pill.addEventListener('click', () => { unlockSound(); interact(); });
function interact() { if (!near) return; vib(10); near.act(); }
function findNear() {
  let best = null, bd = 1e9;
  PLACES.forEach(p => { const d = dist(hero, K.door(p)); if (d < 6.5 && d < bd) { bd = d; best = { label: `Open ${p.name}`, act: () => openPlace(p.id) }; } });
  const dd = dist(hero, [dogS.x, dogS.y]);
  if (dd < 4.5 && dd < bd) best = { label: 'Pet the dog', act: () => dogPet() };
  return best;
}
const bubbles = [];
function bubble(text, gx, gy, z) {
  const b = document.createElement('div'); b.className = 'bubble'; b.textContent = text; overlay.appendChild(b);
  const f = { b, at: T(gx, gy, z) }; bubbles.push(f);
  setTimeout(() => { b.style.opacity = '0'; setTimeout(() => { b.remove(); bubbles.splice(bubbles.indexOf(f), 1); }, 300); }, 1600);
}
// dog: waits at C.dog.xy; trots along when the hero comes near (state-tied), wags only while petted
const dogS = { x: C.dog.xy[0], y: C.dog.xy[1], yaw: 0.8, v: 0 };
dog.position.copy(T(dogS.x, dogS.y, PAVE)); dog.rotation.y = dogS.yaw;
let wagUntil = 0;
function dogPet() { A.play('whine', { gap: 0.8 }); bubble('Happy tail', dogS.x, dogS.y, 1.4); wagUntil = performance.now() + 1600; task('dog'); }
const birdMat = { koel: '#2f3a44', crow: '#3a3633', myna: '#6b4a35' };
const birds = C.birds.map(b => {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color: birdMat[b.kind], roughness: 0.8 });
  const body = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), m); body.scale.set(1.6, 0.9, 0.9);
  const wl = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.02, 0.12), m), wr = wl.clone();
  wl.position.set(0, 0.05, 0.1); wr.position.set(0, 0.05, -0.1);
  g.add(body, wl, wr);
  const home = T(b.xy[0], b.xy[1], PAVE + 0.1);
  g.position.copy(home); g.rotation.y = Math.random() * 6;
  scene.add(g);
  return { ...b, g, wl, wr, home, away: 0, vel: new THREE.Vector3(), cool: 0 };
});
let lastFlap = 0;
function startle(b, now) {
  b.away = now; const out = T(b.xy[0] - hero.x, b.xy[1] - hero.y, 0).setY(0).normalize();
  b.vel.set(out.x * 6, 4.5, out.z * 6); b.g.rotation.y = Math.atan2(-out.z, out.x);
  if (now - lastFlap > 1200) { lastFlap = now; A.play('flap', { vol: 0.6 }); setTimeout(() => { if (A.play(b.kind, { vol: 0.7, gap: 1.2 }) && b.kind === 'koel') task('koel'); }, 180); }
  task('birds');
}

// ---------------------------------------------------------------- street life: walkers on pavements, rickshaw + scooters on roads (option A paths)
const WALK = [[-35, 5, -5, 5], [8, 5, 35, 5], [-30, -5, -8, -5], [10, -5, 38, -5], [-30, 50, 10, 50], [15, 42, 55, 42], [-36, -55, -36, -12], [44, -55, 44, -10], [-30, -36, 30, -36], [48, 5, 85, 5]];
const CARS = [{ k: 'auto', a: [-95, 1.75], b: [75, 1.75], axis: 'x', v: 6.5 }, { k: 'scoot', c: '#8fa58b', a: [75, -1.75], b: [-95, -1.75], axis: 'x', v: 8.5 },
  { k: 'scoot', c: '#e8e2d8', a: [-95, 47.4], b: [75, 47.4], axis: 'x', v: 8 }, { k: 'auto', a: [-38.6, -60], b: [-38.6, 40], axis: 'y', v: 6 }];
const CL = ['#8fa58b', '#d89282', '#c9b27a', '#7d8fa3', '#b98aa0', '#e8e2d8', '#6f7a42'];
const walkers = WALK.map((s, i) => {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.22, 0.75, 3, 8), new THREE.MeshStandardMaterial({ color: CL[i % CL.length], roughness: 0.85 }));
  b.position.y = 0.62; const h = new THREE.Mesh(new THREE.SphereGeometry(0.14, 10, 8), new THREE.MeshStandardMaterial({ color: ['#c98f73', '#a8704f', '#8a5a44', '#d9a98d'][i % 4], roughness: 0.7 }));
  h.position.y = 1.36; g.add(b, h); g.traverse(o => { o.castShadow = true; }); scene.add(g);
  return { g, b, s, t: (i * 0.37) % 1, v: 1.1 + (i % 4) * 0.15, len: Math.hypot(s[2] - s[0], s[3] - s[1]), dir: i % 2 ? -1 : 1 };
});
function vehicle(c) {
  const g = new THREE.Group();
  const dk = new THREE.MeshStandardMaterial({ color: '#2c2825', roughness: 0.8 });
  if (c.k === 'auto') {   // auto-rickshaw: yellow lower, green canopy
    const y = new THREE.MeshStandardMaterial({ color: '#e0b84f', roughness: 0.6 }), gr = new THREE.MeshStandardMaterial({ color: '#3f5f55', roughness: 0.6 });
    const low = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.7, 1.3), y); low.position.y = 0.6;
    const top = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.75, 1.3), gr); top.position.set(-0.15, 1.35, 0);
    g.add(low, top);
    [[-0.8, 0.55], [-0.8, -0.55], [1.05, 0]].forEach(([x, z]) => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 0.16, 14), dk); w.rotation.x = Math.PI / 2; w.position.set(x, 0.27, z); g.add(w); });
  } else {
    const m = new THREE.MeshStandardMaterial({ color: c.c, roughness: 0.5 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(1.5, 0.45, 0.42), m); body.position.y = 0.55;
    const rider = new THREE.Mesh(new THREE.CapsuleGeometry(0.2, 0.55, 3, 8), new THREE.MeshStandardMaterial({ color: '#7d8fa3', roughness: 0.8 })); rider.position.set(-0.1, 1.15, 0);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.15, 10, 8), new THREE.MeshStandardMaterial({ color: '#a8704f' })); head.position.set(-0.05, 1.7, 0);
    g.add(body, rider, head);
    [-0.6, 0.6].forEach(x => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 0.25, 0.1, 14), dk); w.rotation.x = Math.PI / 2; w.position.set(x, 0.25, 0); g.add(w); });
  }
  g.traverse(o => { o.castShadow = true; }); scene.add(g);
  return { g, c, t: Math.random(), len: Math.abs(c.b[0] - c.a[0]) };
}
const cars = CARS.map(vehicle);

// ---------------------------------------------------------------- welcome + top controls
function showWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = false; document.body.classList.add('sheet-open'); $('welcomeWork').focus(); }
function closeWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = true; document.body.classList.remove('sheet-open'); if (!st.welcomed) { st.welcomed = true; save(); } }
$('welcomeWork').addEventListener('click', () => { unlockSound(); vib(12); closeWelcome(); openPlace(C.welcomeTarget, { walk: true }); });
$('welcomeLook').addEventListener('click', () => {
  unlockSound(); vib(10); closeWelcome();
  toast(COARSE.matches ? 'Tap anywhere to walk. Drag to turn, pinch to zoom.' : 'Click to walk or use WASD. E to interact, R to ride.', 4200);
});
const OVER = T(-27, 30, 0);
$('overviewBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = false; glide(OVER, 230, 1000); });
$('meBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = true; glide(T(hero.x, hero.y, 1), 34, 700); });

// ---------------------------------------------------------------- frame loop
const v3 = new THREE.Vector3();
const fpsS = []; let fps = 0, prev = performance.now(), proxT = 0, statT = 0;
function screen(p) { v3.copy(p).project(camera); return [(v3.x + 1) / 2 * innerWidth, (1 - v3.y) / 2 * innerHeight, v3.z < 1]; }
function frame(now) {
  const dt = Math.min(0.05, (now - prev) / 1000); prev = now;
  fpsS.push(now); while (fpsS[0] < now - 1000) fpsS.shift(); fps = fpsS.length;
  uTime.value = now / 1000;

  // hero movement: keys / stick move relative to the camera; or toward a tapped target
  let ix = joy.x, iy = joy.y;
  keys.forEach(c => { ix += KEYMAP[c][0]; iy += KEYMAP[c][1]; });
  const im = Math.min(1, Math.hypot(ix, iy)), speed = hero.riding ? C.rideSpeed : WALK_V;
  let mx = 0, my = 0, moving = false;
  if (im > 0.12) {
    camera.getWorldDirection(v3); const fx = v3.x, fy = -v3.z, fl = Math.hypot(fx, fy) || 1;   // camera forward on the ground
    const fwd = [fx / fl, fy / fl], right = [fwd[1], -fwd[0]], n = Math.hypot(ix, iy) || 1;
    mx = (right[0] * ix / n - fwd[0] * iy / n) * speed * im * dt; my = (right[1] * ix / n - fwd[1] * iy / n) * speed * im * dt;
    moving = true;
  } else if (hero.target) {
    const dx = hero.target[0] - hero.x, dy = hero.target[1] - hero.y, d = Math.hypot(dx, dy), s = speed * dt;
    if (d <= s) { mx = dx; my = dy; hero.target = null; if (!hero.forceRide && hero.riding) setRide(false); }
    else { mx = dx / d * s; my = dy / d * s; }
    moving = true;
  }
  if (moving && (mx || my)) {
    const ox = hero.x, oy = hero.y;
    if (walkable(hero.x + mx, hero.y + my)) { hero.x += mx; hero.y += my; }
    else if (walkable(hero.x + mx, hero.y)) hero.x += mx;
    else if (walkable(hero.x, hero.y + my)) hero.y += my;
    else { hero.target = null; moving = false; }
    if (hero.x !== ox || hero.y !== oy) hero.yaw = Math.atan2(hero.x - ox, -(hero.y - oy));   // local +z (shirt side) faces the move
    if (hero.riding) task('ride');
  }
  hero.moving = moving;
  if (moving) hero.phase += dt * (hero.riding ? 1.2 : 1.9);
  A.humSet(moving && hero.riding ? (im > 0.12 ? im : 1) : 0);
  const prevHero = heroG.position.clone();
  hero.v += ((dt ? Math.hypot(heroG.position.x - T(hero.x, hero.y).x, heroG.position.z - T(hero.x, hero.y).z) / dt : 0) - hero.v) * Math.min(1, dt * 12);
  heroG.position.copy(T(hero.x, hero.y, PAVE));
  if (hero.riding) play(rig.hero, 'ride'); else if (moving && hero.v > 0.15) play(rig.hero, 'walk', hero.v / RIG_V.hero); else play(rig.hero, 'idle', RM.matches ? 0 : 1);
  const dy = hero.yaw - heroG.rotation.y;   // turn the shortest way
  heroG.rotation.y += Math.atan2(Math.sin(dy), Math.cos(dy)) * Math.min(1, dt * 10);

  // camera: glide tween, else follow the hero by moving target + camera together
  if (tween) {
    const k = Math.min(1, (now - tween.t0) / tween.ms), e = ease(k);
    controls.target.lerpVectors(tween.ft, tween.to.t, e); camera.position.lerpVectors(tween.fc, tween.to.c, e);
    if (k >= 1) tween = null;
  } else if (follow && !hero.keepCam && moving) {
    v3.copy(heroG.position).setY(1).sub(controls.target).multiplyScalar(RM.matches ? 1 : Math.min(1, dt * 3));
    controls.target.add(v3); camera.position.add(v3);
  }
  controls.update();
  // shadow box follows the view target
  sun.target.position.copy(controls.target); sun.position.copy(controls.target).addScaledVector(SUN_DIR, 150);
  for (const o of props) o.visible = o.geometry.boundingSphere.center.distanceTo(camera.position) - o.geometry.boundingSphere.radius < PROP_FAR;

  // pins: lift a little while hovered (state-tied, no idle loop)
  for (const id in pins) { const p = pins[id], up = hoverPin === id ? 0.35 : 0; p.mesh.position.y += (p.base + up - p.mesh.position.y) * Math.min(1, dt * 8); }

  // dog tail wag only while petted
  {
    const home = C.dog.xy, near9 = dist(hero, home) < 10 && !hero.riding;
    const sy = Math.sin(hero.yaw), cy = Math.cos(hero.yaw);   // hero forward (sy, -cy), right (-cy, -sy): the dog keeps behind-right
    const off = near9 ? [hero.x - sy * 1.3 - cy * 0.9, hero.y + cy * 1.3 - sy * 0.9] : home;
    const dx = off[0] - dogS.x, dy = off[1] - dogS.y, d = Math.hypot(dx, dy);
    const want = d > 0.5 ? Math.min(DOG_MAX, d * 1.6) : 0;
    dogS.v += (want - dogS.v) * Math.min(1, dt * 6);
    if (dogS.v > 0.05 && d > 0.05) {
      const s = Math.min(d, dogS.v * dt), nx = dogS.x + dx / d * s, ny = dogS.y + dy / d * s;
      if (walkable(nx, ny)) { dogS.x = nx; dogS.y = ny; dogS.yaw = Math.atan2(dx, -dy); } else dogS.v = 0;
    }
    dog.position.copy(T(dogS.x, dogS.y, PAVE));
    const dr = dogS.yaw - dog.rotation.y; dog.rotation.y += Math.atan2(Math.sin(dr), Math.cos(dr)) * Math.min(1, dt * 8);
    if (dogS.v > 0.12) play(rig.dog, 'walk', dogS.v / RIG_V.dog);
    else play(rig.dog, now < wagUntil ? 'wag' : 'idle', RM.matches && now >= wagUntil ? 0 : 1);
    for (const k in rig) rig[k].mixer.update(dt);
  }

  // birds
  birds.forEach(b => {
    if (!b.away) { if (moving && now > b.cool && dist(hero, b.xy) < 7) startle(b, now); return; }
    const t = (now - b.away) / 1000;
    if (t < 9) { b.g.position.addScaledVector(b.vel, dt); const f = Math.sin(now / 45) * 0.9; b.wl.rotation.x = f; b.wr.rotation.x = -f; }
    else if (t > 24) { b.g.position.copy(b.home); b.wl.rotation.x = b.wr.rotation.x = 0; b.away = 0; b.cool = now + 4000; }
  });

  // street life
  if (!RM.matches) {
    walkers.forEach(w => {
      w.t += w.v * dt / w.len; if (w.t > 1) { w.t = 0; w.dir *= -1; }
      const s = w.s, f = w.dir > 0 ? w.t : 1 - w.t;
      w.g.position.copy(T(s[0] + (s[2] - s[0]) * f, s[1] + (s[3] - s[1]) * f, PAVE + Math.abs(Math.sin(w.t * w.len * 1.7)) * 0.04));
      w.g.rotation.y = Math.atan2((s[2] - s[0]) * w.dir, (s[3] - s[1]) * w.dir) + Math.PI;
    });
    cars.forEach(it => {
      const c = it.c; it.t += c.v * dt / it.len; if (it.t > 1) it.t -= 1;
      const p = c.a[0] + (c.b[0] - c.a[0]) * it.t;
      it.g.position.copy(c.axis === 'x' ? T(p, c.a[1], 0.04) : T(c.a[0], p, 0.04));
      const sgn = Math.sign(c.b[0] - c.a[0]);
      it.g.rotation.y = c.axis === 'x' ? (sgn > 0 ? 0 : Math.PI) : (sgn > 0 ? Math.PI / 2 : -Math.PI / 2);
    });
  }

  // pier end
  if (moving && dist(hero, C.pierEnd) < 3) { if (!st.tasks.pier) toast('End of the pier. A lighthouse goes up here soon.'); task('pier'); }

  // proximity pill
  if (now - proxT > 120) {
    proxT = now;
    const n = findNear();
    if ((n && n.label) !== (near && near.label)) { pill.hidden = !n; if (n) pill.querySelector('span').textContent = n.label; }
    near = n;
  }
  renderer.render(scene, camera);

  // DOM overlays after the camera moved
  if (near) { const [sx, sy] = screen(v3.copy(heroG.position).setY(2.3)); pill.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; }
  spots.forEach(s => { const [sx, sy, ok] = screen(s.at); s.b.style.transform = `translate(${sx}px,${sy}px)`; s.b.style.visibility = ok ? '' : 'hidden'; });
  bubbles.forEach(f => { const [sx, sy] = screen(f.at); f.b.style.transform = `translate(${sx}px,${sy}px) translate(-50%,-100%)`; });

  if (now - statT > 500) {
    statT = now;
    const i = renderer.info.render;
    Object.assign(window.__rt.stats, { fps, calls: i.calls, tris: i.triangles });
    $('stats').textContent = `${fps} fps · ${i.calls} draws · ${(i.triangles / 1000).toFixed(0)}k tris\n${(stats.bytes / 1048576).toFixed(1)} MB · load ${stats.loadMs || '…'} ms`;
  }
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- boot
function resize() { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight, false); }
addEventListener('resize', resize); resize();
renderPassport(); setSound(false);
setView(T(hero.x, hero.y, 1), 40);
if (/[?&]stats/.test(location.search)) $('stats').classList.add('is-on');
window.__rt = { rig, rigsReady, dogS, props, heroG, dog, scootG, classicUrl, content: () => CONTENT, stats, renderer, scene, camera, controls, hero, st, openPlace, closePanel, goTo, walkable, pins, glide, T };
Object.assign(stats, { fps: 0 });
Promise.all([loadAll(), contentReady]).then(() => {
  const deep = location.hash.slice(1);
  if (PLACES.some(p => p.id === deep)) openPlace(deep, { instant: true });
  else if (!st.welcomed) showWelcome();
});
requestAnimationFrame(frame);
