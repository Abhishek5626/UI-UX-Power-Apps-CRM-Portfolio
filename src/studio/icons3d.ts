import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

// Five small 3D service icons, made the way the hero's tiles are: an extruded shape with a soft bevel, a material and studio reflections.
// Each is drawn once into a picture (no canvas stays alive), once per finish, so the material can be picked.
const poly = (pts: number[][]) => new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(x, y)))
const rr = (x: number, y: number, w: number, h: number, r: number) => {
  const s = new THREE.Shape()
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0, false)
  s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2, false)
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI, false)
  s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5, false)
  return s
}
const hole = (s: THREE.Shape, h: THREE.Shape) => { s.holes.push(new THREE.Path(h.getPoints(12).reverse())); return s }
const star = (cx: number, cy: number, R: number) => { // four points, pinched waist
  const s = new THREE.Shape(), k = R * 0.2
  s.moveTo(cx, cy + R); s.quadraticCurveTo(cx + k, cy + k, cx + R, cy); s.quadraticCurveTo(cx + k, cy - k, cx, cy - R)
  s.quadraticCurveTo(cx - k, cy - k, cx - R, cy); s.quadraticCurveTo(cx - k, cy + k, cx, cy + R)
  return s
}
// Shapes live in a 24 × 24 box, y up, centre (12, 12). Each entry: [shape, how far forward it sits].
const ICONS: [THREE.Shape, number][][] = [
  // briefcase: body, a handle loop, a clasp standing proud
  [[rr(2.5, 3.5, 19, 13, 3.6), 0], [hole(rr(7.6, 14.5, 8.8, 6.5, 2.8), rr(10, 14.5, 4, 4, 1.2)), 0], [rr(9.8, 8.6, 4.4, 3.4, 1.2), 2.6]],
  // layout: a window frame with a sidebar and a content pane cut out
  [[hole(hole(rr(2.5, 3.5, 19, 17, 3.8), rr(5.2, 6.2, 4.4, 9, 1.2)), rr(11.8, 6.2, 7, 9, 1.2)), 0]],
  // AI: a large spark and a small one
  [[star(10.5, 11, 8.6), 0], [star(19, 19, 3.8), 1]],
  // code: two brackets and a slash
  [[poly([[8.6, 18.8], [1.8, 12], [8.6, 5.2], [11.2, 7.8], [7, 12], [11.2, 16.2]]), 0], [poly([[15.4, 18.8], [22.2, 12], [15.4, 5.2], [12.8, 7.8], [17, 12], [12.8, 16.2]]), 0]],
  // layers: three sheets, each a little nearer
  [[poly([[12, 12.4], [22, 7.6], [12, 2.8], [2, 7.6]]), -2.6], [poly([[12, 16.8], [22, 12], [12, 7.2], [2, 12]]), 0], [poly([[12, 21.2], [22, 16.4], [12, 11.6], [2, 16.4]]), 2.6]],
]
const P = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial(o)
export const FINISHES = ['glass', 'chrome', 'clay', 'pearl', 'ink'] as const
export type Finish = (typeof FINISHES)[number]

let cache: Promise<Record<Finish, string[]>> | null = null
export const serviceIcons = () => (cache ??= new Promise(done => {
  const px = 176
  const r = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
  r.setSize(px, px, false); r.toneMapping = THREE.NeutralToneMapping
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-15, 15, 15, -15, 1, 200)
  cam.position.set(0, 0, 80)
  const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture; pm.dispose()
  const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(-30, 50, 60); scene.add(key)
  const rim = new THREE.DirectionalLight(0xcfc4ff, 1.2); rim.position.set(40, -10, 30); scene.add(rim)
  const finish: Record<Finish, THREE.Material> = {
    glass: P({ color: 0x9a86f6, roughness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05, transparent: true, opacity: 0.86, emissive: 0x4a34c0, emissiveIntensity: 0.28, iridescence: 0.6, envMapIntensity: 1.7 }),
    chrome: P({ color: 0xeceaf4, metalness: 1, roughness: 0.13, envMapIntensity: 1.5 }),
    clay: P({ color: 0xb6a6f5, roughness: 0.82, sheen: 1, sheenRoughness: 0.5, sheenColor: 0xffffff, envMapIntensity: 0.75 }),
    pearl: P({ color: 0xf1eefb, roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.12, iridescence: 1, iridescenceIOR: 1.7, envMapIntensity: 1.25 }),
    ink: P({ color: 0x33333c, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.15, envMapIntensity: 1.3 }),
  }
  const out = Object.fromEntries(FINISHES.map(f => [f, [] as string[]])) as Record<Finish, string[]>
  for (const parts of ICONS) {
    const g = new THREE.Group()
    for (const [shape, z] of parts) {
      const m = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 2.6, bevelEnabled: true, bevelSize: 0.8, bevelThickness: 1.1, bevelSegments: 7, curveSegments: 20 }))
      m.position.set(-12, -12, z); g.add(m)
    }
    g.rotation.set(-0.32, 0.4, 0.03) // seen from the front-left, a little above
    scene.add(g)
    for (const f of FINISHES) { g.traverse(o => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).material = finish[f] }); r.render(scene, cam); out[f].push(r.domElement.toDataURL('image/png')) }
    scene.remove(g); g.traverse(o => (o as THREE.Mesh).geometry?.dispose())
  }
  scene.environment?.dispose(); r.dispose(); r.forceContextLoss()
  done(out)
}))
