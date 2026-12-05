// FK/IK on the BoneDry skeleton. BoneDry exports a FLAT node tree (every bone a sibling, model-space TRS), so hierarchy lives here: parent table + per-bone world-delta rotations D.
// Model space: Y-up, forward +X, left -Z. Targets passed in are model-space Vector3.
import * as THREE from 'three';
const Q = THREE.Quaternion, V = THREE.Vector3, rotTo = (a, b) => new Q().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
export class IK {
  constructor(ch, bones) { this.ch = ch; this.bones = bones; this.n = {}; this.h = {}; this.t = {}; this.p = {}; this.b = {}; this.restQ = {};
    for (const o of bones) { this.n[o.n] = o; this.h[o.n] = new V(...o.h); this.t[o.n] = new V(...o.t); this.p[o.n] = o.p; this.b[o.n] = ch.model.getObjectByName(o.n); this.restQ[o.n] = this.b[o.n].quaternion.clone(); }
    const L = (a, b) => this.h[a].distanceTo(this.h[b]); this.len = { legU: L('thigh_L', 'shin_L'), legL: L('shin_L', 'foot_L'), armU: L('upper_arm_L', 'forearm_L'), armL: this.h.forearm_L.distanceTo(this.t.forearm_L) };
    this.restAnkle = this.h.foot_L.y; this.restPelvisY = this.h.pelvis.y; this.k = ch.spec.h / 1.68; this.reset(); }
  reset() { this.D = {}; for (const o of this.bones) this.D[o.n] = new Q(); this.tr = new V(); this.fk(); }
  fk() { this.C = {}; this.pos = {}; for (const o of this.bones) { const n = o.n, p = o.p; if (!p) { this.C[n] = this.D[n].clone(); this.pos[n] = this.h[n].clone().add(this.tr); } else { this.C[n] = this.D[n].clone().multiply(this.C[p]); this.pos[n] = this.pos[p].clone().add(this.h[n].clone().sub(this.h[p]).applyQuaternion(this.C[p])); } } }
  setPelvis(x, y) { this.tr.set(x - this.h.pelvis.x, y - this.h.pelvis.y, 0); this.fk(); }
  rot(name, axis, ang) { this.D[name].premultiply(new Q().setFromAxisAngle(axis.clone().normalize(), ang)); this.fk(); }   // model-space axis
  solve2(a, b, v2, T, pole, l1, l2) {
    this.fk(); const pA = this.pos[a].clone(), toT = T.clone().sub(pA), d = THREE.MathUtils.clamp(toT.length(), Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-3), dir = toT.normalize();
    const ang = Math.acos(THREE.MathUtils.clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)); let side = pole.clone().sub(dir.clone().multiplyScalar(pole.dot(dir))); if (side.lengthSq() < 1e-8) side.set(0, 1, 0); side.normalize();
    const mid = pA.clone().addScaledVector(dir, Math.cos(ang) * l1).addScaledVector(side, Math.sin(ang) * l1), pa = this.p[a], Cpa = pa ? this.C[pa] : new Q(), v1 = this.h[b].clone().sub(this.h[a]);
    this.D[a] = rotTo(v1.clone().applyQuaternion(Cpa), mid.clone().sub(pA)); this.fk(); this.D[b] = rotTo(v2.clone().applyQuaternion(this.C[a]), T.clone().sub(mid)); this.fk(); }
  leg(s, T, pole = new V(1, 0, 0)) { this.solve2('thigh_' + s, 'shin_' + s, this.h['foot_' + s].clone().sub(this.h['shin_' + s]), T, pole, this.len.legU, this.len.legL); }
  arm(s, T, pole = new V(0, -0.2, 0)) { pole = pole.clone(); pole.z += s === 'L' ? -0.8 : 0.8; const f = 'forearm_' + s; this.solve2('upper_arm_' + s, f, this.t[f].clone().sub(this.h[f]), T, pole, this.len.armU, this.len.armL); }
  hand(s) { const f = 'forearm_' + s; return this.pos[f].clone().add(this.t[f].clone().sub(this.h[f]).applyQuaternion(this.C[f])); }
  foot(s) { return this.pos['foot_' + s].clone(); }
  reachOK(s, T) { return this.pos['thigh_' + s].distanceTo(T) <= 0.985 * (this.len.legU + this.len.legL); }
  flatFoot(s) { const f = 'foot_' + s; this.D[f] = rotTo(this.t[f].clone().sub(this.h[f]).applyQuaternion(this.C['shin_' + s]), new V(1, 0, 0)); this.fk(); }
  commit() { for (const o of this.bones) { this.b[o.n].position.copy(this.pos[o.n]); this.b[o.n].quaternion.copy(this.C[o.n]).multiply(this.restQ[o.n]); } this.ch.model.updateMatrixWorld(true); }
}
