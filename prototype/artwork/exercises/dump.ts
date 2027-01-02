// node dump.js <out dir> [ids]   Exports every loop as bone transforms, morph weights, props and a camera.
import fs from 'node:fs'
import path from 'node:path'
import * as THREE from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js'
import { composeMotion } from '@t/features/figure/motion/compose.ts'
import { motionSkeleton } from '@t/features/figure/motion/skeleton.ts'
import { MotionRuntime } from '@t/features/figure/motion/runtime.ts'
import { Rig } from '@t/features/figure/rig.ts'
import { Correctives } from '@t/features/figure/correctives.ts'
import { geometry } from '@t/features/figure/props/kit.ts'
import { propMaterials } from '@t/features/figure/props/materials.ts'
import { Bench } from '@t/features/figure/props/Bench.tsx'
import { Dumbbell } from '@t/features/figure/props/Dumbbell.tsx'
import { frameFitMargin } from '@t/features/figure/views.ts'
const [,, T, out, only] = process.argv
const r5 = (a) => Array.from(a, (x) => +(+x).toFixed(5))
fs.mkdirSync(out, { recursive: true })
const bytes = fs.readFileSync(path.join(T, 'public/models/body.glb'))
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder)
const gltf = await new Promise((ok, no) => loader.parse(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), '', ok, no))
const scene = gltf.scene
const rig = new Rig(scene)
scene.updateMatrixWorld(true)
const correctives = Correctives.fromScene(rig, scene)
const figure = { rig, scene, correctives, setPulse() {} }
const mesh = rig.mesh, bones = mesh.skeleton.bones
const deq = rig.dequant.clone(), inv = deq.clone().invert()
const wInv = new THREE.Matrix4()
// rigid skin matrix per bone in world space, acting on dequantized rest positions
const K = () => {
  scene.updateMatrixWorld(true)
  return bones.flatMap((b, i) => {
    const m = b.matrixWorld.clone().multiply(mesh.skeleton.boneInverses[i]).multiply(mesh.bindMatrix).multiply(inv)
    const e = m.elements
    return r5([e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]])
  })
}
{
  const g = mesh.geometry, n = g.getAttribute('position').count
  const arr = (a, k) => { const o = new Float32Array(n * k); for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) o[i * k + j] = a.getComponent(i, j); return o }
  const P = arr(g.getAttribute('position'), 3), v = new THREE.Vector3()
  for (let i = 0; i < n; i++) { v.fromArray(P, 3 * i).applyMatrix4(deq).toArray(P, 3 * i) }
  const w = (f, a) => fs.writeFileSync(path.join(out, f), Buffer.from(a.buffer, a.byteOffset, a.byteLength))
  w('body.pos', P); w('body.idx', new Uint32Array(g.index.array)); w('body.si', arr(g.getAttribute('skinIndex'), 4)); w('body.sw', arr(g.getAttribute('skinWeight'), 4))
  w('body.col', arr(g.getAttribute('color'), g.getAttribute('color').itemSize))
  const M3 = new THREE.Matrix3().setFromMatrix4(deq), names = []
  for (const [k, i] of Object.entries(mesh.morphTargetDictionary)) {
    const d = arr(g.morphAttributes.position[i], 3)
    for (let j = 0; j < n; j++) v.fromArray(d, 3 * j).applyMatrix3(M3).toArray(d, 3 * j)
    w('morph.' + k, d); names.push(k)
  }
  const head = {}
  rig.reset(); scene.updateMatrixWorld(true)
  for (const b of bones) head[b.name] = { p: r5(b.getWorldPosition(new THREE.Vector3()).toArray()), parent: b.parent?.name }
  fs.writeFileSync(path.join(out, 'body.json'), JSON.stringify({ bones: bones.map((b) => b.name), head, colItem: g.getAttribute('color').itemSize, morphs: names, rest: K() }))
}
const geos = {}, matName = new Map(Object.entries(propMaterials()).map(([k, m]) => [m, k]))
const geoOut = (k, g) => {
  if (!geos[k]) { const idx = g.index ? Array.from(g.index.array) : Array.from({ length: g.getAttribute('position').count }, (_, i) => i); geos[k] = { p: r5(g.getAttribute('position').array), i: idx } }
  return k
}
const row = (m) => { const e = m.elements; return r5([e[0], e[4], e[8], e[12], e[1], e[5], e[9], e[13], e[2], e[6], e[10], e[14]]) }
const hashes = new Map()
const geoKey = (g) => { const p = g.parameters ?? {}; const a = g.getAttribute('position').array; const s = g.type + JSON.stringify(p, (k, v) => typeof v === 'number' ? +v.toFixed(5) : v) + a.length; return geoOut(s, g) }
function el(node, parent, acc) { // evaluates the repo's small JSX parts into geometry + matrix
  if (!node || typeof node !== 'object') return
  if (Array.isArray(node)) return node.forEach((c) => el(c, parent, acc))
  const { type, props } = node
  if (typeof type === 'function') return el(type(props), parent, acc)
  const o = new THREE.Object3D()
  const p = props
  if (p.position) Array.isArray(p.position) ? o.position.set(...p.position) : o.position.copy(p.position)
  if (p['position-y'] !== undefined) o.position.y = p['position-y']
  if (p.quaternion) o.quaternion.copy(p.quaternion)
  if (p['rotation-x'] !== undefined) o.rotation.x = p['rotation-x']
  if (p['rotation-z'] !== undefined) o.rotation.z = p['rotation-z']
  if (p.scale) o.scale.set(...p.scale)
  o.updateMatrix()
  const m = parent.clone().multiply(o.matrix)
  if (type === 'mesh') acc.push([geoKey(p.geometry), matName.get(p.material), m])
  el(p.children, m, acc)
}
const I = new THREE.Matrix4()
const dir = path.join(T, 'src/features/figure/motion/baked')
const rec = Object.fromEntries(fs.readdirSync(path.join(T, 'data/exercises')).filter((f) => f.endsWith('.json')).map((f) => { const r = JSON.parse(fs.readFileSync(path.join(T, 'data/exercises', f), 'utf8')); return [r.id, r] }))
const want = only ? new Set(only.split(',').map(Number)) : null
for (const f of fs.readdirSync(dir).sort()) {
  const file = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'))
  if (want && !want.has(file.id)) continue
  const s = composeMotion(rec[file.id], file.motion, motionSkeleton())
  const rt = new MotionRuntime(s, motionSkeleton(), figure)
  const n = s.baked.frames
  const rigid = [], held = [], dyn = []
  for (const p of s.props) {
    if (p.type === 'dynamic') { dyn.push(p); continue }
    const acc = []
    if (p.type === 'rigid') for (const q of p.pieces) acc.push([geoOut(q.geo, geometry(q.geo)), q.mat, q.matrix])
    else if (p.type === 'dumbbell') el({ type: Dumbbell, props: p.params }, I, acc)
    else if (p.type === 'bench') el({ type: Bench, props: p.params }, I.clone().makeTranslation(...p.position), acc)
    const pieces = acc.map(([g, m, x]) => ({ g, m, x: row(x) }))
    if (p.attach) held.push({ key: p.key, attach: p.attach, pieces }); else rigid.push({ key: p.key, pieces })
  }
  const frames = []
  for (let i = 0; i < n; i++) {
    const poses = rt.update(i / n)
    correctives.update()
    const at = {}
    for (const h of held) { const q = poses.get(h.attach); if (q) at[h.attach] = row(new THREE.Matrix4().compose(new THREE.Vector3(...q.pos), new THREE.Quaternion(...q.rot), new THREE.Vector3(1, 1, 1))) }
    frames.push({ k: K(), c: Object.fromEntries(Object.entries(correctives.weights).filter(([, v]) => v > 1e-4).map(([k, v]) => [k, +v.toFixed(4)])), at,
      dyn: dyn.map((d) => d.build(poses).map((q) => ({ g: geoOut(q.geo, geometry(q.geo)), m: q.mat, x: row(q.matrix) }))) })
  }
  const cams = {}
  for (const [name, c] of Object.entries({ hero: s.hero })) {
    const cam = new THREE.PerspectiveCamera(24, 1)
    frameFitMargin(cam, s.frame, (c.az * Math.PI) / 180, 0.055, c.elev)
    cam.updateMatrixWorld(true)
    cams[name] = { az: c.az, elev: c.elev, m: row(cam.matrixWorld) }
  }
  fs.writeFileSync(path.join(out, file.id + '.json'), JSON.stringify({ id: file.id, slug: file.slug, n, fps: s.baked.fps, duration: s.baked.duration, tempo: s.baked.tempo, mid: s.midRep, side: s.highlight.side, template: s.template, cams, frame: r5(s.frame), rigid, held, frames }))
  console.log(file.id, n, s.template, rigid.length, held.length, dyn.length)
}
fs.writeFileSync(path.join(out, only ? 'geos-part.json' : 'geos.json'), JSON.stringify(geos))
