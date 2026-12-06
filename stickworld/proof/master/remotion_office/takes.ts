import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 'clock', why: 'wall clock, guy on desk', keys: [K(R.clock, ['youngman', 'man'], 'FS', 25, 4, 50, {push: 1.06})]},
  {name: 'open', why: 'open plan, wide lens', keys: [K(R.open, ['woman', 'kid', 'youngwoman'], 'WS', 25, 6, 62, {push: 1.04})]},
  {name: 'pair', why: 'two smiling coworkers', keys: [K(R.pair, ['youngman', 'man'], 'MCU', 0, 2, 40, {push: 1.06})]},
  {name: 'boss', why: 'boss under lamp', keys: [K(R.boss, 'goldman', 'MS', 0, 3, 40, {push: 1.06})]},
  {name: 'wide', why: 'two by the divider', keys: [K(R.wide, ['grandma', 'man'], 'FS', 30, 5, 55, {push: 1.04})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
