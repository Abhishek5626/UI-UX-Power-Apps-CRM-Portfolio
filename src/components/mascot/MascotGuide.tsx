import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'react'
import { LINKEDIN, MASCOT_NAME, OUTFITS, angryLines, annoyedLines, chatLine, eggLine, dareLine, furyLine, crackLines, goodbyeLine, helloLine, introLine, outfitLines } from './mascotLines.ts'
import { SKIN } from './chrome.ts'
import { MetalButton } from './MetalButton.tsx'
import { GiftCard } from './GiftCard.tsx'
import { freezeFilms, freezePage } from './films.ts'
import { quake } from './quake.ts'
import type { Head } from './buddyHead.ts'
import { speak, stopVoice } from './voice.ts'
import './veil.css'
import './mascot-guide.css'

/**
 * The site's guide (user, 19–20 Dec 2026, after adamperlis.com's Buddy): a 3D puffy-flower head (buddyHead.ts) in a
 * soft aurora gradient. Hatched from the entry terminal (EntryGate), he says hello centre stage, then sits beside the
 * theme switch. He's a buddy, not a narrator: he talks only when tapped. Tap for an outfit; pester him and he gets
 * angry (red, shaking, smoke), then opens up. Text only for now; voice comes once the lines are final.
 */
const WORD_MS = 170 // Buddy's pace without a voice
const LINGER_MS = 2200 // a said line stays this long, then fades
const reduced = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches
let born = false

const DOCK = 44 // drawn size beside the theme switch (40 tall); he's rendered at BIG and scaled down, so it stays crisp
// Shockwave reach per temper level (3 = first blow … 7 = the whole board).
const REACH: Record<number, number> = { 3: 0.3, 4: 0.45, 5: 0.65, 6: 0.85, 7: 1 }
const BIG = 112 // centre-stage size, the same as the gate's orb
const CHAT = 176 // his size when he opens up; also the size he's drawn at, so every size stays crisp
const QUICK_MS = 2000 // taps closer than this count as pestering
const HOLD_MS = 600 // press and hold: straight to the chat

type Seat = { x: number; y: number }
/** Beside the theme switch (76 wide, 16 from the corner), centred on its 40px height. */
const dockSeat = (): Seat => {
  // In a case study he sits left of the study's own theme switch (user, 21 Dec: he stays on case-study screens).
  const t = document.querySelector('.project-drawer:not(.is-exiting) .theme-toggle')?.getBoundingClientRect()
  if (t?.width) return { x: t.left - 10 - DOCK, y: t.top + t.height / 2 - DOCK / 2 }
  return { x: innerWidth - 16 - 76 - 10 - DOCK, y: 16 + 20 - DOCK / 2 }
}
const centreSeat = (): Seat => ({ x: innerWidth / 2 - DOCK / 2, y: innerHeight / 2 - DOCK / 2 })
/** Opened up: centre, lifted so his words and buttons fit below. */
const chatSeat = (): Seat => ({ x: innerWidth / 2 - DOCK / 2, y: Math.max(CHAT / 2 + 24, innerHeight * 0.34) - DOCK / 2 })

/** `hidden`: a sheet is open; he's paused and out of sight, not unmounted (see buddyHead pause).
 *  `study`: a case study is open; he hops to its header. */
/** Smoke wisps: fixed spreads of size, drift, swirl and timing, so the cloud looks natural, not in step. */
export default function MascotGuide({ fromGate = false, hidden = false, study = false }: { fromGate?: boolean; hidden?: boolean; study?: boolean }) {
  const [birth] = useState(() => !born)
  const [centre, setCentre] = useState(() => birth && fromGate)
  const [, setViewport] = useState(0)
  const [chat, setChat] = useState(false)
  const [gift, setGift] = useState(false)
  const [giftMounted, setGiftMounted] = useState(false) // kept once opened, like the chat (WebGL button)
  const giftRef = useRef(false)
  giftRef.current = gift
  const [chatMounted, setChatMounted] = useState(false) // mounted on first open, then kept (its button is WebGL)
  // The frost stays while he's centre stage, then eases away (1.6 s) once he leaves for his seat.
  const [veil, setVeil] = useState(() => birth && fromGate)
  const chatRef = useRef(false)
  const [fume, setFume] = useState(0) // smoke: 0 none, 1 a puff, 2 billowing
  // Angry, he storms to centre stage and puffs up big, the page frosts behind him, and he blows from there (user, 20 Dec).
  const [toast, setToast] = useState(false) // found the Easter egg: a toast slides in from the top, then leaves
  // Pestered past his temper, he storms to centre stage (only then does the page frost); taps there crack the egg.
  const [storm, setStorm] = useState(false)
  const [spinning, setSpinning] = useState(false)
  const seat = chat ? chatSeat() : centre || storm ? centreSeat() : dockSeat()
  const [line, setLine] = useState('')
  const [shown, setShown] = useState(0)
  const [hush, setHush] = useState(false) // the line has faded
  const orbRef = useRef<HTMLButtonElement>(null)
  const rootRef = useRef<HTMLDivElement>(null)
  // Every move between seats is a hop, not a glide (user, 20 Dec: "a diagonal linear line looks very bad"): a crouch
  // back, a leap on an arc leaning into the turn, a small overshoot, and a squash as he lands.
  const from = useRef(seat)
  useLayoutEffect(() => {
    const was = from.current
    from.current = seat
    const el = rootRef.current
    // Start from where he is right now, not his last seat: a new hop mid-flight used to snap him back (20 Dec).
    // (Only while a hop is running: otherwise the computed transform is already the new seat.)
    const flying = el?.getAnimations().some((a) => a.playState === 'running')
    const m = flying ? new DOMMatrix(getComputedStyle(el!).transform) : null
    const start = m ? { x: m.e, y: m.f } : was
    const dx = seat.x - start.x
    const dy = seat.y - start.y
    const dist = Math.hypot(dx, dy)
    if (!el || dist < 2 || reduced()) return
    const lift = Math.min(120, 30 + dist * 0.18) // how high the arc rises above the straight line
    const cx = start.x + dx / 2
    const cy = Math.min(start.y, seat.y) + dy / 2 - lift
    const lean = Math.sign(dx || 1) * Math.min(10, 4 + dist / 80)
    // One smooth ease along a plain arc (no crouch/overshoot extrapolation: that read as a jerk, 20 Dec).
    const ease = (u: number) => (u < 0.5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2)
    const N = 40
    const frames = Array.from({ length: N + 1 }, (_, i) => {
      const u = i / N
      const e = ease(u)
      const x = (1 - e) ** 2 * start.x + 2 * (1 - e) * e * cx + e * e * seat.x
      const y = (1 - e) ** 2 * start.y + 2 * (1 - e) * e * cy + e * e * seat.y
      const tilt = Math.sin(Math.PI * e) * lean
      return { transform: `translate3d(${x.toFixed(1)}px, ${y.toFixed(1)}px, 0) rotate(${tilt.toFixed(2)}deg)` }
    })
    const ms = Math.min(1300, 850 + dist * 0.4)
    el.getAnimations().forEach((a) => a.cancel())
    el.animate(frames, { duration: ms, easing: 'linear' })
    const land = window.setTimeout(() => headRef.current?.poke(), ms * 0.92)
    return () => window.clearTimeout(land)
  }, [seat.x, seat.y]) // eslint-disable-line react-hooks/exhaustive-deps
  const stageRef = useRef<HTMLSpanElement>(null)
  const headRef = useRef<Head | null>(null)
  const spinUntil = useRef(0)
  const words = line ? line.split(' ') : []
  const talking = shown < words.length

  const voice = useRef<{ w: number[]; t0: number } | null>(null)
  const say = useCallback((text: string) => {
    const w = speak(text)
    voice.current = w && { w, t0: performance.now() }
    setHush(false)
    setLine(text)
    setShown(reduced() ? text.split(' ').length : 0)
  }, [])

  // Words light up one by one, the way a voiced line would.
  useEffect(() => {
    headRef.current?.setTalking(talking)
    if (!line) return
    if (shown >= words.length) {
      if (chatRef.current) return
      // Fade, then take the bubble out of the page, so nothing frosted is left behind on any browser.
      const t = window.setTimeout(() => setHush(true), LINGER_MS)
      const gone = window.setTimeout(() => setLine(''), LINGER_MS + 600)
      return () => {
        window.clearTimeout(t)
        window.clearTimeout(gone)
      }
    }
    if (shown > 0 && !voice.current) headRef.current?.word() // voiced: the mouth follows the sound instead
    // Voiced: each word lights up as he says it; silent: Buddy's even pace.
    const v = voice.current
    const wait = v ? Math.max(0, v.w[shown] * 1000 - (performance.now() - v.t0)) : WORD_MS
    const t = window.setTimeout(() => setShown((n) => n + 1), wait)
    return () => window.clearTimeout(t)
  }, [line, shown, words.length, talking])

  const [headOn, setHeadOn] = useState(false)
  // The 3D head (three.js) loads with him; until it has drawn, the seat is empty.
  useEffect(() => {
    let head: Head | null = null
    let gone = false
    void import('./buddyHead.ts').then(({ mountHead, takeWarmHead }) => {
      if (gone || !stageRef.current) return
      head = takeWarmHead()
      if (head) head.attach(stageRef.current)
      else head = mountHead(stageRef.current, () => null, reduced(), SKIN)
      // From the gate he arrives as the plain orb, no face yet; his face appears on him once he's in (20 Dec).
      if (birth && fromGate && !reduced()) head.sleep()
      headRef.current = head
      setHeadOn(true)
    })
    return () => {
      gone = true
      head?.dispose()
      headRef.current = null
    }
  }, [])

  // Perf (20 Dec): in his seat he is drawn at the big size and scaled down, so render at only the pixels shown
  // (about 1/15 of them); full resolution the moment he grows, low again once he has hopped back down.
  // headOn: the head loads late on a slow phone; before, the 1.4 s timer had passed and he stayed full size (audit, 23 Dec).
  const big = chat || centre || storm || gift
  useEffect(() => {
    if (big) return headRef.current?.detail(1)
    const t = window.setTimeout(() => headRef.current?.detail(Math.min(1, (DOCK / CHAT) * 1.25)), 1400)
    return () => window.clearTimeout(t)
  }, [big, headOn])

  // Born from the hero card, says hello, then takes his first seat.
  useEffect(() => {
    if (!birth) return
    born = true
    const words = (text: string) => text.split(' ').length * WORD_MS
    const at = (ms: number, fn: () => void) => window.setTimeout(fn, reduced() ? 0 : ms)
    const timers: number[] = []
    if (!centre) say(`${helloLine} ${introLine}`)
    else {
      // Hatched: a hop and "Oh! Hi!", a quick look about, then straight up to his seat (user, 20 Dec: the frost
      // hung too long). About 1.6 s centre stage; he says the rest from his seat while the frost eases away.
      const head = () => headRef.current
      // Everything waits until he is really on screen (his head reports its first painted frames), so he never
      // greets or leaves while the gate's orb is still handing over (20 Dec). 3 s fallback.
      const dock = 1350 + words(helloLine) + 2000 // hello, then 2 s to read it (user, 20 Dec), then up to his seat
      let started = false
      const start = () => {
        if (started) return
        started = true
        // His reveal is tied to his head's first painted frames, never to mount time: the head drew ~1 s after
        // mounting, so a mount-time fade had already finished and he popped in (the "jump cut", 20 Dec).
        stageRef.current?.animate(
          [{ opacity: 0, filter: 'blur(6px) brightness(1.12)' }, { opacity: 1, filter: 'blur(0px) brightness(1)' }],
          { duration: reduced() ? 0 : 600, easing: 'cubic-bezier(0.37, 0, 0.63, 1)', fill: 'forwards' },
        )
        // One mascot: the orb was faceless and so is he as he takes over; now his own face appears and he wakes.
        timers.push(at(650, () => headRef.current?.wake()))
        if (left) return // scrolled before he showed: he is already headed for his seat
        timers.push(
          at(1350, () => {
            head()?.express('happy', 700)
            head()?.hop()
            say(helloLine)
          }),
          at(1350 + words(helloLine) * 0.6, () => head()?.glance(0.9, 300)),
          at(dock, () => ((left = true), setCentre(false))),
          at(dock + 700, () => say(introLine)),
        )
      }
      // The visitor scrolls or pans mid-hello: he cuts it short and glides up to his seat (user, 22 Dec, as on
      // Adam Perlis's site), then says his intro from there.
      let left = false
      const leave = (event: Event) => {
        if (left || (event instanceof KeyboardEvent && !['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', ' ', 'Home', 'End'].includes(event.key))) return
        left = true
        if (!started) {
          setCentre(false)
          timers.push(at(1400, () => say(introLine)))
          return
        }
        timers.forEach(window.clearTimeout)
        stopVoice()
        setLine('')
        setCentre(false)
        timers.push(at(700, () => say(introLine)))
      }
      const moves = ['wheel', 'touchmove', 'keydown'] as const
      moves.forEach((type) => addEventListener(type, leave, { passive: true }))
      addEventListener('mascot:drawn', start, { once: true })
      timers.push(window.setTimeout(start, 8000))
      return () => {
        moves.forEach((type) => removeEventListener(type, leave))
        removeEventListener('mascot:drawn', start)
        timers.forEach(window.clearTimeout)
      }
    }
    return () => timers.forEach(window.clearTimeout)
    // eslint-disable-next-line react-hooks/exhaustive-deps -- once, at birth
  }, [birth, say])

  useEffect(() => {
    const onResize = () => setViewport(innerWidth * 10000 + innerHeight)
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])

  // Taps have moods (user, 20 Dec). Slow taps (2 s apart): a spin into the next outfit. Quick taps pile up:
  // 1–2 annoyed, 3–4 red with temper, the 5th and he opens up. Stop, and he cools back to lilac.
  const temper = useRef({ level: 0, last: 0, slow: 0, cool: 0 })
  const held = useRef({ timer: 0, fired: false })

  const openChat = (byTemper = false) => {
    if (byTemper) {
      setToast(true)
      window.setTimeout(() => setToast(false), 3400)
    }
    setStorm(false)
    const head = headRef.current
    window.clearTimeout(temper.current.cool)
    temper.current.level = 0
    chatRef.current = true
    setChatMounted(true)
    setGiftMounted(true) // its 3D ticket builds while he talks
    setChat(true)
    void import('./ticketGL.ts').then((m) => m.preloadTicket()) // the gift's ticket, fetched while he talks
    head?.setHeat(0)
    head?.express('starry', 1400)
    head?.hop()
    // Found the egg: he spins and comes out wearing it (the shell stays until he's tapped into another outfit).
    if (byTemper && head && head.outfit !== 'egg') window.setTimeout(() => head.spin('egg'), 350)
    window.setTimeout(() => say(byTemper ? eggLine : chatLine), 500)
  }
  const openGift = () => {
    // The ticket takes the screen: he stops mid-line (he went on talking behind it: user, 23 Dec) and the line shows whole.
    stopVoice()
    voice.current = null
    setShown(999)
    setGiftMounted(true)
    setGift(true)
  }
  const closeChat = useCallback((byKey = false) => {
    chatRef.current = false
    setGift(false)
    setChat(false)
    say(goodbyeLine)
    if (byKey) orbRef.current?.focus({ preventScroll: true }) // a tap shouldn't leave a focus ring on him
  }, [say])

  const tap = () => {
    const head = headRef.current
    if (!head) return
    if (held.current.fired) return void (held.current.fired = false)
    const now = performance.now()
    if (chatRef.current) {
      if (now < spinUntil.current) return head.poke()
      const next = OUTFITS[((OUTFITS as readonly string[]).indexOf(head.outfit) + 1) % OUTFITS.length]
      spinUntil.current = now + head.spin(next)
      setSpinning(true)
      window.setTimeout(() => setSpinning(false), spinUntil.current - now)
      return
    }
    const t = temper.current
    t.level = now - t.last < QUICK_MS ? t.level + 1 : 0
    t.last = now
    window.clearTimeout(t.cool)
    // Centre stage he waits longer for the next tap, so the egg can be reached without a race.
    t.cool = window.setTimeout(() => {
      t.level = 0
      headRef.current?.setHeat(0)
      setFume(0)
      setStorm(false)
    }, QUICK_MS + (t.level >= 5 ? 2200 : 600))

    // The ladder (user, 20 Dec), quick taps: 1–2 annoyed; 3–4 red, shaking, a wave from his seat; the 5th he storms
    // to centre stage, the page frosts, and he lands shaking and sends a big wave; 6–7 shake and blow again; the 8th
    // cracks him open: the Easter egg.
    // His own whole-body shake, in px on top of the 3D head's wobble (small and docked, that alone didn't read).
    const rattle = (strength: 1 | 2) => {
      // On the orb, not .mascot-grow: grow's own translate (the fuming step down) was overridden, then snapped (22 Dec).
      const grow = rootRef.current?.querySelector<HTMLElement>('.mascot-orb')
      if (!grow || reduced()) return
      const a = strength === 2 ? 7 : 5
      const r = strength === 2 ? 9 : 7
      grow.animate(
        [0, 1, -1, 0.8, -0.8, 0.5, -0.4, 0.2, 0].map((k, i) => ({ translate: `${(k * a * (i % 2 ? 1 : -0.7)).toFixed(1)}px ${(Math.abs(k) * -a * 0.3).toFixed(1)}px`, rotate: `${(k * r).toFixed(1)}deg` })),
        { duration: strength === 2 ? 620 : 520, easing: 'ease-out' },
      )
    }
    const blow = (strength: 1 | 2) => {
      const r = orbRef.current?.getBoundingClientRect()
      if (r) quake(r.left + r.width / 2, r.top + r.height / 2, strength, REACH[t.level] ?? 1)
    }
    if (t.level >= 8) {
      setFume(0)
      return openChat(true)
    }
    if (t.level >= 5) {
      head.setHeat(1)
      head.express('angry', QUICK_MS + 2200)
      setFume(2)
      if (t.level === 5) {
        setStorm(true)
        say(furyLine)
        // Shake and blow once he has landed (the hop takes about a second), never mid-flight.
        window.setTimeout(() => {
          headRef.current?.shake(2)
          rattle(2)
          blow(2)
        }, reduced() ? 0 : 1050)
        return
      }
      head.shake(2)
      rattle(2)
      blow(2)
      return say(crackLines[t.level - 6] ?? crackLines[crackLines.length - 1])
    }
    if (t.level >= 3) {
      head.setHeat(t.level === 3 ? 0.55 : 0.75)
      head.shake(1)
      rattle(1)
      head.express('angry', QUICK_MS)
      setFume(1)
      blow(1)
      return say(angryLines[t.level - 3])
    }
    if (t.level >= 1) {
      head.setHeat(t.level === 1 ? 0.18 : 0.35) // reddens a step with every tap, not all at once (user, 22 Dec)
      head.poke()
      head.express('skeptic', 1200)
      return say(annoyedLines[(t.level - 1 + Math.floor(Math.random() * 2)) % annoyedLines.length])
    }
    if (now < spinUntil.current) return head.poke()
    const next = OUTFITS[((OUTFITS as readonly string[]).indexOf(head.outfit) + 1) % OUTFITS.length]
    const ms = head.spin(next)
    spinUntil.current = now + ms
    setSpinning(true)
    window.setTimeout(() => setSpinning(false), ms)
    t.slow++
    window.setTimeout(() => say(t.slow === 3 ? dareLine : outfitLines[next]), ms * 0.55)
  }
  const press = () => {
    held.current.fired = false
    window.clearTimeout(held.current.timer)
    if (chatRef.current) return
    held.current.timer = window.setTimeout(() => {
      held.current.fired = true
      openChat()
    }, HOLD_MS)
  }
  const release = () => window.clearTimeout(held.current.timer)

  useEffect(() => {
    if (centre || chat || storm) return setVeil(true)
    const t = window.setTimeout(() => setVeil(false), 1300)
    return () => window.clearTimeout(t)
  }, [centre, chat, storm])

  useEffect(() => {
    headRef.current?.pause(hidden)
    if (hidden) stopVoice()
  }, [hidden])
  useEffect(() => stopVoice, [])
  // While he moves or talks, the card films hold still (see films.ts): they cost him half his frames.
  const busy = !hidden && (spinning || !!line || fume > 0 || storm || centre || chat || gift)
  useEffect(() => (busy ? freezeFilms() : undefined), [busy])
  const frosted = !hidden && (storm || centre || chat || gift)
  useEffect(() => (frosted ? freezePage() : undefined), [frosted])
  // Re-seat once the study's drawer has finished sliding in, and again as it starts to leave (home, not its header).
  useEffect(() => {
    const reseat = () => setViewport((n) => n + 1)
    const drawer = study ? document.querySelector('.project-drawer') : null
    if (!drawer) return reseat()
    let live = true
    void Promise.allSettled(drawer.getAnimations().map((a) => a.finished)).then(() => live && reseat())
    const watch = new MutationObserver(reseat)
    watch.observe(drawer, { attributes: true, attributeFilter: ['class'] })
    return () => {
      live = false
      watch.disconnect()
    }
  }, [study])

  // Opened up: Esc closes, the page under the veil stays put.
  useEffect(() => {
    if (!chat) return
    // Esc puts the card away first, then closes him.
    const onKey = (event: KeyboardEvent) => event.key === 'Escape' && (giftRef.current ? setGift(false) : closeChat(true))
    window.addEventListener('keydown', onKey)
    const root = document.documentElement
    const overflow = root.style.overflow
    root.style.overflow = 'hidden'
    window.setTimeout(() => document.querySelector<HTMLElement>('.mascot-chat-cta')?.focus({ preventScroll: true, focusVisible: false } as FocusOptions), 600)
    return () => {
      window.removeEventListener('keydown', onKey)
      root.style.overflow = overflow
    }
  }, [chat, closeChat])

  return (
    <>
    {veil ? (
      <div
        className={['mascot-veil', centre ? 'is-intro' : '', storm && !chat ? 'is-temper' : '', centre || chat || storm ? '' : 'is-gone', gift && chat ? 'is-under-gift' : ''].filter(Boolean).join(' ')}
        onClick={
          chat
            ? (e) => {
                // His hat and edges are drawn past his button: a tap near him is a tap on him, not "close" (20 Dec).
                const r = orbRef.current?.getBoundingClientRect()
                const near = r && Math.hypot(e.clientX - (r.left + r.width / 2), e.clientY - (r.top + r.height / 2)) < r.width * 0.95
                if (near) tap()
                else closeChat()
              }
            : undefined
        }
        aria-hidden="true"
      />
    ) : null}
    {chatMounted ? (
      <>
        <div className={gift ? 'mascot-chat is-gifting' : 'mascot-chat'} role="dialog" aria-modal="true" aria-label={`${MASCOT_NAME} says`} hidden={!chat}>
          <p className="mascot-chat-line" aria-live="polite">
            {line === chatLine || line === eggLine
              ? words.map((word, i) => (
                  <span key={i} className={i < shown - 3 ? 'is-said' : i < shown ? 'is-now' : undefined}>
                    {word}{' '}
                  </span>
                ))
              : null}
          </p>
          <div className="mascot-chat-actions">
            {/* The intro's chromatic Run button, here too (user, 20 Dec). */}
            <MetalButton className="mascot-chat-cta" paused={!chat} onClick={() => window.open(LINKEDIN, '_blank', 'noopener,noreferrer')}>
              Message on LinkedIn
            </MetalButton>
            <button type="button" className="mascot-gift" onClick={openGift}>
              Your gift
            </button>
          </div>
        </div>
        <button type="button" className="mascot-chat-close" onClick={() => (gift ? setGift(false) : closeChat())} aria-label={gift ? 'Put the card away' : 'Close'} hidden={!chat}>
          <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" /></svg>
        </button>
      </>
    ) : null}
    {toast ? (
      <div className="mascot-toast" role="status">
        <span className="mascot-egg" aria-hidden="true" />
        1 of 2 Easter eggs found
      </div>
    ) : null}
    {giftMounted ? <GiftCard open={gift && chat} onClose={() => closeChat()} /> : null}
    <div
      ref={rootRef}
      hidden={hidden}
      className={['mascot', gift ? 'is-gifting' : '', chat ? 'is-chat' : centre || storm ? 'is-centre' : 'is-docked', fume ? `is-fuming-${fume} is-temper` : '', birth ? (fromGate ? 'is-hatched' : 'is-born') : ''].filter(Boolean).join(' ')}
      style={{ transform: `translate3d(${seat.x}px, ${seat.y}px, 0)`, ['--mascot-size' as string]: `${DOCK}px`, ['--mascot-grow' as string]: BIG / DOCK, ['--mascot-chat' as string]: CHAT / DOCK }}
    >
      <div className="mascot-grow">
      {/* Smoke off the top of his head when he's angry. */}
      {fume ? (
        // 3D steam puffs rendered in Blender (blender/mascot/puffs.py): a 48-frame loop played from one sprite sheet.
        <span className={`mascot-smoke is-${fume}`} aria-hidden="true"><i><img src="/mascot/smoke.webp" alt="" /></i></span>
      ) : null}
      <button
        ref={orbRef}
        type="button"
        className="mascot-orb"
        aria-label={`${MASCOT_NAME}, the site's guide: tap for a change of outfit, press and hold to talk`}
        onClick={tap}
        onPointerDown={press}
        onPointerUp={release}
        onPointerLeave={release}
        onContextMenu={(event) => event.preventDefault()}
      >
        <span className="mascot-body" style={{ ['--mascot-k' as string]: DOCK / CHAT }}>
          <span ref={stageRef} className="mascot-stage" />
        </span>
      </button>
      </div>
      {line ? (
        <p className={hush ? 'mascot-line is-hushed' : 'mascot-line'} key={line} aria-hidden="true">
          {words.map((word, i) => (
            <span key={i} className={i < shown ? 'is-said' : undefined}>
              {word}{' '}
            </span>
          ))}
        </p>
      ) : null}
      <p className="visually-hidden" aria-live="polite">{line}</p>
    </div>
    </>
  )
}
