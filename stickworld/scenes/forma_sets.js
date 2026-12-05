// Shared Forma set dressing (optional: every asset falls back to nothing if Forma GLBs are missing, callers keep their old props then).
// harbourDressing(ctx, W, { ship, crates }) -> { put, crateGroup(...) }. Units metres; pier deck top 0.91; sea at z>=6.
import { formaAsset, placeForma, registerForma } from '../web/formaAssets.js';
export const WHARF_REMOVE = ['pier', 'Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02', 'wine_barrel_01', 'building', 'lampPost', 'derrick'];   // stock props the Forma set replaces (ship kept: the scanned hull is better)
export function formaPutter(ctx, W, style = 'nightHarbour') {
  const { THREE, scene } = ctx; ctx.stats = ctx.stats || { assets: 0, missing: [] };
  return async (name, params, x, z, o = {}) => {
    const g = await formaAsset(THREE, name, params, { style, lights: o.lights, ...o.asset }); if (!g) { ctx.stats.missing.push(name); return null; }
    placeForma(g, W, x, z, { y: o.y, yaw: o.yaw || 0, scale: o.scale || 1 }); g.traverse(m => { if (m.isMesh) { m.castShadow = o.asset?.cast !== false; m.receiveShadow = true; } }); scene.add(g); ctx.stats.assets++; return g;
  };
}
export async function harbourDressing(ctx, W, { ship = false, crates = true } = {}) {
  const put = ctx.formaPut = formaPutter(ctx, W), D = 0.91;
  const pier = await put('pier', { len: 10.2, wid: 6.0, deckTop: D }, 0, 5.0, { y: 0 }); if (pier) registerForma(W, pier);
  if (ship) { await put('ship', {}, -8.6, 15.5, { y: 0, yaw: 0, lights: true }); }
  const bl = [['building', { w: 7, d: 5, floors: 3, wall: 'brick', seed: 5 }, -9, -9], ['building', { w: 8, d: 5, floors: 2, wall: 'brick', roof: 'gable', bays: 4, seed: 9 }, 5, -10], ['building', { w: 9, d: 5, floors: 4, wall: 'plaster', bays: 4, seed: 11 }, -1, -16],
    ['building', { w: 6, d: 5, floors: 2, wall: 'brick', roof: 'gable', bays: 3, seed: 14 }, -16, -12], ['building', { w: 7, d: 5, floors: 3, wall: 'plaster', bays: 3, seed: 17 }, 13, -14]];
  for (const [n, p, x, z] of bl) await put(n, p, x, z, { yaw: Math.PI });
  await put('lamp', { h: 3.4 }, -1.5, 3.5, { lights: true });
  for (const [x, z, s] of [[1.15, 11.0, 2], [-1.3, 7.1, 1], [-1.9, 7.2, 3]]) { const b = await put('barrel', { seed: s }, x, z, { y: D }); if (b) registerForma(W, b, { cover: false }); }   // solid but not hide-cover: the director treats cover obstacles as named story objects
  if (crates) for (const [s, x, z, yaw] of [[1, 1.3, 6.6, 0.3], [2, -1.2, 6.3, -0.2], [3, 1.9, 5.8, 0.1]]) { const c = await put('crate', { w: 0.9, d: 0.7, h: 0.7, seed: s }, x, z, { y: D, yaw }); if (c) registerForma(W, c, { cover: true }); }
  await put('rope', { kind: 'coil', coils: 4 }, 2.0, 12.3, { y: D });
  await put('rope', { kind: 'span', dx: 2.6, dy: 0, dz: 2.1, sag: 0.4 }, -2.7, 14.6, { y: D });
  await put('post', { kind: 'piling', h: 1.4, below: 1.8 }, 2.9, 15.1, { y: D - 0.2 });
  return put;
}
