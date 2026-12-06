import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 's1', why: 'Japan: man at desk in front of shoji window', keys: [K(R.s1, 'youngman', 'WS', 0, 4, 50, {push: 1.05})]},
  {name: 's2', why: 'taped desk, green brick wall', keys: [K(R.s2, 'woman', 'WS', 35, 24, 52, {push: 1.04})]},
  {name: 's3', why: 'man in the doorway holding the red box', keys: [K(R.s3, 'goldman', 'WS', 0, 2, 52, {push: 1.06})]},
  {name: 's4', why: 'night city through the office window', keys: [K(R.s4, 'man', 'WS', 0, 3, 55, {push: 1.03})]},
  {name: 's5', why: 'sign on the door, man inside', keys: [K(R.s5, 'grandma', 'WS', 0, 3, 50, {push: 1.04})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
