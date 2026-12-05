// HARBOUR A/B TEST: identical sky/sea/ground (buildPlace bostonWharf, night), identical lighting rig, identical cameras and identical reference actor.
// variant 'old' = the stock harbour props (pier prop, scanned ship/crates/barrels, procedural buildings); 'new' = the same scene with those props replaced by Forma-generated assets (optional path).
import { buildPlace } from '../sets/place.js';
import { mk } from './tudor2_lib.js';
import { makeWorld } from '../web/world.js';
import { formaAsset, placeForma, registerForma } from '../web/formaAssets.js';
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
    const put = async (name, params, x, z, o = {}) => { const g = await formaAsset(THREE, name, params, { style: 'nightHarbour', lights: o.lights, ...o.asset }); if (!g) { ctx.stats.missing.push(name); return null; } placeForma(g, W, x, z, { y: o.y, yaw: o.yaw || 0, scale: o.scale || 1 }); g.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); scene.add(g); ctx.stats.assets++; return g; };
    ctx.formaPut = put;
    const pier = await put('pier', { len: 10.2, wid: 6.0, deckTop: 0.91 }, 0, 5.0, { y: 0 }); if (pier) registerForma(W, pier);
    const ship = await put('ship', {}, -8.6, 15.5, { y: 0, yaw: 0, lights: true, lightScale: 1 });   // bow toward +z, hull alongside the pier
    const bl = [['building', { w: 7, d: 5, floors: 3, wall: 'brick', seed: 5 }, -9, -9, 0], ['building', { w: 8, d: 5, floors: 2, wall: 'brick', roof: 'gable', bays: 4, seed: 9 }, 5, -10, 0], ['building', { w: 9, d: 5, floors: 4, wall: 'plaster', bays: 4, seed: 11 }, -1, -16, 0]];
    for (const [n, p, x, z, yaw] of bl) await put(n, p, x, z, { yaw: Math.PI });   // fronts face the harbour (+z)
    await put('lamp', { h: 3.4 }, -1.5, 3.5, { lights: true });
    // dock dressing on the pier: crates, barrels, bollards come with the pier
    const D = 0.91; for (const [s, x, z, yaw] of [[1, 1.3, 6.6, 0.3], [2, -1.2, 6.3, -0.2], [3, 1.9, 5.8, 0.1]]) { const c = await put('crate', { w: 0.9, d: 0.7, h: 0.7, seed: s }, x, z, { y: D, yaw }); if (c) registerForma(W, c, { cover: true }); }
    for (const [x, z, s] of [[1.15, 11.0, 2], [-1.3, 7.1, 1], [-1.9, 7.2, 3]]) { const b = await put('barrel', { seed: s }, x, z, { y: D }); if (b) registerForma(W, b, { cover: true }); }
    const cs = [[0, 9.6, 0.0, 1.5], [0.9, 9.7, 0.25, 1.5], [0.35, 9.65, 0.5, 1.2]]; let k = 0; for (const [x, z, , sc] of cs) { const c = await put('crate', { w: 1.2, d: 0.9, h: 0.9, seed: 20 + k }, x - 0.6, z, { y: D + (k === 2 ? 0.9 : 0), yaw: 0.05 * k }); if (c) registerForma(W, c, { cover: true }); k++; }
    await put('rope', { kind: 'coil', coils: 4 }, 2.0, 12.3, { y: D });
    await put('rope', { kind: 'span', dx: 2.6, dy: 0, dz: 2.1, sag: 0.4 }, -2.7, 14.6, { y: D });   // pier-head to the ship (rope spans the gap)
    await put('post', { kind: 'piling', h: 1.4, below: 1.8 }, 2.9, 15.1, { y: D - 0.2 });
  }
  const guard = mk(ctx, 'm1', 0.9, 9.0, Math.PI, { action: 'stand', emotion: 'focused', outfit: { garment: 'coat', color: '#1f2a3a', pants: '#1a1a22' } }, 1.12, 0); ctx.cast = { guard };
  ctx.dof.range.value = 1.0; ctx.dof.maxR.value = 2.0; ctx.caption('');
  return P;
}
export function frame(ctx, f) { const c = window.__CAM || CAMS[Math.min(CAMS.length - 1, Math.floor(f / 10))]; ctx.applyCam(ctx.camera, { pos: c.pos, look: c.look, fov: c.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
  if (!window.__SIMPLE) { Object.values(ctx.cast).forEach((c2, i) => ctx.life(c2, f / ctx.fps, i + 1)); ctx.W.snap(); } }
