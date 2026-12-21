/**
 * iPhones in Low Power Mode refuse to start videos on their own, so loops stay frozen.
 * A tap counts as permission: tapping a video plays it, and each tap also unlocks every
 * other video once (play, then pause again if it is off screen), so the in-view players can start them later.
 * With Reduce Motion on, only the tapped video plays.
 */
export function startVideoUnlock() {
  const unlocked = new WeakSet<HTMLVideoElement>()
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)')
  const onTap = (event: Event) => {
    const tapped = event.target instanceof Element ? event.target.closest('video') : null
    if (tapped?.paused) tapped.play().catch(() => {})
    if (reduce.matches) return
    document.querySelectorAll('video').forEach((video) => {
      if (unlocked.has(video) || video === tapped) return
      unlocked.add(video)
      if (!video.paused) return
      const r = video.getBoundingClientRect()
      const onScreen = r.bottom > 0 && r.top < window.innerHeight && r.width > 0
      video.play().then(() => { if (!onScreen) video.pause() }, () => unlocked.delete(video))
    })
  }
  // Touch only: on a mouse every click played and paused each film, a 100–200 ms stall per click (22 Dec).
  document.addEventListener('touchend', onTap, { capture: true, passive: true })
}
