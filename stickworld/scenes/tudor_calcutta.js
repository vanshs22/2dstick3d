// TAKE C (11.9-21.2 s): Calcutta dock in blazing sun. Time jump into it = white flash. Boat arrives, crowd stares at the ice, payoff burst on the block,
// pull to the cause (stacks of ice still frozen), slow push on the packed block while the narrator explains the sawdust.
import { buildPlace } from '../sets/place.js';
import { words, LOOK as CAST, planCamera, runCamera } from './tudor_lib.js';
import { iceStack, icePacked } from './tudor_props.js';
export const LOOK = { frame: 480, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, card, dof, ink, bloom, grade } = ctx;
  ctx.words = await words();
  const P = await buildPlace(ctx, { archetype: 'calcutta', time: 'day' }); ctx.P = P;
  const Y = 0.41, L = (k, x, z, yaw, extra = {}, sc = 1) => card(Object.assign({ action: 'stand', yaw, emotion: 'shocked' }, CAST[k], extra), x, z, { y: Y, scale: sc });
  const block = icePacked(THREE); block.position.set(0.1, Y, 6.2); ctx.scene.add(block);             // the packed block, on the pier, at the crowd's feet
  const st = iceStack(THREE, { cols: 2, rows: 2, layers: 3 }); st.position.set(-1.7, Y, 8.8); ctx.scene.add(st);   // what survived: stacks on the dock
  ctx.cast = {
    c1: L('c1', -0.8, 7.5, Math.PI + 0.15, { emotion: 'shocked', hands: { L: 'rest:chin' } }), c2: L('c2', -0.25, 8.0, Math.PI, { emotion: 'shocked', hands: { R: 'rest:cheek' } }),
    c3: L('c3', 0.45, 7.5, Math.PI - 0.1, { emotion: 'shocked' }), c4: L('c4', 1.0, 8.1, Math.PI - 0.2, { emotion: 'happy' }), c5: L('c5', 1.55, 7.5, Math.PI - 0.3, { emotion: 'shocked', hands: { L: 'rest:hip' } }),
  };
  const v = (x, y, z) => [x, y, z];
  planCamera(ctx, [{ from: 11.9, to: 21.4, start: { pos: v(1.8, 1.8, 0.2), look: v(-1.0, 1.7, 8.0), fov: 52 }, moves: [
    { at: 14.9, dur: 1.5, why: 'the crowd stared: push toward the crowd', to: { pos: v(0.5, 1.55, 2.6), look: v(0.4, 1.35, 7.6), fov: 44 } },
    { at: 16.6, dur: 0.4, burst: true, why: 'payoff: the ice is whole (look down into the crate)', to: { pos: v(0.3, 1.5, 4.4), look: v(0.1, 1.05, 6.2), fov: 38 } },
    { at: 18.2, dur: 1.4, why: 'cause and effect: pull out to the stacks that survived', to: { pos: v(1.0, 1.7, 2.9), look: v(-0.4, 1.0, 7.6), fov: 42 } },
    { at: 21.0, dur: 2.2, why: 'you see: slow push on the block packed in sawdust', to: { pos: v(0.7, 1.5, 3.2), look: v(0.1, 1.05, 6.2), fov: 40 } } ] }]);
  ctx.mustSee([]); dof.range.value = 1.2; dof.maxR.value = 3; ink.width.value = 1.5; ink.strength.value = 0.85; bloom.strength = 0.3; bloom.threshold = 1.1; grade.sat.value = 1.1;
  ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const t = f / ctx.fps, C = ctx.cast; runCamera(ctx, t);
  Object.entries(C).forEach(([k, c], i) => ctx.life(c, t, i + 3));
  C.c4.userData.spec.emotion = t < 16.9 ? 'shocked' : 'happy';   // the gasp turns into delight when the ice survives
}
