// Lookbook: nobody walks, so no collision boxes; people stand on the open ground in front of each place.
type Box = [number, number, number, number, number, number, string];
export const LOGIC_SOLIDS: Box[] = [];
export const SOLIDS: Box[] = [];
export const GATE_WAIVERS: {key: string; kind: string; rule?: string; why: string}[] = [{key: '*', kind: 'DIRECT', rule: 'LENGTH', why: 'look test: 1 s shots by design'}];
export const SEATS: Record<string, {p: [number, number, number]; top: number; r: number}> = {};
export const CONTACTS: {f: number; who: string; hand: 'L' | 'R'; p: [number, number, number]}[] = [];
