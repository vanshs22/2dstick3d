// PROOF C: THE CALCUTTA REVEAL, directed from narration by web/director.js. New location (Calcutta quay, noon), new cast (a crowd), the block rising into the sun.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, liftRig } from './props_harbour.js';
import { parseBeats, planShots, resolveShots, buildTracks, makeClear } from '../web/director.js';
import { perform } from '../web/motion.js';
export const LOOK = { frame: 120, lum: 111, sat: 123 };
export const NARRATION = 'Months later the ship reached Calcutta. The crowd gathered at the quay and stared. The dockhands lifted the block of ice into the sunlight. The crowd gasped. Tudor smiled.';
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'calcutta2', time: 'noon', weather: 'clear' }); ctx.P = P;
  const der = P.placed.derrick, hook = der.children[0].userData.hook, dims = { w: 1.5, h: 0.95, d: 1.1 }, ice = heroIce(THREE, dims); ice.position.set(0, -1.0, 0); hook.add(ice); ctx.named = { ice };
  ctx.liftT0 = 99; ctx.activity.custom((t) => { const u = Math.min(1, Math.max(0, (t - ctx.liftT0) / 1.6)); hook.userData.y0 = (hook.userData.base ??= hook.position.y) - 1.6 + 2.6 * u * u * (3 - 2 * u); });   // registered BEFORE liftRig so the rope follows the hook
  ctx.activity.gulls([0, 0, 10], { n: 6, radius: 9, height: 8 });
  const C = (k, x, z, yaw, e = {}) => mk(ctx, k, x, z, yaw, Object.assign({ emotion: 'neutral', lookCheat: 0.5 }, e), 1.0);
  scene.updateMatrixWorld(true); const iceW = () => new THREE.Vector3().setFromMatrixPosition(ice.matrixWorld), at = () => { const v = iceW(); return [v.x, v.y, v.z]; };
  ctx.cast = { c1: C('c1', -1.6, 6.0, Math.PI, { lookAt: at }), c2: C('c2', -0.8, 6.5, Math.PI * 1.1, { lookAt: at }), c3: C('c3', 0.0, 6.1, Math.PI * 0.95, { lookAt: at }), c4: C('c4', 0.9, 6.6, Math.PI * 1.05, { lookAt: at }), c5: C('c5', 1.7, 6.2, Math.PI, { lookAt: at }), tudor: C('tudor', -2.6, 6.8, Math.PI, { lookAt: at, emotion: 'focused' }) };
  const rig = liftRig(ctx, { der, hook, ice, dims, haul: [] });
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); };
  const world = { actors: ['c1', 'c2', 'c3', 'c4', 'c5', 'tudor'], objects: ['ice'], groups: { crowd: ['c1', 'c2', 'c3', 'c4', 'c5'] }, head, centre: () => iceW(), size: () => 1.4,
    clamp: (p) => { p[0] = Math.max(-5, Math.min(5, p[0])); p[1] = Math.max(p[1], 1.0); p[2] = Math.max(1.5, Math.min(p[2], 13)); } };
  const solids = []; scene.updateMatrixWorld(true); scene.traverse(m => { if (m.isMesh && !m.userData.card && m.visible && m.material && !m.material.transparent && !m.userData.noInk && m.geometry && (m.geometry.boundingSphere || m.geometry.computeBoundingSphere(), m.geometry.boundingSphere.radius * Math.max(m.scale.x, m.scale.y, m.scale.z) > 0.15)) solids.push(m); });
  world.clear = makeClear(THREE, solids, { bodies: () => world.actors.map(n => { const c = ctx.cast[n]; return { p: new THREE.Vector3(c.position.x, c.position.y, c.position.z), w: 0.42, h: 1.9 }; }), fov: 44 });
  ctx.world = world; const beats = parseBeats(NARRATION, world, { wps: 4.2 }); ctx.plan = planShots(beats, { bearings: [-30, 25, -10, 40, -45, 12], cast: world.actors }); ctx.shots = resolveShots(ctx.plan, world, { fov: 44 });
  ctx.tracks = buildTracks(ctx.plan, { lead: ['tudor'], crowd: ['c1', 'c2', 'c3', 'c4', 'c5'], crew: [] });
  const eff = ctx.plan.find(p => p.beat.kind === 'effort'); ctx.liftT0 = eff ? eff.t0 : 4; const last = beats[beats.length - 1], lt = ctx.plan.find(p => p.beat === last).t0; ctx.tracks.tudor.push({ t: lt, action: 'stand', emotion: 'delighted', dur: 0.7 });
  ctx.endT = ctx.plan[ctx.plan.length - 1].t1;
  console.error('PLAN', ctx.plan.map(p => `${p.id}:${p.kind}:${p.subject || p.object}:${(p.t1 - p.t0).toFixed(1)}`).join(' '), 'total', ctx.endT.toFixed(1), 'DROPPED', (ctx.shots.dropped || []).join(','), 'UNFIT', ctx.shots.filter(s => !s.fit).map(s => s.id).join(','));
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline'); ctx.mustSee([]); look(ctx, { sat: 1.12 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  Object.entries(ctx.cast).forEach(([k, c], i) => { ctx.life(c, t, i + 1); const sp = c.userData.spec, st = perform(ctx.tracks[k] || [{ t: -10, action: 'stand', emotion: 'neutral' }], t); Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix, pose: Object.assign({}, st.pose) }); }); }
