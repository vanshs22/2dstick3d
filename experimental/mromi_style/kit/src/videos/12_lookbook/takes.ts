// Lookbook shots, written as story intents (engine/camera/direct.ts): per place an establishing wide (crane down onto the pair over the whole
// 1 s shot) and a medium on the wide's axis (a small swing that shows the pair against the place). No raw camera numbers here.
import {type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {direct, type Shot} from '../../engine/camera/direct';
import {SHOT_REAL as R, WORDS_REAL} from './timeline';
export const PROPS: Props = {
  place: [[1.0, 1.2, 7.5], [5.5, 1.6, 2.5]],
  pair: [[1.9, 0.55, 9.15], [0.9, 0.55, 0.4]],
};
type P = {s: string; side: number; wide: Partial<Shot>; med: Partial<Shot>};
const pl = ({s, side, wide, med}: P): Shot[] => [
  {name: s + 'w', scene: s, intent: 'establish', sub: 'woman+goldman', from: 'WS', side, start: R[s + 'w'], land: R[s + 'w'] + 0.9,
    why: `open on the ${s}: the place first, the pair small in it`, ...wide},
  {name: s + 'm', scene: s, intent: 'relation', sub: 'woman+goldman', from: 'MS', side, amount: 0.15, start: R[s + 'm'], land: R[s + 'm'] + 0.8,
    why: `the pair against the ${s}, on the wide's axis so the place reads the same`, ...med},
];
// each place gets its own pair of moves (VARIETY: no move three times in a row, no repeated move)
export const SHOTS: Shot[] = [
  ...pl({s: 'camp', side: -6, wide: {}, med: {}}),
  ...pl({s: 'desert', side: 8, wide: {move: 'track', angle: 'eye'}, med: {intent: 'tension', to: 'MCU', why: 'the pair close: the heat on them'}}),
  ...pl({s: 'harbour', side: -10, wide: {intent: 'awe', why: 'the ship and the cliffs over the pair'}, med: {amount: 0.3, side: -10}}),
  ...pl({s: 'street', side: 6, wide: {intent: 'reveal', from: 'WS', to: 'EWS', why: 'the street opens up behind the pair'}, med: {intent: 'calm', why: 'a quiet moment on the street'}}),
];
export const TAKES = direct(SHOTS, WORDS_REAL, R);
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
