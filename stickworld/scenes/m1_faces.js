// M1: expression sheet. frame f -> character (f / 10 % 4) shows expression (f % 10) in close-up.
import { loadGlb, Char3D } from '../web/char3d.js';
import { EXPR } from '../web/face.js';
import { realSky } from '../web/realEnv.js';
export const LOOK = { fixed: { exposure: 0.7, sat: 1.0 } };
export const NAMES = Object.keys(EXPR);
export async function build(ctx) {
  const { THREE, scene } = ctx; await realSky(ctx); window.__PASSES.inkPass.uniforms.strength.value = 0;
  const cast = await (await fetch('/assets/char3d/cast.json')).json(); ctx.chars = [];
  for (const [k, v] of Object.entries(cast)) { const c = new Char3D(await loadGlb(v.glb), { name: k }); c.addFace(v.spec); c.play('walk'); c.setTime(0); c.place(100 * ctx.chars.length, 0, 0); c.root.rotation.y = -Math.PI / 2 + 0.5; scene.add(c.root); ctx.chars.push(c); c.spec = v.spec; }
}
export function frame(ctx, f) {
  const ci = Math.floor(f / 10) % ctx.chars.length, c = ctx.chars[ci], e = NAMES[f % 10]; ctx.chars.forEach((o, i) => o.root.visible = i === ci);
  c.place(0, 0, 0); c.root.rotation.y = -Math.PI * 0.5 + 0.3; c.face.setTarget(e); c.face.cur = { ...c.face.target }; c.face.t = 0; c.face.blinkAt = 99; c.face.apply(); c.root.updateMatrixWorld(true);
  const hy = (1.48 * c.spec.h / 1.68) + c.spec.headR * 0.9; ctx.applyCam(ctx.camera, { pos: [0.05, hy + 0.02, 1.7], look: [0, hy - 0.02, 0], fov: 26, roll: 0 }); ctx.dof.range.value = 6; ctx.dof.maxR.value = 0.3; ctx.caption(c.spec.name + ' / ' + e);
}
