// Lookbook shots, written as story intents (engine/camera/direct.ts): per place an establishing wide (crane down onto the pair over the whole
// 1 s shot) and a medium on the wide's axis (a small swing that shows the pair against the place). No raw camera numbers here.
import {type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {direct, type Shot} from '../../engine/camera/direct';
import {SHOT_REAL as R, WORDS_REAL} from './timeline';
export const PROPS: Props = {
  place: [[1.0, 1.2, 7.5], [5.5, 1.6, 2.5]],
  pair: [[1.9, 0.55, 9.15], [0.9, 0.55, 0.4]],
};
// the shots live in the plan (plan/shots.json); direct() turns them into takes
// @ts-ignore json import
import SHOTS_JSON from './plan/shots.json';
export const SHOTS = SHOTS_JSON as unknown as Shot[];
export const TAKES = direct(SHOTS, WORDS_REAL, R);
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
