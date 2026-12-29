// HUD per the reference phone screens (ideas only; our words, white rounded cards, coral gradient primary, line icons).
import { useEffect, useRef, useState } from 'react';
import { C, A, G, st, save, vib, useUI, COARSE, PHONE, task } from './store';
import { PLACES, VIRTUAL, openPlace, closePanel, cardHtml, classicUrl, goHero, goWorld, petDog, progress } from './actions';

const P: Record<string, string> = {
  stamp: '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.2l2.3 2.3 4.7-4.9"/>', check: '<path d="M6 12.5l4 4 8-9"/>',
  soundOn: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M15.5 9a4 4 0 010 6M18 6.5a7.5 7.5 0 010 11"/>',
  soundOff: '<path d="M4 9.5h3l4.5-4v13L7 14.5H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
  expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
  target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>', left: '<path d="M14.5 6l-6 6 6 6"/>', right: '<path d="M9.5 6l6 6-6 6"/>',
  arrow: '<path d="M7 17L17 7M9 7h8v8"/>', plus: '<path d="M12 5v14M5 12h14"/>', minus: '<path d="M5 12h14"/>',
  book: '<path d="M5 4.5h10a3 3 0 013 3v12H8a3 3 0 01-3-3z"/><path d="M5 16.5a3 3 0 013-3h10"/>',
  moon: '<path d="M19 14.5A7.5 7.5 0 019.5 5a7.5 7.5 0 109.5 9.5z"/>', sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/>',
  run: '<circle cx="14" cy="4.5" r="1.8"/><path d="M6 20l3.5-5 3 2.5 1-6.5L17 14h3M9 9.5l3.5-1.5 2 2.5"/>', jump: '<path d="M12 19V6M7 10.5l5-5 5 5"/><path d="M6 20.5h12"/>',
  paw: '<circle cx="7" cy="10" r="1.8"/><circle cx="11" cy="6.5" r="1.8"/><circle cx="15.5" cy="7.5" r="1.8"/><circle cx="18" cy="11.5" r="1.8"/><path d="M8.5 17.5c0-3 2-5 4.5-5s4 2 4 4-1.5 3-3 3c-1 0-1.5-.5-2.5-.5s-1.5.5-2 .5-1-.8-1-2z"/>',
  door: '<path d="M6 20.5V4.5h9v16M4 20.5h16"/><circle cx="12.5" cy="12.5" r=".9"/>', menu: '<path d="M4 7h16M4 12h16M4 17h16"/>',
};
export const Ico = ({ k }: { k: string }) => <svg className="ico" viewBox="0 0 24 24" aria-hidden="true" dangerouslySetInnerHTML={{ __html: P[k] }} />;
const tap = () => { A.play('tap'); vib(10); };
let unlocked = false;
const unlock = () => { if (unlocked) return; unlocked = true; A.unlock(); if (st.sound === true) setSound(true); };
function setSound(on: boolean, user = false) { A.setOn(on); useUI.getState().set({ sound: on }); if (user) { st.sound = on; save(); if (on) task('koel'); } }

function Progress({ compact }: { compact?: boolean }) {
  useUI(s => s.tick); useUI(s => s.ready);
  const pr = progress();
  return <span className={'pp' + (compact ? ' pp--c' : '')}><span className="pp__bar"><i style={{ width: `${pr.total ? pr.done / pr.total * 100 : 0}%` }} /></span><span className="pp__n">{pr.done}/{pr.total}</span></span>;
}

function TopBar() {
  const [sound, work, content] = [useUI(s => s.sound), useUI(s => s.work), useUI(s => s.content)];
  const set = useUI(s => s.set);
  const items = content?.sections?.work?.items || [];
  return <>
    <button className="isl-name" type="button" onClick={() => { tap(); set({ menu: true, work: false }); }} aria-label="Menu and passport">
      <span className="isl-name__t">Abhishek</span><Progress />
    </button>
    <nav className="isl-nav" aria-label="Site">
      <button type="button" onClick={() => { tap(); openPlace('about'); }}>About</button>
      <button type="button" aria-expanded={work} onClick={() => { tap(); set({ work: !work }); }}>Work</button>
      <button type="button" onClick={() => { tap(); openPlace('say-hello', { walk: true }); }}>Contact</button>
      <button type="button" className="isl-nav__ico" aria-pressed={sound} aria-label={sound ? 'Mute sound' : 'Turn sound on'} onClick={() => { unlocked = true; setSound(!sound, true); tap(); }}><Ico k={sound ? 'soundOn' : 'soundOff'} /></button>
    </nav>
    {work && <div className="isl-work" role="menu">
      {items.map((i: any, n: number) => <button key={n} role="menuitem" type="button" className="isl-work__row" onClick={() => { tap(); openPlace('my-work', { walk: true }); }}>
        <span className="isl-work__ic"><Ico k="book" /></span><span><b>{i.name}</b><small>{i.desc}</small></span></button>)}
    </div>}
    <nav className="view-toggle" aria-label="Switch view">
      <a href="./" aria-current="page">City</a>
      <a href="/#/studio" onClick={e => { e.preventDefault(); A.play('tap'); location.href = classicUrl(); }}>Classic</a>
    </nav>
  </>;
}

function MapButtons() {
  return <div className="isl-map" role="toolbar" aria-label="Map controls">
    <button type="button" className="isl-round isl-round--s" aria-label="Zoom in" onClick={() => { tap(); G.zoom = 1; }}><Ico k="plus" /></button>
    <button type="button" className="isl-round isl-round--s" aria-label="Zoom out" onClick={() => { tap(); G.zoom = -1; }}><Ico k="minus" /></button>
    <button type="button" className="isl-round isl-round--s" aria-label="See all the islands" onClick={() => { tap(); goWorld(); }}><Ico k="expand" /></button>
    <button type="button" className="isl-round isl-round--s" aria-label="Back to me" onClick={() => { tap(); goHero(); }}><Ico k="target" /></button>
  </div>;
}

function Joystick() {
  const knob = useRef<HTMLSpanElement>(null!), [on, setOn] = useState(false);
  const move = (e: React.PointerEvent<HTMLDivElement>) => {
    const r = e.currentTarget.getBoundingClientRect(), R = r.width / 2;
    let x = (e.clientX - r.left - R) / R, y = -(e.clientY - r.top - R) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; }
    G.joy.x = x; G.joy.y = y; G.run = l > 0.95 || runOn; knob.current.style.transform = `translate(${x * R * 0.55}px, ${-y * R * 0.55}px)`;
  };
  const end = () => { G.joy.x = G.joy.y = 0; G.run = runOn; knob.current.style.transform = ''; setOn(false); };
  return <div className={'isl-joy' + (on ? ' is-on' : '')} aria-hidden="true"
    onPointerDown={e => { unlock(); e.currentTarget.setPointerCapture(e.pointerId); setOn(true); G.hero.target = null; useUI.getState().set({ view: 'hero' }); G.follow = true; move(e); }}
    onPointerMove={e => { if (on) move(e); }} onPointerUp={end} onPointerCancel={end}><span ref={knob} /></div>;
}
let runOn = false;
function Actions() {
  const [run, setRun] = useState(false);
  return <div className="isl-acts">
    <button type="button" className="isl-round" aria-pressed={run} onClick={() => { tap(); runOn = !run; G.run = runOn; setRun(!run); }}><Ico k="run" /><span>Run</span></button>
    <button type="button" className="isl-round isl-round--l" onClick={() => { tap(); if (G.hero.jump <= 0) G.hero.jump = 0.6; }}><Ico k="jump" /><span>Jump</span></button>
  </div>;
}

function Prox() {
  const prox = useUI(s => s.prox);
  // proximity: a door (open the place) or the dog (pet it), checked 5x a second from the shared hero position
  useEffect(() => {
    const t = setInterval(() => {
      const h = G.hero, ui = useUI.getState(); if (!ui.ready) return;
      let best: any = null, bd = 2.6;
      const dd = Math.hypot(h.x - 5.5, h.y + 4.5); if (dd < bd) { bd = dd; best = { id: 'dog', label: 'Pet the dog' }; }
      for (const p of PLACES()) { const d = Math.hypot(h.x - p.door[0], h.y - p.door[1]); if (d < bd) { bd = d; best = { id: p.id, label: `Open ${p.name}` }; } }
      if ((best && best.id) !== (ui.prox && ui.prox.id)) ui.set({ prox: best });
    }, 200);
    return () => clearInterval(t);
  }, []);
  return <button type="button" className="isl-prox" hidden={!prox} onClick={() => { tap(); doProx(); }}>
    <Ico k={prox?.id === 'dog' ? 'paw' : 'door'} /><span>{prox?.label}</span>{!COARSE && <kbd>E</kbd>}</button>;
}
function doProx() { const p = useUI.getState().prox; if (!p) return; if (p.id === 'dog') petDog(); else openPlace(p.id); }

function Welcome() {
  const [on, sound] = [useUI(s => s.welcome), useUI(s => s.sound)];
  if (!on) return null;
  const close = () => { useUI.getState().set({ welcome: false }); st.welcomed = true; save(); };
  return <section className="isl-welcome" role="dialog" aria-modal="false" aria-labelledby="wT">
    <button type="button" className="isl-round isl-round--s isl-welcome__snd" aria-label={sound ? 'Mute sound' : 'Turn sound on'} onClick={() => { unlocked = true; setSound(!sound, true); }}><Ico k={sound ? 'soundOn' : 'soundOff'} /></button>
    <h2 id="wT">Hi, I'm Abhishek.</h2>
    <p>I design digital products. These small islands hold my studio, my work, how to reach me and a few places I love.</p>
    <p className="isl-welcome__hint">{COARSE ? 'Tap anywhere to walk. Red pins open my work.' : 'Click anywhere to walk, or use WASD. Red pins open my work.'}</p>
    <div className="isl-welcome__acts">
      <button className="btn-quiet" type="button" onClick={() => { unlock(); tap(); close(); }}>Look around</button>
      <button className="btn-primary" type="button" autoFocus onClick={() => { unlock(); tap(); close(); openPlace(C.welcomeTarget, { walk: true }); }}>See my work</button>
    </div>
  </section>;
}

const HOW = COARSE
  ? [['Joystick', 'Walk. Push to the edge to run.'], ['Tap', 'Walk there'], ['Jump', 'Hop on the spot'], ['Drag', 'Turn the view'], ['Pinch', 'Zoom in and out'], ['Tap a pin', 'Open that place'], ['Near the dog', 'Pet it']]
  : [['WASD / arrows', 'Walk. Hold Shift to run.'], ['Click', 'Walk there'], ['Space', 'Jump'], ['E', 'Open a door, pet the dog'], ['Drag', 'Turn the view'], ['Scroll', 'Zoom in and out'], ['Click a pin', 'Open that place']];
function Menu() {
  const [on, sound, dusk] = [useUI(s => s.menu), useUI(s => s.sound), useUI(s => s.dusk)];
  useUI(s => s.tick);
  if (!on) return null;
  const set = useUI.getState().set, pr = progress();
  return <><div className="sheet-scrim" onClick={() => set({ menu: false })} />
    <section className="isl-sheet" role="dialog" aria-modal="true" aria-label="Menu">
      <button type="button" className="isl-row isl-row--pass" onClick={() => { tap(); set({ menu: false, passport: true }); }}>
        <span className="isl-row__ic"><Ico k="stamp" /></span><span><b>Passport</b><small>{pr.done} of {pr.total} stamps</small></span><span className="isl-row__go">Open</span></button>
      <div className="isl-sheet__two">
        <button type="button" className="btn-quiet" onClick={() => { unlocked = true; setSound(!sound, true); tap(); }}><Ico k={sound ? 'soundOn' : 'soundOff'} />{sound ? 'Sound off' : 'Sound on'}</button>
        <button type="button" className="btn-quiet" onClick={() => { tap(); goWorld(); }}><Ico k="expand" />All islands</button>
        <button type="button" className="btn-quiet" aria-pressed={dusk} onClick={() => { tap(); set({ dusk: !dusk }); }}><Ico k={dusk ? 'sun' : 'moon'} />{dusk ? 'Daytime' : 'Dusk'}</button>
      </div>
      <h3 className="isl-sheet__h">How to explore</h3>
      <dl className="isl-how">{HOW.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
      <p className="isl-sheet__foot">Red pins are my work and studio. Visit them all to fill your passport.</p>
    </section></>;
}

function Passport() {
  const on = useUI(s => s.passport); useUI(s => s.tick);
  if (!on) return null;
  const set = useUI.getState().set, pr = progress();
  return <><div className="sheet-scrim" onClick={() => set({ passport: false })} />
    <section className="passport" role="dialog" aria-modal="true" aria-labelledby="passportTitle">
      <header className="passport__head"><h2 className="passport__title" id="passportTitle">Island passport</h2>
        <button className="hud-iconbtn" type="button" aria-label="Close passport" onClick={() => set({ passport: false })}><Ico k="close" /></button></header>
      <p className="isl-sheet__foot">{pr.done} of {pr.total} done. Open the places under the red pins and try the little things below.</p>
      {pr.complete && <div className="passport__complete"><p><strong>You have seen every island.</strong> You now know more about me than most people I meet. Want to say hello?</p>
        <button className="btn-primary" type="button" onClick={() => { set({ passport: false }); openPlace('say-hello', { walk: true }); }}>Say hello</button></div>}
      <h3 className="passport__section">Places</h3>
      <ul className="stamp-grid">{PLACES().map((p: any) => <li key={p.id} className={'stamp ' + (st.stamps[p.id] ? 'is-stamped' : '')}>
        <button type="button" onClick={() => { set({ passport: false }); openPlace(p.id, { walk: true }); }}><span className="stamp__mark"><Ico k="check" /></span><span>{p.name}</span></button></li>)}</ul>
      <h3 className="passport__section">Things to try</h3>
      <ul className="task-list">{C.tasks.map((t: any) => <li key={t.id} className={'task ' + (st.tasks[t.id] ? 'is-done' : '')}><span className="task__box"><Ico k="check" /></span><span className="task__label">{t.label}</span></li>)}</ul>
    </section></>;
}

function Panel() {
  const id = useUI(s => s.panel), content = useUI(s => s.content);
  const ref = useRef<HTMLHeadingElement>(null);
  useEffect(() => { if (id) ref.current?.focus({ preventScroll: true }); }, [id]);
  // always mounted: rt/hud.js watches #panelContent (MutationObserver) to add contact ways + outcomes
  const list = id ? PLACES() : [], p = (id && (list.find((p: any) => p.id === id) || VIRTUAL[id])) || {}, i = list.indexOf(p);
  const step = (d: number) => { tap(); openPlace(list[(Math.max(i, 0) + d + list.length) % list.length].id, { walk: true }); };
  return <aside className="place-panel" hidden={!id} role="dialog" aria-modal="false" aria-labelledby="panelTitle">
    <button className="place-panel__close hud-iconbtn" type="button" aria-label="Close" onClick={closePanel}><Ico k="close" /></button>
    <p className="place-panel__kicker">{p.kind}</p>
    <h2 className="place-panel__title" id="panelTitle" tabIndex={-1} ref={ref}>{p.name}</h2>
    {p.story && <p className="place-panel__story">{p.story}</p>}
    <div className="place-panel__content" id="panelContent" data-c={content ? 1 : 0} dangerouslySetInnerHTML={{ __html: id ? cardHtml(p.content || p.id) : '' }} />
    {p.link && <a className="btn-primary place-panel__cta" href={new URL(p.link, C.portfolio).href} target="_blank" rel="noopener"><span>{p.linkLabel || 'View case study'}</span><Ico k="arrow" /></a>}
    {i >= 0 && <nav className="place-panel__nav" aria-label="Places">
      <button className="btn-quiet" type="button" onClick={() => step(-1)}><Ico k="left" /><span>Prev</span></button>
      <span className="place-panel__step">{i + 1} of {list.length}</span>
      <button className="btn-quiet" type="button" onClick={() => step(1)}><span>Next</span><Ico k="right" /></button></nav>}
  </aside>;
}

function Loading() {
  const [ready, loaded, total] = [useUI(s => s.ready), useUI(s => s.loaded), useUI(s => s.total)];
  if (ready) return null;
  return <p className="isl-loading" role="status"><b>Abhishek's islands</b><span>Building the islands… {loaded}/{total}</span></p>;
}
function Toast() { const t = useUI(s => s.toast); return <div className={'toast' + (t ? ' is-on' : '')} role="status" aria-live="polite">{t}</div>; }

export default function Hud() {
  useEffect(() => {
    const KEYS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
    const down = (e: KeyboardEvent) => {
      const ui = useUI.getState();
      unlock();
      if (e.key === 'Escape') { if (ui.welcome) ui.set({ welcome: false }); else if (ui.passport) ui.set({ passport: false }); else if (ui.menu || ui.work) ui.set({ menu: false, work: false }); else closePanel(); return; }
      if ((e.target as HTMLElement).closest?.('input,textarea')) return;
      if (KEYS.includes(e.code)) { G.keys.add(e.code); e.preventDefault(); G.hero.target = null; G.follow = true; if (ui.view !== 'hero') ui.set({ view: 'hero' }); }
      else if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') G.run = true;
      else if (e.code === 'Space' && !(e.target as HTMLElement).closest?.('button,a')) { e.preventDefault(); if (G.hero.jump <= 0) G.hero.jump = 0.6; }
      else if (e.code === 'KeyE') doProx();
    };
    const up = (e: KeyboardEvent) => { G.keys.delete(e.code); if (e.code.startsWith('Shift')) G.run = runOn; };
    addEventListener('keydown', down, true); addEventListener('keyup', up); addEventListener('blur', () => G.keys.clear());
    addEventListener('pointerdown', unlock, { once: true, capture: true });
    return () => { removeEventListener('keydown', down, true); removeEventListener('keyup', up); };
  }, []);
  return <div className="isl-hud">
    <Loading />
    <TopBar />
    <MapButtons />
    {PHONE && <><Joystick /><Actions /></>}
    <Prox />
    <Welcome />
    <Menu />
    <Passport />
    <Panel />
    <Toast />
  </div>;
}
