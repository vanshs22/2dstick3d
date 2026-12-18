// camera intent per shot, in the kit's own terms (subject + size + angle from the subject); the numbers are read off the Blender shot cameras
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {lamp: [[-4.0, 2.55, -2.8], 0.55], car: [[0, 0.9, -0.2], [1.1, 0.9, 2.2]]};   // Blender shot_006 target (-4.0, 2.8, 2.55)
export const TAKES: Take[] = [
  {name: 'wide', why: 'shot_001: high wide over the crossing, the two running toward the stalled car', keys: [K(R.wide, ['man', 'youngwoman', 'prop:car'], 'EWS', 80, 26, 54)]},
  {name: 'inter', why: 'shot_012: medium two-shot at the barrier, she pulls away, he pulls her back', keys: [K(R.inter, ['man', 'youngwoman'], 'MS', 180, 6, 42)]},
  {name: 'hero', why: 'shot_006: close on the twin red lamps of the crossing signal', keys: [K(R.hero, ['prop:lamp'], 'CU', 30, 12, 28)]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
