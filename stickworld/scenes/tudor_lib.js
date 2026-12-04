// Shared by the four takes of the Tudor ice film: words, cast, the two characters' looks. Every character keeps ONE look in every take.
import { HAIR } from '../web/char.js';
export const T0 = 0.0;   // voice starts at film time 0
export async function words() { return (await (await fetch('/films/tudor/voice.words.json')).json()).map(([w, s, e]) => ({ w, s: s + T0, e: e + T0 })); }
export const LOOK = {
  tudor: { outfit: { garment: 'coat', color: '#2a3a58', pants: '#2a2a32', hem: 'knee' }, hair: HAIR.tophat('#25252b'), hairColor: '#25252b', mustache: true, seed: 'tudor' },
  m1: { outfit: { garment: 'suit', color: '#4a4a52', tie: '#a02020' }, hair: HAIR.fedora('#3a3030'), hairColor: '#3a3030', seed: 'm1', mustache: true },
  m2: { outfit: { garment: 'suit', color: '#5a3a3a', tie: '#e0c060' }, hair: HAIR.tophat('#3a2a2a'), hairColor: '#3a2a2a', seed: 'm2' },
  m3: { outfit: { garment: 'suit', color: '#3a4a3a', tie: '#2a2a2a' }, hair: HAIR.side('#8a8a90'), hairColor: '#8a8a90', seed: 'm3', mustache: true },
  w1: { outfit: { garment: 'sweater', color: '#6a5a3a' }, hair: HAIR.cap('#3a5a7a', '#d8d0c0', '#4a3020'), hairColor: '#4a3020', seed: 'w1' },
  w2: { outfit: { garment: 'sweater', color: '#4a5a6a' }, hair: HAIR.beanie('#7a3a3a', '#d8c080'), hairColor: '#3a2a20', seed: 'w2' },
  w3: { outfit: { garment: 'sweater', color: '#7a3a2a' }, hair: HAIR.cap('#2a2a2a', '#d8d0c0', '#3a2a20'), hairColor: '#3a2a20', seed: 'w3' },
  c1: { outfit: { garment: 'shirt', color: '#f4efe0' }, hair: HAIR.turban('#f0e8d8'), hairColor: '#2a1a14', seed: 'c1' },
  c2: { outfit: { garment: 'tunic', color: '#e8902a' }, hair: HAIR.turban('#c8402a'), hairColor: '#2a1a14', seed: 'c2' },
  c3: { outfit: { garment: 'shirt', color: '#3a9a90' }, hair: HAIR.short('#1a1210'), hairColor: '#1a1210', seed: 'c3' },
  c4: { outfit: { garment: 'dress', color: '#c83a6a', hem: 'knee' }, hair: HAIR.long('#1a1210'), hairColor: '#1a1210', seed: 'c4' },
  c5: { outfit: { garment: 'shirt', color: '#d8c060' }, hair: HAIR.turban('#3a6ab0'), hairColor: '#2a1a14', seed: 'c5' },
};
export const FACE = (yawToward) => yawToward;   // helper kept trivial: yaw is in the card spec

// Camera segments: a film take can contain several continuous camera runs separated by cuts (frame ranges rendered separately).
// seg = { from, to, start: {pos, look, fov}, moves: [{ at, dur, to, burst, why }] }; lint runs at build time and prints CAMERA ISSUE.
export function planCamera(ctx, segs) {
  for (const s of segs) for (const msg of ctx.lintMoves(s.start, s.moves, s.to - s.from, s.from)) console.error(`CAMERA ISSUE [${s.from}-${s.to} s] ${msg}`);
  ctx.segs = segs;
}
export function runCamera(ctx, t) {
  const s = ctx.segs.find(x => t >= x.from - 0.05 && t <= x.to + 0.05) || ctx.segs[ctx.segs.length - 1], c = ctx.camMoves(s.start, s.moves, t);
  ctx.applyCam(ctx.camera, c); const d = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]); ctx.dof.focus.value = d; return c;
}
export const laugh = (card, t, t0, t1) => { const on = t >= t0 && t < t1; card.userData.spec.emotion = on ? 'laugh' : card.userData.spec.emotion; if (on) card.userData.bob = (card.userData.bob || 0) + 0.012 * Math.abs(Math.sin((t - t0) * 12 + card.position.x)); };
