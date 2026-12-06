// MATCH rows: recreate a skill pack's example shots in our engine (custom primitive sets + inked 2D cards + toonWorld), one panel = 10 frames.
import * as THREE from 'three';
import { toonWorld } from '../web/toonworld.js';
export const M = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9 });
export function box(ctx, w, h, d, x, y, z, col, o = {}) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), o.mat || M(col)); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; Object.assign(m.userData, o.ud || {}); ctx.scene.add(m); return m; }
export function cyl(ctx, r, h, x, y, z, col, o = {}) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r, o.r2 ?? r, h, o.seg || 24), o.mat || M(col)); m.position.set(x, y, z); if (o.rx) m.rotation.x = o.rx; m.castShadow = m.receiveShadow = true; Object.assign(m.userData, o.ud || {}); ctx.scene.add(m); return m; }
export const tex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
export const keep = (c) => new THREE.MeshStandardMaterial({ map: c, roughness: 0.9 });
export function lights(ctx, { sky = 0xbcd0ff, ground = 0x302840, hemi = 1.2, sun = 0xfff0d8, sunI = 2.2, pos = [6, 12, 8], bg = 0x101840 } = {}) {
  ctx.scene.background = new THREE.Color(bg); ctx.scene.environment = null;
  ctx.scene.add(new THREE.HemisphereLight(sky, ground, hemi)); const d = new THREE.DirectionalLight(sun, sunI); d.position.set(...pos); d.castShadow = true; d.shadow.mapSize.set(2048, 2048);
  Object.assign(d.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 80 }); ctx.scene.add(d); return d; }
// shots: [{ cap, pos, look, fov, a:{ name:[x,z,yaw,action,emotion,y?] } }]; setup(ctx) builds the set + ctx.cast (cards)
export function match({ setup, shots, look = {}, toon = {} }) {
  const build = async (ctx) => { await setup(ctx); toonWorld(ctx, Object.assign({ sat: 1.25, ink: 0.003, skip: (m) => m.userData.keep }, toon));
    ctx.dof.range.value = look.dofRange ?? 1.6; ctx.dof.maxR.value = look.dofMax ?? 2.2; ctx.caption(''); window.__PASSES.inkPass.uniforms.strength.value = look.ink ?? 0.9; if (look.sat) ctx.grade.sat && (ctx.grade.sat.value = look.sat); return null; };
  const frame = (ctx, f) => { const k = Math.min(shots.length - 1, Math.floor(f / 10)), S = shots[k];
    for (const [n, card] of Object.entries(ctx.cast)) { const a = S.a && S.a[n]; const sp = card.userData.spec; if (!a) { if (card.userData.y0 === undefined) card.userData.y0 = card.position.y; card.position.set(900, -50, 900); continue; }
      if (card.userData.y0 === undefined) card.userData.y0 = card.position.y; card.position.set(a[0], card.userData.y0 + (a[5] ?? 0), a[1]); sp.yaw = a[2]; sp.action = a[3]; sp.emotion = a[4]; sp.t = a[3] === 'walk' ? 0.35 : 0; sp.blend = undefined; ctx.life(card, 0.5 + k, k + n.length); }
    ctx.applyCam(ctx.camera, { pos: S.pos, look: S.look, fov: S.fov, roll: S.roll || 0 }); ctx.dof.focus.value = Math.hypot(...S.pos.map((v, i) => v - S.look[i])); ctx.caption(S.w || ''); };
  return { build, frame, PANELS: shots.map(s => ({ cap: s.cap })), shots };
}
