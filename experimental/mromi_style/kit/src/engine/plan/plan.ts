// ENGINE plan/plan: the plan files (plan/*.json) read at run time. A planned video's stage.ts, takes.ts, timeline.ts and set.tsx are thin
// wrappers around these functions (tools/plan_build.mjs writes them), so the plan is the only place a story is written down.
// Units: positions in kit units (the rig is about 1 m), place-local (the place's origin is added here); seat and h in REAL metres.
// Times: a word ref ("lantern", "key#2") or seconds, resolved against the voice's words (camera/direct timeOf).
import {timeOf, cutsOf, type Shot} from '../camera/direct';
export {cutsOf};
import {type PersonP, type ActName, seq, sitK} from '../chars/rig';
import {RS} from '../set/kit';
import {boxOf} from '../set/props';
import {PH_H} from '../set/ph_dims';
import {pathAt, type WorldPlan, type WObj} from '../set/world';
type V3 = [number, number, number];
type Ref = string | number;
type Words = [string, number, number][];
export type ActRow = {beat: string; who: string; emotion: string; energy: number; faces: [Ref, string][]; gaze: [Ref, string][];
  pose: [Ref, ActName][]; blocking: [Ref, string | [number, number]][]; contacts: {hand: 'left' | 'right' | 'both' | 'seat'; object: string; from: Ref; to: Ref}[]};
export type SceneRow = {id: string; place: string; time: string | [string, string]; [k: string]: unknown};

/** ground speed of the gait cycles at pace 1, kit units per second (measured from the rig's planted foot: tools/foot_slide.ts) */
export const GAIT_V: Partial<Record<ActName, number>> = {walk: 0.229, run: 0.484, carry: 0.149};
/** pace limits: outside them the stride looks wrong, so the plan must give the move more (or less) time */
export const PACE: [number, number] = [0.8, 2.2];
/** a person standing at an object stands this far in front of it (+z, the side the camera films from) */
export const STAND_OFF = 0.45;
/** a seated person's feet are this far in front of the seat centre (the SEAT gate needs the front edge: legs stay visible) */
export const SEAT_EDGE = 0.18;


/** the scene (plan/scenes.json row) on screen at time t */
export function sceneAtT(t: number, shots: Shot[], cuts: Record<string, number>, scenes: SceneRow[]): SceneRow {
  let cur = (shots as any[])[0];
  for (const s of shots as any[]) if (Math.round(cuts[s.name] * 30) <= Math.round(t * 30 + 1e-6)) cur = s;   // on the cut FRAME, as the camera cuts (clock SHOT_START): a place switch 0.4 frame late framed the old place
  const sc = scenes.find((q) => q.id === cur.scene); if (!sc) throw new Error(`plan: shot ${cur.name}: no scene "${cur.scene}" in scenes.json`);
  return sc;
}

/** world position (kit units, origin added) and object of an id in a place */
export function objectAt(w: WorldPlan, place: string, id: string): {p: V3; o: WObj} | null {
  const pl = w.places[place]; if (!pl) throw new Error(`plan: no place "${place}" in world.json`);
  const o = pl.objects.find((q) => q.id === id); if (!o) return null;
  return {p: [pl.origin[0] + o.p[0], o.p[1], pl.origin[1] + o.p[2]], o};
}
/** model height in kit units (h from the plan, else the measured mesh height) */
function hOf(o: WObj) { return (o.h ?? (o.model ? PH_H[o.model] : undefined) ?? 0.5) * RS; }

/** seats of every place, for the SEAT gate: objects with a seat height */
export function seatsOf(w: WorldPlan): Record<string, {p: V3; top: number; r: number; path?: WObj['path']}> {
  const out: Record<string, {p: V3; top: number; r: number; path?: WObj['path']}> = {};
  for (const [pid, pl] of Object.entries(w.places)) for (const o of pl.objects) if (o.seat) out[o.id] = {p: objectAt(w, pid, o.id)!.p, top: o.seat * RS, r: 0.2, ...(o.path ? {path: o.path} : {})};
  return out;
}
/** camera PROPS (centre, size) for prop:<id> shot subjects: every model object, from its height */
export function propsOf(w: WorldPlan): Record<string, [V3, V3]> {
  const out: Record<string, [V3, V3]> = {};
  for (const [pid, pl] of Object.entries(w.places)) for (const o of pl.objects) {
    const {p} = objectAt(w, pid, o.id)!, P = o.props ?? {};
    if (o.kind === 'model') { const h = hOf(o); out[o.id] = [[p[0], p[1] + h / 2, p[2]], [h * 0.8, h, h * 0.8]]; }
    else if (o.kit === 'Bx' && P.s) out[o.id] = [p, P.s];                                  // a box is centred on p
    else if (o.kit === 'Cyl') out[o.id] = [[p[0], p[1] + P.h / 2, p[2]], [2 * P.r, P.h, 2 * P.r]];
    else if (o.kit) { const b = boxOf(o.kit, p, {...P, ry: o.path ? pathAt(o, 0).ry : o.ry}); if (b) out[o.id] = b; }
  }
  return out;
}

type Track<T> = {t: number; v: T}[];
const at = <T>(tr: Track<T>, t: number): T | undefined => { let r: T | undefined; for (const k of tr) if (k.t <= t + 1e-6) r = k.v; return r; };
const sm = (x: number) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };

/** acting.json -> stage(f).people. Throws on a plan the rig cannot perform (a move too fast or too slow for a gait). */
export function planPeople(acting: ActRow[], words: Words, w: WorldPlan, shots: Shot[], scenes: SceneRow[]) {
  const cuts = cutsOf(shots, words), T = (r: Ref) => timeOf(r as any, words);
  const placeAtT = (t: number) => sceneAtT(t, shots, cuts, scenes).place;
  const seats = seatsOf(w);
  const cast = [...new Set(acting.map((a) => a.who))];
  const tracks = cast.map((who, i) => {
    const rows = acting.filter((a) => a.who === who), all = <K extends 'faces' | 'gaze' | 'pose' | 'blocking'>(k: K) =>
      rows.flatMap((r) => (r[k] as [Ref, any][]).map(([ref, v]) => ({t: T(ref), v}))).sort((a, b) => a.t - b.t);
    const pose = all('pose') as Track<ActName>, faces = all('faces') as Track<string>, gaze = all('gaze') as Track<string>;
    // blocking: each key = where the person is at that time; a move fills the whole gap to the next key (keys in two places: a jump at the cut)
    const block = (all('blocking') as Track<string | [number, number]>).map((k) => {
      const place = placeAtT(k.t);
      if (Array.isArray(k.v)) { const o = w.places[place].origin; return {t: k.t, p: [o[0] + k.v[0], 0, o[1] + k.v[1]] as V3, seat: undefined as string | undefined, place}; }
      const ob = objectAt(w, place, k.v); if (!ob) throw new Error(`plan: ${who} blocking "${k.v}" is not an object of place ${place}`);
      const seat = ob.o.seat ? k.v : undefined;
      const ry = seat ? ob.o.ry ?? 0 : 0, off = seat ? SEAT_EDGE : STAND_OFF;   // a seat's front edge turns with the chair
      return {t: k.t, p: [ob.p[0] + off * Math.sin(ry), 0, ob.p[2] + off * Math.cos(ry)] as V3, seat, place};
    });
    if (!block.length) throw new Error(`plan: ${who} has no blocking`);
    const moves = block.slice(1).map((b, j) => {
      const a = block[j], d = placeAtT(a.t) !== placeAtT(b.t) ? 0 : Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]), gait = (at(pose, (a.t + b.t) / 2) ?? 'walk');
      const g: ActName = gait === 'run' || gait === 'carry' ? gait : 'walk', pace = d / Math.max(1e-6, (b.t - a.t) * GAIT_V[g]!);
      if (d > 0.05 && (pace < PACE[0] || pace > PACE[1]))
        throw new Error(`plan: ${who} ${g}s ${d.toFixed(2)} kit units in ${(b.t - a.t).toFixed(2)} s (pace ${pace.toFixed(2)}, limits ${PACE}): move the blocking keys`);
      return {a, b, d, g, pace};
    });
    const contacts = rows.flatMap((r) => r.contacts).map((c) => ({...c, t0: T(c.from), t1: T(c.to)}));
    return {who, seed: 3 + 4 * i, pose, faces, gaze, block, moves, contacts};
  });
  const posAt = (tr: (typeof tracks)[number], t: number): V3 => {
    for (const m of tr.moves) if (t >= m.a.t && t < m.b.t && m.d > 0.05) { const k = (t - m.a.t) / (m.b.t - m.a.t); return [m.a.p[0] + (m.b.p[0] - m.a.p[0]) * k, 0, m.a.p[2] + (m.b.p[2] - m.a.p[2]) * k]; }
    return (at(tr.block.map((b) => ({t: b.t, v: b.p})), t) ?? tr.block[0].p);
  };
  const people = (f: number): PersonP[] => {
    const t = f / 30, P: PersonP[] = [];
    for (const tr of tracks) {
      if (t < tr.block[0].t - 1e-6) continue;   // not on stage yet
      // on stage only in the place of the latest blocking key: someone waiting in the shop is not drawn in the street outside it
      if (at(tr.block.map((b) => ({t: b.t, v: b.place})), t) !== placeAtT(t)) continue;
      const p = posAt(tr, t), mv = tr.moves.find((m) => t >= m.a.t && t < m.b.t && m.d > 0.05);
      // act: the pose track (frames since its key, so gestures pop in once); a move forces its gait
      const keys: [number, ActName][] = tr.pose.map((k) => [Math.round(k.t * 30), k.v]);
      if (!keys.length || keys[0][0] > 0) keys.unshift([0, 'idle']);
      for (let i = keys.length - 1; i > 0; i--) if (keys[i][1] === keys[i - 1][1]) keys.splice(i, 1);   // the same act again is not a new start (a sit would stand up and sit again)
      const c: PersonP = {who: tr.who as any, p, seed: tr.seed, ...seq(f, keys.map(([a, b]) => [a, b] as [number, ActName]))};
      c.expr = (at(tr.faces, t) ?? 'neutral') as any;
      if (mv) {
        const dx = mv.b.p[0] - mv.a.p[0], dz = mv.b.p[2] - mv.a.p[2];
        c.act = mv.g; c.pace = mv.pace; c.from = undefined; c.k = 1; c.lf = Math.round((t - mv.a.t) * 30);
        c.view = Math.abs(dx) >= Math.abs(dz) ? 'side' : 'front'; c.dir = dx >= 0 ? 1 : -1;
      } else c.view = 'front';
      c.talk = c.act === 'talk';
      // seated: on the seat the blocking named; k comes from the rig's sit_chair entry curve
      const sitKey = at(tr.block.map((b) => ({t: b.t, v: b.seat})), t);
      // a seat on a moving object (the driver of a car): ride the path, facing the way it heads
      const sob = sitKey ? objectAt(w, placeAtT(t), sitKey)?.o : undefined;
      if (sob?.path && sitKey) { const q = pathAt(sob, t), q0 = pathAt(sob, 0); c.p = [p[0] + q.x - q0.x, 0, p[2] + q.z - q0.z]; }
      if (c.act === 'sit_chair' && sitKey) {
        c.sit = {y: seats[sitKey].top, k: sitK(c.lf ?? 0), id: sitKey};
        // drawn side-on, facing the way the seat faces: a flat card seated facing the camera hides its bent legs behind the body and
        // reads as standing (first tea-bag review, s10). A seat turned toward the camera fails SEAT (SEATVIEW).
        const sry = objectAt(w, placeAtT(t), sitKey)?.o.ry ?? 0;
        if (Math.abs(Math.sin(sry)) > 0.5) { c.view = 'side'; c.dir = Math.sin(sry) >= 0 ? 1 : -1; }
      }
      // gaze: another person, 'cam', or an object of the current place
      const g = at(tr.gaze, t);
      if (g === 'cam') c.gaze = 'cam';
      else if (g) {
        const other = tracks.find((q) => q.who === g);
        if (other) { const q = posAt(other, t); c.gaze = [q[0], 0.9, q[2]]; }
        else { const ob = objectAt(w, placeAtT(t), g); if (!ob) throw new Error(`plan: ${tr.who} gaze "${g}" is neither a person nor an object of ${placeAtT(t)}`); c.gaze = [ob.p[0], ob.p[1] + hOf(ob.o) * 0.6, ob.p[2]]; }
      }
      // hand contacts: reach for the object over 6 frames from `from`, let go over 6 frames at `to`
      for (const k of tr.contacts) if (k.hand !== 'seat' && k.hand !== 'both' && t >= k.t0 && t < k.t1 + 0.2) {   // 'both' = a carry: the carry pose holds it, held() puts it on the hands
        const ob = objectAt(w, placeAtT(t), k.object); if (!ob) throw new Error(`plan: ${tr.who} contact "${k.object}" is not an object of ${placeAtT(t)}`);
        const wgt = sm((t - k.t0) / 0.2) * (1 - sm((t - k.t1) / 0.2));
        c.reach = {p: [ob.p[0], ob.p[1] + hOf(ob.o), ob.p[2]], k: wgt, hand: k.hand === 'left' ? 'L' : 'R', grip: 'fist' as any};
      }
      P.push(c);
    }
    return P;
  };
  /** carried objects (a 'both' contact): place-local positions of the objects that are lifted, carried or set down at frame f.
   *  The object rises from its rest spot to the carrier's chest over 0.2 s at `from`, rides there, and is set down on the floor in
   *  front of the carrier over 0.2 s at `to`. */
  const held = (f: number): Record<string, V3> => {
    const t = f / 30, out: Record<string, V3> = {};
    for (const tr of tracks) for (const k of tr.contacts) if (k.hand === 'both' && t >= k.t0) {
      const place = placeAtT(k.t0), o = w.places[place].origin, rest = objectAt(w, place, k.object);
      if (!rest) throw new Error(`plan: ${tr.who} carries "${k.object}": not an object of ${place}`);
      // the object sits on the carrier's hands as drawn (charPts): centre between the hands, bottom just under the lower hand.
      // A move forces the side view, so a camera beside the carrier gives the same hands the shot camera sees.
      const chest = (tt: number): V3 => { const fr = Math.round(tt * 30), me = people(fr).find((q) => q.who === tr.who)!;
        if (!HANDS) throw new Error('plan: carry needs the hands: camera.ts registers them (import the camera first)');
        const h = HANDS(me, fr), lo = Math.min(h.handL.y, h.handR.y);
        return [(h.handL.x + h.handR.x) / 2 - o[0], lo - CARRY_UNDER, (h.handL.z + h.handR.z) / 2 - o[1]]; };
      const R: V3 = [rest.p[0] - o[0], rest.p[1], rest.p[2] - o[1]], end = chest(k.t1), down: V3 = [end[0], 0, end[2]];
      const L = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
      out[k.object] = t < k.t1 ? L(R, chest(t), sm((t - k.t0) / 0.2)) : L(end, down, sm((t - k.t1) / 0.2));
    }
    return out;
  };
  return Object.assign(people, {held});
}
/** a carried object's bottom sits this far under the carrier's lower hand (kit units) */
export const CARRY_UNDER = 0.02;
type XYZ = {x: number; y: number; z: number};
let HANDS: ((p: PersonP, f: number) => {handL: XYZ; handR: XYZ}) | undefined;
/** camera.ts hands over charPts here (plan.ts cannot import the camera: camera -> takes -> plan would be a load cycle) */
export const setHands = (fn: typeof HANDS) => { HANDS = fn; };
