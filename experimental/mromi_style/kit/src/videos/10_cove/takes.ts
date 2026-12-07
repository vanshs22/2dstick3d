// Scene-plate test: one wide, character-in-place shot per scene so the set, the car/road/building quality and the scene light kind are visible.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {};
export const TAKES: Take[] = [
  {name: 's1', why: 'cove: walker on the sand, swaying trees, moving sea', keys: [
    K(R.s1, 'goldman', 'EWS', -26, 4, 60, {push: 1.0, dof: 0}), K(R.s1 + 2.5, 'goldman', 'WS', -12, 3, 54, {move: 'dolly', dur: 2.5, push: 1.12, dof: 0})]},
  {name: 's2', why: 'cove: low wide, trees and sea behind', keys: [
    K(R.s2, 'goldman', 'WS', 20, 3, 56, {push: 1.1, dof: 0}), K(R.s2 + 2.5, 'goldman', 'WS', 8, 3, 50, {move: 'dolly', dur: 2.5, push: 1.08, dof: 0})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = [{t: 5, s: 1}]; export const FLASHES: Flash[] = [];
