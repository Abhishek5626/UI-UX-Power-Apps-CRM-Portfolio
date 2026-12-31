/**
 * Lip sync (user, 23 Dec: "much more accurate and much smoother"): a mouth track worked out once per clip from its
 * samples, every 10 ms. open = loudness against the clip's own loud vowels; wide = how hissy the sound is (s, sh, ee
 * spread the lips; o and a open them tall). Smoothed fast up, slower down, the way lips move; read on the audio clock.
 */
export type Track = { hop: number; open: Float32Array; wide: Float32Array }

const clamp = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x)

export function track(data: Float32Array, rate: number): Track {
  const hop = Math.round(rate / 100)
  const win = hop * 3 // 30 ms window, 10 ms apart
  const n = Math.ceil(data.length / hop)
  const rms = new Float32Array(n)
  const zcr = new Float32Array(n)
  for (let i = 0; i < n; i++) {
    const a = Math.max(0, i * hop - hop), b = Math.min(data.length, a + win)
    let sum = 0, cross = 0
    for (let j = a; j < b; j++) {
      sum += data[j] * data[j]
      if (j > a && data[j] >= 0 !== data[j - 1] >= 0) cross++
    }
    rms[i] = Math.sqrt(sum / Math.max(1, b - a))
    zcr[i] = cross / Math.max(1, b - a)
  }
  // The clip's loud vowels set "fully open", so quiet and loud renders both use the whole range.
  const loud = [...rms].filter((x) => x > 0.01).sort((x, y) => x - y)
  const ref = loud.length ? loud[Math.floor(loud.length * 0.9)] : 1
  const open = new Float32Array(n)
  const wide = new Float32Array(n)
  const up = 1 - Math.exp(-10 / 22), down = 1 - Math.exp(-10 / 70), side = 1 - Math.exp(-10 / 45)
  let o = 0, w = 0
  for (let i = 0; i < n; i++) {
    const level = rms[i] / ref
    const want = clamp((level - 0.1) / 0.85) ** 0.75 // below a tenth of a vowel is breath: lips shut
    o += (want - o) * (want > o ? up : down)
    // Hiss (many zero crossings) widens the lips, but only while there is sound to make.
    const hz = (zcr[i] * rate) / 2 // the sound's main frequency, roughly: vowels ~0.5-1.5 kHz, s and sh 4 kHz and up
    const hiss = clamp((hz - 1500) / 3000) * clamp(level * 2.5)
    w += (hiss - w) * side
    open[i] = o
    wide[i] = w
  }
  return { hop: 0.01, open, wide }
}

/** The mouth at t seconds into the clip, between the two nearest frames. */
export function at(tr: Track, t: number) {
  const f = Math.max(0, t / tr.hop)
  const i = Math.min(tr.open.length - 1, Math.floor(f)), j = Math.min(tr.open.length - 1, i + 1), k = f - i
  return { open: tr.open[i] + (tr.open[j] - tr.open[i]) * k, wide: tr.wide[i] + (tr.wide[j] - tr.wide[i]) * k }
}
