// Island UI store (zustand). The scene imports `ui` and reads/writes these fields; the overlay (UI.jsx) renders from them.
// Per-frame reads in the scene: use ui.getState().joy etc. inside useFrame (no React re-render).
//
// Scene WRITES (scene -> UI):
//   loaded, total        loading progress (islands/glbs ready of total); phase goes 'welcome' when you call ui.getState().ready()
//   prox                 null | { id, verb, key? }  thing near the hero, e.g. { id:'my-studio', verb:'Open My Studio' }, { id:'dog', verb:'Pet the dog' }
//   heroXY               null | [x, y]  screen px of the point above the hero's head (desktop prox pill + welcome card anchor here)
//   toast(msg)           short line, e.g. tapping water: ui.getState().toast(WATER_LINES[0])
//   postcard(card)       { id, title, where, lines:[...] } opens the memory card and stamps card.id
//   stamp(id)            stamps a passport slot (work ids 'work-0'.., place ids = site-content places keys)
//   openPanel(id)        a pin was tapped: open that place's panel (sets location.hash = #id, stamps it)
// Scene READS (UI -> scene):
//   joy {x, y, mag}      phone joystick, x right, y forward, mag 0..1 (lean further = faster)
//   ride                 bool, ride toggle (phone button / Shift on desktop is the scene's own)
//   jump, act            counters; bump when the Jump / contextual (Pet/Sit/Open) button is pressed: watch for change
//   cam {cmd, n}         cmd 'in' | 'out' | 'world' | 'hero'; n bumps on every press
//   sound                bool, user sound toggle (start the AudioContext on the first gesture yourself)
//   phase                'loading' | 'welcome' | 'play'   (camera dive can start when phase leaves 'loading')
//   panel, sheet         open place id / open sheet ('menu' | 'work' | 'passport' | 'complete'); pause walking input while set if you like
//   dusk                 true once the passport is complete: our reward, lamps come on
import { createStore, useStore } from 'zustand';

const KEY = 'island.ui.v1';
const saved = (() => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } })();
const persist = s => { try { localStorage.setItem(KEY, JSON.stringify({ stamps: s.stamps, welcomed: s.welcomed, sound: s.sound, completeSeen: s.completeSeen })); } catch (e) { /* private mode: this visit only */ } };

// ?dev=phone|desk forces the mode (the mixer's scaled 1440 preview on a touch phone must still be desktop)
const DEV = new URLSearchParams(location.search).get('dev');
export const isPhone = () => DEV === 'phone' || (DEV !== 'desk' && matchMedia('(hover: none) and (pointer: coarse), (max-width: 699px)').matches);

// passport slots from site-content.json: one per work item + one per place (my-work is covered by its items)
export function slots(content) {
  if (!content) return { work: [], places: [] };
  const work = (content.sections?.work?.items || []).map((w, i) => ({ id: 'work-' + i, name: w.name }));
  const places = Object.keys(content.places || {}).filter(id => id !== 'my-work').map(id => ({ id, name: placeName(id) }));
  return { work, places };
}
const NAMES = { 'my-studio': 'My Studio', 'my-work': 'My Work', 'say-hello': 'Say Hello', travel: 'Travel', starbucks: 'Starbucks', nike: 'Nike', mcdonalds: "McDonald's", home: 'Home', 'how-i-work': 'How I Work', arcade: 'Arcade', 'mimis-poha': "Mimi's Poha", 'minh-hien': "Minh Hien's House" };
export const placeName = id => NAMES[id] || id.replace(/-/g, ' ').replace(/^./, c => c.toUpperCase());

let toastT = 0;
export const ui = createStore((set, get) => ({
  content: null, phone: isPhone(),
  phase: 'loading', loaded: 0, total: 1,
  welcomed: !!saved.welcomed, completeSeen: !!saved.completeSeen,
  sheet: null, panel: null, workIndex: 0,
  prox: null, heroXY: null, toastMsg: '', card: null,
  stamps: saved.stamps || {}, dusk: !!saved.completeSeen, sound: saved.sound ?? true,
  joy: { x: 0, y: 0, mag: 0 }, ride: false, jump: 0, act: 0, cam: { cmd: '', n: 0 },

  set: p => set(p),
  ready: () => set({ phase: get().welcomed ? 'play' : 'welcome' }),
  begin: () => { set({ phase: 'play', welcomed: true }); persist(get()); },
  setSound: on => { set({ sound: on }); persist(get()); },
  camera: cmd => set(s => ({ cam: { cmd, n: s.cam.n + 1 } })),
  toast: (msg, ms = 2600) => { set({ toastMsg: msg }); clearTimeout(toastT); toastT = setTimeout(() => set({ toastMsg: '' }), ms); },
  progress: () => { const s = slots(get().content), all = [...s.work, ...s.places]; return { done: all.filter(x => get().stamps[x.id]).length, total: all.length }; },
  stamp: id => {
    if (get().stamps[id]) return;
    set(s => ({ stamps: { ...s.stamps, [id]: Date.now() } })); persist(get());
    const p = get().progress();
    if (p.total && p.done === p.total && !get().completeSeen) { set({ completeSeen: true, dusk: true }); persist(get()); setTimeout(() => set({ sheet: 'complete', panel: null, card: null }), 1200); }
    else get().toast(`Stamped · ${p.done} of ${p.total}`);
  },
  postcard: card => { set({ card }); if (card?.id) get().stamp(card.id); },
  openPanel: (id, workIndex) => {
    set({ panel: id, sheet: null, card: null, ...(workIndex != null ? { workIndex } : {}) });
    if (location.hash !== '#' + id) history.replaceState(null, '', '#' + id);
    if (id === 'my-work') get().stamp('work-' + (workIndex ?? get().workIndex)); else get().stamp(id);
  },
  closePanel: () => { set({ panel: null }); if (location.hash) history.replaceState(null, '', location.pathname + location.search); },
}));

export const useUI = sel => useStore(ui, sel);

// deep link: #my-studio opens that panel once content is in
export function openFromHash() {
  const id = decodeURIComponent(location.hash.slice(1)), c = ui.getState().content;
  if (id && c?.places?.[id]) ui.getState().openPanel(id);
}
