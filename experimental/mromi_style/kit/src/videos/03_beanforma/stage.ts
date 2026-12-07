import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export const X0 = [0, 40, 80, 120, 160];
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [], Mt: MeterP[] = [];
  switch (s.name) {
    case 's1': P.push({who: 'youngman', p: [X0[0], 0.34, 9.0], act: 'idle', expr: 'shock'}); break;
    case 's2': P.push({who: 'woman', p: [X0[1] + 0.9, 0, 9.0], act: 'idle', expr: 'neutral'}); break;
    case 's3': P.push({who: 'goldman', p: [X0[2], 0, 9.3], act: 'proud', expr: 'grin'}); break;
    case 's4': P.push({who: 'man', p: [X0[3], 0, 9.8], act: 'idle', expr: 'neutral'}); break;
    case 's5': P.push({who: 'grandma', p: [X0[4] - 1.5, 0, 9.4], act: 'idle', expr: 'smug'}); break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: [], meters: Mt, things: {}, clock: 9, nStoryCars: 0};
}
