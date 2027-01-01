// Island page entry. Scene (World) + overlay (ui/UI.jsx, contract at the top of ui/store.js). window.__rt: stats for cdp/refshot + test hooks.
import { createRoot } from 'react-dom/client';
import { G, ui, setWorld, WORLD, A, floorAt } from './store';
import { placesFromWorld, travelTo, goWorld, goHero, petDog, walkTo, PLACES } from './actions';
import { pathTest, warmPath } from './path';
import { SND } from './sound';
import { MOTION } from './Hero';
import World, { CAMSTATE, zoomRange } from './World';
import UI from './ui/UI';
// ?layout=1..5: HUD layout choices (ui/layouts/layout-N.css)
const LAYOUT = new URLSearchParams(location.search).get('layout');
if (LAYOUT && /^[1-5]$/.test(LAYOUT)) import(`./ui/layouts/layout-${LAYOUT}.css`);
import './ui/mix/load.js'; // ?nav=, ?chip=, ?menu= ..: mix and match per slot (ui/mix, mixer.html)

const W = window as any;
W.__t0 = performance.now();
W.__rt = { stats: {}, G, ui, travelTo, goWorld, goHero, petDog, walkTo, pathTest, motion: MOTION, world: () => WORLD, cam: CAMSTATE, zoomRange, snd: SND };

// overlay -> scene
ui.subscribe((s: any, p: any) => {
  if (s.panel && s.panel !== p.panel) travelTo(s.panel);
  if (!s.panel && p.panel) G.follow = true;
  if (s.cam.n !== p.cam.n) { const c = s.cam.cmd; if (c === 'in') G.zoom = 1; else if (c === 'out') G.zoom = -1; else if (c === 'world') goWorld(); else goHero(); }
  if (s.jump !== p.jump) { G.hero.buf = 0.13; G.hero.jumpHeld = true; setTimeout(() => { G.hero.jumpHeld = false; }, 300); }   // phone tap = full jump
  if (s.act !== p.act) doAct();
  if (s.sound !== p.sound) { A.setOn(s.sound); SND.setOn(s.sound); if (s.sound) A.play('koel', { vol: 0.5 }); }
  if (s.phase === 'play' && p.phase !== 'play') G.view = 'hero';
  if (!!s.panel !== !!p.panel || !!s.sheet !== !!p.sheet) SND.play(s.panel || s.sheet ? 'open' : 'close');
  if (s.dusk && !p.dusk) SND.play('bell');
});
function doAct() {
  const s = ui.getState(), x = s.prox; if (!x) { if (s.ride || G.shift) A.play('horn', { gap: 0.6 }); return; }   // E on the scooter with nothing near = horn
  if (x.id === 'dog') { petDog(); return; }
  if (x.id === 'dog2') { (G as any).dog2Pet = 2.4; G.oneShot = 'pet'; A.play('bark', { vol: 0.3, gap: 0.6 }); return; }   // d31: Minh Hien's small dog
  if (s.content?.sections?.['order-' + x.id]) { s.openPanel(x.id); return; }   // d31: McD + Starbucks open the place sheet with my order, not the small postcard
  if (['starbucks', 'nike', 'mcdonalds'].includes(x.id)) { const l = s.content?.sections?.loves; s.postcard({ id: x.id, title: PLACES().find((p: any) => p.id === x.id)?.name || x.id, where: 'Places I love', lines: l?.body ? [l.body] : [] }); return; }
  s.openPanel(x.id);
}
// sound: AudioContext starts on the first gesture (browsers need one); both contexts suspend while the tab is hidden
// iPhone Safari only lets resume() start audio inside touchend/click, not always pointerdown: keep listening until the context runs
const GESTURES = ['pointerdown', 'touchend', 'click', 'keydown'];
const unlock = () => { A.unlock(); const c = SND.unlock(); if (ui.getState().sound) { A.setOn(true); SND.setOn(true); } if (c?.state === 'running') GESTURES.forEach(n => removeEventListener(n, unlock)); };
GESTURES.forEach(n => addEventListener(n, unlock));
// Both AudioContexts are created once the scene is up, in idle time, 3 s apart (together they were one ~700 ms phone freeze) (suspended until a gesture resumes them): creating them inside the first key/tap was a 650-800 ms hitch on phones.
const offWarm = ui.subscribe((s: any) => { if (s.phase === 'loading') return; offWarm(); const idle = (f: () => void) => ((window as any).requestIdleCallback || ((f: any) => setTimeout(f, 1500)))(f, { timeout: 4000 }); idle(warmPath); idle(() => { A.unlock(); setTimeout(() => idle(() => SND.unlock()), 3000); }); });
// desktop keys: WASD / arrows walk, Shift rides, Space jumps (held = full height), E = whatever is near
const typing = (e: KeyboardEvent) => (e.target as HTMLElement)?.closest?.('input,textarea,[contenteditable]');
addEventListener('keydown', e => {
  if (typing(e) || ui.getState().phase !== 'play') return;
  if (/^(Key[WASD]|Arrow)/.test(e.code)) { G.keys.add(e.code); G.view = 'hero'; G.follow = true; e.preventDefault(); }
  else if (e.code.startsWith('Shift')) G.shift = true;
  else if (e.code === 'Space') { if (!e.repeat) G.hero.buf = 0.13; G.hero.jumpHeld = true; e.preventDefault(); }
  else if (e.code === 'KeyE') doAct();
});
addEventListener('keyup', e => {
  G.keys.delete(e.code);
  if (e.code.startsWith('Shift')) G.shift = false;
  if (e.code === 'Space') G.hero.jumpHeld = false;
});
addEventListener('blur', () => { G.keys.clear(); G.shift = false; });

const root = createRoot(document.getElementById('root')!);
Promise.all([
  fetch('/city-src/island/assets/island.json', { cache: 'no-cache' }).then(r => r.json()),
  fetch('/src/content/site-content.json').then(r => (r.ok ? r.json() : null)).catch(() => null),
]).then(([j, content]) => {
  setWorld(j); placesFromWorld();
  const s0 = WORLD.islands[WORLD.start]; G.hero.x = s0.c[0]; G.hero.y = s0.c[1] - s0.plinth[1] * 0.42; G.island = WORLD.start;
  // the reference starts its hero in front of the palace's right end (palace upper-left, hero centre): stand 2.5 m south of My Studio's door, 9 m to its east
  const ms = PLACES().find((p: any) => p.id === 'my-studio'); if (ms && floorAt(ms.door[0] + 9, ms.door[1] - 2.5) != null) { G.hero.x = ms.door[0] + 9; G.hero.y = ms.door[1] - 2.5; }
  G.hero.z = G.groundZ = floorAt(G.hero.x, G.hero.y) ?? s0.top;
  ui.getState().set({ total: 1, content });
  root.render(<><World /><UI /></>);
}).catch(e => { document.getElementById('root')!.textContent = 'The islands could not load. ' + e.message; console.error(e); });
