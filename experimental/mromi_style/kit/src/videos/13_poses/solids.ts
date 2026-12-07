// Pose sheet: nobody walks; three stools (0.45 m real seats) for sit_chair.
import {SLOTS, STOOL_Z, STOOL_TOP} from './stage';
type Box = [number, number, number, number, number, number, string];
export const LOGIC_SOLIDS: Box[] = [];
export const SOLIDS: Box[] = [];
export const GATE_WAIVERS: {key: string; kind: string; rule?: string; why: string}[] = [
  {key: '*', kind: 'DIRECT', rule: 'LENGTH', why: 'pose sheet: 1 s per act by design'},
  {key: '*', kind: 'DIRECT', rule: 'VARIETY', why: 'pose sheet: the same gentle camera for every act so the poses compare'}];
export const SEATS: Record<string, {p: [number, number, number]; top: number; r: number}> = Object.fromEntries(SLOTS.map((p, j) => [`stool${j}`, {p: [p[0], 0, STOOL_Z] as [number, number, number], top: STOOL_TOP, r: 0.18}]));
export const CONTACTS: {f: number; who: string; hand: 'L' | 'R'; p: [number, number, number]}[] = [];
