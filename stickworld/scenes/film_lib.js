// FILM LIB: the glue every directed scene uses. direct() = narration -> events -> micro-beats -> plan -> solved cameras -> performance tracks; play() = one frame (camera, life, clips, walks, hooks).
import { directed, runDirected, look } from './tudor2_lib.js';
import { walker } from '../web/walker.js';
import { resolveShots, makeClear } from '../web/director.js';
import { parseEvents, planMicro, tracksFromPlan } from '../web/semantics.js';
import { driveCast } from '../web/clips.js';
export async function direct(ctx, o) {
  const { THREE, scene } = ctx, w = o.world, fov = o.fov ?? 44; scene.updateMatrixWorld(true);
  const solids = []; scene.traverse(m => { if (m.isMesh && !m.userData.card && m.visible && m.material && !m.material.transparent && !m.userData.noInk && m.geometry && (m.geometry.boundingSphere || m.geometry.computeBoundingSphere(), m.geometry.boundingSphere.radius * Math.max(m.scale.x, m.scale.y, m.scale.z) > (o.minSolid ?? 0.15))) solids.push(m); });
  w.clear = makeClear(THREE, solids, { fov, bodies: () => w.actors.map(n => { const c = ctx.cast[n]; return { p: new THREE.Vector3(c.position.x, c.position.y, c.position.z), w: 0.42 * (c.userData.scale || 1), h: 1.9 * (c.userData.scale || 1) }; }) });
  ctx.world = w; ctx.events = parseEvents(o.narration, w, { wps: o.wps ?? 3.4 }); ctx.plan = planMicro(ctx.events, w, { pace: o.pace ?? 1, bearings: (o.bearings || [-35, 28, -12, 40, -50, 15]).map(b => b + (o.bearingBase ?? 180)), cast: w.actors });
  // walk beats -> walker per agent (paths consumed in order of the narration)
  ctx.walkers = []; const paths = Object.fromEntries(Object.entries(w.paths || {}).map(([k, v]) => [k, v.slice()]));
  for (const s of ctx.plan) { const m = s.beat.micro; if (!m || !m.walk) continue; for (const n of m.agents) { const path = paths[n] && paths[n].shift(); if (!path) continue; const L = path.reduce((a, p, i) => i ? a + Math.hypot(p[0] - path[i - 1][0], p[1] - path[i - 1][1]) : 0, 0); ctx.walkers.push({ n, t0: s.t0, t1: s.t1, to: path[path.length - 1], up: walker(ctx, ctx.cast[n], { path, speed: L / Math.max(0.5, s.t1 - s.t0), t0: s.t0 }) }); } }
  // moveTo: a clip that needs the agent somewhere else first (hide: run to the cover; carryWalk: leave with the load). world.moveTo = { clip: { agent: [x, z] } }; the agent walks there during the 0.7 s before (or during, for carryWalk) the beat.
  const pos = {}; for (const n of w.actors) { const c = ctx.cast[n]; pos[n] = [c.position.x, c.position.z]; } ctx.walkers.forEach(x => { x.endPos = null; });
  for (const s of ctx.plan) { const m = s.beat.micro; if (!m) continue; const wk = ctx.walkers.filter(x => x.n && x.t0 === s.t0 && m.walk); for (const x of wk) pos[x.n] = x.to || pos[x.n];
    const mv = m.clip && w.moveTo && w.moveTo[m.clip]; if (mv) for (const n of m.agents) if (mv[n]) { const dur = m.clip === 'carryWalk' ? s.t1 - s.t0 : 0.7, t0 = m.clip === 'carryWalk' ? s.t0 : Math.max(0, s.t0 - 0.7 - 0.12), L = Math.hypot(mv[n][0] - pos[n][0], mv[n][1] - pos[n][1]);
      ctx.walkers.push({ n, t0, t1: t0 + dur, action: m.clip === 'carryWalk' ? 'carryWalk' : null, up: walker(ctx, ctx.cast[n], { path: [pos[n], mv[n]], speed: L / dur, t0 }) }); pos[n] = mv[n]; } }
  for (const n of w.actors) { const first = ctx.walkers.find(x => x.n === n); if (first) { const c = ctx.cast[n], p0 = w.paths[n][0][0]; c.position.x = p0[0]; c.position.z = p0[1]; } }   // start at the first waypoint
  ctx.walkers.sort((a, b) => a.t0 - b.t0);
  const start = Object.fromEntries(w.actors.map(n => [n, [ctx.cast[n].position.x, ctx.cast[n].position.z]]));
  w.at = (t) => { for (const n of w.actors) { ctx.cast[n].position.x = start[n][0]; ctx.cast[n].position.z = start[n][1]; } for (const k of ctx.walkers) if (t >= k.t0) k.up(t); for (const h of ctx.hooks) h(t); ctx.scene.updateMatrixWorld(true); };
  // an insert with no named object (e.g. "they hid") shows the object nearest the performers: cover, load, rope
  for (const s of ctx.plan) if (s.kind === 'insert' && !s.object) { const a = s.beat.micro?.agents?.[0] || w.actors[0], h = w.head(a); s.object = (w.objects || []).slice().sort((p, q) => w.centre(p).distanceTo(h) - w.centre(q).distanceTo(h))[0]; }
  for (const s of ctx.plan) if (!s.subject && ['action', 'reaction', 'twoShot'].includes(s.kind)) s.subject = s.beat.micro?.agents?.[0] || w.actors[0];
  console.error('PRE', ctx.plan.map(p => p.kind + ':' + p.subject + ':' + p.object).join(' '));
  ctx.hooks = o.hooks || []; ctx.shots = resolveShots(ctx.plan, w, { fov }); w.at(0); ctx.tracks = tracksFromPlan(ctx.plan, w, { profiles: o.profiles || {} }); ctx.profiles = o.profiles || {}; ctx.hooks = o.hooks || []; ctx.endT = ctx.plan[ctx.plan.length - 1].t1;
  console.error('EVENTS', ctx.events.map(e => `${e.frame.id}[${e.agents}]${e.isCause ? '(cause)' : ''}`).join(' '));
  console.error('PLAN', ctx.plan.map(p => `${p.kind}:${p.subject || p.object || '-'}:${(p.t1 - p.t0).toFixed(1)}`).join(' '), 'total', ctx.endT.toFixed(1), 'DROPPED', (ctx.shots.dropped || []).join(','), 'UNFIT', ctx.shots.filter(s => !s.fit).map(s => s.id).join(','));
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline'); ctx.mustSee([]); look(ctx, o.look || {});
}
export function play(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  Object.entries(ctx.cast).forEach(([k, c], i) => ctx.life(c, t, k.length * 3 + i));
  driveCast(ctx.cast, ctx.tracks, t, ctx.profiles);
  for (const w of ctx.walkers) { if (t < w.t0) continue; const sp = ctx.cast[w.n].userData.spec, keep = { a: sp.action, t: sp.t, y: sp.yaw }; const r = w.up(t); if (!(t >= w.t0 && t <= w.t1 + 0.02)) { sp.action = keep.a; sp.t = keep.t; } else if (w.action) sp.action = w.action; }
  for (const h of ctx.hooks) h(t); }
