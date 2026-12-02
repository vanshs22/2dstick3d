// FILM "soup", take A (kitchen, 0-6.6 s). STORYBOARD (camera = one dolly on the room's front side, never crossing the room):
//  A1 0-1.2 s   MS: Mom stirring the open pot at the hob, son soft in the foreground       "Every single morning,"
//  A2 ->3.3 s   push-in (dolly + lens) to the pot insert, steam, spoon circling            lands on "soup"
//  A3 ->4.0 s   pull back + tilt down to the son's MCU at the breakfast table              lands on "son"
//  A4 ->6.6 s   clean reaction MCU: he laughs, camera creeps in                           "Nobody ever ate it."
// Staging for that: table mid-room, son on its far side FACING the camera, Mom at the stove behind and to the right.
import { buildPlace } from '../sets/place.js';
import { steam } from './lib.js';
import { topOf } from '../web/models.js';
import { HAIR } from '../web/char.js';
import { beat, act, perform } from '../web/motion.js';
export const OFFSET = 0.6;
export const LOOK = { frame: 20, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene, card, seat, dof, ink, bloom, grade } = ctx;
  const words = (await (await fetch('/films/soup/voice.words.json')).json()).map(([w, s, e]) => ({ w, s: s + OFFSET, e: e + OFFSET }));
  const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning',
    remove: ['small_wooden_table_01', 'dining_chair_02', 'carved_wooden_plate', 'hamburger_buns', 'tea_set_01', 'hanging_industrial_lamp'],
    extra: [{ id: 'small_wooden_table_01', at: [-0.35, 2.15] }, { id: 'dining_chair_02', beside: 'small_wooden_table_01', side: 'back', gap: 0.22 },
      { id: 'carved_wooden_plate', on: 'small_wooden_table_01', dx: 0, dz: 0.1 }, { id: 'hamburger_buns', on: 'small_wooden_table_01', dx: 0.28, dz: -0.1 }, { id: 'hanging_industrial_lamp', ceiling: [-0.35, 2.15], height: 0.9 }] });
  const pot = P.placed.pot_enamel_01, potTop = new THREE.Vector3(pot.position.x, topOf(pot) - 0.07, pot.position.z);
  steam(THREE, scene, potTop.clone().add(new THREE.Vector3(0, 0.05, 0)));
  const stoveB = new THREE.Box3().setFromObject(P.placed.electric_stove);
  const mom = card({ action: 'stand', yaw: Math.PI / 2 + 0.65, outfit: { garment: 'dress', color: '#c85a4a', apron: '#f4ead8', hem: 'knee' }, hair: HAIR.bun('#5a3a2a'), hairColor: '#5a3a2a', seed: 'mom',
    emotion: 'focused', hands: { L: 'rest:hip' }, reachWorld: { R: { world: potTop.toArray(), item: 'spoon' } } }, pot.position.x - 0.8, stoveB.min.z - 0.14, { scale: 1.2 });   /* an arm's length from the pot: the stirring arm reaches out, not up */
  const chair = P.placed.dining_chair_02;
  const kid = card({ action: 'sit', outfit: { garment: 'tee', color: '#3a7ac8' }, hair: HAIR.kid('#7a4a20'), emotion: 'happy', seed: 'kid', hands: { R: 'rest:lap', L: 'rest:lap' } }, 0, 0, { scale: 0.9 });   /* a 10-year-old: chest clears a 0.76 m table */
  seat(kid, chair);
  const head = (c) => c.localToWorld(c.userData.anchor('head').clone());
  const kh = head(kid), mh = head(mom);
  ctx.take = [
    { t: 0, pos: [mom.position.x + 0.05, 1.55, -0.3], look: [(mh.x + potTop.x) / 2, mh.y - 0.55, mh.z], fov: 46 },                        // A1 MS Mom (son low in the foreground)
    { t: 1.1, pos: [mom.position.x + 0.05, 1.55, -0.1], look: [(mh.x + potTop.x) / 2, mh.y - 0.55, mh.z], fov: 44 },                      //    creep
    { t: beat(words, 'soup'), pos: [potTop.x + 0.35, 1.75, 1.55], look: [potTop.x + 0.12, potTop.y, potTop.z], fov: 26 },             // A2 insert lands on "soup"
    { t: beat(words, 'soup') + 0.55, pos: [(mom.position.x + kh.x) / 2 + 0.1, 1.55, -0.25], look: [(mh.x + kh.x) / 2, 1.0, (mh.z + kh.z) / 2], fov: 50, ease: 'ref' },   // A2b pull back: Mom AND son in one wide (never swing past her body)
    { t: beat(words, 'son') + 0.3, pos: [kh.x - 0.5, 1.5, 0.95], look: [kh.x - 0.18, kh.y - 0.2, kh.z], fov: 44 },                         // A3 MCU son lands on "son"
    { t: beat(words, 'it'), pos: [kh.x - 0.47, 1.48, 1.12], look: [kh.x - 0.18, kh.y - 0.2, kh.z], fov: 42 },                           // A4 creep in on the laugh
  ];
  ctx.cast = { mom, kid, words, potTop, mh }; ctx.mustSee([]);
  dof.range.value = 0.9; dof.maxR.value = 3; ink.width.value = 1.6; ink.strength.value = 0.85; bloom.strength = 0.25; bloom.threshold = 1.2; grade.sat.value = 1.15;
  ctx.caption('');
  return P;
}
export function frame(ctx, f) {
  const t = f / ctx.fps, { mom, kid, words, potTop, mh } = ctx.cast, c = ctx.camAt(ctx.take, t);
  ctx.applyCam(ctx.camera, c);
  const dLook = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]), dMom = Math.hypot(c.pos[0] - mh.x, c.pos[1] - mh.y, c.pos[2] - mh.z);
  ctx.dof.focus.value = dLook;   // focus follows the subject
  const a = t * 2 * Math.PI * 0.7;
  mom.userData.spec.reachWorld.R.world = [potTop.x + 0.045 * Math.cos(a), potTop.y, potTop.z + 0.035 * Math.sin(a)];
  ctx.life(mom, t, 1); ctx.life(kid, t, 2);
  // the son's performance: happy at the table -> on "laughed" he leans back and holds his belly (0.55 s, blink through the face change),
  // the laugh shakes his shoulders a few times, then eases off. The reaction starts 3 frames AFTER the word (he hears it first).
  const tl = beat(words, 'laughed') + 0.1, p = perform([{ t: 0, action: 'sit', emotion: 'happy' }, { t: tl, action: 'sitLaugh', emotion: 'laugh', dur: 0.55 }], t);
  Object.assign(kid.userData.spec, { action: p.action, emotion: p.emotion, blend: p.blend, pose: p.pose, blink: p.blink || (!p.quiet && kid.userData.spec.blink) });
  if (t >= tl + 0.3) kid.userData.bob += 0.012 * Math.abs(Math.sin((t - tl) * 11)) * Math.max(0.25, 1 - (t - tl - 0.3) / 2);   // laugh shakes, easing off
}
