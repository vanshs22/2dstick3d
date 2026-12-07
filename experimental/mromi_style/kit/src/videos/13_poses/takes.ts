// Pose sheet camera: a full shot of the three, a slow drift (calm), alternating sides so the acts read in depth.
import {type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {direct, type Shot} from '../../engine/camera/direct';
import {SHOT_REAL as R, WORDS_REAL} from './timeline';
export const PROPS: Props = {};
export const SHOTS: Shot[] = Object.keys(R).map((a, i) => ({name: a, intent: 'calm', sub: 'woman', from: 'FS', side: i % 2 ? 12 : -12, amount: 0.3 + 0.05 * i,
  start: R[a], land: R[a] + 0.85, why: `the ${a} act from front, side and 3/4`}));
export const TAKES = direct(SHOTS, WORDS_REAL, R);
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
