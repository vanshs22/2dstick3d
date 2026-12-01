// proof: kitchen, morning. Mother COOKS (spoon tip in the pot on the stove, steam, eyes on the pot); kid SITS on a real chair.
import { buildPlace } from '../sets/place.js';
import { steam } from './lib.js';
import { topOf } from '../web/models.js';
import { HAIR } from '../web/char.js';
export async function build(ctx) {
  const { THREE, scene, card, seat, autoCamera, dof, ink, bloom, grade, caption } = ctx;
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning' });
  const pot = P.placed.pot_enamel_01, potTop = new THREE.Vector3(pot.position.x, topOf(pot) - 0.07, pot.position.z);
  steam(THREE, scene, potTop.clone().add(new THREE.Vector3(0, 0.05, 0)));
  // the cook stands at the stove front, turned three-quarter so the camera sees her face; her R hand stirs (spoon tip in the pot)
  const stoveB = new THREE.Box3().setFromObject(P.placed.electric_stove);
  const momAt = [pot.position.x - 0.62, stoveB.min.z - 0.14], momYaw = Math.PI / 2 + 0.45;   /* cook stands at the hob's LEFT end, body turned to the pot (+x) and cheated toward the camera: face, spoon and pot all read */
  const mom = card({ action: 'stand', yaw: momYaw, outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', seed: 'mom',
    emotion: 'focused', hands: { L: 'rest:hip' }, reachWorld: { R: { world: potTop.toArray(), item: 'spoon' } } }, momAt[0], momAt[1], { scale: 1.2 });   /* cartoon proportions: the big head shortens the body, so an adult at a 0.9 m worktop is scaled up until the worktop meets her waist */
  // the kid sits ON the chair beside the table
  const chair = P.placed.all.filter(e => e.id === 'dining_chair_02').map(e => e.o).sort((a, b) => b.position.x - a.position.x)[0];
  const kid = card({ action: 'sit', outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.short('#7a4a20'), emotion: 'happy', seed: 'kid', hands: { R: 'hold:cup', L: 'rest:lap' } }, 0, 0, { scale: 0.75 });
  seat(kid, chair);
  ctx.shots = {   // shot list: one shot = one subject + its kit. A cook and a kid 2.5 m apart are TWO shots, not one wide.
    0: () => autoCamera([mom], { shot: 'medium', prefer: Math.PI * 0.95, height: 1.35, mustSee: [P.placed.electric_stove, pot], bounds }),   /* front-right 3/4: we look past the pot into her face */   // over-the-shoulder 3/4 of the cook at the hob   // side-on from the open (sink) side: the fridge blocks the other side
    1: () => autoCamera([kid], { shot: 'medium', prefer: -Math.PI * 0.6, height: 1.2, mustSee: [P.placed.small_wooden_table_01, P.placed.carved_wooden_plate], bounds }),
  };
  const bounds = { x0: -P.room.w / 2 + 0.3, x1: P.room.w / 2 - 0.3, z0: -0.4, z1: P.room.d - 0.8 };
  dof.focus.value = 2.8; dof.range.value = 1.4; dof.maxR.value = 2.5; ink.width.value = 1.6; ink.strength.value = 0.8; bloom.strength = 0.3; bloom.threshold = 1.1;
  grade.sat.value = 1.08; caption('Every morning,');
  return P;
}

export function frame(ctx, f) { ctx.shots[f](); ctx.caption(f ? 'and every morning,' : 'Every morning,'); }
