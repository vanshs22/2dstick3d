// proof: kitchen, morning. Mother COOKS (spoon tip in the pot on the stove, steam, eyes on the pot); kid SITS on a real chair.
import { buildPlace } from '../sets/place.js';
import { steam } from './lib.js';
import { topOf } from '../web/models.js';
import { HAIR } from '../web/char.js';
export async function build(ctx) {
  const { THREE, scene, card, seat, autoCamera, dof, ink, bloom, grade, caption } = ctx;
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning' });
  const pot = P.placed.pot_enamel_01, potTop = new THREE.Vector3(pot.position.x, topOf(pot) - 0.03, pot.position.z);
  steam(THREE, scene, potTop.clone().add(new THREE.Vector3(0, 0.05, 0)));
  // the cook stands at the stove front, turned three-quarter so the camera sees her face; her R hand stirs (spoon tip in the pot)
  const momAt = [pot.position.x - 0.42, pot.position.z - 0.55], momYaw = Math.atan2(pot.position.x - momAt[0], pot.position.z - momAt[1]);   // stand at the stove's front corner, facing the pot
  const mom = card({ action: 'stand', yaw: momYaw, outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', seed: 'mom',
    emotion: 'focused', hands: { L: 'rest:hip' }, reachWorld: { R: { world: potTop.toArray(), item: 'spoon' } } }, momAt[0], momAt[1]);
  // the kid sits ON the chair beside the table
  const chair = P.placed.all.filter(e => e.id === 'dining_chair_02').map(e => e.o).sort((a, b) => b.position.x - a.position.x)[0];
  const kid = card({ action: 'sit', outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.short('#7a4a20'), emotion: 'happy', seed: 'kid', hands: { R: 'hold:cup', L: 'rest:lap' } }, 0, 0, { scale: 0.75 });
  seat(kid, chair);
  autoCamera([mom, kid], { shot: 'wide', prefer: Math.PI * 0.75, height: 1.5, bounds: { x0: -P.room.w / 2 + 0.3, x1: P.room.w / 2 - 0.3, z0: -0.4, z1: P.room.d - 0.8 } });
  dof.focus.value = 2.8; dof.range.value = 1.4; dof.maxR.value = 2.5; ink.width.value = 1.6; ink.strength.value = 0.8; bloom.strength = 0.3; bloom.threshold = 1.1;
  grade.sat.value = 1.08; caption('Every morning,');
  return P;
}
