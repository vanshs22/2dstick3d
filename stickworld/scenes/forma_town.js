// A whole sunny town street built ONLY from Forma assets (street slab, shopfront/house buildings, trees, cars, bus stop, lamps, clouds). Optional: returns { missing } when Forma is unavailable.
// Frame: road centre z=12, sidewalk z in [3,9] (top 0.15), building fronts at z=3 facing +z, far sidewalk z in [15,21]. x along the street.
import { formaPutter } from './forma_sets.js';
import { registerForma } from '../web/formaAssets.js';
import { realModel, realGround } from '../web/realEnv.js';
export async function townDressing(ctx, W, { style = 'dayClean' } = {}) {
  const put = ctx.formaPut = formaPutter(ctx, W, style), S = 0.15;
  const st = await put('street', { len: 90, road: 6, walk: 6 }, 0, 12, { y: 0 }); if (st) registerForma(W, st);
  // near row (fronts toward the street): bakery shop, houses, corner shop
  const row = [[-20, { w: 8, floors: 3, wall: 'brick_b', bays: 3, seed: 21, roof: 'flat' }], [-13.5, { w: 8, floors: 2, wall: 'stucco', bays: 3, seed: 22, roof: 'gable' }], [-6, { w: 8, floors: 2, wall: 'stucco_b', bays: 3, seed: 23, shop: true, roof: 'flat' }],
    [1.5, { w: 7, floors: 3, wall: 'brick', bays: 3, seed: 24, roof: 'flat' }], [9, { w: 8, floors: 2, wall: 'stucco', bays: 3, seed: 25, shop: true, roof: 'gable' }], [17, { w: 8, floors: 3, wall: 'brick_b', bays: 3, seed: 26, roof: 'flat' }], [24.5, { w: 7, floors: 2, wall: 'stucco_b', bays: 3, seed: 27, roof: 'gable' }]];
  for (const [x, p] of row) await put('building', { d: 6, litChance: 0.15, chimney: p.roof === 'gable', ...p }, x, 0, { yaw: Math.PI, y: S });
  // far row across the road (fronts toward -z)
  for (const [x, p] of [[-16, { w: 9, floors: 3, wall: 'brick', seed: 31, roof: 'flat' }], [-4, { w: 10, floors: 4, wall: 'stucco_b', seed: 32, roof: 'flat' }], [9, { w: 9, floors: 2, wall: 'brick_b', seed: 33, roof: 'gable' }], [22, { w: 10, floors: 3, wall: 'stucco', seed: 34, roof: 'flat' }]]) await put('building', { d: 6, litChance: 0.1, chimney: false, ...p }, x, 24, { yaw: 0, y: S });
  if (ctx.useReal) {   // scanned CC0 trees / lamps / hydrant instead of the Forma stand-ins
    for (const [x, z, h, yaw] of [[-17, 8.3, 7.2, 0.4], [-10.5, 8.3, 6.4, 2.1], [14.5, 8.3, 6.8, 5.2], [-30, 18, 8, 1], [31, 18, 7.5, 3]]) { const t = await realModel('island_tree_02', { h, yaw, x, z, y: S, scene: ctx.scene }); W.obstacles.push({ obj: t, box: new ctx.THREE.Box3().setFromCenterAndSize(new ctx.THREE.Vector3(x, 1.5, z), new ctx.THREE.Vector3(0.7, 3, 0.7)), name: 'tree', top: 3, cover: false, blocks: true }); }
    ctx.scene.add(await realGround(ctx));
    for (const x of [-14, -1.5, 16]) await realModel('street_lamp_01', { h: 5.2, yaw: Math.PI / 2, x, z: 15.4, y: S, scene: ctx.scene });
    await realModel('fire_hydrant', { h: 0.85, x: -4, z: 3.7, y: S, scene: ctx.scene }); await realModel('painted_wooden_bench', { w: 1.8, yaw: Math.PI, x: 19, z: 8.4, y: S, scene: ctx.scene });
  } else {
  for (const [x, k, sd] of [[-17, 'oak', 1], [-10.5, 'oak', 2], [2.5, 'oak', 3], [14.5, 'oak', 5], [-8, 'poplar', 6]]) { const t = await put('tree', { kind: k, h: k === 'oak' ? 6.6 : 9, crown: k === 'oak' ? 2.0 : 1.5, seed: sd }, x, k === 'oak' ? 8.3 : 16.6, { y: S }); if (t) registerForma(W, t, { cover: false }); }
  for (const [x, k, sd] of [[-24, 'pine', 7], [26, 'pine', 8], [-30, 'oak', 9], [31, 'oak', 10]]) await put('tree', { kind: k, h: 7, crown: 2.6, seed: sd }, x, 18, { y: S });
  for (const x of [-14, -1.5, 16]) { const l = await put('lamp', { h: 3.6 }, x, 8.5, { y: S }); if (l) registerForma(W, l, { cover: false }); }
  }
  const bs = await put('busstop', {}, 12.0, 5.2, { y: S, yaw: 0 }); if (bs) registerForma(W, bs, { cover: false });
  for (const [k, c, x, z, yaw] of [['sedan', 'red', -17, 10.6, Math.PI / 2], ['van', 'blue', -26, 10.5, -Math.PI / 2], ['bus', 'yellow', 14, 10.9, Math.PI / 2], ['sedan', 'white', 25, 10.6, -Math.PI / 2], ['sedan', 'green', -4, 13.7, -Math.PI / 2], ['van', 'blue', 32, 13.8, Math.PI / 2]]) { const car = await put('car', { kind: k, color: c, seed: Math.round(x) + 50 }, x, z, { y: 0, yaw }); if (car) registerForma(W, car, { cover: false }); }
  if (!ctx.useReal) for (const [x, z, sc, y] of [[-30, -90, 4, 60], [10, -140, 5, 75], [60, -110, 4, 55], [-80, -60, 3.5, 50], [25, 130, 4, 62], [-45, 120, 4.5, 70], [90, 40, 4, 58]]) await put('cloud', { w: 14, puffs: 8, seed: Math.round(Math.abs(x)) + 1 }, x, z, { y, scale: sc, asset: { cast: false, lod: 2 } });   // sky: real cloud geometry, lit by the scene sun
  return put;
}
