// prop readability sheet: close-ups of the kitchen dressing IN the real set (every utensil must read as itself)
import { buildPlace } from '../sets/place.js';
export async function build(ctx) {
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning' });
  ctx.dof.maxR.value = 0; ctx.ink.width.value = 1.4; ctx.ink.strength.value = 0.8; ctx.bloom.strength = 0.2; ctx.bloom.threshold = 1.2;
  ctx.P = P; return P;
}
const SHOTS = [['electric_stove', [0, 0.8, -1.1], [0, 0.45, 0]], ['utensilCrock', [0.15, 0.35, -0.9], [-0.15, 0.2, 0]], ['prepBoard', [0, 0.5, -0.8], [0.1, 0, 0]], ['hangingPans', [0.9, -0.1, 0], [0, -0.2, 0]]];   // target, camera offset, look offset
export function frame(ctx, f) { const [id, off, lk] = SHOTS[f], o = ctx.P.placed[id], c = new ctx.THREE.Box3().setFromObject(o).getCenter(new ctx.THREE.Vector3());
  ctx.camera.fov = 45; ctx.camera.position.set(c.x + off[0], c.y + off[1], c.z + off[2]); ctx.camera.lookAt(c.x + lk[0], c.y + lk[1], c.z + lk[2]); ctx.camera.updateProjectionMatrix(); ctx.caption(id); }
