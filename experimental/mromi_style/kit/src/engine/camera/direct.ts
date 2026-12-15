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
/** shot type: ots and insert have their own solver (see LENS.md); wide / two / single / pov only set defaults (wide, pov: 24 mm) */
export type ShotType = 'ots' | 'two' | 'single' | 'insert' | 'pov' | 'wide';
/** focus pull: at at_word / at_s the focus travels to `to` (metres, or a subject id) in `dur` seconds */
export type Pull = {to: number | string; at_word?: When; at_s?: number; dur: number};
/** a word ("lantern", "the#2" = 2nd occurrence, case-insensitive) or seconds */
export type When = string | number;
export type Shot = {
  name: string; scene?: string; intent: Intent; sub: string; from: Size; to?: Size; angle?: Angle; side?: number; lens?: Lens;
  move?: Move2; start: When; land: When; hold?: number; curve?: Curve; amount?: number; roll?: number; shift?: number; fg?: string; why: string;
  transition?: 'cut' | 'dissolve4' | 'whip'; cut_word?: When;
  focal?: number; fstop?: number; focus?: number | string; pull?: Pull; rig?: 'handheld'; type?: ShotType;   // physical lens, handheld, shot type (LENS.md)
};
/** what a take key carries beyond Setup (camera.ts reads it as `(setup as SetupX).lx`): pull is resolved to absolute seconds */
export type LensX = {fstop: number; focus?: number | string; pull?: {to: number | string; t0: number; dur: number}; rig?: 'handheld'; ots?: {fg: string; side: 1 | -1; clear: number}};
export type SetupX = Setup & {lx?: LensX};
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
// ---- physical lens. Frame is 9:16 portrait = a Super35 body (24.9 x 18.7 mm sensor) turned on its side: the 24.9 mm long side is the
// VERTICAL axis (three's fov is vertical), the width is cropped to 9:16. 24 mm -> 54.8 deg, 35 mm -> 39.2 deg (the old wide 56 / normal 40).
const D2R = Math.PI / 180;
export const SENSOR_H = 24.9, FOCALS = [18, 24, 35, 50, 85, 100], RS = 0.6;   // RS: kit units per real metre (= set/kit.tsx RS)
export const LENS_MM: Record<Lens, number> = {wide: 24, normal: 35, long: 85, macro: 100};
export const fovOf = (mm: number) => 2 * Math.atan(SENSOR_H / (2 * mm)) / D2R;
export const focalOf = (fov: number) => SENSOR_H / (2 * Math.tan(fov * D2R / 2));
export const LENS_FOV = Object.fromEntries(Object.entries(LENS_MM).map(([k, mm]) => [k, fovOf(mm)])) as Record<Lens, number>;
/** thin lens: blur-disc RADIUS (px at 1080x1920) of things at infinity, focused at `focusKit` (kit units): c = f^2 / (N (s - f)) on the sensor, 1920 px = 24.9 mm */
export const cInfPx = (focalMm: number, fstop: number, focusKit: number) => { const s = Math.max(focusKit / RS * 1000, focalMm * 1.05); return 0.5 * focalMm * focalMm / (fstop * (s - focalMm)) * 1920 / SENSOR_H; };
/** type -> defaults: ots = long lens (the camera sits behind the near shoulder), insert = 100 mm macro */
const TYPE_DEF: Record<ShotType, {focal?: number; angle?: Angle}> = {ots: {focal: 85, angle: 'ots'}, insert: {focal: 100}, wide: {focal: 24}, pov: {focal: 24}, two: {}, single: {}};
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
    const ty = sh.type, td = ty ? TYPE_DEF[ty] : undefined;
    if (ty && !td) throw new Error(`direct: shot ${sh.name}: unknown type "${ty}"`);
    if (ty === 'ots' && !sh.fg) throw new Error(`direct: shot ${sh.name}: type ots needs fg (the id of the near person whose shoulder frames the shot)`);
    if (ty === 'insert' && !/(^|\+)prop:/.test(sh.sub)) throw new Error(`direct: shot ${sh.name}: type insert needs a prop: subject`);
    const focal = sh.focal ?? td?.focal ?? LENS_MM[sh.lens ?? def.lens], fstop = sh.fstop ?? 8;   // references: deep focus in 139 of 164 shots (P181)
    if (!FOCALS.includes(focal)) throw new Error(`direct: shot ${sh.name}: focal ${focal} mm not one of ${FOCALS.join(', ')}`);
    if (!(fstop >= 1 && fstop <= 22)) throw new Error(`direct: shot ${sh.name}: fstop ${fstop} outside 1-22`);
    if (sh.roll !== undefined && !(Math.abs(sh.roll) <= 12 && ['tension', 'shock', 'awe'].includes(sh.intent))) throw new Error(`direct: shot ${sh.name}: roll ${sh.roll} deg: a Dutch tilt is at most 12 degrees and only for intent tension, shock or awe (comedy or unease)`);
    if (sh.shift !== undefined && !(Math.abs(sh.shift) <= 0.3)) throw new Error(`direct: shot ${sh.name}: shift ${sh.shift} outside -0.3..0.3`);
    if (sh.rig !== undefined && sh.rig !== 'handheld') throw new Error(`direct: shot ${sh.name}: unknown rig "${sh.rig}"`);
    const el0 = ANGLE_EL[sh.angle ?? td?.angle ?? def.angle], fov0 = fovOf(focal), az0 = sh.side ?? 20;
    const pl = sh.pull, lx: LensX = {fstop, focus: sh.focus, rig: sh.rig, pull: pl && {to: pl.to, t0: pl.at_s ?? (pl.at_word !== undefined ? timeOf(pl.at_word, words) : NaN), dur: pl.dur},
      ots: ty === 'ots' ? {fg: sh.fg!, side: sh.side !== undefined && sh.side < 0 ? -1 : 1, clear: 0.45} : undefined};
    if (lx.pull && !(lx.pull.t0 >= 0 && lx.pull.dur > 0)) throw new Error(`direct: shot ${sh.name}: pull needs at_word or at_s, and dur > 0`);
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
    const base = {arc: 0, push: 1, ...(sh.roll ? {roll: sh.roll} : {}), ...(sh.shift ? {sy: sh.shift} : {})} as const;   // shift: the subject's framing rectangle moves down (+) or up (-) in the frame, in frame heights   // Dutch tilt: the same roll on both keys
    const k1 = K(cut, sh.sub.split('+'), sA, azA, elA, fovA, {...base, ...(syA ? {sy: syA} : {}), why: sh.why, lx} as Partial<Setup>);
    // after landing: a slow creep until the next cut (never a dead frame; none after a snap). Sized for ~0.25 % of the subject distance
    // per frame over the key's span (start .. next cut), above the STILL gate's 0.15 %; engine push creep = (push - 1) * 2.5 over the span.
    const span = ((next ?? land + 1.5) - start) * 30, cr = Math.min(0.08, 0.0025 * span / 2.5), settle = curve === 'snap' ? 1 : mv === 'pull' ? 1 - cr / 3 : 1 + cr;   // a pull keeps easing out, slower (a creep back in reversed the move: ONEMOVE; a full-size creep out never landed: LANDING)
    if (curve === 'snap') o.smooth = 0;   // operator smoothing would smear a 4-8 frame snap past its word
    const k2 = K(start, sh.sub.split('+'), sB, azB, elB, fovB, {...base, push: settle, move: km, lead: 0, dur: land - start, ease: curve, ...o, lx} as Partial<Setup>);
    const dir = {intent: sh.intent, move: mv, from: sA, to: sB, angle: sh.angle ?? def.angle, amount: a, start, land, curve};
    if (start - cut < 1 / 30) return {name: sh.name, why: `${sh.intent}: ${sh.why}`, dir, keys: [{...k1, at: cut}, {...k2, at: Math.max(start, cut + 1 / 30), dur: land - Math.max(start, cut + 1 / 30)}]};
    return {name: sh.name, why: `${sh.intent}: ${sh.why}`, dir, keys: [k1, k2]};
  });
}

/** the whip pans of the transition shots (move 'whip'): one WHIPS entry each, centred on the shot's land word (the cut to the next place) */
export const whipsOf = (shots: Shot[], words: [string, number, number][], side = 1): Whip[] =>
  shots.filter((s) => (s.move ?? INTENTS[s.intent]?.move) === 'whip').map((s) => ({t: timeOf(s.land, words), s: side}));

/** the cuts that dissolve (transition 'dissolve4' on the incoming shot, or story.json `joins` when the shot names none): cut times in seconds, for tools/dissolve.py (DISSOLVES).
 *  References: 113 of 154 joins are ~6-frame dissolves, so a plan's default join is dissolve4 (plan_build passes story.joins); `transition: 'cut'` opts a shot out (shock, hard reveal). */
export const dissolvesOf = (shots: Shot[], cuts: Record<string, number>, join: 'cut' | 'dissolve4' = 'cut'): number[] =>
  shots.filter((s) => (s.transition ?? join) === 'dissolve4' && cuts[s.name] !== undefined && cuts[s.name] > 0).map((s) => cuts[s.name]);
