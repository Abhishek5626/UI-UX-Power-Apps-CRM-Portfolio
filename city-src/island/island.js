// Island world (stage 1): one cut-stone plinth in calm water holding my places. Built for the browser from the start:
// island.glb = ground (one Cycles lightmap) + static/trees/boat (Cycles light baked into vertex colour, unlit here).
// Only moving things are lit in real time (hero, pins). Panel/passport/welcome logic copied from rt/main.js (option A);
// rt/hud.js adds the card details through window.__rt.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const C = window.CITY_CONFIG, K = window.CityCore, A = window.CityAudio;
const $ = id => document.getElementById(id);
const RM = matchMedia('(prefers-reduced-motion: reduce)');
const COARSE = matchMedia('(hover: none) and (pointer: coarse)');
const PHONE = COARSE.matches || innerWidth < 700;
const store = K.makeStore('city.island.v1', localStorage);
const st = store.load();
const save = () => store.save(st);
const vib = p => { if (navigator.vibrate) try { navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };
const T = (x, y, z = 0) => new THREE.Vector3(x, z, -y);   // Blender (x, y, z) -> three
const t0 = performance.now();
const stats = { bytes: 0 };

// ---------------------------------------------------------------- icons (rt/main.js set)
const P = {
  stamp: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.3 2.3 4.7-4.9"/>', check: '<path d="M6 12.5l4 4 8-9"/>',
  soundOn: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/>',
  soundOff: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
  expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>', left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>',
  arrow: '<path d="M7 17L17 7M9 7h8v8"/>',
};
const icon = k => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${P[k]}</svg>`;
document.querySelectorAll('[data-icon]').forEach(el => { el.innerHTML = icon(el.dataset.icon); });

// ---------------------------------------------------------------- renderer + light (island/TECH_TEARDOWN.md: the reference's set-up)
const canvas = $('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
let dpr = Math.min(devicePixelRatio, 2);
renderer.setPixelRatio(dpr);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene();
const SKY_TOP = new THREE.Color('#f3e8da'), SKY_BOT = new THREE.Color('#cfe0dc');   // same gradient as the page background (CSS)
document.body.style.background = `linear-gradient(#${SKY_TOP.getHexString()}, #${SKY_BOT.getHexString()})`;
const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.5, 600);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true; controls.dampingFactor = 0.08; controls.enablePan = false;
controls.minDistance = 14; controls.maxDistance = 200;
controls.minPolarAngle = THREE.MathUtils.degToRad(28); controls.maxPolarAngle = THREE.MathUtils.degToRad(62);

scene.add(new THREE.HemisphereLight('#f8f1e6', '#9f907f', 1.45));
const SUN_DIR = T(-10, -5.5, 8.6).normalize();   // low sun from the screen's upper left (island.py)
const sun = new THREE.DirectionalLight('#ffe1bd', 2.5);
sun.castShadow = true;
sun.shadow.mapSize.set(PHONE ? 1024 : 2048, PHONE ? 1024 : 2048);
Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 22, bottom: -22, near: 1, far: 140 });   // tight box, follows the hero
sun.shadow.bias = -5e-5; sun.shadow.normalBias = 0.02; sun.shadow.radius = 3;
scene.add(sun, sun.target);
const fill = new THREE.DirectionalLight('#b7c6e6', 0.6); fill.position.copy(T(8, 10, 6)); scene.add(fill);
function aimSun(c) { sun.target.position.copy(c); sun.position.copy(c).addScaledVector(SUN_DIR, 60); sun.target.updateMatrixWorld(); }

// ---------------------------------------------------------------- water: meshStandard patched (onBeforeCompile), blends into the screen-space sky gradient
const uTime = { value: 0 };
let ISL = null;
const uBox = { value: new THREE.Vector3(30, 24, 6) }, uRes = { value: new THREE.Vector2(1, 1) };
const waterMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.35, metalness: 0, transparent: false });
waterMat.onBeforeCompile = s => {
  Object.assign(s.uniforms, { uTime, uBox, uRes, uTop: { value: SKY_TOP }, uBot: { value: SKY_BOT } });
  s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  s.fragmentShader = `uniform float uTime; uniform vec3 uBox; uniform vec2 uRes; uniform vec3 uTop, uBot; varying vec3 vW;
    float sdBox(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
    ` + s.fragmentShader
    .replace('#include <color_fragment>', `#include <color_fragment>
      vec2 wp = vec2(vW.x, -vW.z);
      float wd = sdBox(wp, uBox.xy, uBox.z);
      float band = smoothstep(0.8, 1.0, fract(wd * 0.3 - uTime * 0.1)) * exp(-wd * 0.2);
      vec3 wc = mix(vec3(0.17, 0.36, 0.35), vec3(0.07, 0.19, 0.23), smoothstep(0.0, 18.0, wd));   // shallow #a5cbc3-ish -> deep #6b97a1-ish (linear)
      wc = mix(wc, vec3(0.92, 0.89, 0.82), (smoothstep(1.0, 0.0, wd) * 0.7 + band * 0.25));   // foam rim at the stone + slow rings
      diffuseColor.rgb = wc;`)
    .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      float r1 = sin(wp.x * 0.8 + uTime * 0.7) * sin(wp.y * 0.65 - uTime * 0.5), r2 = sin((wp.x - wp.y) * 1.3 + uTime * 1.1);
      normal = normalize(normal + (mat3(viewMatrix) * vec3(r1 * 0.03 + r2 * 0.015, 0.0, r2 * 0.03)));`)
    .replace('#include <dithering_fragment>', `#include <dithering_fragment>
      vec3 sky = mix(uBot, uTop, gl_FragCoord.y / uRes.y);
      gl_FragColor.rgb = mix(gl_FragColor.rgb, sky, smoothstep(40.0, 140.0, wd));`);
};
const water = new THREE.Mesh(new THREE.PlaneGeometry(500, 500, 1, 1).rotateX(-Math.PI / 2), waterMat);
water.receiveShadow = true;
scene.add(water);

// ---------------------------------------------------------------- load the island
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).setDRACOLoader(new DRACOLoader().setDecoderPath('/node_modules/three/examples/jsm/libs/draco/gltf/'));   // island: meshopt; hero (rt): Draco
const pickables = [];
let trees = null, boat = null;
function trackBytes(url) { return fetch(url, { method: 'HEAD' }).then(r => { stats.bytes += +(r.headers.get('content-length') || 0); }).catch(() => {}); }
function sway(m) {   // crowns lean with the wind by height above the trunk (state of the wind: always moving, slow)
  m.onBeforeCompile = s => {
    s.uniforms.uTime = uTime;
    s.vertexShader = 'uniform float uTime;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec4 wp = modelMatrix * vec4(transformed, 1.0);
      float k = smoothstep(2.4, 4.4, wp.y);
      float ph = wp.x * 0.21 + wp.z * 0.17;
      transformed.x += k * (0.07 * sin(uTime * 1.1 + ph) + 0.035 * sin(uTime * 2.3 + ph * 1.7));
      transformed.z += k * 0.05 * sin(uTime * 0.9 + ph * 1.3);`);
  };
}
async function loadIsland() {
  ISL = await (await fetch('assets/island.json')).json();
  uBox.value.set(...ISL.plinth);
  const g = await loader.loadAsync('assets/island.glb');
  g.scene.traverse(o => {
    if (!o.isMesh) return;
    const old = o.material;   // PaletteMaterial x COLOR_0 (flat colour x baked AO), lit in real time
    o.material = new THREE.MeshStandardMaterial({ map: old.map || null, color: old.map ? '#ffffff' : old.color, vertexColors: true, roughness: 0.9, metalness: 0 });
    o.castShadow = o.receiveShadow = true;
    if (o.name.startsWith('static')) pickables.push(o);
    if (o.name.startsWith('trees')) { trees = o; sway(o.material); }
    old.dispose();
  });
  g.scene.traverse(o => { if (o.name.startsWith('boat')) boat = o; });
  if (boat) { boat.userData.base = boat.position.clone(); boat.material.side = THREE.DoubleSide; }   // open hull: seen from inside
  scene.add(g.scene);
}

// ---------------------------------------------------------------- places on the island (config ids; positions from island.json)
const KEY = { 'my-studio': 'my_studio', 'my-work': 'my_work', 'say-hello': 'say_hello', travel: 'travel', nike: 'nike' };
let PLACES = [];
function placesFromIsland() {
  for (const p of C.places) {
    const b = ISL.places[KEY[p.id]];
    p.built = !!b;
    if (b) { p.xy = [b.x, b.y]; p.door = [b.x, b.y - b.d / 2 - 1.4]; p.box = b; }
  }
  C.tasks = C.tasks.filter(t => ['birds', 'koel', 'pier'].includes(t.id));
  PLACES = K.built();
}

// pins: a small red map pin above each place; lifts while hovered (state-tied, no idle loop)
const pins = {};
const pinMat = new THREE.MeshStandardMaterial({ color: '#d4473a', roughness: 0.6 });
function makePins() {
  const head = new THREE.SphereGeometry(0.55, 20, 14), tip = new THREE.ConeGeometry(0.42, 0.9, 16).rotateX(Math.PI);
  tip.translate(0, -0.62, 0);
  const dot = new THREE.SphereGeometry(0.2, 12, 8).translate(0, 0, 0.47);
  for (const p of PLACES) {
    const g = new THREE.Group();
    g.add(new THREE.Mesh(head, pinMat), new THREE.Mesh(tip, pinMat), new THREE.Mesh(dot, new THREE.MeshStandardMaterial({ color: '#fff4ea', roughness: 0.9 })));
    const base = ISL.top + p.box.h + 1.6;
    g.position.copy(T(p.xy[0], p.xy[1], base));
    g.children.forEach(m => { m.userData.place = p.id; });
    scene.add(g);
    pins[p.id] = { g, base };
  }
}

// ---------------------------------------------------------------- hero (rt rig, walk clip at its no-slide speed)
const RIG_V = 1.1494 * 1.4, WALK_V = 1.4 * 1.4;   // rig no-slide speed x HERO_S
const hero = { x: 0, y: -10, target: null, yaw: 0, v: 0 };
const HERO_S = 1.4;   // toy scale: the character reads big next to the buildings (DESIGN_LANGUAGE 6)
const heroG = new THREE.Group(); heroG.scale.setScalar(HERO_S); scene.add(heroG);
let mixer = null; const act = {}; let cur = null;
function play(name, scale = 1) {
  if (!act[name]) return; act[name].timeScale = scale;
  if (cur === name) return; act[name].reset().fadeIn(0.22).play(); if (cur) act[cur].fadeOut(0.22); cur = name;
}
const blob = new THREE.Mesh(new THREE.CircleGeometry(0.55, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
  transparent: true, depthWrite: false, toneMapped: false,
  map: (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d');
    const gr = x.createRadialGradient(32, 32, 2, 32, 32, 32); gr.addColorStop(0, 'rgba(40,30,20,.55)'); gr.addColorStop(1, 'rgba(40,30,20,0)');
    x.fillStyle = gr; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })(),
}));
blob.scale.set(1.25, 1, 1); blob.visible = false;   // real-time shadow now; kept for phones if shadows go off
const rigReady = loader.loadAsync('../rt/assets/hero.glb').then(g => {
  g.scene.traverse(o => { if (o.isMesh) { o.frustumCulled = false; o.castShadow = true; } });
  heroG.add(g.scene);
  mixer = new THREE.AnimationMixer(g.scene);
  g.animations.forEach(c => { act[c.name] = mixer.clipAction(c); });
  play('idle');
}).catch(e => console.warn('hero', e.message));

function walkable(x, y) {
  if (!ISL) return false;
  const [hx, hy, r] = ISL.plinth, m = 1.3;   // stay inside the kerb
  const qx = Math.abs(x) - (hx - m) + r, qy = Math.abs(y) - (hy - m) + r;
  if (Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - r > 0) {
    return Math.abs(x) < 1.2 && y < -hy + 1 && y > -hy - 8;   // the pier
  }
  for (const b of Object.values(ISL.places)) if (Math.abs(x - b.x) < b.w / 2 + 0.3 && Math.abs(y - b.y) < b.d / 2 + 0.3) return false;
  for (const [tx, ty] of ISL.trees) if (Math.hypot(x - tx, y - ty) < 0.45) return false;
  return true;
}

// ---------------------------------------------------------------- birds: a small flock circling slowly; flies off when tapped near
const birds = [];
function makeBirds() {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0.18, -0.42, 0, -0.08, 0, 0.03, -0.12, 0, 0, 0.18, 0.42, 0, -0.08, 0, 0.03, -0.12], 3));
  geo.computeVertexNormals();
  const m = new THREE.MeshBasicMaterial({ color: '#3b3f46', side: THREE.DoubleSide });
  for (let i = 0; i < 7; i++) {
    const b = new THREE.Mesh(geo, m); b.userData = { r: 9 + i * 1.3, h: 11 + (i % 3) * 1.2, ph: i * 0.9, sp: 0.16 + (i % 2) * 0.03 };
    scene.add(b); birds.push(b);
  }
}
let birdBoost = 0;

// ---------------------------------------------------------------- toast, sound, hotspots, passport, panel (rt/main.js option A logic)
let toastT = 0;
function toast(msg, ms = 2600) { const t = $('toast'); t.textContent = msg; t.classList.add('is-on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('is-on'), ms); }
const soundBtn = $('soundBtn');
function setSound(on, user) {
  A.setOn(on); soundBtn.setAttribute('aria-pressed', String(on));
  soundBtn.setAttribute('aria-label', on ? 'Mute sound' : 'Turn sound on'); soundBtn.innerHTML = icon(on ? 'soundOn' : 'soundOff');
  if (user) { st.sound = on; save(); }
}
let unlocked = false;
function unlockSound() { if (unlocked) return; unlocked = true; A.unlock(); if (st.sound === true) setSound(true); }
soundBtn.addEventListener('click', () => { unlocked = true; setSound(!A.on, true); vib(10); A.play('tap'); if (A.on) task('koel'); });
addEventListener('pointerdown', unlockSound, { once: true, capture: true });
addEventListener('keydown', unlockSound, { once: true, capture: true });

let spots = [], hoverPin = null;
function makeSpots() {
  spots = PLACES.map(p => {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'hotspot'; b.dataset.id = p.id; b.setAttribute('aria-label', `${p.name}: open`);
    b.innerHTML = `<span class="hotspot__label">${p.name}</span>`;
    b.addEventListener('click', () => { unlockSound(); vib(12); A.play('tap'); openPlace(p.id, { walk: true }); });
    b.addEventListener('pointerenter', () => { hoverPin = p.id; });
    b.addEventListener('pointerleave', () => { hoverPin = null; });
    $('overlay').appendChild(b);
    return { p, b, at: pins[p.id].g.position };
  });
}

const progressNow = () => K.progress(st);
function renderPassport() {
  const pr = progressNow();
  $('passportCount').textContent = `${pr.done}/${pr.total}`;
  $('passportBtn').setAttribute('aria-label', `Passport, ${pr.done} of ${pr.total} done`);
  $('stampGrid').innerHTML = PLACES.map(p =>
    `<li class="stamp ${st.stamps[p.id] ? 'is-stamped' : ''}"><button type="button" data-go="${p.id}" aria-label="${p.name}${st.stamps[p.id] ? ', stamped' : ', not visited yet'}"><span class="stamp__mark">${icon('check')}</span><span>${p.name}</span></button></li>`).join('');
  $('taskList').innerHTML = C.tasks.map(t =>
    `<li class="task ${st.tasks[t.id] ? 'is-done' : ''}"><span class="task__box">${icon('check')}</span><span class="task__label">${t.label}</span><span class="sr-only">${st.tasks[t.id] ? '(done)' : ''}</span></li>`).join('');
  $('passportDone').hidden = !pr.complete;
  spots.forEach(s => s.b.classList.toggle('is-stamped', !!st.stamps[s.p.id]));
}
$('stampGrid').addEventListener('click', e => { const b = e.target.closest('[data-go]'); if (b) { closePassport(); openPlace(b.dataset.go, { walk: true }); } });
$('helpText').textContent = COARSE.matches
  ? 'Tap anywhere to walk. Tap a red pin to open a place. Drag to turn the island, pinch to zoom.'
  : 'Click anywhere to walk, or use WASD / arrow keys. Click a red pin to open a place. Drag to turn the island, scroll to zoom.';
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
let current = null, panelFocusBack = null;
function classicUrl() {
  const route = (CONTENT && CONTENT.classicRoute) || '#/studio';
  const at = current && CONTENT && CONTENT.places[current.id] && CONTENT.places[current.id].classic;
  return new URL(route + (at ? '?at=' + encodeURIComponent(at) : ''), (CONTENT && CONTENT.classicBase) || location.origin + '/').href;
}
$('modeClassic').addEventListener('click', e => { e.preventDefault(); A.play('tap'); location.href = classicUrl(); });
const panel = $('panel');
const panelOpen = () => !panel.hidden;
function openPlace(id, o = {}) {
  const p = PLACES.find(p => p.id === id); if (!p) return;
  const i = PLACES.indexOf(p);
  if (!panelOpen()) panelFocusBack = document.activeElement;
  current = p;
  $('panelKind').textContent = p.kind; $('panelTitle').textContent = p.name; $('panelStory').textContent = p.story || '';
  const link = $('panelLink');
  link.hidden = !p.link; $('panelSoon').hidden = !!p.link;
  if (p.link) { link.href = new URL(p.link, C.portfolio).href; $('panelLinkLabel').textContent = p.linkLabel || 'View case study'; }
  $('panelStep').textContent = `${i + 1} of ${PLACES.length}`;
  $('panelContent').innerHTML = cardHtml(p.id);
  if (panel.hidden) { panel.hidden = false; panel.classList.add('is-entering'); requestAnimationFrame(() => requestAnimationFrame(() => panel.classList.remove('is-entering'))); }
  if (innerWidth <= 640) document.body.classList.add('sheet-open');
  history.replaceState(null, '', '#' + p.id);
  glide(T(p.xy[0], p.xy[1], ISL.top + 2), Math.min(camera.position.distanceTo(controls.target), 46), o.instant ? 0 : 1000);
  award('stamp', p.id, p.name);
  if (o.walk) goTo(...p.door);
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

// ---------------------------------------------------------------- camera glide
let tween = null, follow = false;
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function glide(target, distance, ms = 900) {
  const dir = camera.position.clone().sub(controls.target).normalize();
  const to = { t: target.clone(), c: target.clone().add(dir.multiplyScalar(distance)) };
  if (!ms || RM.matches) { controls.target.copy(to.t); camera.position.copy(to.c); tween = null; return; }
  tween = { t0: performance.now(), ms, ft: controls.target.clone(), fc: camera.position.clone(), to };
}
function goTo(x, y) { hero.target = [x, y]; }
const HOME = () => T(0, -1, ISL.top);
const homeDist = () => {   // fit the plinth's width (+ a little water) on any screen
  const hf = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * camera.aspect);
  return Math.max(78, ((ISL ? ISL.plinth[0] : 30) + 3) / Math.tan(hf / 2));
};
$('overviewBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = false; glide(HOME(), homeDist(), 1000); });
$('meBtn').addEventListener('click', () => { vib(8); A.play('tap'); follow = true; glide(T(hero.x, hero.y, ISL.top + 1), 26, 700); });

// ---------------------------------------------------------------- input
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let down = null;
canvas.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
canvas.addEventListener('pointerup', e => {
  if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 8 || performance.now() - down.t > 600) { down = null; return; }
  down = null;
  ndc.set(e.clientX / innerWidth * 2 - 1, -(e.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const pinHit = ray.intersectObjects(Object.values(pins).map(p => p.g), true)[0];
  if (pinHit) { A.play('tap'); openPlace(pinHit.object.userData.place, { walk: true }); return; }
  for (const b of birds) if (ray.ray.distanceToPoint(b.position) < 3) { birdBoost = 1; task('birds'); break; }
  const hit = ray.intersectObjects(pickables, false)[0];
  if (!hit) { toast('That is the water. The pier goes out a little way.'); return; }
  const x = hit.point.x, y = -hit.point.z;
  if (!walkable(x, y)) { toast("Can't walk there. Try the paving."); return; }
  goTo(x, y);
});
const keys = new Set();
const KEYMAP = { KeyW: [0, 1], ArrowUp: [0, 1], KeyS: [0, -1], ArrowDown: [0, -1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (!$('welcome').hidden) closeWelcome(); else if (!$('passport').hidden) closePassport(); else closePanel(); return; }
  if (!$('welcome').hidden) return;
  if (KEYMAP[e.code]) { keys.add(e.code); e.preventDefault(); hero.target = null; }
  else if (e.code === 'Backquote') $('stats').classList.toggle('is-on');
}, true);
addEventListener('keyup', e => keys.delete(e.code));
addEventListener('blur', () => keys.clear());

// ---------------------------------------------------------------- welcome
function showWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = false; document.body.classList.add('sheet-open'); $('welcomeWork').focus(); }
function closeWelcome() { $('welcome').hidden = $('welcomeScrim').hidden = true; document.body.classList.remove('sheet-open'); if (!st.welcomed) { st.welcomed = true; save(); } }
$('welcomeWork').addEventListener('click', () => { unlockSound(); vib(12); closeWelcome(); openPlace(C.welcomeTarget, { walk: true }); });
$('welcomeLook').addEventListener('click', () => { unlockSound(); vib(10); closeWelcome(); toast(COARSE.matches ? 'Tap anywhere to walk. Drag to turn, pinch to zoom.' : 'Click to walk or use WASD. Drag to turn, scroll to zoom.', 4200); });

// ---------------------------------------------------------------- frame loop
const v3 = new THREE.Vector3();
const fpsS = []; let fps = 0, prev = performance.now(), statT = 0, dprT = -3;
function screen(p) { v3.copy(p).project(camera); return [(v3.x + 1) / 2 * innerWidth, (1 - v3.y) / 2 * innerHeight, v3.z < 1]; }
function frame(now) {
  const dt = Math.min(0.05, (now - prev) / 1000); prev = now;
  fpsS.push(dt); if (fpsS.length > 60) fpsS.shift(); fps = Math.round(fpsS.length / fpsS.reduce((a, b) => a + b, 0));
  if (!RM.matches) uTime.value = now / 1000;

  // hero: keys steer (camera-relative), else walk to the target
  let mx = 0, my = 0;
  keys.forEach(k => { mx += KEYMAP[k][0]; my += KEYMAP[k][1]; });
  if (mx || my) {
    const f = new THREE.Vector3().subVectors(controls.target, camera.position); const fx = f.x, fy = -f.z, fl = Math.hypot(fx, fy) || 1;
    const dx = (fx / fl) * my + (fy / fl) * mx, dy = (fy / fl) * my - (fx / fl) * mx; mx = dx; my = dy;
  } else if (hero.target) {
    mx = hero.target[0] - hero.x; my = hero.target[1] - hero.y;
    if (Math.hypot(mx, my) < 0.15) { hero.target = null; mx = my = 0; }
  }
  const len = Math.hypot(mx, my);
  if (len > 0 && ISL) {
    const s = Math.min(WALK_V * dt, len), ux = mx / len, uy = my / len;
    let nx = hero.x + ux * s, ny = hero.y + uy * s;
    if (!walkable(nx, ny)) { if (walkable(nx, hero.y)) ny = hero.y; else if (walkable(hero.x, ny)) nx = hero.x; else { nx = hero.x; ny = hero.y; hero.target = null; } }
    const moved = Math.hypot(nx - hero.x, ny - hero.y);
    hero.x = nx; hero.y = ny;
    if (moved > 1e-4) {
      const yaw = Math.atan2(ux, uy); let d = yaw - hero.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); hero.yaw += d * Math.min(1, dt * 10);
      play('walk', WALK_V / RIG_V);
      if (hero.y < -ISL.plinth[1] - 6) task('pier');
    } else play('idle');
  } else play('idle');
  const zTop = ISL ? (hero.y < -ISL.plinth[1] + 0.6 ? ISL.top - 0.08 : ISL.top) : 0;
  heroG.position.copy(T(hero.x, hero.y, zTop)); heroG.rotation.y = hero.yaw;
  blob.position.copy(T(hero.x, hero.y, zTop + 0.02));
  if (mixer) mixer.update(RM.matches ? 0 : dt);

  // boat bobs on the swell; birds circle
  if (boat && !RM.matches) { const t = now / 1000; boat.position.y = boat.userData.base.y + Math.sin(t * 0.9) * 0.06; boat.rotation.z = Math.sin(t * 0.7) * 0.03; boat.rotation.x = Math.sin(t * 0.8 + 1) * 0.02; }
  birdBoost = Math.max(0, birdBoost - dt * 0.15);
  for (const b of birds) {
    const u = b.userData, t = now / 1000 * u.sp * (1 + birdBoost * 2) + u.ph;
    b.position.set(Math.cos(t) * u.r, u.h + birdBoost * 8 + Math.sin(t * 3) * 0.3, Math.sin(t) * u.r - 2);
    b.rotation.set(0, -t, 0);
    b.scale.y = 1; b.rotation.z = Math.sin(now / 1000 * 9 + u.ph) * 0.5;
  }

  for (const id in pins) { const p = pins[id], up = hoverPin === id ? 0.35 : 0; p.g.position.y += (p.base + up - p.g.position.y) * Math.min(1, dt * 8); }
  if (tween) {
    const k = Math.min(1, (now - tween.t0) / tween.ms), e = ease(k);
    controls.target.lerpVectors(tween.ft, tween.to.t, e); camera.position.lerpVectors(tween.fc, tween.to.c, e);
    if (k >= 1) tween = null;
  } else if (follow && len > 0) {
    const want = T(hero.x, hero.y, zTop + 1), d = want.sub(controls.target).multiplyScalar(Math.min(1, dt * 3));
    controls.target.add(d); camera.position.add(d);
  }
  controls.update();
  aimSun(T(hero.x * 0.5, hero.y * 0.5, ISL ? ISL.top : 0));   // box covers the island; drifts with the hero
  dprT += dt; if (dprT > 2) { dprT = 0; if (fps < 50 && dpr > 1) { dpr = Math.max(1, dpr - 0.25); renderer.setPixelRatio(dpr); resize(); } }
  renderer.render(scene, camera);
  spots.forEach(s => { const [sx, sy, ok] = screen(s.at); s.b.style.transform = `translate(${sx}px,${sy}px)`; s.b.style.visibility = ok ? '' : 'hidden'; });
  if (now - statT > 500) {
    statT = now;
    const i = renderer.info.render;
    Object.assign(stats, { fps, calls: i.calls, tris: i.triangles, dpr });
    $('stats').textContent = `${fps} fps · ${i.calls} draws · ${(i.triangles / 1000).toFixed(0)}k tris\n${(stats.bytes / 1048576).toFixed(2)} MB · load ${stats.loadMs || '…'} ms`;
  }
  requestAnimationFrame(frame);
}

// ---------------------------------------------------------------- boot
function resize() { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight, false); uRes.value.set(innerWidth * dpr, innerHeight * dpr); }
addEventListener('resize', resize); resize();
setSound(false);
window.__rt = { content: () => CONTENT, stats, renderer, scene, camera, controls, hero, st, openPlace, closePanel, goTo, walkable, pins, glide, T, heroG, classicUrl };
if (/[?&]stats/.test(location.search)) $('stats').classList.add('is-on');
Promise.all([loadIsland(), contentReady, rigReady]).then(() => {
  placesFromIsland(); makePins(); makeSpots(); makeBirds(); renderPassport();
  controls.target.copy(HOME()); camera.position.copy(HOME()).add(new THREE.Vector3(0, Math.sin(0.82), Math.cos(0.82)).multiplyScalar(homeDist()));
  stats.loadMs = Math.round(performance.now() - t0);
  Promise.all(['assets/island.glb', '../rt/assets/hero.glb', 'assets/island.json'].map(trackBytes));
  $('loading').hidden = true;
  const deep = location.hash.slice(1);
  if (PLACES.some(p => p.id === deep)) openPlace(deep, { instant: true });
  else if (!st.welcomed && !/[?&]nowelcome/.test(location.search)) showWelcome();
}).catch(e => { $('loading').textContent = 'The island could not load. ' + e.message; console.error(e); });
requestAnimationFrame(frame);
