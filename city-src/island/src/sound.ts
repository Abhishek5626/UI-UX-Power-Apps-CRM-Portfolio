// Motion sounds on the reference's bus layout (MOTION_TEARDOWN.md): master 0.8, ui 0.45, sfx 0.6, amb 0.55; mute fades 0.08 s;
// suspended while the tab is hidden; every play gets +-4..7% pitch jitter. Synthesised here (no files yet): stone/wood steps,
// jump-land, scooter roll loop. Named one-shots (tap, stamp, bark, flap, crow...) still come from web/audio.js (A.play).
let ctx: AudioContext | null = null, master: GainNode, bus: Record<string, GainNode> = {}, noise: AudioBuffer, on = false;
let roll: { g: GainNode; o: OscillatorNode; o2: OscillatorNode; f: BiquadFilterNode } | null = null;
const jit = () => 1 + (Math.random() * 2 - 1) * (0.04 + Math.random() * 0.03);

function ensure() {
  if (!ctx) {
    const AC = (window as any).AudioContext || (window as any).webkitAudioContext; if (!AC) return null;
    ctx = new AC() as AudioContext; master = ctx.createGain(); master.gain.value = on ? 0.8 : 0; master.connect(ctx.destination);
    for (const [k, v] of [['ui', 0.45], ['sfx', 0.6], ['amb', 0.55]] as const) { bus[k] = ctx.createGain(); bus[k].gain.value = v; bus[k].connect(master); }
    noise = ctx.createBuffer(1, ctx.sampleRate / 2, ctx.sampleRate); const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    document.addEventListener('visibilitychange', () => { if (!ctx) return; document.hidden ? ctx.suspend() : on && ctx.resume(); });
  }
  if (ctx.state === 'suspended' && !document.hidden && on) ctx.resume();
  return ctx;
}
export const SND = {
  unlock: ensure,
  setOn(v: boolean) { on = v; if (v) ensure(); if (ctx) master.gain.setTargetAtTime(v ? 0.8 : 0, ctx.currentTime, 0.08 / 3); if (!v) SND.roll(0); },
  // one footstep: short band-passed noise; stone = bright click, wood = lower hollow knock. vol 0.7 + 0.5 * speed / 4
  step(surface: 'stone' | 'wood', speed: number, foot: number) {
    if (!on || !ensure() || ctx!.state !== 'running') return;
    const t = ctx!.currentTime, s = ctx!.createBufferSource(), f = ctx!.createBiquadFilter(), g = ctx!.createGain();
    s.buffer = noise; s.playbackRate.value = jit();
    f.type = 'bandpass'; f.frequency.value = (surface === 'wood' ? 520 : 1900) * jit() * (foot ? 1.06 : 0.95); f.Q.value = surface === 'wood' ? 4 : 1.2;
    const v = (0.7 + 0.5 * Math.min(1, speed / 4)) * (surface === 'wood' ? 0.55 : 0.32);
    g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + (surface === 'wood' ? 0.11 : 0.07));
    s.connect(f); f.connect(g); g.connect(bus.sfx); s.start(t, Math.random() * 0.4, 0.15);
    if (surface === 'wood') { const o = ctx!.createOscillator(), og = ctx!.createGain(); o.frequency.value = 140 * jit(); og.gain.setValueAtTime(0.18, t); og.gain.exponentialRampToValueAtTime(0.0001, t + 0.09); o.connect(og); og.connect(bus.sfx); o.start(t); o.stop(t + 0.1); }
  },
  land(impact: number) {
    if (!on || !ensure() || ctx!.state !== 'running') return;
    const t = ctx!.currentTime, s = ctx!.createBufferSource(), f = ctx!.createBiquadFilter(), g = ctx!.createGain();
    s.buffer = noise; f.type = 'lowpass'; f.frequency.value = 900 * jit(); g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(0.25 + 0.35 * Math.min(1, impact / 8), t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.16);
    s.connect(f); f.connect(g); g.connect(bus.sfx); s.start(t, 0, 0.2);
  },
  // scooter roll loop: gain 0.5 * speed / 6, rate 0.8 + 0.4 * speed / 6; gain eases 0.35 s, rate 0.1 s (reference board-roll numbers)
  roll(speed: number) {
    if (!ctx || !on) { if (roll && ctx) { roll.g.gain.setTargetAtTime(0, ctx.currentTime, 0.1); } return; }
    const t = ctx.currentTime;
    if (!roll && speed > 0.05) {
      const g = ctx.createGain(), o = ctx.createOscillator(), o2 = ctx.createOscillator(), f = ctx.createBiquadFilter();
      o.type = 'sawtooth'; o2.type = 'square'; f.type = 'lowpass'; f.frequency.value = 600; g.gain.value = 0;
      o.connect(f); o2.connect(f); f.connect(g); g.connect(bus.amb); o.start(); o2.start(); roll = { g, o, o2, f };
    }
    if (!roll) return;
    const k = Math.min(1, speed / 6), rate = 0.8 + 0.4 * k;
    roll.g.gain.setTargetAtTime(0.5 * k * 0.22, t, 0.35 / 3);
    roll.o.frequency.setTargetAtTime(48 * rate, t, 0.1 / 3); roll.o2.frequency.setTargetAtTime(24.3 * rate, t, 0.1 / 3); roll.f.frequency.setTargetAtTime(380 + 500 * k, t, 0.1 / 3);
  },
};
