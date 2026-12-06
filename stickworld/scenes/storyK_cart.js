// STORYBOARD K: "The Lemon Cart". 2D inked stick cards in an inked, saturated golden-hour Forma street. Shots are planned by web/camdir.js
// (push/pull/arc, 3.4-5 s takes, 9:16 fit). Panel k = middle of take k: render frame k*120+60 (30 fps, 4 s takes).
import { buildPlace } from '../sets/place.js';
import { makeWorld } from '../web/world.js';
import { HAIR } from '../web/char.js';
import { townDressing } from './forma_town.js';
import { plan } from '../web/camdir.js';
import { makeRig } from '../web/cinema.js';
const CASTS = {
  milo: { outfit: { garment: 'sweater', color: '#e8501f', pattern: 'stripe', patCol: '#f6dca0', collar: '#e8501f', pants: '#26366a' }, hair: HAIR.beanie('#1f6ad0', '#f6e6b0'), hairColor: '#3a2a20', seed: 'milo' },
  zara: { outfit: { garment: 'coat', hem: 'knee', color: '#ffc21a', pants: '#3a3a6a', buttons: 4, pocket: '#e0a010' }, hair: HAIR.bun('#3a2218'), hairColor: '#3a2218', seed: 'zara' },
  baker: { outfit: { garment: 'apron-dress', color: '#f4efe6', apron: '#fbf7ee', pants: '#3a3a42', hem: 'knee' }, hair: HAIR.chef(), hairColor: '#4a3020', mustache: true, seed: 'baker' },
};
const SC = { milo: 0.8, zara: 0.9, baker: 1.12 };
// beat: kind (camera role), cap (1-3 word caption), a: { who: [x, z, yaw, action, emotion] }
export const PANELS = [
  { kind: 'hook', cap: '1  HOOK / push-in, low. Milo quit his job to sell lemonade. Contradiction in the first 4 s.', w: 'HE QUIT', a: { milo: [-1, 6, 0.3, 'walk', 'happy'] } },
  { kind: 'talk', cap: '2  TALK / push-in, eye level, two-shot fits 9:16. Zara: "Who buys lemonade in winter?"', w: 'SHE LAUGHED', a: { milo: [-1.2, 6, 0.9, 'talk', 'happy'], zara: [0.1, 6.3, 3.9, 'point', 'shocked'] } },
  { kind: 'react', cap: '3  REACT / arc. The baker laughs. Looks stupid, laughed at.', w: 'ZERO SOLD', a: { baker: [0.5, 6, 3.4, 'wave', 'laugh'], milo: [-1.4, 6, 0.1, 'shrug', 'worried'] } },
  { kind: 'reveal', cap: '4  REVEAL / pull-back. Empty street, empty cart, day one. Small exact number: 0.', w: 'DAY ONE', a: { milo: [-0.6, 6.5, 0.2, 'stand', 'worried'] } },
  { kind: 'talk', cap: '5  TALK / push-in. It gets worse: rain, one cup, one dollar.', w: 'WORSE', a: { milo: [-1.2, 6, 0.9, 'shrug', 'worried'], zara: [0.1, 6.3, 3.9, 'talk', 'neutral'] } },
  { kind: 'react', cap: '6  REACT / push-in. The turn: a queue forms. Zara stares.', w: 'THEN', a: { zara: [0, 6, 3.4, 'point', 'shocked'], baker: [1.4, 6.8, 3.4, 'stand', 'shocked'] } },
  { kind: 'reveal', cap: '7  REVEAL / pull-back. He was right: sold out by noon, 3 queues.', w: 'SOLD OUT', a: { milo: [-1.4, 6, 0.4, 'wave', 'excited'], zara: [0.4, 6.4, 3.6, 'wave', 'excited'], baker: [1.9, 6.6, 3.5, 'wave', 'happy'] } },
  { kind: 'payoff', cap: '8  PAYOFF / low pull-back. Karma. Frame 0 of the last take is the poster.', w: 'KARMA', a: { milo: [-0.4, 6, 0.3, 'stand', 'happy'] } },
];
const N = PANELS.length, TAKE = 4;
let shots = [];
export async function build(ctx) {
  const P = await buildPlace(ctx, { archetype: 'townStreet', time: 'golden', weather: 'clear', forma: true, formaStyle: 'dayClean' }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: () => false });
  ctx.lightRig(ctx, 'tropicalNoon', { subject: [0, 1.3, 6] });
  window.__PASSES.inkPass.uniforms.strength.value = +(new URLSearchParams(location.search).get('ink') ?? 1.0);
  ctx.grade.sat && (ctx.grade.sat.value = 1.35);
  await townDressing(ctx, W);
  ctx.cast = {};
  for (const k of Object.keys(CASTS)) ctx.cast[k] = ctx.card(Object.assign({ action: 'stand', yaw: 0, emotion: 'neutral', selfLight: 0.2 }, CASTS[k]), 0, 6, { scale: SC[k], y: W.height(0, 6) });
  ctx.dof.range.value = 1.2; ctx.dof.maxR.value = 2.2; ctx.caption('');
  const head = (p) => [p[0], 1.45 * SC[p.k], p[1]];
  const beats = PANELS.map((p, i) => ({ t0: i * TAKE, t1: (i + 1) * TAKE, kind: p.kind, newPlace: false, subjects: Object.entries(p.a).map(([k, a]) => [a[0], 1.45 * SC[k], a[1]]), side: i % 2 ? 0.6 : -0.6 }));
  shots = plan(beats, { fov: 58 }).map(s => ({ s, rig: makeRig(ctx, s) }));
  return P;
}
export function frame(ctx, f) {
  const t = f / 30, k = Math.min(N - 1, Math.floor(t / TAKE)), P = PANELS[k];
  for (const [n, card] of Object.entries(ctx.cast)) { const sp = card.userData.spec, a = P.a[n];
    if (!a) { card.position.set(0, -50, 0); continue; }
    card.position.x = a[0]; card.position.z = a[1]; card.position.y = ctx.W.height(a[0], a[1]); sp.yaw = a[2]; sp.action = a[3]; sp.emotion = a[4]; sp.t = a[3] === 'walk' ? (t * 0.9) % 1 : 0; sp.blend = undefined; sp.hold = null;
    ctx.life(card, t, k + n.length); }
  ctx.W.snap();
  const sh = shots.find(x => t >= x.s.t0 && t < x.s.t1) || shots[shots.length - 1], c = sh.rig(t);
  ctx.applyCam(ctx.camera, c); ctx.dof.focus.value = Math.hypot(...c.pos.map((v, i) => v - c.look[i]));
  ctx.caption(P.w);
}
