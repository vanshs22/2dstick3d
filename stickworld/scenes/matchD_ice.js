// MATCH D: history-bean-shorts example "Ice King" shot list (harbor crane-down w/ ship + ice, crowd laughing, hero low angle of Tudor with top hat).
import { buildPlace } from '../sets/place.js';
import { makeWorld } from '../web/world.js';
import { HAIR } from '../web/char.js';
import { harbourDressing } from './forma_sets.js';
import { match } from './match_lib.js';
const tudor = { outfit: { garment: 'coat', hem: 'knee', color: '#2a2a3a', pants: '#2a2a3a' }, hair: HAIR.tophat('#1c1c22'), hairColor: '#3a2a20', seed: 'tudor', mustache: false };
const crowd = (c, h) => ({ outfit: { garment: 'shirt', color: c, pants: '#3a3a44' }, hair: HAIR.short(h), hairColor: h, seed: c });
async function setup(ctx) {
  const P = await buildPlace(ctx, { archetype: 'bostonWharf', time: 'morning', weather: 'clear', forma: true }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: (x, z) => z >= 6 && !(Math.abs(x) <= 3 && z <= 15.2) }); ctx.lightRig(ctx, 'goldenHarbour', { subject: [0, 1.3, 10] });
  await harbourDressing(ctx, W, { ship: true });
  const mkc = (s, sc) => ctx.card(Object.assign({ action: 'stand', yaw: 0 }, s), 0, 9, { scale: sc, y: W.height(0, 9) });
  ctx.cast = { tudor: mkc(tudor, 1.0), c1: mkc(crowd('#c0504a', '#3a2418'), 0.9), c2: mkc(crowd('#4a8ac0', '#222'), 0.85), c3: mkc(crowd('#d0a040', '#7a5030'), 0.95) };
}
export const S = match({ setup, toon: { sat: 1.2 }, look: { ink: 1.0 }, shots: [
  { cap: 'D1 Crane down onto the ship stacked with ice; Tudor on deck points south. Theirs shot 01.', w: 'In 1806', pos: [0.4, 2.3, 1.2], look: [-0.8, 2.0, 12], fov: 52, a: { tudor: [-0.2, 9.5, 3.5, 'point', 'happy'] } },
  { cap: 'D2 Dock crowd laughs and points at him. Theirs shot 02: orbit around the crowd.', w: 'thought he lost his mind', pos: [0.2, 1.3, 5.6], look: [0, 1.2, 9.2], fov: 46, a: { c1: [-0.9, 9, 3.3, 'point', 'laugh'], c2: [0.3, 9.4, 3.14, 'point', 'laugh'], c3: [1.3, 9, 2.9, 'wave', 'laugh'] } },
  { cap: 'D3 Hero shot: low angle, Tudor taps his top hat, confident. Theirs shot 04.', w: 'The plan was simple', pos: [0.2, 1.3, 5.6], look: [0, 1.75, 9.2], fov: 40, a: { tudor: [0, 9, 3.14, 'stand', 'smug'] } },
] });
export const PANELS = S.PANELS, build = S.build, frame = S.frame;
