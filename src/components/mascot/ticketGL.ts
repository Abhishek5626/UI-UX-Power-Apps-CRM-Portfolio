/**
 * The golden ticket, for real (user, 20 Dec: pick G, iridescent gold): the Blender-built card (blender/ticket) drawn
 * live, lit by the same studio, captured all round from where the ticket stood, so tilting and turning it slides the
 * softboxes across the gold. The stub's number and the back are printed live in the site's font.
 * Draws only while shown; the CSS ticket stays as the fallback until this is ready, or if WebGL is missing.
 */
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'

const BASE = `${import.meta.env.BASE_URL}ticket/`
const W = 2.72
const H = 4.28
const T = 0.022 // the model's own thickness
const THICK = 5.5 // scaled up: a thick slab, not a sheet (user, 22 Dec, as in the pin)
const TH = T * THICK
const STUB = -H / 2 + 0.92

type Assets = [THREE.Group, THREE.DataTexture, THREE.Texture, THREE.Texture, THREE.Texture]
let assets: Promise<Assets> | null = null
/** Start fetching the model and its light (called when he opens up, so the ticket is ready by the time it's asked for). */
export function preloadTicket() {
  if (assets) return assets
  const draco = new DRACOLoader().setDecoderPath(`${BASE}draco/`).setDecoderConfig({ type: 'wasm' })
  const gltf = new GLTFLoader().setDRACOLoader(draco)
  assets = Promise.all([
    gltf.loadAsync(`${BASE}ticket.glb`).then((g) => g.scene),
    new HDRLoader().loadAsync(`${BASE}ticket-light.hdr`),
    ...['ticket-print.png', 'ticket-back.png', 'ticket-foil.jpg'].map((f) => new THREE.TextureLoader().loadAsync(`${BASE}${f}`)),
  ]) as Promise<Assets>
  const p = assets
  p.catch(() => (assets = null))
  return p
}

const font = () => getComputedStyle(document.documentElement).getPropertyValue('--font-family') || 'system-ui, sans-serif'

/** Printed lines on a canvas, used as the ink's alpha. */
function printed(w: number, h: number, draw: (ctx: CanvasRenderingContext2D) => void) {
  const canvas = document.createElement('canvas')
  canvas.width = w
  canvas.height = h
  const ctx = canvas.getContext('2d')!
  ctx.fillStyle = '#fff'
  ctx.strokeStyle = '#fff'
  ctx.textAlign = 'center'
  ctx.textBaseline = 'middle'
  draw(ctx)
  const tex = new THREE.CanvasTexture(canvas)
  tex.anisotropy = 8
  return tex
}

function spaced(ctx: CanvasRenderingContext2D, text: string, x: number, y: number, tracking: number) {
  const chars = [...text]
  const widths = chars.map((c) => ctx.measureText(c).width)
  let cx = x - (widths.reduce((a, b) => a + b, 0) + tracking * (chars.length - 1)) / 2
  ctx.textAlign = 'left'
  chars.forEach((c, i) => {
    ctx.fillText(c, cx, y)
    cx += widths[i] + tracking
  })
  ctx.textAlign = 'center'
}

export type Ticket = {
  /** Pointer over the stage, -1..1 each way; null when it leaves. */
  tilt(x: number | null, y: number | null): void
  flip(on: boolean): void
  show(on: boolean): void
  /** Into a new box (the card's fly-in remounts its box on every open). */
  move(host: HTMLElement): void
  dispose(): void
}

// Built ahead while he talks, in short steps with a pause between, so no one step stalls his words (phone audit, 22 Dec).
const breathe = () => new Promise<void>((r) => ('requestIdleCallback' in window ? requestIdleCallback(() => r(), { timeout: 300 }) : setTimeout(r, 30)))

export async function mountTicket(host: HTMLElement, opts: { number: string | null; reduced: boolean }): Promise<Ticket> {
  const [model, light, printTex, backTex, foilTex] = await preloadTicket()
  for (const t of [printTex, backTex, foilTex]) t.anisotropy = 8
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2))
  renderer.toneMapping = THREE.AgXToneMapping // the renders' look
  renderer.toneMappingExposure = 1.0
  renderer.outputColorSpace = THREE.SRGBColorSpace
  const canvas = renderer.domElement
  canvas.className = 'gift-gl'
  host.append(canvas)

  await breathe() // after the context
  const scene = new THREE.Scene()
  const pmrem = new THREE.PMREMGenerator(renderer)
  light.mapping = THREE.EquirectangularReflectionMapping
  scene.environment = pmrem.fromEquirectangular(light).texture
  scene.environmentRotation.set(0, Math.PI / 2, 0) // the big softbox across the gold, as in render G
  pmrem.dispose()
  scene.environmentIntensity = 1.35 // side-on and from the back it went dark brown
  await breathe() // after the light map

  const camera = new THREE.PerspectiveCamera(26, 1, 1, 60)
  const lin = (r: number, g: number, b: number) => new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace)
  // After the Adidas "Confirmed" Golden Ticket (user, 20 Dec): hammered gold foil, the print in matte dark ink.
  const gold = new THREE.MeshPhysicalMaterial({
    color: lin(0.92, 0.45, 0.07),
    metalness: 1,
    // Smooth polished metal like the user's metal-card pins (22 Dec: the hammered foil read as crumpled paper).
    roughness: 0.17, // deep rich gold like the High-Ticket pin; no clearcoat (its white sheen read pale champagne)
    // A warm floor so no angle goes black (it did, back and side-on, on a phone: 22 Dec).
    emissive: lin(0.16, 0.08, 0.012),
    iridescence: 0.15,
    iridescenceIOR: 1.45,
    iridescenceThicknessRange: [520, 520],
  })
  const ink = (map: THREE.Texture) =>
    // Unlit: printed ink stays ink-dark whatever the light does (lit, it caught the softboxes and went grey).
    new THREE.MeshBasicMaterial({ color: lin(0.016, 0.009, 0.004), alphaMap: map, transparent: true, opacity: 0.94, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })

  // The model comes in y-up with the face pointing up (+y); the pivot stands it to face the camera (+z).
  const pivot = new THREE.Group()
  const card = model.clone()
  card.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return
    o.material = gold
    // No UVs in the file: map the foil from the card's own outline (x across, length along -z in glTF space).
    const pos = o.geometry.attributes.position
    const uv = new Float32Array(pos.count * 2)
    for (let i = 0; i < pos.count; i++) {
      uv[i * 2] = pos.getX(i) / W + 0.5
      uv[i * 2 + 1] = -pos.getZ(i) / H + 0.5
    }
    o.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2))
  })
  card.rotation.x = Math.PI / 2
  card.scale.y = THICK
  // Centred on its thickness, so it turns about its middle.
  const slab = new THREE.Group()
  slab.position.z = TH / 2
  slab.add(card)
  pivot.add(slab)
  scene.add(pivot)

  const front = new THREE.Mesh(new THREE.PlaneGeometry(W, H), ink(printTex))
  front.position.z = 0.0015
  const back = new THREE.Mesh(new THREE.PlaneGeometry(W, H), ink(backTex))
  back.position.z = -TH - 0.0015
  back.rotation.y = Math.PI
  // The stub's first line, live: the visitor's number, in the site's own type.
  const stubTex = printed(1024, 128, (ctx) => {
    ctx.font = `600 62px ${font()}`
    spaced(ctx, (opts.number ? `No. ${opts.number}` : 'With thanks').toUpperCase(), 512, 66, 22)
  })
  const stub = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.25), ink(stubTex))
  stub.position.set(0, STUB - 0.33, 0.002)
  slab.add(front, back, stub)

  // Size: the canvas is larger than the ticket (it tilts out of its box), so fit the ticket's height to 1/1.45 of it.
  let box = host
  const fit = () => {
    const w = box.clientWidth
    const h = box.clientHeight
    if (!w || !h) return
    renderer.setSize(w, h, false)
    camera.aspect = w / h
    const span = H * 1.45
    camera.position.set(0, 0, span / 2 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)))
    camera.lookAt(0, 0, 0)
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
  }
  // The slab's box corners (pivot space) and where its bottom edge sits when it faces the camera flat: the card's box.
  const corners = [-1, 1].flatMap((x) => [-1, 1].flatMap((y) => [-TH / 2, TH / 2].map((z) => new THREE.Vector3((x * W) / 2, (y * H) / 2, z))))
  const v3 = new THREE.Vector3()
  const floor = -1 / 1.45
  const resize = new ResizeObserver(fit)
  resize.observe(host)
  fit()

  // Motion: eased toward the pointer, a soft turn on tap, and when left alone a slow drift so the light keeps moving.
  const target = { x: 0, y: 0, flip: 0 }
  const now = { x: 0, y: 0, flip: 0, spin: 0 }
  let pointer = false
  let shown = false
  let raf = 0
  let last = performance.now()
  const frame = (t: number) => {
    raf = requestAnimationFrame(frame)
    const dt = Math.min(0.05, (t - last) / 1000)
    last = t
    const idle = pointer || opts.reduced ? 0 : 1
    const tx = target.x + idle * Math.sin(t / 2300) * 0.55
    const ty = target.y + idle * Math.cos(t / 2900) * 0.35
    const k = 1 - Math.exp(-dt * 7)
    now.x += (tx - now.x) * k
    now.y += (ty - now.y) * k
    // The turn: a spring, so it overshoots a touch and settles, like card stock.
    const pull = (target.flip - now.flip) * 90
    now.spin = (now.spin + pull * dt) * Math.exp(-dt * 11)
    now.flip += now.spin * dt
    // A slow full turn on its own (user, 22 Dec), the pointer tilt and the tap flip on top.
    const turn = opts.reduced ? 0 : ((t / 28000) % 1) * Math.PI * 2
    pivot.rotation.y = now.x * 0.3 + now.flip + turn
    // The light turns mostly with it: on its own turn the face went dark brown side-on (22 Dec); a little still slides.
    // The light rides with the card, and a soft sweep slides the highlight across its face as it turns.
    scene.environmentRotation.y = Math.PI / 2 + now.x * 0.3 + now.flip + turn + Math.sin(t / 2600) * 0.9
    pivot.rotation.x = now.y * 0.22 - 0.25 // tipped back a little, to catch the light from above
    // Its lowest point stays on one line as it turns and tilts, so the gap to the buttons never changes (user, 23 Dec).
    pivot.position.y = 0
    pivot.updateMatrixWorld()
    let low = Infinity
    for (const c of corners) low = Math.min(low, v3.copy(c).applyMatrix4(pivot.matrixWorld).project(camera).y)
    pivot.position.y = (floor - low) * (H * 1.45) / 2
    renderer.render(scene, camera)
  }
  const run = (on: boolean) => {
    if (on === shown) return
    shown = on
    cancelAnimationFrame(raf)
    if (on) {
      last = performance.now()
      raf = requestAnimationFrame(frame)
    }
  }

  // Shaders built off the main thread before the first frame, so opening the card doesn't stall (audit, 22 Dec).
  await renderer.compileAsync(scene, camera).catch(() => {})
  await breathe()
  renderer.render(scene, camera) // one hidden frame uploads the textures now, not on the first visible frame

  return {
    tilt(x, y) {
      pointer = x !== null
      target.x = x ?? 0
      target.y = y ?? 0
    },
    flip(on) {
      target.flip = on ? Math.PI : 0
      if (opts.reduced) now.flip = target.flip
    },
    show: run,
    move(next) {
      if (next === box) return
      resize.unobserve(box)
      box = next
      box.append(canvas)
      resize.observe(box)
    },
    dispose() {
      run(false)
      resize.disconnect()
      renderer.dispose()
      canvas.remove()
    },
  }
}
