// Island page entry (R3F port of island.js). window.__rt: content() for rt/hud.js, stats for rt/cdp.mjs, a few test hooks.
import { createRoot } from 'react-dom/client';
import { G, useUI, setWorld, WORLD, st } from './store';
import { placesFromWorld, openPlace, closePanel, goWorld, goHero, petDog } from './actions';
import World from './World';
import Hud from './Hud';

const W = window as any;
W.__t0 = performance.now();
W.__rt = { content: () => (document.getElementById('panelContent') ? useUI.getState().content : null) /* rt/hud.js starts once the panel exists */, stats: {}, G, ui: useUI, st, openPlace, closePanel, goWorld, goHero, petDog, world: () => WORLD };
const root = createRoot(document.getElementById('root')!);
Promise.all([
  fetch('/city-src/island/assets/island.json').then(r => r.json()),
  fetch('/src/content/site-content.json').then(r => (r.ok ? r.json() : null)).catch(() => null),
]).then(([j, content]) => {
  setWorld(j); placesFromWorld();
  const s0 = WORLD.islands[WORLD.start]; G.hero.x = s0.c[0]; G.hero.y = s0.c[1] - s0.plinth[1] * 0.42; G.island = WORLD.start;
  useUI.getState().set({ total: WORLD.islands.length, content });
  root.render(<><World /><Hud /></>);
}).catch(e => { document.getElementById('root')!.textContent = 'The islands could not load. ' + e.message; console.error(e); });
