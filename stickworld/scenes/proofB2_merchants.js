// PROOF B2: THE MERCHANTS, directed from narration by web/director.js (same director as A2; only the WORLD differs).
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, dripEmitter } from './props_harbour.js';
import { parseBeats, planShots, resolveShots, buildTracks, makeClear } from '../web/director.js';
import { perform } from '../web/motion.js';
export const LOOK = { frame: 30, lum: 111, sat: 123 };
export const NARRATION = 'The merchants gathered around the block of ice. The first merchant touched it and jerked back. The merchants laughed. The third merchant mocked Tudor. Tudor stayed calm.';
export async function build(ctx) {
  const { THREE, scene, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'sunset', weather: 'clear', remove: ['derrick', 'Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'] }); ctx.P = P; ctx.activity.fall([-6, 6, 0, 7, 5, 14], { n: 500, speed: 0.5, size: 0.05 });
  const C = [0, 0.41, 9.2], ice = heroIce(THREE, { w: 1.15, h: 0.85, d: 0.85 }); ice.position.set(C[0], C[1] + 0.43, C[2]); scene.add(ice); ctx.named = { ice };
  dripEmitter(ctx, [C[0], C[1] + 0.3, C[2] - 0.3], { n: 2, h: 0.3 }); lightRig(ctx, 'goldenHarbour', { subject: [C[0], 1.3, C[2] + 1.5] });
  const iceP = () => [C[0], C[1] + 0.8, C[2]], yawTo = (x, z) => Math.atan2(C[0] - x, C[2] - z);
  const place = (k, x, z, sc, extra) => mk(ctx, k, x, z, yawTo(x, z), Object.assign({ lookCheat: 0.45, lookAt: iceP }, extra), sc, 0.41);
  ctx.cast = { m1: place('m1', 1.5, 9.3, 1.02, { action: 'stand', emotion: 'suspicious' }), m2: place('m2', -1.2, 9.9, 0.96, { action: 'stand', emotion: 'suspicious' }), m3: place('m3', 0.4, 10.9, 1.08, { action: 'stand', emotion: 'smug', hands: { L: 'rest:hip' } }),
    tudor: place('tudor', -0.45, 11.7, 1.1, { action: 'stand', emotion: 'focused', hands: { L: 'rest:hip' }, lookCheat: 0.3 }) };
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); }, iceC = () => new THREE.Vector3(C[0], C[1] + 0.45, C[2]);
  const world = { actors: ['m1', 'm2', 'm3', 'tudor'], objects: ['ice'], groups: { merchants: ['m1', 'm2', 'm3'] }, alias: { m1: /first merchant/, m2: /second merchant/, m3: /third merchant/ }, head, centre: () => iceC(), size: () => 1.2,
    clamp: (p) => { p[0] = Math.max(-2.8, Math.min(2.8, p[0])); p[1] = Math.max(p[1], 1.0); p[2] = Math.max(5.3, Math.min(p[2], 13.5)); } };
  const solids = []; scene.updateMatrixWorld(true); scene.traverse(m => { if (m.isMesh && !m.userData.card && m.visible && m.material && !m.material.transparent && !m.userData.noInk && m.geometry && (m.geometry.boundingSphere || m.geometry.computeBoundingSphere(), m.geometry.boundingSphere.radius * Math.max(m.scale.x, m.scale.y, m.scale.z) > 0.12)) solids.push(m); });
  world.clear = makeClear(THREE, solids, { bodies: () => world.actors.map(n => { const c = ctx.cast[n]; return { p: new THREE.Vector3(c.position.x, c.position.y, c.position.z), w: 0.42 * (c.userData.scale || 1), h: 1.9 * (c.userData.scale || 1) }; }), fov: 44 });
  const beats = parseBeats(NARRATION, world, { wps: 4.2 });
  ctx.plan = planShots(beats, { bearings: [-35, 28, -12, 40, -50, 15].map(b => 180 + b), cast: world.actors }); ctx.shots = resolveShots(ctx.plan, world, { fov: 44 });
  ctx.tracks = buildTracks(ctx.plan, { lead: ['tudor'], crowd: ['m1', 'm2', 'm3'], crew: [] });
  ctx.endT = ctx.plan[ctx.plan.length - 1].t1; ctx.reachIce = { world: [C[0] + 0.55, C[1] + 0.9, C[2] - 0.05] };
  console.error('PLAN', ctx.plan.map(p => `${p.id}:${p.kind}:${p.subject || p.object}:${(p.t1 - p.t0).toFixed(1)}`).join(' '), 'total', ctx.endT.toFixed(1), 'DROPPED', (ctx.shots.dropped || []).join(','), 'UNFIT', ctx.shots.filter(s => !s.fit).map(s => s.id).join(','));
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline'); ctx.mustSee([]); look(ctx, { dofRange: 1.0, dofMax: 2.0 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  Object.entries(ctx.cast).forEach(([k, c], i) => { ctx.life(c, t, k.length * 3 + k.charCodeAt(1)); const sp = c.userData.spec, st = perform(ctx.tracks[k] || [{ t: -10, action: 'stand', emotion: 'neutral' }], t);
    Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix, pose: Object.assign({}, st.pose) }); sp.reachWorld = (st.action === 'touch' || (st.blend && st.blend.action === 'touch')) ? { R: ctx.reachIce } : undefined; }); }
