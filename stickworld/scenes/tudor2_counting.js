// S12 (21.2-22.9 s) COUNTING HOUSE: three merchants over the ledger, smiles fade.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look, react } from './tudor2_lib.js';
export const LOOK = { frame: 640, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'counting', time: 'morning', extra: [{ prop: 'ledger', on: 'small_wooden_table_01', dz: -0.15 }] }); ctx.P = P;
  const tbl = P.placed.small_wooden_table_01, led = P.placed.ledger;
  ctx.cast = { m1: mk(ctx, 'm1', -0.9, 3.1, Math.PI, { hands: { L: 'rest:chest' } }, 1.0), m2: mk(ctx, 'm2', -0.2, 3.35, Math.PI * 1.02, { hands: { R: 'rest:chin' } }, 1.0), m3: mk(ctx, 'm3', 0.6, 3.1, Math.PI * 0.95, { hands: { L: 'rest:hip' } }, 1.0) };
  const lamp = new THREE.PointLight('#ffc477', 10, 8, 1.6); lamp.position.set(-0.4, 2.4, 2.2); scene.add(lamp); ctx.activity.custom((t) => { lamp.intensity = 10 + Math.sin(t * 9) * 0.8 + Math.sin(t * 4.1); });
  ctx.activity.motes([-2, 2, 0.5, 2.8, 0.8, 4], { n: 70, size: 0.025, color: 0xffeac0 });
  await directed(ctx, { S12: { rig: 'dolly', from: [0.5, 1.5, 0.3], to: [-0.1, 1.45, 1.4], look: [-0.2, 1.3, 3.2], fov: 50, move: { at: 0.05, dur: 1.5 }, fg: [led, tbl] } });
  ctx.mustSee([]); look(ctx); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps, C = ctx.cast; runDirected(ctx, t); Object.values(C).forEach((c, i) => ctx.life(c, t, i + 5));
  // laughing at first (the memory of the pier), smiles fade as they read the number: staggered
  [['m1', 21.2], ['m2', 21.45], ['m3', 21.7]].forEach(([k, t0]) => { const sp = C[k].userData.spec; sp.emotion = t < t0 ? 'laugh' : t < t0 + 0.6 ? 'neutral' : 'shocked'; if (sp.emotion === 'laugh') C[k].userData.bob = (C[k].userData.bob || 0) + 0.01 * Math.abs(Math.sin(t * 12 + C[k].position.x)); }); }
