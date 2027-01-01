// Island overlay: every screen over the 3D scene. Reference structure (danielyesung.com), our words, our rules.
// Mount once: <UI /> (it reads/writes the `ui` store in ./store.js). Needs ./ui.css.
import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ui, useUI, slots, placeName, isPhone } from './store';
import { Ico, ACT_ICON, WORK_ICON } from './icons';
import './ui.css';
import './tactile.css';
import { howIWorkContent as HIW } from '../../../../src/components/howIWorkContent.ts';


const vib = p => { try { navigator.vibrate && navigator.vibrate(p); } catch (e) { /* needs a gesture */ } };
const S = () => ui.getState();
const tap = () => vib(8);
// :active does not fire reliably under touch (iOS, a 2nd finger), so mark the pressed button by hand (data-down, not a class: React rewrites className when e.g. Ride turns is-on mid-press)
const pressDown = e => {
  const b = e.target.closest?.('button'); if (!b) return; b.dataset.down = '';
  const off = ev => { if (ev.pointerId !== e.pointerId) return; delete b.dataset.down; removeEventListener('pointerup', off, true); removeEventListener('pointercancel', off, true); };
  addEventListener('pointerup', off, true); addEventListener('pointercancel', off, true);
};
// phone sheets: drag the handle strip down to close (the strip has touch-action: none, so the sheet body still scrolls)
function Grab() {
  const down = e => {
    const el = e.currentTarget.parentElement, y0 = e.clientY; let dy = 0; e.currentTarget.setPointerCapture(e.pointerId);
    const g = e.currentTarget, mv = ev => { dy = Math.max(0, ev.clientY - y0); el.style.transform = `translateY(${dy}px)`; };
    const up = () => { g.removeEventListener('pointermove', mv); g.removeEventListener('pointerup', up); g.removeEventListener('pointercancel', up); el.style.transform = ''; if (dy > 60) S().set({ sheet: null }); };
    g.addEventListener('pointermove', mv); g.addEventListener('pointerup', up); g.addEventListener('pointercancel', up);
  };
  return useUI(s => s.phone) ? <span className="u-grab" aria-hidden="true" onPointerDown={down} /> : null;
}
// phone place sheet: drag down from the handle/header, or from the body when it is scrolled to the top, to close.
// Follows the finger; closes past 25% of its height or on a fast flick (> .5 px/ms), else springs back.
function useSheetDrag(box, phone, c) {
  useEffect(() => {
    const el = box.current; if (!el || !phone) return;
    let y0 = 0, dy = 0, on = false, ly = 0, lt = 0, v = 0;
    const start = y => { y0 = ly = y; lt = performance.now(); dy = v = 0; on = false; };
    const move = y => {
      const t = performance.now(); v = (y - ly) / Math.max(1, t - lt); ly = y; lt = t; dy = y - y0;   // d31: up = grow to full, down = shrink/close
      if (!on && Math.abs(dy) < 4) return false;
      if (!on) { on = true; el.style.animation = 'none'; el.style.transition = 'none'; }
      el.style.transform = `translateY(${Math.max(0, dy)}px)`; return true;
    };
    const end = () => {
      if (!on) return; on = false;
      el.style.transition = 'transform .26s cubic-bezier(.22, 1, .36, 1)';
      const full = el.classList.contains('is-full');
      if (dy < -30 || v < -0.4) { el.classList.add('is-full'); el.style.transform = ''; return; }
      if (full && (dy > 40 || v > 0.4)) { el.classList.remove('is-full'); el.style.transform = ''; return; }
      const go = dy > el.offsetHeight * 0.25 || v > 0.5;
      el.style.transform = go ? 'translateY(100%)' : '';
      const eat = e => { e.stopPropagation(); e.preventDefault(); };
      addEventListener('click', eat, true); setTimeout(() => removeEventListener('click', eat, true), 0);
      if (go) { el.classList.add('is-gone'); tap(); setTimeout(() => S().closePanel(), 240); }
    };
    const pd = e => {
      if (e.pointerType === 'touch' || e.button || !(e.target === el || e.target.closest('.u-panel__h'))) return;   // d31: touch goes through ts() (iOS pans the handle before pointer drags start)
      const id = e.pointerId; start(e.clientY);
      const pm = ev => { if (ev.pointerId === id && move(ev.clientY) && !el.hasPointerCapture(id)) el.setPointerCapture(id); };
      const pu = ev => { if (ev.pointerId !== id) return; el.removeEventListener('pointermove', pm); el.removeEventListener('pointerup', pu); el.removeEventListener('pointercancel', pu); end(); };
      el.addEventListener('pointermove', pm); el.addEventListener('pointerup', pu); el.addEventListener('pointercancel', pu);
    };
    const ts = e => {
      const hd = e.target === el || !!e.target.closest('.u-panel__h'), b = e.target.closest('.u-panel__b');
      if (e.touches.length > 1 || !(hd || (b && b.scrollTop <= 0))) return;
      start(e.touches[0].clientY); let live = true;
      const tm = ev => { if (!live) return; const y = ev.touches[0].clientY;
        if (!on && !hd && (y < y0 || (b && b.scrollTop > 0))) { live = false; return; }
        if (y > y0 || hd) { if (ev.cancelable) ev.preventDefault(); move(y); } };
      const te = () => { el.removeEventListener('touchmove', tm); el.removeEventListener('touchend', te); el.removeEventListener('touchcancel', te); if (live) end(); };
      el.addEventListener('touchmove', tm, { passive: false }); el.addEventListener('touchend', te); el.addEventListener('touchcancel', te);
    };
    el.addEventListener('pointerdown', pd); el.addEventListener('touchstart', ts, { passive: true });
    return () => { el.removeEventListener('pointerdown', pd); el.removeEventListener('touchstart', ts); };
  }, [phone, c]);
}
const tall = e => { const m = e.currentTarget; if (m.naturalHeight > m.naturalWidth) m.classList.add('is-tall'); };
// the studio site's plan icons (src/studio/PricingStudio.tsx PlanIcon): cube for one project, flame for the subscription
const Fire = () => <svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true"><defs>
  <linearGradient id="u-fire-o" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stopColor="#e8590c" /><stop offset=".6" stopColor="#f59f00" /><stop offset="1" stopColor="#ffd43b" /></linearGradient>
  <linearGradient id="u-fire-i" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stopColor="#ffd43b" /><stop offset="1" stopColor="#fff3bf" /></linearGradient></defs>
  <path fill="url(#u-fire-o)" d="M12 2.5c.6 3.1 3 4.6 4.6 7 1.3 1.9 1.9 3.6 1.9 5.4A6.5 6.5 0 0 1 12 21.5a6.5 6.5 0 0 1-6.5-6.6c0-2.3 1.2-4.2 2.6-5.6.2 1.5.9 2.6 2 3.1-.4-3.5.6-6.6 1.9-9.9Z" />
  <path fill="url(#u-fire-i)" d="M12 11.3c.4 1.6 1.6 2.4 2.3 3.6.5.8.7 1.5.7 2.2a3 3 0 0 1-6 0c0-1.1.5-2 1.2-2.7.2.6.5 1 1 1.2-.1-1.6.2-2.9.8-4.3Z" /></svg>;
// How I Work sheet: the studio site's How I Work tabs (src/components/howIWorkContent.ts) as segmented sub tabs
const HW_TABS = ['process', 'method', 'bestWhere', 'certificates'];
const HW_SHORT = { process: 'Approach', method: 'Process', bestWhere: 'Best fit', certificates: 'Certs' };   // d31: short labels so all four tabs fit the phone sheet with even padding
function HowTabs() {
  const [on, setOn] = useState(0), [f, setF] = useState(0), refs = useRef([]);
  const key = e => {
    const n = { ArrowRight: on + 1, ArrowLeft: on - 1, Home: 0, End: HW_TABS.length - 1 }[e.key]; if (n == null) return;
    e.preventDefault(); const x = (n + HW_TABS.length) % HW_TABS.length; setOn(x); refs.current[x]?.focus();
  };
  const T = HIW[HW_TABS[on]], cert = HIW.certificates, isCert = HW_TABS[on] === 'certificates';
  return <>
    <div className="u-seg" role="tablist" aria-label="How I work">{HW_TABS.map((t, i) => <button key={t} ref={n => { refs.current[i] = n; }} type="button" role="tab" id={'u-hw-t' + i}
      aria-selected={i === on} aria-controls="u-hw-p" tabIndex={i === on ? 0 : -1} onClick={() => { tap(); setOn(i); }} onKeyDown={key}>{HW_SHORT[t] || HIW[t].tab}</button>)}</div>
    <div className="u-hw" role="tabpanel" id="u-hw-p" aria-labelledby={'u-hw-t' + on} tabIndex={0} key={on}>
      <h3 className="u-h2">{T.heading}</h3>{T.summary && <p className="u-body">{T.summary}</p>}
      {T.items && !isCert && <ul className="u-items">{T.items.map(x => <li key={x.id}><small className="u-tag">{x.id}</small><b>{x.title}</b><small>{x.body}</small></li>)}</ul>}
      {T.steps && <ol className="u-items u-steps">{T.steps.map(s => <li key={s.title}><b>{s.title}</b><small className="u-out">{s.shift} · {s.timing}</small><small>{s.body}</small>
        <small><b className="u-mini">{T.aiHeading}</b>{s.ai}</small><b className="u-mini">{T.getHeading}</b>
        <ul className="u-feats">{s.get.map(g => <li key={g}><Ico k="check" size={20} />{g}</li>)}</ul></li>)}</ol>}
      {isCert && <>
        {cert.filters.length > 2 && <div className="u-chips" role="group" aria-label="Certificate area">{cert.filters.map((x, i) => <button key={x} type="button" aria-pressed={i === f} onClick={() => setF(i)}>{x}</button>)}</div>}
        <ul className="u-items">{cert.items.filter(x => !f || x.area === cert.filters[f]).map(x => <li key={x.id}>
          <div className="u-plan__id">{x.logo ? <img className="u-logo" src={x.logo} alt="" /> : <span className="u-plan__ic"><Ico k="stamp" size={24} /></span>}<div><b>{x.name}</b><small>{x.issuer}</small></div></div>
          {x.score && <small>{cert.passed} {x.score}</small>}
          <small><b className="u-mini">{x.benefit.title}</b>{x.benefit.body}</small></li>)}</ul>
      </>}
    </div>
  </>;
}
// keeps a closing overlay on screen for its exit animation (.is-out in ui.css), then unmounts it
function Leave({ on, ms, children }) {
  const last = useRef(null), [, bump] = useState(0);
  if (on) last.current = children;
  useEffect(() => { if (on) return; const t = setTimeout(() => { last.current = null; bump(x => x + 1); }, ms); return () => clearTimeout(t); }, [on]);
  if (!on && !last.current) return null;
  return <div className={'u-lv' + (on ? '' : ' is-out')}>{on ? children : last.current}</div>;
}

export default function UI() {
  const [phase, phone, sheet, panel] = [useUI(s => s.phase), useUI(s => s.phone), useUI(s => s.sheet), useUI(s => s.panel)];
  useEffect(() => {
    const mq = matchMedia('(hover: none) and (pointer: coarse), (max-width: 699px)'), f = () => S().set({ phone: isPhone() });
    mq.addEventListener('change', f);
    const key = e => {
      const s = S();
      if (e.key === 'Escape') { if (s.sheet) s.set({ sheet: null }); else if (s.card) s.set({ card: null }); else if (s.panel) s.closePanel(); }
      if (e.key === 'Enter' && s.phase === 'welcome' && !e.target.closest?.('button')) { s.begin(); s.openPanel('my-work', 0); }
    };
    addEventListener('keydown', key);
    return () => { mq.removeEventListener('change', f); removeEventListener('keydown', key); };
  }, []);
  return <div className={'u-root' + (phone ? ' is-phone' : ' is-desk')} onPointerDownCapture={pressDown}>
    {phase === 'loading' ? <Loading /> : <>
      <TopBar />
      {phase === 'welcome' && <Welcome />}
      {!panel && phase === 'play' && <PhoneControls />}
      {!panel && !phone && <DeskControls />}   {/* the reference shows the desktop camera buttons + help under the welcome card too */}
      {phase === 'play' && <Prox />}
      <Toast /><Postcard />
      <Leave on={!!panel} ms={300}>{panel && <Panel id={panel} />}</Leave>
      <Leave on={sheet === 'passport'} ms={200}><Passport /></Leave>
      {sheet === 'complete' && <Complete />}
    </>}
  </div>;
}

// ---------------------------------------------------------------- 1 loading: the scene shows the clay chain; we add one line + progress
function Loading() {
  const [annD] = useState(() => -(Date.now() % 5200) + 'ms');
  useLayoutEffect(() => { window.__annSync?.(); }, []);
  const [l, t] = [useUI(s => s.loaded), useUI(s => s.total)], pct = Math.round(t ? Math.min(1, l / t) * 100 : 0);
  return <div className="u-load" role="status" aria-live="polite">
    <span className="ann" aria-hidden="true" style={{ '--ann-d': annD }}><b><i /></b></span>
    <p className="u-load__name">{useUI(s => s.content)?.owner || 'Abhishek'}</p>
    <p className="u-load__t">Ann is taking you to the islands</p>
    <div className="u-load__bar" aria-hidden="true"><i style={{ width: pct + '%' }}><b /></i></div>
    <p className="u-load__n">{pct}%</p>
  </div>;
}

// ---------------------------------------------------------------- 2 welcome: sheet on phones, floating card on desktop
function Welcome() {
  const [c, phone] = [useUI(s => s.content), useUI(s => s.phone)];
  const [lines, xy] = [c?.sections?.about?.lines || [], useUI(s => s.heroXY)];
  // desktop: float beside the hero like the reference (fallback: right of centre)
  const style = phone ? undefined : { left: Math.min(innerWidth - 424, (xy ? xy[0] : innerWidth / 2) + 56), top: Math.max(84, (xy ? xy[1] : innerHeight * 0.36) - 40) };
  return <section className="u-card u-welcome" style={style} role="dialog" aria-labelledby="u-wt">
    <h2 id="u-wt" className="u-h1">Hi, I'm {c?.owner || 'Abhishek'}</h2>
    {lines.map((t, i) => <p key={i} className="u-body">{i ? t : t.replace(/^I'm [^,]+, /, "I'm ")}</p>)}
    <p className="u-hint">{phone ? 'Tap anywhere to walk. The coral pins are my work.' : 'Click anywhere to walk, or use WASD. The coral pins are my work.'}</p>
    <div className="u-row2">
      <button type="button" className="u-btn u-btn--soft" onClick={() => { tap(); S().begin(); }}>Look around</button>
      <button type="button" className="u-btn u-btn--main" onClick={() => { tap(); S().begin(); S().openPanel('my-work', 0); }}>See my work{!phone && <kbd>Enter</kbd>}</button>
    </div>
  </section>;
}

// ---------------------------------------------------------------- 3 top bar: name pill + progress, nav + sound, menu and work dropdowns
function Progress() {
  useUI(s => s.stamps); useUI(s => s.content);
  const p = S().progress();
  return <span className="u-pp"><span className="u-pp__bar"><i style={{ width: (p.total ? p.done / p.total * 100 : 0) + '%' }} /></span><span className="u-pp__n">{p.done}/{p.total}</span></span>;
}
function TopBar() {
  const [sheet, sound, c] = [useUI(s => s.sheet), useUI(s => s.sound), useUI(s => s.content)];
  useUI(s => s.stamps); const pg = S().progress(), who = c?.owner || 'Abhishek';
  const toggle = k => { tap(); S().set({ sheet: sheet === k ? null : k }); };
  return <>
    <div className="u-top" style={{ display: 'contents' }}>{/* box only for ?layout= (ui/layouts) */}
    <button type="button" className="u-name" aria-expanded={sheet === 'menu'} aria-label={`${who} ${pg.done}/${pg.total}, menu, stamps and how to explore`} onClick={() => toggle('menu')}>
      <span className="u-name__t">{who}</span><Progress />
    </button>
    <nav className="u-nav" aria-label="Site">
      <button type="button" onClick={() => { tap(); S().openPanel('travel'); }}>About</button>
      <button type="button" aria-expanded={sheet === 'work'} className={sheet === 'work' ? 'is-on' : ''} onClick={() => toggle('work')}>Work</button>
      <button type="button" onClick={() => { tap(); S().openPanel('say-hello'); }}>Contact</button>
      <button type="button" className="u-nav__ico" aria-pressed={sound} aria-label={sound ? 'Mute sound' : 'Turn sound on'} onClick={() => { tap(); S().setSound(!sound); }}><Ico k={sound ? 'soundOn' : 'soundOff'} size={18} /></button>
    </nav>
    <Views />
    </div>
    <Leave on={sheet === 'menu'} ms={150}><Menu /></Leave>
    <Leave on={sheet === 'work'} ms={150}><WorkMenu /></Leave>
  </>;
}
// 3D | Classic, the same switch as the agency page (src/components/ViewLinks.tsx): Classic = the one-man design agency page.
const CLASSIC_URL = '/#/studio';
const VIEW_ICO = { city: 'M2.5 13.5h11M4 13.5V7l4-3 4 3v6.5M6.5 13.5v-3h3v3', classic: 'M2.5 3h11v10h-11zM2.5 6h11M6 6v7' };
const ViewIco = ({ d }) => <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d} /></svg>;
const preClassic = () => { if (!document.querySelector('link[rel=prefetch][href="/"]')) document.head.append(Object.assign(document.createElement('link'), { rel: 'prefetch', href: '/' })); };
// islands -> agency: the scene sinks back, a cream sheet (the agency page's background) wipes up, the agency page fades in under its own cover
function goClassic(e) {
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
  e.preventDefault(); tap();
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  try { sessionStorage.setItem('view-swap', 'classic'); } catch { /* private mode: no cover, plain load */ }
  let dark = false; try { dark = localStorage.getItem('project-view-theme') === 'dark'; } catch { /* default light */ }
  const w = document.createElement('div'); w.className = 'view-wipe' + (dark ? ' is-dark' : ''); w.setAttribute('aria-hidden', 'true');
  w.innerHTML = '<div class="view-wipe__in"><span class="ann" style="--ann-d:' + -(Date.now() % 5200) + 'ms"><b><i></i></b></span><p>Back to the studio</p></div>';
  document.body.append(w); window.__annSync?.();
  requestAnimationFrame(() => requestAnimationFrame(() => { document.documentElement.dataset.leaving = 'classic'; }));
  setTimeout(() => { location.href = CLASSIC_URL; }, reduce ? 0 : 460);
}
// Back from the agency page restores this one from the back/forward cache with the wipe still up: take it down.
addEventListener('pageshow', e => { if (!e.persisted) return; delete document.documentElement.dataset.leaving; document.querySelectorAll('.view-wipe').forEach(n => n.remove()); });
function Views() {
  return <nav className="u-views" aria-label="Switch view">
    <span className="view-ring" aria-hidden="true"><i /></span>
    <a href="./index.html" aria-current="page" onClick={e => e.preventDefault()}><ViewIco d={VIEW_ICO.city} />3D</a>
    <a href={CLASSIC_URL} title="One-man design agency" onClick={goClassic} onPointerEnter={preClassic} onFocus={preClassic} onTouchStart={preClassic}><ViewIco d={VIEW_ICO.classic} />Classic</a>
  </nav>;
}
function WorkMenu() {
  const items = useUI(s => s.content)?.sections?.work?.items || [];
  return <div className="u-card u-drop u-drop--r" role="menu" aria-label="My work"><Grab />
    {items.map((w, i) => <button key={i} type="button" role="menuitem" className="u-wrow" onClick={() => { tap(); S().openPanel('my-work', i); }}>
      <span className="u-wrow__ic"><Ico k={WORK_ICON[i % WORK_ICON.length]} size={18} /></span>
      <span><b>{w.name}</b><small>{w.desc}</small></span>
    </button>)}
  </div>;
}
const HOW_PHONE = [['Circle', 'Drag it to walk. Push further to go faster.'], ['Ride', 'Hop on the scooter. Tap again to walk.'], ['Jump', 'A small hop, on foot or scooter'], ['Tap', 'Walk there (long trips go by scooter)'], ['Drag', 'Turn the view'], ['Pinch', 'Zoom in and out'], ['Tap a pin', 'Open that place']];
const HOW_DESK = [['W A S D', 'Walk'], ['Shift', 'Ride the scooter'], ['Space', 'Jump'], ['E', 'Open, pet, sit: whatever is near'], ['Click', 'Walk there (long trips go by scooter)'], ['Drag', 'Turn the view'], ['Scroll', 'Zoom in and out'], ['Click a pin', 'Open that place']];
function Menu() {
  const [phone, sound] = [useUI(s => s.phone), useUI(s => s.sound)];
  useUI(s => s.stamps); const p = S().progress();
  return <div className="u-card u-drop u-drop--l u-menu" role="dialog" aria-label="Menu"><Grab />
    <button type="button" className="u-prow" onClick={() => { tap(); S().set({ sheet: 'passport' }); }}>
      <span className="u-prow__ic"><Ico k="passport" /></span>
      <span className="u-prow__t"><b>Stamps</b><small>{p.done} of {p.total} found</small></span>
      <span className="u-prow__go">Open</span>
    </button>
    <div className="u-row2">
      <button type="button" className="u-btn u-btn--soft u-btn--s" aria-pressed={sound} onClick={() => { tap(); S().setSound(!sound); }}><Ico k={sound ? 'soundOn' : 'soundOff'} size={16} />{sound ? 'Sound off' : 'Sound on'}</button>
      <button type="button" className="u-btn u-btn--soft u-btn--s" onClick={() => { tap(); S().camera('world'); S().set({ sheet: null }); }}><Ico k="expand" size={16} />All islands</button>
    </div>
    <h3 className="u-h3">How to explore</h3>
    <dl className="u-how">{(phone ? HOW_PHONE : HOW_DESK).map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
    <p className="u-foot">Coral pins hold my work. Postcards float over places I love. Find all {p.total} to fill your stamps.</p>
  </div>;
}

// ---------------------------------------------------------------- 4 joystick + round action buttons (phones and, since 1 Jan, desktop too)
// act on finger-down: iOS drops click for a 2nd finger while the 1st holds the joystick (ride/jump while walking); keyboard Enter still clicks
const press = fn => ({ onPointerDown: e => { e.preventDefault(); fn(); }, onClick: e => { if (e.detail === 0) fn(); } });
function Joystick() {
  const base = useRef(null), knob = useRef(null), on = useRef(false);
  const move = e => {
    const r = base.current.getBoundingClientRect(), R = r.width / 2;
    let x = (e.clientX - r.left - R) / R, y = -(e.clientY - r.top - R) / R; const m = Math.min(1, Math.hypot(x, y));
    if (m > 0) { const l = Math.hypot(x, y); x = x / l * m; y = y / l * m; }
    // his stick feel (measured 30 Dec at 390x844): ~8 px dead zone, then ~0.28 speed rising with distance squared to full at ~38 px = the knob's 0.6 R edge
    const s = m < 0.125 ? 0 : Math.min(1, 0.28 + 2 * m * m), k = m > 0 ? s / m : 0;
    S().set({ joy: { x: x * k, y: y * k, mag: s } }); knob.current.style.transform = `translate(${x * R * 0.6}px, ${-y * R * 0.6}px)`;
  };
  const end = () => { on.current = false; S().set({ joy: { x: 0, y: 0, mag: 0 } }); knob.current.style.transform = ''; base.current.classList.remove('is-on'); };
  return <div ref={base} className="u-joy" role="application" aria-label="Walk: drag the circle. Push further to go faster."
    onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); on.current = true; base.current.classList.add('is-on'); move(e); }}
    onPointerMove={e => on.current && move(e)} onPointerUp={end} onPointerCancel={end}><span ref={knob} className="u-joy__k" /></div>;
}
const actKind = verb => (verb || '').split(' ')[0].toLowerCase();
function PhoneControls() {
  const [ride, prox] = [useUI(s => s.ride), useUI(s => s.prox)];
  return <>
    <Joystick />
    <div className="u-acts">
      {prox && <button type="button" className="u-round u-round--ctx" {...press(() => { vib(12); S().set(s => ({ act: s.act + 1 })); })} aria-label={prox.verb}><Ico k={ACT_ICON[actKind(prox.verb)] || 'door'} size={22} /><span>{prox.verb}</span></button>}
      <button type="button" className={'u-round u-round--m' + (ride ? ' is-on' : '')} aria-pressed={ride} {...press(() => { tap(); S().set(s => ({ ride: !s.ride })); })}><Ico k="scooter" size={22} /><span>Ride</span></button>
      <button type="button" className="u-round u-round--l" {...press(() => { vib(10); S().set(s => ({ jump: s.jump + 1 })); })}><Ico k="jump" size={24} /><span>Jump</span></button>
    </div>
  </>;
}

// ---------------------------------------------------------------- 5 desktop: camera buttons bottom-right, help + stamps bottom-left
function DeskControls() {
  useUI(s => s.stamps); const p = S().progress(), cam = k => () => { tap(); S().camera(k); };
  return <>
    <div className="u-cam" role="toolbar" aria-label="Camera">
      <button type="button" className="u-round" aria-label="Zoom in" onClick={cam('in')}><Ico k="plus" /></button>
      <button type="button" className="u-round" aria-label="Zoom out" onClick={cam('out')}><Ico k="minus" /></button>
      <button type="button" className="u-round" aria-label="See all the islands" onClick={cam('world')}><Ico k="expand" /></button>
      <button type="button" className="u-round" aria-label="Back to me" onClick={cam('hero')}><Ico k="target" /></button>
    </div>
    <div className="u-help">
      <button type="button" className="u-round" aria-label="How to explore" onClick={() => { tap(); S().set({ sheet: 'menu' }); }}><Ico k="help" /></button>
      <button type="button" className="u-chip" aria-label={`Stamps, ${p.done} of ${p.total}`} onClick={() => { tap(); S().set({ sheet: 'passport' }); }}><Ico k="passport" size={18} />{p.done}/{p.total}</button>
    </div>
  </>;
}

// ---------------------------------------------------------------- 6 proximity pill, toast, postcard, place panel, stamps, complete
function Prox() {
  const [prox, xy, phone] = [useUI(s => s.prox), useUI(s => s.heroXY), useUI(s => s.phone)];
  if (!prox || phone) return null;   // d31: phones show the dark door button instead (the pill doubled it)
  const style = !phone && xy ? { left: xy[0], top: xy[1] } : undefined;
  return <div className={'u-prox' + (style ? ' is-anchored' : '')} style={style} role="status">
    {!phone && <kbd>{prox.key || 'E'}</kbd>}<span>{prox.verb}</span>
  </div>;
}
function Toast() {
  const t = useUI(s => s.toastMsg);
  return <div className={'u-toast' + (t ? ' is-on' : '')} role="status" aria-live="polite">{t}</div>;
}
function Postcard() {
  const c = useUI(s => s.card);
  if (!c) return null;
  return <section className="u-card u-post" role="dialog" aria-labelledby="u-pt">
    <div className="u-post__stamp" aria-hidden="true"><Ico k="pin" size={26} /><span>{c.where}</span></div>
    <div className="u-post__tx">
      <h3 id="u-pt" className="u-h2">{c.title}</h3>
      {(c.lines || []).map((l, i) => <p key={i} className="u-body">{l}</p>)}
    </div>
    <button type="button" className="u-x" aria-label="Close the postcard" onClick={() => S().set({ card: null })}><Ico k="close" size={18} /></button>
  </section>;
}

function Section({ s, c, focus }) {
  const href = l => (l?.startsWith('#') ? (c.classicBase || '/') + l : l);
  return <section className="u-sec">
    {s.title && <h3 className="u-h2">{s.title}</h3>}
    {s.body && <p className="u-body">{s.body}</p>}
    {(s.lines || []).map((l, i) => <p key={i} className="u-body">{l}</p>)}
    {s.hiw && <HowTabs />}
    {s.items && <ul className="u-items">{s.items.map((it, i) => <li key={i} className={i === focus ? 'is-focus' : ''}>
      {it.video ? <video ref={v => { if (v && !v.dataset.go) { v.dataset.go = 1; v.muted = true; v.defaultMuted = true; v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.play().catch(() => {}); } }} src={it.video} poster={it.img} muted loop playsInline autoPlay preload="auto" aria-hidden="true" /> : it.img && <img src={it.img} alt="" loading="lazy" onLoad={tall} />}
      {it.feats ? <div className="u-plan__id"><span className="u-plan__ic">{i ? <Fire /> : <Ico k="cube" size={26} />}</span><div><b>{it.name}</b><small>{it.sub}</small></div></div>
        : <><b>{it.name}</b>{(it.desc || it.sub) && <small>{it.desc || it.sub}</small>}</>}
      {it.out && <small className="u-out">You get {it.out}</small>}
      {it.price && <p className="u-price">{it.price} <small>{it.unit}</small></p>}
      {it.feats && <ul className="u-feats">{it.feats.map(f => <li key={f}><Ico k="check" size={20} />{f}</li>)}</ul>}
      {it.cta && <a className={'u-btn u-plan__cta ' + (i ? 'u-btn--main' : 'u-btn--soft')} href={c.booking} target="_blank" rel="noreferrer">{it.cta}</a>}
      {it.link && <a className="u-link" href={href(it.link)} target={it.link.startsWith('http') ? '_blank' : undefined} rel="noreferrer">Open <Ico k="arrow" size={14} /></a>}
    </li>)}</ul>}
    {s.stamps && <ul className="u-stamps">{Array.from({ length: 10 }, (_, i) => s.stamps[i] || { empty: true }).map((t, i) => <li key={i} className={'u-stamp' + (t.empty ? ' is-empty' : '')}>
      <div className="u-stamp__art" style={{ '--ink': t.ink, rotate: t.empty ? '0deg' : (i * 37 % 11) - 5 + 'deg' }}>
        <svg viewBox="0 0 100 100" aria-hidden="true">{t.empty || t.shape === 'rect'
          ? <><rect x="4" y="16" width="92" height="68" rx="8" />{!t.empty && <rect x="11" y="23" width="78" height="54" rx="4" strokeDasharray="3 3" />}</>
          : <><circle cx="50" cy="50" r="46" /><circle cx="50" cy="50" r="38" strokeDasharray="3 3" /></>}</svg>
        {t.empty ? <b>?</b> : <><b>{t.city}</b><small>{t.date}</small></>}
      </div>
      <span className="u-stamp__l">{t.empty ? 'Next trip' : t.place || t.city}</span>
    </li>)}</ul>}
    {s.orders && <ul className="u-orders">{s.orders.map(o => <li key={o.name} className="u-order"><img src={o.img} alt={o.alt} width="92" height="92" loading="lazy" />
      <div><b>{o.name}</b><span>{o.sub}</span><p>{o.note}</p></div></li>)}</ul>}
    {s.ways && <ul className="u-ways">{s.ways.map(w => <li key={w}>{w}</li>)}</ul>}
    {s.cta && <a className="u-btn u-btn--main" href={c.booking} target="_blank" rel="noreferrer">{s.cta}</a>}
  </section>;
}
function Panel({ id }) {
  const [c, wi] = [useUI(s => s.content), useUI(s => s.workIndex)];
  const ref = useRef(null), box = useRef(null), phone = useUI(s => s.phone);
  useEffect(() => { ref.current?.focus(); }, [id]);
  useSheetDrag(box, phone, c);
  if (!c) return null;
  const order = Object.keys(c.places), n = order.indexOf(id), p = c.places[id];
  const go = d => { tap(); S().openPanel(order[(n + d + order.length) % order.length]); };
  return <aside ref={box} className={"u-panel u-panel--" + id} role="dialog" aria-modal="false" aria-labelledby="u-panel-t">
    <header className="u-panel__h">
      <div><small className="u-kicker">Place {n + 1} of {order.length}</small><h2 id="u-panel-t" className="u-h1">{placeName(id)}</h2></div>
      <button ref={ref} type="button" className="u-x" aria-label="Close" onClick={() => S().closePanel()}><Ico k="close" size={18} /></button>
    </header>
    <div className="u-panel__b" key={id}>{(p?.sections || []).map(k => c.sections[k] && <Section key={k} s={c.sections[k]} c={c} focus={id === 'my-work' ? wi : -1} />)}</div>
    <footer className="u-panel__f">
      <button type="button" className="u-btn u-btn--soft u-btn--s" onClick={() => go(-1)}><Ico k="left" size={16} />{placeName(order[(n - 1 + order.length) % order.length])}</button>
      <button type="button" className="u-btn u-btn--soft u-btn--s" onClick={() => go(1)}>{placeName(order[(n + 1) % order.length])}<Ico k="right" size={16} /></button>
    </footer>
  </aside>;
}

function Slot({ x, round }) {
  const on = useUI(s => !!s.stamps[x.id]);
  return <li className={'u-slot' + (on ? ' is-on' : '') + (round ? ' u-slot--r' : '')}>
    <span className="u-slot__m" aria-hidden="true">{on ? <Ico k="stamp" size={30} /> : <Ico k={round ? 'pin' : 'layout'} size={22} />}</span>
    <span className="u-slot__n">{x.name}</span><span className="u-sr">{on ? 'found' : 'not found yet'}</span>
  </li>;
}
function Passport() {
  const c = useUI(s => s.content); useUI(s => s.stamps);
  const s = slots(c), p = S().progress(), ref = useRef(null);
  useEffect(() => { ref.current?.focus(); }, []);
  return <div className="u-scrim u-scrim--pass" onClick={e => e.target === e.currentTarget && S().set({ sheet: null })}>
    <section className="u-card u-pass" role="dialog" aria-modal="true" aria-labelledby="u-pass-t"><Grab />
      <header className="u-pass__h"><h2 id="u-pass-t" className="u-h1">Stamps</h2>
        <button ref={ref} type="button" className="u-x" aria-label="Close" onClick={() => S().set({ sheet: null })}><Ico k="close" size={18} /></button></header>
      <p className="u-body">{p.done} of {p.total} found. Open my work at the coral pins, and catch the postcards over places I love.</p>
      <h3 className="u-h3">My work</h3>
      <ul className="u-slots">{s.work.map(x => <Slot key={x.id} x={x} />)}</ul>
      <h3 className="u-h3">Places I love</h3>
      <ul className="u-slots">{s.places.map(x => <Slot key={x.id} x={x} round />)}</ul>
    </section>
  </div>;
}
function Complete() {
  const p = S().progress();
  return <div className="u-scrim">
    <section className="u-card u-done" role="dialog" aria-modal="true" aria-labelledby="u-done-t">
      <span className="u-done__seal" aria-hidden="true"><Ico k="stamp" size={44} /></span>
      <h2 id="u-done-t" className="u-h1">All {p.total} found</h2>
      <p className="u-body">You've walked every corner of my islands. Look, the lamps are coming on.</p>
      <p className="u-body">If you stayed this long, we should probably talk.</p>
      <div className="u-row2">
        <button type="button" className="u-btn u-btn--soft" onClick={() => S().set({ sheet: null })}>Wander on</button>
        <button type="button" className="u-btn u-btn--main" onClick={() => { tap(); S().openPanel('say-hello'); }}>Say hello</button>
      </div>
    </section>
  </div>;
}
