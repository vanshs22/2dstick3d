// "The Lantern" shot list (shot-director format in SHOTLIST.md). One main move per shot, every move sealed (a start and an end key).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
import {LANTERN_REST, ITEMS} from './place';
const sA = ITEMS.stumpA.p, sB = ITEMS.stumpB.p;
export const PROPS: Props = {
  camp: [[-0.6, 0.6, 8.6], [2.6, 0.8, 1.2]],
  campL: [[-1.9, 0.55, 9.3], [1.6, 0.6, 0.8]],
  trunk: [[-3.5, 1.2, 4.5], 0.9],
  canopy: [[-3.5, 5.6, 4.5], 2.2],
  lantern: [[LANTERN_REST[0], LANTERN_REST[1] + 0.11, LANTERN_REST[2]], 0.16],
  seatA: [[sA[0] - 0.25, 0.5, sA[2]], [0.55, 0.45, 0.3]],
  pair: [[(sA[0] + sB[0]) / 2, 0.55, (sA[2] + sB[2]) / 2], [1.3, 0.55, 0.6]],
};
export const TAKES: Take[] = [
  {name: 's1', why: 'geography: the camp, the cold fire, the stump and the crate; Mira walks in from screen right. Slow push.', keys: [
    K(R.s1, 'prop:camp', 'FS', 0, 8, 50, {push: 1.0, dof: 0}), K(R.s1 + 3.4, 'prop:camp', 'FS', -4, 7, 47, {move: 'dolly', dur: 3.4, push: 1.08, dof: 0})]},
  {name: 's2', why: 'she reaches the stump and sits (sit on "sat"). Near-static creep: the action carries the shot.', keys: [
    K(R.s2, ['woman', 'prop:seatA'], 'WS', 14, 5, 42, {push: 1.0}), K(R.s2 + 3.6, ['woman', 'prop:seatA'], 'WS', 10, 5, 40, {move: 'dolly', dur: 3.6, push: 1.05})]},
  {name: 's3', why: 'the wind: tilt up a swaying tree from trunk to canopy (pedestal, the 9:16 move).', keys: [
    K(R.s3, 'prop:trunk', 'WS', 10, 2, 50, {push: 1.0, dof: 0}), K(R.s3 + 2.8, 'prop:canopy', 'WS', 10, 2, 50, {move: 'dolly', dur: 2.8, push: 1.0, dof: 0})]},
  {name: 's4', why: 'Mira seated, eyes on the crate; push in lands on "lantern".', keys: [
    K(R.s4, ['woman', 'prop:lantern'], 'MS', -18, 6, 40, {push: 1.0}), K(R.s4 + 2.4, ['woman', 'prop:lantern'], 'MS', -14, 6, 38, {move: 'dolly', dur: 2.0, push: 1.12})]},
  {name: 's5', why: 'HELD BEAT: the lantern insert, almost still (slow creep) - the quiet before the reveal.', keys: [
    K(R.s5, 'prop:lantern', 'CU', 8, 10, 36, {push: 1.0, dof: 0}), K(R.s5 + 2.1, 'prop:lantern', 'CU', 7, 10, 36, {move: 'dolly', dur: 2.1, push: 1.015, dof: 0})]},
  {name: 's6', why: 'the grab: hand to handle, lift to her lap, turn the key. Camera holds the action (tiny creep).', keys: [
    K(R.s6, ['woman', 'prop:seatA'], 'MS', -12, 6, 40, {push: 1.0}), K(R.s6 + 2.7, ['woman', 'prop:seatA'], 'MS', -10, 6, 40, {move: 'dolly', dur: 2.7, push: 1.04})]},
  {name: 's7', why: 'REVEAL: the light comes on, the camera pulls back to show the whole camp turning gold.', keys: [
    K(R.s7, ['woman', 'prop:seatA'], 'FS', 4, 6, 42, {push: 1.0}), K(R.s7 + 2.2, 'prop:camp', 'WS', 0, 9, 48, {move: 'dolly', dur: 2.0, push: 1.0})]},
  {name: 's8', why: 'footsteps: the brother walks in from screen left toward her; she turns to him.', keys: [
    K(R.s8, 'prop:campL', 'FS', 16, 6, 46, {push: 1.0}), K(R.s8 + 3.0, 'prop:campL', 'FS', 12, 6, 44, {move: 'dolly', dur: 3.0, push: 1.05})]},
  {name: 's9', why: 'his line; MS from her side so his eyes come back toward her (screen direction kept).', keys: [
    K(R.s9, 'goldman', 'MS', 24, 5, 38, {push: 1.0}), K(R.s9 + 1.9, 'goldman', 'MS', 20, 5, 38, {move: 'dolly', dur: 1.9, push: 1.06})]},
  {name: 's10', why: 'he sits; the two by the light. Ending: slow crane up and back, the camp feels like home.', keys: [
    K(R.s10, 'prop:pair', 'FS', 0, 6, 44, {push: 1.0}), K(R.s10 + 4.0, 'prop:pair', 'WS', 0, 16, 46, {move: 'dolly', dur: 3.6, push: 1.0})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
