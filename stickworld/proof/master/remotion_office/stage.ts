import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [], Mt: MeterP[] = [];
  switch (s.name) {
    case 'clock': P.push({who: 'youngman', p: [-7.4, 0.75, 10.4], act: 'idle', expr: 'smug'}, {who: 'man', p: [-6.2, 0, 11.4], act: 'idle', expr: 'neutral'}); break;
    case 'open': P.push({who: 'woman', p: [-1.0, 0, 8.0], act: 'idle', expr: 'neutral'}, {who: 'kid', p: [1.4, 0, 7.8], act: 'idle', expr: 'happy'}, {who: 'youngwoman', p: [3.6, 0, 10.8], act: 'idle', expr: 'neutral'}); break;
    case 'pair': P.push({who: 'youngman', p: [-0.5, 0, 9.9], act: 'idle', expr: 'happy'}, {who: 'man', p: [0.6, 0, 9.9], act: 'idle', expr: 'smug'}); break;
    case 'boss': P.push({who: 'goldman', p: [4.6, 0, 13.6], act: 'proud', expr: 'grin'}); break;
    case 'wide': P.push({who: 'grandma', p: [-1.2, 0, 8.2], act: 'idle', expr: 'happy'}, {who: 'man', p: [0.0, 0, 8.1], act: 'idle', expr: 'neutral'}); break;
  }
  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: [], meters: Mt, things: {}, clock: 9, nStoryCars: 0};
}
