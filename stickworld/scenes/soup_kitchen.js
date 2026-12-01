// FILM "soup", take A (kitchen, 0-6.6 s): one continuous camera visits Mom -> the pot (on "soup") -> the son (on "son").
// Narration timing: films/soup/voice.words.json (voice starts at OFFSET s).
import { buildPlace } from '../sets/place.js';
import { steam } from './lib.js';
import { topOf } from '../web/models.js';
import { HAIR } from '../web/char.js';
import { beat, act } from '../web/motion.js';
export const OFFSET = 0.6;
export async function build(ctx) {
  const { THREE, scene, card, seat, autoCamera, dof, ink, bloom, grade } = ctx;
  const words = (await (await fetch('/films/soup/voice.words.json')).json()).map(([w, s, e]) => ({ w, s: s + OFFSET, e: e + OFFSET }));
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning' });
  const pot = P.placed.pot_enamel_01, potTop = new THREE.Vector3(pot.position.x, topOf(pot) - 0.07, pot.position.z);
  steam(THREE, scene, potTop.clone().add(new THREE.Vector3(0, 0.05, 0)));
  const stoveB = new THREE.Box3().setFromObject(P.placed.electric_stove);
  const mom = card({ action: 'stand', yaw: Math.PI / 2 + 0.45, outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', seed: 'mom',
    emotion: 'focused', hands: { L: 'rest:hip' }, reachWorld: { R: { world: potTop.toArray(), item: 'spoon' } } }, pot.position.x - 0.62, stoveB.min.z - 0.14, { scale: 1.2 });
  const chair = P.placed.all.filter(e => e.id === 'dining_chair_02').map(e => e.o).sort((a, b) => b.position.x - a.position.x)[0];
  const kid = card({ action: 'sit', outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.short('#7a4a20'), emotion: 'happy', seed: 'kid', hands: { R: 'rest:lap', L: 'rest:lap' } }, 0, 0, { scale: 0.75 });
  seat(kid, chair);
  const bounds = { x0: -P.room.w / 2 + 0.3, x1: P.room.w / 2 - 0.3, z0: -0.4, z1: P.room.d - 0.8 };
  // camera keys from autoCamera poses (clean views), timed ON the words that name each subject
  const A = autoCamera([mom], { shot: 'medium', prefer: Math.PI * 0.95, height: 1.35, mustSee: [P.placed.electric_stove, pot], bounds });
  const K = autoCamera([kid], { shot: 'medium', prefer: -Math.PI * 0.6, height: 1.2, mustSee: [P.placed.small_wooden_table_01], bounds });
  const toPot = A.pos.clone().sub(potTop).setY(0).normalize(), potCam = potTop.clone().add(toPot.multiplyScalar(1.15)).setY(potTop.y + 0.55);
  const v = (x) => x.toArray();
  ctx.take = [
    { t: 0, pos: v(A.pos.clone().add(new THREE.Vector3(0, 0.1, 0)).lerp(potTop, -0.12)), look: v(A.look), fov: A.fov + 4 },            // frame 0 = hook image: Mom at the stove
    { t: 0.9, pos: v(A.pos), look: v(A.look), fov: A.fov },                                                                               // creep in
    { t: beat(words, 'soup'), pos: v(potCam), look: v(potTop), fov: 40, ease: 'ref' },                                                     // push-in lands on "soup"
    { t: beat(words, 'son'), pos: v(K.pos), look: v(K.look), fov: K.fov, ease: 'ref' },   // pull-back travel to the son on "son"
    { t: beat(words, 'it'), pos: v(K.pos.clone().lerp(K.look, 0.35)), look: v(K.look), fov: K.fov - 4, ease: 'ref' },                    // push-in on his laugh
  ];
  ctx.cast = { mom, kid, words, potTop }; ctx.mustSee([]);
  dof.range.value = 1.4; dof.maxR.value = 2.5; ink.width.value = 1.6; ink.strength.value = 0.8; bloom.strength = 0.3; bloom.threshold = 1.1; grade.sat.value = 1.08;
  ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const t = f / ctx.fps, { mom, kid, words, potTop } = ctx.cast, c = ctx.camAt(ctx.take, t);
  ctx.applyCam(ctx.camera, c);
  ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);   // focus follows the subject
  const a = t * 2 * Math.PI * 0.7;   // stirring: spoon tip circles inside the pot
  mom.userData.spec.reachWorld.R.world = [potTop.x + 0.045 * Math.cos(a), potTop.y, potTop.z + 0.035 * Math.sin(a)];
  ctx.life(mom, t, 1); ctx.life(kid, t, 2);
  kid.userData.spec.emotion = t >= beat(words, 'laughed') ? 'laugh' : 'happy';
  if (t >= beat(words, 'laughed')) kid.userData.bob = (kid.userData.bob || 0) + 0.025 * Math.abs(Math.sin((t - beat(words, 'laughed')) * 14)) * act(t, beat(words, 'laughed'));   // laugh shake
}
