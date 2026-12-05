// FILM E: DIALOGUE in an interior (counting house, window light). Same engine as film D: only the world differs.
import { buildPlace } from '../sets/place.js';
import { mk } from './tudor2_lib.js';
import { direct, play } from './film_lib.js';
import { makeWorld } from '../web/world.js';
export const LOOK = { frame: 40, lum: 100, sat: 118 };
export const NARRATION = 'The merchant asked the clerk about the ice shipment. The nervous clerk replied that the ship was late. The merchant shouted at him. The clerk walked to the window and pointed at the harbour. The merchant said nothing and stared at the harbour.';
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'counting', time: 'morning' }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { refY: 1.0 });
  lightRig(ctx, 'countingHouse', { subject: [0, 1.3, 2.2] });
  for (const id of ['small_wooden_table_01', 'Shelf_01', 'dining_chair_02']) if (P.placed[id]) W.obstacle(P.placed[id], { blocks: true, name: id });
  ctx.cast = { merchant: mk(ctx, 'm2', -0.75, 2.9, Math.PI / 2, { action: 'stand', emotion: 'focused', hands: { L: 'rest:hip' } }, 1.12, 0), clerk: mk(ctx, 'w1', 0.55, 2.8, -Math.PI / 2, { action: 'stand', emotion: 'worried', outfit: { garment: 'sweater', color: '#6a7a4a' } }, 0.92, 0) };
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); };
  const world = { actors: ['merchant', 'clerk'], objects: ['table', 'window'], alias: {}, objAlias: { table: /table|shipment/, window: /window|harbour/ }, head,
    centre: (n) => n === 'table' ? new THREE.Vector3(-0.4, 0.9, 2.2) : n === 'window' ? new THREE.Vector3(1.4, 1.5, 4.3) : head(n), size: (n) => 0.8,
    clamp: (p) => { p[0] = Math.max(-2.3, Math.min(2.3, p[0])); p[1] = Math.max(1.1, Math.min(2.1, p[1])); p[2] = Math.max(0.15, Math.min(p[2], 4.0)); },
    paths: { clerk: [[[0.55, 2.8], [1.4, 3.9]]] } };
  await direct(ctx, { narration: NARRATION, world, fov: 58, sizeScale: 1.7, wps: 3.0, bounds: [-2.4, 0, 2.4, 4.3], profiles: { merchant: 'angry', clerk: 'nervous' }, look: { dofRange: 1.2, dofMax: 2.0 } });
  return P;
}
export function frame(ctx, f) { play(ctx, f); }
