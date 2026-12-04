// RIG PROOF: the same set and subject filmed four ways (lens zoom / dolly with foreground / orbit / side-tracking a walker).
// frames: shot k occupies frames [k*75, k*75+74]. Run: FAST=1 node render.mjs cine_test 0-299 out/ct ; then tools/ref_study.py on each clip.
import { buildPlace } from '../sets/place.js';
import { LOOK as CAST } from './tudor_lib.js';
import { makeRig, lintShotRig } from '../web/cinema.js';
import { walker } from '../web/walker.js';
export const LOOK = { frame: 10, lum: 111, sat: 123 };
const SHOTS = [
  { id: 'zoom', t0: 0, t1: 2.5, rig: 'static', at: [0, 1.5, -1.2], look: [0, 1.35, 3.5], fov: 52, fov1: 30, deliberateLens: true, move: { at: 0.2, dur: 1.8 } },
  { id: 'dolly', t0: 2.5, t1: 5, rig: 'dolly', from: [0, 1.5, -1.2], to: [0, 1.35, 1.9], look: [0, 1.35, 3.5], fov: 52, move: { at: 0.2, dur: 1.8 } },
  { id: 'orbit', t0: 5, t1: 7.5, rig: 'orbit', center: [0, 1.35, 3.5], radius: 2.6, height: 1.5, a0: -40, a1: 40, fov: 52, move: { at: 0.2, dur: 2.0 } },
  { id: 'track', t0: 7.5, t1: 10, rig: 'track', subject: 'walker', offset: [2.4, 0.1, 0.4], height: 1.35, fov: 52, move: { at: 0, dur: 2.5 } },
];
export async function build(ctx) {
  const { THREE, card, dof, ink, bloom, grade } = ctx;
  const P = await buildPlace(ctx, { archetype: 'wharf', time: 'sunset', weather: 'clear' }); ctx.P = P;
  const mk = (k, x, z, yaw, extra = {}) => card(Object.assign({ action: 'stand', yaw, emotion: 'neutral' }, CAST[k], extra), x, z, { scale: 1.05 });
  ctx.cast = { tudor: mk('tudor', 0, 3.5, Math.PI), walker: mk('m1', -2.8, 2.2, Math.PI / 2), m2: mk('m2', 1.4, 5.0, Math.PI), m3: mk('m3', -1.3, 5.6, Math.PI) };
  ctx.walk = walker(ctx, ctx.cast.walker, { path: [[-2.8, 2.2], [3.0, 2.2]], speed: 1.1, t0: 7.5, faceTo: 'tudor' });
  const fg = [];
  const lampP = P.placed.lampPost; ctx.named = {};
  for (const [id, x, z] of [['barrel', -0.75, 0.3], ['crate', 0.8, -0.1], ['barrel', 0.6, 1.2], ['barrel', -1.0, 2.4], ['barrel', 0.95, 4.35], ['crate', -0.85, 4.55], ['barrel', -1.7, 0.95], ['crate', 0.5, 0.9], ['barrel', 2.0, 0.85]]) { const o = new THREE.Group(); const pr = P3[id](THREE, {}); o.add(pr); o.position.set(x, 0, z); ctx.scene.add(o); o.updateMatrixWorld(true); fg.push(o); }
  ctx.fgObjs = fg; ctx.shots = SHOTS; ctx.mustSee([]);
  for (const s of SHOTS) for (const m of lintShotRig(ctx, s, { fg })) console.error('CAMERA ISSUE ' + m);
  ctx.rigs = SHOTS.map(s => makeRig(ctx, s)); ctx.feetLog = { n: 0 };
  dof.range.value = 1.4; dof.maxR.value = 2.5; ink.width.value = 1.5; ink.strength.value = 0.85; bloom.strength = 0.3; bloom.threshold = 1.1; ctx.caption('');
  return P;
}
import * as P3 from './props3d.js';
export function frame(ctx, f) {
  const t = f / ctx.fps, k = Math.min(3, Math.floor(f / 75)), rig = ctx.rigs[k], c = rig(t);
  if (t >= 7.5) ctx.walk(t); ctx.applyCam(ctx.camera, c); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
  Object.values(ctx.cast).forEach((c, i) => ctx.life(c, t, i + 1));
  // foot-slide test on the walker: world x of the grounded foot(s) between consecutive frames, stance only
  const w = ctx.cast.walker, cv = w.userData.cv; if (cv && cv.anchors && w.userData.spec.action === 'walk') { const sc = w.userData.scale, A = cv.anchors, gw = w.geometry.parameters.width, gh = w.geometry.parameters.height;
    const foot = A.feet.map(p => { const l = new ctx.THREE.Vector3((p.x / 800 - 0.5) * gw, (0.5 - p.y / 1000) * gh, 0); return { y: p.y, w: w.localToWorld(l) }; });
    const prev = ctx.feetLog.prev; if (prev) foot.forEach((fp, i) => { if (fp.y > 965 && prev[i].y > 965) { const dx = fp.w.x - prev[i].w.x, dz = fp.w.z - prev[i].w.z, hd = w.userData.spec.yaw, along = dx * Math.sin(hd) + dz * Math.cos(hd); console.error(`FOOTSLIDE ${i} ${(Math.abs(along) * 1000).toFixed(1)} mm/frame body ${(1.1 / 30 * 1000).toFixed(1)}`); } });
    ctx.feetLog.prev = foot; }
}
