// PROOF B v2: THE MERCHANTS (5.0 s). Blocking: ice on the pier is the centre; m1 beside it in profile (instigator), m2 right, m3 back-left, Tudor calm at the back centre.
// Everybody is on the far side of the ice from the establishing camera, so faces read. Performance is hand-staggered per person:
//  m1 thinks -> touches the ice -> double-take (cold) -> bends over laughing -> slaps knee -> wipes tear
//  m2 doubts -> notices m1 laughing (double-take) -> laughs -> slaps knee;  m3 watches m2 -> points at the ice laughing -> bends over;  Tudor waits, then a small smile
//  B1 0-1.7 dolly in on the ice + m1's touch | B2 1.7-3.2 lateral dolly m1 -> m2 -> m3 | B3 3.2-4.0 push to Tudor past the ice | B4 4.0-5.0 crane up: group around ice, Tudor still
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, dripEmitter } from './props_harbour.js';
import { perform } from '../web/motion.js';
export const LOOK = { frame: 30, lum: 111, sat: 123 };
const T = (arr) => arr;
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'sunset', weather: 'clear', remove: ['derrick', 'Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'] }); ctx.P = P; ctx.activity.fall([-6, 6, 0, 7, 5, 14], { n: 500, speed: 0.5, size: 0.05 });
  const C = [0, 0.41, 9.2], ice = heroIce(THREE, { w: 1.15, h: 0.85, d: 0.85 }); ice.position.set(C[0], C[1] + 0.43, C[2]); scene.add(ice); ctx.named = { ice };
  dripEmitter(ctx, [C[0], C[1] + 0.3, C[2] - 0.3], { n: 2, h: 0.3 }); lightRig(ctx, 'goldenHarbour', { subject: [C[0], 1.3, C[2] + 1.5] });
  const iceP = () => [C[0], C[1] + 0.8, C[2]], headOf = (c) => () => { const v = c.localToWorld(c.userData.anchor('head').clone()); return [v.x, v.y, v.z]; };
  const yawTo = (x, z) => Math.atan2(C[0] - x, C[2] - z);
  const place = (k, x, z, sc, extra) => mk(ctx, k, x, z, yawTo(x, z), Object.assign({ lookCheat: 0.45 }, extra), sc, 0.41);
  const m1 = place('m1', 1.5, 9.3, 1.02, { action: 'think', emotion: 'suspicious', lookAt: iceP }), m2 = place('m2', -1.2, 9.9, 0.96, { action: 'doubt', emotion: 'suspicious', lookAt: iceP }),
    m3 = place('m3', 0.4, 10.9, 1.08, { action: 'stand', emotion: 'smug', lookAt: iceP, hands: { L: 'rest:hip' } }),
    tudor = place('tudor', -0.45, 11.7, 1.1, { action: 'stand', emotion: 'focused', lookAt: iceP, hands: { L: 'rest:hip' }, lookCheat: 0.3 });
  ctx.cast = { m1, m2, m3, tudor };
  m2.userData.spec.lookAt = (t) => (t < 2.0 ? iceP() : headOf(m1)()); m3.userData.spec.lookAt = (t) => (t < 2.7 ? headOf(m2)() : t < 3.6 ? iceP() : headOf(m1)());
  tudor.userData.spec.lookAt = (t) => (t < 3.6 ? iceP() : headOf(m2)());
  ctx.reachIce = { world: [C[0] + 0.55, C[1] + 0.9, C[2] - 0.05] };
  ctx.tracks = {
    m1: [{ t: -9, action: 'think', emotion: 'suspicious' }, { t: 0.5, action: 'touch', emotion: 'suspicious', dur: 0.5 }, { t: 1.2, action: 'doubleTake', emotion: 'shocked', dur: 0.3 }, { t: 1.65, action: 'laughBend', emotion: 'laugh', dur: 0.45 }, { t: 3.0, action: 'slapKnee', emotion: 'laugh', dur: 0.4 }, { t: 4.0, action: 'tearWipe', emotion: 'laugh', dur: 0.5 }],
    m2: [{ t: -9, action: 'doubt', emotion: 'suspicious' }, { t: 2.25, action: 'doubleTake', emotion: 'shocked', dur: 0.3 }, { t: 2.7, action: 'laughBend', emotion: 'laugh', dur: 0.45 }, { t: 3.9, action: 'slapKnee', emotion: 'laugh', dur: 0.4 }],
    m3: [{ t: -9, action: 'stand', emotion: 'smug' }, { t: 2.9, action: 'point', emotion: 'laugh', dur: 0.4 }, { t: 3.7, action: 'laughBend', emotion: 'laugh', dur: 0.45 }],
    tudor: [{ t: -9, action: 'stand', emotion: 'focused' }, { t: 3.6, action: 'stand', emotion: 'smugger', dur: 0.7 }] };
  const R = [0.5, 1.45, 5.0];
  await directed(ctx, {
    B1: { t0: 0, t1: 1.3, rig: 'dolly', from: [1.0, 1.25, 4.7], to: [0.8, 1.3, 5.8], look: [0.7, 1.55, 9.7], look1: [0.8, 1.55, 9.3], fov: 52, move: { at: 0, dur: 1.25 }, parallaxBy: 'ice block + pier planks pass the lens' },
    B2: { t0: 1.3, t1: 2.3, rig: 'dolly', from: [0.5, 1.5, 6.0], to: [0.8, 1.5, 6.7], look: [1.15, 1.65, 9.3], fov: 44, move: { at: 0, dur: 0.95 }, parallaxBy: 'the ice block corner passes in the lower foreground' },
    B2b: { t0: 2.3, t1: 3.3, rig: 'dolly', from: [0.7, 1.5, 6.4], to: [0.3, 1.5, 7.1], look: [-0.7, 1.7, 10.0], look1: [-0.15, 1.7, 10.8], fov: 42, move: { at: 0, dur: 0.95 }, parallaxBy: 'the laughing merchants pass the lens' },
    B3: { t0: 3.3, t1: 4.1, rig: 'dolly', from: [0.0, 1.5, 5.6], to: [-0.1, 1.45, 6.5], look: [-0.45, 1.6, 11.7], fov: 50, move: { at: 0, dur: 0.8 }, parallaxBy: 'ice block and merchants either side of the lens' },
    B4: { t0: 4.1, t1: 5.0, rig: 'crane', from: [-0.1, 1.45, 6.5], to: [0.2, 2.9, 5.6], look: [0.0, 1.5, 10.0], look1: [0.0, 1.15, 9.8], fov: 48, move: { at: 0, dur: 0.85 }, parallaxBy: 'rising to show the whole ring of merchants around the ice' },
  }, 'inline');
  ctx.mustSee([]); look(ctx, { dofRange: 1.0, dofMax: 2.0 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps, C = ctx.cast;
  for (const [k, track] of Object.entries(ctx.tracks)) { const st = perform(track, t), sp = C[k].userData.spec;
    Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix }); sp.pose = Object.assign({}, sp.pose, st.pose);
    if (k === 'm1') sp.reachWorld = st.action === 'touch' ? { R: ctx.reachIce } : undefined; ctx.life(C[k], t, k.length * 3 + k.charCodeAt(1)); }
  runDirected(ctx, t); }
