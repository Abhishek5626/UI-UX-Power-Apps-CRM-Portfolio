/**
 * Glint's voice (user pick T, 22 Dec): pre-rendered clips (Chatterbox, scratch render_lines.py) in
 * public/voice, keyed by the line's exact text in voice.json with each word's start. Silent until the visitor's first
 * tap (browsers block sound before it) and whenever Sound is Off on the intro (saved).
 * shortcut: a line with no clip (edited text, a project title in front) stays silent; re-render to voice it.
 */
import { at, track, type Track } from './lipsync.ts'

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
  src.connect(ctx.destination)
  src.onended = () => void (playing === src && (playing = null))
  src.start()
  playing = src
  let tr = tracks.get(buf)
  if (!tr) tracks.set(buf, (tr = track(buf.getChannelData(0), buf.sampleRate)))
  mouth = { tr, t0: ctx.currentTime, end: buf.duration }
  return clip.w
}

/** The mouth for the line that is playing ({ open, wide }, 0..1), or null when he is silent. Read every frame. */
const tracks = new WeakMap<AudioBuffer, Track>()
let mouth: { tr: Track; t0: number; end: number } | null = null
const LEAD = 0.03 // lips move a touch before the sound reaches the ear, as in film dubbing
export function voiceMouth() {
  if (!playing || !ctx || !mouth) return null
  // Where the listener is in the clip right now: the output clock, carried forward to this frame (smooth, not 10 ms steps).
  const ts = ctx.getOutputTimestamp?.()
  const heard =
    ts && ts.contextTime !== undefined && ts.performanceTime
      ? ts.contextTime + (performance.now() - ts.performanceTime) / 1000
      : ctx.currentTime - (ctx.outputLatency || ctx.baseLatency || 0)
  const t = heard - mouth.t0 + LEAD
  return t > mouth.end ? null : at(mouth.tr, t)
}
