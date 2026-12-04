// S08 (12.0-14.0 s) aerial into the harbour; S09 (14.0-15.6 s) tracking the staring crowd; S10 (15.6-17.4 s) the block rises into the sun (low orbit).
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look, react } from './tudor2_lib.js';
import { iceBlock } from './tudor_props.js';
import * as P3 from './props3d.js';
export const LOOK = { frame: 380, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'calcutta2', time: 'noon', weather: 'clear' }); ctx.P = P;
  const der = P.placed.derrick, hook = der.children[0].userData.hook, blk = iceBlock(THREE, { w: 0.9, h: 0.65, d: 0.65 }); blk.position.set(0, -0.62, 0); hook.add(blk);
  ctx.activity.custom((t) => { const lift = Math.min(1, Math.max(0, (t - 15.7) / 1.4)); hook.position.y = (hook.userData.y0 ??= hook.position.y) - 1.8 + lift * 3.0; der.rotation.y = Math.PI + (t < 15.7 ? 0 : -0.5 * Math.min(1, (t - 16.5) / 1.0)); });
  ctx.activity.gulls([0, 0, 10], { n: 6, radius: 9, height: 8 });
  const glints = new THREE.Group(); for (let i = 0; i < 18; i++) { const m = new THREE.Mesh(new THREE.OctahedronGeometry(0.05), new THREE.MeshBasicMaterial({ color: '#ffffff' })); m.userData.noInk = true; glints.add(m); } scene.add(glints);
  ctx.activity.custom((t) => glints.children.forEach((m, i) => { const w = der.userData && der.children[0] ? hook.getWorldPosition(new THREE.Vector3()) : new THREE.Vector3(); const ph = (t * 3 + i * 0.37) % 1; m.visible = t > 16.2; m.position.set(w.x + Math.sin(i * 2.1) * 0.6, w.y - 0.6 + Math.cos(i * 1.3) * 0.4, w.z + Math.cos(i * 1.7) * 0.5); m.scale.setScalar(Math.sin(ph * Math.PI) * 2.2); }));   // sparkles on the lifted ice
  const C = (k, x, z, yaw, e = {}) => mk(ctx, k, x, z, yaw, Object.assign({ emotion: 'neutral' }, e), 1.0);
  ctx.cast = { c1: C('c1', -1.6, 6.0, Math.PI, { hands: { L: 'rest:chin' } }), c2: C('c2', -0.8, 6.5, Math.PI * 1.1), c3: C('c3', 0.0, 6.1, Math.PI * 0.95, { hands: { R: 'point' } }), c4: C('c4', 0.9, 6.6, Math.PI * 1.05), c5: C('c5', 1.7, 6.2, Math.PI * 0.9, { hands: { L: 'rest:hip' } }), tudor: C('tudor', 3.6, 5.2, Math.PI * 1.1, { emotion: 'focused', hands: { L: 'rest:hip' } }) };
  const par = P.placed.parasol;
  await directed(ctx, {
    S08: { rig: 'crane', from: [-8, 9.0, -3], to: [-2.2, 2.4, -0.8], look: [-3, 1, 15], look1: [-3, 2.5, 15.5], fov: 50, move: { at: 0.1, dur: 1.7 }, autoFg: [{ make: (T) => P3.parasol(T), q: 0.35, along: 3.0, lateral: 0.9 }], fg: [P.placed.island_tree_01, P.placed.parasol] },
    S09: { rig: 'dolly', from: [-3.4, 1.45, 3.4], to: [2.6, 1.5, 3.6], look: [-0.6, 1.4, 6.2], look1: [0.8, 1.4, 6.2], fov: 50, move: { at: 0, dur: 1.6 }, autoFg: [{ make: (T) => P3.parasol(T, { color: '#2a7ac8' }), q: 0.25, along: 1.2, lateral: 0.3 }, { make: (T) => P3.crate(T), q: 0.6, along: 1.0, lateral: -0.3 }], fg: [P.placed.parasol] },
    S10: { rig: 'orbit', center: [-0.2, 2.1, 8.6], radius: 3.2, height: 1.1, a0: -50, a1: 20, fov: 46, move: { at: 0.1, dur: 1.5, ease: 'out' }, autoFg: [{ make: (T) => P3.crate(T), q: 0.1, along: 2.2, lateral: 0.55, y: 0.85 }, { make: (T) => P3.barrel(T), q: 0.1, along: 2.2, lateral: 0.55 }, { make: (T) => P3.barrel(T), q: 0.6, along: 2.0, lateral: -0.55, y: 0.5 }]   /* stacked cargo, tall enough to sit in a low-angle frame */, fg: [P.placed.crate, P.placed.barrel] } });
  ctx.mustSee([]); look(ctx, { sat: 1.12 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps, C = ctx.cast; runDirected(ctx, t); Object.values(C).forEach((c, i) => ctx.life(c, t, i + 1));
  const ks = ['c1', 'c2', 'c3', 'c4', 'c5']; ks.forEach((k, i) => { react(C[k], t, 14.15 + i * 0.18, 1.2, 'shocked'); react(C[k], t, 16.6 + i * 0.15, 1.0, 'happy', 'neutral'); }); C.tudor.userData.spec.emotion = t > 16.2 ? 'happy' : 'focused'; }
