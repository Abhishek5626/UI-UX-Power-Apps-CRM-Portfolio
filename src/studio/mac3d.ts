import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

// A MacBook drawn in 3D behind the live HTML screen. The page gives the screen a CSS perspective tilt;
// this camera copies that perspective exactly (world units = CSS px, origin = the CSS perspective-origin),
// so the HTML sits on the lid without being drawn into a texture.
export const PERSP = 4000, TILT = 8, BZ = 12, CHIN = 22 // keep in step with .mb / .mb-screen in services-studio.css

const rr = (w: number, h: number, r: number, x = -w / 2, y = -h / 2) => {
  const s = new THREE.Shape()
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false)
  s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false)
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false)
  s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false)
  return s
}
const slab = (s: THREE.Shape, depth: number, bevel = 1.4) => new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: true, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 4, curveSegments: 20 })

export function mountMac3D(canvas: HTMLCanvasElement) {
  const mb = canvas.parentElement!, screen = mb.querySelector<HTMLElement>('.mb-screen')!
  const r = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true })
  r.toneMapping = THREE.NeutralToneMapping
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera()
  const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture; pm.dispose()
  const sun = new THREE.DirectionalLight(0xffffff, 1.4); sun.position.set(-500, 900, 1200); scene.add(sun)

  const alu = new THREE.MeshPhysicalMaterial({ color: 0xd3d5da, metalness: 1, roughness: 0.36, envMapIntensity: 1.1 })
  const glass = new THREE.MeshStandardMaterial({ color: 0x070708, roughness: 0.65, envMapIntensity: 0.12 })
  const well = new THREE.MeshStandardMaterial({ color: 0x0b0b0d, roughness: 0.7 })
  const cap = new THREE.MeshPhysicalMaterial({ color: 0x1a1b1f, roughness: 0.5, clearcoat: 0.4, clearcoatRoughness: 0.5, envMapIntensity: 0.8 })
  const pad = new THREE.MeshPhysicalMaterial({ color: 0xc6c8ce, metalness: 1, roughness: 0.26, envMapIntensity: 1.1 })

  const mac = new THREE.Group(); scene.add(mac)
  let keys: THREE.InstancedMesh | null = null, keyAt: THREE.Matrix4[] = [], raf = 0
  const down = new Map<number, number>() // key index -> time it went down
  const m4 = new THREE.Matrix4()

  const build = (sw: number, sh: number) => {
    mac.traverse(o => { const g = (o as THREE.Mesh).geometry; g?.dispose() }); mac.clear()
    const W = sw + BZ * 2, H = sh + BZ + CHIN, D = Math.round(H * 0.98), T = 14
    // Lid: hinged at its bottom edge, leaning back by the same angle as the HTML screen.
    const lid = new THREE.Group(); lid.rotation.x = -THREE.MathUtils.degToRad(TILT); mac.add(lid)
    const back = new THREE.Mesh(slab(rr(W, H, 20, -W / 2, 0), 7), alu); back.position.z = -9.6; lid.add(back)
    const face = new THREE.Mesh(new THREE.ShapeGeometry(rr(W - 3, H - 3, 19, -W / 2 + 1.5, 1.5), 20), glass); face.position.z = 0.2; lid.add(face)
    const hinge = new THREE.Mesh(new THREE.CylinderGeometry(7, 7, W * 0.7, 24), cap); hinge.rotation.z = Math.PI / 2; hinge.position.set(0, 1, -2); mac.add(hinge)
    // Deck: lies flat towards the camera. In this group x = across, -y = towards the camera, z = up.
    const deck = new THREE.Group(); deck.rotation.x = -Math.PI / 2; mac.add(deck)
    const body = new THREE.Mesh(slab(rr(W, D, 22, -W / 2, -D + 8), T - 2.8), alu); body.position.z = -T + 1.4; deck.add(body)
    const flat = (w: number, d: number, rad: number, z0: number, mat: THREE.Material, up = 0.3) => { const m = new THREE.Mesh(new THREE.ShapeGeometry(rr(w, d, rad), 12), mat); m.position.set(0, -(z0 + d / 2), up); deck.add(m); return m }
    const kw = W * 0.8, kd = D * 0.47, k0 = D * 0.07
    flat(kw, kd, 10, k0, well)
    flat(W * 0.36 + 3, D * 0.33 + 3, 12, k0 + kd + D * 0.045 - 1.5, well, 0.2)
    flat(W * 0.36, D * 0.33, 11, k0 + kd + D * 0.045, pad, 0.4)
    // Keys: five rows of 14, then a bottom row with the space bar.
    const gap = 8, inset = 10, u = (kw - inset * 2 - gap * 13) / 14, rh = (kd - inset * 2 - gap * 5) / 6
    const rows: number[][] = [...Array.from({ length: 5 }, () => Array(14).fill(u)), [u, u, u, u * 1.3, 0, u * 1.3, u, u, u]]
    rows[5][4] = kw - inset * 2 - gap * 8 - rows[5].reduce((a, b) => a + b, 0)
    keyAt = []
    rows.forEach((row, j) => { let x = -kw / 2 + inset; row.forEach(w => { keyAt.push(new THREE.Matrix4().compose(new THREE.Vector3(x + w / 2, -(k0 + inset + j * (rh + gap) + rh / 2), 2), new THREE.Quaternion(), new THREE.Vector3(w, rh, 3.4))); x += w + gap }) })
    keys = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), cap, keyAt.length)
    keyAt.forEach((m, i) => keys!.setMatrixAt(i, m)); deck.add(keys)
    // One soft shadow on the floor under the deck.
    const c = document.createElement('canvas'); c.width = c.height = 128
    const g = c.getContext('2d')!, gr = g.createRadialGradient(64, 64, 8, 64, 64, 64)
    gr.addColorStop(0, 'rgba(20,16,50,.42)'); gr.addColorStop(0.55, 'rgba(20,16,50,.16)'); gr.addColorStop(1, 'rgba(20,16,50,0)')
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128)
    const sh2 = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.22, D * 1.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }))
    sh2.position.set(0, -D * 0.52, -T - 1); deck.add(sh2)
  }

  const draw = () => r.render(scene, cam)
  let size = ''
  const layout = () => {
    const cv = canvas.getBoundingClientRect(), box = mb.getBoundingClientRect()
    if (!cv.width) return
    const W = cv.width, H = cv.height, [ox, oy] = getComputedStyle(mb).perspectiveOrigin.split(' ').map(parseFloat), px = box.left - cv.left + ox, py = box.top - cv.top + oy
    r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.setSize(W, H, false)
    // The camera sits at the CSS perspective-origin, PERSP px in front of the page; the canvas is a window cut out of a view twice its size.
    cam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / PERSP)); cam.aspect = W / H; cam.near = 100; cam.far = PERSP * 3
    cam.position.set(0, 0, PERSP); cam.setViewOffset(W * 2, H * 2, W - px, H - py, W, H); cam.updateProjectionMatrix()
    const sw = screen.offsetWidth, sh = screen.offsetHeight
    if (size !== `${sw}x${sh}`) { size = `${sw}x${sh}`; build(sw, sh) }
    mac.position.set(screen.offsetLeft + sw / 2 - ox, -(screen.offsetTop + sh + CHIN - oy), 0)
    draw()
  }
  // A key dips each time Glint types a character.
  const tick = (now: number) => {
    raf = 0
    for (const [i, t0] of down) {
      const up = now - t0 > 120
      keys!.setMatrixAt(i, up ? keyAt[i] : m4.copy(keyAt[i]).setPosition(keyAt[i].elements[12], keyAt[i].elements[13], 0.4))
      if (up) down.delete(i)
    }
    keys!.instanceMatrix.needsUpdate = true; draw()
    if (down.size) raf = requestAnimationFrame(tick)
  }
  const onKey = () => { if (!keys || !canvas.clientWidth) return; down.set(Math.floor(Math.random() * keyAt.length), performance.now()); raf ||= requestAnimationFrame(tick) }
  const ro = new ResizeObserver(layout); ro.observe(mb); ro.observe(screen)
  addEventListener('glint-key', onKey)
  layout()
  return () => { ro.disconnect(); removeEventListener('glint-key', onKey); cancelAnimationFrame(raf); mac.traverse(o => { (o as THREE.Mesh).geometry?.dispose() }); scene.environment?.dispose(); r.dispose() }
}
