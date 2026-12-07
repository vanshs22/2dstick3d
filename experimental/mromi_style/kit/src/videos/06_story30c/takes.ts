// Director's shot list (see SHOTLIST.md). Rules: <=1 frontal eye-level shot, every shot shows two converging planes, moves land on the narration word.
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
import {X0} from './stage';
const [OFF, ROOM, COR, FAC] = X0;
export const PROPS: Props = {
  deskB: [[OFF - 3.2, 0.85, 9.0], [1.2, 0.5, 0.7]], phoneP: [[OFF - 2.65, 0.9, 9.12], 0.25],
  boxP: [[COR + 2.2, 0.95, 9.0], 0.45], friendsWin: [[FAC, 14, 0.2], [2.5, 1.8, 0.3]], tower: [[FAC - 14, 52, -6], [3.5, 6, 3.5]],
  sign: [[COR, 1.55, 3.3], [0.95, 0.5, 0.15]],
  trayP: [[ROOM + 1.1, 0.85, 7.75], 0.3], stubP: [[ROOM + 1.18, 0.88, 9.15], 0.25], tapeP: [[ROOM + 1.3, 0.78, 8.4], [0.4, 0.1, 0.55]],
};
export const TAKES: Take[] = [
  {name: 's1', why: 'hook, ref 1: low 3/4 on the seated man, ceiling + back wall converge; dolly on "fired"', keys: [
    K(R.s1, 'youngman', 'WS', 30, -6, 52, {push: 1.3, dof: 0}),
    K(T('s1', 'fired'), 'youngman', 'MS', 12, -3, 44, {move: 'dolly', lead: 0.5, dur: 1.0, push: 1.08, dof: 0})]},
  {name: 's2', why: 'high 3/4 wide: the HR woman pushes his desk away; arc on "move"', keys: [
    K(R.s2, ['youngman', 'woman'], 'MS', -38, 22, 56, {push: 1.04, dof: 0}),
    K(T('s2', 'move'), ['youngman', 'woman'], 'MS', -14, 12, 50, {move: 'arc', lead: 0.3, dur: 1.4, push: 1.08, dof: 0})]},
  {name: 's3', why: 'ref 2 insert: down on the cluttered taped desk; the monitor is taken on "computer"', keys: [
    K(R.s3, ['woman', 'prop:deskB'], 'MS', -18, 52, 46, {push: 1.04, roll: 3, dof: 0}),
    K(T('s3', 'computer'), ['woman', 'prop:deskB'], 'MS', 10, 40, 40, {move: 'dolly', lead: 0.4, dur: 0.9, push: 1.08, dof: 0})]},
  {name: 's4', why: 'low side angle at desk level; the phone goes on "phone"', keys: [
    K(R.s4, ['woman', 'prop:phoneP'], 'MS', 72, -4, 44, {push: 1.05, dof: 0}),
    K(T('s4', 'phone'), ['woman', 'prop:phoneP'], 'MCU', 52, 4, 36, {move: 'arc', lead: 0.4, dur: 0.9, push: 1.12, dof: 0})]},
  {name: 's5', why: 'ref 3: boss comes through the doorway, door swung at the lens; dolly to the box on "box"', keys: [
    K(R.s5, 'goldman', 'WS', -26, -10, 58, {push: 1.2, roll: -3, dof: 0}),
    K(T('s5', 'box'), 'goldman', 'MCU', -8, -4, 42, {move: 'dolly', lead: 0.5, dur: 1.1, push: 1.1, roll: 2, dof: 0})]},
  {name: 's6', why: 'insert, top-down: the lid opens, the key rises on "key"', keys: [
    K(R.s6, 'prop:boxP', 'MS', 12, 62, 46, {roll: 6, dof: 5}),
    K(T('s6', 'key'), 'prop:boxP', 'CU', -6, 50, 36, {move: 'dolly', lead: 0.7, dur: 1.0, push: 1.12, roll: -2, dof: 5})]},
  {name: 's7', why: 'ref 4: street-level look up the facade at the friends\' window, crane up to the new tower on "tower"', keys: [
    K(R.s7, 'prop:friendsWin', 'WS', 6, -26, 56, {dof: 9}),
    K(T('s7', 'tower'), 'prop:tower', 'MS', -12, -18, 58, {move: 'pullpush', lead: 1.1, dur: 1.3, bump: 0.15, crane: 0.3, dof: 9})]},
  {name: 's8', why: 'left behind: start close, crane out to a high wide of the empty office on "behind"', keys: [
    K(R.s8, 'youngman', 'MCU', 20, 8, 40, {push: 1.02, dof: 0}),
    K(T('s8', 'stay'), 'youngman', 'EWS', 40, 38, 60, {move: 'pullpush', lead: 0.4, dur: 1.5, bump: 0.1, dof: 0})]},
  {name: 's9', why: 'ref 5: follow him to the door, sign tilted in the foreground; push onto the sign on "Career", "Room"', keys: [
    K(R.s9, ['youngman', 'prop:sign'], 'WS', -18, -6, 54, {push: 1.2, dof: 6}),
    K(T('s9', 'Career'), ['youngman', 'prop:sign'], 'MS', 14, -2, 42, {move: 'arc', lead: 0.5, dur: 1.2, push: 1.1, roll: 4, dof: 8}),
    K(T('s9', 'Room'), 'prop:sign', 'CU', 6, 2, 34, {move: 'dolly', lead: 0.3, dur: 0.7, push: 1.1, roll: -2, dof: 8})]},
  {name: 's10', why: '"population: you": high wide, one tiny man in a huge empty room; dolly in on "you"', keys: [
    K(R.s10, 'youngman', 'EWS', 24, 28, 64, {push: 1.04, dof: 0}),
    K(T('s10', 'you'), 'youngman', 'WS', 12, 22, 54, {move: 'dolly', lead: 0.8, dur: 1.2, push: 1.1, dof: 0})]},
  {name: 's11', why: 'one take along the desk: empty tray (work), dead phone (calls), taped outline (computer)', keys: [
    K(R.s11, 'prop:trayP', 'CU', 20, 14, 36, {dof: 9}),
    K(T('s11', 'calls'), 'prop:stubP', 'CU', -20, 10, 36, {move: 'arc', lead: 0.3, dur: 0.5, dof: 9}),
    K(T('s11', 'computer'), 'prop:tapeP', 'CU', 15, 38, 34, {move: 'dolly', lead: 0.3, dur: 0.5, dof: 9})]},
  {name: 's12', why: 'callback: shot 1 framing exactly, thirty years on (grey, dust, cobweb, golden light)', keys: [
    K(R.s12, 'man', 'WS', 30, -6, 52, {push: 1.3, dof: 0}),
    K(T('s12', 'still'), 'man', 'MS', 12, -3, 44, {move: 'dolly', lead: 0.5, dur: 1.0, push: 1.08, dof: 0})]},
];
// impact kicks on the physical hits (real seconds): desk stops, monitor lifted, phone lifted, box set down, key chime, sign, callback hit
export const KICKS: Kick[] = [{t: T('s2', 'desk') + 0.1, a: 1.6, z: 0.02}, {t: T('s3', 'computer') + 0.05, a: 1.4, z: 0.02}, {t: T('s4', 'phone') + 0.1, a: 1.2, z: 0.015},
  {t: T('s5', 'box') + 0.15, a: 2.2, z: 0.03}, {t: T('s6', 'key') + 0.1, a: 1.4, z: 0.025}, {t: T('s10', 'you') + 0.05, a: 1.2, z: 0.02}, {t: R.s12 + 0.05, a: 2.4, z: 0.035}]; export const WHIPS: Whip[] = []; export const FLASHES: Flash[] = [];
