// HUD mix and match: ?nav=&chip=&menu=&panel=&toast=&pass=&ctrl=&zoom=&icon= (1..n each). ?layout and ?skin still work.
// Each slot file only styles its own containers; slots talk through --m-* vars set in _mix.css.
export const SLOTS = { nav: 5, chip: 5, menu: 5, panel: 5, toast: 3, pass: 5, ctrl: 3, zoom: 4, icon: 3 };
// the user's picked HUD (30 Dec 2026). Used only when the URL names no slot and no ?layout, so mixer previews and crops stay exact.
export const DEFAULT = { nav: 2, chip: 2, menu: 1, panel: 4, toast: 3, pass: 4, zoom: 1, icon: 3 };
const css = import.meta.glob('./*.css'), Q = new URLSearchParams(location.search), pick = {};
const bare = !Q.has('layout') && !Object.keys(SLOTS).some(k => Q.has(k));
for (const [k, n] of Object.entries(SLOTS)) { const v = +Q.get(k); if (v >= 1 && v <= n) pick[k] = v; }
if (bare) { Object.assign(pick, DEFAULT); if (!Q.has('skin')) import('../skins/skin-a.css'); }
// the full-width top bar holds the name, so nav=4 merges the chip; "in the bar" (chip=4) needs a bar (nav 3 or 4), else it is the corner pill
if (pick.nav === 4) pick.chip = 4;
if (pick.chip === 4 && pick.nav !== 3 && pick.nav !== 4) pick.chip = 2;
if (Object.keys(pick).length) {
  const h = document.documentElement;
  for (const k in pick) h.classList.add(`m-${k}-${pick[k]}`);
  css['./_mix.css']().then(() => Promise.all(Object.entries(pick).map(([k, v]) => css[`./${k}-${v}.css`]())));
}
