// Sound on the reference's rules (MOTION_TEARDOWN.md): buses ui 0.6 (was 0.45) / sfx 0.6 / amb 0.55, master 0.8, mute fades 0.08 s,
// suspended while the tab is hidden, files loaded in batches of 4, every play gets +-4..7% pitch jitter, loops ease gain 0.35 s / rate 0.1 s.
// Music bus 0.2 (fades in 2 s on Sound on); one ambience bed per island crossfades 1.5 s over a constant high-altitude wind bed (0.18).
// Balance pass 30 Dec (EBU R128 of each file + the gains below, master left out): music -32.4 LUFS; beds -42.5, wind -44.1;
// steps stone -30.3 walk / -27.8 run, wood -26.6 / -24.1; tap -29.1, pin -29.3, open/close -28.8, board pop -28.7; scooter -30.2 at full speed.
// Before: music -30.4, steps stone -38.5 / -33.8, tap -39.8, pin -32.5, open -24.9, board pop -30.8 (steps and taps sat under the music).
// Files: island/assets/sounds (CC0, see CREDITS.md). A sound whose file has not decoded yet is simply skipped.
let ctx: AudioContext | null = null, master: GainNode, bus: Record<string, GainNode> = {}, on = false, loading = false;
const BUF: Record<string, AudioBuffer[]> = {}, last: Record<string, number> = {}, PLAYS: Record<string, number> = {};
const R = '/city-src/island/assets/sounds/', KI = R + 'kenney-impact/', KF = R + 'kenney-interface/', FS = R + 'freesound/', MU = R + 'music/';
const FILES: Record<string, string[]> = {
  stone: [0, 1, 2, 3].map(i => `${KI}footstep_concrete_00${i}.mp3`), wood: [0, 1].map(i => `${KI}footstep_wood_00${i}.mp3`),
  land: [KI + 'impactSoft_heavy_000.mp3'], stamp: [KI + 'impactPunch_medium_000.mp3'], bell: [KI + 'impactBell_heavy_000.mp3'],
  tap: [KF + 'click_002.mp3'], open: [KF + 'open_001.mp3'], close: [KF + 'close_001.mp3'],
  bark: [FS + 'dog_woof.mp3'], flap: [FS + 'wings.mp3'], birds: [FS + 'birds.mp3'], roll: [FS + 'scooter_idle_loop.mp3'],
  music: [MU + 'calm_loop.mp3'], meadow: [FS + 'amb_meadow.mp3'], town: [FS + 'amb_town.mp3'], seaside: [FS + 'amb_seaside.mp3'], wind: [FS + 'amb_wind.mp3'],
  pop: [FS + 'board_pop.mp3'], pin: [FS + 'pin_pop.mp3'], horn: [FS + 'horn.mp3'], chime: [FS + 'wind_bell.mp3'], land2: [FS + 'land_grass.mp3', FS + 'land_soft.mp3'],
};
// named one-shots the page plays -> [file key, bus, level]; koel = the bird call when sound turns on
const ONE: Record<string, [string, string, number]> = {
  tap: ['tap', 'ui', 1.8], open: ['open', 'ui', 0.45], close: ['close', 'ui', 0.45], stamp: ['stamp', 'ui', 0.6], bell: ['bell', 'ui', 0.26],
  bark: ['bark', 'sfx', 0.6], flap: ['flap', 'sfx', 0.6], koel: ['birds', 'amb', 0.6], birds: ['birds', 'amb', 0.6],
  pop: ['pop', 'sfx', 0.9], pin: ['pin', 'ui', 0.65], horn: ['horn', 'sfx', 0.45], chime: ['chime', 'amb', 0.5],
};
const jit = () => 1 + (Math.random() * 2 - 1) * (0.04 + Math.random() * 0.03);
type Loop = { g: GainNode; s: AudioBufferSourceNode };
let roll: Loop | null = null, wind: Loop | null = null, music: Loop | null = null;
// island id -> ambience bed (unknown ids get the meadow)
const BED: Record<string, string> = { studio: 'meadow', work: 'meadow', travel: 'meadow', brands: 'town' };
const beds: Record<string, Loop> = {}; let bedOn = '', isl = '';

// d31: fetch the music + beds while the page loads, so the first tap only has to decode them
const PRE: Record<string, Promise<ArrayBuffer>> = {};
for (const k of ['music', 'meadow']) for (const u of (FILES as any)[k] || []) PRE[u] = fetch(u).then(r => r.arrayBuffer());
async function load() {
  if (loading || !ctx) return; loading = true;
  // d31: music + ambience beds first, start them at once, then the one-shot sounds (music used to wait for all 27 files)
  const FIRST = ['music', 'meadow'], all = Object.entries(FILES).flatMap(([k, us]) => us.map((u, i) => [k, u, i] as const));
  const get = async ([k, u, n]: readonly [string, string, number]) => { try { const b = await ctx!.decodeAudioData(await (PRE[u] || fetch(u).then(r => r.arrayBuffer()))); (BUF[k] ||= [])[n] = b; } catch (e) { console.warn('sound', u, e); } };
  await Promise.all(all.filter(j => FIRST.includes(j[0])).map(get));
  if (on) startLoops();
  const rest = all.filter(j => !FIRST.includes(j[0]));
  for (let i = 0; i < rest.length; i += 2) { await Promise.all(rest.slice(i, i + 2).map(get)); await new Promise(r => setTimeout(r, 120)); }   // small chunks with gaps: no long task on phones
}
function ensure() {
  if (!ctx) {
    const AC = (window as any).AudioContext || (window as any).webkitAudioContext; if (!AC) return null;
    ctx = new AC() as AudioContext; master = ctx.createGain(); master.gain.value = on ? 0.8 : 0; master.connect(ctx.destination);
    for (const [k, v] of [['ui', 0.6], ['sfx', 0.6], ['amb', 0.55], ['music', 0.2]] as const) { bus[k] = ctx.createGain(); bus[k].gain.value = v; bus[k].connect(master); }
    document.addEventListener('visibilitychange', () => { if (!ctx) return; document.hidden ? ctx.suspend() : on && ctx.resume(); });
    load();
  }
  if (ctx.state === 'suspended' && !document.hidden && on) ctx.resume();
  return ctx;
}
const ready = () => on && !!ensure() && ctx!.state === 'running';
function shot(k: string, b: string, vol: number, pick?: number) {
  const l = BUF[k]; if (!l || !l.length) return;
  const buf = l[pick ?? Math.floor(Math.random() * l.length)] || l[0]; if (!buf) return;
  const s = ctx!.createBufferSource(), g = ctx!.createGain(); s.buffer = buf; s.playbackRate.value = jit(); g.gain.value = vol;
  PLAYS[k] = (PLAYS[k] || 0) + 1;
  s.connect(g); g.connect(bus[b]); s.start();
}
function loop(k: string, b: string): Loop | null {
  const buf = BUF[k]?.[0]; if (!buf) return null;
  const s = ctx!.createBufferSource(), g = ctx!.createGain(); s.buffer = buf; s.loop = true; g.gain.value = 0; s.connect(g); g.connect(bus[b]);
  s.start(0, k === 'music' ? 0 : Math.random() * buf.duration);   // music starts at bar 1, beds anywhere
  return { g, s };
}
function startLoops(fade = true) {
  if (!ctx) return; const t = ctx.currentTime;
  // sky islands (30 Dec): no sea, so no water loop under the beds
  const fresh = !music; if (!music) music = loop('music', 'music');
  if (music && (fresh || fade)) { music.g.gain.cancelScheduledValues(t); music.g.gain.setValueAtTime(0, t); music.g.gain.setTargetAtTime(1, t, 2 / 3); }   // 2 s fade in
  SND.amb(isl, true);
}

export const SND = {
  unlock: ensure,
  setOn(v: boolean) {
    const was = on; on = v; if (v) { ensure(); startLoops(!was); }
    if (ctx) master.gain.setTargetAtTime(v ? 0.8 : 0, ctx.currentTime, 0.08 / 3);
    if (!v) SND.roll(0);
  },
  // ambience bed for the hero's island (called every frame; only acts when the bed changes): 1.5 s crossfade, bed level 0.5
  amb(id: string, force = false) {
    isl = id; const k = BED[id] || 'meadow'; if (!ctx || !on) return;
    if (!wind && (wind = loop('wind', 'amb'))) wind.g.gain.setTargetAtTime(0.18, ctx.currentTime, 1.5 / 3);   // sky wind under every bed
    if (k === bedOn && !force) return;
    const t = ctx.currentTime; if (k !== bedOn && bedOn && on) shot('chime', 'amb', 0.25);   // wind-bell on reaching a new island
    bedOn = k; if (!beds[k]) { const l = loop(k, 'amb'); if (!l) { bedOn = ''; return; } beds[k] = l; }
    for (const [n, l] of Object.entries(beds)) l.g.gain.setTargetAtTime(n === k ? 0.5 : 0, t, 1.5 / 3);
  },
  has: (name: string) => !!ONE[name],
  // test hook (window.__rt.snd.probe()): bus gains, decoded buffer lengths, one-shot play counts
  probe: () => ({ state: ctx?.state, master: master?.gain.value, bus: Object.fromEntries(Object.entries(bus).map(([k, g]) => [k, g.gain.value])), music: music?.g.gain.value, bed: bedOn, len: Object.fromEntries(Object.entries(BUF).map(([k, l]) => [k, l.map(b => b && +b.duration.toFixed(3))])), plays: { ...PLAYS } }),
  decoded: () => Object.values(BUF).flat().filter(Boolean).length + '/' + Object.values(FILES).flat().length + ' ' + (ctx ? ctx.state : 'no ctx'),
  // play(name, {vol, gap}): vol is relative to the old synth's 0.5 default; gap = minimum seconds between two of the same sound
  play(name: string, o: { vol?: number; gap?: number } = {}) {
    const m = ONE[name]; if (!m || !ready()) return;
    const t = ctx!.currentTime; if (o.gap && t - (last[name] ?? -1e9) < o.gap) return; last[name] = t;
    shot(m[0], m[1], m[2] * (o.vol ?? 0.5) / 0.5);
  },
  // one footstep, alternating feet: 4 stone / 2 wood files; volume (0.9 + 0.3 * speed / 4) * 1.2 (balance pass 30 Dec)
  step(surface: 'stone' | 'wood', speed: number, foot: number) {
    if (!ready()) return;
    const n = surface === 'wood' ? 2 : 4, i = (foot + 2 * Math.floor(Math.random() * (n / 2))) % n;
    shot(surface, 'sfx', (0.9 + 0.3 * Math.min(1, speed / 4)) * 1.2, i);
  },
  // landing: small hops get the soft grass thud, big drops the heavier Kenney impact
  land(impact: number) { if (ready()) shot(impact < 5 ? 'land2' : 'land', 'sfx', 0.35 + 0.45 * Math.min(1, impact / 8)); },
  // scooter roll loop: gain 0.5 * speed / 6, rate 0.8 + 0.4 * speed / 6; gain eases 0.35 s, rate 0.1 s (reference board-roll numbers)
  roll(speed: number) {
    if (!ctx) return;
    const t = ctx.currentTime;
    if (!on || speed <= 0.05) { if (roll) roll.g.gain.setTargetAtTime(0, t, 0.35 / 3); return; }
    if (!roll) roll = loop('roll', 'sfx'); if (!roll) return;
    const k = Math.min(1, speed / 6);
    roll.g.gain.setTargetAtTime(0.5 * k, t, 0.35 / 3); roll.s.playbackRate.setTargetAtTime(0.8 + 0.4 * k, t, 0.1 / 3);
  },
};
