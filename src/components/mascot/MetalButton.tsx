import { useEffect, useImperativeHandle, useRef, useState, type ComponentProps, type RefObject } from 'react'
import { LiquidMetal } from '@paper-design/shaders-react'
import { CHROME } from './chrome.ts'
import './metal-button.css'

/**
 * A glass button in a ring of moving chrome (user, 20 Dec 2026: "that chromatic border button", after adamperlis.com).
 * A hidden liquid-metal shader is copied, 30 times a second, into a canvas clipped to the button's rounded rect;
 * the glass covers all but a 2.5px rim, and a blurred copy outside the rim is the halo. No WebGL: plain glass.
 */
const PAD = 18 // the ring and halo canvases reach this far past the button
const FPS = 30
const webgl = (() => {
  try {
    return !!document.createElement('canvas').getContext('webgl2')
  } catch {
    return false
  }
})()

/**
 * `from`: copy another liquid-metal's canvas (its colours) instead of running a shader of its own.
 * `paused`: stop the shader and the copying (kept mounted while hidden: tearing a WebGL context down blocks the page).
 */
export function MetalButton({ children, className, ref, from, paused = false, ...rest }: ComponentProps<'button'> & { from?: RefObject<HTMLElement | null>; paused?: boolean }) {
  const buttonRef = useRef<HTMLButtonElement>(null)
  useImperativeHandle(ref, () => buttonRef.current!, [])
  const ringRef = useRef<HTMLCanvasElement>(null)
  const haloRef = useRef<HTMLCanvasElement>(null)
  const sourceRef = useRef<HTMLDivElement>(null)
  const [on, setOn] = useState(false)
  const pausedRef = useRef(paused)
  pausedRef.current = paused
  const wakeRef = useRef<() => void>(undefined)

  useEffect(() => {
    const button = buttonRef.current
    const ring = ringRef.current
    const halo = haloRef.current
    if (!button || !ring || !halo) return
    const dpr = Math.min(devicePixelRatio || 1, 2)
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches
    let w = 0
    let h = 0
    let r = 0
    const size = () => {
      w = button.offsetWidth
      h = button.offsetHeight
      r = parseFloat(getComputedStyle(button).borderTopLeftRadius) || 0
      for (const c of [ring, halo]) {
        c.width = Math.ceil((w + PAD * 2) * dpr)
        c.height = Math.ceil((h + PAD * 2) * dpr)
      }
    }
    const rect = (ctx: CanvasRenderingContext2D, x: number, y: number, rw: number, rh: number) => {
      ctx.beginPath()
      ctx.roundRect(x, y, rw, rh, Math.max(0, Math.min(r * dpr, rw / 2, rh / 2)))
    }
    const draw = () => {
      const src = (from?.current ?? sourceRef.current)?.querySelector('canvas')
      const rc = ring.getContext('2d')
      if (!src?.width || !rc || !w) return false
      const [x, y, bw, bh] = [PAD * dpr, PAD * dpr, w * dpr, h * dpr]
      // Cover-crop the shader to the button, then keep only the rounded rect.
      const k = Math.max(bw / src.width, bh / src.height)
      const [cw, ch] = [bw / k, bh / k]
      rc.globalCompositeOperation = 'copy'
      rc.drawImage(src, (src.width - cw) / 2, (src.height - ch) / 2, cw, ch, x, y, bw, bh)
      rc.globalCompositeOperation = 'destination-in'
      rect(rc, x, y, bw, bh)
      rc.fill()
      rc.globalCompositeOperation = 'source-over'
      const hc = halo.getContext('2d')
      if (hc) {
        // The blur itself is CSS (metal-button.css), done by the compositor: a canvas blur every frame was slow.
        hc.globalCompositeOperation = 'copy'
        hc.drawImage(ring, 0, 0)
        hc.globalCompositeOperation = 'destination-out'
        rect(hc, x + 1, y + 1, bw - 2, bh - 2)
        hc.fill()
        hc.globalCompositeOperation = 'source-over'
      }
      return true
    }
    size()
    const resize = new ResizeObserver(size)
    resize.observe(button)
    let frame = 0
    let last = 0
    let drawn = false
    const tick = (t: number) => {
      // Paused: the loop stops; the `paused` effect below starts it again.
      if (pausedRef.current) { frame = 0; return }
      frame = requestAnimationFrame(tick)
      if (t - last < 1000 / FPS) return
      last = t
      if (!draw()) return
      if (!drawn) setOn((drawn = true))
      if (still) cancelAnimationFrame(frame) // one still frame of chrome
    }
    frame = requestAnimationFrame(tick)
    wakeRef.current = () => { if (!frame && !(still && drawn)) frame = requestAnimationFrame(tick) }
    return () => {
      cancelAnimationFrame(frame)
      wakeRef.current = undefined
      resize.disconnect()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps -- `from` is a stable ref
  }, [])
  useEffect(() => { if (!paused) wakeRef.current?.() }, [paused])

  return (
    <>
    <button ref={buttonRef} type="button" className={['metal-button', on ? 'is-on' : '', className].filter(Boolean).join(' ')} {...rest}>
      <canvas ref={haloRef} className="metal-halo" aria-hidden="true" />
      <canvas ref={ringRef} className="metal-ring" aria-hidden="true" />
      <span className="metal-glass" aria-hidden="true" />
      <span className="metal-label">{children}</span>
    </button>
      {webgl && !from ? <div ref={sourceRef} className="metal-source" aria-hidden="true">
        <LiquidMetal
          width={280}
          height={80}
          shape="none"
          colorBack="#00000000"
          colorTint={CHROME.tint}
          repetition={1.7}
          softness={0.1}
          shiftRed={CHROME.shiftRed}
          shiftBlue={CHROME.shiftBlue}
          distortion={0.1}
          contour={0.5}
          angle={80}
          scale={1}
          speed={paused ? 0 : 1}
          minPixelRatio={2}
          maxPixelCount={89600}
          webGlContextAttributes={{ preserveDrawingBuffer: true }}
        />
      </div> : null}
    </>
  )
}
