// Director's shot list (camera grammar: push-in default, pull-back reveals, moves land ON the narration word, ~4 s a shot, camera never still).
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {sign: [[158.5, 0.9, 7.8], [0.7, 0.5, 0.2]]};
export const TAKES: Take[] = [
  {name: 's1', why: 'hook: man at his desk; push in on "move your desk"', keys: [
    K(R.s1, 'youngman', 'MCU', 0, 3, 42, {push: 1.03, sy: -0.3}),
    K(T('s1', 'move'), 'youngman', 'MCU', -16, 3, 38, {move: 'arc', lead: 0.5, dur: 1.1, push: 1.04, sy: -0.3})]},
  {name: 's2', why: 'empty taped desk; HR walks in; pull back on "phone"', keys: [
    K(R.s2, 'woman', 'WS', 38, 26, 54, {push: 1.04, roll: 4}),
    K(T('s2', 'phone'), 'woman', 'MS', -12, 8, 42, {move: 'arc', lead: 0.6, dur: 1.2, push: 1.05, roll: 0})]},
  {name: 's3', why: 'boss in the doorway; push to the box, then key', keys: [
    K(R.s3, 'goldman', 'MS', 8, -2, 44, {push: 1.04}),
    K(T('s3', 'box'), 'goldman', 'MCU', -6, 0, 36, {move: 'dolly', lead: 0.4, dur: 0.9, push: 1.07, roll: -3})]},
  {name: 's4', why: 'night tower: start on him, pull back + crane to the skyline on "tower"', keys: [
    K(R.s4, 'youngman', 'MCU', 0, 2, 38, {push: 1.03}),
    K(T('s4', 'tower'), 'youngman', 'WS', 6, 14, 54, {move: 'pullpush', lead: 0.7, dur: 1.4, bump: 0.2, crane: 0.4})]},
  {name: 's5', why: 'walks to the sign; push to the sign on "office"', keys: [
    K(R.s5, ['youngman', 'sign'], 'MS', -16, 0, 44, {push: 1.04}),
    K(T('s5', 'Career'), ['youngman', 'sign'], 'MS', 12, -3, 38, {move: 'arc', lead: 0.5, dur: 1.2, push: 1.08, roll: 4})]},
  {name: 's6', why: 'empty room reveal: pull back from his face', keys: [
    K(R.s6, 'youngman', 'MCU', 0, 3, 40, {push: 1.0, sy: -0.3}),
    K(T('s6', 'computer'), 'youngman', 'WS', 20, 14, 54, {move: 'pullpush', lead: 1.0, dur: 1.2, bump: 0.15, sy: -0.15})]},
  {name: 's7', why: 'callback to shot 1: same framing, thirty years later; slow push', keys: [
    K(R.s7, 'man', 'MCU', 0, 3, 42, {push: 1.0, sy: -0.3}),
    K(T('s7', 'still'), 'man', 'MCU', -8, 3, 38, {move: 'dolly', lead: 0.8, dur: 1.6, push: 1.03, sy: -0.3})]},
];
export const KICKS: Kick[] = []; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
