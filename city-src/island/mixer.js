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
    ['Instagram pin', 'Both menus from the top-left corner']]],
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
  ['toast', 'Toast', '<path d="M5 5h14a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-7l-4 3v-3H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/>'],
];
const CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
const KEY = 'hud.mixer.v1', $ = id => document.getElementById(id);
let st = { picks: {}, s: 'play' };
try { st = { ...st, ...JSON.parse(localStorage.getItem(KEY)) }; } catch {}
const combo = () => SLOTS.map(([k]) => k).filter(k => st.picks[k] != null).map(k => `${k}=${st.picks[k]}`).join('&');

$('states').innerHTML = STATES.map(([k, l, d]) => `<button type="button" data-s="${k}"><svg viewBox="0 0 24 24">${d}</svg>${l}</button>`).join('');
$('slots').innerHTML = SLOTS.map(([k, name, rows, vals]) => `<section data-slot="${k}"><header><h2>${name}</h2><small></small><button type="button" data-clear="${k}" hidden>Use ours</button></header><div class="grid">${
  rows.map(([src, what], i) => { const v = vals ? vals[i] : i + 1, img = CROPS[`./mix-crops/${k}-${v}.jpg`];
    return `<button type="button" class="tile" data-k="${k}" data-v="${v}"><div class="im">${img ? `<img src="${img}" alt="" loading="lazy">` : ''}</div><div class="tx"><b>${k} ${v} · ${src}</b><p>${what}</p></div><span class="ck">${CHECK}</span></button>`; }).join('')
}</div></section>`).join('');

const desk = matchMedia('(min-width: 900px)');
function fit() {
  const fm = $('fm'), fd = $('fd'), pm = fm.parentNode, pd = fd.parentNode;
  let H;
  if (desk.matches) { const box = document.querySelector('.pvs').getBoundingClientRect(); H = Math.min(box.height, (box.width - 16) / (390 / 844 + 1440 / 900)); }
  else H = Math.min(innerHeight * 0.36, 320);
  const sm = H / 844, sd = H / 900;
  fm.style.transform = `scale(${sm})`; pm.style.width = 390 * sm + 'px'; pm.style.height = H + 'px';
  fd.style.transform = `scale(${sd})`; pd.style.width = 1440 * sd + 'px'; pd.style.height = H + 'px';
}
let last = {};
function render() {
  localStorage.setItem(KEY, JSON.stringify(st));
  const c = combo(), q = `./ui-preview.html?s=${st.s}${c ? '&' + c : ''}`;
  $('combo').textContent = c;
  $('note').classList.toggle('on', st.picks.nav === 2 && st.picks.panel === 5);
  document.querySelectorAll('[data-s]').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === st.s));
  document.querySelectorAll('.tile').forEach(b => b.setAttribute('aria-pressed', String(st.picks[b.dataset.k]) === b.dataset.v));
  document.querySelectorAll('section').forEach(sec => { const v = st.picks[sec.dataset.slot];
    sec.querySelector('small').textContent = v == null ? 'ours' : `picked ${v}`; sec.querySelector('[data-clear]').hidden = v == null; });
  // only reload a frame when its URL changed; the desktop frame loads only on desktop
  if (last.m !== q) { $('fm').src = last.m = q; }
  if (desk.matches && last.d !== q) { $('fd').src = last.d = q; }
}
document.addEventListener('click', e => {
  const t = e.target.closest('.tile, [data-s], [data-clear]'); if (!t) return;
  if (t.dataset.s) st.s = t.dataset.s;
  else if (t.dataset.clear) delete st.picks[t.dataset.clear];
  else { const v = t.dataset.k === 'skin' ? t.dataset.v : +t.dataset.v; if (st.picks[t.dataset.k] === v) delete st.picks[t.dataset.k]; else st.picks[t.dataset.k] = v; }
  render();
});
$('reset').onclick = () => { st.picks = {}; render(); };
$('copy').onclick = async () => {
  const text = combo() || 'no picks (ours everywhere)', label = $('copy').querySelector('span');
  // http over Wi-Fi is not a secure context, so navigator.clipboard is missing there: fall back to a selected textarea
  try { await navigator.clipboard.writeText(text); } catch { const ta = Object.assign(document.createElement('textarea'), { value: text }); document.body.append(ta); ta.select(); document.execCommand('copy'); ta.remove(); }
  label.textContent = 'Copied'; setTimeout(() => { label.textContent = 'Copy my picks'; }, 1600);
};
addEventListener('resize', () => { fit(); render(); });
fit(); render();
