// S02 (1.6-3.0 s) tracking shot beside a worker carrying ice up the pier; S03 (3.0-4.9 s) orbit around three laughing merchants.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look, react } from './tudor2_lib.js';
import { iceBlock } from './tudor_props.js';
import * as P3 from './props3d.js';
export const LOOK = { frame: 50, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'wharf', time: 'sunset', weather: 'clear', extra: [{ prop: 'derrick', at: [1.1, 7.6], y: 0.41, rot: Math.PI, opts: { h: 6, boom: 3.8 } }, { prop: 'barrel', at: [-1.2, 6.4], y: 0.41 }, { prop: 'crate', at: [1.2, 5.6], y: 0.41 }, { prop: 'barrel', at: [-1.35, 6.6], y: 0.41 }, { prop: 'barrel', at: [-1.35, 8.2], y: 0.41 }, { prop: 'crate', at: [-1.3, 9.6], y: 0.41 }, { prop: 'barrel', at: [1.15, 4.85] }, { prop: 'crate', at: [2.4, 5.3] }, { prop: 'barrel', at: [3.1, 4.8] }] }); ctx.P = P; ctx.activity.fall([-8, 8, 0, 7, -2, 16], { n: 900, speed: 0.6 });
  const der = P.placed.derrick, hook = der.children[0].userData.hook, blk = iceBlock(THREE); blk.position.set(0, -0.55, 0); hook.add(blk);
  ctx.activity.custom((t) => { const k = 0.5 + 0.5 * Math.sin(t * 0.9); hook.position.y = (hook.userData.y0 ??= hook.position.y) + k * 1.0; });
  ctx.activity.gulls([0, 0, 12], { n: 3, radius: 7, height: 6.5 });
  const fgBar = P.placed.barrel, fgCrate = P.placed.crate;
  ctx.cast = { w1: mk(ctx, 'w1', -0.7, 5.0, 0, { hands: { R: 'hold:box' } }, 1.0, 0.41),
    m1: mk(ctx, 'm1', 1.3, 3.0, Math.PI * 0.55, { hands: { L: 'rest:belly' } }), m2: mk(ctx, 'm2', 2.2, 3.7, Math.PI * 0.4, { hands: { R: 'rest:belly' } }), m3: mk(ctx, 'm3', 3.0, 3.1, Math.PI * 0.3, { hands: { L: 'rest:hip' } }),
    tudor: mk(ctx, 'tudor', 4.7, 4.2, Math.PI * 1.05, { emotion: 'focused', hands: { L: 'rest:hip' } }, 1.08) };
  ctx.walk = ctx.walker(ctx, ctx.cast.w1, { path: [[-0.7, 4.8], [-0.7, 13.2]], speed: 1.45, t0: 0.6 });
  await directed(ctx, {
    S02: { rig: 'track', subject: 'w1', offset: [-2.7, 0.2, -0.2], height: 1.3, lead: 0.4, lookDy: 0.0, fov: 50, move: { at: 0, dur: 1.4 }, fg: P.placed.all.filter(e => (e.o.position.x < -1.2 && e.o.position.z > 6)).map(e => e.o) },
    S03: { rig: 'orbit', center: [2.2, 1.4, 3.4], radius: 2.7, height: 1.4, a0: -42, a1: 18, fov: 50, move: { at: 0.15, dur: 1.5, ease: 'out' }, autoFg: [{ make: (T) => P3.barrel(T), q: 0.1, along: 2.2, lateral: 0.6, y: 0 }], fg: P.placed.all.filter(e => (e.id === 'barrel' || e.id === 'crate' || e.o.userData.model === 'crate') && e.o.position.z > 4.5 && e.o.position.x > 1).map(e => e.o) } });
  ctx.mustSee([]); look(ctx); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps, C = ctx.cast; ctx.walk(t); runDirected(ctx, t); Object.values(C).forEach((c, i) => ctx.life(c, t, i + 3));
  react(C.m1, t, 3.2, 1.7, 'laugh'); react(C.m2, t, 3.45, 1.5, 'laugh'); react(C.m3, t, 3.65, 1.3, 'laugh'); C.tudor.userData.spec.emotion = 'focused'; }
