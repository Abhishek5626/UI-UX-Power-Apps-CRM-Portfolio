// Street life: small SVG pedestrians (2-frame step) + auto-rickshaw / scooters on the roads, all in world metres
// projected with CityCore.project. Pauses when the tab is hidden or an element is off screen; static under reduced motion.
(function () {
  const K = window.CityCore, world = document.getElementById('world');
  if (!K || !world) return;
  const RM = matchMedia('(prefers-reduced-motion: reduce)'), W = K.W, H = K.H;
  const SK = ['#c98f73', '#a8704f', '#8a5a44', '#d9a98d'], CL = ['#8fa58b', '#d89282', '#c9b27a', '#7d8fa3', '#b98aa0', '#e8e2d8', '#6f7a42'], HAIR = '#2c2825';
  const walkerSvg = (i) => `<svg viewBox="0 0 16 36" aria-hidden="true"><ellipse cx="8" cy="34" rx="6" ry="1.6" fill="rgba(40,30,20,.25)"/>
    <g class="lf__leg lf__leg--a"><rect x="4.6" y="22" width="3" height="11" rx="1.4" fill="#4a4038"/></g><g class="lf__leg lf__leg--b"><rect x="8.4" y="22" width="3" height="11" rx="1.4" fill="#5b5048"/></g>
    <rect x="3.5" y="11" width="9" height="13" rx="3.5" fill="${CL[i % CL.length]}"/><circle cx="8" cy="7" r="4.2" fill="${SK[i % SK.length]}"/><path d="M3.9 6.5C4 2.6 12 2.6 12.1 6.5 10 5 6 5 3.9 6.5z" fill="${HAIR}"/></svg>`;
  const AUTO = `<svg viewBox="0 0 64 44" aria-hidden="true"><ellipse cx="32" cy="41" rx="28" ry="3" fill="rgba(40,30,20,.25)"/>
    <path d="M6 30V16c0-5 5-9 11-9h19c6 0 11 3 13 8l6 5c2 1.5 3 3.5 3 6v4z" fill="#e0b84f"/><path d="M6 30V16c0-5 5-9 11-9h19c6 0 11 3 13 8H6z" fill="#3f5f55"/><rect x="12" y="14" width="22" height="9" rx="2" fill="#2c2825" opacity=".55"/>
    <rect x="53" y="24" width="6" height="4" rx="2" fill="#fff3c9"/><g class="lf__wheel"><circle cx="16" cy="35" r="6" fill="#2c2825"/><circle cx="16" cy="35" r="2.4" fill="#b9b6b0"/></g><g class="lf__wheel"><circle cx="50" cy="35" r="6" fill="#2c2825"/><circle cx="50" cy="35" r="2.4" fill="#b9b6b0"/></g></svg>`;
  const SCOOT = (c) => `<svg viewBox="0 0 44 40" aria-hidden="true"><ellipse cx="22" cy="37" rx="18" ry="2.6" fill="rgba(40,30,20,.25)"/>
    <circle cx="19" cy="9" r="4" fill="#a8704f"/><path d="M15.5 8c.5-4 7.5-4 8 0-2-1.2-6-1.2-8 0z" fill="${HAIR}"/><path d="M14 14c0-2 9-2 10 0l2 10h-12z" fill="#d89282"/>
    <path d="M10 28h20c2 0 3 2 3 4H9c0-2 0-4 1-4z" fill="${c}"/><path d="M28 18l3 12M28 18h4" stroke="#6b625b" stroke-width="2" fill="none" stroke-linecap="round"/><rect x="12" y="25" width="9" height="3" rx="1.5" fill="#4a3f38"/>
    <g class="lf__wheel"><circle cx="11" cy="32" r="5" fill="#2c2825"/><circle cx="11" cy="32" r="2" fill="#b9b6b0"/></g><g class="lf__wheel"><circle cx="33" cy="32" r="5" fill="#2c2825"/><circle cx="33" cy="32" r="2" fill="#b9b6b0"/></g></svg>`;

  // pavements (offset = carriageway/2 + pavement/2 from layout_plan STREETS) and lanes (left-hand traffic)
  const WALK = [[-35, 5, -5, 5], [8, 5, 35, 5], [-30, -5, -8, -5], [10, -5, 38, -5], [-30, 50, 10, 50], [15, 42, 55, 42], [-36, -55, -36, -12], [44, -55, 44, -10], [-30, -36, 30, -36], [48, 5, 85, 5]];
  const CARS = [{ svg: AUTO, w: 64, h: 44, a: [-95, 1.75], b: [75, 1.75], axis: 'x', v: 6.5 }, { svg: SCOOT('#8fa58b'), w: 44, h: 40, a: [75, -1.75], b: [-95, -1.75], axis: 'x', v: 8.5 },
    { svg: SCOOT('#e8e2d8'), w: 44, h: 40, a: [-95, 46 + 1.4], b: [75, 46 + 1.4], axis: 'x', v: 8 }, { svg: AUTO, w: 64, h: 44, a: [-40 + 1.4, -60], b: [-40 + 1.4, 40], axis: 'y', v: 6 }];
  const items = [];
  const mk = (cls, html, w, h) => { const el = document.createElement('div'); el.className = 'sprite lf ' + cls; el.style.cssText = `width:${w}px;height:${h}px;margin:${-h + 3}px 0 0 ${-w / 2}px`; el.innerHTML = html; world.insertBefore(el, world.querySelector('.hero')); return el; };
  WALK.forEach((s, i) => { const el = mk('lf--walker', walkerSvg(i), 16, 36); items.push({ el, kind: 'w', s, t: (i * 0.37) % 1, v: 1.1 + (i % 4) * 0.15, len: Math.hypot(s[2] - s[0], s[3] - s[1]), dir: 1 }); });
  CARS.forEach((c, i) => { const el = mk('lf--car', c.svg, c.w, c.h); items.push({ el, kind: 'c', c, t: i * 0.3, len: Math.abs(c.b[0] - c.a[0]) }); });

  function place(it) {
    let x, y, flip;
    if (it.kind === 'w') { const s = it.s, f = it.dir > 0 ? it.t : 1 - it.t; x = s[0] + (s[2] - s[0]) * f; y = s[1] + (s[3] - s[1]) * f; flip = (s[2] - s[0] + s[3] - s[1]) * it.dir < 0; }
    else { const c = it.c, p = c.a[0] + (c.b[0] - c.a[0]) * it.t; x = c.axis === 'x' ? p : c.a[1]; y = c.axis === 'x' ? c.a[1] : p; flip = c.b[0] < c.a[0]; }   // sprites face screen-right; +x and +y both go right
    const [px, py] = K.project(x, y);
    it.on = px > 0 && py > 0 && px < W && py < H;
    it.el.style.visibility = it.on ? '' : 'hidden';
    if (it.on) it.el.style.transform = `translate(${px}px,${py}px) scaleX(${flip ? -1 : 1})`;
  }
  items.forEach(place);
  if (RM.matches) { world.classList.add('lf-still'); return; }

  let last = performance.now();
  function tick(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (!document.hidden) {
      const r = world.getBoundingClientRect();   // whole map off screen: skip (cheap guard)
      if (r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight) {
        items.forEach(it => {
          const v = it.kind === 'w' ? it.v : it.c.v;
          it.t += v * dt / it.len * (it.kind === 'w' ? it.dir : 1);
          if (it.kind === 'w') { if (it.t > 1) { it.t = 1; it.dir = -1; } else if (it.t < 0) { it.t = 0; it.dir = 1; } } else if (it.t > 1) it.t = 0;
          place(it);
        });
      }
    }
    requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
})();
