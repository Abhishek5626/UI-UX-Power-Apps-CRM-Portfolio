import * as THREE from 'three'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

// Five small 3D service icons, made the way the hero's tiles are: an extruded shape with a bevel, lacquer and studio reflections.
// Each is drawn once into a picture (no canvas stays alive), in two finishes: 'rest' (graphite lacquer) and 'on' (the page's purple lacquer).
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
  const s = new THREE.Shape(), k = R * 0.16
  s.moveTo(cx, cy + R); s.quadraticCurveTo(cx + k, cy + k, cx + R, cy); s.quadraticCurveTo(cx + k, cy - k, cx, cy - R)
  s.quadraticCurveTo(cx - k, cy - k, cx - R, cy); s.quadraticCurveTo(cx - k, cy + k, cx, cy + R)
  return s
}
// Shapes live in a 24 × 24 box, y up, centre (12, 12). Each entry: [shape, how far back it starts].
const ICONS: [THREE.Shape, number][][] = [
  // briefcase: body, a handle loop, a clasp standing proud
  [[rr(2.5, 4, 19, 12.5, 3), 0], [hole(rr(8, 15, 8, 6, 2.4), rr(10, 15, 4, 4, 1)), 0], [rr(10, 9.2, 4, 3, 1), 3.2]],
  // layout: a window frame with a sidebar and a content pane cut out
  [[hole(hole(rr(2.5, 3.5, 19, 17, 3.2), rr(5, 6, 4.6, 9, 1)), rr(11.6, 6, 7.4, 9, 1)), 0]],
  // AI: a large spark and a small one
  [[star(10.5, 11, 8.5), 0], [star(19, 19, 3.6), 1.2]],
  // code: two brackets and a slash
  [[poly([[8.6, 18.6], [2, 12], [8.6, 5.4], [10.9, 7.7], [6.6, 12], [10.9, 16.3]]), 0], [poly([[15.4, 18.6], [22, 12], [15.4, 5.4], [13.1, 7.7], [17.4, 12], [13.1, 16.3]]), 0], [poly([[12.6, 20], [14.9, 19.4], [11.4, 4], [9.1, 4.6]]), 1.6]],
  // layers: three sheets, each a little nearer
  [[poly([[12, 12.6], [22, 7.8], [12, 3], [2, 7.8]]), -2.4], [poly([[12, 16.8], [22, 12], [12, 7.2], [2, 12]]), 0], [poly([[12, 21], [22, 16.2], [12, 11.4], [2, 16.2]]), 2.4]],
]

let cache: Promise<{ rest: string[]; on: string[] }> | null = null
export const serviceIcons = () => (cache ??= new Promise(done => {
  const px = 176
  const r = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true })
  r.setSize(px, px, false); r.toneMapping = THREE.NeutralToneMapping
  const scene = new THREE.Scene(), cam = new THREE.OrthographicCamera(-15.5, 15.5, 15.5, -15.5, 1, 200)
  cam.position.set(0, 0, 80)
  const pm = new THREE.PMREMGenerator(r); scene.environment = pm.fromScene(new RoomEnvironment(), 0.03).texture; pm.dispose()
  const key = new THREE.DirectionalLight(0xffffff, 2); key.position.set(-30, 50, 60); scene.add(key)
  const finish = {
    rest: new THREE.MeshPhysicalMaterial({ color: 0x33333c, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.15, envMapIntensity: 1.3 }),
    on: new THREE.MeshPhysicalMaterial({ color: 0x5a3fd6, roughness: 0.24, clearcoat: 1, clearcoatRoughness: 0.1, envMapIntensity: 1.4 }),
  }
  const out = { rest: [] as string[], on: [] as string[] }
  for (const parts of ICONS) {
    const g = new THREE.Group()
    for (const [shape, z] of parts) {
      const m = new THREE.Mesh(new THREE.ExtrudeGeometry(shape, { depth: 3.4, bevelEnabled: true, bevelSize: 0.55, bevelThickness: 0.7, bevelSegments: 5, curveSegments: 18 }))
      m.position.set(-12, -12, z); g.add(m)
    }
    g.rotation.set(-0.42, 0.5, 0.04) // seen from the front-left, a little above
    scene.add(g)
    for (const k of ['rest', 'on'] as const) { g.traverse(o => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).material = finish[k] }); r.render(scene, cam); out[k].push(r.domElement.toDataURL('image/png')) }
    scene.remove(g); g.traverse(o => (o as THREE.Mesh).geometry?.dispose())
  }
  scene.environment?.dispose(); r.dispose(); r.forceContextLoss()
  done(out)
}))
