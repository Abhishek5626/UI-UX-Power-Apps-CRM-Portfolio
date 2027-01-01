import { useEffect, type RefObject } from 'react'

/** The bottom switches' light and stars (user pick "Option 1", 1 Jan), ported 1:1 from public/workshop/switch/index.html:
 *  a soft light rides the border on the measured perimeter path, a white pill slides to the chosen link, and stars burst out
 *  of the edge. Transform + opacity only; everything stops while the switch is hidden, off screen or the tab is in the background. */

// Same star pool as the workshop: [left %, top %, size, dot or star].
const STARS: [number, number, number, boolean][] = [[6, 8, 3, true], [14, -4, 8, false], [24, 14, 2.5, true], [33, -10, 3, true], [44, 4, 9, false], [52, -14, 2, true], [61, 10, 3, true], [70, -6, 7, false], [80, 12, 2.5, true], [90, -2, 3, true], [96, 40, 6, false], [3, 60, 2.5, true], [18, 100, 3, true], [38, 94, 6, false], [64, 102, 2.5, true], [86, 92, 3, true]]

/** Perimeter of the pill, on the centre line of the border. */
const pill = (w: number, h: number, d: number) => {
  const r = Math.min(w, h) / 2 - d, W = w - d, H = h - d
  return `M${w / 2} ${d}H${W - r}A${r} ${r} 0 0 1 ${W} ${d + r}V${H - r}A${r} ${r} 0 0 1 ${W - r} ${H}H${d + r}A${r} ${r} 0 0 1 ${d} ${H - r}V${d + r}A${r} ${r} 0 0 1 ${d + r} ${d}Z`
}

/** A point on a pill's edge by arc length (top edge favoured when asked), with its outward normal. */
const edge = (w: number, h: number, top: boolean): [number, number, number, number] => {
  const r = h / 2, straight = w - 2 * r, per = 2 * straight + 2 * Math.PI * r
  const d = top && Math.random() < .55 ? Math.random() * straight : Math.random() * per
  if (d < straight) return [r + d, 0, 0, -1]
  if (d < straight + Math.PI * r) { const t = (d - straight) / r - Math.PI / 2; return [w - r + r * Math.cos(t), r + r * Math.sin(t), Math.cos(t), Math.sin(t)] }
  if (d < 2 * straight + Math.PI * r) return [w - r - (d - straight - Math.PI * r), h, 0, 1]
  const t = (d - 2 * straight - Math.PI * r) / r + Math.PI / 2
  return [r + r * Math.cos(t), r + r * Math.sin(t), Math.cos(t), Math.sin(t)]
}

/** Adds the switch layers to `ref` (a nav of links). A click on a link that is not current slides the pill and bursts the stars,
 *  then `go(link)` runs ~350 ms later. The pill follows aria-current="page" otherwise. */
const follow = (a: HTMLAnchorElement) => { location.href = a.href }
export function useSwitchFx(ref: RefObject<HTMLElement | null>, go: (a: HTMLAnchorElement) => void = follow) {
  useEffect(() => {
    const el = ref.current
    if (!el) return
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches
    const span = (cls: string, html = '') => Object.assign(document.createElement('span'), { className: cls, innerHTML: html })
    const stars = span('stars', STARS.concat(STARS).map(([, , s, dot]) => `<i class="${dot ? 'dot' : ''}" style="--s:${(s * 1.35).toFixed(1)}px"></i>`).join(''))
    const bloom = span('bloom', '<i></i>'), sel = span('sel')
    const layers = [bloom, stars, span('track', '<i></i>'), span('body'), sel]
    layers.forEach(l => l.setAttribute('aria-hidden', 'true'))
    el.prepend(...layers)
    const pool = [...stars.querySelectorAll('i')]
    let w = el.offsetWidth, h = el.offsetHeight, pick: HTMLAnchorElement | null = null, on = false, vis = false, emit = 0, fade: Animation | undefined
    const timers = new Set<number>()
    const later = (f: () => void, ms: number) => { const t = window.setTimeout(() => { timers.delete(t); f() }, ms); timers.add(t) }

    const place = () => {
      el.querySelectorAll('a[data-pick]').forEach(a => { if (a !== pick) delete (a as HTMLElement).dataset.pick })
      if (pick) pick.dataset.pick = ''
      const b = (pick ?? el.querySelector('a[aria-current="page"]')) as HTMLElement | null
      sel.style.opacity = b ? '' : '0'
      if (!b) return
      sel.style.width = b.offsetWidth + 'px'
      sel.style.transform = `translateX(${b.offsetLeft}px)`
    }

    // The bloom shines off the long edges only: it fades round the two ends, where a halo would flare out sideways.
    const fadeFrames = () => {
      const r = h / 2, per = 2 * (w - 2 * r) + 2 * Math.PI * r, s = (w - 2 * r) / per, c = Math.PI * r / per, lo = .45
      const at = [0, s / 2, s / 2 + c / 2, s / 2 + c, 1.5 * s + c, 1.5 * s + 1.5 * c, 1.5 * s + 2 * c, 1], op = [1, 1, lo, 1, 1, lo, 1, 1]
      return at.map((offset, k) => ({ offset, opacity: op[k] }))
    }
    // The spot and bloom ride the perimeter as transform keyframes on 48 points spaced by arc length: same speed on straights
    // and curves, and the compositor runs it (offset-distance kept the main thread busy every frame).
    const spots = [el.querySelector('.track i'), bloom.firstElementChild] as HTMLElement[]
    const orbit = (d: string) => {
      const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path')
      p.setAttribute('d', d); svg.append(p); bloom.append(svg)
      const L = p.getTotalLength(), pts = Array.from({ length: 49 }, (_, k) => p.getPointAtLength(L * (reduce ? .88 : k / 48)))
      svg.remove()
      return spots.map(i => { const z = i.offsetWidth / 2; return pts.map(q => ({ transform: `translate(${q.x - z}px, ${q.y - z}px)` })) })
    }
    let anims: Animation[] = []
    const size = () => {
      const frames = orbit(pill(w, h, (parseFloat(getComputedStyle(el).getPropertyValue('--bw')) || 1.5) / 2))
      if (reduce) spots.forEach((i, k) => { i.style.transform = frames[k][0].transform })
      else if (fade) { (fade.effect as KeyframeEffect).setKeyframes(fadeFrames()); anims.slice(1).forEach((a, k) => (a.effect as KeyframeEffect).setKeyframes(frames[k])) }
      else {
        const o = { duration: (parseFloat(getComputedStyle(el).getPropertyValue('--dur')) || 7) * 1000, iterations: Infinity, easing: 'linear' }
        fade = bloom.firstElementChild!.animate(fadeFrames(), o)
        anims = [fade, ...spots.map((i, k) => i.animate(frames[k], o))]
        if (!on) anims.forEach(a => a.pause())
      }
      place()
    }

    // Stars leave a point on the edge with a kick along its outward normal, then slow, fade and shrink. Pooled, transform + opacity.
    let next = 0
    const fire = (at?: [number, number, number, number], power = 1, delay = 0) => {
      const i = pool[next++ % pool.length]
      const [x, y, nx, ny] = at || edge(w, h, true)
      const kick = (30 + Math.random() * 60) * power, side = (Math.random() - .5) * 28, rise = -6 - Math.random() * 10
      const dx = nx * kick + side, dy = ny * kick + rise, dur = 900 + Math.random() * 900, sz = parseFloat(i.style.getPropertyValue('--s')) || 4
      i.getAnimations().forEach(a => a.cancel())
      i.animate([
        { transform: `translate(${x - sz / 2}px, ${y - sz / 2}px) scale(.4)`, opacity: 0 },
        { transform: `translate(${x - sz / 2 + dx * .45}px, ${y - sz / 2 + dy * .45}px) scale(1.15)`, opacity: 1, offset: .22 },
        { transform: `translate(${x - sz / 2 + dx}px, ${y - sz / 2 + dy}px) scale(.35)`, opacity: 0 },
      ], { duration: dur, delay, easing: 'cubic-bezier(.12, .8, .3, 1)', fill: 'both' })
    }
    const burst = (b: HTMLElement) => {
      if (reduce) return
      const ox = b.offsetLeft, oy = b.offsetTop, bw = b.offsetWidth, bh = b.offsetHeight
      for (let k = 0; k < 18; k++) { const [x, y, nx, ny] = edge(bw, bh, false); fire([ox + x, oy + y, nx, ny], 1.6, 180 + k * 10) }
    }
    // Bursts, not a steady stream: 1-3 stars close together, then a pause.
    const loop = () => {
      const n = 1 + Math.floor(Math.random() * 3)
      for (let k = 0; k < n; k++) later(() => fire(), k * (40 + Math.random() * 70))
      emit = window.setTimeout(loop, 480 + Math.random() * 620)
    }

    // Shown = on screen, tab visible and not slid away (both hidden states set pointer-events: none).
    const update = () => {
      const now = vis && !document.hidden && getComputedStyle(el).pointerEvents !== 'none'
      if (now === on) return
      on = now
      if (on) el.dataset.on = ''
      else delete el.dataset.on
      if (on) { anims.forEach(a => a.play()); if (!reduce) loop() } else { anims.forEach(a => a.pause()); clearTimeout(emit) }
    }

    const ro = new ResizeObserver(([e]) => { w = e.borderBoxSize[0].inlineSize; h = e.borderBoxSize[0].blockSize; size() })
    const io = new IntersectionObserver(([e]) => { vis = e.isIntersecting; update() }, { rootMargin: '100px' })
    const mo = new MutationObserver(update)
    const mp = new MutationObserver(() => { if (pick?.getAttribute('aria-current') === 'page') pick = null; place() })
    ro.observe(el); io.observe(el)
    mo.observe(document.documentElement, { attributes: true, attributeFilter: ['data-ask-dock', 'data-drawer', 'data-studio-bar'] })
    mo.observe(el, { attributes: true, attributeFilter: ['class'] })
    mp.observe(el, { subtree: true, attributes: true, attributeFilter: ['aria-current'] })

    const onClick = (e: MouseEvent) => {
      const a = (e.target as Element).closest('a')
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button || a.getAttribute('aria-current') === 'page' || a === pick) return
      e.preventDefault()
      pick = a
      place()
      burst(a)
      later(() => go(a), reduce ? 0 : 350)
    }
    // Back from the islands restores the page from the back/forward cache: the pill goes back to the current link.
    const onShow = (e: PageTransitionEvent) => { if (e.persisted) { pick = null; place() } }
    el.addEventListener('click', onClick)
    el.addEventListener('focusin', update)
    const onOut = () => requestAnimationFrame(update)
    el.addEventListener('focusout', onOut)
    addEventListener('pageshow', onShow)
    document.addEventListener('visibilitychange', update)
    size()
    return () => {
      ro.disconnect(); io.disconnect(); mo.disconnect(); mp.disconnect()
      clearTimeout(emit); timers.forEach(clearTimeout); anims.forEach(a => a.cancel())
      el.removeEventListener('click', onClick)
      el.removeEventListener('focusin', update)
      el.removeEventListener('focusout', onOut)
      removeEventListener('pageshow', onShow)
      document.removeEventListener('visibilitychange', update)
      layers.forEach(l => l.remove())
      delete el.dataset.on
    }
  }, [ref, go])
}
