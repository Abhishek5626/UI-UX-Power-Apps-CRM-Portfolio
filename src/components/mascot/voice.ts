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
  src.start()
  playing = src
  return clip.w
}
