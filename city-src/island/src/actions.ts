// Places and moves shared by the 3D world and the overlay (src/ui). The overlay opens panels in its store; the scene reacts here.
import { C, K, A, G, T, WORLD, useUI, PHONE, task } from './store';
import { findPath } from './path';

const KEY: Record<string, string> = { 'my-studio': 'my_studio', 'my-work': 'my_work', 'say-hello': 'say_hello', travel: 'travel', nike: 'nike', starbucks: 'starbucks', mcdonalds: 'mcdonalds', home: 'home', 'how-i-work': 'how_i_work', 'minh-hien': 'minh_hien' };
export function placesFromWorld() {
  for (const p of C.places) {
    const b = WORLD.places[KEY[p.id]];
    p.built = !!b;
    if (b) { p.xy = [b.x, b.y]; p.door = [b.x, b.y - b.d / 2 - 1.4]; p.box = b; }
  }
  C.tasks = C.tasks.filter((t: any) => ['dog', 'birds', 'koel'].includes(t.id));
}
export const PLACES = () => K.built();

// walk the hero along a grid path; long trips go by scooter (the reference: long tap-trips by board)
export function walkTo(x: number, y: number) {
  const p = findPath([G.hero.x, G.hero.y], [x, y]);
  if (!p) return false;
  G.path = p; G.follow = true; G.view = 'hero';
  let L = 0; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
  if (L > 28 && !useUI.getState().ride) { G.autoRide = true; useUI.getState().set({ ride: true }); }
  return true;
}
// a panel opened (pin, nav, welcome, prev/next): the hero heads for that door and the camera frames the place
export function travelTo(id: string) {
  const p = PLACES().find((p: any) => p.id === id);
  if (!p) return;
  G.view = 'hero';
  const z = (p.box.z ?? WORLD.islands[0].top) + 2;
  // phones: the panel covers the lower half, so aim a little south of the place to keep the building in view
  G.glide = { t: T(p.xy[0], p.xy[1] - (PHONE ? 6 : 0), z), dist: PHONE ? 46 : 38, ms: 1000 };
  G.follow = false;
  walkTo(p.door[0], p.door[1]);
}
export const openPlace = (id: string) => useUI.getState().openPanel(id);
export const closePanel = () => { useUI.getState().closePanel(); G.follow = true; };
export const HERO_DIST = () => (PHONE ? 74 : 62);
export function goHero() { G.view = 'hero'; G.follow = true; G.glide = { t: T(G.hero.x, G.hero.y, G.groundZ + 1.2), dist: HERO_DIST(), ms: 700 }; }
export function goWorld() { G.view = 'world'; G.follow = false; G.glide = { t: [0, 0, 0], dist: -1, ms: 1100 }; }
export function petDog() { G.dogPet = 2.4; G.oneShot = 'pet'; A.play('bark', { vol: 0.35, gap: 1 }); task('dog'); }
