// VISUAL DIRECTOR: narration -> beats (event, actors, object, emotion) -> shot plan (grammar + variety rules) -> solved camera specs.
// Rule based and lexicon driven (shortcut: no language model; unknown verbs fall back to a generic interact beat. Upgrade: swap parseBeats for an LLM call that returns the same beat objects).
// Nothing here knows about a specific story or set: the scene supplies a `world` ({ points, actors, objects }) and the director chooses shots, sizes, angles and durations.
import { Vector3 } from 'three';
import { composeCam } from './staging.js';

// ---- 1. lexicon: verb -> event kind. kind decides which stages (progression) the beat expands into.
export const LEX = {
  arrive: /\b(ship(ped)?|arriv\w*|brought|hoist\w*|lower\w*|delivered|came|reached|appear\w*)\b/i,
  notice: /\b(saw|noticed|spotted|stared|looked|discover\w*|found)\b/i,
  react: /\b(laugh\w*|mock\w*|gasp\w*|cheer\w*|doubt\w*|scoff\w*|stopped laughing)\b/i,
  effort: /\b(pull\w*|haul\w*|lift\w*|drag\w*|push\w*|carr(y|ied)|heav\w*)\b/i,
  inspect: /\b(touch\w*|inspect\w*|examin\w*|lick\w*|knock\w*|test\w*)\b/i,
  reveal: /\b(survived|revealed|opened|unveil\w*|finally|turned out|but)\b/i,
};
export const EMO = { laugh: 'laugh', mock: 'laugh', gasp: 'awe', cheer: 'excited', doubt: 'suspicious', scoff: 'suspicious', stopped: 'worried', saw: 'shocked', noticed: 'shocked', found: 'awe', pull: 'strain', haul: 'strain', lift: 'strain', touch: 'awe', lick: 'confused' };
const STAGES = {   // progression per event kind (SO: introduce -> interact -> turn -> react -> signify, reduced to what the kind needs)
  arrive: ['establish', 'insert', 'action'],
  notice: ['action', 'reaction', 'insert'],
  react: ['reaction', 'reaction', 'twoShot', 'reveal'],
  effort: ['insert', 'action', 'insert', 'reaction'],
  inspect: ['action', 'insert', 'reaction'],
  reveal: ['insert', 'reaction', 'reveal'],
  generic: ['insert', 'action', 'reaction'],
};
// text, world: { actors: [names], objects: [names] } -> beats: [{ text, kind, actors, object, emotion, words, dur }]
export function parseBeats(text, world, { wps = 3.2 } = {}) {   // world.groups: { crew: [names] } lets narration name a group
  return text.split(/(?<=[.!?])\s+/).filter(Boolean).map((s) => {
    const kind = Object.keys(LEX).find((k) => LEX[k].test(s)) || 'generic', low = s.toLowerCase();
    let actors = world.actors.filter((a) => low.includes(a.toLowerCase()) || (world.alias && world.alias[a] && world.alias[a].test(low))); for (const [g, m] of Object.entries(world.groups || {})) if (low.includes(g)) actors = actors.concat(m.filter(x => !actors.includes(x)));
    const object = world.objects.find((o) => low.includes(o.toLowerCase())) || world.objects[0];   // object names may carry aliases: world.alias[name] = regex source
    const verb = (s.match(/\b(laugh|mock|gasp|cheer|doubt|scoff|stopped|saw|noticed|found|pull|haul|lift|touch|lick)/i) || [])[1];
    const words = s.split(/\s+/).length;
    return { text: s, kind, actors: actors.length ? actors : world.actors.slice(0, 1), object, emotion: EMO[(verb || '').toLowerCase()] || 'neutral', words, dur: Math.max(1.6, words / wps) };
  });
}

// ---- 2. shot grammar: size = how much of the frame the subject takes, move = camera behaviour, length bounds
export const SIZES = {
  establish: { size: 'wide', headFrac: 0.12, pitch: 10, move: 'pullReveal', len: [1.2, 1.8] },
  insert: { size: 'macro', headFrac: 0.3, pitch: 0, move: 'pushTo', len: [0.7, 1.1] },
  action: { size: 'medium', headFrac: 0.12, pitch: 3, move: 'pushTo', len: [1.0, 1.6] },
  reaction: { size: 'close', headFrac: 0.2, pitch: 0, move: 'pushTo', len: [0.8, 1.4] },
  twoShot: { size: 'medium', headFrac: 0.12, pitch: 4, move: 'travel', len: [1.0, 1.6] },
  reveal: { size: 'wide', headFrac: 0.14, pitch: 8, move: 'pullReveal', len: [1.2, 2.0] },
};
// beats -> plan [{ id, kind, subject, object, bearing, t0, t1, emotion, beat }]. Variety rules: no two neighbours with the same size/bearing (<30 deg apart); a reaction is never the first shot of a beat group
// unless the previous shot already showed its cause; reactors rotate through the actors; durations scale with the beat length and the shot kind's bounds.
export function planShots(beats, { t0 = 0, bearings = [-35, 28, -12, 40, -50, 15], seed = 1, cast = [] } = {}) {
  const plan = []; let t = t0, bi = seed, lastObjShown = false, ri = 0;
  for (const b of beats) {
    const stages = STAGES[b.kind] || STAGES.generic, n = stages.length, budget = b.dur;
    stages.forEach((kind0, k) => {
      const kind = plan.length === 0 && k === 0 ? 'establish' : kind0;   // every film opens by placing the audience in the location
      const g = SIZES[kind], base = budget / n, len = Math.min(g.len[1], Math.max(g.len[0], base));
      let bearing = bearings[bi++ % bearings.length], prev = plan[plan.length - 1];
      if (prev && Math.abs(bearing - prev.bearing) < 30) bearing = bearings[bi++ % bearings.length];
      let ds = kind, subject = b.actors[0];
      if (kind === 'reaction') { { const pool = cast.length ? cast.filter(a => a !== (prev && prev.subject)) : b.actors; subject = pool[ri++ % pool.length]; } if (!lastObjShown && b.object) ds = 'reaction'; }
      if (prev && prev.kind === ds && prev.subject === subject && prev.beat === b) ds = ds === 'action' ? 'insert' : 'action';   // never repeat the same framing
      const G = SIZES[ds]; plan.push({ id: `S${plan.length + 1}`, kind: ds, size: G.size, move: G.move, subject: ds === 'insert' ? null : subject, object: b.object, bearing, t0: t, t1: t + len, emotion: b.emotion, beat: b });
      if (ds === 'insert' || ds === 'establish') lastObjShown = true; t += len;
    });
  }
  return plan;
}

// ---- 3. framing solver: find the camera such that every REQUIRED point is inside the safe area and the primary point has the requested size.
// world.point(name) -> Vector3 (head of an actor or centre of an object). Shrinks the framing step by step until all required points fit; returns { pos, look, fov, fit }.
export function solveFraming({ primary, require = [], headFrac, headM, bearing, pitch, screen = [0, 0], fov = 46, aspect = 9 / 16, safe = 0.82, clamp, clear, noShrink, lenient }) {
  let hf = headFrac, c;
  for (let i = 0; i < (noShrink ? 1 : 14); i++) {
    c = composeCam({ target: primary, headFrac: hf, screen, bearing, pitch, headM, fov, aspect }); if (clamp) { const p0 = c.pos.slice(); clamp(c.pos); if (Math.hypot(c.pos[0] - p0[0], c.pos[1] - p0[1], c.pos[2] - p0[2]) > 0.05) { const L = primary.clone(); c.look = [L.x, L.y, L.z]; } }   // the clamp moved the camera: re-aim so the subject stays centred instead of sliding to the frame edge
    const cam = new Vector3(...c.pos), look = new Vector3(...c.look), up = new Vector3(0, 1, 0), fwd = look.clone().sub(cam).normalize(), right = fwd.clone().cross(up).normalize(), u = right.clone().cross(fwd), tv = Math.tan(fov * Math.PI / 360), th = tv * aspect;
    const ok = require.every((p) => { const d = p.clone().sub(cam), z = d.dot(fwd); if (z <= 0.1) return false; return Math.abs(d.dot(right) / z / th) < safe && Math.abs(d.dot(u) / z / tv) < safe; });
    if (ok && (!clear || clear(cam, look, [primary, ...require], lenient))) return Object.assign(c, { fit: true, headFrac: hf });
    hf *= 0.88;
  }
  return Object.assign(c, { fit: false, headFrac: hf });
}
// resolve a plan into cinema shot specs. world: { head(name)->Vector3, centre(name)->Vector3, size(name)->metres }. The shot's camera is solved from its subject AND its cause object (both must be in frame)
// so a reaction close-up always shows what is being reacted to.
export function resolveShots(plan, world, { fov = 46 } = {}) {
  // fallback chain: a shot that cannot be framed near its planned size (blocked, too far) becomes a different shot type instead of a distant, weak frame
  const CHAIN = { reaction: ['reaction', 'action', 'insert'], action: ['action', 'insert'], twoShot: ['twoShot', 'action'] };
  const solveOne = (s) => {
    if (world.at) world.at((s.t0 + s.t1) / 2);   // time-aware world: solve against where everyone WILL be during this shot
    const G = SIZES[s.kind], obj = s.object ? world.centre(s.object) : null, subj = s.subject ? world.head(s.subject) : obj;
    let primary = s.kind === 'insert' ? obj : subj, headM = s.kind === 'insert' || !s.subject ? world.size(s.object) : (world.headM ? world.headM(s.subject) : 0.5), hf0 = G.headFrac * (world.sizeScale || 1);   // small rooms: scenes ask for tighter framings (world.sizeScale) instead of an impossible 5 m lens distance
    const req = [primary]; if ((s.kind === 'reaction' || s.needObj) && obj) req.push(obj);   // needObj: an action shot that must also show its object/cause (hide behind cover, lift the box)
    if (s.kind === 'establish' || s.kind === 'reveal') { const pool = (s.beat.actors.length ? s.beat.actors : world.actors).map(world.head), near = obj ? pool.slice().sort((a, b) => a.distanceTo(obj) - b.distanceTo(obj)).slice(0, 2) : pool, pts = near.concat(obj ? [obj] : []); primary = pts.reduce((a, p) => a.add(p), new Vector3()).multiplyScalar(1 / pts.length); headM = Math.max(...pts.flatMap(a => pts.map(b => a.distanceTo(b)))) + 1.2; hf0 = 0.5; req.length = 0; req.push(...pts); } if (s.kind === 'twoShot') req.push(...s.beat.actors.map(world.head), obj);
    const screen = s.kind === 'reaction' && obj ? [subj.x <= obj.x ? 0.28 : -0.28, 0.1] : [0, s.kind === 'action' ? 0.05 : 0];
    // scored search over bearing x pitch x size: every candidate must keep all required points in the safe area, with clear line of sight and free space ahead of the lens.
    // score favours the planned size/bearing/pitch, a subject near a third line, and a level camera. If nothing fits at >= 60 % of the planned size the shot is flagged unframeable (fit:false) instead of silently shrinking to a distant frame.
    const cands = [s.bearing]; if (subj && obj && (s.kind === 'reaction' || s.kind === 'action')) { const ab = Math.atan2(subj.x - obj.x, subj.z - obj.z) * 180 / Math.PI; cands.push(ab - 22, ab + 22, ab - 45, ab + 45); } cands.push(...[-25, 25, -50, 50, -80, 80].map(d => s.bearing + d));
    let end = null, bearing = s.bearing, bestScore = -1e9;
    for (const b of cands) for (const dp of [0, 8, -6]) for (const k of [1, 0.88, 0.76, 0.66]) {
      const r = solveFraming({ primary, require: req.filter(Boolean), headFrac: hf0 * k, headM, bearing: b, pitch: G.pitch + dp, screen, fov, clamp: world.clamp, clear: world.clear, noShrink: true, lenient: s.kind === 'establish' || s.kind === 'reveal' }); if (!r.fit) continue;
      const sc = k * 2 - Math.abs(b - s.bearing) / 120 - Math.abs(dp) / 30; if (sc > bestScore) { bestScore = sc; end = Object.assign(r, { pitch: G.pitch + dp }); bearing = b; } }
    if (!end) { const r = solveFraming({ primary, require: req.filter(Boolean), headFrac: hf0 * 0.6, headM, bearing: s.bearing, pitch: G.pitch, screen, fov, clamp: world.clamp, clear: world.clear }); if (r.fit) { end = r; bestScore = 0.5; } }   /* last resort keeps the clearance test, only at a smaller size */
    s.bearing = bearing;   /* no candidate passes the clearance/coverage rules: report it (bestScore -1e9) so the chain tries another shot type or the previous shot holds - never an unchecked frame */
    return { G, end, bestScore };
  };
  let prevEnd = null, pendingT0 = null; const out = [];
  for (const s of plan) {
    let R = null; for (const kind of (CHAIN[s.kind] || [s.kind]).filter(k => k !== 'insert' || (s.object && !s.needObj))) { const probe = Object.assign({}, s, { kind }); R = solveOne(probe); if (R.bestScore >= 1.3 || kind === (CHAIN[s.kind] || [s.kind]).filter(k => k !== 'insert' || (s.object && !s.needObj)).slice(-1)[0]) { s.kind = kind; s.bearing = probe.bearing; break; } }
    if (R.bestScore < -1e8 && s.needObj) { const probe = Object.assign({}, s, { needObj: false, kind: s.kind === 'reaction' ? 'reaction' : 'action' }); const R2 = solveOne(probe); if (R2.bestScore > -1e8) { R = R2; s.needObj = false; s.kind = probe.kind; s.bearing = probe.bearing; } }   // the pair cannot be framed together: frame the subject alone rather than hold the previous shot
    if (R.bestScore < -1e8) { if (out.length) out[out.length - 1].t1 = s.t1; else pendingT0 = s.t0; out.dropped = (out.dropped || []).concat(s.id); continue; }   // nothing frames it: drop the shot, the previous one holds (a weak frame is worse than no frame)
    const { G, end } = R; let trackEnd = null;
    if (world.moving && s.subject && (s.kind === 'action' || s.kind === 'reaction' || s.kind === 'twoShot') && world.moving(s.beat.actors, s.t0, s.t1)) {   // TRACK: the subject travels during the shot, so the camera travels with it (same bearing/pitch/size at both ends)
      const at = (t) => { world.at && world.at(t); const subj = world.head(s.subject), hf = end.headFrac ?? G.headFrac; return solveFraming({ primary: subj, require: [subj], headFrac: hf, headM: world.headM ? world.headM(s.subject) : 0.5, bearing: s.bearing, pitch: end.pitch ?? G.pitch, screen: [0, 0.05], fov, clamp: world.clamp, clear: world.clear, noShrink: false }); };
      const A = at(s.t0 + 0.05), B = at(s.t1 - 0.05); world.at && world.at((s.t0 + s.t1) / 2); trackEnd = A.fit && B.fit ? { A, B } : null; }
    // start framing = the same composition pulled back along the lens axis (push) / the end of a pull: a plain geometric move, never re-solved (re-solving ran away to 80 m)
    const ep = new Vector3(...end.pos), el = new Vector3(...end.look), ax = ep.clone().sub(el), back = Math.max(0.7, ax.length() * (G.move === 'pullReveal' ? 0.55 : 0.4)), sp = ep.clone().addScaledVector(ax.normalize(), back);
    const wide = { pos: sp.toArray(), look: end.look, fov }; if (world.clamp) world.clamp(wide.pos);
    const [a, b] = trackEnd ? [trackEnd.A, trackEnd.B] : G.move === 'pullReveal' ? [end, wide] : [wide, end];
    const len = s.t1 - s.t0;
    out.push({ id: s.id, t0: pendingT0 ?? s.t0, t1: s.t1, rig: 'dolly', from: a.pos, to: b.pos, look: a.look, look1: b.look, fov, move: { at: 0, dur: trackEnd ? len : Math.min(len, Math.max(0.7, len * 0.8)) }, parallaxBy: 'subject-framed', kind: s.kind, subject: s.subject, fit: end.fit, emotion: s.emotion });
    prevEnd = b; pendingT0 = null;
  }
  return out;
}

// ---- 4. performance director: beats -> per-actor key tracks (for motion.perform). Actors get DIFFERENT timings/actions by role and rank: the lead stays composed, the crowd ripples,
// the crew works in phase-offset cycles (cycles themselves are applied per frame by crewCycle()). lookAt targets come from the beat object so eyelines follow the story.
// roles: { lead: [names], crowd: [names], crew: [names] }
export function buildTracks(plan, roles, { object } = {}) {
  const seen = new Set(), beats = plan.map(p => p.beat).filter(b => !seen.has(b) && seen.add(b)), tracks = {}, add = (n, k) => (tracks[n] = tracks[n] || [{ t: -10, action: 'stand', emotion: 'neutral' }]).push(k);
  const t0Of = (b) => plan.find(p => p.beat === b).t0, PEAK = { laugh: ['laughBend', 'tearWipe', 'slapKnee', 'cheer'], awe: ['gasp', 'doubleTake', 'touch'], suspicious: ['doubt', 'shrug', 'doubt'] };
  for (const b of beats) { const t = t0Of(b), crowd = roles.crowd || [], lead = roles.lead || [], crew = roles.crew || [];
    if (b.kind === 'react') { const peaks = PEAK[b.emotion === 'laugh' ? 'laugh' : b.emotion === 'suspicious' ? 'suspicious' : 'awe'];
      const inst = b.actors.find(a => crowd.includes(a)), cr = inst ? [inst, ...crowd.filter(c => c !== inst)] : crowd;
      cr.forEach((n, i) => { const on = t + 0.18 + 0.27 * i + (i % 2) * 0.1; add(n, { t: on, action: peaks[i % peaks.length], emotion: b.emotion, dur: 0.45 + 0.1 * i }); add(n, { t: on + 1.1 + 0.2 * i, action: 'stand', emotion: b.emotion === 'laugh' ? 'smug' : 'awe', dur: 0.6 }); });
      lead.forEach(n => add(n, { t: t + 0.6, action: 'crossed', emotion: 'smugger', dur: 0.7 })); }
    else if (b.kind === 'notice') crowd.concat(lead).forEach((n, i) => add(n, { t: t + 0.2 * i, action: i === 0 ? 'doubleTake' : 'gasp', emotion: i === 0 ? 'shocked' : 'awe', dur: 0.4 }));
    else if (b.kind === 'effort') { crew.forEach((n, i) => add(n, { t: t + 0.12 * i, action: 'pull', emotion: 'strain', dur: 0.5 })); crowd.forEach((n, i) => add(n, { t: t + 0.3 * i, action: 'holdLow', emotion: 'worried', dur: 0.5 })); lead.forEach(n => add(n, { t: t + 0.2, action: 'crossed', emotion: 'smug', dur: 0.6 })); }
    else if (b.kind === 'inspect') { const who = b.actors[0]; add(who, { t, action: 'touch', emotion: 'awe', dur: 0.6 }); add(who, { t: t + 0.9, action: 'doubleTake', emotion: 'shocked', dur: 0.3 }); crowd.concat(lead).filter(n => n !== who).forEach((n, i) => add(n, { t: t + 0.3 + 0.2 * i, action: lead.includes(n) ? 'crossed' : 'doubt', emotion: lead.includes(n) ? 'focused' : 'suspicious', dur: 0.5 })); }
    else if (b.kind === 'arrive') crowd.concat(lead).forEach((n, i) => add(n, { t: t + 0.15 * i, action: lead.includes(n) ? 'crossed' : 'gasp', emotion: lead.includes(n) ? 'smug' : 'awe', dur: 0.5 }));
    else if (b.kind === 'reveal') crowd.concat(lead).forEach((n, i) => add(n, { t: t + 0.2 * i, action: lead.includes(n) ? 'crossed' : 'gasp', emotion: lead.includes(n) ? 'smugger' : 'awe', dur: 0.5 }));
  }
  for (const k of Object.keys(tracks)) tracks[k].sort((a, b) => a.t - b.t);
  return tracks;
}
// phase-offset pulling for a crew (period s): lean back + sink on the pull, recover on the release, each worker offset so nobody pulls in unison. Call after perform() each frame.
export function crewCycle(cards, t, active, { period = 1.3, offset = 0.15 } = {}) {
  cards.forEach((c, i) => { const sp = c.userData.spec; if (!active) return; const u = 0.5 + 0.5 * Math.cos(2 * Math.PI * (t / period - offset * i));
    sp.pose = Object.assign({}, sp.pose, { lean: -0.12 - 0.22 * u, drop: Math.round(6 + 14 * u), feet: [-20 - 12 * u, 110 - 18 * u] }); c.userData.bob = -0.015 * u; });
}

// line-of-sight + clearance test for the framing solver: the camera must not sit inside/near solid geometry (>= 0.6 m free ahead) and every required point must be visible
// (rays blocked only by hits within `tol` metres of the target). solids: meshes to test (skip cards, transparent, tiny props).
export function makeClear(THREE, solids, { tol = 0.5, ahead = 0.7, bodies = () => [], fov = 44, aspect = 9 / 16 } = {}) {   // bodies(): world centres of characters that must not stand between lens and subject
  const rc = new THREE.Raycaster(); let boxes = null;
  return (cam, look, pts, lenient) => {
    if (!boxes) boxes = solids.map(m => new THREE.Box3().setFromObject(m)).filter(b => b.max.y - b.min.y > 0.4 && b.max.x - b.min.x < 40);   // props/buildings only: the camera must never sit INSIDE one (even for wide/lenient shots)
    for (const b of boxes) if (b.distanceToPoint(cam) < 0.5) return false;   // inside or within 0.5 m of a prop: never
    { const up = new THREE.Vector3(0, -1, 0); rc.set(new THREE.Vector3(cam.x, cam.y + 1.0, cam.z), up); rc.near = 0; rc.far = 1.3;   /* camera under terrain / dune / rock surface: the highest surface below +6 m must be under the lens */
      const hit = rc.intersectObjects(solids, false).find(h => h.face && h.face.normal.clone().transformDirection(h.object.matrixWorld).y > 0.3); if (hit && hit.point.y > cam.y - 0.25) return false; }   /* only upward-facing surfaces count (a ceiling above the camera is fine) */
    rc.set(cam, look.clone().sub(cam).normalize()); rc.near = 0.02; rc.far = ahead; if (!lenient && rc.intersectObjects(solids, false).length) return false;
    if (!lenient) for (const p of pts) { const d = p.clone().sub(cam), L = d.length(); rc.set(cam, d.normalize()); rc.far = Math.max(0.1, L - tol); if (rc.intersectObjects(solids, false).length) return false; }
    // character bodies: project each other character's box to the screen; reject if it covers the subject point (primary = pts[0]) or swallows > 35 % of the frame
    const bs = bodies(); for (const b of bs) { const own = pts.some(q => Math.abs(b.p.x - q.x) + Math.abs(b.p.z - q.z) < 0.6);   /* the subject OR a required point (the listener of an over-the-shoulder) may be close */ const reqNear = pts.slice(1).some(q => Math.abs(b.p.x - q.x) + Math.abs(b.p.z - q.z) < 0.6); if (Math.hypot(b.p.x - cam.x, b.p.z - cam.z) < (reqNear ? 1.7 : own ? 1.0 : 2.2)) return false; /* an over-the-shoulder foreground person stays >= 1.7 m from the lens (never a giant head) */ }
    if (bs.length) { const cm = new THREE.PerspectiveCamera(fov, aspect, 0.05, 100); cm.position.copy(cam); cm.lookAt(look); cm.updateMatrixWorld(true); cm.updateProjectionMatrix();
      const P0 = pts[0].clone().project(cm), rect = (b) => { let x0 = 9, x1 = -9, y0 = 9, y1 = -9, behind = false; for (const dx of [-b.w, b.w]) for (const dz of [-b.w * 0.4, b.w * 0.4]) for (const y of [0, b.h]) { const v = new THREE.Vector3(b.p.x + dx, b.p.y + y, b.p.z + dz).project(cm); if (v.z > 1) behind = true; x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); y0 = Math.min(y0, v.y); y1 = Math.max(y1, v.y); } return behind ? null : { x0, x1, y0, y1 }; };
      for (const b of bs) { if (b.p.distanceTo(pts[0]) < 0.6 || Math.abs(b.p.x - pts[0].x) + Math.abs(b.p.z - pts[0].z) < 0.6) continue; const r = rect(b); if (!r) continue;
        if (b.p.distanceTo(cam) < pts[0].distanceTo(cam) && P0.x > r.x0 && P0.x < r.x1 && P0.y > r.y0 && P0.y < r.y1) return false;
        const req = pts.slice(1).some(q => Math.abs(b.p.x - q.x) + Math.abs(b.p.z - q.z) < 0.6);   // a required character (the listener in an over-the-shoulder) may fill the foreground, only never the subject point
        if ((!req || b.h < 1.2) && (Math.min(r.x1, 1) - Math.max(r.x0, -1)) * (Math.min(r.y1, 1) - Math.max(r.y0, -1)) / 4 > (b.h < 1.2 ? 0.15 : 0.3) && b.p.distanceTo(cam) < pts[0].distanceTo(cam)) return false; } }
    return true; };
}
