// FILM F: OBJECT MOVEMENT on a beach (sand, open sky, sea). Two kids drag a crate on a rope up the beach; same engine, third environment and cast.
import { buildPlace } from '../sets/place.js';
import { formaAsset } from '../web/formaAssets.js';
import { mk } from './tudor2_lib.js';
import { crate } from './props3d.js';
import { direct, play } from './film_lib.js';
import { makeWorld } from '../web/world.js';
export const LOOK = { frame: 30, lum: 125, sat: 125 };
export const NARRATION = 'Two kids pulled a heavy crate up the beach. They gasped for breath. The small kid pointed at the sea.';
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'beach', time: 'golden' }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: (x, z) => z >= 9 });
  lightRig(ctx, 'tropicalNoon', { subject: [0, 1.0, 5] });
  const fc = await formaAsset(THREE, 'crate', { w: 0.9, d: 0.7, h: 0.7, seed: 31 }, { style: ctx.formaStyle }); if (fc) fc.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; });
  const box = W.put(fc || crate(THREE), -3.2, 2.2, { scale: fc ? 1.0 : 1.0, yaw: 0.2 });   // movable crate: Forma slatted crate when available ctx.named = { crate: box };
  ctx.cast = { kid1: mk(ctx, 'c3', -1.2, 2.4, 0.4, { action: 'stand', emotion: 'neutral', outfit: { garment: 'shirt', color: '#3a9a90' } }, 0.9, 0), kid2: mk(ctx, 'c5', -2.2, 2.6, 0.4, { action: 'stand', emotion: 'neutral', outfit: { garment: 'tunic', color: '#e8902a' } }, 0.72, 0) };
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); }, boxC = () => new THREE.Vector3().setFromMatrixPosition(box.matrixWorld).add(new THREE.Vector3(0, 0.3, 0));
  const world = { actors: ['kid1', 'kid2'], objects: ['crate', 'sea'], groups: { kids: ['kid1', 'kid2'] }, alias: { kid1: /big kid|first kid/, kid2: /small kid|little kid/ }, objAlias: { crate: /crate|box/, sea: /\bsea\b|ocean|water/ }, head,
    centre: (n) => n === 'crate' ? boxC() : n === 'sea' ? new THREE.Vector3(0, 0.6, 9) : head(n), size: (n) => n === 'crate' ? 0.9 : 1.5,
    clamp: (p) => { p[0] = Math.max(-5, Math.min(5, p[0])); p[1] = Math.max(p[1], 0.9); p[2] = Math.max(-1.5, Math.min(p[2], 8.2)); },
    dest: { crate: [0.6, 2.9] } };
  await direct(ctx, { narration: NARRATION, world, fov: 44, wps: 3.0, bounds: [-6, -1, 6, 9], profiles: { kid1: 'confident', kid2: 'nervous' }, look: { dofRange: 1.4, dofMax: 2.4 } });
  return P;
}
export function frame(ctx, f) { play(ctx, f); }
