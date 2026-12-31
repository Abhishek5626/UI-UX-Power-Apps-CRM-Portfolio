// HUD mixer: one section per slot of src/ui/mix/load.js, tiles from final/hud-mixer/BREAKDOWN.md, crops from final/hud-mixer/crops.mjs.
const CROPS = import.meta.glob('./mix-crops/*.jpg', { eager: true, query: '?url', import: 'default' });
const SLOTS = [
  ['nav', 'Navigation', [
    ['ours, R05', 'Pill tabs top right'],
    ['Dott, Instagram', 'Round icon stack down the right edge'],
    ['OpenTable, Apple Maps', 'Floating bottom dock, icon over label'],
    ['Google Maps', 'Full-width top bar, name left, tabs right'],
    ['Instagram pin, Apple Maps', 'Hidden until a menu opens']]],
  ['chip', 'Name chip', [
    ['ours', 'Name card top left with stamp bar'],
    ['Dott', 'Corner pill, name and count'],
    ['AllTrails', 'Bottom peek sheet with handle (phone)'],
    ['OpenTable, Google Maps', 'Inside the nav bar (nav 3 or 4 only)'],
    ['Instagram pin', 'Round menu button with count badge']]],
  ['menu', 'Menus', [
    ['AllTrails', 'Bottom sheets with handle'],
    ['Instagram', 'Left drawer, full height'],
    ['OpenTable', 'Floating card above the bottom'],
    ['ours, Google Maps', 'Dropdowns under their button'],
    ['Instagram pin', 'Both menus from the top-left corner'],
    ['yours, desktop', 'Centre card rising from the bottom, like panel and passport']]],
  ['sb', 'Scrollbar', [
    ['ours', 'Thin pill: 6px rounded thumb, no arrows'],
    ['ours', 'Ghost: hidden until you hover the panel'],
    ['skin A', 'Clay groove: soft sunken track, raised clay thumb'],
    ['ours', 'Coral line: 4px coral thumb on a hairline'],
    ['iOS-style', 'No bar, the panel edges fade']]],
  ['panel', 'Panel', [
    ['AllTrails', 'Bottom sheet with handle'],
    ['ours, Dott', 'Side card on desktop, full screen on phone'],
    ['Apple Maps', 'Floating centred card'],
    ['Google Maps', 'Sheet under the top bar, right card on desktop'],
    ['Instagram callout', 'Small anchored card with a tail']]],
  ['toast', 'Toast', [
    ['ours', 'Centred card under the top row'],
    ['Dott', 'Full-width strip, left aligned'],
    ['Google Maps', 'Snackbar above the controls']]],
  ['pass', 'Passport', [
    ['AllTrails', 'Bottom sheet'],
    ['ours', 'Tall sheet on phone, left card on desktop'],
    ['OpenTable', 'Floating centred card'],
    ['Google Maps', 'Sheet under the top bar, right card on desktop'],
    ['Instagram pin', 'Inset card, even margins']]],
  ['card', 'Card fill (place sheet)', [
    ['old', 'Pale mint, the skin fill'],
    ['warm white', '#FFFDF8 with a hairline border'],
    ['soft sand', '#F3ECE2'],
    ['cool grey', '#EEF0F2'],
    ['white card', 'White, 1px #E6DED2 border, soft shadow']]],
  ['ctrl', 'Controls', [
    ['ours', 'Joystick left, Ride and Jump in an arc'],
    ['R05, R10', 'Ride and Jump side by side'],
    ['Dott', 'Ride above Jump, one column']]],
  ['zoom', 'Zoom', [
    ['ours', 'Column bottom right (desktop only)'],
    ['Dott', 'Column on the right edge, centred'],
    ['R05', 'Joined row bottom right'],
    ['Google Maps', 'Column top right under the top row']]],
  ['skin', 'Skin', [
    ['R01-R16 clay', 'Clay'], ['R01-R16 toy', 'Toy pad'], ['R01-R16 dark', 'Soft dark'],
    ['R01-R16 glass', 'Glass depth'], ['R01-R16 stone', 'Stone and brass']], 'abcde'],
  ['icon', 'Icons', [
    ['R01', 'Thin line, 1.4 stroke'],
    ['R12, R13', 'Bold rounded, 2.4 stroke'],
    ['R02, R16', 'Tinted warm accent line']]],
];
const STATES = [
  ['play', 'Play', '<path d="M8 5.5v13l10-6.5z"/>'],
  ['menu', 'Menu', '<path d="M4 7h16M4 12h16M4 17h10"/>'],
  ['panel', 'Panel', '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M4 9h16"/>'],
  ['passport', 'Passport', '<rect x="5" y="3" width="14" height="18" rx="2.5"/><circle cx="12" cy="11" r="3"/><path d="M9 17h6"/>'],
  ['sb', 'Scrollbar', '<path d="M12 4v16M9 7l3-3 3 3M9 17l3 3 3-3"/>'],
  ['toast', 'Toast', '<path d="M5 5h14a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-7l-4 3v-3H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/>'],
];
const CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
// same as DEFAULT in src/ui/mix/load.js (not imported: load.js would restyle this page). 0 = ours.
const DEF = { nav: 2, chip: 2, menu: 1, panel: 4, card: 5, toast: 3, pass: 4, zoom: 1, icon: 3, sb: 3, skin: 'a' };
const DEFD = { ...DEF, nav: 1, menu: 6, panel: 1, toast: 1, pass: 1 };   // 30 Dec desktop picks
const KEY = 'hud.mixer.', $ = id => document.getElementById(id), keys = SLOTS.map(([k]) => k);
const saved = d => { const b = d === 'desk' ? DEFD : DEF; try { return { ...b, ...JSON.parse(localStorage.getItem(KEY + d)) }; } catch { return { ...b }; } };
const st = { s: localStorage.getItem(KEY + 's') || 'play', dev: localStorage.getItem(KEY + 'dev') === 'desk' ? 'desk' : 'phone', picks: { phone: saved('phone'), desk: saved('desk') } };
const val = (d, k) => st.picks[d][k] || 0;
// every phone slot, then d_<slot> only where desktop differs (desktop falls back to the phone value)
const combo = () => [...keys.map(k => `${k}=${val('phone', k)}`), ...keys.filter(k => val('desk', k) !== val('phone', k)).map(k => `d_${k}=${val('desk', k)}`)].join('&');

$('states').innerHTML = STATES.map(([k, l, d]) => `<button type="button" data-s="${k}"><svg viewBox="0 0 24 24">${d}</svg>${l}</button>`).join('');
// desktop tiles use the 1440 crop (mix-crops/d-<slot>-<n>.jpg) where one was shot
const drawSlots = () => { $('slots').innerHTML = SLOTS.map(([k, name, rows, vals]) => `<section data-slot="${k}"><header><h2>${name}</h2><small></small><button type="button" data-clear="${k}" hidden>Use ours</button></header><div class="grid">${
  rows.map(([src, what], i) => { const v = vals ? vals[i] : i + 1, img = (st.dev === 'desk' && CROPS[`./mix-crops/d-${k}-${v}.jpg`]) || CROPS[`./mix-crops/${k}-${v}.jpg`];
    return `<button type="button" class="tile" data-k="${k}" data-v="${v}"><div class="im">${img ? `<img src="${img}" alt="" loading="lazy">` : ''}</div><div class="tx"><b>${k} ${v} · ${src}</b><p>${what}</p></div><span class="ck">${CHECK}</span></button>`; }).join('')
}</div></section>`).join(''); };

const wide = matchMedia('(min-width: 900px)');
function fit() {
  const D = st.dev === 'desk', f = $(D ? 'fd' : 'fm'), p = f.parentNode, [w, h] = D ? [1440, 900] : [390, 844];
  let H;
  if (wide.matches) { const b = document.querySelector('.pvs').getBoundingClientRect(); H = Math.min(b.height, (b.width - 16) * h / w); }
  else H = D ? Math.min((innerWidth - 32) * h / w, innerHeight * 0.36) : Math.min(innerHeight * 0.36, 320);
  f.style.transform = `scale(${H / h})`; p.style.width = w * H / h + 'px'; p.style.height = H + 'px';
}
let last = {};
function render() {
  for (const d of ['phone', 'desk']) localStorage.setItem(KEY + d, JSON.stringify(st.picks[d]));
  localStorage.setItem(KEY + 's', st.s); localStorage.setItem(KEY + 'dev', st.dev);
  const c = combo(), P = st.picks[st.dev], D = st.dev === 'desk';
  $('combo').textContent = c;
  const np = keys.filter(k => val('phone', k)).length, nd = keys.filter(k => val('desk', k) !== val('phone', k)).length;
  $('sumtx').textContent = `Phone ${np} pick${np === 1 ? '' : 's'} · Desktop ${nd ? `${nd} changed` : 'same'}`;
  $('note').classList.toggle('on', P.nav === 2 && P.panel === 5);
  document.body.classList.toggle('dv-desk', D);
  document.querySelectorAll('[data-dev]').forEach(b => b.setAttribute('aria-pressed', b.dataset.dev === st.dev));
  document.querySelectorAll('[data-s]').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === st.s));
  document.querySelectorAll('.tile').forEach(b => b.setAttribute('aria-pressed', String(P[b.dataset.k]) === b.dataset.v));
  document.querySelectorAll('section').forEach(sec => { const v = P[sec.dataset.slot];
    sec.querySelector('small').textContent = v ? `picked ${v}` : 'ours'; sec.querySelector('[data-clear]').hidden = !v; });
  fit();
  // ?dev forces the mode, so the scaled 1440 frame stays desktop on a touch phone; only the shown frame loads
  const f = D ? 'fd' : 'fm', q = `./ui-preview.html?s=${st.s}&${c}&dev=${st.dev}`;
  if (last[f] !== q) $(f).src = last[f] = q;
}
document.addEventListener('click', e => {
  const t = e.target.closest('.tile, [data-s], [data-clear], [data-dev]'); if (!t) return;
  const P = st.picks[st.dev];
  if (t.dataset.dev) { st.dev = t.dataset.dev; drawSlots(); }
  else if (t.dataset.s) st.s = t.dataset.s;
  else if (t.dataset.clear) P[t.dataset.clear] = 0;
  else { const k = t.dataset.k, v = k === 'skin' ? t.dataset.v : +t.dataset.v; P[k] = P[k] === v ? 0 : v; }
  render();
});
$('sumtx').onclick = () => { const o = $('sumtx').getAttribute('aria-expanded') !== 'true'; $('sumtx').setAttribute('aria-expanded', o); document.querySelector('.sum').classList.toggle('open', o); };
$('reset').onclick = () => { st.picks[st.dev] = { ...DEF }; render(); };
$('copy').onclick = async () => {
  const text = combo(), label = $('copy').querySelector('span');
  // http over Wi-Fi is not a secure context, so navigator.clipboard is missing there: fall back to a selected textarea
  try { await navigator.clipboard.writeText(text); } catch { const ta = Object.assign(document.createElement('textarea'), { value: text }); document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove(); }
  label.textContent = 'Copied'; setTimeout(() => { label.textContent = 'Copy my picks'; }, 1600);
};
addEventListener('resize', render);
drawSlots(); render();
