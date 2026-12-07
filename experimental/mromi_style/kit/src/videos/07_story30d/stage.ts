import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
// four sets 40 m apart: office (day / after hours), Career Development Room (same layout), corridor, facade
export const X0 = [0, 40, 80, 120];
const [OFF, ROOM, COR] = X0;
const L = (a: number, b: number, t: number) => a + (b - a) * Math.min(1, Math.max(0, t));
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [], Mt: MeterP[] = [], lf = s.lf;
  switch (s.name) {
    case 's1': P.push({who: 'youngman', p: [OFF, -0.22, 9.0], sit: true, ...seq(lf, [[0, 'idle', 'smug'], [52, 'talk', 'worried']])}); break;
    case 's2': { const sl = Math.min(1, Math.max(0, (lf - 22) / 36)), sm = sl * sl * (3 - 2 * sl);
      P.push({who: 'youngman', p: [OFF - 1.7, 0, 9.3], ...seq(lf, [[0, 'idle', 'neutral'], [26, 'shrug', 'worried']])});
      P.push({who: 'woman', p: [OFF + 0.2 + sm * 4.2 + 0.2 * 0, 0, 8.6], dir: 1, ...(lf < 22 ? {act: 'walk' as const, expr: 'neutral' as const} : {act: 'push' as const, expr: 'neutral' as const})}); break; }
    case 's3': P.push({who: 'woman', p: [OFF - 3.2, 0, 10.15], ...seq(lf, [[0, 'idle', 'neutral'], [34, 'pull', 'neutral'], [60, 'proud', 'smirk']])}); break;
    case 's4': P.push({who: 'woman', p: [OFF - 3.2, 0, 10.15], ...seq(lf, [[0, 'talk', 'neutral'], [30, 'pull', 'neutral'], [50, 'proud', 'smirk']])}); break;
    case 's5': P.push({who: 'goldman', p: [COR + L(0, 0.4, lf / 70), 0, L(4.0, 9.6, lf / 62)], ...(lf < 62 ? {act: 'walk' as const, expr: 'grin' as const} : {act: 'proud' as const, expr: 'grin' as const})}); break;
    case 's6': break;
    case 's7': break;
    case 's8': P.push({who: 'youngman', p: [OFF, -0.22, 9.0], sit: true, ...seq(lf, [[0, 'idle', 'sad'], [40, 'slump', 'sad']])}); break;
    case 's9': P.push({who: 'youngman', p: [COR - 0.1, 0, L(13.5, 6.6, lf / 70)], view: 'side', dir: 1, ...(lf < 72 ? {act: 'walk' as const, expr: 'neutral' as const} : {act: 'idle' as const, expr: 'worried' as const})}); break;
    case 's10': P.push({who: 'youngman', p: [ROOM, -0.22, 9.0], sit: true, ...seq(lf, [[0, 'idle', 'sad'], [40, 'slump', 'sad']])}); break;
    case 's11': P.push({who: 'youngman', p: [ROOM, -0.22, 9.0], sit: true, ...seq(lf, [[0, 'slump', 'sad'], [60, 'slump', 'closed']])}); break;
    case 's12': P.push({who: 'man', p: [ROOM, -0.22, 9.0], sit: true, ...seq(lf, [[0, 'tired', 'tired'], [52, 'slump', 'closed']])}); break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: [], meters: Mt, things: {}, clock: 9, nStoryCars: 0};
}
