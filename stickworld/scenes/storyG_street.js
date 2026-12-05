// STORYBOARD G: "The Lost Lunch". Every background object (street, buildings, trees, cars, bus stop, lamps, clouds) is Forma geometry; characters are the stickworld cards, lit by the same sun.
// One panel = 10 frames: render panel k as frame k*10. Captions live in PANELS for the contact-sheet tool.
import { buildPlace } from '../sets/place.js';
import { makeWorld } from '../web/world.js';
import { HAIR } from '../web/char.js';
import { townDressing } from './forma_town.js';
import { realSky } from '../web/realEnv.js';
export const LOOK = { fixed: { exposure: 0.62, sat: 1.0 } };   // fixed grade: the auto-look pushed saturation to 1.9x on the photo textures
const CASTS = {
  milo: { outfit: { garment: 'sweater', color: '#d8452f', pattern: 'stripe', patCol: '#f0d8b0', collar: '#d8452f', pants: '#2a3a5a' }, hair: HAIR.beanie('#2a6ab0', '#f0e0b0'), hairColor: '#3a2a20', seed: 'milo' },
  zara: { outfit: { garment: 'coat', hem: 'knee', color: '#f0b82a', pants: '#3a3a52', buttons: 4, pocket: '#d89a1a' }, hair: HAIR.bun('#3a2218'), hairColor: '#3a2218', seed: 'zara' },
  baker: { outfit: { garment: 'apron-dress', color: '#f4efe6', apron: '#fbf7ee', pants: '#3a3a42', hem: 'knee' }, hair: HAIR.chef(), hairColor: '#4a3020', mustache: true, seed: 'baker' },
};
const C = { milo: 'milo', zara: 'zara', baker: 'baker' };
export const PANELS = [
  { cap: '1  WIDE. Sunny morning on Maple Street. Milo and Zara stroll toward the bus stop.', cam: { pos: [0, 2.0, 4.6], look: [-12, 1.8, 7], fov: 55 }, a: { milo: [-7.5, 6.2, 1.17, 'walk', 'happy'], zara: [-6.3, 6.6, 1.17, 'walk', 'talk'] } },
  { cap: '2  MEDIUM. Past the bakery, chatting. The awning, the trees: a real street behind them.', cam: { pos: [-4, 1.4, 10.5], look: [-6.5, 1.3, 5.5], fov: 44 }, a: { milo: [-7.4, 5.9, 1.2, 'walk', 'happy'], zara: [-6.3, 6.35, 1.2, 'walk', 'laugh'] } },
  { cap: '3  CLOSE. Mr. Baker waves from his doorway with a warm loaf.', cam: { pos: [-3.6, 1.35, 8.2], look: [-5.9, 1.3, 3.9], fov: 38 }, a: { baker: [-6.0, 3.8, 0.35, 'wave', 'happy'] } },
  { cap: '4  TWO SHOT. Zara spots the yellow bus pulling in and points.', cam: { pos: [1.2, 1.3, 9.0], look: [-3.4, 1.3, 6.1], fov: 40 }, a: { milo: [-4.2, 6.5, 0.7, 'talk', 'neutral'], zara: [-3.0, 6.0, 1.1, 'point', 'shocked'] } },
  { cap: '5  LOW WIDE. They sprint for the stop. The bus waits at the kerb.', cam: { pos: [4.5, 0.8, 7.0], look: [-4, 1.3, 6.3], fov: 50 }, a: { milo: [-2.0, 6.0, 1.2, 'walk', 'excited'], zara: [-0.7, 6.5, 1.2, 'walk', 'excited'] } },
  { cap: '6  CLOSE. At the kerb Milo pats his pockets: no lunch box. Zara is not impressed.', cam: { pos: [3.4, 1.3, 11.2], look: [4.7, 1.3, 6.2], fov: 32 }, a: { milo: [4.9, 6.1, 0.25, 'shrug', 'worried'], zara: [3.9, 6.5, -0.3, 'crossed', 'angry'] } },
  { cap: '7  MEDIUM. Mr. Baker hurries up behind them holding the forgotten lunch box.', cam: { pos: [7.5, 1.35, 10.5], look: [3.8, 1.3, 6.0], fov: 44 }, a: { milo: [4.8, 6.0, -1.3, 'shrug', 'worried'], zara: [5.8, 6.5, -1.4, 'stand', 'neutral'], baker: [2.0, 5.8, 1.5, 'hold', 'happy'] } },
  { cap: '8  WIDE. Lunch box saved. Kids wave from the bus stop, the baker waves back.', cam: { pos: [-1.5, 1.6, 4.8], look: [11, 1.6, 7], fov: 46 }, a: { milo: [10.6, 6.8, -2.3, 'wave', 'happy'], zara: [11.7, 6.9, -2.3, 'wave', 'laugh'], baker: [4.8, 6.0, 0.9, 'wave', 'happy'] } },
];
export async function build(ctx) {
  const { THREE, lightRig } = ctx;
  const P = await buildPlace(ctx, { archetype: 'townStreet', time: 'day', weather: 'clear', forma: true, formaStyle: 'dayClean' }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: () => false });
  lightRig(ctx, 'tropicalNoon', { subject: [0, 1.3, 6] });
  ctx.useReal = new URLSearchParams(location.search).get('real') !== '0';
  if (ctx.useReal) { await realSky(ctx, new URLSearchParams(location.search).get('sky') || 'kloofendal_38d_partly_cloudy_puresky'); window.__PASSES.inkPass.uniforms.strength.value = 0; }   // photo sky + IBL + HDRI sun; no cartoon outline on the world (cards keep their own ink)
  await townDressing(ctx, W);
  const mk = (k, x, z) => ctx.card(Object.assign({ action: 'stand', yaw: 0, emotion: 'neutral', selfLight: 0.12 }, CASTS[k]), x, z, { scale: k === 'baker' ? 1.12 : k === 'zara' ? 0.9 : 0.8, y: W.height(x, z) });
  ctx.cast = { milo: mk('milo', 0, 6), zara: mk('zara', 1, 6), baker: mk('baker', 2, 6) };
  ctx.dof.range.value = 1.2; ctx.dof.maxR.value = 2.2; ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const k = Math.min(PANELS.length - 1, Math.floor(f / 10)), P = PANELS[k], c = P.cam;
  for (const [n, card] of Object.entries(ctx.cast)) { const sp = card.userData.spec, a = P.a[n];
    if (!a) { card.position.set(n === 'baker' ? -6 : 0, -50, 0); continue; }   // not in this panel: parked far below
    card.position.x = a[0]; card.position.z = a[1]; sp.yaw = a[2]; sp.action = a[3]; sp.emotion = a[4]; sp.t = a[3] === 'walk' ? 0.35 : 0; sp.blend = undefined;
    if (a[3] === 'hold') sp.hold = { 1: 'box' }; else sp.hold = null;
    ctx.life(card, 0.5 + k, k + n.length); }
  ctx.W.snap();
  ctx.applyCam(ctx.camera, { pos: c.pos, look: c.look, fov: c.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
}
