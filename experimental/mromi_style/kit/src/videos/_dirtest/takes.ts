// _dirtest: each shot breaks one direction rule; tools/dirtest.sh expects every rule name in the gate output.
import {type Kick, type Whip, type Flash, type Props, type Take} from '../../engine/camera/takes_api';
import {direct, type Shot} from '../../engine/camera/direct';
import {SHOT_REAL as R, WORDS_REAL} from './timeline';
export const PROPS: Props = {};
const S = (name: string, o: Partial<Shot>): Shot => ({name, scene: 'camp', intent: 'calm', sub: 'woman+goldman', from: 'MS', side: 10, start: R[name], land: R[name] + 1.2, why: 'fixture', ...o});
const T = direct([
  S('a', {from: 'WS', intent: 'establish'}),          // MOTIVE: its intent is stripped below
  S('b', {intent: 'tension', move: 'push'}),          // LANDING: its land time is faked early below
  S('c', {move: 'drift', side: 12}),                  // VARIETY: drift three times in a row (c, d, e)
  S('d', {move: 'drift', side: 14}),
  S('e', {intent: 'tension', move: 'drift', from: 'FS', amount: 0.9}),   // STILL: keys made identical below (1.5 s still)
  S('f', {intent: 'relation', land: R.f + 0.4}),      // LENGTH: a 0.5 s shot
], WORDS_REAL, R);
T[0] = {...T[0], dir: undefined};
T[1] = {...T[1], dir: {...T[1].dir!, land: T[1].dir!.start + 0.3}};
T[4] = {...T[4], keys: [T[4].keys[0], {...T[4].keys[0], at: R.e + 0.5, push: 1}]};
export const TAKES: Take[] = T;
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
