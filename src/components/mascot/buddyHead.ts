import { voiceMouth } from './voice.ts'
import * as THREE from 'three'
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

/**
 * The guide's 3D head (user, 20 Dec 2026: "reproduce Buddy as it is first"). Sizes, springs and timings follow
 * adamperlis.com's Buddy as measured in buddy-study.md; the code is ours. A chrome ellipsoid that reflects the
 * live liquid-metal shader, bead eyes with clipping-plane lids, a smile, and outfits parented to the head,
 * so they turn and tilt with it. Tap → one full turn in 950 ms, the outfit swapping at the half-turn.
 */
export type Outfit = 'none' | 'dapper' | 'cool' | 'build' | 'artist' | 'royal' | 'cosy' | 'wizard' | 'party' | 'egg' | 'hoodie'
/** A soft gradient skin instead of the chrome (user, 20 Dec: "not a big fan" of the colour split). Colours run top →
 * middle → bottom along `angle` (radians from straight up), lit softly, with an optional tinted rim and a gloss spot. */
export type Finish = { top: string; mid: string; bot: string; rim?: string; rimAmt?: number; gloss?: number; angle?: number; shade?: number; velvet?: number }
export interface Head {
  readonly outfit: Outfit
  /** Turns once and changes clothes at the half-turn; returns the spin's length in ms. */
  spin(to: Outfit): number
  poke(): void
  /** Faceless (eyes and smile hidden) until wake(): he is born a plain orb and his face appears on him. */
  sleep(): void
  /** Render resolution, 0..1 of full: small in his seat (the canvas is drawn at the big size and scaled down). */
  detail(k: number): void
  /** The face appears: the eyes open and the smile grows, on their springs. */
  wake(): void
  hop(): void
  /** One spoken word: the mouth opens and closes. */
  word(): void
  setTalking(on: boolean): void
  /** A face for a while: wink, happy, skeptic, starry, angry. */
  express(name: keyof typeof FACES, ms?: number): void
  /** Looks aside (−1 left … 1 right) for a moment. */
  glance(x: number, ms: number): void
  /** Temper, 0 (calm lilac) to 1 (hot red); eases back on its own spring. */
  setHeat(n: number): void
  /** A shake; strength 1 is a shudder, 2 is furious (wider, faster, longer, and he bounces). */
  shake(strength?: number): void
  /** Moves a head built ahead of time (prewarmHead) into its seat and starts it. */
  attach(host: HTMLElement): void
  /** Stops drawing while he's out of sight (kept, not disposed: a WebGL teardown blocks the page). */
  pause(on: boolean): void
  dispose(): void
}

type Spring = { v: number; vel: number; t: number; k: number; d: number }
const spring = (v = 0, k = 120, d = 14): Spring => ({ v, vel: 0, t: v, k, d })
const step = (s: Spring, dt: number) => {
  s.vel += ((s.t - s.v) * s.k - s.vel * s.d) * dt
  s.v += s.vel * dt
  return s.v
}
const clamp = THREE.MathUtils.clamp
const TAU = Math.PI * 2
const SPIN_MS = 950
// The head (user, 20 Dec, after Behance's Solace): a puffy flower, a cushion-thick round with eight soft lobes,
// still in the lilac chrome. A squashed sphere, pinched in toward its axis between the lobes.
const HEAD: [number, number, number] = [1.12, 1.1, 0.86] // radii before the lobes
const LOBES = 8
const VALLEY = 0.13 // how far the valleys between lobes dip in
/** Pulls a point toward the front-to-back axis between lobes: rounded lobes, soft valleys. The pull fades toward the
 * middle of the face and the back, so the lobes live on the rim and the face stays one smooth cushion. */
function lobe(v: THREE.Vector3) {
  const rim = (1 - Math.min(1, (v.z / HEAD[2]) ** 2)) ** 1.6
  const f = 1 - VALLEY * rim * (1 - Math.abs(Math.cos((LOBES / 2) * Math.atan2(v.y, v.x)))) ** 1.4
  v.x *= f
  v.y *= f
  return v
}
const EYE = 0.175
const INK = 0x0b0b0d

/** A point on the head's front surface, and the way out of it there. */
function surface(x: number, y: number) {
  const [a, b, c] = HEAD
  const z = c * Math.sqrt(Math.max(0, 1 - (x / a) ** 2 - (y / b) ** 2))
  return { p: lobe(new THREE.Vector3(x, y, z)), n: new THREE.Vector3(x / (a * a), y / (b * b), z / (c * c)).normalize() }
}
const facing = (o: THREE.Object3D, n: THREE.Vector3) => o.lookAt(o.position.clone().add(n))

const MOODS = {
  idle: { lid: 1, tilt: 0.05, pitch: -0.18, look: [0, 0.3], pace: 1.25 },
  talking: { lid: 1, tilt: 0.03, pitch: -0.16, look: [0, 0.3], pace: 1.35 },
}
type Face = { closed?: [boolean, boolean]; lids?: [number, number]; brow?: number; smile?: number; tilt?: number; pitch?: number; big?: number; glint?: number }
const FACES: Record<string, Face> = {
  wink: { closed: [false, true], smile: 1.18, tilt: 0.1 },
  happy: { closed: [true, true], smile: 1.3, tilt: 0.09 },
  skeptic: { lids: [1, 0.02], smile: 0.72, tilt: -0.17 },
  starry: { big: 1.2, glint: 1.75, pitch: -0.1 },
  surprised: { big: 1.24, pitch: -0.12 },
  // Lids slant down toward the nose: a frown without brows.
  angry: { lids: [0.5, 0.5], brow: 0.75, smile: 0.55, pitch: 0.08, big: 0.92 },
}

/**
 * Builds the head and compiles its shaders off the main thread while the intro types, so the hatch doesn't freeze
 * on shader compiling (~0.7 s on Windows) and mesh building. The guide then takes it with takeWarmHead().
 */
let warm: Head | null = null
export function prewarmHead(reduced: boolean, finish?: Finish) {
  warm ??= mountHead(null, () => null, reduced, finish)
}
export function takeWarmHead(): Head | null {
  const head = warm
  warm = null
  return head
}

export function mountHead(seat: HTMLElement | null, env: () => HTMLCanvasElement | null | undefined, reduced: boolean, finish?: Finish): Head {
  let host = seat ?? document.createElement('div')
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.localClippingEnabled = true
  Object.assign(renderer.domElement.style, { width: '100%', height: '100%', display: 'block' })
  const scene = new THREE.Scene()
  // Real light, as the poha bowl has (user, 20 Dec: "it feels 2D with lights"): a studio room for every physical part.
  renderer.toneMapping = THREE.ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.05
  {
    const pmrem = new THREE.PMREMGenerator(renderer)
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture
    pmrem.dispose()
  }
  const camera = new THREE.PerspectiveCamera(28, 1, 0.1, 50)
  camera.position.set(0, 0, 6.2)

  // The chrome reflects a 2:1 world: the liquid-metal shader on the left, its mirror on the right.
  const world = document.createElement('canvas')
  world.width = 1024
  world.height = 512
  const wctx = world.getContext('2d')!
  const sky = wctx.createLinearGradient(0, 0, 0, 512)
  sky.addColorStop(0, '#ffffff')
  sky.addColorStop(0.5, '#9aa0aa')
  sky.addColorStop(1, '#f2f3f6')
  wctx.fillStyle = sky
  wctx.fillRect(0, 0, 1024, 512)
  const worldTex = new THREE.CanvasTexture(world)
  worldTex.colorSpace = THREE.SRGBColorSpace
  let chrome = new THREE.ShaderMaterial({
    uniforms: { world: { value: worldTex }, lift: { value: 0.2 }, heat: { value: 0 } },
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vPos = wp.xyz;
        vNormal = normalize(mat3(transpose(inverse(modelMatrix))) * normal); // parts are scaled unevenly
        gl_Position = projectionMatrix * viewMatrix * wp;
      }`,
    fragmentShader: `
      uniform sampler2D world;
      uniform float lift;
      uniform float heat;
      varying vec3 vNormal;
      varying vec3 vPos;
      void main() {
        vec3 n = normalize(vNormal);
        vec3 v = normalize(vPos - cameraPosition);
        vec3 r = reflect(v, n);
        vec2 uv = vec2(atan(r.z, r.x) * 0.15915494 + 0.5, asin(clamp(r.y, -1.0, 1.0)) * 0.31830989 + 0.5);
        vec3 col = texture2D(world, uv).rgb;
        col *= 0.9 + 0.1 * pow(max(dot(n, -v), 0.0), 0.6); // a little shade toward the rim
        col = col * (1.0 - lift) + lift; // darks lifted: bright chrome, not gunmetal
        col = mix(col, col * vec3(1.0, 0.2, 0.22) + vec3(0.26, 0.02, 0.03), heat); // flushed with temper
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }`,
  })
  /** The soft gradient skin; also paints coloured outfit parts, so hats are lit the same way he is. */
  const vertexShader = chrome.vertexShader
  const gradient = (finish: Finish) => {
    const c = (hex: string) => new THREE.Color(hex)
    const a = finish.angle ?? 0
    return new THREE.ShaderMaterial({
      uniforms: {
        heat: { value: 0 },
        cTop: { value: c(finish.top) },
        cMid: { value: c(finish.mid) },
        cBot: { value: c(finish.bot) },
        cRim: { value: c(finish.rim ?? '#ffffff') },
        rimAmt: { value: finish.rimAmt ?? 0.35 },
        gloss: { value: finish.gloss ?? 0.5 },
        shade: { value: finish.shade ?? 0.14 },
        velvet: { value: finish.velvet ?? 0 },
        dir: { value: new THREE.Vector3(Math.sin(a), Math.cos(a), 0.35).normalize() },
      },
      vertexShader,
      fragmentShader: `
        uniform float heat, rimAmt, gloss, shade, velvet;
        uniform vec3 cTop, cMid, cBot, cRim, dir;
        varying vec3 vNormal;
        varying vec3 vPos;
        void main() {
          vec3 n = normalize(vNormal);
          vec3 v = normalize(vPos - cameraPosition);
          float t = clamp(dot(n, dir) * 0.5 + 0.5, 0.0, 1.0);
          vec3 col = t > 0.5 ? mix(cMid, cTop, smoothstep(0.5, 1.0, t)) : mix(cBot, cMid, smoothstep(0.0, 0.5, t));
          vec3 L = normalize(vec3(-0.45, 0.8, 0.9));
          col *= 1.0 - shade + shade * max(dot(n, L), 0.0); // soft light from the top left
          float fres = pow(1.0 - max(dot(n, -v), 0.0), 2.4);
          col = mix(col, cRim, fres * rimAmt);
          col += gloss * 0.55 * pow(max(dot(n, normalize(L - v)), 0.0), 36.0); // one soft gloss spot
          // Velvet (Blender pick C, 20 Dec): a wide soft sheen at the grazing edges, a faint fibre grain, no hard spot.
          float sheen = pow(1.0 - max(dot(n, -v), 0.0), 1.3);
          float grain = fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
          col = mix(col, mix(col * 0.94, col + vec3(0.2, 0.18, 0.22) * sheen + 0.012 * grain, 1.0), velvet);
          col = mix(col, col * vec3(1.0, 0.25, 0.27) + vec3(0.3, 0.02, 0.04), heat);
          gl_FragColor = vec4(col, 1.0);
          #include <colorspace_fragment>
        }`,
    })
  }
  /** A single colour, shaded: lighter on top, deeper below. */
  const paint = (hex: string, gloss = 0.35) => {
    const base = new THREE.Color(hex)
    return gradient({ top: '#' + base.clone().lerp(new THREE.Color('#ffffff'), 0.35).getHexString(), mid: hex, bot: '#' + base.clone().multiplyScalar(0.72).getHexString(), rimAmt: 0.18, gloss, shade: 0.2 })
  }
  if (finish) {
    chrome.dispose()
    chrome = gradient(finish)
  }
  // Glossy lacquer ink: eyes, smile, hat; it catches the room's lights like the Blender render.
  const ink = new THREE.MeshPhysicalMaterial({ color: INK, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.06 })

  // root: bob, hop, squash · head: turn, nod, tilt, spin · face: the eyes' gaze
  const root = new THREE.Group()
  const head = new THREE.Group()
  const face = new THREE.Group()
  scene.add(root)
  root.add(head)
  const skullShape = new THREE.SphereGeometry(1, 160, 96)
  {
    const pos = skullShape.attributes.position
    const v = new THREE.Vector3()
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).multiply(new THREE.Vector3(...HEAD))
      lobe(v)
      pos.setXYZ(i, v.x, v.y, v.z)
    }
  }
  // Weld the sphere's seam first, or its normals split and draw a line down his side.
  skullShape.deleteAttribute('normal')
  skullShape.deleteAttribute('uv')
  const skullMesh = mergeVertices(skullShape, 1e-4)
  skullMesh.computeVertexNormals()
  skullShape.dispose()
  // The velvet skin (Blender pick C): a physical material with sheen, its pastel gradient painted into the vertices.
  const velvet = finish?.velvet
    ? new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.82, sheen: 1, sheenRoughness: 0.32, sheenColor: new THREE.Color('#f6dcff'), envMapIntensity: 0.62 })
    : null
  const paintSkin = (geo: THREE.BufferGeometry) => {
    if (!finish) return
    const a = finish.angle ?? 0
    const dir = new THREE.Vector3(Math.sin(a), Math.cos(a), 0.35).normalize()
    const [top, mid, bot] = [finish.top, finish.mid, finish.bot].map((h) => new THREE.Color(h))
    const n = geo.attributes.normal
    const col = new Float32Array(n.count * 3)
    const v = new THREE.Vector3()
    const c = new THREE.Color()
    for (let i = 0; i < n.count; i++) {
      const t = THREE.MathUtils.clamp(v.fromBufferAttribute(n, i).dot(dir) * 0.5 + 0.5, 0, 1)
      if (t > 0.5) c.copy(mid).lerp(top, THREE.MathUtils.smoothstep(t, 0.5, 1))
      else c.copy(bot).lerp(mid, THREE.MathUtils.smoothstep(t, 0, 0.5))
      c.toArray(col, i * 3)
    }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3))
  }
  if (velvet) paintSkin(skullMesh)
  const skull = new THREE.Mesh(skullMesh, velvet ?? chrome)
  head.add(skull, face)

  // Eyes: glossy beads in the surface; a clipping plane is the lid.
  const lidPlane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0)
  const eyes = [-0.36, 0.36].map((x) => {
    const { p, n } = surface(x, -0.28)
    const socket = new THREE.Group()
    socket.position.copy(p.multiplyScalar(0.985))
    facing(socket, n)
    socket.scale.set(1, 1.36, 0.5)
    const plane = new THREE.Plane()
    const ball = new THREE.Group()
    const white = new THREE.MeshBasicMaterial({ color: 0xffffff, clippingPlanes: [plane] })
    const bead = new THREE.Mesh(new THREE.SphereGeometry(EYE, 32, 24), new THREE.MeshPhysicalMaterial({ color: INK, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.04, clippingPlanes: [plane] }))
    const glint = new THREE.Mesh(new THREE.SphereGeometry(EYE * 0.34, 16, 12), white)
    glint.position.set(EYE * 0.3, EYE * 0.34, EYE * 0.86)
    const sparkle = new THREE.Mesh(new THREE.SphereGeometry(EYE * 0.14, 12, 8), white)
    sparkle.position.set(-0.0525, -0.063, EYE * 0.9)
    ball.add(bead, glint, sparkle)
    socket.add(ball)
    face.add(socket)
    return { socket, ball, plane, glint, sparkle }
  })

  // Mouth: a smile arc; while talking, a small open mouth (and a tongue when wide).
  const mouthAt = surface(0, -0.56)
  const mouth = new THREE.Group()
  mouth.position.copy(mouthAt.p.multiplyScalar(1.004))
  facing(mouth, mouthAt.n)
  face.add(mouth)
  const ARC = Math.PI * 0.8
  const smile = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.036, 12, 32, ARC), ink)
  smile.rotation.z = (3 * Math.PI) / 2 - ARC / 2
  smile.position.y = 0.1
  const OPEN = 0.12
  const open = new THREE.Mesh(new THREE.SphereGeometry(OPEN, 32, 20), ink)
  const tongue = new THREE.Mesh(new THREE.SphereGeometry(OPEN, 24, 16), new THREE.MeshBasicMaterial({ color: 0xc44f5f }))
  open.visible = tongue.visible = false
  mouth.add(smile, open, tongue)

  // Outfits, parented to the head so they turn with it.
  const topHat = () => {
    const hat = new THREE.Group()
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.4, 0.38, 40), ink)
    crown.position.y = 0.21
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.407, 0.407, 0.09, 40), chrome)
    band.position.y = 0.08
    hat.add(crown, band, new THREE.Mesh(new THREE.CylinderGeometry(0.66, 0.66, 0.045, 48), ink))
    return hat
  }
  const dapper = new THREE.Group()
  {
    const hat = topHat()
    hat.position.y = 1.0
    hat.rotation.z = -0.1
    const tie = new THREE.Group()
    const wing = new THREE.ConeGeometry(0.15, 0.3, 4)
    const left = new THREE.Mesh(wing, ink)
    left.rotation.z = -Math.PI / 2
    left.position.x = -0.15
    const right = new THREE.Mesh(wing, ink)
    right.rotation.z = Math.PI / 2
    right.position.x = 0.15
    tie.add(left, right, new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), ink))
    tie.position.set(0, -1.12, 0.3)
    dapper.add(hat, tie)
  }
  const shades = new THREE.Group()
  const phones = new THREE.Group()
  {
    const lens = new THREE.MeshBasicMaterial({ color: 0x141416 })
    const shine = new THREE.MeshBasicMaterial({ color: 0x55595e })
    for (const x of [-0.37, 0.37]) {
      const { p, n } = surface(x, -0.27)
      const disc = new THREE.Mesh(new THREE.CircleGeometry(0.27, 40), lens)
      disc.position.copy(p).add(n.clone().multiplyScalar(0.1))
      facing(disc, n)
      const glint = new THREE.Mesh(new THREE.CircleGeometry(0.065, 20), shine)
      glint.position.set(0.09, 0.1, 0.005)
      disc.add(glint)
      shades.add(disc)
    }
    const bridge = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.04, 0.04), lens)
    bridge.position.copy(surface(0, -0.2).p).add(new THREE.Vector3(0, 0, 0.1))
    shades.add(bridge)
    const band = new THREE.Mesh(new THREE.TorusGeometry(1, 0.055, 12, 64, Math.PI), ink)
    band.scale.set(1.2, 1.2, 1)
    phones.add(band)
    for (const side of [-1, 1]) {
      const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.3, 0.3, 0.22, 36), chrome)
      cup.rotation.z = Math.PI / 2
      cup.position.x = side * 1.17
      phones.add(cup)
    }
  }
  const hardHat = new THREE.Group()
  {
    const yellow = paint('#f2c130')
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.95, 40, 20, 0, TAU, 0, Math.PI / 2), yellow)
    dome.scale.set(1.04, 0.78, 0.98)
    const ridge = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 1.5), paint('#e0af1c'))
    ridge.position.y = 0.72
    hardHat.add(dome, new THREE.Mesh(new THREE.CylinderGeometry(1.12, 1.12, 0.045, 48), yellow), ridge)
    hardHat.position.y = 0.4
    hardHat.scale.setScalar(0.88)
    hardHat.rotation.z = 0.06
  }
  // More wardrobe (user, 20 Dec: "just like the hat, glasses, tuxedo, can we add more things").
  const beret = new THREE.Group() // the designer's
  {
    const red = paint('#e0475b')
    const cap = new THREE.Mesh(new THREE.SphereGeometry(0.66, 40, 24), red)
    cap.scale.set(1, 0.3, 1)
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.05, 0.12, 12), red)
    stem.position.y = 0.22
    beret.add(cap, stem)
    beret.position.set(-0.14, 0.92, 0)
    beret.rotation.z = 0.32
  }
  const crown = new THREE.Group()
  {
    const gold = paint('#f4c64a', 0.8)
    const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.48, 0.22, 40, 1, true), gold)
    crown.add(ring)
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * TAU
      const spike = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.24, 16), gold)
      spike.position.set(Math.sin(a) * 0.44, 0.22, Math.cos(a) * 0.44)
      const gem = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 8), paint(i % 2 ? '#ff7aa8' : '#8fb8ff', 0.9))
      gem.position.set(Math.sin(a) * 0.475, 0.02, Math.cos(a) * 0.475)
      crown.add(spike, gem)
    }
    crown.position.y = 1.0
    crown.scale.setScalar(0.85)
    crown.rotation.z = -0.12
  }
  const beanie = new THREE.Group()
  {
    const knit = paint('#ff9fb4')
    const dome = new THREE.Mesh(new THREE.SphereGeometry(0.92, 40, 20, 0, TAU, 0, Math.PI / 2), knit)
    dome.scale.set(1.08, 0.82, 0.98)
    const cuff = new THREE.Mesh(new THREE.TorusGeometry(0.97, 0.11, 14, 56), paint('#fff4f6'))
    cuff.rotation.x = Math.PI / 2
    cuff.scale.set(1.08, 0.98, 1)
    const pom = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), paint('#fff4f6'))
    pom.position.y = 0.82
    beanie.add(dome, cuff, pom)
    beanie.position.y = 0.36
    beanie.rotation.z = 0.08
  }
  const wizard = new THREE.Group()
  {
    const violet = paint('#6b5bd6')
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.1, 40), violet)
    cone.position.y = 0.55
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.86, 0.86, 0.045, 48), violet)
    const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.1), paint('#ffe27a', 0.9))
    star.position.set(0.16, 0.5, 0.36)
    wizard.add(cone, brim, star)
    wizard.position.y = 0.84
    wizard.scale.setScalar(0.78)
    wizard.rotation.z = -0.18
  }
  const party = new THREE.Group()
  {
    const cone = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.78, 32), paint('#ffd23f'))
    cone.position.y = 0.39
    const pom = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), paint('#ff6b9a'))
    pom.position.y = 0.8
    party.add(cone, pom)
    party.position.set(0.3, 0.84, 0)
    party.scale.setScalar(0.85)
    party.rotation.z = -0.32
  }
  // The Easter egg, earned by pestering him: he wears the cracked top of a painted egg (zigzag rim), so he IS the egg.
  const egg = new THREE.Group()
  {
    const H = 1.15
    const r = (y: number) => 0.95 * Math.sqrt(Math.max(0, 1 - (y / H) ** 2)) * (1 - 0.12 * (y / H))
    const profile = Array.from({ length: 18 }, (_, i) => {
      const y = 0.2 + (i / 17) * (H - 0.2)
      return new THREE.Vector2(i === 17 ? 0 : r(y), y)
    })
    profile.unshift(new THREE.Vector2(r(0), 0))
    const shellGeo = new THREE.LatheGeometry(profile, 64)
    const pos = shellGeo.attributes.position
    for (let i = 0; i < pos.count; i++) {
      if (pos.getY(i) > 0.01) continue
      const a = Math.atan2(pos.getZ(i), pos.getX(i)) / TAU + 0.5
      pos.setY(i, 0.26 * Math.abs(((a * 8) % 1) * 2 - 1)) // the cracked rim's teeth
    }
    shellGeo.computeVertexNormals()
    const shellMat = paint('#ffd9e6', 0.5)
    shellMat.side = THREE.DoubleSide
    const shell = new THREE.Mesh(shellGeo, shellMat)
    const band = (y: number, hex: string) => {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(r(y) + 0.012, 0.045, 10, 64), paint(hex))
      ring.rotation.x = Math.PI / 2
      ring.position.y = y
      return ring
    }
    const dot = (a: number, y: number, hex: string) => {
      const d = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), paint(hex))
      d.position.set(Math.cos(a) * r(y), y, Math.sin(a) * r(y))
      d.scale.set(1, 1, 0.45).multiplyScalar(1)
      d.lookAt(0, y, 0)
      return d
    }
    egg.add(shell, band(0.5, '#a98bff'), band(0.84, '#7fdcc0'))
    for (let k = 0; k < 7; k++) egg.add(dot((k / 7) * TAU + 0.3, 0.67, k % 2 ? '#ffd23f' : '#ff7aa2'))
    egg.position.y = 0.2
    egg.scale.setScalar(1.18)
    egg.rotation.z = 0.2
  }
  // The freelancer's hoodie (Studio page, 22 Dec): a soft hood round the head, open at the face, a rolled edge and
  // two drawstrings, in his own lilac with pink cords. Not in the home page's cycle (OUTFITS).
  const hoodie = new THREE.Group()
  {
    // A shell round the head with a round opening facing forward, tipped down so the hood comes over his forehead,
    // a darker lining, a rolled rim, and cords from eyelets at the rim's two ends (user, 22 Dec: charcoal; no collar).
    // the user's pick: version B (closed chin, seam), sky blue with deeper blue cords
    const V = { R: 1.3, open: 0.9, tilt: 0.5, neck: 0, y: 0.06, z: -0.3, peak: 1.06, rimT: 0.13, seam: true, shadow: true, color: '#a7d8f5', rimK: 1.06, cord: '#2f8bc0', cordA: 0.98, wrinkle: 0.07, rimColor: '' }
    const HOOD = new THREE.Color(V.color)
    const tone = (k: number) => '#' + (k > 1 ? HOOD.clone().lerp(new THREE.Color('#fff'), k - 1) : HOOD.clone().multiplyScalar(k)).getHexString()
    // Flat and dark: the lit gradient caught a rim light on the inside and showed as a pale patch under his chin.
    const lining = new THREE.MeshBasicMaterial({ color: tone(0.42), side: THREE.BackSide })
    const shell = new THREE.Group()
    shell.rotation.x = Math.PI / 2 + V.tilt // the sphere's +y pole (the opening) now faces +z; its local -z is up
    const hoodGeo = new THREE.SphereGeometry(V.R, 128, 72, Math.PI / 2 + V.neck, TAU - 2 * V.neck, V.open, Math.PI - V.open) // closed at the back: the gap under his chin showed the page through it
    {
      // Fabric, not a ball (user, 22 Dec: "wrinkle"): gathers fanning out from the rim where the cord pulls it in,
      // fading by a third of the way back, plus a few loose folds over the crown.
      const pos = hoodGeo.attributes.position, v = new THREE.Vector3()
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i)
        const th = Math.acos(THREE.MathUtils.clamp(v.y / V.R, -1, 1)), ph = Math.atan2(v.z, -v.x)
        // Smooth cloth, not lumps (user, 22 Dec): soft pleats only near the rim, and two broad gentle folds behind.
        const near = THREE.MathUtils.smoothstep(V.open + 0.75 - th, 0, 0.75)
        const gather = near * (0.5 + 0.5 * Math.cos(ph * 10)) ** 2
        const folds = (1 - near) * 0.45 * (0.5 + 0.5 * Math.sin(ph * 2 + th * 1.4)) ** 2
        v.multiplyScalar(1 + (V.wrinkle * (gather + folds)) / V.R)
        pos.setXYZ(i, v.x, v.y, v.z)
      }
      hoodGeo.computeVertexNormals()
    }
    shell.add(new THREE.Mesh(hoodGeo, paint(tone(1))), new THREE.Mesh(hoodGeo, lining))
    if (V.seam) {
      // The centre seam, over the top from the brow to the back.
      const pts = Array.from({ length: 16 }, (_, i) => {
        const th = V.open + 0.05 + (i / 15) * (Math.PI - V.open - 0.5)
        return new THREE.Vector3(0, V.R * 1.006 * Math.cos(th), -V.R * 1.006 * Math.sin(th))
      })
      shell.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 48, 0.022, 8), paint(tone(0.7), 0.1)))
    }
    const rho = V.R * Math.sin(V.open), cut = V.R * Math.cos(V.open)
    // The rolled edge: an arc from one side of the chin, over the brow, to the other.
    const rimTilt = new THREE.Group()
    rimTilt.position.set(0, -Math.sin(V.tilt) * cut, Math.cos(V.tilt) * cut)
    rimTilt.rotation.x = V.tilt
    const rim = new THREE.Mesh(new THREE.TorusGeometry(rho, V.rimT, 16, 72, TAU - 2 * V.neck), paint(V.rimColor || tone(V.rimK)))
    rim.rotation.z = -Math.PI / 2 + V.neck
    rimTilt.add(rim)
    if (V.shadow) {
      // The hood's shadow on his face: dark at the rim, gone a third of the way in, so the face sits inside it.
      const ring = new THREE.RingGeometry(rho * 0.62, rho, 72, 4)
      const pos = ring.attributes.position, col = new Float32Array(pos.count * 4)
      for (let i = 0; i < pos.count; i++) {
        const t = (Math.hypot(pos.getX(i), pos.getY(i)) - rho * 0.62) / (rho * 0.38)
        col.set([0.1, 0.09, 0.16, 0.55 * t * t], i * 4)
      }
      ring.setAttribute('color', new THREE.BufferAttribute(col, 4))
      const shade = new THREE.Mesh(ring, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false }))
      shade.position.z = -0.06
      rimTilt.add(shade)
    }
    // The drawstrings: out of eyelets low on the opening (the chin corners), falling in a soft curve in front of him.
    const cord = paint(V.cord, 0.2)
    for (const side of [-1, 1]) {
      const x = side * rho * Math.sin(V.cordA), y = -rho * Math.cos(V.cordA)
      const eyelet = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.017, 8, 20), chrome)
      eyelet.position.set(x, y, V.rimT * 0.95)
      const hang = new THREE.Group() // hangs straight down in head space, whatever the hood's tilt
      hang.position.copy(eyelet.position)
      hang.rotation.x = -V.tilt
      const path = new THREE.CatmullRomCurve3([
        new THREE.Vector3(0, 0, 0.02),
        new THREE.Vector3(side * 0.03, -0.1, 0.07),
        new THREE.Vector3(side * 0.008, -0.2, 0.08),
        new THREE.Vector3(side * 0.025, -0.28, 0.07),
      ])
      const string = new THREE.Mesh(new THREE.TubeGeometry(path, 24, 0.03, 10), cord)
      const tip = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, 0.07, 4, 10), chrome)
      tip.position.copy(path.getPoint(1)).add(new THREE.Vector3(0, -0.06, 0))
      hang.add(string, tip)
      rimTilt.add(eyelet, hang)
    }
    const hood = new THREE.Group()
    hood.add(shell, rimTilt)
    hood.position.set(0, V.y, V.z)
    hood.scale.set(1, V.peak, 1)
    hoodie.add(hood)
  }
  head.add(dapper, shades, phones, hardHat, beret, crown, beanie, wizard, party, egg, hoodie)
  let outfit: Outfit = 'none'
  const dress = (o: Outfit) => {
    outfit = o
    dapper.visible = o === 'dapper'
    shades.visible = phones.visible = o === 'cool'
    hardHat.visible = o === 'build'
    beret.visible = o === 'artist'
    crown.visible = o === 'royal'
    beanie.visible = o === 'cosy'
    wizard.visible = o === 'wizard'
    party.visible = o === 'party'
    egg.visible = o === 'egg'
    hoodie.visible = o === 'hoodie'
  }
  dress('none')

  // Every part moves on a spring.
  const S = {
    lid: spring(1, 120, 15),
    blink: spring(1, 420, 26),
    eyeX: spring(0, 260, 24),
    eyeY: spring(0, 260, 24),
    yaw: spring(0, 46, 11),
    pitch: spring(0, 46, 11),
    tilt: spring(0, 34, 6),
    squash: spring(0, 320, 16),
    lift: spring(0, 120, 10),
    mouth: spring(0, 420, 26),
    lids: [spring(1, 160, 18), spring(1, 160, 18)],
    opens: [spring(1, 420, 26), spring(1, 420, 26)],
    big: spring(1, 220, 14),
    glint: spring(1, 220, 16),
    smile: spring(1, 220, 15),
    heat: spring(0, 10, 6.5), // slow: he cools down over about two seconds
    brow: spring(0, 220, 18),
  }
  let shakeUntil = 0
  let shakeLen = 420
  let shakeAmp = 1
  let mood = MOODS.idle
  let faceNow: Face | null = null
  let faceUntil = 0
  const express = (name: keyof typeof FACES, ms = 1500) => {
    faceNow = FACES[name]
    faceUntil = performance.now() + ms
  }

  const pointer = { x: 0, y: 0, on: false }
  const onMove = (e: PointerEvent) => {
    const r = host.getBoundingClientRect()
    pointer.x = clamp((e.clientX - (r.left + r.width / 2)) / innerWidth * 2, -1, 1)
    pointer.y = clamp((e.clientY - (r.top + r.height * 0.45)) / innerHeight * 2, -1, 1)
    pointer.on = true
  }
  addEventListener('pointermove', onMove, { passive: true })

  let asleep = false
  let squeezeUntil = 0 // a poke shuts his eyes and widens the smile
  let blinkUntil = 0
  let nextBlink = performance.now() + 2500
  let glance = { x: 0, y: 0, until: 0 }
  let tiltExtra = 0
  let tiltUntil = 0
  let squintUntil = 0
  let nextFidget = performance.now() + 5000
  const spinState = { t0: -1, to: 'none' as Outfit, swapped: false }
  let clock = 0
  let last = performance.now()

  const fidget = (now: number) => {
    const r = Math.random()
    if (r < 0.35) glance = { x: (Math.random() - 0.5) * 1.4, y: (Math.random() - 0.4) * 0.6, until: now + 900 + Math.random() * 700 }
    else if (r < 0.6) {
      tiltExtra = (Math.random() < 0.5 ? -1 : 1) * 0.13
      tiltUntil = now + 1400
    } else if (r < 0.75) {
      blinkUntil = now + 120
      setTimeout(() => (blinkUntil = performance.now() + 120), 260) // a double blink
    } else if (r < 0.84) squintUntil = now + 700
    else if (r < 0.93) express('wink', 650)
    else express('skeptic', 1100)
  }

  let wide = 0 // lip spread from the voice track (0 round … 1 spread)
  let small = false // docked: drawn at a fraction of his pixels and at most ~72 times a second
  const frame = () => {
    const now = performance.now()
    // In his 44 px seat a frame every ~14 ms can't be told from every 7 ms; on a 120-144 Hz phone it halves his cost (audit, 23 Dec).
    if (small && now - last < 12) return
    const dt = Math.min((now - last) / 1000, 1 / 30)
    last = now
    clock += dt * mood.pace

    const src = finish ? null : env()
    if (src?.width) {
      wctx.drawImage(src, 0, 0, 512, 512)
      wctx.save()
      wctx.translate(1024, 0)
      wctx.scale(-1, 1)
      wctx.drawImage(src, 0, 0, 512, 512)
      wctx.restore()
      worldTex.needsUpdate = true
    }

    const looking = now < glance.until
    const u = looking ? glance.x : pointer.on ? pointer.x : 0
    const d = looking ? glance.y : pointer.on ? pointer.y * 0.6 : 0
    if (!reduced && !looking && mood === MOODS.idle && now > nextFidget) {
      nextFidget = now + 4000 + Math.random() * 5000
      fidget(now)
    }
    const f = now < faceUntil ? faceNow : null

    S.eyeX.t = clamp(u * 0.09 + mood.look[0] * 0.12, -0.12, 0.12)
    S.eyeY.t = clamp(-d * 0.06 + mood.look[1] * 0.06, -0.09, 0.09)
    face.position.set(step(S.eyeX, dt), step(S.eyeY, dt), 0)

    S.yaw.t = u * 0.42 + mood.look[0]
    S.pitch.t = d * 0.22 + mood.pitch + (f?.pitch ?? 0)
    S.tilt.t = mood.tilt + (f?.tilt ?? 0) + (now < tiltUntil ? tiltExtra : 0) + (reduced ? 0 : Math.sin((clock * TAU) / 6.8 - 0.5) * 0.03) - S.yaw.vel * 0.05

    let turn = 0
    if (spinState.t0 >= 0) {
      const e = Math.min(1, (now - spinState.t0) / SPIN_MS)
      turn = (e < 0.5 ? 4 * e ** 3 : 1 - (-2 * e + 2) ** 3 / 2) * TAU // ease-in-out cubic
      if (e >= 0.5 && !spinState.swapped) {
        spinState.swapped = true
        dress(spinState.to) // his back is to us: change now
      }
      if (e >= 1) spinState.t0 = -1
    }
    head.rotation.set(step(S.pitch, dt), step(S.yaw, dt) + turn, step(S.tilt, dt))
    const shaking = Math.max(0, shakeUntil - now) / shakeLen
    head.position.x = reduced ? 0 : Math.sin(now * (0.075 + 0.03 * shakeAmp)) * 0.05 * shakeAmp * shaking
    head.position.y = reduced ? 0 : Math.abs(Math.sin(now * 0.05)) * 0.03 * (shakeAmp - 1) * shaking
    chrome.uniforms.heat.value = clamp(step(S.heat, dt), 0, 1)
    if (velvet) {
      const h = chrome.uniforms.heat.value
      velvet.color.setRGB(1, 1 - 0.72 * h, 1 - 0.7 * h) // flushed red with temper
      velvet.emissive.setRGB(0.32 * h, 0.02 * h, 0.04 * h)
    }
    chrome.uniformsNeedUpdate = true
    S.brow.t = f?.brow ?? 0
    const brow = step(S.brow, dt)
    // slow circular float: he drifts round a small loop and leans into it, like a top settling
    // in the hoodie: his face holds still and his flower body turns full circles inside the hood
    const hooded = hoodie.visible
    const float = reduced || hooded ? 0 : 1
    const orb = (clock * TAU) / 6
    skull.rotation.z = hooded && !reduced ? (-(now / 1000) * (TAU / 14)) % TAU : 0
    root.position.x = Math.cos(orb) * 0.035 * float
    root.position.y = Math.sin(orb) * 0.026 * float + step(S.lift, dt) * 0.35
    root.rotation.set(Math.sin(orb) * 0.05 * float, 0, -Math.cos(orb) * 0.06 * float)

    if (!reduced && now > nextBlink) {
      blinkUntil = now + 140
      nextBlink = now + 3200 + Math.random() * 2600
    }
    S.blink.t = now < blinkUntil || now < squeezeUntil ? 0.08 : 1
    const blink = step(S.blink, dt)
    S.lid.t = now < squintUntil ? Math.min(mood.lid, 0.15) : mood.lid
    const lid = step(S.lid, dt)
    S.big.t = f?.big ?? 1
    S.glint.t = f?.glint ?? 1
    const big = step(S.big, dt)
    const glint = step(S.glint, dt)
    root.updateMatrixWorld(true)
    eyes.forEach((eye, i) => {
      S.lids[i].t = f?.lids ? Math.min(lid, f.lids[i]) : lid
      S.opens[i].t = f?.closed?.[i] ? 0.08 : 1
      if (asleep) S.opens[i].t = 0
      const shut = Math.min(blink, step(S.opens[i], dt))
      eye.ball.visible = shut > 0.06 // asleep: no eye at all, not a closed line
      eye.ball.scale.set(big, big * Math.max(0.05, shut), big)
      eye.glint.scale.setScalar(glint)
      eye.sparkle.scale.setScalar(glint)
      const slant = (i ? 1 : -1) * brow // the inner corner drops lower
      lidPlane.normal.set(slant, -1, 0).normalize()
      lidPlane.constant = step(S.lids[i], dt) * EYE * lidPlane.normal.length() * -lidPlane.normal.y
      eye.plane.copy(lidPlane).applyMatrix4(eye.socket.matrixWorld)
    })

    // Lip sync: while a voiced line plays, the mouth is its track (already smooth, so no spring bounce on top).
    const said = voiceMouth()
    if (said) {
      S.mouth.v = S.mouth.t = said.open
      S.mouth.vel = 0
    } else S.mouth.t = 0
    wide += ((said?.wide ?? 0) - wide) * (1 - Math.exp(-dt * 25))
    const h = clamp(step(S.mouth, dt), 0, 1)
    smile.visible = h < 0.08
    open.visible = !smile.visible
    const w = 1 + h + wide * 0.6 // s and ee: spread wide and flat; o and a: tall and round
    const tall = 0.25 + h * 2.2 * (1 - wide * 0.5)
    open.scale.set(w, tall, 0.45)
    open.position.y = 0.02 - OPEN * tall * 0.55
    tongue.visible = h > 0.35
    tongue.scale.set(w * 0.6, tall * 0.4, 0.5)
    tongue.position.y = open.position.y - OPEN * tall * 0.5
    S.smile.t = asleep ? 0 : (f?.smile ?? 1)
    const sm = step(S.smile, dt)
    smile.scale.setScalar((now < squeezeUntil ? 1.18 : 1) * Math.max(0.001, sm))
    if (asleep || sm < 0.02) smile.visible = false

    S.squash.t = h * 0.035
    const sq = clamp(step(S.squash, dt), -0.06, 0.06)
    root.scale.set(1 - sq * 0.5, 1 + sq, 1 - sq * 0.5)
    renderer.render(scene, camera)
    // Seen: shaders ready and two real frames painted at full size; the gate's orb hands over only then.
    if (compiled && !announced && host.isConnected && host.clientWidth > 8 && ++painted >= 2) {
      announced = true
      window.dispatchEvent(new Event('mascot:drawn'))
    }
  }
  let compiled = false
  let announced = false
  let painted = 0

  const resize = () => {
    const w = host.clientWidth
    const h = host.clientHeight
    if (!w || !h) return
    renderer.setSize(w, h, false)
    camera.aspect = w / h
    camera.updateProjectionMatrix()
  }
  const sizer = new ResizeObserver(resize)
  // Every part visible once so every shader (hidden outfits too) compiles off the main thread (parallel compile);
  // drawing before that resolves forced a blocking compile: a 5 s freeze on a busy GPU, hitches on first outfits (21 Dec).
  const warmUp = () => {
    const hidden: THREE.Object3D[] = []
    scene.traverse((o) => {
      if (!o.visible) {
        hidden.push(o)
        o.visible = true
      }
    })
    return renderer.compileAsync(scene, camera).then(() => {
      for (const o of hidden) o.visible = false
    })
  }
  let disposed = false
  let paused = false
  let offscreen = false
  // Off-screen heads stop drawing: three heads drawing every frame cost ~1 s of each 3 s on a phone.
  const run = () => {
    if (disposed || paused || offscreen || !compiled || !host.isConnected) renderer.setAnimationLoop(null)
    else {
      last = performance.now()
      renderer.setAnimationLoop(frame)
    }
  }
  const seen = new IntersectionObserver((es) => {
    offscreen = !es[es.length - 1].isIntersecting
    run()
  })
  seen.observe(renderer.domElement)
  const attach = (to: HTMLElement) => {
    host = to
    host.append(renderer.domElement)
    sizer.disconnect()
    sizer.observe(host)
    resize()
    void warmUp().then(() => {
      if (disposed) return
      compiled = true
      run()
    })
  }
  if (seat) attach(seat)
  else {
    renderer.setSize(64, 64, false)
    void warmUp().then(() => renderer.render(scene, camera))
  }
  return {
    attach,
    pause(on) {
      paused = on
      run()
    },
    get outfit() {
      return outfit
    },
    spin(to) {
      if (reduced) {
        dress(to)
        return 0
      }
      Object.assign(spinState, { t0: performance.now(), to, swapped: false })
      return SPIN_MS
    },
    detail(k) {
      small = k < 1
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2) * k)
      resize()
    },
    sleep() {
      asleep = true
      for (const o of S.opens) o.v = o.t = 0
      S.smile.v = S.smile.t = 0
    },
    wake() {
      asleep = false
      nextBlink = performance.now() + 2500
      nextFidget = performance.now() + 5000 // no random wink as his face first appears
      faceNow = null
    },
    poke() {
      S.squash.vel -= 2.2
      squeezeUntil = performance.now() + 650
    },
    hop() {
      S.squash.vel -= 1.6
      setTimeout(() => {
        S.lift.vel += 2.4
        S.squash.vel += 2.6
      }, 110)
    },
    word() {
      S.mouth.vel += 15 + Math.random() * 5
    },
    setTalking(on) {
      mood = on ? MOODS.talking : MOODS.idle
    },
    express,
    glance(x, ms) {
      glance = { x, y: 0.1, until: performance.now() + ms }
    },
    setHeat(n) {
      S.heat.t = clamp(n, 0, 1)
    },
    shake(strength = 1) {
      shakeAmp = strength
      shakeLen = 420 * strength
      shakeUntil = performance.now() + shakeLen
      S.squash.vel -= 1.2
    },
    dispose() {
      disposed = true
      renderer.setAnimationLoop(null)
      seen.disconnect()
      removeEventListener('pointermove', onMove)
      sizer.disconnect()
      scene.traverse((o) => {
        if (o instanceof THREE.Mesh) o.geometry.dispose()
      })
      chrome.dispose()
      worldTex.dispose()
      renderer.dispose()
      renderer.forceContextLoss()
      renderer.domElement.remove()
    },
  }
}

