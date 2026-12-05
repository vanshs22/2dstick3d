// CINEMA: a camera that exists INSIDE the 3D set. Rigs move the camera through space at a fixed lens (a real dolly changes
// parallax; a zoom does not). A shot = { id, t0, t1, rig, fov, ... }. makeRig(ctx, shot) returns t -> { pos, look, fov, roll }.
// Rules enforced by lintShotRig: lens change <= 5 % in a shot unless deliberate; a moving rig needs a near-layer object
// (foreground) so the move shows parallax; film-level camera-height variety.
// Points can be arrays [x,y,z], a card/prop name (ctx.cast[name] / ctx.named[name]), or a function (t) => [x,y,z].
import { Vector3 } from 'three';
import { E } from './motion.js';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const V = (a) => new Vector3(a[0], a[1], a[2]);

export function resolver(ctx) {
  const headOf = (c) => { const h = c.userData.anchor ? c.localToWorld(c.userData.anchor('head').clone()) : c.position.clone(); return h; };
  const P = (p, t = 0) => { if (p == null) return null; if (Array.isArray(p)) return V(p); if (typeof p === 'function') return V(p(t)); if (p.isVector3) return p.clone();
    const o = (ctx.cast && ctx.cast[p]) || (ctx.named && ctx.named[p]); if (!o) throw new Error(`cinema: unknown subject '${p}'`);
    return o.userData && o.userData.card ? headOf(o) : new Vector3().setFromMatrixPosition(o.matrixWorld); };
  const heading = (name) => { const o = ctx.cast && ctx.cast[name]; const y = o ? (o.userData.spec.yaw ?? 0) : 0; return new Vector3(Math.sin(y), 0, Math.cos(y)); };
  return { P, heading, headOf };
}

// move timing inside a shot: the camera holds (with a creep along its last direction), makes one move of `dur` seconds starting at
// `at` (seconds from the shot start; default 0.25 s), then holds again. Easing = the reference's velocity peak at 40 %.
function progress(shot, t) { const m = shot.move || {}, at = m.at ?? 0.25, dur = m.dur ?? Math.max(0.5, (shot.t1 - shot.t0) - at - 0.3); return { u: (m.ease === 'out' ? E.out : E.ref)(clamp((t - shot.t0 - at) / dur)), hold: Math.max(0, t - shot.t0 - at - dur) }; }

export function makeRig(ctx, shot) {
  const { P, heading } = resolver(ctx), fov = shot.fov ?? 45, roll = shot.roll ?? 0, r = shot.rig;
  const out = (pos, look, extra = 0, t = 0) => { const a = shot.shake || 0; const n = a ? [Math.sin(t * 7.3) * a, Math.sin(t * 5.1 + 1) * a * 0.7, Math.sin(t * 6.2 + 2) * a] : [0, 0, 0];
    return { pos: [pos.x + n[0], pos.y + n[1], pos.z + n[2]], look: [look.x + n[0] * 0.5, look.y + n[1] * 0.5, look.z], fov: fov * (1 + (shot.fov1 ? ((shot.fov1 / fov) - 1) * extra : 0)), roll }; };
  return (t) => {
    const { u, hold } = progress(shot, t), creep = 0.04 * Math.min(hold, 3);   // metres of creep along the move direction after it ends
    if (r === 'static') { const p = P(shot.at, t), l = P(shot.look, t); return out(p, l, u, t); }
    if (r === 'dolly') {   // straight move through space; the look point can follow a subject
      const a = P(shot.from, t), b = P(shot.to, t), dir = b.clone().sub(a).normalize(), p = a.clone().lerp(b, u).addScaledVector(dir, creep), l0 = P(shot.look, t), l1 = shot.look1 ? P(shot.look1, t) : l0;
      return out(p, l0.clone().lerp(l1, u), u, t); }
    if (r === 'crane') {   // height changes while the camera keeps looking at the subject (a rising/falling reveal)
      const a = P(shot.from, t), b = P(shot.to, t), p = a.clone().lerp(b, u), l0 = P(shot.look, t), l1 = shot.look1 ? P(shot.look1, t) : l0;
      return out(p, l0.clone().lerp(l1, u), u, t); }
    if (r === 'orbit') {   // circle a centre: the background slides past the subject, which is how the camera 'knows' it is in 3D
      const c = P(shot.center, t), a = (shot.a0 + (shot.a1 - shot.a0) * u) * Math.PI / 180, rad = (shot.r0 ?? shot.radius) + ((shot.r1 ?? shot.radius) - (shot.r0 ?? shot.radius)) * u, h = (shot.h0 ?? shot.height) + ((shot.h1 ?? shot.height) - (shot.h0 ?? shot.height)) * u;
      const p = new Vector3(c.x + Math.sin(a) * rad, h, c.z + Math.cos(a) * rad), l = c.clone().add(V(shot.lookOffset || [0, 0, 0])); return out(p, l, u, t); }
    if (r === 'track') {   // side-following: camera travels with a (walking) subject at an offset in ITS frame (x right, z ahead)
      const s = P(shot.subject, t), hd = heading(shot.subject), right = new Vector3(hd.z, 0, -hd.x), o = shot.offset || [2.2, 0.1, 0.5], p = s.clone().addScaledVector(right, o[0]).addScaledVector(hd, o[2]); p.y = o[1] + (shot.height ?? s.y);
      const l = s.clone().addScaledVector(hd, shot.lead ?? 0.6); l.y = s.y + (shot.lookDy ?? 0); return out(p, l, 0, t); }
    if (r === 'over') {   // over-the-shoulder: behind A, looking at B
      const A = P(shot.subject, t), B = P(shot.target, t), d = B.clone().sub(A).setY(0).normalize(), side = new Vector3(d.z, 0, -d.x), p = A.clone().addScaledVector(d, -(shot.back ?? 1.1)).addScaledVector(side, shot.side ?? 0.45);
      p.y = A.y + (shot.up ?? 0.15); const push = u * (shot.push ?? 0), q = p.clone().addScaledVector(d, push); return out(q, B, 0, t); }
    if (r === 'pov') {   // through the subject's eyes toward a target
      const A = P(shot.subject, t), hd = heading(shot.subject), p = A.clone().addScaledVector(hd, shot.forward ?? 0.25), l = P(shot.target, t); return out(p, l, 0, t); }
    throw new Error(`cinema: unknown rig '${r}'`);
  };
}

// --- lint a rig on the built scene (call after build). Returns issue strings. objects: { fg: [obj...], mg, bg } as in shots.json layers.
export function lintShotRig(ctx, shot, objects = {}) {
  ctx.scene.updateMatrixWorld(true);   // objects were just placed: their world matrices are not computed yet
  const bad = [], f0 = shot.fov ?? 45, f1 = shot.fov1 ?? f0;
  if (Math.abs(f1 / f0 - 1) > 0.05 && !shot.deliberateLens) bad.push(`${shot.id}: lens changes ${(100 * (f1 / f0 - 1)).toFixed(0)} % inside the shot (max 5 %): that is a zoom, not camera movement. Move the camera (dolly/track/orbit/crane) or set deliberateLens:true`);
  const moving = ['dolly', 'track', 'orbit', 'crane'].includes(shot.rig);
  if (moving && objects.fg === undefined && !shot.parallaxBy) bad.push(`${shot.id}: a ${shot.rig} needs a foreground object (layers.fg) so the move shows parallax`);
  if (moving && shot.parallaxBy) { /* the shot states what provides its parallax (e.g. the subject itself is a large near object) */ } else if (moving && shot.rig !== 'track' && (objects.fg || []).length) {   /* a track follows a MOVING subject (the lint cannot replay the walker), so geometry is only checked for dolly/orbit/crane */ const cam = makeRig(ctx, shot), tanH = Math.tan(f0 * Math.PI / 360) * 0.5625; let seen = 0;   // foreground must be IN FRAME and nearer than the subject at 3 moments of the shot
    for (const q of [0.05, 0.15, 0.25, 0.35, 0.45, 0.55, 0.65, 0.75, 0.9]) { const c = cam(shot.t0 + (shot.t1 - shot.t0) * q), pos = V(c.pos), look = V(c.look), axis = look.clone().sub(pos).normalize(), dist = look.distanceTo(pos);
      if ((objects.fg || []).some(o => { const p = new Vector3().setFromMatrixPosition(o.matrixWorld), d = p.clone().sub(pos), along = d.dot(axis), lat = d.clone().addScaledVector(axis, -along).length(); const up0 = new Vector3(0, 1, 0), rt = axis.clone().cross(up0).normalize(), up = rt.clone().cross(axis).normalize(), dc = d.clone().add(new Vector3(0, 0.4, 0)), al2 = dc.dot(axis); return al2 > 0.4 && al2 < dist * 1.05 && Math.abs(dc.dot(rt)) < al2 * (tanH * 1.1 + 0.05) && Math.abs(dc.dot(up)) < al2 * Math.tan(f0 * Math.PI / 360) * 1.1; })) seen++; }   /* object centre (base + 0.4 m) inside the horizontal AND vertical frustum */
    if (!seen) { const c = cam((shot.t0 + shot.t1) / 2), pos = V(c.pos), look = V(c.look), axis = look.clone().sub(pos).normalize(); console.error('LINTDBG', shot.id, 'cam', c.pos.map(v => v.toFixed(1)), 'look', c.look.map(v => v.toFixed(1)), (objects.fg || []).map(o => { const p = new Vector3().setFromMatrixPosition(o.matrixWorld), d = p.clone().sub(pos), al = d.dot(axis); return [p.x.toFixed(1), p.y.toFixed(1), p.z.toFixed(1), 'along', al.toFixed(1), 'lat', d.clone().addScaledVector(axis, -al).length().toFixed(1)].join(' '); })); }
    if (!seen) bad.push(`${shot.id}: no foreground object is in frame and nearer than the subject at any of 9 sampled moments of the shot: no parallax`); }
  if (shot.rig === 'dolly') { const a = V(shot.from instanceof Function ? shot.from(shot.t0) : shot.from), b = V(shot.to instanceof Function ? shot.to(shot.t1) : shot.to), d = a.distanceTo(b); if (d < 0.6 && !(shot.look1 && JSON.stringify(shot.look1) !== JSON.stringify(shot.look))) bad.push(`${shot.id}: dolly moves only ${d.toFixed(2)} m: too little to change perspective (min 0.6 m); use a static shot`); }
  return bad;
}
export const heightClass = (y) => (y < 0.9 ? 'low' : y < 2.2 ? 'eye' : y < 6 ? 'high' : 'aerial');
