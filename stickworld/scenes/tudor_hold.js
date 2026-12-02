// TAKE B (8.0-12.3 s): inside the ship's hold. Tudor and a worker pack ice in sawdust. Insert push on the sawdust ("sawdust"), pull to the whole stowed hold ("one hundred and eighty tons").
import { buildPlace } from '../sets/place.js';
import { words, LOOK as CAST, planCamera, runCamera } from './tudor_lib.js';
export const LOOK = { frame: 260, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, card, dof, ink, bloom, grade } = ctx;
  ctx.words = await words();
  const P = await buildPlace(ctx, { archetype: 'shiphold', time: 'day' }); ctx.P = P;
  const lamp = new THREE.PointLight('#ffc070', 14, 9, 1.6); lamp.position.set(0, 2.1, 2.4); ctx.scene.add(lamp);   // the hanging lantern's light
  ctx.cast = {
    tudor: card(Object.assign({ action: 'dig', yaw: -Math.PI / 2 - 0.65, emotion: 'focused', hands: { R: 'hold:shovel' } }, CAST.tudor), 0.1, 2.5, { scale: 1.0 }),
    w1: card(Object.assign({ action: 'stand', yaw: Math.PI - 0.35, emotion: 'neutral', hands: { L: 'rest:hip' } }, CAST.w1), -0.2, 3.7, {}),
  };
  const v = (x, y, z) => [x, y, z];
  planCamera(ctx, [{ from: 8.0, to: 12.4, start: { pos: v(0.9, 1.5, 0.0), look: v(-0.5, 1.1, 3.0), fov: 58 }, moves: [
    { at: 9.5, dur: 1.4, why: 'sawdust: insert push on the shovel feeding the pile', to: { pos: v(0.5, 1.35, 0.7), look: v(-0.4, 0.85, 2.9), fov: 46 } },
    { at: 11.4, dur: 1.4, why: 'hundred and eighty tons: pull to the whole stowed hold', to: { pos: v(0.6, 1.6, -0.1), look: v(0.3, 1.2, 3.4), fov: 62 } } ] }]);
  ctx.mustSee([]); dof.range.value = 1.2; dof.maxR.value = 3; ink.width.value = 1.5; ink.strength.value = 0.85; bloom.strength = 0.3; bloom.threshold = 1.1; ctx.caption('');
  return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; runCamera(ctx, t); ctx.life(ctx.cast.tudor, t, 1); ctx.life(ctx.cast.w1, t, 2); }
