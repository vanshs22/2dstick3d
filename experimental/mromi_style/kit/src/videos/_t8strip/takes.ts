// Lookbook shots, written as story intents (engine/camera/direct.ts): per place an establishing wide (crane down onto the pair over the whole
// 1 s shot) and a medium on the wide's axis (a small swing that shows the pair against the place). No raw camera numbers here.
import {type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {direct, dissolvesOf, type Shot} from '../../engine/camera/direct';
import type {CardSpec} from '../../engine/render/cards';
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
// T8 test strip: two dissolves (desert, street), a calendar card over the harbour, a counter over the street
export const DISSOLVES = dissolvesOf(SHOTS, R);
export const CARDS: CardSpec[] = [{t0: 4.0, t1: 5.0, kind: 'calendar', label: 'month', value: 6, title: 'still no light'},
  {t0: 6.0, t1: 7.0, kind: 'counter', from: 0, value: 1950, unit: 'the year', title: 'the last lamplighter'}];
