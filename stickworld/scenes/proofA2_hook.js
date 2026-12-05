// PROOF A2: THE HOOK, directed by web/director.js from narration. The scene supplies only the WORLD (set, props, cast, positions); shots, sizes, angles, durations and performances come from the director.
import { buildPlace } from '../sets/place.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
import { heroIce, dripEmitter, liftRig } from './props_harbour.js';
import { lightRig } from '../web/lightrig.js';
import { parseBeats, planShots, resolveShots, buildTracks, crewCycle, makeClear } from '../web/director.js';
import { perform } from '../web/motion.js';
export const LOOK = { frame: 40, lum: 111, sat: 123 };
export const NARRATION = 'Frederic Tudor shipped ice from Boston to India. A block of ice the size of a car hung from the derrick. The crew hauled on the rope. Tudor stayed calm.';
export async function build(ctx) {
  const { THREE, scene } = ctx, V = (a) => new THREE.Vector3(...a);
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'sunset', weather: 'clear', remove: ['Barrel_01', 'Barrel_02', 'wooden_crate_01', 'wooden_crate_02'] }); ctx.P = P;
  ctx.activity.fall([-8, 8, 0, 8, -2, 16], { n: 700, speed: 0.5, size: 0.05 });
  const der = P.placed.derrick, hook = der.children[0].userData.hook, dims = { w: 1.8, h: 1.1, d: 1.35 }, ice = heroIce(THREE, dims); ice.position.set(0, -1.15, 0); hook.position.y = 1.86; hook.add(ice); ctx.named = { ice };
  scene.updateMatrixWorld(true); const iceW = new THREE.Vector3().setFromMatrixPosition(ice.matrixWorld);
  dripEmitter(ctx, [iceW.x, iceW.y - 0.7, iceW.z], { n: 3 }); lightRig(ctx, 'goldenHarbour', { subject: [iceW.x, 1.4, iceW.z] }); ctx.activity.gulls([iceW.x, 0, 11], { n: 3, radius: 7, height: 8 });
  const at = [iceW.x, iceW.y + 0.5, iceW.z];
  ctx.cast = { tudor: mk(ctx, 'tudor', iceW.x - 1.7, iceW.z - 0.3, 0, { action: 'stand', emotion: 'neutral', lookAt: at, lookCheat: 0.5, hands: { L: 'rest:hip' } }, 1.1, 0.41),
    w1: mk(ctx, 'w1', iceW.x + 2.5, iceW.z + 1.4, 0, { action: 'stand', emotion: 'neutral', lookAt: at, lookCheat: 0.35 }, 1.0, 0.41),
    w2: mk(ctx, 'w2', iceW.x + 3.3, iceW.z + 1.7, 0, { action: 'stand', emotion: 'neutral', lookAt: at, lookCheat: 0.25 }, 1.0, 0.41),
    w3: mk(ctx, 'w3', iceW.x + 1.8, iceW.z + 2.7, 0, { action: 'stand', emotion: 'neutral', lookAt: at, lookCheat: 0.4 }, 1.0, 0.41) };
  const rig = liftRig(ctx, { der, hook, ice, dims, haul: [ctx.cast.w1, ctx.cast.w2] });
  // ---- the director's world adapter: what can be framed and how big it is
  const head = (n) => { const c = ctx.cast[n]; return c.localToWorld(c.userData.anchor('head').clone()); };
  const iceC = () => new THREE.Vector3().setFromMatrixPosition(ice.matrixWorld), tipC = () => new THREE.Vector3().setFromMatrixPosition(rig.tipBlk.matrixWorld);
  const ropeC = () => { return head('w1').add(V([0, -0.45, 0])).lerp(iceC(), 0.2); };
  const world = { actors: ['tudor', 'w1', 'w2', 'w3'], objects: ['ice', 'derrick', 'rope'], groups: { crew: ['w1', 'w2', 'w3'] }, head,
    centre: (n) => n === 'ice' ? iceC() : n === 'derrick' ? tipC() : n === 'rope' ? ropeC() : head(n), size: (n) => ({ ice: 1.5, derrick: 0.9, rope: 0.9 }[n] || 0.5),
    clamp: (p) => { p[0] = Math.max(-2.8, Math.min(2.8, p[0])); p[1] = Math.max(p[1], 1.0); p[2] = Math.max(5.3, Math.min(p[2], 14)); } };
  const solids = []; scene.updateMatrixWorld(true); scene.traverse(m => { if (m.isMesh && !m.userData.card && m.visible && m.material && !m.material.transparent && !m.userData.noInk && m.geometry && (m.geometry.boundingSphere || m.geometry.computeBoundingSphere(), m.geometry.boundingSphere.radius * Math.max(m.scale.x, m.scale.y, m.scale.z) > 0.12)) solids.push(m); });
  world.clear = makeClear(THREE, solids, { bodies: () => world.actors.map(n => { const c = ctx.cast[n]; return { p: new THREE.Vector3(c.position.x, c.position.y, c.position.z), w: 0.42 * (c.userData.scale || 1), h: 1.9 * (c.userData.scale || 1) }; }), fov: 44 });
  // narration -> beats -> shots -> cinema specs. bearings are around +z because these sets are filmed looking along +z (camera at lower z).
  const beats = parseBeats(NARRATION, world, { wps: 4.2 });
  ctx.plan = planShots(beats, { bearings: [-35, 28, -12, 40, -50, 15].map(b => 180 + b), cast: world.actors });
  ctx.shots = resolveShots(ctx.plan, world, { fov: 44 });
  console.error('DROPPED', (ctx.shots.dropped || []).join(','));
  ctx.tracks = buildTracks(ctx.plan, { lead: ['tudor'], crew: ['w1', 'w2', 'w3'], crowd: [] });
  const beat4 = ctx.plan.filter(p => p.beat === beats[3])[0].t0; ctx.tracks.tudor.push({ t: beat4, action: 'touch', emotion: 'smugger', dur: 0.6 });
  ctx.effortT = ctx.plan.find(p => p.beat === beats[2]).t0 - 0.2; ctx.reachIce = { world: [iceW.x - 0.88, iceW.y + 0.15, iceW.z - 0.3] };
  ctx.endT = ctx.plan[ctx.plan.length - 1].t1;
  console.error('PLAN', ctx.plan.map(p => `${p.id}:${p.kind}:${p.subject || p.object}:${(p.t1 - p.t0).toFixed(1)}`).join(' '), 'total', ctx.endT.toFixed(1));
  console.error('UNFIT', ctx.shots.filter(s => !s.fit).map(s => s.id).join(','));
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline'); ctx.mustSee([]); look(ctx, { dofRange: 1.2, dofMax: 2.2 }); return P;
}
export const DURATION = (ctx) => ctx.endT;
export function frame(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  Object.entries(ctx.cast).forEach(([k, c], i) => { ctx.life(c, t, i + 1); const sp = c.userData.spec, st = perform(ctx.tracks[k] || [{ t: -10, action: 'stand', emotion: 'neutral' }], t);
    Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend, emoMix: st.emoMix, pose: st.pose }); sp.reachWorld = (k === 'tudor' && (st.action === 'touch' || (st.blend && st.blend.action === 'touch'))) ? { R: ctx.reachIce } : undefined; });
  crewCycle([ctx.cast.w1, ctx.cast.w2, ctx.cast.w3], t, t >= ctx.effortT); }
