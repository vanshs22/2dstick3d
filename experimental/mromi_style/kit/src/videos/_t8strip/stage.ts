// Lookbook staging: the same pair stands at the front of every place (each place is built at the origin, one at a time).
import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type V3 = [number, number, number];
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export const X0 = [0];
export const W_AT: V3 = [1.45, 0, 9.3], G_AT: V3 = [2.35, 0, 9.05];
/** which place a frame shows: 0 camp, 1 desert, 2 harbour, 3 street (60 frames each) */
export const placeAt = (f: number) => Math.min(3, Math.floor(f / 60));
export function stage(f: number): Stage {
  const lf = f % 60;
  const m: PersonP = {who: 'woman', p: W_AT, seed: 3, view: 'front', gaze: [G_AT[0], 1, G_AT[2]], ...seq(lf, [[0, 'idle', 'happy'], [34, 'idle', 'grin']])};
  const g: PersonP = {who: 'goldman', p: G_AT, seed: 7, view: 'front', gaze: [W_AT[0], 0.9, W_AT[2]], ...seq(lf, [[0, 'talk', 'grin'], [26, 'idle', 'happy']])};
  g.talk = lf < 26;
  return {people: [m, g], carts: [], extra: [], cars: [], meters: [], things: {}, clock: 12, nStoryCars: 0};
}
export const ITEMS = {};
