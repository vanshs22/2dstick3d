// Lookbook shots: per place one wide (environment, pair small) and one medium (pair large, place behind). Every shot moves.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {
  place: [[1.0, 1.2, 7.5], [5.5, 1.6, 2.5]],
  pair: [[1.9, 0.55, 9.15], [0.9, 0.55, 0.4]],
};
const pl = (s: string, az: number, why: string): Take[] => [
  {name: s + 'w', why: why + ' wide: the pair full-figure, the place behind. Slow push.', keys: [
    K(R[s + 'w'], 'prop:pair', 'FS', az, 3, 52, {push: 1.0, dof: 0}), K(R[s + 'w'] + 0.97, 'prop:pair', 'FS', az - 3, 3, 51, {move: 'dolly', dur: 0.97, push: 1.07, dof: 0})]},
  {name: s + 'm', why: why + ' medium on the wide axis (same background, a crop of the wide). Slow push.', keys: [
    K(R[s + 'm'], 'prop:pair', 'MS', az - 3, 4, 40, {push: 1.0}), K(R[s + 'm'] + 0.97, 'prop:pair', 'MS', az - 5, 4, 40, {move: 'dolly', dur: 0.97, push: 1.08})]},
];
export const TAKES: Take[] = [...pl('camp', -6, 'camp'), ...pl('desert', 8, 'desert'), ...pl('harbour', -10, 'harbour'), ...pl('street', 6, 'street')];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
