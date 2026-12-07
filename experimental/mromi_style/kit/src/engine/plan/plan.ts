// ENGINE plan/plan: the plan files (plan/*.json) read at run time. A planned video's stage.ts, takes.ts, timeline.ts and set.tsx are thin
// wrappers around these functions (tools/plan_build.mjs writes them), so the plan is the only place a story is written down.
// Units: positions in kit units (the rig is about 1 m), place-local (the place's origin is added here); seat and h in REAL metres.
// Times: a word ref ("lantern", "key#2") or seconds, resolved against the voice's words (camera/direct timeOf).
import {timeOf, type Shot} from '../camera/direct';
import {type PersonP, type ActName, seq} from '../chars/rig';
import {RS} from '../set/kit';
import {PH_H} from '../set/ph_dims';
import type {WorldPlan, WObj} from '../set/world';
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
export const SEAT_EDGE = 0.16;

/** cut time (s) of each shot: its cut_word, else its start */
export const cutsOf = (shots: Shot[], words: Words): Record<string, number> =>
  Object.fromEntries((shots as any[]).map((s, i) => [s.name, i === 0 ? 0 : timeOf(s.cut_word ?? s.start, words)]));

/** the scene (plan/scenes.json row) on screen at time t */
export function sceneAtT(t: number, shots: Shot[], cuts: Record<string, number>, scenes: SceneRow[]): SceneRow {
  let cur = (shots as any[])[0];
  for (const s of shots as any[]) if (cuts[s.name] <= t + 1e-6) cur = s;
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
const hOf = (o: WObj) => (o.h ?? (o.model ? PH_H[o.model] : undefined) ?? 0.5) * RS;

/** seats of every place, for the SEAT gate: objects with a seat height */
export function seatsOf(w: WorldPlan): Record<string, {p: V3; top: number; r: number}> {
  const out: Record<string, {p: V3; top: number; r: number}> = {};
  for (const [pid, pl] of Object.entries(w.places)) for (const o of pl.objects) if (o.seat) out[o.id] = {p: objectAt(w, pid, o.id)!.p, top: o.seat * RS, r: 0.18};
  return out;
}
/** camera PROPS (centre, size) for prop:<id> shot subjects: every model object, from its height */
export function propsOf(w: WorldPlan): Record<string, [V3, V3]> {
  const out: Record<string, [V3, V3]> = {};
  for (const [pid, pl] of Object.entries(w.places)) for (const o of pl.objects) if (o.kind === 'model') {
    const {p} = objectAt(w, pid, o.id)!, h = hOf(o); out[o.id] = [[p[0], p[1] + h / 2, p[2]], [h * 0.8, h, h * 0.8]];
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
    // blocking: each key = where the person is at that time; a move fills the whole gap to the next key
    const block = (all('blocking') as Track<string | [number, number]>).map((k) => {
      const place = placeAtT(k.t);
      if (Array.isArray(k.v)) { const o = w.places[place].origin; return {t: k.t, p: [o[0] + k.v[0], 0, o[1] + k.v[1]] as V3, seat: undefined as string | undefined}; }
      const ob = objectAt(w, place, k.v); if (!ob) throw new Error(`plan: ${who} blocking "${k.v}" is not an object of place ${place}`);
      const seat = ob.o.seat ? k.v : undefined;
      return {t: k.t, p: [ob.p[0], 0, ob.p[2] + (seat ? SEAT_EDGE : STAND_OFF)] as V3, seat};
    });
    if (!block.length) throw new Error(`plan: ${who} has no blocking`);
    const moves = block.slice(1).map((b, j) => {
      const a = block[j], d = Math.hypot(b.p[0] - a.p[0], b.p[2] - a.p[2]), gait = (at(pose, (a.t + b.t) / 2) ?? 'walk');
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
  return (f: number): PersonP[] => {
    const t = f / 30, P: PersonP[] = [];
    for (const tr of tracks) {
      if (t < tr.block[0].t - 1e-6) continue;   // not on stage yet
      const p = posAt(tr, t), mv = tr.moves.find((m) => t >= m.a.t && t < m.b.t && m.d > 0.05);
      // act: the pose track (frames since its key, so gestures pop in once); a move forces its gait
      const keys: [number, ActName][] = tr.pose.map((k) => [Math.round(k.t * 30), k.v]);
      if (!keys.length || keys[0][0] > 0) keys.unshift([0, 'idle']);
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
      if (c.act === 'sit_chair' && sitKey) c.sit = {y: seats[sitKey].top, id: sitKey};
      // gaze: another person, 'cam', or an object of the current place
      const g = at(tr.gaze, t);
      if (g === 'cam') c.gaze = 'cam';
      else if (g) {
        const other = tracks.find((q) => q.who === g);
        if (other) { const q = posAt(other, t); c.gaze = [q[0], 0.9, q[2]]; }
        else { const ob = objectAt(w, placeAtT(t), g); if (!ob) throw new Error(`plan: ${tr.who} gaze "${g}" is neither a person nor an object of ${placeAtT(t)}`); c.gaze = [ob.p[0], ob.p[1] + hOf(ob.o) * 0.6, ob.p[2]]; }
      }
      // hand contacts: reach for the object over 6 frames from `from`, let go over 6 frames at `to`
      for (const k of tr.contacts) if (k.hand !== 'seat' && t >= k.t0 && t < k.t1 + 0.2) {
        const ob = objectAt(w, placeAtT(t), k.object); if (!ob) throw new Error(`plan: ${tr.who} contact "${k.object}" is not an object of ${placeAtT(t)}`);
        const wgt = sm((t - k.t0) / 0.2) * (1 - sm((t - k.t1) / 0.2));
        c.reach = {p: [ob.p[0], ob.p[1] + hOf(ob.o), ob.p[2]], k: wgt, hand: k.hand === 'left' ? 'L' : 'R', grip: 'fist' as any};   // shortcut: 'both' reaches with the right hand only
      }
      P.push(c);
    }
    return P;
  };
}
