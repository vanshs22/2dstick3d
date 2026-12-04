// TAKE A (0-8.2 s) + TAKE D (20.8-24.5 s): Boston wharf in golden-hour winter. Storyboard + move table: films/tudor/storyboard.md.
//   A: hook (burst push into the ice = the odd act) -> pull to show the ship -> merchants laugh (burst) -> pull to see the doubt ->
//      push to Tudor's calm face.   D: echo of the laugh shot, now flat faces -> pull out: Tudor smiling, the trade goes on.
import { buildPlace } from '../sets/place.js';
import { words, LOOK as CAST, planCamera, runCamera, laugh } from './tudor_lib.js';
import { snow } from './lib.js';
import { beat } from '../web/motion.js';
export const LOOK = { frame: 60, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, card, dof, ink, bloom, grade } = ctx;
  const W = ctx.words = await words();
  const P = await buildPlace(ctx, { archetype: 'wharf', time: 'sunset', weather: 'clear' }); ctx.P = P;
  ctx.activity.fall([-8, 8, 0, 7, -2, 14], { n: 900, speed: 0.6 });   // flakes by hand: weather:'snow' would grey the whole palette
  const L = (k, x, z, yaw, extra = {}, sc = 1) => card(Object.assign({ action: 'stand', yaw, emotion: 'neutral' }, CAST[k], extra), x, z, { scale: sc });
  const A = Math.PI / 2 + 0.65, B = -Math.PI / 2 - 0.65;   // facing screen-left / screen-right, turned toward the camera
  ctx.cast = {
    tudor: L('tudor', 0.0, 2.5, Math.PI - 0.5, { emotion: 'focused', hands: { L: 'rest:hip' } }, 1.08),   // foreground: Tudor, turned toward the merchants behind him
    m1: L('m1', 1.1, 4.3, Math.PI + 0.4, { hands: { L: 'rest:belly' } }), m2: L('m2', 1.8, 4.7, Math.PI + 0.4, { hands: { R: 'rest:belly' } }), m3: L('m3', 2.4, 4.2, Math.PI + 0.4, { hands: { L: 'rest:hip' } }),
    w1: L('w1', -2.4, 4.4, Math.PI / 2 + 0.5, { hands: { R: 'hold:box' } }), w2: L('w2', -3.5, 3.0, Math.PI * 1.5 - 0.5, { hands: { L: 'rest:hip' } }),   // workers by the quay, OUT of the path of the India pan
  };
  const near = ctx.nearStack = (await import('../scenes/tudor_props.js')).iceStack(THREE, { cols: 2, rows: 2, layers: 3 }); near.position.set(-1.9, 0, 1.3); ctx.scene.add(near);   // the foreground ice the hook dives into
  const v = (x, y, z) => [x, y, z];
  planCamera(ctx, [
    { from: 0, to: 8.4, start: { pos: v(0.6, 1.55, -2.2), look: v(-0.4, 1.3, 3.0), fov: 52 }, moves: [
      { at: 0.8, dur: 0.4, burst: true, why: 'the odd act: dive into the ice', to: { pos: v(-0.6, 1.1, -0.5), look: v(-1.9, 0.75, 1.3), fov: 40 } },
      { at: 2.4, dur: 1.6, why: 'India: pan up and along the quay to the ship it will board', to: { pos: v(-0.3, 2.0, -0.2), look: v(-3.0, 2.6, 7.0), fov: 38 } },
      { at: 3.9, dur: 0.4, burst: true, why: 'the laugh: crash into the merchants', to: { pos: v(1.6, 1.5, 1.8), look: v(1.8, 1.45, 4.4), fov: 42 } },
      { at: 5.5, dur: 1.4, why: 'the doubt: pull back, Tudor small against them', to: { pos: v(1.0, 1.6, -2.4), look: v(1.0, 1.4, 3.5), fov: 52 } },
      { at: 7.7, dur: 1.5, why: 'melt, flood, sink: push to Tudor, calm', to: { pos: v(-0.3, 1.5, -1.4), look: v(0.0, 1.55, 2.5), fov: 42 } } ] },
    { from: 20.8, to: 24.6, start: { pos: v(1.6, 1.5, 1.8), look: v(1.8, 1.45, 4.4), fov: 42 }, moves: [
      { at: 22.3, dur: 1.2, why: 'flat faces: slow push', to: { pos: v(1.6, 1.5, 2.3), look: v(1.8, 1.45, 4.4), fov: 40 } },
      { at: 24.0, dur: 1.5, why: 'best market: pull out, Tudor smiling, the trade goes on', to: { pos: v(0.6, 1.6, -1.6), look: v(0.6, 1.4, 3.5), fov: 48 } } ] },
  ]);
  ctx.mustSee([]);
  dof.range.value = 1.2; dof.maxR.value = 3; ink.width.value = 1.5; ink.strength.value = 0.85; bloom.strength = 0.3; bloom.threshold = 1.1; grade.sat.value = 1.1;
  ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const t = f / ctx.fps, W = ctx.words, C = ctx.cast; runCamera(ctx, t);
  Object.entries(C).forEach(([k, c], i) => ctx.life(c, t, i + 1));
  for (const k of ['m1', 'm2', 'm3']) { const sp = C[k].userData.spec;
    sp.emotion = t < 3.0 ? 'neutral' : t < 8.4 ? 'laugh' : t < 21.3 ? 'neutral' : t < 22.6 ? 'shocked' : 'focused';   // laugh at 'merchants', flat faces after 'stopped laughing'
    if (sp.emotion === 'laugh') C[k].userData.bob = (C[k].userData.bob || 0) + 0.012 * Math.abs(Math.sin((t - 3) * 12 + C[k].position.x)); }
  C.tudor.userData.spec.emotion = t < 22.7 ? 'focused' : 'happy';
}
