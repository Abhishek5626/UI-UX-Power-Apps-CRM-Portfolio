/**
 * Glint's voice (user pick T, 22 Dec): pre-rendered clips (Chatterbox, scratch render_lines.py) in
 * public/voice, keyed by the line's exact text in voice.json with each word's start. Silent until the visitor's first
 * tap (browsers block sound before it) and whenever Sound is Off on the intro (saved).
 * shortcut: a line with no clip (edited text, a project title in front) stays silent; re-render to voice it.
 */
const BASE = `${import.meta.env.BASE_URL}voice/`
const KEY = 'glint-sound'
type Clip = { f: string; w: number[] }

let ctx: AudioContext | null = null
let manifest: Promise<Record<string, Clip>> | null = null
let clips: Record<string, Clip> | null = null
const buffers = new Map<string, AudioBuffer>()
const asked = new Set<string>() // fetched once, even when unlock runs twice (the tap and the On click)
let playing: AudioBufferSourceNode | null = null

export const soundOn = () => localStorage.getItem(KEY) !== 'off'
export function setSound(on: boolean) {
  localStorage.setItem(KEY, on ? 'on' : 'off')
  if (on) unlock()
  else stopVoice()
}

/** Call from a tap or key press: makes the audio context and fetches every clip, so lines play at once later. */
export function unlock() {
  if (!soundOn()) return
  ctx ??= new AudioContext()
  void ctx.resume()
  manifest ??= fetch(`${BASE}voice.json`).then((r) => r.json())
  void manifest.then((m) => {
    clips = m
    Object.values(m).forEach(({ f }) => {
      if (asked.has(f)) return
      asked.add(f)
      void fetch(`${BASE}${f}`)
        .then((r) => r.arrayBuffer())
        .then((b) => ctx!.decodeAudioData(b))
        .then((buf) => buffers.set(f, buf))
        .catch(() => {})
    })
  })
}

// The first tap or key anywhere (the intro's Run, a tap on him) is the gesture that lets sound play.
addEventListener('pointerdown', unlock, { once: true, capture: true })
addEventListener('keydown', unlock, { once: true, capture: true })

// The key click under the typed intro, synthesized as adamperlis.com does it (no file): a short band-passed noise
// tick over a low sine thump, both slightly random, through a 0.55 bus. Silent until the browser lets audio run.
let bus: GainNode | null = null
let noise: AudioBuffer | null = null
const blip = (c: AudioContext, peak: number, attack: number, decay: number, t: number) => {
  const g = c.createGain()
  g.gain.setValueAtTime(1e-4, t)
  g.gain.exponentialRampToValueAtTime(peak, t + attack)
  g.gain.exponentialRampToValueAtTime(1e-4, t + attack + decay)
  g.connect(bus!)
  return g
}
export function tick() {
  if (!soundOn()) return
  ctx ??= new AudioContext()
  if (ctx.state !== 'running') return void ctx.resume().catch(() => {})
  if (!bus) {
    bus = ctx.createGain()
    bus.gain.value = 0.55
    bus.connect(ctx.destination)
    noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate)
    const d = noise.getChannelData(0)
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1
  }
  const t = ctx.currentTime
  const src = ctx.createBufferSource()
  src.buffer = noise
  src.playbackRate.value = 0.8 + Math.random() * 0.4
  const band = ctx.createBiquadFilter()
  band.type = 'bandpass'
  band.frequency.value = 2600 + Math.random() * 1600
  band.Q.value = 1.4
  src.connect(band).connect(blip(ctx, 0.22 + Math.random() * 0.1, 0.002, 0.03, t))
  src.start(t, Math.random() * 0.5, 0.04)
  const thump = ctx.createOscillator()
  thump.frequency.setValueAtTime(150 + Math.random() * 40, t)
  thump.connect(blip(ctx, 0.12, 0.002, 0.025, t))
  thump.start(t)
  thump.stop(t + 0.05)
}

export function stopVoice() {
  playing?.stop()
  playing = null
}

/** Plays the line if it has a clip that is ready; returns each word's start (s), or null when he stays silent. */
export function speak(text: string): number[] | null {
  stopVoice()
  if (!ctx || !soundOn()) return null
  const clip = clips?.[text]
  const buf = clip && buffers.get(clip.f)
  if (!clip || !buf) return null
  const src = ctx.createBufferSource()
  src.buffer = buf
  if (!analyser) {
    analyser = ctx.createAnalyser()
    analyser.fftSize = 1024 // ~21 ms window: fast enough for syllables
    analyser.connect(ctx.destination)
  }
  src.connect(analyser)
  src.onended = () => void (playing === src && (playing = null))
  src.start()
  playing = src
  return clip.w
}

/** How open his mouth should be right now, 0..1, from the loudness of the line that is playing (0 when silent). */
let analyser: AnalyserNode | null = null
let wave: Float32Array<ArrayBuffer> | null = null
export function voiceLevel() {
  if (!playing || !analyser) return 0
  wave ??= new Float32Array(analyser.fftSize)
  analyser.getFloatTimeDomainData(wave)
  let sum = 0
  for (const x of wave) sum += x * x
  // Clips peak near -1 dB with voiced frames at ~0.2-0.3 RMS: below 0.03 is breath and closes the mouth.
  return Math.min(1, Math.max(0, (Math.sqrt(sum / wave.length) - 0.03) * 3.6))
}
