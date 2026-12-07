// Pose sheet staging: each second one act from its start (lf 0), three copies of the same character: front, side, 3/4.
import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type V3 = [number, number, number];
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export const X0 = [0];
const ACTS = ['run', 'kneel', 'crouch', 'carry', 'lean', 'sit_chair', 'sit_ground', 'step_up'] as const;
export const SLOTS: V3[] = [[1.0, 0, 9.2], [1.9, 0, 9.2], [2.8, 0, 9.2]];
export const STOOL_Z = 8.75, STOOL_TOP = 0.27;
export const placeAt = (_f: number) => 0;
export function stage(f: number): Stage {
  const i = Math.min(7, Math.floor(f / 30)), lf = f - i * 30, act = ACTS[i];
  const people: PersonP[] = SLOTS.map((p, j) => {
    const c: PersonP = {who: 'woman', p: [...p] as V3, seed: 3, act, lf, view: j === 1 ? 'side' : 'front', dir: 1, gaze: 'cam', expr: 'happy'};
    if (j === 2) c.turn = 0.5;
    if (act === 'sit_chair') { c.p = [p[0], 0, STOOL_Z + 0.16];   /* on the front edge: the seat must not hide a flat card's legs */ c.sit = {y: STOOL_TOP, k: Math.min(1, lf / 16), id: `stool${j}`}; }
    if (act === 'carry') c.reach = undefined;
    return c;
  });
  return {people, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 12, nStoryCars: 0};
}
export const ITEMS = {};
