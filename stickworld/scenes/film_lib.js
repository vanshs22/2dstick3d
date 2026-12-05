// FILM LIB v2: the glue every directed scene uses. direct() = narration -> events -> micro-beats -> plan -> MOVEMENT + GRIPS on the shared World (web/world.js) -> cameras solved against where everyone WILL be -> performance tracks.
// play() = one frame: camera, life, clips, motion segments (walk/goto/carry), ground snap, grips. ONE timeline owns every actor position, so a camera cut never moves or restarts anybody.
import { directed, runDirected, look } from './tudor2_lib.js';
import { resolveShots, makeClear } from '../web/director.js';
import { parseEvents, planMicro, tracksFromPlan } from '../web/semantics.js';
import { driveCast } from '../web/clips.js';
import { makeWorld } from '../web/world.js';
const STRIDE = 0.588, clamp01 = (u) => Math.max(0, Math.min(1, u)), sm = (u) => { u = clamp01(u); return u * u * (3 - 2 * u); }, TAU = Math.PI * 2;
const angDiff = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));

export async function direct(ctx, o) {
  const { THREE, scene } = ctx, w = o.world, fov = o.fov ?? 44; scene.updateMatrixWorld(true);
  const W = ctx.W || (ctx.W = makeWorld(ctx, o.ground || {})); ctx.threats = o.threats || []; ctx.grips = []; ctx.post = ctx.post || [];
  w.sizeScale = o.sizeScale || w.sizeScale;
  const solids = []; scene.traverse(m => { if (m.isMesh && !m.userData.card && m.visible && m.material && !m.material.transparent && !m.userData.noInk && m.geometry && (m.geometry.boundingSphere || m.geometry.computeBoundingSphere(), m.geometry.boundingSphere.radius * Math.max(m.scale.x, m.scale.y, m.scale.z) > (o.minSolid ?? 0.15))) solids.push(m); });
  w.clear = makeClear(THREE, solids, { fov, bodies: () => w.actors.map(n => { const c = ctx.cast[n]; return { p: new THREE.Vector3(c.position.x, c.position.y, c.position.z), w: 0.42 * (c.userData.scale || 1), h: 1.9 * (c.userData.scale || 1) }; }).concat(Object.values(ctx.named || {}).map(m => { const b = new THREE.Box3().setFromObject(m), sz = b.getSize(new THREE.Vector3()); return { p: new THREE.Vector3((b.min.x + b.max.x) / 2, b.min.y, (b.min.z + b.max.z) / 2), w: Math.max(sz.x, sz.z) / 2, h: sz.y }; })) });   /* movable props also must not fill the foreground */
  ctx.world = w; ctx.events = parseEvents(o.narration, w, { wps: o.wps ?? 3.4 });
  // TRAVEL TIME IS STORY TIME: an event that needs its actors somewhere else (hide behind cover, lift an object) gets a preceding synthetic walk beat long enough to get there at ~1.4 m/s,
  // so the walk is shown (tracking shot) and never steals the time of the neighbouring beats.
  { const wf = (ctx.events.find(e => e.frame.id === 'walk') || {}).frame || { id: 'walk', cls: 'move', agent: 'walk', emo: 'neutral' }, P0 = {}, out = [], covers = W.obstacles.filter(x => x.cover), pp = Object.fromEntries(Object.entries(w.paths || {}).map(([k, v]) => [k, v.slice()]));
    for (const n of w.actors) P0[n] = [ctx.cast[n].position.x, ctx.cast[n].position.z];
    for (const e of ctx.events) { const id = e.frame.id, ag = e.agents.length ? e.agents : [];
      if (id === 'walk' || id === 'follow') { for (const n of ag) { const p = pp[n] && pp[n].shift(); if (p) P0[n] = p[p.length - 1]; } out.push(e); continue; }
      let need = 0; const goal = {};
      if (id === 'hide' && covers.length) { const ob = (e.object && covers.find(x => x.name === e.object)) || covers[0], eye = ctx.threats.length ? (() => { const c = ctx.cast[ctx.threats[0]]; return [c.position.x, 1.6, c.position.z]; })() : [0, 1.6, 0]; ag.forEach((n, i) => { goal[n] = W.coverSpot(ob, eye, i - (ag.length - 1) / 2); }); }
      if (id === 'lift' && e.object && ctx.named && ctx.named[e.object]) { const m = ctx.named[e.object]; ag.forEach((n, i) => { goal[n] = [m.position.x + (i ? -1 : 1) * 0.7, m.position.z]; }); }
      if ((id === 'pull' || id === 'push') && e.object && ctx.named && ctx.named[e.object] && w.dest && w.dest[e.object]) { const m = ctx.named[e.object], D = w.dest[e.object], dx = D[0] - m.position.x, dz = D[1] - m.position.z, L = Math.hypot(dx, dz) || 1, d = [dx / L, dz / L], k = id === 'pull' ? 1.9 : -0.9;
        ag.forEach((n, i) => { goal[n] = [m.position.x + d[0] * k - d[1] * (i - (ag.length - 1) / 2) * 0.8, m.position.z + d[1] * k + d[0] * (i - (ag.length - 1) / 2) * 0.8]; }); }
      for (const n of Object.keys(goal)) { need = Math.max(need, Math.hypot(goal[n][0] - P0[n][0], goal[n][1] - P0[n][1]) / (o.travelSpeed ?? 1.4)); P0[n] = goal[n]; }
      if (need > 0.7) { const pre = { text: '(move)', mark: '', frame: wf, agents: ag.slice(), object: undefined, profile: e.profile, dur: need, synthetic: true }; out.push(pre); e.pre = pre; }
      out.push(e); }
    ctx.events = out; }
  { const pp = Object.fromEntries(Object.entries(w.paths || {}).map(([k, v]) => [k, v.slice()])); for (const e of ctx.events) if (!e.synthetic && (e.frame.id === 'walk' || e.frame.id === 'follow')) { let need = 0; for (const n of e.agents) { const p = pp[n] && pp[n].shift(); if (p) need = Math.max(need, p.reduce((a, q, i) => i ? a + Math.hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0) / (o.walkSpeed ?? 1.3)); } e.dur = Math.max(e.dur, need); } } /* a walk lasts as long as its path needs */ ctx.plan = planMicro(ctx.events, w, { pace: o.pace ?? 1, bearings: (o.bearings || [-35, 28, -12, 40, -50, 15]).map(b => b + (o.bearingBase ?? 180)), cast: w.actors });
  ctx.profiles = o.profiles || {}; ctx.hooks = o.hooks || []; ctx.endT = ctx.plan[ctx.plan.length - 1].t1; const gnd = (x, z) => W.height(x, z);

  // ---------- 1. movement + object timeline from the EVENTS (one record per event: window = first micro-beat t0 .. last micro-beat t1)
  const win = new Map(); for (const s of ctx.plan) { const m = s.beat.micro; if (!m || !m.event) continue; const r = win.get(m.event) || { ev: m.event, t0: s.t0, t1: s.t1, micro: m }; r.t0 = Math.min(r.t0, s.t0); r.t1 = Math.max(r.t1, s.t1); win.set(m.event, r); }
  const evs = [...win.values()].sort((a, b) => a.t0 - b.t0), segs = {}, pos = {}, yaw0 = {}; for (const n of w.actors) { const c = ctx.cast[n]; pos[n] = [c.position.x, c.position.z]; segs[n] = []; yaw0[n] = c.userData.spec.yaw || 0; }
  const faces = []; ctx.faces = faces;
  const objs = {}, objState = (name) => objs[name] || (objs[name] = { name, mesh: (ctx.named || {})[name], rest: null, held: null, H: 0.5, W: 0.5 });
  for (const [name, m] of Object.entries(ctx.named || {})) { const s = objState(name); const b = new THREE.Box3().setFromObject(m); s.H = b.max.y - b.min.y; s.W = Math.max(b.max.x - b.min.x, b.max.z - b.min.z); s.rest = [m.position.x, m.position.z]; }
  const route = (a, b) => W.obstacles.length ? W.route(a, b, { bounds: o.bounds || [-5, 3, 5, 17] }) : [a, b];
  const yawPrev = Object.assign({}, yaw0), preWin = (r) => { const q = r.ev.pre && win.get(r.ev.pre); return q ? [q.t0, q.t1] : null; };
  const addSeg = (n, t0, t1, path, extra = {}) => { const pts = []; for (let i = 1; i < path.length; i++) { const r = route(path[i - 1], path[i]); r.forEach((p, k) => { if (k || !pts.length) pts.push(p); }); } if (pts.length < 2) pts.push(path[path.length - 1]); let L = 0; const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(L += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    if (extra.window) { t0 = extra.window[0]; t1 = extra.window[1]; } else if (extra.arriveBy != null) { t1 = extra.arriveBy; const lastEnd = segs[n].length ? segs[n][segs[n].length - 1].t1 : 0; t0 = Math.max(lastEnd, t1 - Math.max(0.5, L / 1.4)); }
    const s = Object.assign({ n, t0, t1, pts, cum, L, action: 'walk', turn: 0.35, yawFrom: yawPrev[n] }, extra), la = pts[pts.length - 2], lb = pts[pts.length - 1]; segs[n].push(s); pos[n] = lb; yawPrev[n] = s.yawEnd != null ? s.yawEnd : Math.atan2(lb[0] - la[0], lb[1] - la[1]); return s; };
  const nearestCover = (n) => W.obstacles.filter(x => x.cover).sort((p, q) => Math.hypot(p.box.min.x - pos[n][0], p.box.min.z - pos[n][1]) - Math.hypot(q.box.min.x - pos[n][0], q.box.min.z - pos[n][1]))[0];
  const eyeAt = (t) => { if (!ctx.threats.length) return [0, 1.6, 0]; w.at && w.at(t); const c = ctx.cast[ctx.threats[0]]; const h = c.localToWorld(c.userData.anchor('head').clone()); return [h.x, h.y, h.z]; };
  // candidate spots ring the cover; keep those from which a crouched head (0.8 m x scale) is occluded from EVERY sampled threat eye during [t0, t1+1.5] and that are reachable; nearest to the actor wins; later agents keep 0.6 m from earlier ones
  const taken = [];
  const hideSpot = (ob, n, i, cnt, r) => { const sc = ctx.cast[n].userData.scale || 1, eyes = []; for (let t = r.t0; t <= r.t1 + 1.5; t += 0.25) eyes.push(eyeAt(t)); const cx = (ob.box.min.x + ob.box.max.x) / 2, cz = (ob.box.min.z + ob.box.max.z) / 2, hx = (ob.box.max.x - ob.box.min.x) / 2, hz = (ob.box.max.z - ob.box.min.z) / 2, cand = [];
    for (let a = 0; a < 360; a += 10) for (const g of [0.4, 0.55, 0.7]) { const dx = Math.sin(a * Math.PI / 180), dz = Math.cos(a * Math.PI / 180), k = 1 / Math.max(Math.abs(dx) / hx, Math.abs(dz) / hz), x = cx + dx * (k + g), z = cz + dz * (k + g); if (!W.walkable(x, z, 0.2)) continue;
      const head = [x, gnd(x, z) + 0.8 * sc, z]; if (eyes.every(e => W.occluded(e, head))) cand.push([x, z]); }
    cand.sort((p, q) => Math.hypot(p[0] - pos[n][0], p[1] - pos[n][1]) - Math.hypot(q[0] - pos[n][0], q[1] - pos[n][1]));
    const pick = cand.find(c => taken.every(t => Math.hypot(t[0] - c[0], t[1] - c[1]) > 0.6)) || cand[0] || W.coverSpot(ob, eyeAt(r.t0), i - (cnt - 1) / 2); taken.push(pick); return pick; };
  const paths = Object.fromEntries(Object.entries(w.paths || {}).map(([k, v]) => [k, v.slice()]));
  for (const r of evs) { const id = r.ev.frame.id, ag = r.micro.agents.length ? r.micro.agents : r.ev.agents, obj = r.ev.object && objs[r.ev.object];
    if ((id === 'walk' || id === 'follow') && !r.ev.synthetic) for (const n of ag) { const p = paths[n] && paths[n].shift(); if (p) addSeg(n, r.t0, r.t1, [pos[n]].concat(p.slice(p[0][0] === pos[n][0] && p[0][1] === pos[n][1] ? 1 : 0)), { yawEnd: null }); }
    if (id === 'hide') ag.forEach((n, i) => { const ob = (r.ev.object && W.obstacles.find(x => x.name === r.ev.object)) || nearestCover(n); if (!ob) return; ob.users = (ob.users || 0) + 1; const spot = hideSpot(ob, n, i, ag.length, r); const cx = (ob.box.min.x + ob.box.max.x) / 2, cz = (ob.box.min.z + ob.box.max.z) / 2;
        addSeg(n, 0, 0, [pos[n], spot], { arriveBy: r.t0 + 0.25, window: preWin(r), yawEnd: Math.atan2(spot[0] - cx, spot[1] - cz) + (i % 2 ? -0.5 : 0.5), spot, cover: ob }); });
    if (id === 'lift' && obj) { const dest = w.dest && w.dest[obj.name]; const o0 = obj.rest.slice(), d = dest ? [dest[0] - o0[0], dest[1] - o0[1]] : [-1, 0.3], L = Math.hypot(...d) || 1, dir = [d[0] / L, d[1] / L], gap = obj.W / 2 + 0.22; obj.axis = dir; obj.dest = dest; obj.liftEv = r;
      ag.forEach((n, i) => { const s = (i === 0 ? 1 : -1) * gap, spot = [o0[0] + dir[0] * s, o0[1] + dir[1] * s]; obj['p' + i] = n; addSeg(n, 0, 0, [pos[n], spot], { arriveBy: r.t0 + 0.25, window: preWin(r), yawEnd: Math.atan2(-dir[0] * Math.sign(s), -dir[1] * Math.sign(s)), role: i === 0 ? 'front' : 'back' }); }); obj.carriers = ag.slice(); obj.tGrab = r.t0 + 0.7; }
    if (id === 'carry') { const ob = Object.values(objs).find(x => x.carriers && x.carriers.every(n => ag.includes(n))) || Object.values(objs).find(x => x.carriers); if (ob && ob.dest) { const [dx, dz] = [ob.dest[0] - ob.rest[0], ob.dest[1] - ob.rest[1]], gap = ob.W / 2 + 0.22; ob.carriers.forEach((n, i) => { const s = (i === 0 ? 1 : -1) * gap, end = [ob.dest[0] + ob.axis[0] * s, ob.dest[1] + ob.axis[1] * s], st = pos[n];
        addSeg(n, r.t0, r.t1, [st, end], { action: 'carryWalk', role: i === 0 ? 'front' : 'back', yawEnd: Math.atan2(dx, dz), turn: 0.7 }); }); ob.tCarry0 = r.t0; ob.tCarry1 = r.t1; ob.tRel = r.t1 + 0.0; } }
    if ((id === 'pull' || id === 'push') && obj && w.dest && w.dest[obj.name]) { const D = w.dest[obj.name], L0 = obj.rest.slice(), dx = D[0] - L0[0], dz = D[1] - L0[1], L = Math.hypot(dx, dz) || 1, d = [dx / L, dz / L], k = id === 'pull' ? 1.9 : -0.9, ang = Math.atan2(dx, dz);
      obj.drag = { mode: id, t0: r.t0 + 0.3, t1: r.t1, L0, D, d, k, ag: ag.slice() };
      ag.forEach((n, i) => { const o2 = (i - (ag.length - 1) / 2) * 0.8, a = [L0[0] + d[0] * k - d[1] * o2, L0[1] + d[1] * k + d[0] * o2], b = [D[0] + d[0] * k - d[1] * o2, D[1] + d[1] * k + d[0] * o2];
        if (Math.hypot(pos[n][0] - a[0], pos[n][1] - a[1]) > 0.4) addSeg(n, 0, 0, [pos[n], a], { arriveBy: r.t0 + 0.3, window: preWin(r), yawEnd: ang + (id === 'pull' ? Math.PI : 0) });
        addSeg(n, r.t0 + 0.3, r.t1, [a, b], { action: id === 'pull' ? 'dragWalk' : 'pushWalk', yawEnd: ang + (id === 'pull' ? Math.PI : 0), turn: 0.4 }); }); }
    if (id === 'speak' && ag.length) { const a = r.ev.agents[0] || ag[0], b = r.ev.agents[1] || w.actors.find(x => x !== a); if (b) { faces.push({ n: a, t0: r.t0, t1: r.t1 + 0.4, to: b }, { n: b, t0: r.t0, t1: r.t1 + 0.4, to: a }); } }
    if (id === 'put') { const ob = Object.values(objs).find(x => x.carriers); if (ob) ob.tRel = r.t1 - 0.1, ob.putEv = r; } }
  for (const ob of Object.values(objs)) if (ob.carriers && ob.tRel == null) ob.tRel = ctx.endT;
  w.moveTo = null;   // (legacy) the planner now derives every destination from the story + the World
  for (const n of w.actors) segs[n].sort((a, b) => a.t0 - b.t0);

  // ---------- 2. evaluation of the shared timeline at time t
  const startPos = Object.fromEntries(w.actors.map(n => [n, [ctx.cast[n].position.x, ctx.cast[n].position.z]]));
  const sample = (s, t) => { const u = clamp01((t - s.t0) / Math.max(0.01, s.t1 - s.t0)), e = 0.75 * u + 0.25 * sm(u), d = s.L * e; let i = 1; while (i < s.pts.length - 1 && s.cum[i] < d) i++; const a = s.pts[i - 1], b = s.pts[i], k = (d - s.cum[i - 1]) / Math.max(1e-6, s.cum[i] - s.cum[i - 1]); return { x: a[0] + (b[0] - a[0]) * k, z: a[1] + (b[1] - a[1]) * k, yaw: Math.atan2(b[0] - a[0], b[1] - a[1]), d, moving: t >= s.t0 && t < s.t1 }; };
  const actorAt = (n, t) => { let p = { x: startPos[n][0], z: startPos[n][1], yaw: yaw0[n], moving: false, seg: null, d: 0 }; for (const s of segs[n]) { if (t < s.t0) break; const q = sample(s, t); p = { x: q.x, z: q.z, yaw: q.yaw, moving: q.moving, seg: s, d: q.d, done: t >= s.t1 }; } return p; };
  const objAt = (ob, t) => { const x0 = ob.rest[0], z0 = ob.rest[1]; if (ob.drag) { const q = ob.drag, u = clamp01((t - q.t0) / Math.max(0.01, q.t1 - q.t0)); const x = q.L0[0] + (q.D[0] - q.L0[0]) * (0.75 * u + 0.25 * sm(u)), z = q.L0[1] + (q.D[1] - q.L0[1]) * (0.75 * u + 0.25 * sm(u)); return [x, gnd(x, z) + ob.H / 2, z]; } if (!ob.carriers) return [x0, gnd(x0, z0) + ob.H / 2, z0]; let x = x0, z = z0; if (t >= ob.tGrab) { const ps = ob.carriers.map(n => actorAt(n, t)), mx = ps.reduce((a, p) => a + p.x, 0) / ps.length, mz = ps.reduce((a, p) => a + p.z, 0) / ps.length; x = mx; z = mz; }
    if (t >= ob.tRel && ob.dest) { x = ob.dest[0]; z = ob.dest[1]; } const lift = 0.55 * (sm((t - ob.tGrab) / 1.1) - sm((t - (ob.tRel - 0.9)) / 0.9)); return [x, gnd(x, z) + ob.H / 2 + lift, z]; };
  w.headM = (n) => 0.49 * (ctx.cast[n].userData.scale || 1);   // bean head diameter in metres (116 px radius on a 1000 px card = 2.1 m)
  w.moving = (agents, t0, t1) => (agents || w.actors).some(n => segs[n].some(s => s.t0 < t1 && s.t1 > t0 && s.L > 0.6));
  w.at = (t) => { for (const n of w.actors) { const p = actorAt(n, t), c = ctx.cast[n]; W.place(c, p.x, p.z); c.userData.spec.yaw = p.yaw; } for (const ob of Object.values(objs)) if (ob.mesh && (ob.carriers || ob.drag)) { const p = objAt(ob, t); ob.mesh.position.set(p[0], p[1] - ob.H / 2, p[2]); } for (const h of ctx.hooks) h(t); scene.updateMatrixWorld(true); };
  ctx.objs = objs; ctx.segs = segs; for (const ob of Object.values(objs)) if (ob.drag && ob.drag.mode === 'pull') { const g = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 1, 6), new THREE.MeshStandardMaterial({ color: '#8a6a3a', roughness: 1 })); g.userData.noInk = true; scene.add(g); ob.rope = g; }

  // ---------- 3. shot RECIPES: what the audience must see for each kind of event (the plan's generic shot kinds are re-aimed here; the solver then frames them)
  //  hide/peek -> side-on wide of the approach and drop (body + cover), then a camera BEHIND the hiders looking over them at the threat (the cover visibly hides them);
  //  lift/carry/put -> an action shot of the carriers WITH the load (knees, torso, hands, box), never an object-only insert;  walk -> tracking (handled by the director)
  const cyc = {};
  for (const s of ctx.plan) { const m = s.beat.micro; if (!m || !m.event) continue; const id = m.event.frame.id, ag = (m.agents && m.agents.length ? m.agents : m.event.agents);
    if (id === 'hide' || id === 'peek') { const ob = W.obstacles.find(x => x.cover); if (!ob) continue; const cx = (ob.box.min.x + ob.box.max.x) / 2, cz = (ob.box.min.z + ob.box.max.z) / 2, who = ag[0], sg = segs[who].find(q => q.cover), p = sg ? sg.pts[sg.pts.length - 1] : pos[who], thr = ctx.threats[0];
      const side = Math.atan2(p[0] - cx, p[1] - cz) * 180 / Math.PI;
      if (s.kind === 'insert' || s.kind === 'reaction' || m.clip === 'peek') { s.kind = 'reaction'; s.subject = who; s.object = ob.name; s.bearing = side + (m.clip === 'peek' ? -16 : 16); s.needObj = true; }   // camera on the hiders' side: their faces (they look back at the threat) with the cover they press against
      else if (s.kind === 'action') { s.object = ob.name; s.needObj = true; s.bearing = side - 80; } }   // profile of the approach + drop, cover in frame
    if (id === 'speak' && s.kind !== 'establish') { const a = m.event.agents[0] || ag[0], b = m.event.agents[1] || w.actors.find(x => x !== a), who = m.subject || a, other = who === a ? b : a; if (!b) continue; const pw = ctx.cast[who].position, po = ctx.cast[other].position, ang = Math.atan2(po.x - pw.x, po.z - pw.z) * 180 / Math.PI;   // over-the-shoulder: the camera stands behind the OTHER person and sees both faces
      s.kind = 'action'; s.subject = who; s.object = other; s.needObj = true; s.bearing = ang + ((cyc.sp = (cyc.sp || 0) + 1) % 2 ? 16 : -16); }
    if (id === 'lift' || id === 'carry' || id === 'put' || id === 'pull' || id === 'push') { const on = m.event.object || Object.values(objs).find(x => x.carriers)?.name || Object.keys(objs)[0]; const k = (cyc[id] = (cyc[id] ?? -1) + 1) % 3; s.kind = k === 1 ? 'twoShot' : 'action'; s.subject = ag[k === 2 ? 1 : 0] || ag[0]; s.object = on; s.needObj = true; } }
  // ---------- 3b. shots: solved against the time-aware world
  for (const s of ctx.plan) if (s.kind === 'insert' && !s.object) { const a = s.beat.micro?.agents?.[0] || w.actors[0], h = w.head(a); s.object = (w.objects || []).slice().sort((p, q) => w.centre(p).distanceTo(h) - w.centre(q).distanceTo(h))[0]; }
  for (const s of ctx.plan) if (!s.subject && ['action', 'reaction', 'twoShot'].includes(s.kind)) s.subject = s.beat.micro?.agents?.[0] || w.actors[0];
  ctx.shots = resolveShots(ctx.plan, w, { fov }); w.at(0); ctx.tracks = tracksFromPlan(ctx.plan, w, { profiles: o.profiles || {} });
  console.error('EVENTS', ctx.events.map(e => `${e.frame.id}[${e.agents}]${e.object ? '>' + e.object : ''}${e.isCause ? '(cause)' : ''}`).join(' '));
  console.error('PLAN', ctx.plan.map(p => `${p.kind}:${p.subject || p.object || '-'}:${(p.t1 - p.t0).toFixed(1)}`).join(' '), 'total', ctx.endT.toFixed(1), 'DROPPED', (ctx.shots.dropped || []).join(','), 'UNFIT', ctx.shots.filter(s => !s.fit).map(s => s.id).join(','));
  console.error('SEGS', Object.entries(segs).map(([n, a]) => n + ':' + a.map(s => `${s.action}${s.t0.toFixed(1)}-${s.t1.toFixed(1)}(${s.L.toFixed(1)}m)`).join(',')).join(' '));

  // ---------- 4. grips: after the cards are redrawn this frame, a held object sits on the REAL hand anchors (gripErr measures how well)
  ctx.post.push((t) => { for (const ob of Object.values(objs)) { if (!ob.carriers || !ob.mesh) continue; const g = ctx.grips.find(x => x.obj === ob.mesh) || (ctx.grips.push({ obj: ob.mesh, state: 'rest', err: null }), ctx.grips[ctx.grips.length - 1]);
      if (t < ob.tGrab || t >= ob.tRel) { g.state = t >= ob.tRel ? 'placed' : 'rest'; g.err = null; continue; }
      const pts = []; for (const n of ob.carriers) { const c = ctx.cast[n]; c.updateMatrixWorld(true); const A = c.userData.cv && c.userData.cv.anchors; if (!A || !A.hands) continue; for (let k = 0; k < A.hands.length; k++) pts.push(c.localToWorld(c.userData.anchor('hands', k).clone())); } if (!pts.length) continue;
      const m = pts.reduce((a, p) => a.add(p), new THREE.Vector3()).multiplyScalar(1 / pts.length), floor = gnd(m.x, m.z) + ob.H / 2; ob.mesh.position.set(m.x, Math.max(floor, m.y + 0.3 * ob.H) - ob.H / 2, m.z);
      ob.mesh.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(ob.mesh), cs = [], cam = ctx.camera; for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) cs.push(new THREE.Vector3(x, y, z).project(cam));
      const rx0 = Math.min(...cs.map(p => p.x)), rx1 = Math.max(...cs.map(p => p.x)), ry0 = Math.min(...cs.map(p => p.y)), ry1 = Math.max(...cs.map(p => p.y)), asp = cam.aspect, th = Math.tan(cam.fov * Math.PI / 360);
      // IMAGE-SPACE contact (cards are billboards: depth is invisible): distance in the picture from each hand to the box's screen rectangle, in metres at the box depth
      g.err = Math.max(...pts.map(p => { const q = p.clone().project(cam), dx = Math.max(rx0 - q.x, 0, q.x - rx1) * asp, dy = Math.max(ry0 - q.y, 0, q.y - ry1); return Math.hypot(dx, dy) * th * cam.position.distanceTo(m); })); g.state = 'held'; } });
  await directed(ctx, Object.fromEntries(ctx.shots.map(s => [s.id, s])), 'inline'); ctx.mustSee([]); look(ctx, o.look || {});
  ctx.actorAt = actorAt; ctx.objAt = objAt;
}

export function play(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t);
  Object.entries(ctx.cast).forEach(([k, c], i) => ctx.life(c, t, k.length * 3 + i));
  driveCast(ctx.cast, ctx.tracks, t, ctx.profiles);
  for (const [n, c] of Object.entries(ctx.cast)) { const sp = c.userData.spec, scale = c.userData.scale || 1, p = ctx.actorAt(n, t);
    // breathing bob lives in the DRAWING (hips), never in the card: a card bob lifts the soles off the deck
    const b = c.userData.bob || 0; c.userData.bob = 0; sp.pose = Object.assign({}, sp.pose, { bob: ((sp.pose && sp.pose.bob) || 0) - b / (2.1 * scale / 1000) });
    c.position.x = p.x; c.position.z = p.z; const s = p.seg;
    let yaw = p.yaw; if (s && !p.moving) { if (s.yawEnd != null) { const k = sm((t - s.t1) / 0.35); yaw = s.yawEnd - angDiff(s.yawEnd, p.yaw) * (1 - k); } }
    else if (s && p.moving && s.turn) { const k = sm((t - s.t0) / s.turn); yaw = p.yaw - angDiff(p.yaw, s.yawFrom) * (1 - k); }
    sp.yaw = yaw;
    if (s && p.moving) { sp.action = s.action; sp.t = p.d / (STRIDE * scale); sp.blend = undefined; sp.carryRole = s.role; }
    else { if (/^(walk|carryWalk|run)$/.test(sp.action)) { sp.action = 'stand'; sp.t = 0; } if (sp.blend && /^(walk|carryWalk)$/.test(sp.blend.action)) sp.blend = undefined; if (s && s.role) sp.carryRole = s.role; } }
  if (ctx.W) ctx.W.snap();
  for (const f2 of ctx.faces || []) { }
  for (const [n, c] of Object.entries(ctx.cast)) { const sp = c.userData.spec, fw = (ctx.faces || []).find(q => q.n === n && t >= q.t0 && t < q.t1); if (fw) { sp.lookAt = fw.to; sp.lookCheat = 0.5; } else if (sp.lookAt && typeof sp.lookAt === 'string') delete sp.lookAt; }
  for (const ob of Object.values(ctx.objs || {})) { if (!ob.drag || !ob.mesh) continue; const p = ctx.objAt(ob, t); ob.mesh.position.set(p[0], p[1] - ob.H / 2, p[2]);
    if (ob.rope) { const q = ob.drag, n0 = q.ag.map(n => ctx.cast[n]), hx = n0.reduce((a, c) => a + c.position.x, 0) / n0.length, hz = n0.reduce((a, c) => a + c.position.z, 0) / n0.length, hy = ctx.W.height(hx, hz) + 0.62, ex = p[0] + q.d[0] * ob.W / 2, ez = p[2] + q.d[1] * ob.W / 2, ey = p[1];
      const A = new ctx.THREE.Vector3(hx, hy, hz), B = new ctx.THREE.Vector3(ex, ey, ez), m = A.clone().add(B).multiplyScalar(0.5), L = A.distanceTo(B); ob.rope.position.copy(m); ob.rope.scale.set(1, L, 1); ob.rope.quaternion.setFromUnitVectors(new ctx.THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); } }
  for (const h of ctx.hooks) h(t); }
