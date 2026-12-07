import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export const X0 = [0, 40, 80, 120, 160, 200];
const L = (a: number, b: number, t: number) => a + (b - a) * Math.min(1, Math.max(0, t));
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [], Mt: MeterP[] = [], lf = s.lf;
  switch (s.name) {
    case 's1': P.push({who: 'youngman', p: [X0[0], 0, 9.0], sit: true, ...seq(lf, [[0, 'idle', 'neutral'], [66, 'talk', 'worried'], [110, 'shrug', 'sad']])}); break;
    case 's2': { const w = lf / 70; P.push({who: 'woman', p: [L(X0[1] + 3.4, X0[1] + 0.7, w), 0, 9.0], dir: -1, ...(lf < 72 ? {act: 'walk' as const, expr: 'neutral' as const} : seq(lf - 72, [[0, 'shrug', 'worried'], [40, 'talk', 'worried']]))}); break; }
    case 's3': P.push({who: 'goldman', p: [X0[2], 0, 9.3], ...seq(lf, [[0, 'proud', 'grin'], [78, 'present', 'happy']])}); break;
    case 's4': P.push({who: 'youngman', p: [X0[3], 0, 9.8], ...seq(lf, [[0, 'idle', 'neutral'], [70, 'slump', 'sad']])}); break;
    case 's5': P.push({who: 'youngman', p: [L(X0[4] - 1.8, X0[4] + 1.0, lf / 55), 0, 9.4], ...(lf < 56 ? {act: 'walk' as const, expr: 'neutral' as const} : seq(lf - 56, [[0, 'point', 'worried'], [48, 'shrug', 'sad']]))}); break;
    case 's6': P.push({who: 'youngman', p: [X0[5], 0, 9.0], sit: true, ...seq(lf, [[0, 'idle', 'sad'], [50, 'slump', 'sad']])}); break;
    case 's7': P.push({who: 'man', p: [X0[0], 0, 9.0], sit: true, ...seq(lf, [[0, 'tired', 'tired'], [60, 'slump', 'closed']])}); break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: [], meters: Mt, things: {}, clock: 9, nStoryCars: 0};
}
