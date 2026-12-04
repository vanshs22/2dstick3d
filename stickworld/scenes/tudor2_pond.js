// S01 (0-1.6 s) POND HARVEST at dawn. Crane from high wide down to Tudor at eye height (burst ease). Spruce and a sawhorse in the foreground.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look, react } from './tudor2_lib.js';
import { iceBlock } from './tudor_props.js';
import { spruce, sledge } from './props_harbour.js';
export const LOOK = { frame: 15, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'pond', time: 'dawn2', weather: 'clear' }); ctx.P = P;
  const pond = new THREE.Mesh(new THREE.CircleGeometry(10, 56), new THREE.MeshStandardMaterial({ color: '#a8cfe8', roughness: 0.12, metalness: 0.15 })); pond.rotation.x = -Math.PI / 2; pond.scale.set(1.5, 1, 1); pond.position.set(0, 0.03, 13); scene.add(pond);
  const chan = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 5), new THREE.MeshStandardMaterial({ color: '#10304a', roughness: 0.05 })); chan.rotation.x = -Math.PI / 2; chan.position.set(0.4, 0.045, 7.2); scene.add(chan);   // the cut channel of open water
  const floaters = [[0.2, 5.4], [0.6, 6.8], [0.1, 8.3]].map(([x, z], i) => { const b = iceBlock(THREE); b.position.set(x, 0.05, z); b.rotation.y = i; scene.add(b); return b; });
  const sl = sledge(THREE, { n: 6 }); sl.position.set(-3.5, 0.02, 3.7); sl.rotation.y = Math.PI / 2; scene.add(sl);
  const fgSpruce = spruce(THREE, { h: 3.2 }); fgSpruce.position.set(-1.7, 0, 0.9); scene.add(fgSpruce); const fgSpruce2 = spruce(THREE, { h: 2.6 }); fgSpruce2.position.set(1.6, 0, 0.5); scene.add(fgSpruce2);
  ctx.cast = { tudor: mk(ctx, 'tudor', 1.8, 3.6, Math.PI * 0.62, { emotion: 'focused', hands: { L: 'rest:hip', R: 'point' } }, 1.08),
    w1: mk(ctx, 'w1', -0.7, 5.9, Math.PI * 0.45, { action: 'dig', hands: { R: 'hold:shovel' } }), w2: mk(ctx, 'w2', 1.5, 6.4, Math.PI * 1.55, { action: 'dig', hands: { R: 'hold:shovel' } }), w3: mk(ctx, 'w3', -3.5, 3.4, Math.PI / 2, { }) };
  ctx.walk = ctx.walker(ctx, ctx.cast.w3, { path: [[-3.8, 3.4], [3.2, 3.4]], speed: 1.5, t0: 0.0, faceTo: 'tudor' });
  ctx.activity.smoke([-9.5, 3.9, 11], { n: 12, h: 4, size: 0.5, wind: [1.2, 0, 0.2], rate: 0.25 });
  ctx.activity.custom((t) => { const w = ctx.cast.w3.position; sl.position.set(w.x - 1.5, 0.02, w.z + 0.35); floaters.forEach((b, i) => { b.position.y = 0.05 + Math.sin(t * 1.3 + i * 2) * 0.015; b.rotation.y = i + Math.sin(t * 0.5 + i) * 0.1; }); });
  ctx.activity.motes([-6, 6, 0.5, 3, 1, 8], { n: 60, color: 0xffe8e0 });   // breath/steam/frost motes in the cold light
  await directed(ctx, { S01: { rig: 'crane', from: [-2.6, 9.5, -4.2], to: [-0.6, 1.5, -1.5], look: [0.4, 0.4, 6.0], look1: [0.9, 1.1, 4.6], fov: 50, move: { at: 0.15, dur: 1.2, ease: 'out' }, fg: [fgSpruce, fgSpruce2] } });
  ctx.mustSee([]); look(ctx); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; ctx.walk(t); runDirected(ctx, t);
  Object.values(ctx.cast).forEach((c, i) => ctx.life(c, t, i + 1)); ctx.cast.w1.userData.spec.t = t; ctx.cast.w2.userData.spec.t = t + 0.5; }
