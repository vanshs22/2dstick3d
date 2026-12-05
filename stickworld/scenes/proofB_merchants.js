// PROOF B: THE MERCHANTS (4.6 s). "In 1833 the merchants laughed." A performance sequence: four merchants inspect a block of ice on the pier; one touches it and recoils from the cold,
// mimes it melting, and the laughter RIPPLES through the group (each person differently); Tudor waits, calm; the camera pulls back to show him alone in the middle of the laughter.
//  B1 0.0-1.5   lateral push past a foreground merchant along the arc of faces (doubt, amusement, thought) to the one who touches the ice
//  B2 1.5-2.6   the laugh ripples: close on the instigator, then the group doubles over, wipes tears, slaps knees
//  B3 2.6-3.4   Tudor's reaction close-up: calm, eyes sweep the group, a small smile
//  B4 3.4-4.6   pull back / crane up: Tudor small in the ring of merchants around the ice
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, dripEmitter } from './props_harbour.js';
import { perform } from '../web/motion.js';
export const LOOK = { frame: 30, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene, STAGING, chain, directCrowd, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'sunset', weather: 'clear', remove: ['derrick'] }); ctx.P = P; ctx.activity.fall([-6, 6, 0, 7, 5, 14], { n: 500, speed: 0.5, size: 0.05 });
  const C = [0, 0.41, 9.4], ice = heroIce(THREE, { w: 1.15, h: 0.85, d: 0.85 }); ice.position.set(C[0], C[1] + 0.43, C[2]); scene.add(ice); ctx.named = { ice };
  dripEmitter(ctx, [C[0], C[1] + 0.3, C[2] + 0.3], { n: 2, h: 0.3 }); lightRig(ctx, 'goldenHarbour', { subject: [C[0], 1.3, C[2]] });
  const iceP = [C[0], C[1] + 0.6, C[2]], tudorHead = [C[0] - 0.1, 1.55, C[2] - 1.7];
  const lay = STAGING.arc([C[0], C[2]], { n: 4, radius: 1.75, a0: -55, a1: 60, jitter: 0.12, yawJitter: 0.15, seed: 4 });
  const M = (k, i, sc, extra) => mk(ctx, k, lay[i].x, lay[i].z + 0.0, lay[i].yaw, Object.assign({ lookAt: (t) => (t < 1.4 ? iceP : tudorHead), lookCheat: 0.3 }, extra), sc, 0.41);
  ctx.cast = { m1: M('m1', 1, 1.02, { action: 'think', emotion: 'suspicious' }), m2: M('m2', 2, 0.96, { action: 'idle', emotion: 'happy' }), m3: M('m3', 3, 1.08, { action: 'stand', emotion: 'smug', hands: { L: 'rest:hip' } }), m4: M('m4', 0, 1.0, { action: 'doubt', emotion: 'suspicious' }),
    tudor: mk(ctx, 'tudor', C[0] - 0.1, C[2] - 1.7, 0, { action: 'stand', emotion: 'focused', lookAt: (t) => (t < 2.0 ? [C[0] + 0.3, 1.5, C[2] + 1.2] : [C[0] - 0.7, 1.45, C[2] + 1.4]), lookCheat: 0.25, hands: { L: 'rest:hip' } }, 1.1, 0.41) };
  // m1 is the instigator: thinks, touches the ice, recoils (cold!), then the laugh takes him
  ctx.m1Track = [{ t: -9, action: 'think', emotion: 'suspicious' }, { t: 0.55, action: 'touch', emotion: 'suspicious', dur: 0.55 }, { t: 1.05, action: 'doubleTake', emotion: 'shocked', dur: 0.3 }, { t: 1.45, action: 'laughBend', emotion: 'laugh', dur: 0.4 }, { t: 3.0, action: 'tearWipe', emotion: 'laugh', dur: 0.5 }];
  ctx.reachIce = { world: [C[0] + 0.3, C[1] + 0.9, C[2] + 0.45] };
  ctx.rest = directCrowd(ctx, [{ name: 'm2', card: ctx.cast.m2 }, { name: 'm3', card: ctx.cast.m3 }, { name: 'm4', card: ctx.cast.m4 }], { kind: 'laugh', t0: 1.7, instigator: 0, delay: [0.15, 0.4], peak: 2.2, recover: 0.7, target: (t) => (t < 1.4 ? iceP : tudorHead), seed: 11, baseExpr: 'suspicious' });
  const fgM = ctx.cast.m4;
  ctx.shots = chain(ctx, [
    { id: 'B1', t0: 0, t1: 1.5, args: [{ who: 'm4', headFrac: 0.5, bearing: -80, pitch: 0, screen: [-0.55, -0.1] }, { who: 'm1', headFrac: 0.32, bearing: 30, pitch: 2, screen: [0.1, -0.05] }, { move: { at: 0, dur: 1.4 }, parallaxBy: 'a foreground merchant slides past the lens' }], preset: 'travel' },
    { id: 'B2', t0: 1.5, t1: 2.6, args: [{ who: 'm1', headFrac: 0.32, bearing: 25, pitch: 2, screen: [0.1, -0.05] }, { who: 'm2', headFrac: 0.26, bearing: 15, pitch: 3, screen: [0.0, -0.05] }, { move: { at: 0.05, dur: 1.0 }, parallaxBy: 'travelling from the instigator to the next laugher past the ice' }], preset: 'travel' },
    { id: 'B3', t0: 2.6, t1: 3.4, args: [{ who: 'tudor', headM: 0.62, headFrac: 0.3, bearing: 180, pitch: 2, screen: [0, -0.15] }, { who: 'tudor', headM: 0.62, headFrac: 0.38, bearing: 175, pitch: 2, screen: [0, -0.18] }, { move: { at: 0, dur: 0.8 }, parallaxBy: 'the blurred laughing merchants behind him shift' }], preset: 'pushTo' },
    { id: 'B4', t0: 3.4, t1: 4.6, args: [{ who: 'tudor', headM: 0.62, headFrac: 0.38, bearing: 175, pitch: 2, screen: [0, -0.18] }, { point: [C[0], 1.5, C[2] - 0.4], headM: 1.5, headFrac: 0.22, bearing: 188, pitch: 38, fov: 50, screen: [0, 0.05] }, { move: { at: 0.05, dur: 1.2 }, parallaxBy: 'rising above the ring of merchants' }], preset: 'pullReveal' },
  ]);
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline');
  ctx.mustSee([]); look(ctx, { dofRange: 1.0, dofMax: 2.4 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps, C = ctx.cast;
  const st = perform(ctx.m1Track, t); Object.assign(C.m1.userData.spec, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix, reachWorld: (st.action === 'touch') ? { R: ctx.reachIce } : undefined }); C.m1.userData.spec.pose = Object.assign({}, C.m1.userData.spec.pose, st.pose); ctx.life(C.m1, t, 3);
  ctx.rest(t); const tu = C.tudor.userData.spec; Object.assign(tu, perform([{ t: -9, action: 'stand', emotion: 'focused' }, { t: 2.7, action: 'stand', emotion: 'smugger', dur: 0.6 }], t)); ctx.life(C.tudor, t, 9);
  runDirected(ctx, t); }
