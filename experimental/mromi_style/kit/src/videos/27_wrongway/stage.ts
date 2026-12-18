// who stands where: film coordinates of shots 001 (wide) and 012 (interaction); kit = (x, 0, -y).
import {TOTAL, shotAt, type V3} from '../../engine/core/clock';
import {PersonP} from '../../engine/chars/rig';
import {castLook} from '../../engine/chars/charparts';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
// the same people as the Blender storyboard (tools/kit_cast.py CAST)
castLook('man', {era: 'today', outfit: 'blazer', body: {height: 1.05, hair: 'part', hairCol: '#3a2a22', skin: 0.2}} as any);
castLook('youngwoman', {era: 'today', outfit: 'sundress', body: {height: 0.8, hair: 'ponytail', hairCol: '#6a3a1e', skin: 0.2}} as any);
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export function stage(f: number): Stage {
  const s = shotAt(f), P: PersonP[] = [];
  switch (s.name) {
    case 'wide': P.push({who: 'man', p: [-3.2, 0, 3.4], act: 'run', expr: 'shock', lf: 7 + s.lf}); P.push({who: 'youngwoman', p: [-2.6, 0, 3.9], act: 'run', expr: 'shock', lf: 22 + s.lf}); break;
    case 'inter': P.push({who: 'youngwoman', p: [2.7, 0, 2.2], act: 'run', expr: 'shock', lf: 7 + s.lf}); P.push({who: 'man', p: [1.3, 0, 2.3], act: 'point', expr: 'angry'}); break;
    case 'hero': break;
  }
  return {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 9 + f / 30 / 120, nStoryCars: 0};
}
