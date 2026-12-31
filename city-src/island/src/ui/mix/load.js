// HUD mix and match: ?nav=&chip=&menu=&panel=&toast=&pass=&ctrl=&zoom=&icon= (1..n each, 0 = ours) and ?skin=a..e (0 = none).
// Desktop (is-desk, same test as the store's isPhone) reads d_<slot> first, e.g. d_nav=4&d_panel=3, then the phone value, then DEFAULT.
// Each slot file only styles its own containers; slots talk through --m-* vars set in _mix.css. ?layout pages get no defaults.
import { isPhone } from '../store.js';
export const SLOTS = { nav: 5, chip: 5, menu: 6, panel: 5, card: 5, toast: 3, pass: 5, ctrl: 3, zoom: 4, icon: 3, sb: 5 };   // sb = scrollbar style (30 Dec)
// the user's picked HUD (30 Dec 2026); ctrl 0 = ours. Desktop: pill tabs, and menu, panel + passport all rise from the bottom centre
export const DEFAULT = { nav: 2, chip: 2, menu: 1, panel: 4, card: 5, toast: 3, pass: 4, ctrl: 0, zoom: 1, icon: 3, sb: 3, skin: 'a' };   // sb 3 clay groove (user 30 Dec)
export const DESK = { ...DEFAULT, nav: 1, menu: 6, toast: 1, pass: 1 };   // desk panel = 4 (user's mixer pick): right card; menu 6 right, pass 1 left, both slide (user 30 Dec)
const css = import.meta.glob('./*.css'), Q = new URLSearchParams(location.search), h = document.documentElement, old = Q.has('layout');
const num = (k, n, p) => { const v = Q.get(p + k); return v !== null && v !== '' && +v >= 0 && +v <= n ? +v : undefined; };
export function picks(desk) {
  const pick = {};
  for (const [k, n] of Object.entries(SLOTS)) { const v = (desk ? num(k, n, 'd_') : undefined) ?? num(k, n, '') ?? (old ? 0 : (desk ? DESK : DEFAULT)[k] ?? 0); if (v) pick[k] = v; }
  // the full-width top bar holds the name, so nav=4 merges the chip; "in the bar" (chip=4) needs a bar (nav 3 or 4), else it is the corner pill
  if (pick.nav === 4) pick.chip = 4;
  if (pick.chip === 4 && pick.nav !== 3 && pick.nav !== 4) pick.chip = 2;
  const s = (desk && Q.get('d_skin')) || Q.get('skin') || (old || Q.has('skin') ? '' : DEFAULT.skin);
  if (/^[a-e]$/.test(s)) pick.skin = s;
  return pick;
}
let on = [];
function apply() {
  const { skin, ...slots } = picks(!isPhone());
  h.classList.remove(...on); on = Object.entries(slots).map(([k, v]) => `m-${k}-${v}`); h.classList.add(...on);
  if (on.length) css['./_mix.css']().then(() => Promise.all(Object.entries(slots).map(([k, v]) => css[`./${k}-${v}.css`]())));
  return skin;
}
// shortcut: the skin is fixed at page load (skin css is not class-scoped); a window that crosses the phone/desktop line keeps it until reload
const skin = apply();
if (skin) import(`../skins/skin-${skin}.css`);
matchMedia('(hover: none) and (pointer: coarse), (max-width: 699px)').addEventListener('change', apply);
