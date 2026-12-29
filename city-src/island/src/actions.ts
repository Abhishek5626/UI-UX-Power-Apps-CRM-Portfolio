// Places, cards and moves shared by the 3D world and the HUD (logic from island.js / rt main.js option A).
import { C, K, A, G, T, WORLD, st, useUI, award, PHONE } from './store';

const KEY: Record<string, string> = { 'my-studio': 'my_studio', 'my-work': 'my_work', 'say-hello': 'say_hello', travel: 'travel', nike: 'nike', starbucks: 'starbucks', mcdonalds: 'mcdonalds', home: 'home', 'how-i-work': 'how_i_work' };
export function placesFromWorld() {
  for (const p of C.places) {
    const b = WORLD.places[KEY[p.id]];
    p.built = !!b;
    if (b) { p.xy = [b.x, b.y]; p.door = [b.x, b.y - b.d / 2 - 1.4]; p.box = b; }
  }
  C.tasks = C.tasks.filter((t: any) => ['dog', 'birds', 'koel', 'pier'].includes(t.id));
  if (!WORLD.pier) C.tasks = C.tasks.filter((t: any) => t.id !== 'pier');
}
export const PLACES = () => K.built();

const esc = (t: any) => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
const abs = (href: string) => new URL(href, C.portfolio).href;
export function cardHtml(id: string) {
  const CONTENT = useUI.getState().content;
  const pl = CONTENT && CONTENT.places[id]; if (!pl) return '';
  return pl.sections.map((k: string) => {
    const s = CONTENT.sections[k]; if (!s) return '';
    let h = `<section class="pc-sec"><h3>${esc(s.title)}</h3>`;
    if (s.body) h += `<p>${esc(s.body)}</p>`;
    if (s.lines) h += s.lines.map((l: string) => `<p>${esc(l)}</p>`).join('');
    if (k === 'plans') h += `<ul class="pc-list">${s.items.map((i: any) => `<li class="pc-item"><b>${esc(i.name)}</b><span>${esc(i.sub)}</span><div class="pc-price">${esc(i.price)} <small>${esc(i.unit)}</small></div><ul class="pc-feats">${i.feats.map((f: string) => `<li>${esc(f)}</li>`).join('')}</ul></li>`).join('')}</ul>`;
    else if (s.items) h += `<ul class="pc-list">${s.items.map((i: any) => `<li class="pc-item"><b>${i.link ? `<a href="${esc(abs(i.link))}" target="_blank" rel="noopener">${esc(i.name)}</a>` : esc(i.name)}</b><span>${esc(i.desc)}</span></li>`).join('')}</ul>`;
    if (s.cta) h += `<p><a class="btn-primary" href="${esc(CONTENT.booking)}" target="_blank" rel="noopener">${esc(s.cta)}</a></p>`;
    return h + '</section>';
  }).join('');
}
export function classicUrl() {
  const { content: CONTENT, panel } = useUI.getState();
  const route = (CONTENT && CONTENT.classicRoute) || '#/studio';
  const at = panel && CONTENT && CONTENT.places[panel] && CONTENT.places[panel].classic;
  return new URL(route + (at ? '?at=' + encodeURIComponent(at) : ''), (CONTENT && CONTENT.classicBase) || location.origin + '/').href;
}

// About me has no building on the island yet: its card opens without a trip (sections from site-content 'travel'/'about')
export const VIRTUAL: Record<string, any> = { about: { id: 'about', name: 'About me', kind: 'Who I am', content: 'travel', story: '' } };
export function openPlace(id: string, o: { walk?: boolean; instant?: boolean } = {}) {
  const p = PLACES().find((p: any) => p.id === id);
  const ui = useUI.getState();
  if (!p) { if (VIRTUAL[id]) ui.set({ panel: id, menu: false, work: false }); return; }
  ui.set({ panel: id, menu: false, work: false, welcome: false, view: 'hero' });
  history.replaceState(null, '', '#' + p.id);
  // phones: the card covers the lower half, so aim the camera a little south of the place to keep the building in view
  G.follow = !!o.walk;
  G.glide = { t: T(p.xy[0], p.xy[1] - (PHONE ? 6 : 0), WORLD.islands[0].top + 2), dist: PHONE ? 40 : 34, ms: o.instant ? 1 : 1000 };
  award('stamp', p.id, p.name);
  if (o.walk) G.hero.target = p.door;
}
export function closePanel() {
  useUI.getState().set({ panel: null }); G.follow = true;
  history.replaceState(null, '', location.pathname + location.search);
}
export function goHero() { const ui = useUI.getState(); ui.set({ view: 'hero', menu: false }); G.follow = true; G.glide = { t: T(G.hero.x, G.hero.y, WORLD.islands[G.island].top + 1.2), dist: PHONE ? 36 : 30, ms: 700 }; }
export function goWorld() { useUI.getState().set({ view: 'world', menu: false }); G.follow = false; G.glide = { t: [0, 0, 0], dist: -1, ms: 1100 }; }
export function petDog() { G.dogPet = 2.2; A.play('bark', { vol: 0.35, gap: 1 }); award('task', 'dog', (C.tasks.find((t: any) => t.id === 'dog') || {}).label || 'Pet the dog'); }
export const progress = () => K.progress(st);
