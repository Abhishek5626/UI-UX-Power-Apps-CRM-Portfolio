/**
 * While he moves, the card films hold still (user's pick, 21 Dec). Measured on the 144 Hz screen: with films on the page
 * every frame he draws made Chrome redraw them too (a spin 72 fps; without films 115). Pausing didn't help, only taking
 * the <video> out did, so each one is swapped for a canvas showing its current frame, then put back and resumed.
 */
const COPY = ['position', 'inset', 'width', 'height', 'objectFit', 'objectPosition', 'borderRadius', 'transform', 'opacity', 'zIndex'] as const

export function freezeFilms(): () => void {
  const frozen = new Map<HTMLVideoElement, { still: HTMLCanvasElement | null; playing: boolean }>()
  const freeze = (video: HTMLVideoElement) => {
    if (frozen.has(video)) return void video.pause()
    const playing = !video.paused
    let still: HTMLCanvasElement | null = null
    if (video.videoWidth) {
      still = document.createElement('canvas')
      still.width = video.videoWidth
      still.height = video.videoHeight
      still.getContext('2d')?.drawImage(video, 0, 0)
      const cs = getComputedStyle(video)
      for (const k of COPY) still.style[k] = cs[k]
      still.style.display = cs.display === 'inline' ? 'block' : cs.display
      still.setAttribute('aria-hidden', 'true')
      video.before(still)
    }
    video.pause()
    video.style.display = 'none'
    frozen.set(video, { still, playing })
  }
  for (const video of document.querySelectorAll('video')) if (video.style.display !== 'none') freeze(video)
  // Cards keep swapping while he talks: a film that starts meanwhile holds still too, and plays on when he settles.
  const onPlay = (e: Event) => e.target instanceof HTMLVideoElement && freeze(e.target)
  document.addEventListener('play', onPlay, true)
  return () => {
    document.removeEventListener('play', onPlay, true)
    for (const [video, { still, playing }] of frozen) {
      video.style.display = ''
      still?.remove()
      if (playing && video.isConnected) void video.play().catch(() => {})
    }
  }
}

/**
 * While the page is frosted behind him (chat, the ticket, a tantrum), the page's own animations hold still: every
 * moving pixel under a backdrop blur makes the GPU blur the whole screen again (audit, 22 Dec: 52-71 fps with the
 * ticket open, the strategy cards, brackets and graph still animating behind the frost).
 */
export function freezePage(): () => void {
  const mine = (a: Animation) => {
    const el = (a.effect as KeyframeEffect | null)?.target
    // All of Glint's own layers keep moving: holding the chat's fade-in at its first frame left
    // its words and buttons stuck behind an 8px blur (user, 22 Dec).
    return !el || !!el.closest('.mascot, .mascot-chat, .mascot-chat-close, .mascot-toast, .mascot-veil, .mascot-pixels, .gift, .entry-gate, .entry-stage, .metal-button')
  }
  const held = new Set<Animation>()
  const hold = () => {
    for (const a of document.getAnimations()) {
      if (a.playState !== 'running' || mine(a)) continue
      a.pause()
      held.add(a)
    }
  }
  hold()
  const again = window.setInterval(hold, 1500) // the page starts new ones (text cycles) meanwhile; a scan of every animation costs a frame, so not often
  return () => {
    window.clearInterval(again)
    for (const a of held) if (a.playState === 'paused') a.play()
  }
}
