// STAGING + COMPOSITION: place people for the lens (never rows facing the camera) and solve a camera framing from what the shot needs to show.
import { Vector3 } from 'three';
const rad = (d) => d * Math.PI / 180;
// composeCam: camera pose such that `target` (a head or object centre) appears at NDC `screen` [sx, sy] (-1..1, +y up) with its head `headFrac` of the frame height.
//   bearing = azimuth of the camera around the target (deg from +z toward +x), pitch = camera above(+)/below(-) the target looking at it, headM = world height of the head/object.
export function composeCam({ target, headFrac = 0.3, screen = [0, 0], bearing = 0, pitch = 0, headM = 0.36, fov = 46, aspect = 9 / 16, dist }) {
  const T = target.isVector3 ? target : new Vector3(...target), tv = Math.tan(rad(fov) / 2), th = tv * aspect, D = dist ?? headM / (2 * tv * headFrac), b = rad(bearing), p = rad(pitch);
  const dir = new Vector3(Math.sin(b) * Math.cos(p), Math.sin(p), Math.cos(b) * Math.cos(p)), pos = T.clone().addScaledVector(dir, D);
  const fwd = dir.clone().negate(), up0 = new Vector3(0, 1, 0), right = fwd.clone().cross(up0).normalize(), up = right.clone().cross(fwd).normalize();
  const ax = Math.atan(screen[0] * th), ay = Math.atan(screen[1] * tv);   // subject sits right/above centre => the camera turns left/down by the same angle
  const f2 = fwd.clone().applyAxisAngle(up0, -ax).applyAxisAngle(right.clone().applyAxisAngle(up0, -ax), -ay);
  return { pos: pos.toArray(), look: pos.clone().addScaledVector(f2, D).toArray(), fov };
}
// framing of a card by name/object: headFrac etc. -> composeCam using the card's real head position and size
export function frameOn(ctx, who, o = {}) {
  const card = typeof who === 'string' ? ctx.cast[who] : who, head = card.userData.anchor ? card.localToWorld(card.userData.anchor('head').clone()) : new Vector3().setFromMatrixPosition(card.matrixWorld);
  const sc = card.userData.scale || 1; return composeCam(Object.assign({ target: head, headM: o.headM ?? 0.36 * sc }, o));
}
// frame a point/object that is not a character (an ice block, a hatch): size = its world height as headM
export function frameOnPoint(point, o = {}) { return composeCam(Object.assign({ target: point }, o)); }

// ---- layouts (positions + orientations). Everything faces a target with natural variation; depth and spacing are uneven so people overlap on screen.
const rng = (seed) => { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); };
// arc around a centre between two bearings (deg from +z toward +x); radius jitter, yaw toward centre +- jitter
export function arc(center, { n, radius = 2.2, a0 = -60, a1 = 60, jitter = 0.18, yawJitter = 0.35, seed = 7 }) { const r = rng(seed), out = [];
  for (let i = 0; i < n; i++) { const a = rad(a0 + (a1 - a0) * (n === 1 ? 0.5 : i / (n - 1)) + (r() - 0.5) * 10), rr = radius * (1 + (r() - 0.5) * 2 * jitter), x = center[0] + Math.sin(a) * rr, z = center[1] + Math.cos(a) * rr;
    out.push({ x, z, yaw: Math.atan2(center[0] - x, center[1] - z) + (r() - 0.5) * 2 * yawJitter }); } return out; }
// loose cluster: Poisson-ish points in a box [x0,x1,z0,z1] with a minimum spacing, facing a target with variation; later points are pushed deeper (depth layers)
export function cluster({ n, box, minDist = 0.7, face, yawJitter = 0.5, seed = 3 }) { const r = rng(seed), pts = []; let tries = 0;
  while (pts.length < n && tries++ < 400) { const x = box[0] + r() * (box[1] - box[0]), z = box[2] + r() * (box[3] - box[2]); if (pts.every(p => Math.hypot(p.x - x, p.z - z) >= minDist)) pts.push({ x, z }); }
  return pts.map(p => ({ x: p.x, z: p.z, yaw: Math.atan2(face[0] - p.x, face[1] - p.z) + (r() - 0.5) * 2 * yawJitter })); }
// placeAll(cards, layout): sets position + spec.yaw
export function placeAll(cards, layout) { cards.forEach((c, i) => { const l = layout[i % layout.length]; c.position.x = l.x; c.position.z = l.z; c.userData.spec.yaw = l.yaw; }); }
// composition check from the live camera: returns issues (head cropped, subject out of thirds band, too many heads on one horizontal line)
export function checkComposition(ctx, names, { headMin = 0.0 } = {}) { const THREE_V = Vector3, out = [], pts = [];
  for (const n of names) { const c = ctx.cast[n]; if (!c) continue; const h = c.localToWorld(c.userData.anchor('head').clone()).project(ctx.camera); pts.push({ n, x: h.x, y: h.y }); if (h.z < 1 && (Math.abs(h.x) > 0.93 || h.y > 0.93 || h.y < -0.6)) out.push(`${n}: head at the frame edge (${h.x.toFixed(2)}, ${h.y.toFixed(2)})`); }
  const vis = pts.filter(p => Math.abs(p.x) < 1 && Math.abs(p.y) < 1); if (vis.length >= 3) { const ys = vis.map(p => p.y), spread = Math.max(...ys) - Math.min(...ys); if (spread < 0.12) out.push(`${vis.length} heads on one horizontal line (spread ${spread.toFixed(2)}): stagger depth/height`); }
  return out; }
