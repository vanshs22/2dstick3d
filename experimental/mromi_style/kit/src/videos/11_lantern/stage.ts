// "The Lantern": staging as a pure function of the story frame (continuity across cuts is automatic: no per-shot positions).
// Mira (woman) walks in from screen right, sits on stump A, picks the lantern off the crate with her LEFT hand, lights it.
// Her brother (goldman) walks in from screen left, speaks, sits on stump B.
import {TOTAL, shotAt} from '../../engine/core/clock';
import {PersonP, seq} from '../../engine/chars/rig';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
import {ITEMS, SEATS, SEAT_EDGE, LANTERN_REST, LANTERN_H, type V3} from './place';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
export const X0 = [0];
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (t: number) => { t = cl(t); return t * t * (3 - 2 * t); };
const ramp = (t: number, a: number, b: number) => sm((t - a) / (b - a));
const L3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
// ---- beats (seconds, from the aligned words: "sat" 5.22, "lantern" 12.52, "picked" 15.88, "key" 17.48, "Light" 18.52, "footsteps" 21.28, "Thought" 23.98)
export const B = {mArrive: 4.55, sitA: [4.95, 5.5], reach: [15.75, 16.2], lift: [16.2, 16.8], key: [17.05, 17.6], light: 18.5,
  bIn: 20.85, bArrive: 23.35, talk: [23.95, 25.35], sitB: [25.7, 26.25]};
export const GRAB_F = Math.round(B.reach[1] * 30);                    // first frame the lantern is in the hand
const sA = SEATS.stumpA, sB = SEATS.stumpB;
const M_WALK0: V3 = [3.9, 0, 9.3], M_STAND: V3 = [sA.p[0], 0, 9.3], M_SEAT: V3 = [sA.p[0], 0, sA.p[2] + SEAT_EDGE];
const G_WALK0: V3 = [-6.2, 0, 9.95], G_STAND: V3 = [sB.p[0], 0, 9.95], G_SEAT: V3 = [sB.p[0], 0, sB.p[2] + SEAT_EDGE];
/** handle top of the resting lantern = the grab point */
export const HANDLE: V3 = [LANTERN_REST[0], LANTERN_REST[1] + LANTERN_H - 0.02, LANTERN_REST[2]];
/** where Mira holds it after the lift (world, left of her lap, slightly toward camera) */
const HOLD: V3 = [M_SEAT[0] - 0.24, 0.68, M_SEAT[2] + 0.1];
export const lanternLit = (t: number) => ramp(t, B.light, B.light + 0.3);
export function stage(f: number): Stage {
  const t = f / 30, P: PersonP[] = [];
  // ---- Mira
  {
    const sitK = ramp(t, B.sitA[0], B.sitA[1]), walking = t < B.mArrive;
    const p: V3 = walking ? L3(M_WALK0, M_STAND, t / B.mArrive) : L3(M_STAND, M_SEAT, sitK);
    const m: PersonP = {who: 'woman', p, seed: 3, ...seq(f, [[0, 'walk', 'tired'], [Math.round(B.mArrive * 30), 'idle', 'tired'], [Math.round(6.2 * 30), 'idle', 'neutral'], [Math.round(12.4 * 30), 'idle', 'happy'],
      [Math.round(18.55 * 30), 'idle', 'surprised'], [Math.round(19.4 * 30), 'idle', 'happy'], [Math.round(21.3 * 30), 'idle', 'surprised'], [Math.round(23.0 * 30), 'idle', 'grin']])};
    if (walking) { m.dir = -1; m.pace = 1.55; m.view = 'side'; } else m.view = 'front';
    if (t >= B.sitA[0]) m.sit = {y: sA.top, k: sitK, id: 'stumpA'};
    // reach -> grab -> lift -> hold (+ a small wrist turn on "key")
    if (t >= B.reach[0]) {
      const kr = ramp(t, B.reach[0], B.reach[1]), kl = ramp(t, B.lift[0], B.lift[1]), jig = t > B.key[0] && t < B.key[1] ? 0.012 * Math.sin((t - B.key[0]) * 30) : 0;
      const tgt = L3(HANDLE, HOLD, kl); m.reach = {p: [tgt[0] + jig, tgt[1], tgt[2]], k: kr, hand: 'L', grip: 'fist'};
    }
    // gaze: the trees (s3), the lantern (s4-s7), her brother (from the footsteps)
    if (t >= 7.9 && t < 10.6) m.gaze = [-3, 3, 3];
    else if (t >= 10.9 && t < 21.3) m.gaze = t < B.reach[1] ? HANDLE : HOLD;
    if (t >= 21.3) m.gaze = t < B.bArrive ? [Math.min(-2.6, -6.2 + (t - B.bIn) * 1.4), 1, 9.95] : [G_STAND[0], 1, G_STAND[2]];
    P.push(m);
  }
  // ---- brother
  if (t >= B.bIn) {
    const sitK = ramp(t, B.sitB[0], B.sitB[1]), walking = t < B.bArrive;
    const p: V3 = walking ? L3(G_WALK0, G_STAND, (t - B.bIn) / (B.bArrive - B.bIn)) : L3(G_STAND, G_SEAT, sitK);
    const lf = f - Math.round(B.bIn * 30);
    const g: PersonP = {who: 'goldman', p, seed: 7, ...seq(lf, [[0, 'walk', 'smirk'], [Math.round((B.bArrive - B.bIn) * 30), 'idle', 'smirk'],
      [Math.round((B.talk[0] - B.bIn) * 30), 'talk', 'smirk'], [Math.round((B.talk[1] - B.bIn) * 30), 'idle', 'grin']])};
    if (walking) { g.dir = 1; g.pace = 1.5; g.view = 'side'; } else g.view = 'front';
    g.talk = t >= B.talk[0] && t < B.talk[1];
    if (t >= B.sitB[0]) g.sit = {y: sB.top, k: sitK, id: 'stumpB'};
    g.gaze = [M_SEAT[0], 0.8, M_SEAT[2]];
    P.push(g);
  }
  return {people: P, carts: [], extra: [], cars: [], meters: [], things: {}, clock: 19, nStoryCars: 0};
}
/** the lantern: on the crate until GRAB_F, then in Mira's left hand (the set places it at charPts().handL) */
export const lanternHeld = (f: number) => f >= GRAB_F;
export {ITEMS};
