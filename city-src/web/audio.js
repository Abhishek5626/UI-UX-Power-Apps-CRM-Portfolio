// Every sound is synthesised here with Web Audio: no audio files. Indian street sounds, each with pitch + volume jitter.
(function () {
  let ctx = null, master = null, noise = null, on = false;
  const last = {};
  const j = (x, a = 0.08) => x * (1 + (Math.random() * 2 - 1) * a);

  function ensure() {
    if (!ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return null;
      ctx = new AC();
      master = ctx.createGain();
      master.gain.value = on ? 0.9 : 0;
      master.connect(ctx.destination);
      const b = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      noise = b;
    }
    if (ctx.state === 'suspended' && !document.hidden) ctx.resume();
    return ctx;
  }
  document.addEventListener('visibilitychange', () => { if (ctx) document.hidden ? ctx.suspend() : ctx.resume(); });

  // gain envelope: 0 -> peak in a, then exponential fall to silence at t + dur
  function env(t, peak, a, dur, dest) {
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.linearRampToValueAtTime(peak, t + a);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    g.connect(dest);
    return g;
  }
  function osc(type, f, t, dur, dest) {
    const o = ctx.createOscillator();
    o.type = type; o.frequency.setValueAtTime(f, t);
    o.connect(dest); o.start(t); o.stop(t + dur + 0.05);
    return o;
  }
  function noiseSrc(t, dur, dest) {
    const s = ctx.createBufferSource();
    s.buffer = noise; s.loop = true; s.connect(dest); s.start(t, Math.random() * 0.5); s.stop(t + dur + 0.05);
    return s;
  }
  function filter(type, f, q, dest) {
    const b = ctx.createBiquadFilter();
    b.type = type; b.frequency.value = f; b.Q.value = q; b.connect(dest);
    return b;
  }
  function bus(vol, pan) {   // per-sound output: volume + stereo position
    const g = ctx.createGain(); g.gain.value = vol;
    if (ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan || 0)); g.connect(p); p.connect(master); }
    else g.connect(master);
    return g;
  }

  const SFX = {
    // Asian koel: the rising "ku-oo", repeated, each call a step higher
    koel(t, out) {
      const base = j(560, 0.06), n = 3 + (Math.random() < 0.5 ? 1 : 0);
      for (let i = 0; i < n; i++) {
        const t0 = t + i * j(0.72, 0.05), f = base * (1 + 0.1 * i);
        const g = ctx.createGain(); g.connect(out);
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.linearRampToValueAtTime(0.22, t0 + 0.03);   // "ku"
        g.gain.linearRampToValueAtTime(0.05, t0 + 0.11);
        g.gain.linearRampToValueAtTime(0.3, t0 + 0.18);    // "oo", rising
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.55);
        const o = osc('sine', f * 0.82, t0, 0.6, g);
        o.frequency.linearRampToValueAtTime(f * 0.95, t0 + 0.09);
        o.frequency.exponentialRampToValueAtTime(f * 1.42, t0 + 0.5);
        const lfo = osc('sine', 6.5, t0, 0.6, ctx.createGain()); const d = ctx.createGain(); d.gain.value = f * 0.012;
        lfo.disconnect(); lfo.connect(d); d.connect(o.frequency);
      }
      return n * 0.72;
    },
    // house crow: 2-3 rough "kaa"s
    crow(t, out) {
      const n = 2 + (Math.random() < 0.5 ? 1 : 0);
      for (let i = 0; i < n; i++) {
        const t0 = t + i * j(0.38, 0.1), f = j(410, 0.08), dur = j(0.28, 0.1);
        const e = env(t0, 0.5, 0.02, dur, out);
        const bp = filter('bandpass', j(1350), 2.2, e);
        const am = ctx.createGain(); am.gain.value = 0.6; am.connect(bp);
        const o = osc('sawtooth', f, t0, dur, am); o.frequency.exponentialRampToValueAtTime(f * 0.78, t0 + dur);
        const rough = osc('square', j(62), t0, dur, ctx.createGain()); const rd = ctx.createGain(); rd.gain.value = 0.35;
        rough.disconnect(); rough.connect(rd); rd.connect(am.gain);
        noiseSrc(t0, dur, filter('bandpass', 1900, 3, env(t0, 0.12, 0.01, dur, out)));
      }
      return n * 0.38;
    },
    // common myna: fast mixed whistles, clicks and a gurgle
    myna(t, out) {
      let t0 = t; const n = 8 + Math.floor(Math.random() * 5);
      for (let i = 0; i < n; i++) {
        const dur = 0.04 + Math.random() * 0.07, f = 1300 + Math.random() * 2600;
        const e = env(t0, i % 5 === 3 ? 0.12 : 0.2, 0.006, dur, out);
        const o = osc(Math.random() < 0.3 ? 'triangle' : 'sine', f, t0, dur, e);
        o.frequency.exponentialRampToValueAtTime(f * (0.7 + Math.random() * 0.7), t0 + dur);
        if (i % 4 === 2) osc('square', j(640), t0, dur, filter('lowpass', 1200, 1, env(t0, 0.06, 0.005, dur, out)));
        t0 += dur + 0.025 + Math.random() * 0.06;
      }
      return t0 - t;
    },
    // Indian street dog: two short "bhow"s
    bark(t, out) {
      for (let i = 0; i < 2; i++) {
        const t0 = t + i * j(0.26, 0.1), f = j(380, 0.1), dur = j(0.17, 0.1);
        const e = env(t0, 0.6, 0.008, dur, out);
        const o = osc('sawtooth', f, t0, dur, filter('bandpass', j(950), 1.2, e));
        o.frequency.exponentialRampToValueAtTime(f * 0.5, t0 + dur);
        noiseSrc(t0, 0.06, filter('bandpass', 1500, 1, env(t0, 0.25, 0.004, 0.06, out)));
      }
      return 0.55;
    },
    whine(t, out) {   // happy dog being petted
      const e = env(t, 0.14, 0.05, 0.5, out), f = j(950);
      const o = osc('sine', f, t, 0.5, e);
      o.frequency.linearRampToValueAtTime(f * 1.35, t + 0.18); o.frequency.linearRampToValueAtTime(f * 1.05, t + 0.45);
      return 0.5;
    },
    // far-off auto-rickshaw: nasal two-beat "pee-peep", low-passed by distance
    rickshaw(t, out) {
      const lp = filter('lowpass', 1800, 0.7, out);
      [[0, 0.16], [0.24, 0.32]].forEach(([dt, dur]) => {
        const t0 = t + dt, f = j(470, 0.04);
        const e = env(t0, 0.35, 0.015, dur, filter('bandpass', 1150, 3, lp));
        osc('square', f, t0, dur, e); osc('square', f * 1.26, t0, dur, e);
      });
      return 0.6;
    },
    // temple bell: inharmonic partials with a long ring
    bell(t, out) {
      const f = j(430, 0.05);
      [[1, 0.5, 4.2], [2.32, 0.3, 2.6], [4.25, 0.18, 1.6], [6.63, 0.1, 1.0], [9.38, 0.06, 0.6]].forEach(([k, a, d]) =>
        osc('sine', f * k, t, d, env(t, a, 0.004, d, out)));
      noiseSrc(t, 0.02, filter('highpass', 3000, 0.7, env(t, 0.2, 0.001, 0.02, out)));
      return 4.2;
    },
    flap(t, out) {
      for (let i = 0; i < 5; i++) noiseSrc(t + i * 0.075, 0.05, filter('bandpass', j(650, 0.2), 0.9, env(t + i * 0.075, 0.35, 0.008, 0.05, out)));
      return 0.4;
    },
    stamp(t, out) {
      const o = osc('sine', 150, t, 0.16, env(t, 0.7, 0.004, 0.16, out)); o.frequency.exponentialRampToValueAtTime(60, t + 0.15);
      noiseSrc(t, 0.02, filter('highpass', 2000, 0.7, env(t, 0.25, 0.001, 0.02, out)));
      return 0.2;
    },
    tap(t, out) { osc('sine', j(880, 0.04), t, 0.04, env(t, 0.12, 0.003, 0.04, out)); return 0.05; },
  };

  // play(name, {vol, pan, gap}): gap = minimum seconds between two of the same sound
  function play(name, o = {}) {
    if (!on || !ensure() || ctx.state !== 'running') return false;
    const now = ctx.currentTime, gap = o.gap == null ? 0.15 : o.gap;
    if (last[name] && now - last[name] < gap) return false;
    last[name] = now;
    SFX[name](now + 0.01, bus(j(o.vol == null ? 1 : o.vol, 0.12), o.pan));
    return true;
  }

  // scooter hum: one long-lived voice, level follows speed (0 = idle, fades and stops)
  let hum = null;
  function humSet(k) {
    if (!on || !ctx || ctx.state !== 'running') { if (hum) { hum.stop(); hum = null; } return; }
    const t = ctx.currentTime;
    if (k > 0 && !hum) {
      const g = ctx.createGain(); g.gain.value = 0.0001; g.connect(master);
      const lp = filter('lowpass', 340, 1.5, g);
      const am = ctx.createGain(); am.gain.value = 0.7; am.connect(lp);
      const a = ctx.createOscillator(), b = ctx.createOscillator(), lfo = ctx.createOscillator(), ld = ctx.createGain();
      a.type = b.type = 'sawtooth'; lfo.type = 'square'; ld.gain.value = 0.3;
      a.connect(am); b.connect(am); lfo.connect(ld); ld.connect(am.gain);
      [a, b, lfo].forEach(o => o.start());
      hum = { g, a, b, lfo, stop() { const s = ctx.currentTime; g.gain.setTargetAtTime(0.0001, s, 0.08); [a, b, lfo].forEach(o => o.stop(s + 0.5)); } };
    }
    if (!hum) return;
    if (k <= 0) { hum.stop(); hum = null; return; }
    hum.a.frequency.setTargetAtTime(46 + k * 34, t, 0.15);
    hum.b.frequency.setTargetAtTime(46.7 + k * 34, t, 0.15);
    hum.lfo.frequency.setTargetAtTime(20 + k * 16, t, 0.15);
    hum.g.gain.setTargetAtTime(0.05 + 0.07 * k, t, 0.12);
  }

  function setOn(v) {
    on = !!v;
    if (on) ensure();
    if (master) master.gain.setTargetAtTime(on ? 0.9 : 0, ctx.currentTime, 0.05);
    if (!on && hum) { hum.stop(); hum = null; }
  }

  window.CityAudio = { play, humSet, setOn, unlock: ensure, get on() { return on; } };
})();
