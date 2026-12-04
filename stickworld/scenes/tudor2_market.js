// S13 (22.9-24.4 s) CALCUTTA BAZAAR: an ice stall, Tudor smiling, the camera rises and pulls back over the busy street.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
export const LOOK = { frame: 700, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'calcutta2', time: 'golden', weather: 'clear', remove: ['derrick', 'ship_pinnace'], extra: [
    { prop: 'stall', at: [-1.2, 5.0], rot: Math.PI, opts: { color: '#2a7ac8', goods: '#9fe0ff' } }, { prop: 'iceStack', on: 'stall', dx: 0, dz: 0, opts: { cols: 2, rows: 1, layers: 2 } }, { prop: 'stall', at: [2.8, 6.4], rot: Math.PI, opts: { color: '#d8402a' } }, { prop: 'stall', at: [-4.6, 7.6], rot: Math.PI * 0.9, opts: { color: '#e8a820', goods: '#d83a2a' } }, { prop: 'parasol', at: [0.8, 3.2] }] }); ctx.P = P;
  ctx.activity.smoke([6, 4, 3], { n: 10, h: 3, size: 0.4, wind: [0.8, 0, 0.2], rate: 0.2, color: '#d8c8b0' });
  ctx.cast = { tudor: mk(ctx, 'tudor', -1.2, 3.8, Math.PI * 1.08, { emotion: 'happy', hands: { L: 'rest:hip', R: 'wave' } }, 1.08), c2: mk(ctx, 'c2', 0.2, 4.4, Math.PI * 0.8, { hands: { R: 'hold:coin' } }), c3: mk(ctx, 'c3', -2.5, 4.3, Math.PI * 1.2), c4: mk(ctx, 'c4', 1.5, 3.0, Math.PI * 0.5), c1: mk(ctx, 'c1', 3.4, 4.6, Math.PI * 1.3), c5: mk(ctx, 'c5', -3.8, 6.0, Math.PI * 0.9) };
  ctx.walks = [ctx.walker(ctx, ctx.cast.c4, { path: [[1.5, 3.0], [-3.0, 2.0], [-6, 3.0]], speed: 1.0, t0: 22.9 }), ctx.walker(ctx, ctx.cast.c1, { path: [[3.4, 4.6], [5.5, 6.5], [7, 9]], speed: 0.9, t0: 22.9 })];
  await directed(ctx, { S13: { rig: 'crane', from: [0.2, 1.7, -0.6], to: [3.0, 4.6, -3.2], look: [-1.0, 1.3, 4.4], look1: [-0.6, 1.5, 5.6], fov: 50, move: { at: 0.05, dur: 1.4 }, fg: [P.placed.parasol] } });
  ctx.mustSee([]); look(ctx, { sat: 1.12 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; ctx.walks.forEach(w => w(t)); runDirected(ctx, t); Object.values(ctx.cast).forEach((c, i) => ctx.life(c, t, i + 2)); }
