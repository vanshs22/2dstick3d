// PROOF A: THE HOOK (3.4 s). "He shipped ice from Boston to India." We open INSIDE the problem: a block of ice the size of a car, hanging from a derrick over the water,
// backlit by the setting sun, trembling on its rope while the crew hauls and Tudor lays a calm hand on it.
//  A1 0.0-1.1 s  BURST crane dive from above the rigging down to a low framing under the block (sun glowing through the ice)
//  A2 1.1-2.4 s  orbit around the block: crew pulling the guide ropes, the ship behind, Tudor appears beside the ice, hand on it
//  A3 2.4-3.4 s  push to Tudor's face (smug), eyes up at the block, block edge soft in the foreground
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, dripEmitter, liftRig } from './props_harbour.js';
import { lightRig, shaft } from '../web/lightrig.js';
export const LOOK = { frame: 40, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene, STAGING, chain } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'sunset', weather: 'clear', remove: ['Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'] }); ctx.P = P;
  ctx.activity.fall([-8, 8, 0, 8, -2, 16], { n: 700, speed: 0.5, size: 0.05 });
  const der = P.placed.derrick, hook = der.children[0].userData.hook, ice = heroIce(THREE, { w: 1.8, h: 1.1, d: 1.35 }); ice.position.set(0, -1.15, 0); hook.position.y = 1.86; hook.add(ice); ctx.named = { ice };   // the load is being lowered onto the pier: bottom just above the deck, within reach
  scene.updateMatrixWorld(true); const iceW = new THREE.Vector3().setFromMatrixPosition(ice.matrixWorld);
  dripEmitter(ctx, [iceW.x, iceW.y - 0.7, iceW.z], { n: 3 });
  lightRig(ctx, 'goldenHarbour', { subject: [iceW.x, 1.4, iceW.z] });
  ctx.activity.gulls([iceW.x, 0, 11], { n: 3, radius: 7, height: 8 });
  // staging: Tudor beside the block, crew hauling two guide ropes from the pier, all attending to the ice
  const T0 = new THREE.Vector3(iceW.x, 1.4, iceW.z);
  ctx.cast = { tudor: mk(ctx, 'tudor', iceW.x - 1.7, iceW.z - 0.3, 0, { action: 'touch', emotion: 'smugger', lookAt: [iceW.x, iceW.y + 0.5, iceW.z], lookCheat: 0.55, hands: { L: 'rest:hip' }, reachWorld: { R: { world: [iceW.x - 0.88, iceW.y + 0.15, iceW.z - 0.3] } } }, 1.1, 0.41),
    w1: mk(ctx, 'w1', iceW.x + 2.5, iceW.z + 1.4, 0, { action: 'pull', emotion: 'strain', lookAt: [iceW.x, iceW.y + 0.6, iceW.z], lookCheat: 0.35 }, 1.0, 0.41),
    w2: mk(ctx, 'w2', iceW.x + 3.3, iceW.z + 1.7, 0, { action: 'pull', emotion: 'strain', lookAt: [iceW.x, iceW.y + 0.7, iceW.z], lookCheat: 0.25 }, 1.0, 0.41),
    w3: mk(ctx, 'w3', iceW.x + 1.8, iceW.z + 2.7, 0, { action: 'hold', emotion: 'worried', lookAt: [iceW.x, iceW.y + 0.9, iceW.z], lookCheat: 0.4 }, 1.0, 0.41) };
  liftRig(ctx, { der, hook, ice, dims: { w: 1.8, h: 1.1, d: 1.35 }, haul: [ctx.cast.w1, ctx.cast.w2] });
  const ice2 = [iceW.x, iceW.y, iceW.z], tx = ctx.cast.tudor.position.x, tz = ctx.cast.tudor.position.z;
  const barrels = ['Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'].map(k => P.placed[k]).filter(Boolean);
  const hd = (c) => () => { const v = c.localToWorld(c.userData.anchor('head').clone()); return [v.x, v.y, v.z]; };
  const endA1 = [1.8, 1.5, 4.8];
  ctx.shots = [{ id: 'A1', t0: 0, t1: 1.0, rig: 'crane', from: [iceW.x + 2.6, 8.6, iceW.z - 2.4], to: endA1, look: [iceW.x, iceW.y + 0.3, iceW.z], look1: [-1.2, 1.55, 8.0], fov: 54, burst: true, move: { at: 0.03, dur: 0.9, ease: 'out' }, parallaxBy: 'diving past the derrick and the hanging block' },
    // A2 continues from A1's end position (no jump): Tudor beside the block, his hand on it
    { id: 'A2', t0: 1.0, t1: 1.9, rig: 'dolly', from: endA1, to: [1.0, 1.5, 5.3], look: [-1.1, 1.55, 8.0], look1: [-1.7, 1.6, 7.9], fov: 58, move: { at: 0, dur: 0.85 }, parallaxBy: 'continues the dive toward Tudor and the block' },
    // A3: cut to the crew hauling toward the mast; the block hangs above them, the haul line leads to the mast foot
    { id: 'A3', t0: 1.9, t1: 2.7, rig: 'dolly', from: [2.2, 1.9, 5.2], to: [2.0, 1.9, 6.1], look: [1.9, 1.5, 9.8], fov: 46, move: { at: 0, dur: 0.8 }, parallaxBy: 'mast and haul line in the foreground' },
    // A4: Tudor's calm face, the block behind him: the payoff of the hook
    { id: 'A4', t0: 2.7, t1: 3.5, rig: 'dolly', from: [1.3, 1.45, 5.0], to: [0.6, 1.45, 5.5], look: [-1.2, 1.65, 7.8], look1: hd(ctx.cast.tudor), fov: 38, move: { at: 0, dur: 0.8 }, parallaxBy: 'Tudor in front of the hanging block' }];
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline');
  ctx.mustSee([]); look(ctx, { dofRange: 1.2, dofMax: 2.2 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  // crew: staggered pulling cycles (period 1.3 s, 0.15 s apart): lean back and sink on the pull, step and recover; the load rises after the pull (lag in liftRig)
  Object.entries(ctx.cast).forEach(([k, c], i) => { ctx.life(c, t, i + 1); if (k[0] !== 'w' || k === 'w3') return; const ph = 2 * Math.PI * (t / 1.3 - 0.15 * i), u = 0.5 + 0.5 * Math.cos(ph), sp = c.userData.spec;
    sp.pose = Object.assign({}, sp.pose, { lean: -0.12 - 0.22 * u, drop: Math.round(6 + 14 * u), feet: [-20 - 12 * u, 110 - 18 * u] }); c.userData.bob = -0.015 * u; }); }
