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
