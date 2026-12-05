// STORY I (30 s, 900 frames @30): "The Lost Lunch". One continuous timeline: actor positions are functions of t; ten shots (cuts) each with a moving camera.
// Real-world town (storyG build). Camera = focus(t) + offset(t) lerped over the shot, small hand-held drift + roll like the refs.
import { build as buildG } from './storyG_street.js';
export const LOOK = { fixed: { exposure: 0.85, sat: 1.3, con: 1.3 } };
export const PANELS = [];
export const build = buildG;
const FPS = 30, Z = 6.3, lerp = (a, b, u) => a + (b - a) * u, ease = u => u * u * (3 - 2 * u), L3 = (a, b, u) => a.map((v, i) => lerp(v, b[i], u));
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// ---- actors as functions of time ----
const KIDV = 1.22, kidX = t => -9 + KIDV * Math.min(t, 9);                   // kids walk until t=9 then stop at x=1.98
const bakerX = t => t < 14 ? -6.0 : -6.0 + 1.18 * Math.min(t - 14, 5.6);       // door until 14 s, then runs to x=2.1
const A = (t) => {
  const kids = t < 9, bk = t >= 14 && t < 19.6;
  return {
    milo: { x: kidX(t), z: Z, yaw: kids ? 1.15 : (t < 19.6 ? 0.5 : -0.9), act: kids ? 'walk' : 'shrug', emo: t < 9 ? 'happy' : t < 19.6 ? 'worried' : t < 25 ? 'excited' : 'delighted', sc: 0.8, hold: t > 24 ? { 1: 'box' } : null },
    zara: { x: kidX(t) + 1.25, z: Z + 0.35, yaw: kids ? 1.15 : (t < 19.6 ? -0.3 : -0.9), act: kids ? 'walk' : (t < 19.6 ? 'crossed' : 'stand'), emo: t < 9 ? 'talk' : t < 19.6 ? 'angry' : t < 25 ? 'shocked' : 'smug', sc: 0.9 },
    baker: { x: bakerX(t) + (t >= 19.6 && t < 24 ? 0 : 0), z: t < 14 ? 3.9 : Math.min(6.0, 3.9 + (t - 14) * 1.3), yaw: t < 14 ? 0.5 : (t < 19.6 ? 1.15 : 0.5), act: bk ? 'walk' : t < 14 ? 'wave' : (t < 24 ? 'hold' : 'wave'), emo: t < 14 ? 'happy' : t < 19.6 ? 'strain' : 'happy', sc: 1.12, hold: (t >= 11 && t < 24.5) ? { 1: 'box' } : null, walkD: bk ? (t - 14) * 1.18 : 0 },
  };
};
const focus = { kids: t => { const s = A(t); return [(s.milo.x + s.zara.x) / 2, 1.2, 6.45]; }, milo: t => { const s = A(t); return [s.milo.x, 1.15, Z]; }, zara: t => { const s = A(t); return [s.zara.x, 1.15, Z + 0.35]; }, baker: t => { const s = A(t); return [s.baker.x, 1.25, s.baker.z]; },
  three: t => { const s = A(t); return [(s.milo.x + s.zara.x + s.baker.x) / 3, 1.2, 6.3]; } };
// shot = { t0, t1, f: focus, a: {off, look, fov}, b: {off, look, fov}, cap }
const S = [
  { t0: 0, t1: 4, f: 'kids', a: { off: [5.0, 5.2, 6.8], look: [-1.2, -0.5, 0], fov: 54 }, b: { off: [2.6, 0.4, 4.8], look: [-0.6, 0, 0], fov: 46 }, cap: 'A normal morning.' },
  { t0: 4, t1: 7, f: 'kids', a: { off: [-1.2, 0.1, 5.2], look: [0, 0, 0], fov: 50 }, b: { off: [-0.8, 0.15, 4.6], look: [0, 0, 0], fov: 46 }, cap: 'Milo and Zara, off to the bus.' },
  { t0: 7, t1: 9, f: 'milo', a: { off: [1.2, 0.25, 2.8], look: [-0.1, 0.1, 0], fov: 36 }, b: { off: [0.7, 0.2, 2.2], look: [0, 0.1, 0], fov: 30 }, cap: 'Then Milo checks his pockets.' },
  { t0: 9, t1: 11.2, f: 'zara', a: { off: [-0.9, 0.2, 2.8], look: [0, 0.15, 0], fov: 36 }, b: { off: [-0.5, 0.15, 2.3], look: [0, 0.15, 0], fov: 30 }, cap: 'No lunch box.' },
  { t0: 11.2, t1: 14, f: 'baker', a: { off: [4.6, 0.2, 7.0], look: [-0.5, 0, 0], fov: 44 }, b: { off: [2.8, 0.3, 5.6], look: [-0.3, 0, 0], fov: 38 }, cap: 'Mr. Baker spots it on the counter.' },
  { t0: 14, t1: 19, f: 'baker', a: { off: [-2.6, -0.5, 4.4], look: [0.3, 0.4, 0], fov: 50 }, b: { off: [-1.0, -0.5, 4.2], look: [0.3, 0.4, 0], fov: 48 }, cap: 'He runs.' },
  { t0: 19, t1: 22, f: 'kids', a: { off: [-1.2, 0.2, 4.6], look: [0, 0, 0], fov: 42 }, b: { off: [-0.6, 0.15, 3.4], look: [0, 0, 0], fov: 34 }, cap: 'Too late?' },
  { t0: 22, t1: 25, f: 'three', a: { off: [0.4, 0.2, 5.0], look: [0, 0, 0], fov: 46 }, b: { off: [0.2, 0.3, 4.2], look: [0, 0, 0], fov: 40 }, cap: 'Just in time!' },
  { t0: 25, t1: 28, f: 'milo', a: { off: [0.9, 0.25, 2.6], look: [0, 0.1, 0], fov: 34 }, b: { off: [0.6, 0.2, 2.1], look: [0, 0.1, 0], fov: 28 }, cap: 'Lunch saved.' },
  { t0: 28, t1: 30.1, f: 'kids', a: { off: [0.5, 0.4, 5.2], look: [0, 0, 0], fov: 46 }, b: { off: [3.5, 5.8, 9.5], look: [-0.5, -0.8, 0], fov: 52 }, cap: 'See you after school!' },
];
export function frame(ctx, f) {
  const t = f / FPS, st = A(t);
  for (const [n, card] of Object.entries(ctx.cast)) { const sp = card.userData.spec, a = st[n];
    card.position.x = a.x; card.position.z = a.z; sp.yaw = a.yaw; sp.action = a.act; sp.emotion = a.emo; sp.hold = a.hold || null; sp.blend = undefined;
    sp.t = a.act === 'walk' ? (n === 'baker' ? a.walkD : t < 9 ? KIDV * t : 0) / (0.588 * a.sc) : 0;
    ctx.life(card, 0.5 + t, n.length); }
  ctx.W.snap();
  const sh = S.find(s => t >= s.t0 && t < s.t1) || S[S.length - 1], u = ease(clamp((t - sh.t0) / (sh.t1 - sh.t0), 0, 1)), fc = focus[sh.f](t);
  const off = L3(sh.a.off, sh.b.off, u), lk = L3(sh.a.look, sh.b.look, u), fov = lerp(sh.a.fov, sh.b.fov, u);
  const sw = (k) => Math.sin(t * k) * 0.006, pos = [fc[0] + off[0] + sw(2.1), fc[1] + off[1] + sw(1.7), fc[2] + off[2] + sw(1.3)], look = [fc[0] + lk[0], fc[1] + lk[1], fc[2] + lk[2]];
  ctx.applyCam(ctx.camera, { pos, look, fov, roll: Math.sin(t * 0.9) * 0.012 }); ctx.dof.focus.value = Math.hypot(pos[0] - look[0], pos[1] - look[1], pos[2] - look[2]);
  ctx.caption(sh.cap);
}
