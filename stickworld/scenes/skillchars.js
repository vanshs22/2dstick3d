// Faithful ports of two Blender skills' OWN character logic (Blender -> three.js; sets come from Forma).
//  1) gigabyte_kit cast.Actor: blocky box parts, pivots, POSES table, face texture from faces.EXPRESSIONS, hair/hat styles.
//  2) history-bean-shorts frames.npc/Fig: flat painted bean (squircle head, capsule body, stick limbs, ink lines), faces the camera.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

// ---------------------------------------------------------------- gigabyte Actor
const U = 0.36, D = Math.PI / 180;
export const GB_EXPR = { neutral: ['dot', null, 'flat'], smile: ['dot', null, 'smile'], happy: ['happy', null, 'grin'], laugh: ['happy', 'raised', 'laugh'], grin: ['dot', null, 'grin'], smirk: ['dot', 'one', 'smirk'], shock: ['wide', 'raised', 'o'], scared: ['wide', 'worried', 'wobble'], angry: ['dot', 'angry', 'frown'], sad: ['dot', 'worried', 'frown'], wink: ['wink', null, 'grin'] };
export const GB_POSES = { idle: {}, wave: { armR: [10, -150, 0] }, point: { armR: [88, 0, -8], neck: [0, 0, -8] }, cheer: { armL: [0, 155, 0], armR: [0, -155, 0] }, shrug: { armL: [25, 35, 0], armR: [25, -35, 0] }, think: { armR: [125, -25, 0], neck: [8, 0, 10] }, crossed: { armL: [80, 0, -45], armR: [85, 0, 45] }, hips: { armL: [10, 40, 0], armR: [10, -40, 0] }, laugh1: { armL: [30, 0, 0], armR: [30, 0, 0], hip: [12, 0, 0], neck: [-15, 0, 0] } };
const plastic = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, metalness: 0 });
function faceTex(expr, o = {}) {
  const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); const [eyes, brows, mouth] = GB_EXPR[expr] || GB_EXPR.smile;
  const INK = '#1a1a26', X = (u) => u * S, Y = (v) => (1 - v) * S; g.lineCap = 'round'; g.lineWidth = 0.028 * S; g.strokeStyle = g.fillStyle = INK;
  const ell = (cx, cy, rx, ry, fill, st) => { g.beginPath(); g.ellipse(X(cx), Y(cy), rx * S, ry * S, 0, 0, 7); if (fill) { g.fillStyle = fill; g.fill(); } if (st) g.stroke(); };
  const arc = (cx, cy, r, a0, a1, w) => { g.lineWidth = w * S; g.beginPath(); g.arc(X(cx), Y(cy), r * S, -a1, -a0); g.stroke(); };
  const seg = (x0, y0, x1, y1, w) => { g.lineWidth = w * S; g.beginPath(); g.moveTo(X(x0), Y(y0)); g.lineTo(X(x1), Y(y1)); g.stroke(); };
  const ex = 0.36, ey = 0.58;
  for (const side of [-1, 1]) { const cx = 0.5 + side * (0.5 - ex); g.fillStyle = g.strokeStyle = INK;
    if (eyes === 'dot' || (eyes === 'wink' && side === -1)) ell(cx, ey, 0.045, 0.07, INK);
    else if (eyes === 'wide') { ell(cx, ey, 0.085, 0.105, '#fff', true); ell(cx, ey - 0.01, 0.028, 0.035, INK); g.strokeStyle = INK; }
    else if (eyes === 'happy' || eyes === 'wink') arc(cx, ey - 0.04, 0.06, 0.35, 2.8, 0.032);
    if (brows === 'angry') seg(cx - side * 0.06, ey + 0.1, cx + side * 0.06, ey + 0.16, 0.032);
    else if (brows === 'worried') seg(cx - side * 0.06, ey + 0.16, cx + side * 0.06, ey + 0.1, 0.028);
    else if (brows === 'raised') arc(cx, ey + 0.08, 0.075, 0.6, 2.5, 0.026);
    else if (brows === 'one' && side === 1) seg(cx - 0.06, ey + 0.15, cx + 0.06, ey + 0.17, 0.026);
    if (o.glasses) { g.lineWidth = 0.024 * S; g.beginPath(); g.ellipse(X(cx), Y(ey), 0.105 * S, 0.11 * S, 0, 0, 7); g.stroke(); } }
  if (o.glasses) seg(0.43, ey + 0.01, 0.57, ey + 0.01, 0.02);
  const my = 0.34; g.strokeStyle = g.fillStyle = INK;
  if (mouth === 'smile') arc(0.5, my + 0.08, 0.13, 0.54, 2.6, 0.032); else if (mouth === 'flat') seg(0.42, my, 0.58, my, 0.028);
  else if (mouth === 'frown') arc(0.5, my - 0.1, 0.12, 0.6, 2.54, 0.032); else if (mouth === 'smirk') arc(0.55, my + 0.06, 0.1, 0.5, 2.2, 0.03);
  else if (mouth === 'grin' || mouth === 'laugh') { const h = mouth === 'grin' ? 0.07 : 0.11, top = my + 0.03; g.beginPath(); g.moveTo(X(0.35), Y(top)); g.lineTo(X(0.65), Y(top)); g.ellipse(X(0.5), Y(top), 0.15 * S, h * S, 0, 0, Math.PI); g.closePath(); g.fillStyle = INK; g.fill(); g.fillStyle = '#fff'; g.fillRect(X(0.36), Y(top), 0.28 * S, 0.022 * S); if (mouth === 'laugh') { g.fillStyle = '#d94055'; ell(0.5, top - h * 0.75, 0.07, 0.04, '#d94055'); } }
  else if (mouth === 'o') ell(0.5, my - 0.01, 0.05, 0.065, INK);
  else if (mouth === 'wobble') { g.lineWidth = 0.024 * S; g.beginPath(); for (let i = 0; i <= 20; i++) { const u = 0.4 + 0.2 * i / 20; const v = my + 0.012 * Math.sin(i / 20 * Math.PI * 3); i ? g.lineTo(X(u), Y(v)) : g.moveTo(X(u), Y(v)); } g.stroke(); }
  return c;
}
export class GBActor {
  // opts mirror cast.Actor: kid, skin, shirt, pants, shoes, sleeves, hair, hairColor, hat, hatColor, glasses, height, width, face
  constructor(o = {}) {
    const s = (o.kid ? 0.8 : 1) * (o.height ?? 1), w = o.width ?? 1, hs = (o.headScale ?? 1) * (o.kid ? 1.12 : 1); this.o = o; this.s = s;
    const skin = o.skin || '#f2c9a5', mSkin = plastic(skin), mShirt = plastic(o.shirt || '#3d6bff'), mPants = plastic(o.pants || '#2b2d42'), mShoes = plastic(o.shoes || '#1d1d24');
    this.root = new THREE.Group(); this.hip = new THREE.Group(); this.hip.position.y = 2 * U * s; this.root.add(this.hip); this.hip0 = this.hip.position.y;
    // blender (x,y,z) with z up/front +y -> three (x,z,y). box(size[x,y,z], loc, bottom-origin)
    const B = (par, sz, loc, mat, br = 0.05) => { const m = new THREE.Mesh(new RoundedBoxGeometry(sz[0], sz[2], sz[1], 3, br * U), mat); m.position.set(loc[0], loc[2] + sz[2] / 2, loc[1]); m.castShadow = m.receiveShadow = true; par.add(m); return m; };
    B(this.hip, [2 * U * s * w, 1 * U * s, 2 * U * s], [0, 0, 0], mShirt);
    const piv = (x, y, z) => { const g = new THREE.Group(); g.position.set(x, z, y); this.hip.add(g); return g; };
    this.legL = piv(-0.5 * U * s * w, 0, 0); this.legR = piv(0.5 * U * s * w, 0, 0);
    for (const p of [this.legL, this.legR]) { B(p, [0.98 * U * s * w, 1 * U * s, 1.55 * U * s], [0, 0, -1.55 * U * s], mPants, 0.04); B(p, [1.0 * U * s * w, 1.04 * U * s, 0.45 * U * s], [0, 0.02 * U, -2.0 * U * s], mShoes, 0.06); }
    this.armL = piv(-1.5 * U * s * w, 0, 1.75 * U * s); this.armR = piv(1.5 * U * s * w, 0, 1.75 * U * s);
    for (const p of [this.armL, this.armR]) {
      if (o.sleeves === 'long') { B(p, [0.98 * U * s, 1 * U * s, 1.75 * U * s], [0, 0, -1.75 * U * s], mShirt); B(p, [0.9 * U * s, 0.9 * U * s, 0.25 * U * s], [0, 0, -2.0 * U * s], mSkin); }
      else { B(p, [1.0 * U * s, 1.02 * U * s, 0.8 * U * s], [0, 0, -0.8 * U * s], mShirt); B(p, [0.96 * U * s, 0.96 * U * s, 1.2 * U * s], [0, 0, -2.0 * U * s], mSkin); } }
    this.neck = piv(0, 0, 2 * U * s);
    const r = 0.62 * U, head = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1.2 * U, 32), mSkin); head.scale.setScalar(hs * s); head.position.y = 0.02 * U + 0.6 * U * hs * s; head.castShadow = true; this.neck.add(head);
    // face sticker on the front (+z) of the head cylinder (the Blender skin's face texture)
    this.faceMat = new THREE.MeshBasicMaterial({ transparent: true, toneMapped: false }); this.glasses = !!o.glasses;
    const fp = new THREE.Mesh(new THREE.PlaneGeometry(1.15 * U * hs * s, 1.15 * U * hs * s), this.faceMat); fp.position.set(0, head.position.y, r * hs * s * 0.99 + 0.002); this.neck.add(fp); this.setFace(o.face || 'smile');
    const top = 1.22 * U * hs * s, hsS = hs * s; this._hair(o.hair || 'short', o.hairColor || '#3a2316', hsS, top); if (o.hat) this._hat(o.hat, o.hatColor || o.hairColor || '#3a2316', hsS, top);
  }
  setFace(e) { if (this.cur === e) return; this.cur = e; const t = new THREE.CanvasTexture(faceTex(e, { glasses: this.glasses })); t.colorSpace = THREE.SRGBColorSpace; this.faceMat.map = t; this.faceMat.needsUpdate = true; }
  _hair(style, color, hs, top) {
    if (!style || style === 'bald') return; const m = plastic(color), r = 0.66 * U * hs, n = this.neck, add = (g, x, y, z) => { g.position.set(x, z, y); g.castShadow = true; n.add(g); return g; };
    const bx = (sx, sy, sz, loc) => { const g = new THREE.Mesh(new RoundedBoxGeometry(sx, sz, sy, 3, 0.08 * U), m); return add(g, loc[0], loc[1], loc[2] + sz / 2); };
    const sph = (rad, loc, sc = [1, 1, 1]) => { const g = new THREE.Mesh(new THREE.SphereGeometry(rad, 24, 16), m); g.scale.set(sc[0], sc[2], sc[1]); return add(g, ...loc); };
    if (['short', 'spiky', 'messy', 'bun', 'long', 'ponytail', 'swoop'].includes(style)) { sph(r * 1.03, [0, -0.03 * U, top * 0.86], [1, 1, 0.5]); bx(2 * r * 0.9, r * 0.5, top * 0.62, [0, -r * 0.72, top * 0.3]); const f = bx(2 * r * 0.86, r * 0.3, top * 0.12, [0, r * 0.82, top * 0.86]); f.rotation.x = 18 * D; }
    if (style === 'bun') sph(0.32 * U * hs, [0, -0.3 * U * hs, top * 1.02]);
    if (style === 'ponytail') bx(0.3 * U * hs, 0.3 * U * hs, 1.0 * U * hs, [0, -r * 0.95, top * 0.1]);
    if (style === 'long') { bx(2 * r * 1.02, r * 0.55, top * 1.25, [0, -r * 0.6, -top * 0.55]); for (const sx of [-1, 1]) bx(r * 0.25, r * 1.2, top * 0.9, [sx * r * 0.98, -r * 0.05, -top * 0.15]); }
    if (style === 'white_puff') sph(r * 1.15, [0, -0.05 * U, top * 0.78], [1.05, 1.05, 0.75]);
    if (style === 'afro') sph(r * 1.45, [0, -0.08 * U, top * 0.82], [1.05, 1, 0.9]);
  }
  _hat(style, color, hs, top) { const m = plastic(color), r = 0.68 * U * hs, n = this.neck; if (style === 'cap') { const g = new THREE.Mesh(new THREE.SphereGeometry(r * 1.02, 24, 16), m); g.scale.set(1, 0.55, 1); g.position.y = top * 0.72; n.add(g); const b = new THREE.Mesh(new RoundedBoxGeometry(r * 1.5, 0.06 * U, r * 0.9, 2, 0.02), m); b.position.set(0, top * 0.78, r * 1.05); n.add(b); } }
  pose(name, t = 0) { const P = GB_POSES[name] || {}, set = (g, v) => g.rotation.set(-(v?.[0] || 0) * D, (v?.[2] || 0) * D, -(v?.[1] || 0) * D);
    set(this.armL, P.armL); set(this.armR, P.armR); set(this.legL, P.legL); set(this.legR, P.legR); this.neck.rotation.set(-(P.neck?.[0] || 0) * D, (P.neck?.[2] || 0) * D, -(P.neck?.[1] || 0) * D); this.hip.rotation.set(-(P.hip?.[0] || 0) * D, (P.hip?.[2] || 0) * D, 0); this.hip.position.y = this.hip0 + (P.drop || 0) * U * this.s; }
}

// ---------------------------------------------------------------- history-bean flat figure (frames.npc / Fig)
const INK = '#12142a', HEADC = '#e9e6d8';
export const BEAN_PX = 420; // px per metre
export function makeBean(o = {}) {
  const W = 1.2, H = 1.75, c = document.createElement('canvas'); c.width = W * BEAN_PX; c.height = H * BEAN_PX; const g = c.getContext('2d'); const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshBasicMaterial({ map: T, transparent: false, alphaTest: 0.5, toneMapped: false, side: THREE.DoubleSide });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(W, H), mat); m.userData.keep = 1; m.userData.bean = { c, g, T, o, sig: '' }; m.castShadow = false; return m; }
export function drawBean(m, st) { const { c, g, T, o } = m.userData.bean, sig = JSON.stringify(st); if (m.userData.bean.sig === sig) return; m.userData.bean.sig = sig;
  const P = BEAN_PX, X = (x) => (x + 0.6) * P, Z = (z) => c.height - z * P; g.clearRect(0, 0, c.width, c.height); g.lineCap = g.lineJoin = 'round';
  const line = (pts, w, col = INK, taper = false) => { g.strokeStyle = col; g.lineWidth = w * P; g.beginPath(); pts.forEach((p, i) => { const x = X(p[0]), y = Z(p[1]); if (!i) g.moveTo(x, y); else if (pts.length > 2 && i < pts.length - 1) { const q = pts[i + 1]; g.quadraticCurveTo(x, y, (x + X(q[0])) / 2, (y + Z(q[1])) / 2); } else g.lineTo(x, y); }); g.stroke(); };
  const disc = (x, z, r, col, ink = 0.02, ry = r) => { g.beginPath(); g.ellipse(X(x), Z(z), r * P, ry * P, 0, 0, 7); g.fillStyle = col; g.fill(); if (ink) { g.lineWidth = ink * P; g.strokeStyle = INK; g.stroke(); } };
  const squ = st.squ ?? 1, lean = st.lean || 0, step = st.step || 0;
  if (!st.bust) for (const [x, d, ph] of [[-0.075, -1, 0], [0.075, 1, Math.PI]]) { const l = step ? Math.max(0, Math.sin(step + ph)) * 0.09 : 0, k = step ? 0.07 * Math.cos(step + ph) : 0; line([[x, 0.35], [x + d * 0.012 + k * 0.5, 0.17 + l * 0.6], [x + d * 0.004 + k, 0.02 + l]], 0.034); line([[x + k, 0.02 + l], [x + k + d * 0.085, 0.012 + l]], 0.038); }
  // body capsule (painted shine + crease)
  const w = o.w ?? 0.2, lo = 0.27, hi = 0.93, body = o.body || '#C26B3A'; g.beginPath(); for (let i = 0; i <= 48; i++) { const a = i / 48 * Math.PI * 2, cc = Math.cos(a), dd = Math.sin(a), k = 1.05 - 0.10 * dd, x = w * k * Math.sign(cc) * Math.abs(cc) ** 0.62, z = (lo + hi) / 2 + (hi - lo) / 2 * squ * Math.sign(dd) * Math.abs(dd) ** 0.62; const px = X(x + lean * (z - lo) * 0.3), pz = Z(z); i ? g.lineTo(px, pz) : g.moveTo(px, pz); } g.closePath(); g.fillStyle = body; g.fill(); g.lineWidth = 0.03 * P; g.strokeStyle = INK; g.stroke();
  line([[-w * 0.8, hi - 0.1], [-w * 0.88, (lo + hi) / 2], [-w * 0.84, lo + 0.13]], 0.026, 'rgba(255,255,255,.45)'); line([[-0.08, 0.9], [0, 0.82], [0.08, 0.9]], 0.012);
  const arm = (sh, hd, side) => { const mid = [(sh[0] + hd[0]) / 2, (sh[1] + hd[1]) / 2], d = [hd[0] - sh[0], hd[1] - sh[1]], L = Math.hypot(...d) || 1, n = [-d[1] / L, d[0] / L], e = [mid[0] + n[0] * 0.08 * (sh[0] < 0 ? 1 : -1), mid[1] + n[1] * 0.08 * (sh[0] < 0 ? 1 : -1)]; line([sh, e, hd], 0.036); disc(hd[0], hd[1], 0.04, INK, 0); };
  arm([-0.15, 0.82], st.la || [-0.21, 0.5]); arm([0.15, 0.82], st.ra || [0.21, 0.5]);
  // head: squircle, white->lavender radial, hair/cap on top
  const hz = 1.2; const gr = g.createRadialGradient(X(0.4 * 0.0 - 0.0), Z(hz), 0.14 * P, X(0), Z(hz), 0.34 * P); gr.addColorStop(0, HEADC); gr.addColorStop(1, '#bdb6d6');
  g.beginPath(); for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2, s_ = Math.sin(a); const x = 0.3 * Math.cos(a) * (1 + 0.045 * s_), z = hz + 0.3 * 1.06 * s_; i ? g.lineTo(X(x), Z(z)) : g.moveTo(X(x), Z(z)); } g.closePath(); g.fillStyle = gr; g.fill(); g.lineWidth = 0.03 * P; g.strokeStyle = INK; g.stroke();
  const hc = o.hair || '#5B3A29', poly = (pts, col, ink = 0.022) => { g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(X(p[0]), Z(p[1])) : g.moveTo(X(p[0]), Z(p[1]))); g.closePath(); g.fillStyle = col; g.fill(); g.lineWidth = ink * P; g.strokeStyle = INK; g.stroke(); }; const z = hz;
  if (o.style === 'flat') { poly([[-0.31, z + 0.13], [-0.28, z + 0.27], [-0.1, z + 0.35], [0.2, z + 0.34], [0.36, z + 0.27], [0.42, z + 0.2], [0.3, z + 0.17], [0, z + 0.19], [-0.25, z + 0.11]], o.capcol || '#5E6A7A'); line([[-0.14, z + 0.3], [0.12, z + 0.31]], 0.014, 'rgba(255,255,255,.8)'); }
  else if (o.style === 'bald') { for (const k of [-0.04, 0.02, 0.08]) line([[k, z + 0.3], [k - 0.02, z + 0.37], [k + 0.01, z + 0.4]], 0.01); }
  else if (o.style === 'curly') for (let k = 0; k < 7; k++) disc(-0.26 + k * 0.087, z + 0.25 + 0.05 * Math.sin(k * 2.1), 0.085, hc, 0.02);
  else if (o.style === 'bun') { disc(0, z + 0.33, 0.1, hc, 0.022); poly([[-0.3, z + 0.02], [-0.26, z + 0.2], [-0.1, z + 0.3], [0.12, z + 0.3], [0.27, z + 0.18], [0.3, z + 0.02], [0.18, z + 0.14], [-0.16, z + 0.15]], hc, 0.02); }
  // face2: kind + mouth
  const kind = st.kind || 'dot', look = st.look || 0, fx = 0.065 * look, dx = 0.082;
  for (const gg of [-1, 1]) { const ex = fx + gg * dx;
    if (kind === 'shock') { disc(ex, z + 0.03, 0.068, HEADC, 0.02); disc(ex + 0.006, z + 0.034, 0.021, INK, 0); line([[ex - 0.05, z + 0.15 + gg * 0.02], [ex + 0.05, z + 0.15 - gg * 0.02]], 0.03); continue; }
    if (kind === 'happy') { line([[ex - 0.05, z + 0.02], [ex, z + 0.065], [ex + 0.05, z + 0.02]], 0.02); continue; }
    disc(ex, z + 0.02, 0.026, INK, 0, 0.034);
    if (kind === 'angry') line([[ex - 0.055, z + 0.105 + gg * 0.04], [ex + 0.055, z + 0.105 - gg * 0.04]], 0.03);
    else if (kind === 'smug') { line([[ex - 0.05, z + 0.042], [ex + 0.05, z + 0.042]], 0.017); line([[ex - 0.058, z + 0.115], [ex + 0.058, z + 0.115 - gg * 0.006]], 0.026); }
    else line([[ex - 0.058, z + 0.115], [ex + 0.058, z + 0.115 + gg * 0.01]], 0.026); }
  const mx = fx, mz = z - 0.13, mo = st.mouth || 'flat';
  if (mo === 'flat') line([[mx - 0.05, mz], [mx + 0.05, mz]], 0.016); else if (mo === 'smile') line([[mx - 0.06, mz + 0.01], [mx, mz - 0.025], [mx + 0.06, mz + 0.01]], 0.016);
  else if (mo === 'open') { g.beginPath(); g.ellipse(X(mx), Z(mz), 0.05 * P, 0.045 * P, 0, 0, 7); g.fillStyle = INK; g.fill(); } else if (mo === 'o') disc(mx, mz, 0.04, INK, 0);
  if (o.stache) poly([[-0.13, z - 0.1 + 0.0], [-0.05, z - 0.06], [0, z - 0.075], [0.05, z - 0.06], [0.13, z - 0.1], [0.04, z - 0.115], [0, z - 0.1], [-0.04, z - 0.115]], hc, 0.012);
  T.needsUpdate = true; }
