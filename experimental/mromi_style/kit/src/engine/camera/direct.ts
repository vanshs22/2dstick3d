// ENGINE camera/direct: shots are written as STORY INTENTS on the voice's words; direct() turns each into a camera take.
// A shot never carries raw camera numbers: the intent picks the move, the angle and the lens, the voice picks when it starts and lands.
// Mapping (see skill references/CAMERA_DIRECTION.md): key 1 = the framing at the cut (held until `start`), key 2 = the framing the move
// travels into, from `start` to `land` exactly (lead 0, dur land-start), then a slow settle until the next cut.
// Imports only takes_api (camera.ts imports the story's takes: importing it here would be a cycle).
import {K, type Setup, type Size, type Take, type Move, type Whip} from './takes_api';

export type Intent = 'establish' | 'tension' | 'reveal' | 'relation' | 'follow' | 'awe' | 'shock' | 'detail' | 'calm' | 'transition';
export type Move2 = 'push' | 'pull' | 'swing' | 'track' | 'crane_up' | 'crane_down' | 'tilt_up' | 'zoom' | 'macro_slide' | 'drift' | 'whip';
export type Angle = 'low' | 'eye' | 'high' | 'ots' | 'top';
export type Lens = 'wide' | 'normal' | 'long' | 'macro';
export type Curve = 'io' | 'out' | 'in' | 'snap' | 'lin';
/** a word ("lantern", "the#2" = 2nd occurrence, case-insensitive) or seconds */
export type When = string | number;
export type Shot = {
  name: string; scene?: string; intent: Intent; sub: string; from: Size; to?: Size; angle?: Angle; side?: number; lens?: Lens;
  move?: Move2; start: When; land: When; hold?: number; curve?: Curve; amount?: number; fg?: string; why: string;
  transition?: 'cut' | 'dissolve4' | 'whip'; cut_word?: When;
};
type Def = {move: Move2; angle: Angle; lens: Lens; frames?: [number, number]; secs?: [number, number]; curve?: Curve};
/** intent -> default move, angle, lens and timing (frames: the move's length is forced into this range, ending on `land`) */
export const INTENTS: Record<Intent, Def> = {
  establish: {move: 'crane_down', angle: 'high', lens: 'wide', secs: [2, 3]},
  tension: {move: 'push', angle: 'eye', lens: 'normal'},
  reveal: {move: 'pull', angle: 'eye', lens: 'normal'},
  relation: {move: 'swing', angle: 'eye', lens: 'normal'},
  follow: {move: 'track', angle: 'low', lens: 'wide'},
  awe: {move: 'crane_up', angle: 'low', lens: 'wide'},
  shock: {move: 'zoom', angle: 'eye', lens: 'normal', frames: [4, 8], curve: 'snap'},
  detail: {move: 'macro_slide', angle: 'eye', lens: 'macro'},
  calm: {move: 'drift', angle: 'eye', lens: 'normal', curve: 'lin'},
  transition: {move: 'whip', angle: 'eye', lens: 'normal', frames: [6, 10], curve: 'snap'},
};
export const ANGLE_EL: Record<Angle, number> = {low: -5, eye: 4, high: 20, ots: 6, top: 70};
export const LENS_FOV: Record<Lens, number> = {wide: 56, normal: 40, long: 26, macro: 21};
const LADDER: Size[] = ['ECU', 'CU', 'MCU', 'MS', 'FS', 'WS', 'EWS'];
const step = (s: Size, d: number) => LADDER[Math.max(0, Math.min(LADDER.length - 1, LADDER.indexOf(s) + d))];

/** resolve a word ref or seconds to the word's start time */
export function timeOf(w: When, words: [string, number, number][]): number {
  if (typeof w === 'number') return w;
  const [word, nth] = w.toLowerCase().split('#'), n = nth ? +nth : 1;
  if (!(n >= 1)) throw new Error(`direct: word ref "${w}": occurrence must be 1 or more`);
  const clean = (x: string) => x.toLowerCase().replace(/[^a-z0-9']/g, '');
  const hits = words.filter((x) => clean(x[0]) === clean(word));
  if (hits.length < n) throw new Error(`direct: word "${w}" not in the voice (found ${hits.length} times)`);
  return hits[n - 1][1];
}

/** cut time (s) of each shot: its cut_word, else its start (the first shot cuts at 0) */
export const cutsOf = (shots: Shot[], words: [string, number, number][]): Record<string, number> =>
  Object.fromEntries(shots.map((s, i) => [s.name, i === 0 ? 0 : timeOf(s.cut_word ?? s.start, words)]));

/** shots -> takes. cuts = the story's SHOT_REAL (cut time of each shot); without it a take starts at its `start`. */
export function direct(shots: Shot[], words: [string, number, number][], cuts: Record<string, number> = {}): Take[] {
  return shots.map((sh, i) => {
    if (!sh.why || !sh.why.trim()) throw new Error(`direct: shot ${sh.name} has no why (every move needs its story reason)`);
    const def = INTENTS[sh.intent]; if (!def) throw new Error(`direct: shot ${sh.name}: unknown intent "${sh.intent}"`);
    const mv = sh.move ?? def.move, a = sh.amount ?? 0.5, curve = sh.curve ?? def.curve;
    if (!(a >= 0 && a <= 1)) throw new Error(`direct: shot ${sh.name}: amount ${a} outside 0-1`);
    const el0 = ANGLE_EL[sh.angle ?? def.angle], fov0 = LENS_FOV[sh.lens ?? def.lens], az0 = sh.side ?? 20;
    let start = timeOf(sh.start, words); const land = timeOf(sh.land, words), cut = cuts[sh.name] ?? Math.min(start, land);
    if (def.frames) {   // shock / transition: the move is forced into its frame range, ending on `land`, never before the cut
      const len = (land - start) * 30, room = (land - cut) * 30 + 1e-6;
      if (room < def.frames[0]) throw new Error(`direct: shot ${sh.name}: a ${sh.intent} needs ${def.frames[0]}+ frames between its cut and its land word (has ${room.toFixed(1)})`);
      if (len < def.frames[0] || len > def.frames[1]) start = land - Math.min(room, (def.frames[0] + def.frames[1]) / 2) / 30;
    }
    if (!(land > start)) throw new Error(`direct: shot ${sh.name}: land (${land.toFixed(2)} s) must be after start (${start.toFixed(2)} s)`);
    if (start < cut - 1e-6) throw new Error(`direct: shot ${sh.name}: start ${start.toFixed(2)} s is before its cut ${cut.toFixed(2)} s`);
    const next = shots[i + 1] && cuts[shots[i + 1].name];
    if (next !== undefined && land > next - 0.1 + 1e-6) throw new Error(`direct: shot ${sh.name}: lands at ${land.toFixed(2)} s, less than 3 frames before the next cut ${next.toFixed(2)} s (the landing must be seen)`);
    // framing A (at the cut) and B (landed), per move
    let sA = sh.from, sB = sh.to ?? sh.from, azA = az0, azB = az0, elA = el0, elB = el0, fovA = fov0, fovB = fov0, syA = 0, km: Move = 'dolly';
    const o: Partial<Setup> = {};
    switch (mv) {
      case 'push': sB = sh.to ?? step(sh.from, -1); break;
      case 'pull': sB = sh.to ?? step(sh.from, 1); elB = el0 + 2 + 4 * a; break;
      case 'swing': { const d = sh.side !== undefined && sh.side < 0 ? -1 : 1, sw = 15 + 20 * a; azB = az0 + d * sw; km = 'arc'; break; }
      case 'track': azB = az0 + 6 + 6 * a; break;
      case 'crane_up': elB = el0 + 8 + 10 * a; km = 'arc'; break;
      case 'crane_down': elA = el0 + 4 + 6 * a; elB = el0 - 6 - 6 * a; km = 'arc'; break;
      case 'tilt_up': syA = 0.25 + 0.2 * a; km = 'pan'; break;   // shortcut: a rising view (pedestal), not a pure tilt; a true tilt needs a fixed-position key
      case 'zoom': sB = sh.to ?? step(sh.from, -1); fovB = fov0 * (0.8 - 0.2 * a); break;
      case 'macro_slide': azB = az0 + 6 + 8 * a; break;
      case 'drift': azB = az0 + 2 + 3 * a; break;
      case 'whip': azB = az0 + 4; break;   // the whip itself is the cut blur from whipsOf() (WHIPS), centred on `land`
    }
    const swing = Math.abs(azB - azA);
    if (km === 'arc' && swing > 40) throw new Error(`direct: shot ${sh.name}: swing ${swing.toFixed(0)} deg > 40 within one shot (cut instead)`);
    const base = {arc: 0, push: 1} as const;
    const k1 = K(cut, sh.sub.split('+'), sA, azA, elA, fovA, {...base, sy: syA || undefined, why: sh.why});
    // after landing: a slow creep until the next cut (never a dead frame; none after a snap). Sized for ~0.25 % of the subject distance
    // per frame over the key's span (start .. next cut), above the STILL gate's 0.15 %; engine push creep = (push - 1) * 2.5 over the span.
    const span = ((next ?? land + 1.5) - start) * 30, cr = Math.min(0.08, 0.0025 * span / 2.5), settle = curve === 'snap' ? 1 : mv === 'pull' ? 1 - cr / 3 : 1 + cr;   // a pull keeps easing out, slower (a creep back in reversed the move: ONEMOVE; a full-size creep out never landed: LANDING)
    if (curve === 'snap') o.smooth = 0;   // operator smoothing would smear a 4-8 frame snap past its word
    const k2 = K(start, sh.sub.split('+'), sB, azB, elB, fovB, {...base, push: settle, move: km, lead: 0, dur: land - start, ease: curve, ...o});
    const dir = {intent: sh.intent, move: mv, from: sA, to: sB, angle: sh.angle ?? def.angle, amount: a, start, land, curve};
    if (start - cut < 1 / 30) return {name: sh.name, why: `${sh.intent}: ${sh.why}`, dir, keys: [{...k1, at: cut}, {...k2, at: Math.max(start, cut + 1 / 30), dur: land - Math.max(start, cut + 1 / 30)}]};
    return {name: sh.name, why: `${sh.intent}: ${sh.why}`, dir, keys: [k1, k2]};
  });
}

/** the whip pans of the transition shots (move 'whip'): one WHIPS entry each, centred on the shot's land word (the cut to the next place) */
export const whipsOf = (shots: Shot[], words: [string, number, number][], side = 1): Whip[] =>
  shots.filter((s) => (s.move ?? INTENTS[s.intent]?.move) === 'whip').map((s) => ({t: timeOf(s.land, words), s: side}));

/** the cuts that dissolve (transition 'dissolve4' on the incoming shot): cut times in seconds, for tools/dissolve.py (DISSOLVES) */
export const dissolvesOf = (shots: Shot[], cuts: Record<string, number>): number[] =>
  shots.filter((s) => s.transition === 'dissolve4' && cuts[s.name] !== undefined && cuts[s.name] > 0).map((s) => cuts[s.name]);
