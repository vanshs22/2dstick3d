// proof: beach at sunset, built from a spec only
import { buildPlace } from '../sets/place.js';
import { HAIR } from '../web/char.js';
export async function build(ctx) {
  const { THREE, camera, card, dof, ink, bloom, grade, caption } = ctx;
  const P = await buildPlace(ctx, { archetype: 'beach', time: 'sunset' });
  const shell = P.placed.lambis_shell.position, boat = P.placed.ship_pinnace.position;
  const kid = card({ action: 'pickup', yaw: Math.PI / 2, outfit: { garment: 'tee', color: '#e8b030' }, hair: HAIR.cap('#2a6ab0', '#f2efe8'), hairColor: '#4a3020', emotion: 'happy', seed: 'kid' }, shell.x - 0.32, shell.z, { scale: 0.75 });
  const dad = card({ action: 'stand', hands: { L: 'rest:hip' }, yaw: Math.atan2(shell.x - (-1.0), shell.z - 2.2) - 0.5,   /* dad watches the kid (cheated toward camera) */ outfit: { garment: 'shirt', color: '#f2f2ea', pattern: 'stripes', patCol: 'rgba(40,90,170,.5)' }, hair: HAIR.side('#3a2a2a'), mustache: true, emotion: 'happy', seed: 'dad' }, -1.0, 2.2);
  ctx.autoCamera([kid, dad], { shot: 'wide', prefer: Math.PI, look: 0.6, mustSee: [P.placed.lambis_shell] });   /* camera on the land side looking out to sea */
  dof.focus.value = 5.5; dof.range.value = 1.5; dof.maxR.value = 3; ink.width.value = 1.4; ink.strength.value = 0.6; bloom.strength = 0.6; bloom.threshold = 1.0;
  grade.sat.value = 1.1; caption('Look!');
  return P;
}
