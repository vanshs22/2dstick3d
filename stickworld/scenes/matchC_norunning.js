// MATCH C: gigabyte-blender example "No Running" (golden town: drone establish, kid walks, mom with crossed arms, low push; truck omitted).
import { buildPlace } from '../sets/place.js';
import { makeWorld } from '../web/world.js';
import { HAIR } from '../web/char.js';
import { townDressing } from './forma_town.js';
import { match } from './match_lib.js';
import { toonWorld } from '../web/toonworld.js';
const leo = { outfit: { garment: 'tee', color: '#f2c14e', pants: '#3a4a6b' }, hair: HAIR.kid('#2a1a10'), hairColor: '#2a1a10', seed: 'leo' };
const mom = { outfit: { garment: 'dress', color: '#8e44ad', pants: '#2b2d42', hem: 'knee' }, hair: HAIR.bun('#3a2316'), hairColor: '#3a2316', seed: 'mom' };
const zoe = { outfit: { garment: 'tee', color: '#27ae60', pants: '#1d1d24' }, hair: HAIR.kid('#1a1210'), hairColor: '#1a1210', seed: 'zoe' };
async function setup(ctx) {
  const P = await buildPlace(ctx, { archetype: 'townStreet', time: 'golden', weather: 'clear', forma: true, formaStyle: 'dayClean' }); ctx.P = P;
  const W = ctx.W = makeWorld(ctx, { water: () => false }); ctx.lightRig(ctx, 'goldenHarbour', { subject: [0, 1.3, 6] }); await townDressing(ctx, W);
  ctx.cast = Object.fromEntries([['leo', leo, 0.7], ['mom', mom, 0.95], ['zoe', zoe, 0.7]].map(([k, s, sc]) => [k, ctx.card(Object.assign({ action: 'stand', yaw: 0 }, s), 0, 6, { scale: sc, y: W.height(0, 6) })]));
}
export const S = match({ setup, look: { ink: 1.0 }, shots: [
  { cap: 'C1 Establishing drone: whole street from high. Theirs: "In this town nobody is allowed to run" (pos [-38,-72,24] Blender).', w: 'nobody runs', pos: [-5, 9, 21], look: [0, 0.5, 6], fov: 62 },
  { cap: 'C2 Leo walks to school, full shot front-right, tracking. Theirs: "Not to school."', w: 'Not to school', pos: [1.4, 1.3, 10.5], look: [-0.5, 1.1, 6], fov: 46, a: { leo: [-0.5, 6, 0.4, 'walk', 'neutral'] } },
  { cap: 'C3 Mom on the porch, arms crossed, low angle push. Theirs: "Not even when you are late."', w: 'when you\'re late', pos: [1.8, 0.7, 8.4], look: [0, 1.5, 6], fov: 46, a: { mom: [0, 6, 0.0, 'crossed', 'angry'] } },
  { cap: 'C4 Kids react: Leo shock, Zoe smiling. Theirs: "he did the one thing nobody does."', w: 'nobody does', pos: [1.6, 1.2, 9.5], look: [0, 1.0, 6], fov: 46, a: { leo: [-0.5, 6, 0.2, 'stand', 'shocked'], zoe: [0.8, 6.2, -0.1, 'stand', 'happy'] } },
] });
export const PANELS = S.PANELS, build = S.build, frame = S.frame;
