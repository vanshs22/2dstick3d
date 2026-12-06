// Procedural face rig for Char3D: real 3D eyes/brows/mouth parented to the head bone, driven by expression params (no textures, no cards).
import * as THREE from 'three';
// eye=openness(0..1.2) brow=height(+up) tilt=inner-brow raise(+ sad/fear, - anger) curve=mouth curve(+smile,-frown) open=mouth open(0..1) wide=mouth width scale look=[x,y] pupil offset
export const EXPR = {
  neutral:    { eye: 1,    brow: 0,     tilt: 0,     curve: 0.1,  open: 0,    wide: 1,    sq: 0 },
  happy:      { eye: 0.85, brow: 0.3,   tilt: 0,     curve: 0.9,  open: 0.25, wide: 1.15, sq: 0.3 },
  sad:        { eye: 0.8,  brow: -0.1,  tilt: 0.9,   curve: -0.8, open: 0,    wide: 0.8,  sq: 0 },
  fear:       { eye: 1.25, brow: 0.9,   tilt: 0.7,   curve: -0.3, open: 0.5,  wide: 0.9,  sq: 0 },
  surprise:   { eye: 1.3,  brow: 1.0,   tilt: 0,     curve: 0,    open: 0.8,  wide: 0.6,  sq: 0 },
  confusion:  { eye: 1,    brow: 0.5,   tilt: 0.5,   curve: -0.15, open: 0,   wide: 0.8,  sq: 0, asym: 1 },
  anger:      { eye: 0.7,  brow: -0.5,  tilt: -1.0,  curve: -0.7, open: 0.15, wide: 1.0,  sq: 0 },
  nervous:    { eye: 1.1,  brow: 0.4,   tilt: 0.6,   curve: -0.05, open: 0.1, wide: 0.85, sq: 0, wob: 1 },
  excited:    { eye: 1.2,  brow: 0.7,   tilt: 0,     curve: 1.0,  open: 0.6,  wide: 1.2,  sq: 0 },
  embarrassed:{ eye: 0.75, brow: 0.1,   tilt: 0.5,   curve: 0.35, open: 0,    wide: 0.8,  sq: 0.2 },
};
const dark = new THREE.MeshStandardMaterial({ color: '#1a1412', roughness: 0.4 }), white = new THREE.MeshStandardMaterial({ color: '#f6f2ea', roughness: 0.35 }), mouthIn = new THREE.MeshStandardMaterial({ color: '#4a1a1a', roughness: 0.6 });
export class Face {
  // spec: {h, headR, headSq, headTall}; head bone must exist. Model forward = +X, left = -Z (Y-up glb).
  constructor(model, spec) {
    const head = model.getObjectByName('head'), k = spec.h / 1.68, R = spec.headR; this.R = R; this.sq = spec.headSq; this.root = new THREE.Group();
    const headBoneY = 1.48 * k, cy = (1.48 * k + R * spec.headTall * 0.92) - headBoneY;   // head centre relative to head bone (bone head at 1.48k in model space)
    this.root.position.set(0, cy, 0); head.add(this.root); this.cur = { ...EXPR.neutral }; this.t = 0; this.blinkAt = 1.6; this.look = new THREE.Vector2();
    const ez = R * spec.headSq * 0.36, ey = -R * spec.headTall * 0.02, ex = R * 1.0 * Math.sqrt(Math.max(0.1, 1 - (ez / (R * spec.headSq)) ** 2 - (ey / (R * spec.headTall)) ** 2));
    this.dot = spec.eyeStyle === 'dot'; this.eyes = [-1, 1].map(s => { const g = new THREE.Group(), w = new THREE.Mesh(new THREE.SphereGeometry(R * 0.2, 16, 12), white), p = new THREE.Mesh(new THREE.SphereGeometry(R * 0.105, 12, 10), dark); w.scale.set(0.5, 1, 0.85); p.position.x = R * 0.065; p.scale.set(0.6, 1, 1); g.add(w, p); g.position.set(ex, ey, s * ez); g.userData = { s, pupil: p, white: w, base: R * 0.2 }; if (this.dot) { p.scale.set(0.6, 1.25, 1.25); p.position.x = R * 0.02; } this.root.add(g); return g; });
    this.brows = [-1, 1].map(s => { const b = new THREE.Mesh(new THREE.CapsuleGeometry(R * 0.028, R * 0.24, 4, 8), dark.clone()); b.material.color.set('#2a1a12'); b.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(b); g.userData = { s, ex, ez, ey }; this.root.add(g); return g; });
    this.mouthG = new THREE.Group(); this.mouthG.position.set(ex * 0.96, -R * spec.headTall * 0.42, 0); this.root.add(this.mouthG); this.mouthLine = new THREE.Mesh(new THREE.BufferGeometry(), dark); this.mouthIn = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), mouthIn); this.mouthG.add(this.mouthLine, this.mouthIn);
    let hm = white; model.traverse(o => { if (o.isSkinnedMesh && o.name === 'head') hm = o.material; }); this.nose = new THREE.Mesh(new THREE.SphereGeometry(R * 0.085, 10, 8), hm); this.nose.scale.set(1.3, 1, 1); this.nose.position.set(ex * 1.03, -R * spec.headTall * 0.12, 0); this.nose.castShadow = true; this.root.add(this.nose);
    this.setTarget('neutral'); this.apply(1);
  }
  setTarget(name, amt = 1) { const e = EXPR[name] || EXPR.neutral, n = EXPR.neutral; this.target = {}; for (const k in n) this.target[k] = n[k] + ((e[k] ?? n[k]) - n[k]) * amt; this.target.asym = e.asym || 0; this.target.wob = e.wob || 0; this.name = name; }
  update(dt) { this.t += dt; const a = 1 - Math.exp(-dt * 12); for (const k in this.target) this.cur[k] = (this.cur[k] ?? 0) + (this.target[k] - (this.cur[k] ?? 0)) * a; this.apply(); }
  apply() {
    const c = this.cur, R = this.R, blink = (() => { const x = this.t - this.blinkAt; if (x > 0 && x < 0.14) return 1 - Math.sin(x / 0.14 * Math.PI) * 0.92; if (x >= 0.14) this.blinkAt = this.t + 1.5 + Math.abs(Math.sin(this.t * 3.1)) * 2.5; return 1; })();
    for (const g of this.eyes) { if (this.dot) g.userData.white.visible = c.eye > 1.15; const sq = 1 - (c.sq || 0) * 0.5; g.scale.set(1, Math.max(0.06, c.eye * blink * sq), 1); g.userData.pupil.position.z = this.look.x * R * 0.04; g.userData.pupil.position.y = this.look.y * R * 0.04; }
    this.brows.forEach((g, i) => { const { s, ex, ez, ey } = g.userData, side = i; const asy = c.asym && s > 0 ? 0.8 : 1;
      g.position.set(ex * 0.97, ey + R * (0.26 + c.brow * 0.12 * asy + (c.wob ? Math.sin(this.t * 9 + i) * 0.015 : 0)), s * ez * 1.02); g.rotation.set(0, 0, 0); g.children[0].rotation.set(Math.PI / 2, 0, 0); g.rotation.x = s * c.tilt * 0.45; g.rotation.y = 0; });
    this.mouthLine.geometry.dispose(); const w = R * 0.26 * c.wide, pts = []; for (let i = 0; i <= 12; i++) { const u = i / 12 * 2 - 1; pts.push(new THREE.Vector3(0, c.curve * R * 0.12 * (u * u - 0.35) * -1 * -1 + (c.wob ? Math.sin(this.t * 14 + u * 3) * 0.004 : 0), u * w)); }
    this.mouthLine.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, R * 0.022, 6, false); this.mouthIn.visible = c.open > 0.05; this.mouthIn.scale.set(R * 0.02, R * (0.015 + c.open * 0.11), w * 0.8); this.mouthIn.position.set(-R * 0.01, -R * 0.02 * c.open, 0);
  }
}
