// CAMERA CHOREOGRAPHY: presets are specified by SUBJECT + FRAMING (not coordinates) and chained so each move starts where the previous one ended.
// A preset returns a cinema shot spec: { rig, from, to, look, look1, fov, ... }. chain(ctx, shots) fills missing `from` from the previous shot's end.
import { Vector3 } from 'three';
import { composeCam, frameOn, frameOnPoint } from './staging.js';
const C = (v) => (Array.isArray(v) ? v : v.toArray());
const spec = (rig, a, b, extra = {}) => Object.assign({ rig, from: a.pos, to: b.pos, look: a.look, look1: b.look, fov: a.fov }, extra);
// each endpoint: { who | point, headFrac, screen, bearing, pitch, headM } -> framing
const F = (ctx, e) => (e.who ? frameOn(ctx, e.who, Object.assign({ fov: e.fov }, e)) : frameOnPoint(new Vector3(...e.point), Object.assign({ fov: e.fov }, e)));
export const preset = {
  // fast dive from a high wide to a close framing (burst: use move {dur 0.5, ease 'out'})
  craneDive: (ctx, from, to, extra = {}) => spec('crane', F(ctx, from), F(ctx, to), Object.assign({ move: { at: 0.05, dur: 0.7, ease: 'out' } }, extra)),
  // push toward the action along the camera axis; ends on the destination framing
  pushTo: (ctx, from, to, extra = {}) => spec('dolly', F(ctx, from), F(ctx, to), Object.assign({ move: { at: 0.1, dur: 1.3 } }, extra)),
  // pull back from a detail to reveal the wider situation (framing 'to' is the wider one)
  pullReveal: (ctx, from, to, extra = {}) => spec('dolly', F(ctx, from), F(ctx, to), Object.assign({ move: { at: 0.15, dur: 1.4 } }, extra)),
  // subject-to-subject travel: the camera glides from framing A to framing B in one move (look point travels too)
  travel: (ctx, from, to, extra = {}) => spec('dolly', F(ctx, from), F(ctx, to), Object.assign({ move: { at: 0.1, dur: 1.2 } }, extra)),
  // lateral track beside a mover or along a line of people
  lateral: (ctx, from, to, extra = {}) => spec('dolly', F(ctx, from), F(ctx, to), Object.assign({ move: { at: 0, dur: 1.6 } }, extra)),
  // orbit around a subject: radius from the framing distance, sweep between two bearings
  orbitReveal: (ctx, who, { a0, a1, headFrac = 0.3, pitch = 0, height, extra = {} } = {}) => { const f = F(ctx, { who, headFrac, bearing: a0, pitch }), c = new Vector3(...f.look), p = new Vector3(...f.pos), r = Math.hypot(p.x - c.x, p.z - c.z);
    return Object.assign({ rig: 'orbit', center: c.toArray(), radius: r, height: height ?? p.y, a0, a1, fov: f.fov, move: { at: 0.1, dur: 1.6 } }, extra); },
  // orbit around a world POINT (a block, a hatch, the middle of a group): radius and height are explicit
  orbitPoint: (ctx, point, { a0, a1, radius = 3.5, height = 1.4, fov = 48, lookDy = 0, extra = {} } = {}) => Object.assign({ rig: 'orbit', center: [point[0], point[1] + lookDy, point[2]], radius, height, a0, a1, fov, move: { at: 0.1, dur: 1.6 } }, extra),
  // top-down on a mechanism / table / block
  topDown: (ctx, point, { height = 3.2, fov = 46, drift = [0.3, 0] } = {}) => ({ rig: 'dolly', from: [point[0] - drift[0], height, point[2] - drift[1] + 0.02], to: [point[0] + drift[0], height - 0.4, point[2] + drift[1] + 0.02], look: point, fov, move: { at: 0.1, dur: 1.5 } }),
  // swing the view (no camera travel) from one subject to another: a whip-pan (burst blur is automatic from the motion of the focus point)
  whipPan: (ctx, at, from, to, extra = {}) => { const a = F(ctx, from), b = F(ctx, to), p = at ?? a.pos; return { rig: 'dolly', from: p, to: p, look: a.look, look1: b.look, fov: a.fov, move: { at: 0.1, dur: 0.3, ease: 'out' }, ...extra }; },
  overShoulder: (ctx, subject, target, extra = {}) => Object.assign({ rig: 'over', subject, target, back: 1.2, side: 0.45, up: 0.15, push: 0.5, fov: 46, move: { at: 0.1, dur: 1.2 } }, extra),
  pov: (ctx, subject, target, extra = {}) => Object.assign({ rig: 'pov', subject, target, forward: 0.25, fov: 52, move: { at: 0, dur: 1 } }, extra),
};
// chain: [{ id, t0, t1, preset: 'pushTo', args: [from, to, extra] | spec }] -> shot specs with continuity (a missing from = previous end)
export function chain(ctx, list) { let prevEnd = null; return list.map((s) => { let sp;
  if (s.spec) sp = Object.assign({}, s.spec); else { const [from, to, extra] = s.args; sp = preset[s.preset](ctx, from || prevEnd, to, extra); }
  const d = Object.assign({ id: s.id, t0: s.t0, t1: s.t1 }, sp); prevEnd = s.args && s.args[1] ? s.args[1] : prevEnd; return d; }); }
