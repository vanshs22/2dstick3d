// Collision boxes built from the ONE placement table (place.ts) - the LOGIC gate sees exactly what the set renders.
// Box = [x0, x1, y0, y1, z0, z1, name]; a seated person is exempt from the box of the seat named in sit.id.
import {ITEMS, TREES} from './place';
type Box = [number, number, number, number, number, number, string];
const box = (n: string, x: number, z: number, hx: number, hz: number, h: number): Box => [x - hx, x + hx, 0, h, z - hz, z + hz, n];
export const LOGIC_SOLIDS: Box[] = [
  ...Object.entries(ITEMS).filter(([, v]) => v.solid).map(([k, v]) => box(k, v.p[0], v.p[2], v.solid![0], v.solid![1], v.h)),
  box('barrel', 4.4, 8.4, 0.3, 0.3, 0.7),
  ...TREES.map(([a, z], i) => box('tree' + i, a, 3 + z, 0.25, 0.25, 6)),
];
export const SOLIDS: Box[] = LOGIC_SOLIDS;
export const GATE_WAIVERS: {key: string; kind: string; why: string}[] = [];
// seats people may sit on (measured tops) and the hand contacts the CONTACT gate checks
import {SEATS as S0} from './place';
import {GRAB_F, HANDLE} from './stage';
export const SEATS = S0;
export const CONTACTS = [{f: GRAB_F, who: 'woman', hand: 'L' as const, p: HANDLE}];
