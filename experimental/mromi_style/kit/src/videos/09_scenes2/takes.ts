// Scene-plate test: one wide, character-in-place shot per scene so the set, the car/road/building quality and the scene light kind are visible.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 's1', why: 'street: low 3/4 wide, road + cars + buildings behind the walker', keys: [
    K(R.s1, 'man', 'EWS', -26, 6, 60, {push: 1.0, dof: 0}), K(R.s1 + 1.6, 'man', 'WS', -10, 4, 54, {move: 'dolly', dur: 1.6, push: 1.12, dof: 0})]},
  {name: 's2', why: 'kitchen: eye level 3/4 wide, counter, window and table converge', keys: [
    K(R.s2, 'woman', 'WS', 28, 6, 56, {push: 1.15, dof: 0}), K(R.s2 + 2.0, 'woman', 'WS', 12, 4, 52, {move: 'dolly', dur: 1.0, push: 1.05, dof: 0})]},
  {name: 's3', why: 'beach: low wide, sea + boat + pier behind', keys: [
    K(R.s3, 'goldman', 'WS', -26, 3, 58, {push: 1.15, dof: 0}), K(R.s3 + 2.0, 'goldman', 'WS', -10, 3, 54, {move: 'dolly', dur: 1.0, push: 1.05, dof: 0})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = [{t: 3, s: 1}, {t: 6, s: 1}]; export const FLASHES: Flash[] = [];
