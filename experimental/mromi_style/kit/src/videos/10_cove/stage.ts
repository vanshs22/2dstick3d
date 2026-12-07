import {TOTAL, shotAt} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
// three scene plates 40 m apart: street, kitchen, beach (scene-kind test for the scene-adaptive look)
export const X0 = [0, 40, 80];
const [ST, KI, BE] = X0;
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [], lf = s.lf;
  switch (s.name) {
    case 's1': P.push({who: 'goldman', p: [X0[0] - 3.5 + lf * 0.03, 0, 9.2], dir: 1, act: 'walk', expr: 'neutral'}); break;
    case 's2': P.push({who: 'goldman', p: [X0[0] + 1.2, 0, 9.0], ...seq(lf, [[0, 'idle', 'grin'], [40, 'talk', 'grin']])}); break;
  }
  autoGaze(P, []);
  return {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 9, nStoryCars: 0};
}
