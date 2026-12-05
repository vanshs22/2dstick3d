// 5 s continuous test shot: Milo and Zara walk along the sidewalk, camera dollies beside them. Same real-world town as storyG.
import { build as buildG } from './storyG_street.js';
export const LOOK = { fixed: { exposure: 0.62, sat: 1.0 } };
export const PANELS = [];
export const build = buildG;
const FPS = 30, SPEED = 1.25;   // m/s
export function frame(ctx, f) {
  const t = f / FPS, d = SPEED * t, z = 6.3;
  const A = { milo: { x: -6.2 + d, sc: 0.8, e: 'happy' }, zara: { x: -4.9 + d, sc: 0.9, e: 'talk' } };
  for (const [n, card] of Object.entries(ctx.cast)) { const sp = card.userData.spec, a = A[n];
    if (!a) { card.position.set(-6, -50, 0); continue; }
    card.position.x = a.x; card.position.z = z + (n === 'zara' ? 0.35 : 0); sp.yaw = 1.15; sp.action = 'walk'; sp.emotion = a.e; sp.t = d / (0.588 * a.sc); sp.blend = undefined; sp.hold = null;
    ctx.life(card, 0.5 + t, n.length); }
  ctx.W.snap();
  const cx = -8.0 + d * 0.85, pos = [cx, 1.3, 11.0 - t * 0.25], look = [-5.6 + d, 1.15, z];
  ctx.applyCam(ctx.camera, { pos, look, fov: 52, roll: 0 }); ctx.dof.focus.value = Math.hypot(pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]);
}
