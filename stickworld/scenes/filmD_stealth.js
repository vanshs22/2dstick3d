// FILM D (v2): STEALTH on the shared World. The scene supplies only: set, props (registered as obstacles/cover), cast, start positions, guard route, threat, narration.
// Positions come from the measured deck (web/world.js); hide spots from cover + the guard's eye; lift/carry/put-down from the story + object grips (scenes/film_lib.js).
import * as THREE_NS from 'three';
import { buildPlace } from '../sets/place.js';
import { mk } from './tudor2_lib.js';
import { crate } from './props3d.js';
import { WHARF_REMOVE, harbourDressing } from './forma_sets.js';
import { formaAsset } from '../web/formaAssets.js';
import { direct, play } from './film_lib.js';
import { makeWorld } from '../web/world.js';
export const LOOK = { frame: 30, lum: 90, sat: 118 };
export const NARRATION = 'Two boys crept onto the pier. The guard walked along the crates, and the nervous boy froze. The boys hid behind the crates. The guard stopped and searched the pier. The confident boy peeked out. The boys lifted the box and carried it away. At the end of the pier they put it down.';
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'night', weather: 'clear', remove: WHARF_REMOVE }); ctx.P = P; ctx.activity.fall([-6, 6, 0, 7, 5, 14], { n: 300, speed: 0.5, size: 0.04 });
  const W = ctx.W = makeWorld(ctx, { water: (x, z) => z >= 6 && !(Math.abs(x) <= 3 && z <= 15.2) });
  lightRig(ctx, 'lanternHold', { subject: [0, 1.3, 10] });
  const formaOK = !!(await harbourDressing(ctx, W, { crates: false })) && !ctx.stats.missing.includes('pier');   // Forma pier, buildings, barrels, ropes; old props are kept as fallback below
  const mkCrate = async (w, d, h, seed) => (formaOK && await formaAsset(THREE, 'crate', { w, d, h, seed }, { style: 'nightHarbour' })) || crate(THREE);
  // cover: a stack of three crates, one obstacle (so hiding is computed against the whole stack)
  const stack = new THREE.Group(); stack.name = 'crates'; const put = async (x, y, z, s, r) => { const c = await mkCrate(1.2, 0.9, 0.9, 20 + stack.children.length); if (!c.userData.forma) c.scale.setScalar(s); c.position.set(x, y, z); c.rotation.y = r; c.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); stack.add(c); };
  const D = W.height(0, 9.5); await put(-0.9, D, 9.6, 1.5, 0.05); await put(0.1, D, 9.7, 1.5, -0.08); await put(-0.4, D + 0.9, 9.65, 1.5, 0.1); scene.add(stack); W.obstacle(stack, { cover: true, name: 'crates' });
  const boxG = await mkCrate(0.7, 0.55, 0.5, 23); const box = W.put(boxG, 1.9, 10.4, { scale: formaOK ? 1 : 0.9, yaw: 0.3 }); ctx.named = { box };
  ctx.cast = { b1: mk(ctx, 'w2', 1.6, 13.2, Math.PI, { action: 'stand', emotion: 'worried', outfit: { garment: 'sweater', color: '#c8602a' } }, 0.8, 0), b2: mk(ctx, 'w3', 2.4, 13.6, Math.PI, { action: 'stand', emotion: 'smug', outfit: { garment: 'sweater', color: '#3a7a9a' } }, 0.9, 0),
    guard: mk(ctx, 'm1', 2.6, 6.4, Math.PI / 2, { action: 'stand', emotion: 'focused', outfit: { garment: 'coat', color: '#1f2a3a', pants: '#1a1a22' } }, 1.12, 0) };
  const head = (n) => { const c = ctx.cast[n]; if (!c) throw new Error('head(' + n + ') cast=' + Object.keys(ctx.cast)); return c.localToWorld(c.userData.anchor('head').clone()); }, boxC = () => new THREE.Vector3().setFromMatrixPosition(box.matrixWorld).add(new THREE.Vector3(0, 0.27, 0));
  const world = { actors: ['b1', 'b2', 'guard'], objects: ['crates', 'box'], groups: { boys: ['b1', 'b2'] }, alias: { b1: /nervous boy|first boy/, b2: /confident boy|second boy/, guard: /guard/ }, objAlias: { crates: /crates?|cover/, box: /\bbox\b/ },
    head, centre: (n) => n === 'crates' ? new THREE.Vector3(-0.4, D + 0.8, 9.65) : n === 'box' ? boxC() : head(n), size: (n) => n === 'crates' ? 1.8 : 0.7,
    clamp: (p) => { p[0] = Math.max(-2.4, Math.min(2.4, p[0])); p[1] = Math.max(p[1], D + 0.5); p[2] = Math.max(3.2, Math.min(p[2], 14.5)); },
    paths: { b1: [[[1.6, 13.2], [1.0, 11.6]]], b2: [[[2.4, 13.6], [1.9, 12.0]]], guard: [[[2.6, 6.4], [-2.4, 6.6]]] },
    dest: { box: [-1.8, 14.0] } };
  await direct(ctx, { narration: NARRATION, world, fov: 44, wps: 3.0, pace: 1, threats: ['guard'], profiles: { b1: 'nervous', b2: 'confident', guard: 'serious' }, look: { dofRange: 1.0, dofMax: 2.0 } });
  return P;
}
export function frame(ctx, f) { play(ctx, f); }
