// HUD additions for the rt city. main.js keeps option A's HUD logic (pins, panel, passport, welcome, walk, ride); this file adds
// cards for the new places, the extra card details, the phone tap pill and option A's ambient sounds. Scene access: window.__rt only.
const A = window.CityAudio;
const rtReady = new Promise(r => { const t = () => (window.__rt && window.__rt.content() ? r(window.__rt) : setTimeout(t, 100)); t(); });

// ---------------------------------------------------------------- cards for the places being built (ids from web/config.js)
const EXTRA = {
  'how-i-work': { sections: ['process'], classicFrom: 'process' },
  'home': { sections: ['about', 'loves'], classicFrom: 'about' },
  'arcade': { sections: ['loves'], classic: null },
  'mimis-poha': { sections: ['poha'], classic: null },
};
const POHA = { classic: null, title: "Mimi's Poha", body: 'My own food venture, with its own site.',
  items: [{ name: 'mimis-poha.vercel.app', desc: "See Mimi's Poha", link: 'https://mimis-poha.vercel.app' }] };

rtReady.then(rt => {
  const c = rt.content();
  c.sections.poha = c.sections.poha || POHA;
  for (const [id, e] of Object.entries(EXTRA)) {
    if (c.places[id]) continue;
    c.places[id] = { sections: e.sections, classic: e.classicFrom ? c.sections[e.classicFrom].classic : e.classic };
  }

  // card details main.js's cardHtml leaves out: process outcomes, contact ways
  const content = document.getElementById('panelContent');
  const esc = t => String(t).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
  const enrich = () => {
    if (content.dataset.enriched === content.innerHTML.length + '') return;
    content.querySelectorAll('.pc-sec').forEach(sec => {
      const title = sec.querySelector('h3') && sec.querySelector('h3').textContent;
      const s = Object.values(c.sections).find(x => x.title === title); if (!s) return;
      if (s.ways && !sec.querySelector('.pc-ways')) {
        const ul = document.createElement('ul'); ul.className = 'pc-ways';
        ul.innerHTML = s.ways.map(w => `<li>${esc(w)}</li>`).join('');
        const cta = sec.querySelector('.btn-primary'); sec.insertBefore(ul, cta ? cta.parentElement : null);
      }
      if (s.items && s.items[0] && s.items[0].out) sec.querySelectorAll('.pc-item').forEach((li, i) => {
        if (s.items[i] && s.items[i].out && !li.querySelector('.pc-out')) li.insertAdjacentHTML('beforeend', `<span class="pc-out">You get ${esc(s.items[i].out)}</span>`);
      });
    });
    content.dataset.enriched = content.innerHTML.length + '';
  };
  new MutationObserver(enrich).observe(content, { childList: true });
  enrich();
});

// ---------------------------------------------------------------- proximity pill: a tap icon on phones (the E key cap shows on desktop)
const TAP = '<svg class="prox-pill__tap" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 11V5.5a1.5 1.5 0 013 0V10m0-.5a1.5 1.5 0 013 0v1m0 0a1.5 1.5 0 013 0V15a6 6 0 01-6 6h-.6a5 5 0 01-4-2l-2.9-3.8a1.5 1.5 0 012.3-1.9L9 15"/></svg>';
(function tapIcon() {
  const pill = document.querySelector('.prox-pill');
  if (!pill) return setTimeout(tapIcon, 200);
  if (!pill.querySelector('.prox-pill__tap')) pill.insertAdjacentHTML('afterbegin', TAP);
})();

// ---------------------------------------------------------------- ambient sounds (option A): far-off rickshaw, temple bell, koel, crow, myna, a street dog
// Only while sound is on (off by default) and the tab is visible; each sound has its own minimum gap.
(function ambient() {
  setTimeout(() => {
    if (A && A.on && !document.hidden) {
      const r = Math.random(), pan = Math.random() * 1.6 - 0.8;
      if (r < 0.3) A.play('rickshaw', { vol: 0.35, pan, gap: 10 });
      else if (r < 0.45) A.play('bell', { vol: 0.3, pan, gap: 10 });
      else if (r < 0.7) A.play('koel', { vol: 0.35, pan, gap: 6 });
      else if (r < 0.82) A.play('crow', { vol: 0.3, pan, gap: 6 });
      else if (r < 0.92) A.play('myna', { vol: 0.3, pan, gap: 6 });
      else A.play('bark', { vol: 0.25, pan, gap: 20 });
    }
    ambient();
  }, 14000 + Math.random() * 22000);
})();
