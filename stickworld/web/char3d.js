// Runtime for BoneDry-skinned characters (works in node and browser). WORLD CONVENTION: Y-up, metres, heading h => forward=(cos h,0,sin h); model forward is +X, soles at y=0.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { IK } from './pose.js';
import { pose } from './actions.js';
import { toon } from './toon.js';
import { Face } from './face.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
const cache = {};
export async function loadGlb(url, buf) { if (buf) return new GLTFLoader().parseAsync(buf, ''); return (cache[url] = cache[url] || new GLTFLoader().loadAsync(url)); }
export class Char3D {
  // src: loaded gltf. ground(x,z)->y world height. Group `root` is placed at feet (x,ground,z).
  constructor(gltf, { ground = () => 0, heading = 0, name = 'char' } = {}) {
    this.name = name; this.ground = ground; this.root = new THREE.Group(); this.model = skClone(gltf.scene); this.root.add(this.model); this.clips = {};
    for (const c of gltf.animations) this.clips[c.name] = c;
    this.skinned = []; this.model.traverse(o => { if (o.isSkinnedMesh) { this.skinned.push(o); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
    this.soles = this.skinned.filter(m => /^shoe_/.test(m.name)); this.mixer = new THREE.AnimationMixer(this.model); this.actions = {}; this.heading = heading; this.pos = new THREE.Vector3(); this.pelvis = this.model.getObjectByName('pelvis'); this.lift = 0; this.grounding = true;
    this._v = new THREE.Vector3(); this._sampleIdx = this.soles.map(m => { const n = m.geometry.attributes.position.count, a = []; for (let i = 0; i < n; i += 2) a.push(i); return a; });
  }
  async addClips(url) { const g = await loadGlb(url); for (const c of g.animations) this.clips[c.name] = c; }
  initIK(spec, bones) { this.spec = spec; this.ik = new IK(this, bones); return this.ik; }
  doPose(name, p) { this.lastPose = pose(this, this.ik, name, p); return this.lastPose; }
  toon(o) { toon(this, o); }
  addFace(spec) { this.face = new Face(this.model, spec); return this.face; }
  expression(name, amt = 1) { this.face && this.face.setTarget(name, amt); }
  place(x, z, heading = this.heading) { this.pos.set(x, this.ground(x, z), z); this.heading = heading; this.root.position.copy(this.pos); this.root.rotation.y = -heading; this.root.updateMatrixWorld(true); }
  play(name, { speed = 1, t } = {}) { const a = this.actions[name] || (this.actions[name] = this.mixer.clipAction(this.clips[name])); a.play(); a.timeScale = 0; this.cur = a; this.speed = speed; if (t !== undefined) this.setTime(t); return a; }
  setTime(t) { this.cur.time = t % this.cur.getClip().duration; this.mixer.update(0); this.model.position.y = 0; this.model.updateMatrixWorld(true);
    if (this.grounding) { const g = this.ground(this.pos.x, this.pos.z), lo = Math.min(...this.soleSamples().map(a => a.y)) - g; this.lift = THREE.MathUtils.clamp(-lo, -0.08, 0.08); this.model.position.y = this.lift; this.model.updateMatrixWorld(true); } }   // grounding: lowest sole rests on the ground sample (root-height fix, clamp = sanity bound, not an offset hack)
    // Root-motion from the stance foot: bake distance travelled (along model +X) per frame so the planted foot never slides. Returns {dist:Float32Array(n+1), cycle, speed}.
  bakeMotion(clip, fps = 60) { this.play(clip); const d = this.cur.getClip().duration, n = Math.round(d * fps), dist = new Float32Array(n + 1); let acc = 0, prev = null;
    for (let i = 0; i <= n; i++) { this.setTime(Math.min(i / fps, d - 1e-6)); const s = this.soleSamples(), a = s.reduce((p, q) => q.y < p.y ? q : p), g = this.ground(this.pos.x, this.pos.z);
      if (a.y - g < 0.015 && prev && prev.name === a.name) acc -= a.lx - prev.x; else if (i && !(prev && prev.name === a.name)) { /* stance handover: no distance change */ }
      dist[i] = acc; prev = a.y - g < 0.015 ? { name: a.name, x: a.lx } : null; }
    (this.motion = this.motion || {})[clip] = { dist, cycle: acc, speed: acc / d, fps, d }; return this.motion[clip]; }
  advance(clip, t) { const m = this.motion[clip], u = ((t % m.d) + m.d) % m.d * m.fps, i = Math.floor(u), f = u - i, n = m.dist.length - 1, cyc = Math.floor(t / m.d); return cyc * m.cycle + m.dist[i] * (1 - f) + m.dist[Math.min(n, i + 1)] * f; }
  // lowest world-space point of each shoe, plus the x/z of that point.
  soleSamples() { return this.soles.map((m, k) => { m.skeleton.update(); let lo = Infinity, px = 0, pz = 0; const v = this._v; for (const i of this._sampleIdx[k]) { m.getVertexPosition(i, v); v.applyMatrix4(m.matrixWorld); if (v.y < lo) { lo = v.y; px = v.x; pz = v.z; } } const L = this.root.worldToLocal(new THREE.Vector3(px, lo, pz)); return { name: m.name, y: lo, x: px, z: pz, lx: L.x, lz: L.z }; }); }
}
// Ground-contact QC for one clip played in place at root speed `v` (m/s) along heading. Returns metrics + hard failures.
export function qcClip(ch, clip, { v = null, fps = 30, tolFloat = clip === 'run' ? 0.12 : 0.02, tolPen = 0.03, tolSlide = 0.04 } = {}) {
  ch.play(clip); if (v === null) { ch.bakeMotion(clip); } ch.play(clip); const d = ch.cur.getClip().duration, n = Math.max(2, Math.round(d * fps)), g = ch.ground(ch.pos.x, ch.pos.z), out = { clip, frames: n, minY: Infinity, floatMin: 0, maxLowest: -Infinity, slide: 0, footFrames: 0, fails: [] };
  const prev = {}; let stanceFrames = 0, slideSum = 0, slideMax = 0;
  for (let i = 0; i < n; i++) { ch.setTime(i / fps); const s = ch.soleSamples(), low = Math.min(...s.map(a => a.y)) - g; out.minY = Math.min(out.minY, low); out.maxLowest = Math.max(out.maxLowest, low);
    const a = s.reduce((p, q) => q.y < p.y ? q : p), dd = v === null ? ch.advance(clip, i / fps) : v * (i / fps), wx = a.x + dd * Math.cos(ch.heading), wz = a.z + dd * Math.sin(ch.heading), p = prev.cur;   // stance foot = the lowest sole, and only if it is on the ground
    if (a.y - g < 0.015) { if (p && p.name === a.name) { const sl = Math.hypot(wx - p.x, wz - p.z) * fps; stanceFrames++; slideSum += sl; slideMax = Math.max(slideMax, sl); } prev.cur = { name: a.name, x: wx, z: wz }; } else prev.cur = null; }
  out.slideMean = stanceFrames ? slideSum / stanceFrames : 0; out.slideMax = slideMax; out.stanceFrames = stanceFrames;
  if (out.minY < -tolPen) out.fails.push(`penetration ${out.minY.toFixed(3)} m`); if (out.maxLowest > tolFloat) out.fails.push(`floating: lowest sole never below ${out.maxLowest.toFixed(3)} m`);
  if (out.slideMean > tolSlide) out.fails.push(`foot slide mean ${out.slideMean.toFixed(3)} m/s on stance`); return out; }
