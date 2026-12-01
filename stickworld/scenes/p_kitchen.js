// proof: a place in none of the references, built from a spec only (kitchen, morning)
import { buildPlace } from '../sets/place.js';
import { HAIR } from '../web/char.js';
export async function build(ctx) {
  const { THREE, camera, card, dof, ink, bloom, grade, caption } = ctx;
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning' });
  const stove = P.placed.electric_stove.position, chair = P.placed.all.filter(e => e.id === 'dining_chair_02').map(e => e.o.position).sort((a, b) => b.x - a.x)[0];   // the chair nearest the stove side
  // mother cooking: faces the stove (back to camera), hands at the hob
  const mom = card({ action: 'stand', yaw: 0, outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', seed: 'mom',
    hands: { L: 'work', R: 'work' }, pose: { hands: [[150, 400], [230, 410]] } }, stove.x, stove.z - 0.8);
  // kid on the chair at the table, cup in hand, turned toward the table
  const kid = card({ action: 'sit', yaw: -Math.PI / 2, outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.short('#7a4a20'), emotion: 'happy', seed: 'kid', hands: { R: 'hold:cup', L: 'rest:lap' } }, chair.x - 0.05, chair.z, { scale: 0.75 });
  ctx.autoCamera([mom, kid], { shot: 'wide', prefer: Math.PI * 0.85, bounds: { x0: -P.room.w / 2 + 0.3, x1: P.room.w / 2 - 0.3, z0: -0.4, z1: P.room.d - 0.3 } });   // look in from the open front of the room
  dof.focus.value = 2.6; dof.range.value = 1.2; dof.maxR.value = 3; ink.width.value = 1.6; ink.strength.value = 0.8; bloom.strength = 0.3; bloom.threshold = 1.1;
  grade.sat.value = 1.08; caption('Every morning,');
  return P;
}
