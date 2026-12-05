// HARBOUR A/B TEST: identical sky/sea/ground (buildPlace bostonWharf, night), identical lighting rig, identical cameras and identical reference actor.
// variant 'old' = the stock harbour props (pier prop, scanned ship/crates/barrels, procedural buildings); 'new' = the same scene with those props replaced by Forma-generated assets (optional path).
import { buildPlace } from '../sets/place.js';
import { mk } from './tudor2_lib.js';
import { makeWorld } from '../web/world.js';
import { harbourDressing } from './forma_sets.js';
export const LOOK = { frame: 3, lum: 90, sat: 118, fixed: { exposure: 2.2, sat: 0.8 } };   // fixed grade: both variants are graded identically (no per-scene auto-calibration)
export const CAMS = [
  { id: 'establish', pos: [0.4, 2.3, 1.2], look: [-0.8, 2.0, 12], fov: 52 },
  { id: 'deck_low', pos: [0.2, 1.3, 5.6], look: [-0.4, 1.1, 11.5], fov: 46 },
  { id: 'crates', pos: [2.4, 1.5, 7.2], look: [0.4, 1.0, 10.2], fov: 42 },
  { id: 'hull', pos: [-2.6, 1.6, 5.6], look: [-7.5, 2.3, 12.5], fov: 50 },
  { id: 'piles', pos: [-0.8, 1.9, 14.9], look: [-3.6, 0.2, 10.4], fov: 55 },
  { id: 'aerial', pos: [4.8, 5.2, 3.6], look: [-3.0, 1.2, 12.2], fov: 50 },
  { id: 'shore', pos: [0.2, 1.7, 2.6], look: [0.4, 3.6, -12], fov: 54 },
  { id: 'stern', pos: [-3.4, 1.9, 5.4], look: [-6.5, 3.4, 22], fov: 48 },
];
export const REMOVE = ['pier', 'dutch_ship_large_01', 'Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02', 'wine_barrel_01', 'building', 'lampPost', 'derrick'];
export async function setup(ctx, variant) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'night', weather: 'clear', remove: variant === 'new' ? REMOVE : [] }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: (x, z) => z >= 6 && !(Math.abs(x) <= 3 && z <= 15.2) });
  lightRig(ctx, 'lanternHold', { subject: [0, 1.3, 10] });
  ctx.stats = { assets: 0, missing: [] };
  if (variant === 'new') {
    await harbourDressing(ctx, W, { ship: true });   // shared Forma dressing (scenes/forma_sets.js), includes the Forma ship for this A/B
  }
  const guard = mk(ctx, 'm1', 0.9, 9.0, Math.PI, { action: 'stand', emotion: 'focused', outfit: { garment: 'coat', color: '#1f2a3a', pants: '#1a1a22' } }, 1.12, 0); ctx.cast = { guard };
  ctx.dof.range.value = 1.0; ctx.dof.maxR.value = 2.0; ctx.caption('');
  return P;
}
export function frame(ctx, f) { const c = window.__CAM || CAMS[Math.min(CAMS.length - 1, Math.floor(f / 10))]; ctx.applyCam(ctx.camera, { pos: c.pos, look: c.look, fov: c.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
  if (!window.__SIMPLE) { Object.values(ctx.cast).forEach((c2, i) => ctx.life(c2, f / ctx.fps, i + 1)); ctx.W.snap(); } }
