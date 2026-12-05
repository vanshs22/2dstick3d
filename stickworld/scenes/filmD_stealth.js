// FILM D: STEALTH. New cast, night pier, real cover. Everything (shots, acting, walks) comes from film_lib.direct() out of the narration; the scene only supplies the world.
import { buildPlace } from '../sets/place.js';
import { mk } from './tudor2_lib.js';
import { crate } from './props3d.js';
import { direct, play } from './film_lib.js';
export const LOOK = { frame: 30, lum: 90, sat: 118 };
export const NARRATION = 'Two boys crept onto the pier. The nervous boy froze when the guard walked past. The boys hid behind the crates. The guard stopped and searched the pier. The confident boy peeked out. The boys lifted the box and carried it away.';
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'night', weather: 'clear', remove: ['derrick', 'Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'] }); ctx.P = P; ctx.activity.fall([-6, 6, 0, 7, 5, 14], { n: 300, speed: 0.5, size: 0.04 });
  lightRig(ctx, 'lanternHold', { subject: [0, 1.3, 9] });
  const add = (o, x, y, z, s = 1, r = 0) => { o.scale.setScalar(s); o.position.set(x, y, z); o.rotation.y = r; scene.add(o); return o; };
  const cover = [add(crate(THREE), -0.9, 0.41, 8.6, 1.5, 0.05), add(crate(THREE), 0.1, 0.41, 8.7, 1.5, -0.08), add(crate(THREE), -0.4, 0.41 + 0.9, 8.65, 1.5, 0.1)];   // stack: two below, one on top = 1.8 m cover
  const box = add(crate(THREE), 1.1, 0.41, 8.4, 0.9, 0.3); ctx.named = { box };
  const o = { boy1: { outfit: { garment: 'hoodie', color: '#c8602a' }, hair: undefined }, boy2: { outfit: { garment: 'sweater', color: '#3a7a9a' } }, guard: { outfit: { garment: 'coat', color: '#1f2a3a', pants: '#1a1a22' } } };
  ctx.cast = { b1: mk(ctx, 'w2', -2.3, 6.2, 0, { action: 'stand', emotion: 'worried', outfit: { garment: 'sweater', color: '#c8602a' } }, 0.78, 0.41), b2: mk(ctx, 'w3', -2.9, 6.0, 0, { action: 'stand', emotion: 'smug', outfit: { garment: 'sweater', color: '#3a7a9a' } }, 0.86, 0.41),
    guard: mk(ctx, 'm1', 2.8, 12.5, 0, { action: 'stand', emotion: 'focused', outfit: { garment: 'coat', color: '#1f2a3a', pants: '#1a1a22' } }, 1.12, 0.41) };
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); }, boxC = () => box.position.clone().add(new THREE.Vector3(0, 0.25, 0));
  const world = { actors: ['b1', 'b2', 'guard'], objects: ['crates', 'box'], groups: { boys: ['b1', 'b2'] }, alias: { b1: /nervous boy|first boy/, b2: /confident boy|second boy/, guard: /guard/ }, objAlias: { crates: /crates?|cover/, box: /\bbox\b/ },
    head, centre: (n) => n === 'crates' ? new THREE.Vector3(-0.4, 1.0, 8.65) : n === 'box' ? boxC() : head(n), size: (n) => n === 'crates' ? 1.8 : 0.7,
    clamp: (p) => { p[0] = Math.max(-2.3, Math.min(2.3, p[0])); p[1] = Math.max(p[1], 1.1); p[2] = Math.max(5.0, Math.min(p[2], 14)); },
    paths: { b1: [[[-2.3, 6.2], [-1.4, 7.4]]], b2: [[[-2.9, 6.0], [-2.0, 7.0]]], guard: [[[2.8, 12.5], [0.2, 11.2], [-2.6, 10.8]]] },
    moveTo: { hide: { b1: [-0.7, 9.7], b2: [0.3, 9.8] }, liftHeavy: { b1: [0.5, 9.0], b2: [1.8, 9.0] }, peek: { b2: [0.3, 9.8] }, carryWalk: { b1: [-2.6, 12.2], b2: [-1.6, 12.2] } },
    hideDrop: 268, peekDrop: 150 };
  // the box follows the boys' hands: lifted gradually during liftHeavy, carried between them during carryWalk
  ctx.boxState = () => { const L = ctx.plan.find(p => p.beat.micro?.clip === 'liftHeavy'), C = ctx.plan.find(p => p.beat.micro?.clip === 'carryWalk'); return { L, C }; };
  ctx.hooks = [(t) => { const { L, C } = ctx.boxState(); const b1 = ctx.cast.b1.position, b2 = ctx.cast.b2.position; if (!L) return;
    const lt = Math.max(0, Math.min(1, (t - L.t0 - 0.2) / Math.max(0.6, (C ? C.t0 : L.t1) - L.t0 - 0.2)));
    if (C && t >= C.t0 - 0.2) { box.position.set((b1.x + b2.x) / 2, 0.41 + 0.72, (b1.z + b2.z) / 2 + 0.0); box.rotation.y = 0.3 + 1.2 * Math.min(1, (t - C.t0) / 1.2); }
    else box.position.y = 0.41 + 0.72 * (lt * lt * (3 - 2 * lt)); }];
  await direct(ctx, { narration: NARRATION, world, fov: 44, wps: 3.0, pace: 1, profiles: { b1: 'nervous', b2: 'confident', guard: 'serious' }, look: { dofRange: 1.0, dofMax: 2.0 }, hooks: ctx.hooks });
  return P;
}
export function frame(ctx, f) { play(ctx, f); }
