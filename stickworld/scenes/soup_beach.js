// FILM "soup", take B (beach at sunset, 6.5-10 s): the boats come home late. Push-in toward the boats on "boats".
import { buildPlace } from '../sets/place.js';
import { HAIR } from '../web/char.js';
import { beat, act } from '../web/motion.js';
import { OFFSET } from './soup_kitchen.js';
export const LOOK = { frame: 290, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, card, autoCamera, dof, ink, bloom, grade } = ctx;
  const words = (await (await fetch('/films/soup/voice.words.json')).json()).map(([w, s, e]) => ({ w, s: s + OFFSET, e: e + OFFSET }));
  const P = await buildPlace(ctx, { archetype: 'beach', time: 'sunset', extra: [
    { id: 'ship_pinnace', at: [22, 120], rot: -0.5, y: -1, height: 26 }, { id: 'ship_pinnace', at: [-60, 210], rot: 1.1, y: -1, height: 26 } ] });
  const boat = P.placed.ship_pinnace.position;
  const kid = card({ action: 'stand', yaw: 0.2, outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.short('#7a4a20'), emotion: 'shocked', seed: 'kid' }, 0.7, 2.0, { scale: 0.75 });
  const mom = card({ action: 'point', yaw: Math.atan2(boat.x + 0.6, boat.z - 2.6), outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', emotion: 'happy', seed: 'mom' }, -0.6, 2.6, { scale: 1.2 });
  // they watch the sea, so the camera stands behind them on the land side (3/4 back view: allowed, the story is what they see)
  ctx.take = [
    { t: 6.4, pos: [0.35, 1.4, -1.9], look: [-0.2, 1.15, 3.2], fov: 50 },
    { t: beat(words, 'boats'), pos: [0.95, 1.5, -0.4], look: [-6, 3.5, 120], fov: 40, ease: 'ref' },   // push past them toward the boats on "boats"
  ];
  ctx.cast = { kid, mom, words }; ctx.mustSee([]);
  ink.width.value = 1.4; ink.strength.value = 0.6; bloom.strength = 0.6; bloom.threshold = 1.0; grade.sat.value = 1.1; dof.maxR.value = 2; dof.range.value = 6;
  ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const t = f / ctx.fps, { kid, mom, words } = ctx.cast, c = ctx.camAt(ctx.take, t);
  ctx.applyCam(ctx.camera, c); ctx.dof.focus.value = 6;
  ctx.life(kid, t, 2); ctx.life(mom, t, 1);
  kid.userData.bob += 0.05 * act(t, beat(words, 'boats'), 0.3) * Math.max(0, 1 - (t - beat(words, 'boats')) * 2);   // a little jump of surprise on "boats"
}
