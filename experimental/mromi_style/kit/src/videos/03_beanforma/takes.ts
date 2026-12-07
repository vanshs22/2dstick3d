import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 's1', why: 'Japan: man at desk in front of shoji window', keys: [K(R.s1, 'youngman', 'MS', 0, -2, 42, {push: 1.08, arc: 6, roll: 0})]},
  {name: 's2', why: 'taped desk, green brick wall', keys: [K(R.s2, 'woman', 'WS', 35, 24, 54, {push: 1.06, arc: 8, roll: 5})]},
  {name: 's3', why: 'man in the doorway holding the red box', keys: [K(R.s3, 'goldman', 'MCU', 6, -2, 38, {push: 1.1, arc: -6, roll: -4})]},
  {name: 's4', why: 'night city through the office window', keys: [K(R.s4, 'man', 'WS', 0, 12, 52, {push: 1.05, arc: 4, crane: 0.4})]},
  {name: 's5', why: 'sign on the door, man inside', keys: [K(R.s5, 'grandma', 'MS', -14, -3, 42, {push: 1.07, arc: 6, roll: 4})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
