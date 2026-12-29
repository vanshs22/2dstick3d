// Cut-out character RIG + frame-driven animation library (deterministic: everything is a pure function of the frame).
// Hierarchy:  root(yaw to camera, flip, squash) > hips(ground-solved) > legs(thigh>shin>foot)
//                                               > torso(lean/tilt) > body, arms(upper>fore>hand>prop), neck>head>face/hat
// Limbs use an ink layer + fill layer per segment (all inks below all fills) so joints read as one continuous stroke.
import React from 'react';
import * as THREE from 'three';
import {CART_K, SK, LOOKS, FACE, Who, View, Expr, Vis, HandK, EXPR, PartTex, InkFill, limbTex, handTex, fingersTex, HEAD, TALL, footTex, bodyTex, headTex, hatTex, eyesTex, browsTex, mouthTex, accTex, basketTex, sweatTex} from './charparts';
import {mouthAt, type Vis8} from './visemes';
import {springFor, springStep, ANTICIP, OVERSHOOT, SETTLE, type SpringP} from './spring';
import {cardMaterial} from './cardLight';
import {Mdl} from '../set/kit';
import {secAngles, rootTrack, hairTex, hairIsLock, hairHides, tailTex, hasTails, tailPos, tieTex, tiePatchTex, hasTie, tiePos} from './secondary';

type V3 = [number, number, number];
export type ActName = 'idle' | 'walk' | 'talk' | 'push' | 'point' | 'cross' | 'flex' | 'shrug' | 'slump' | 'bounce' | 'cheer' | 'tired' | 'tiredWalk'
  | 'wink' | 'lookSide' | 'think' | 'present' | 'proud' | 'eureka' | 'pull' | 'wave'
  | 'dig' | 'run' | 'kneel' | 'crouch' | 'carry' | 'lean' | 'sit_chair' | 'sit_ground' | 'step_up' | 'sit_desk' | 'sit_lean_back' | 'sit_side' | 'lying_in_bed' | 'idle_smug' | 'stack_casual' | 'lazy_toss' | 'classic_shrug' | 'point_explain' | 'lean_peer' | 'shocked_jump';
/** the acts that sit on a seat (PersonP.sit): the legs and hips come from applySit, the act shapes the upper body */
export const SIT_ACTS: ActName[] = ['sit_chair', 'sit_desk', 'sit_lean_back', 'sit_side'];
export type PersonP = {
  who: Who; p: V3; act?: ActName; expr?: Expr;
  from?: {act: ActName; expr?: Expr}; k?: number;     // cross-fade from a previous action (k: 0 = from, 1 = act)
  lf?: number;                                         // frames since `act` started (pop-in gestures)
  talk?: boolean; talkW?: number; view?: View | 'auto'; dir?: 1 | -1; look?: number; turn?: number; pace?: number; seed?: number;
  basket?: boolean; sweat?: boolean; pointUp?: boolean;
  /** acting on top of the act (studio/motion.py, frame by frame): head tilt, torso lean, squash (1 = none, width keeps the volume), a blink of the director's choosing */
  hd?: number; lean?: number; sq?: number; blink?: boolean;
  /** three-quarter head: the front head with its features turned toward the way he faces, on whatever body view */
  head3q?: boolean;
  /** seated. `true` = legacy chair (hip 0.5 m). Object form: y = seat TOP in world metres (measured from the seat mesh),
   *  k = stand->sit blend 0..1 (animate it over ~15 frames: hips lower, knees bend, torso leans forward then settles),
   *  id = the seat's name in the story's SEATS table (the SEAT gate checks hips on that seat, feet on the floor). */
  sit?: boolean | {y: number; k?: number; id?: string};
  /** REACH / HOLD: the right hand goes to world point p (2-bone IK, same plane projection as the cart grip). k = weight 0..1.
   *  Use it to touch, pick up and hold props; the prop itself is placed at charPts().handR by the set (it follows the hand exactly). */
  reach?: {p: V3; k?: number; hand?: 'R' | 'L'; grip?: HandK; ref?: V3};   // ref: as in reach2
  /** REACH2: both hands on two grip points of one object (world points pA, pB; which hand takes which is assignGrips: the point further
   *  right on screen goes to the right hand). Same solver as `reach` per hand, elbows kept open (interior angle >= ELBOW_MIN). */
  reach2?: {pA: V3; pB: V3; k?: number; grip?: HandK; ref?: {pA: V3; pB: V3}};   // ref: the grips in the shot's staged pose. Which hand takes which, and which way each elbow bends, are decided there once: decided again on every frame, an elbow flips over in the middle of a swing
  /** background extra (culled far from camera) / sitting inside a car (checker: exempt from person-car overlap) */
  bg?: boolean; inCar?: boolean;
  /** cart held with both hands: world cart centre p, yaw ry (handle at local x=-0.3), scale sc, id = index in carts[], k = grip weight 0..1 */
  hold?: {p: V3; ry: number; sc?: number; id?: number; k?: number};
  /** FACES: gaze target - a world point (scene partner's position / prop) or 'cam' (addressing the viewer). Drives pupils, a 3/4 face
   *  turn (features slide 10-20 % HW toward it) and a head roll. Explicit `look` / `turn` still win. */
  gaze?: V3 | 'cam';
};
/** pick the action for a local frame from a list of [startFrame, act, expr]; cross-fades over `fade` frames */
export function seq(lf: number, list: [number, ActName, Expr?][], fade = 6): Pick<PersonP, 'act' | 'expr' | 'from' | 'k' | 'lf'> {
  let i = 0; while (i + 1 < list.length && list[i + 1][0] <= lf) i++;
  const [a, act, expr] = list[i], prev = i > 0 ? list[i - 1] : null;
  return {act, expr, lf: lf - a, from: prev ? {act: prev[1], expr: prev[2]} : undefined, k: prev ? cl((lf - a) / fade) : 1};
}

// ---------- math ----------
const TAU = Math.PI * 2;
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const sm = (t: number) => { t = cl(t); return t * t * (3 - 2 * t); };
const backOut = (t: number) => { t = cl(t); const c = 1.9; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); };
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const pos = (x: number) => Math.max(0, x);
/** 2-bone IK in the limb's "+x side" frame. Returns [upper rotation, elbow rotation]; bend +1 = elbow on the CCW side */
function ik(tx: number, ty: number, sx: number, sy: number, L1: number, L2: number, bend: 1 | -1): [number, number] {
  const dx = tx - sx, dy = ty - sy, d = cl(Math.hypot(dx, dy), Math.abs(L1 - L2) + 1e-3, L1 + L2 - 1e-3);
  const base = Math.atan2(dx, -dy);
  const A = Math.acos(cl((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const B = Math.acos(cl((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1));
  return [base + bend * A, -bend * (Math.PI - B)];
}

// ---------- pose ----------
type Arm = [number, number, number];          // shoulder, elbow, wrist. front/back: + = outward/upward (mirrored per side); side: + = forward
type Leg = [number, number, number, number];  // hip, knee, ankle, lift (front-view foreshortening 0..1)
export type Pose = {
  x: number; y: number; sq: number; lean: number; tilt: number; tsy: number; sh: number;
  hd: number; hy: number; turn: number; look: number; lookY: number; brow: number; hat: number;
  aL: Arm; aR: Arm; lL: Leg; lR: Leg; stL: number; stR: number; hL: HandK; hR: HandK;
  expr: Expr; vis: Vis8; ms?: [number, number]; blink: boolean; sweat: number; swing: number;
};
const NUM: (keyof Pose)[] = ['x', 'y', 'sq', 'lean', 'tilt', 'tsy', 'sh', 'hd', 'hy', 'turn', 'look', 'lookY', 'brow', 'hat', 'stL', 'stR', 'sweat', 'swing'];
const base = (): Pose => ({x: 0, y: 0, sq: 1, lean: 0, tilt: 0, tsy: 1, sh: 0, hd: 0, hy: 0, turn: 0, look: 0, lookY: 0, brow: 0, hat: 0,
  aL: [0.08, 0.06, 0], aR: [0.08, 0.06, 0], lL: [0.03, 0, 0, 0], lR: [0.03, 0, 0, 0], stL: 1, stR: 1, hL: 'fist', hR: 'fist', expr: 'neutral', vis: 'R', blink: false, sweat: 0, swing: 0});
function blend(a: Pose, b: Pose, k: number): Pose {
  const o = {...(k < 0.5 ? a : b)} as Pose;
  for (const n of NUM) (o as any)[n] = lerp(a[n] as number, b[n] as number, k);
  const la = <T extends number[]>(x: T, y: T) => x.map((v, i) => lerp(v, y[i], k)) as T;
  o.aL = la(a.aL, b.aL); o.aR = la(a.aR, b.aR); o.lL = la(a.lL, b.lL); o.lR = la(a.lR, b.lR);
  return o;
}

type Ctx = {f: number; t: number; lf: number; s: number; view: View; pace: number; dir: number; pointUp: boolean; scale: number};
const blinkAt = (f: number, s: number) => {
  const per = 78 + Math.floor(hash(s * 3.1) * 64), ph = (f + Math.floor(hash(s + 9) * per)) % per, cyc = Math.floor((f + Math.floor(hash(s + 9) * per)) / per);
  return ph < 3 || (hash(cyc * 1.7 + s) > 0.65 && ph >= 6 && ph < 8);
};
// hands-to-target helpers (front view, torso frame relative to hips)
const armIK = (tx: number, ty: number, bend: 1 | -1, side: View = 'front'): Arm => {
  const sx = side === 'side' ? 0.02 : SK.SX; const [a, b] = ik(tx, ty, sx, SK.SY, SK.UA, SK.FA, bend); return [a, b, 0];
};
const HIP_HAND: Arm = armIK(0.2, 0.03, 1);

function legSide(ph: number, amp: number, knee = 0.9): Leg {
  const th = amp * Math.sin(ph), sw = pos(Math.cos(ph));
  return [th, -(0.05 + knee * sw * sw), -0.45 * pos(-Math.sin(ph)) * pos(Math.cos(ph) + 0.2), 0];
}
const legFront = (ph: number, lift = 0.3): Leg => [0.035, 0, 0, lift * Math.pow(pos(Math.cos(ph)), 2)];

function idle(c: Ctx): Pose {
  const p = base(), t = c.t, s = c.s;
  const br = Math.sin((TAU * t) / 3.3 + s), ws = Math.sin((TAU * t) / 6.4 + s * 2.3);
  p.tsy = 1 + 0.014 * br; p.sh = 0.005 * br; p.hy = 0.004 * br;
  p.x = 0.01 * ws; p.tilt = -0.02 * ws; p.hd = 0.03 * Math.sin((TAU * t) / 4.7 + s * 1.7) + 0.02 * ws;
  // Calm on purpose: a standing person breathes (3.3 s), shifts weight (6.4 s) and glances. No per-frame jitter and no sway faster than that: on a smooth 30 fps film it reads as shaking (tools/shake.py fails it).
  const la = Math.sin((TAU * t) / 3.3 + s - 0.7);           // arms follow the breath with a lag
  p.aL = [0.09 + 0.02 * la, 0.08 + 0.02 * la, 0]; p.aR = [0.09 + 0.02 * la, 0.08 + 0.02 * la, 0];
  p.lL = [0.035, 0, 0, 0.035 * pos(ws)]; p.lR = [0.035, 0, 0, 0.035 * pos(-ws)];
  if (c.view === 'side') { p.lL = [0.06, -0.06, 0, 0]; p.lR = [-0.05 + 0.02 * ws, -0.04, 0, 0]; p.aL = [-0.08, 0.15, 0]; p.aR = [0.06 + 0.02 * la, 0.18, 0]; }
  const gf = c.f + s * 40, g = Math.floor(gf / 70), glance = (g: number) => (hash(g + s) - 0.5) * 0.8 * (hash(g * 3 + s) > 0.5 ? 1 : 0); p.look = lerp(glance(g - 1), glance(g), sm((gf - g * 70) / 8));   // occasional glances, the eyes take 8 frames
  p.blink = blinkAt(c.f, s);
  return p;
}
function walk(c: Ctx, amp = 1, pace = c.pace): Pose {
  const p = idle(c), ph = TAU * pace * c.t + c.s * 2;
  p.look = 0;
  if (c.view === 'side') {
    p.lR = legSide(ph, 0.44 * amp); p.lL = legSide(ph + Math.PI, 0.44 * amp);
    p.aR = [-0.55 * amp * Math.sin(ph - 0.3), 0.18 + 0.45 * pos(-Math.sin(ph - 0.7)), 0];
    p.aL = [0.55 * amp * Math.sin(ph - 0.3), 0.18 + 0.45 * pos(Math.sin(ph - 0.7)), 0];
    p.lean = 0.06 * amp; p.hd = -0.035 * Math.sin(2 * ph - 0.9);
  } else {
    p.lR = legFront(ph, 0.3 * amp); p.lL = legFront(ph + Math.PI, 0.3 * amp);
    p.x = 0.018 * Math.sin(ph); p.tilt = -0.035 * Math.sin(ph);
    p.aR = [0.12 + 0.07 * Math.sin(ph - 0.3), 0.22 + 0.18 * Math.sin(ph + 0.2), 0]; p.aL = [0.12 - 0.07 * Math.sin(ph - 0.3), 0.22 - 0.18 * Math.sin(ph + 0.2), 0];
    p.hd = 0.045 * Math.sin(ph - 0.6);
  }
  p.y = 0.014 * amp * pos(Math.cos(2 * ph));           // spring at the passing position
  p.hat = 0.012 * Math.sin(2 * ph - 1.5);             // hat lags the head bob (follow-through)
  p.hy = -0.006 * Math.cos(2 * ph - 0.8);
  p.tsy = 1 + 0.018 * Math.cos(2 * ph + 0.4);
  return p;
}
/** DIG: one shovel stroke = DIG_T seconds, a closed loop through six keys (ready, plant, push, lever, lift, toss) as a periodic Catmull-Rom spline, so the blade and both hands
 *  move continuously (no rest between strokes). Coordinates: card plane, x forward, y up, relative to the hips; `hip` = hip height above the floor (the blade tip is planted ON
 *  the floor). The pose (arms) and the shovel drawn in the hands both read this, so the hands stay on the shaft. */
export const DIG_T = 1.2, DIG_L = 0.9;
const DK: [number, number, number][] = [[0.5, 0.22, 0.55], [0.4, 0, 0.22], [0.38, 0, 0.18], [0.55, 0.15, 0.6], [0.66, 0.3, 0.85], [0.74, 0.4, 1.1]];   // blade tip x, tip height above the floor, shaft angle from vertical (blade forward)
export function digKin(t: number, hip: number) {
  const u = ((t / DIG_T) % 1 + 1) % 1, n = DK.length, i = Math.floor(u * n), f = u * n - i, g = (k: number) => DK[(k + n) % n];
  const q = [0, 1, 2].map((d) => { const p0 = g(i - 1)[d], p1 = g(i)[d], p2 = g(i + 1)[d], p3 = g(i + 2)[d]; return 0.5 * (2 * p1 + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f * f * f); });
  const th = q[2], dir: [number, number] = [Math.sin(th), -Math.cos(th)], tip: [number, number] = [q[0], -hip + Math.max(0, q[1])], T: [number, number] = [tip[0] - dir[0] * DIG_L, tip[1] - dir[1] * DIG_L];
  return {u, th, dir, tip, T, R: [T[0] + dir[0] * 0.08, T[1] + dir[1] * 0.08] as [number, number], Lh: [T[0] + dir[0] * 0.3, T[1] + dir[1] * 0.3] as [number, number]};
}
const ACTS: Record<ActName, (c: Ctx) => Pose> = {
  idle,
  lying_in_bed: (c) => idle(c),   // drawn by the lying branch of Person: head on a pillow and two hands on the fold, no body
  idle_smug: (c) => { const p = idle(c); p.hd = 0.09; p.sh = 0.012; p.aL = [0.1, 0.12, 0]; p.aR = [0.62, 1.9, 0.2]; return p; },   // a hand on the hip
  stack_casual: (c) => { const p = idle(c); p.hd = 0.1; p.tilt = -0.03; p.aL = [2.3, 0.3, 0]; p.aR = [0.55, 1.75, 0.2]; p.hL = 'fist'; return p; },   // one arm lazily up and out, the other on his hip
  lazy_toss: (c) => { const p = idle(c); p.hd = -0.08; p.tilt = 0.04; p.aL = [0.3, 0.5, 0]; p.aR = [2.5, 1.15, 0]; p.hR = 'open'; return p; },   // over the shoulder, without looking
  classic_shrug: (c) => { const p = idle(c); p.sh = 0.07; p.hy = -0.035; p.hd = 0.14; p.brow = 0.025; p.aL = [0.78, 1.7, 0.45]; p.aR = [0.78, 1.7, 0.45]; p.hL = p.hR = 'open'; return p; },
  point_explain: (c) => { const p = idle(c); p.aR = [1.5, 0.25, 0]; p.aL = [0.12, 0.15, 0]; p.hR = 'point'; return p; },
  lean_peer: (c) => { const p = idle(c); p.lean = 0.2; p.hd = 0.1; p.aL = [0.25, 0.9, 0]; p.aR = [0.25, 0.9, 0]; return p; },
  shocked_jump: (c) => { const p = idle(c), u = Math.min(1, c.lf / 12); p.y = 0.12 * Math.sin(Math.PI * u); p.sq = 1.05; p.aL = [2.3, 0.4, 0]; p.aR = [2.3, 0.4, 0]; p.hL = p.hR = 'open'; return p; },
  walk: (c) => walk(c),
  dig: (c) => {   // side view: knees bent, torso leaning into the stroke, both hands on the shovel shaft (digKin)
    const p = idle(c), side: View = 'side', t = c.lf / 30, hip = 0.335;
    lowerTo(p, side, hip, 1);
    const hipNow = Math.max(drop(p.lL), drop(p.lR)) + p.y, d = digKin(t, hipNow);
    p.lean = 0.1 + 0.13 * Math.max(0, Math.cos(TAU * (d.u - 0.25)));
    p.aR = armW(d.R[0] - p.x, d.R[1], -1, p.lean, side); p.aL = armW(d.Lh[0] - p.x, d.Lh[1], -1, p.lean, side); p.hR = p.hL = 'fist';
    p.hd = -0.05 + 0.03 * Math.sin(TAU * d.u); p.look = 0; p.lookY = -0.01; p.tsy = 1 - 0.015 * Math.cos(TAU * d.u);
    return p;
  },
  pull: (c) => { const p = walk(c); if (c.view !== 'side') { p.aR = [0.42, -0.08, 0]; p.hR = 'fist'; } else p.aL = [-0.7, 0.1, 0]; return p; },
  talk: (c) => {
    const p = idle(c), B = 16, q = c.f + c.s * 7, bi = Math.floor(q / B), bt = (q % B) / B;
    const G: [number, number][] = [[0.35, 1.3], [0.65, 1.75], [0.25, 0.8], [0.5, 1.05], [0.8, 2.0], [0.4, 1.55]];
    const g0 = G[Math.floor(hash(bi - 1 + c.s) * G.length)], g1 = G[Math.floor(hash(bi + c.s) * G.length)], e = backOut(bt * 2.4);
    p.aR = [lerp(g0[0], g1[0], e), lerp(g0[1], g1[1], e), 0.25]; p.hR = 'open';
    const h2 = Math.sin(q * 0.11); p.aL = h2 > 0.3 ? HIP_HAND : [0.2 + 0.15 * pos(Math.sin(q * 0.17)), 0.6 + 0.6 * pos(Math.sin(q * 0.17)), 0]; p.hL = h2 > 0.3 ? 'fist' : 'open';
    p.lean = 0; p.tilt += 0.02 * Math.sin(q * 0.09);
    return p;
  },
  push: (c) => {
    const p = walk(c, 0.9), hy = (1.05 / c.scale) - (SK.T + SK.S + SK.FH);   // FACES: handle height relative to the (shorter) hip
    if (c.view === 'side') { p.aR = armIK(0.36, hy, -1, 'side'); p.aL = armIK(0.34, hy + 0.01, -1, 'side'); p.lean = 0.13; }
    else if (c.view === 'front') { p.aR = armIK(0.13, 0.27, 1); p.aL = armIK(0.13, 0.27, 1); p.tilt *= 0.5; }
    else { p.aR = armIK(0.16, 0.3, 1); p.aL = armIK(0.16, 0.3, 1); }
    p.hd *= 0.6; p.hR = p.hL = 'fist'; return p;
  },
  point: (c) => {
    const p = idle(c), e = entry(c.lf).e, jab = 0.07 * Math.pow(pos(Math.sin(c.f * 0.26 + c.s)), 6);
    p.aR = c.pointUp ? [2.75 * e + jab, 0.05, 0] : [1.52 * e + jab, 0.04 + 0.1 * (1 - e), 0]; p.hR = 'point';
    p.aL = HIP_HAND; p.turn = 0.25 * e; p.look = 0.8 * e; p.tilt -= 0.03 * e; p.brow = 0.008;
    return p;
  },
  cross: (c) => {
    const p = idle(c), e = sm(c.lf / 8);
    p.aR = blendArm(p.aR, armIK(-0.11, 0.24, 1), e); p.aL = blendArm(p.aL, armIK(-0.08, 0.21, 1), e);
    p.hd = 0.07 + 0.02 * Math.sin(c.t * 2); p.tilt = 0.025;
    p.lR = [0.06, 0, 0, 0.07 * Math.pow(pos(Math.sin(c.f * 0.55)), 2)];   // impatient foot tap
    return p;
  },
  flex: (c) => {
    const p = idle(c), e = entry(c.lf).e, pumpL = Math.pow(pos(Math.sin(c.f * 0.2)), 2), pumpR = Math.pow(pos(Math.sin(c.f * 0.2 + Math.PI)), 2);
    p.aL = blendArm(p.aL, [1.4 + 0.08 * pumpL, 1.9 - 0.25 * pumpL, 0], e); p.aR = blendArm(p.aR, [1.4 + 0.08 * pumpR, 1.9 - 0.25 * pumpR, 0], e);
    p.tilt = 0.04 * (pumpL - pumpR); p.tsy = 1.03 + 0.015 * (pumpL + pumpR); p.hd = -0.05 * (pumpL - pumpR);
    p.lL = [0.12, 0, 0, 0]; p.lR = [0.12, 0, 0, 0]; p.y = 0.008 * (pumpL + pumpR);
    return p;
  },
  shrug: (c) => {
    const p = idle(c), u = (c.lf % 40) / 40, k = sm(u / 0.2) * (1 - sm((u - 0.7) / 0.25));
    p.sh = 0.045 * k; p.hy = -0.03 * k; p.hd = 0.13 * k; p.brow = 0.02 * k;
    p.aL = [0.35 + 0.3 * k, 0.4 + 1.0 * k, 0.3]; p.aR = [0.35 + 0.3 * k, 0.4 + 1.0 * k, 0.3]; p.hL = p.hR = 'open';
    return p;
  },
  slump: (c) => {
    const p = idle(c), sigh = Math.pow(pos(Math.sin((TAU * c.t) / 2.8 + c.s)), 4);
    p.tsy = 0.96 + 0.025 * sigh; p.sh = -0.025 + 0.02 * sigh; p.hy = -0.03; p.lookY = -0.025; p.hd = 0.05;
    p.aL = [0.02, 0.03, 0]; p.aR = [0.02, 0.03, 0]; p.stL = p.stR = 1.05;
    p.lL = [0.04, 0, 0, 0.05]; p.lR = [0.04, 0, 0, 0.05]; p.tilt = 0.02 * Math.sin(c.t);
    return p;
  },
  bounce: (c) => {
    const p = idle(c), P = 17, u = ((c.f + c.s * 5) % P) / P, air = u < 0.72 ? Math.sin((Math.PI * u) / 0.72) : 0, land = u >= 0.72 ? Math.sin((Math.PI * (u - 0.72)) / 0.28) : 0;
    p.y = 0.13 * air; p.sq = 1 + 0.07 * air - 0.12 * land;
    const arm = 2.35 + 0.25 * Math.sin(TAU * u - 0.8);           // arms lag the body (overlap)
    p.aL = [arm, 0.25 + 0.2 * land, 0]; p.aR = [arm, 0.25 + 0.2 * land, 0]; p.hL = p.hR = 'open';
    p.lL = [0.06, 0, 0, 0.18 * air]; p.lR = [0.06, 0, 0, 0.18 * air]; p.hat = 0.025 * land; p.brow = 0.012;
    return p;
  },
  cheer: (c) => {
    const p = idle(c), w = Math.sin(c.f * 0.4 + c.s), e = entry(c.lf).e;
    p.aL = blendArm(p.aL, [2.5 + 0.12 * w, 0.3, 0], e); p.aR = blendArm(p.aR, [2.5 - 0.12 * w, 0.3, 0], e); p.hL = p.hR = 'open';
    p.y = 0.02 * pos(Math.sin(c.f * 0.4)); p.hd = 0.05 * w; return p;
  },
  tired: (c) => {
    const p = idle(c), pant = Math.sin((TAU * c.t) / 1.05 + c.s);
    p.tsy = 0.98 + 0.026 * pant; p.sh = 0.012 * pant - 0.02; p.hy = -0.02 + 0.008 * pant;
    p.aR = [0.0, 0.0, 0]; p.stR = 1.16; p.aL = [0.05, 0.04, 0]; p.stL = 1.04;
    p.tilt = -0.1 + 0.01 * Math.sin(c.t * 1.7); p.hd = 0.13; p.lookY = -0.012; p.x = -0.02 + 0.008 * Math.sin((TAU * c.t) / 1.6);
    p.lL = [0.06, 0, 0, 0.06]; p.lR = [0.02, 0, 0, 0.02]; p.sweat = 1; p.swing = 0.04 * Math.sin((TAU * c.t) / 1.6 + 1);
    if (c.view === 'side') { p.lean = 0.12; p.tilt = 0; p.hd = -0.1; p.aR = [-0.04, 0, 0]; p.lL = [0.05, -0.12, 0, 0]; p.lR = [-0.05, -0.12, 0, 0]; }
    return p;
  },
  tiredWalk: (c) => {
    const pace = c.pace * 0.62, p = walk(c, 0.72, pace), ph = TAU * pace * c.t + c.s * 2;
    p.tsy = 0.98 + 0.02 * Math.cos(2 * ph); p.sweat = 1; p.stR = 1.16; p.lookY = -0.015;
    if (c.view === 'side') { p.lean = 0.17; p.hd = -0.12 - 0.03 * Math.sin(2 * ph); p.aR = [-0.12 + 0.05 * Math.sin(ph), 0.02, 0]; p.aL = [0.3 * Math.sin(ph - 0.3), 0.15, 0]; }
    else { p.tilt = -0.09 + 0.03 * Math.sin(ph); p.hd = 0.12; p.aR = [0.0, 0.0, 0]; }
    p.swing = 0.12 * Math.sin(ph - 0.8);                 // basket swings behind the step
    p.y *= 0.4; return p;
  },
  wink: (c) => {
    const p = idle(c), e = entry(c.lf).e;
    p.aR = blendArm(p.aR, [0.8, 1.55, 0], e); p.hR = e > 0.4 ? 'thumb' : 'fist'; p.aL = HIP_HAND;
    p.hd = 0.11 * sm(c.lf / 6) + 0.02 * Math.sin(c.t * 2); p.turn = 0.12; p.look = 0.25; p.tilt = 0.03;
    p.y = 0.03 * Math.sin(Math.PI * cl(c.lf / 7)) * (c.lf < 7 ? 1 : 0);
    return p;
  },
  lookSide: (c) => { const p = idle(c), d = c.dir; p.turn = 0.4 * d; p.look = 0.9 * d; p.hd = -0.05 * d + 0.02 * Math.sin(c.t * 1.3); return p; },
  think: (c) => {
    const p = idle(c), e = sm(c.lf / 8);
    p.aR = blendArm(p.aR, armIK(0.04, SK.NECK + SK.HC - SK.RY * 0.92, 1), e); p.aL = blendArm(p.aL, armIK(-0.13, 0.17, 1), e);
    p.hd = 0.09 + 0.025 * Math.sin(c.f * 0.15); p.look = 0.7; p.lookY = 0.012; p.turn = 0.12;
    return p;
  },
  present: (c) => {
    const p = idle(c), e = entry(c.lf).e, w = Math.sin(c.f * 0.18 + c.s);
    p.aL = blendArm(p.aL, [1.05 + 0.08 * w, 0.5, 0.2], e); p.aR = blendArm(p.aR, [1.05 - 0.08 * w, 0.5, 0.2], e); p.hL = p.hR = 'open';
    p.tsy = 1.02; p.hd = 0.06 * w; p.y = 0.04 * Math.sin(Math.PI * cl(c.lf / 9)) * (c.lf < 9 ? 1 : 0);
    return p;
  },
  proud: (c) => {
    const p = idle(c), b = pos(Math.sin((TAU * c.t) / 1.3 + c.s));
    p.aL = HIP_HAND; p.aR = HIP_HAND; p.tsy = 1.03 + 0.01 * b; p.y = 0.012 * b; p.hd = 0.06; p.lL = [0.09, 0, 0, 0]; p.lR = [0.09, 0, 0, 0];
    return p;
  },
  eureka: (c) => {
    const p = idle(c), e = entry(c.lf).e;
    p.aR = blendArm(p.aR, [2.95, 0.05, 0], e); p.hR = 'point'; p.aL = HIP_HAND;
    p.y = 0.09 * Math.sin(Math.PI * cl(c.lf / 9)) * (c.lf < 9 ? 1 : 0); p.sq = 1 + 0.06 * Math.sin(Math.PI * cl(c.lf / 9));
    p.lookY = 0.015; p.look = 0.4; p.brow = 0.015; p.hat = 0.03 * Math.sin(Math.PI * cl((c.lf - 4) / 8));
    return p;
  },
  wave: (c) => { const p = idle(c), e = entry(c.lf).e; p.aR = blendArm(p.aR, [2.3, 0.35 + 0.4 * Math.sin(c.f * 0.55), 0], e); p.hR = 'open'; p.hd = 0.05; return p; },
  // ---- pose library (T7): each starts with a wind-up the other way (entry().pre) and overshoots into place (entry().e)
  run: (c) => {
    const {pre, e} = entry(c.lf, 8), pace = c.pace * 1.7, p = walk(c, 1.35, pace), ph = TAU * pace * c.t + c.s * 2, k = cl(e);
    if (c.view === 'side') { p.lean = lerp(-0.06 * pre, 0.2, k); p.aR = [-0.9 * Math.sin(ph - 0.3), 1.5, 0]; p.aL = [0.9 * Math.sin(ph - 0.3), 1.5, 0]; }
    else { p.aR = [0.25 + 0.12 * Math.sin(ph), 1.2 + 0.3 * Math.sin(ph + 0.2), 0]; p.aL = [0.25 - 0.12 * Math.sin(ph), 1.2 - 0.3 * Math.sin(ph + 0.2), 0]; }
    p.y = 0.05 * pos(Math.cos(2 * ph)) * k - 0.02 * pre;   // flight phase; dip before the first stride
    p.hat = 0.03 * Math.sin(2 * ph - 1.5); p.hL = p.hR = 'fist';
    return p;
  },
  crouch: (c) => {
    const {pre, e} = entry(c.lf), p = idle(c);
    p.y += 0.015 * pre; lowerTo(p, c.view, 0.13, e);   // rises a little, then drops (overshoots) into the crouch
    p.lean = (c.view === 'side' ? 0.3 : 0) * cl(e); p.tsy = 1 - 0.04 * cl(e); p.lookY = -0.01 * cl(e);
    const hand = c.view === 'side' ? armIK(0.16, 0.02, -1, 'side') : armIK(0.12, 0.05, 1);
    p.aR = blendArm(p.aR, hand, cl(e)); p.aL = blendArm(p.aL, hand, cl(e)); p.hL = p.hR = 'open';
    return p;
  },
  kneel: (c) => {
    const {pre, e} = entry(c.lf, 12), p = idle(c), hip = SK.S + SK.FH;   // the front thigh is level: hips at knee height
    p.y += 0.012 * pre;
    const legs: [Leg, Leg] = c.view === 'side' ? [[-1.5, 1.5, 0, 0], [0.05, 1.5, -0.6, 0]] : [[0.25, -0.2, 0, 0.5], [0.12, 0, 0, 0.85]];
    if (c.view === 'side') {   // the front foot stays planted (2-bone IK each frame); the back leg swings back and down, lifted clear of the floor
      const kk = cl(e), hip0 = Math.max(drop(p.lL), drop(p.lR)) + p.y, h = lerp(hip0, hip, e), fx = footX(p.lL, 'side');
      const hx = lerp(0, fx - footX(legs[0], 'side'), kk), [a, b] = ik(fx - hx, -(h - SK.FH), 0, 0, SK.T, SK.S, -1);
      p.lL = [a, b, 0, 0];
      const r = p.lR.map((v, i) => lerp(v, legs[1][i], sm((kk - 0.12) / 0.88))) as Leg;   // the back foot lifts first, then travels
      r[3] = cl(1 - (h - SK.S * Math.cos(r[0] + r[1]) - SK.FH - 0.03 * Math.sin(Math.PI * kk)) / (SK.T * Math.cos(r[0])), 0, 0.9);   // foreshorten the thigh so the foot clears
      p.lR = r; p.x += hx; p.y = h - Math.max(drop(p.lL), drop(p.lR));
    } else lowerTo(p, c.view, hip, e, legs);
    p.lean = (c.view === 'side' ? 0.08 : 0) * cl(e); p.hd = 0.04;
    p.aL = blendArm(p.aL, c.view === 'side' ? armIK(0.2, 0.02, -1, 'side') : armIK(0.16, 0.06, 1), cl(e)); p.hL = 'open';
    return p;
  },
  sit_ground: (c) => {
    const {pre, e} = entry(c.lf, 14), p = idle(c);
    p.y += 0.01 * pre;
    const legs: [Leg, Leg] = c.view === 'side' ? [[-1.5, 0.35, 0, 0], [-1.45, 0.75, 0, 0]] : [[0.45, -0.3, 0, 0.9], [0.4, -0.25, 0, 0.88]];
    lowerTo(p, c.view, SK.BOT, e, legs);
    p.lean = (c.view === 'side' ? -0.12 : 0) * cl(e);   // leans back on the hands
    p.aL = blendArm(p.aL, c.view === 'side' ? armIK(-0.18, -0.02, 1, 'side') : armIK(0.26, -0.03, 1), cl(e));
    p.aR = blendArm(p.aR, c.view === 'side' ? armIK(-0.16, 0.0, 1, 'side') : armIK(0.26, -0.03, 1), cl(e)); p.hL = p.hR = 'open';
    return p;
  },
  sit_chair: (c) => {   // the legs and hips come from applySit (the seat); here the upper body: hands on the thighs, back upright
    const {e} = entry(c.lf, 12), p = idle(c);
    const hand = c.view === 'side' ? armIK(0.2, 0.02, -1, 'side') : armIK(0.1, 0.02, 1);
    p.aR = blendArm(p.aR, hand, cl(e)); p.aL = blendArm(p.aL, hand, cl(e)); p.hL = p.hR = 'open'; p.lean = -0.03 * cl(e);
    return p;
  },
  // The three seated poses. Legs and hips come from applySit (seat height from the probe); these shape the upper body. Hand targets are
  // world offsets from the hips (x forward, y up), turned into the leaning torso's frame by armW.
  sit_desk: (c) => {   // leans toward the desk, both forearms on its top (0.30 m above the seat), head down a little: thighs point at the desk
    const {e} = entry(c.lf, 12), p = idle(c), k = cl(e), side = c.view === 'side', lean = (side ? 0.16 : 0) * k;
    p.aR = blendArm(p.aR, armW(side ? 0.3 : 0.12, 0.14, -1, lean, c.view), k); p.aL = blendArm(p.aL, armW(side ? 0.24 : 0.12, 0.14, -1, lean, c.view), k);
    p.hL = p.hR = 'open'; p.lean = lean; p.hd = 0.06 * k; return p;
  },
  sit_lean_back: (c) => {   // back against the chair, head tipped back, one hand on the belly, the other arm hanging back over the chair
    const {e} = entry(c.lf, 12), p = idle(c), k = cl(e), side = c.view === 'side', lean = (side ? -0.22 : 0) * k;
    p.aR = blendArm(p.aR, armW(side ? 0.16 : 0.1, 0.06, -1, lean, c.view), k);
    p.aL = blendArm(p.aL, side ? armW(-0.2, 0.0, 1, lean, c.view) : armIK(0.14, 0.1, 1), k);
    p.hL = p.hR = 'open'; p.lean = lean; p.hd = -0.07 * k; return p;
  },
  sit_side: (c) => {   // sitting sideways to the chair: torso twisted to look back, the arm over the backrest, the other hand on the knee
    const {e} = entry(c.lf, 12), p = idle(c), k = cl(e), side = c.view === 'side';
    p.aL = blendArm(p.aL, side ? armW(-0.2, 0.2, 1, 0, c.view) : armIK(0.2, 0.2, 1), k);
    p.aR = blendArm(p.aR, side ? armW(0.26, -0.02, -1, 0, c.view) : armIK(0.14, 0.0, 1), k);
    p.hL = p.hR = 'open'; p.hd = 0.1 * k; p.tilt = 0.05 * k; return p;
  },
  carry: (c) => {   // two hands under a held object at chest height; the weight pulls the shoulders back
    const {pre, e} = entry(c.lf, 8), p = walk(c, 0.8), k = cl(e);
    const hand = c.view === 'side' ? armIK(0.24, 0.24, -1, 'side') : armIK(0.11, 0.24, 1);
    p.aR = blendArm(p.aR, hand, e); p.aL = blendArm(p.aL, hand, e); p.hL = p.hR = 'open';
    p.lean = (c.view === 'side' ? -0.07 : 0) * k + 0.04 * pre; p.tsy *= 1 - 0.02 * k; p.y -= 0.01 * pre;
    return p;
  },
  lean: (c) => {   // shoulder on a wall/rail to one side (dir), ankles crossed, the free hand in front
    const {pre, e} = entry(c.lf, 10), p = idle(c), k = cl(e), d = c.dir;
    p.tilt = lerp(0.03 * d * pre, -0.14 * d, e); p.x = 0.05 * d * k;
    if (c.view === 'side') { p.lean = -0.16 * e; p.lL = [0.12, -0.05, 0, 0]; p.lR = [0.2, -0.02, 0, 0]; p.aR = armIK(0.05, 0.12, -1, 'side'); }
    else { p.lL = [0.035 - 0.04 * k, 0, 0, 0]; p.lR = [0.1 * k + 0.035 * (1 - k), 0, 0, 0.05 + 0.25 * Math.sin(Math.PI * k)]; /* the crossing foot lifts as it moves */ p.aR = blendArm(p.aR, armIK(-0.06, 0.2, 1), k); }
    p.hd = 0.08 * d * k; return p;
  },
  step_up: (c) => {   // one foot onto a 0.10 m step, then the body rises over it (side view reads best)
    const {pre, e} = entry(c.lf, 14), p = idle(c), k = cl(e), up = 0.1 / c.scale;
    p.y = -0.02 * pre + up * sm((c.lf - AN - 6) / 10) + 0.012 * Math.sin(Math.PI * cl((c.lf - AN - 12) / 8));   // settle bob after the rise
    const lift = 1 - sm((c.lf - AN - 6) / 10);   // the front leg is bent while the weight is still below
    if (c.view === 'side') { p.lR = [-0.9 * k * lift - 0.05, 1.1 * k * lift + 0.02, 0, 0]; p.lean = 0.12 * k * lift; p.aR = [-0.5 * k * lift, 0.3, 0]; p.aL = [0.5 * k * lift, 0.3, 0]; }
    else p.lR = [0.035, 0, 0, 0.45 * k * lift];
    return p;
  },
};
function blendArm(a: Arm, b: Arm, k: number): Arm { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
/** armIK for a hand target given as an offset from the hips in WORLD axes (x forward, y up) when the torso leans by `lean` (the arm hangs from the torso) */
function armW(wx: number, wy: number, bend: 1 | -1, lean: number, side: View): Arm {
  return armIK(wx * Math.cos(lean) - wy * Math.sin(lean), wx * Math.sin(lean) + wy * Math.cos(lean), bend, side);
}


/** both hands on the cart handle bar (world), solved per view by 2-bone IK; weight c.hold.k blends from the action's own arms */
function applyGrip(p: Pose, c: PersonP, view: View, dir: number, cam: THREE.Vector3, S: number) {
  const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]), h = c.hold!, sc = (h.sc ?? 1) * CART_K, k = h.k ?? 1; if (k <= 0) return;
  const side = view === 'side', sq = Math.sqrt(p.sq), sx = dir * S / sq, sy = S * p.sq;
  const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
  const hipY = Math.max(drop(p.lL), drop(p.lR)) + p.y, tr = -p.lean + p.tilt;
  const right = [Math.cos(yaw), -Math.sin(yaw)], r = h.ry;
  const hx = h.p[0] - 0.3 * sc * Math.cos(r), hz = h.p[2] + 0.3 * sc * Math.sin(r), bz = [Math.sin(r), Math.cos(r)];
  const local = (t: number): [number, number] => {
    let wx = hx + bz[0] * t * sc, wz = hz + bz[1] * t * sc, wy = 1.0 * sc;
    // billboard parallax: slide the handle point along the camera ray onto the character's (vertical) plane -> hand and bar coincide on screen
    const nx = Math.sin(yaw), nz = Math.cos(yaw), den = (wx - cam.x) * nx + (wz - cam.z) * nz;
    if (Math.abs(den) > 1e-4) { const k2 = Math.min(3, Math.max(0.3, ((c.p[0] - cam.x) * nx + (c.p[2] - cam.z) * nz) / den)); wx = cam.x + (wx - cam.x) * k2; wz = cam.z + (wz - cam.z) * k2; wy = cam.y + (wy - cam.y) * k2; }
    wx -= c.p[0]; wz -= c.p[2];
    const x = (wx * right[0] + wz * right[1]) / sx - p.x, y = (wy + 0.03) / sy - hipY;
    return [x * Math.cos(-tr) - y * Math.sin(-tr), x * Math.sin(-tr) + y * Math.cos(-tr)];
  };
  let a = local(-0.12), b = local(0.12);
  if (a[0] > b[0]) [a, b] = [b, a];                       // a = left-most (screen), b = right-most
  if (side) { a = b = local(0); }
  const solve = (t: [number, number], s: number, shx: number, st: number): Arm => {
    const [u, e] = ik(s * t[0], t[1], s * shx, SK.SY * p.tsy + p.sh, SK.UA * st, SK.FA * st, side ? -1 : 1); return [u, e, 0];
  };
  const hL = solve(a, side ? 1 : -1, side ? -0.025 : -SK.SX, p.stL), hR = solve(b, 1, side ? 0.02 : SK.SX, p.stR);
  p.aL = blendArm(p.aL, hL, k); p.aR = blendArm(p.aR, hR, k); p.hL = p.hR = 'fist';
}

/** ENGINE v1.1 CARRY: a carried basket never goes into the floor. If the hanging hand would put the basket bottom (hand - 0.34,
 *  same point as camera.charPts basket) below 2 cm, the carrying arm bends (2-bone IK) to lift the hand just enough. */
function applyCarry(p: Pose, c: PersonP, view: View, S: number) {
  const side = view === 'side', sy = S * p.sq, tr = -p.lean + p.tilt;
  const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
  const hipY = Math.max(drop(p.lL), drop(p.lR)) + p.y;
  const rot = (x: number, y: number, a: number): [number, number] => [x * Math.cos(a) - y * Math.sin(a), x * Math.sin(a) + y * Math.cos(a)];
  const shx = side ? 0.02 : SK.SX, shY = SK.SY * p.tsy + p.sh, a = p.aR, st = p.stR;
  // FK of the right hand (hip-relative, same as camera.charPts)
  const sh = rot(shx, shY, tr); let ang = tr + a[0];
  const el = rot(0, -SK.UA * st, ang); ang += a[1];
  const wr = rot(0, -SK.FA * st, ang); ang += a[2];
  const hd = rot(0, -0.035, ang);
  const hx = sh[0] + el[0] + wr[0] + hd[0], hy = hipY + sh[1] + el[1] + wr[1] + hd[1];
  const need = 0.34 + (0.02 - c.p[1]) / sy;
  if (hy >= need) return;
  // target wrist point in the torso frame, relative to the hips
  const ty = need + 0.035 - hipY, t = rot(hx, ty, -tr);
  const [u, e] = ik(t[0], t[1], shx, shY, SK.UA * st, SK.FA * st, side ? -1 : 1);
  p.aR = [u, e, 0];
}

/** a reach never folds the elbow tighter than this interior angle (the legacy validator's zig-zag limit is 34 degrees) */
export const ELBOW_MIN = (35 * Math.PI) / 180;
/** which of two grip points the right hand takes: the one further right on screen (right of the card, seen from `cam`). Pure: the CONTACT gate uses it too */
export function assignGrips(a: V3, b: V3, who: V3, cam: {x: number; z: number}): {L: V3; R: V3} {
  const yaw = Math.atan2(cam.x - who[0], cam.z - who[2]), pr = (q: V3) => (q[0] - who[0]) * Math.cos(yaw) - (q[2] - who[2]) * Math.sin(yaw);
  return pr(a) >= pr(b) ? {L: b, R: a} : {L: a, R: b};
}
/** interior elbow angle (radians, pi = straight arm) of an arm pose */
export const elbowAngle = (a: Arm) => Math.PI - Math.abs(a[1]);

/** REACH: one hand to a world point (projected onto the character's card plane along the camera ray, so hand and prop meet on screen).
 *  The HAND centre lands on the point (the wrist is solved so the hand, which extends 0.035 along the forearm, ends there); minB = smallest
 *  interior elbow angle allowed (a target nearer the shoulder than that is pushed out along the shoulder line). */
function applyReach(p: Pose, c: PersonP, view: View, dir: number, cam: THREE.Vector3, S: number, r = c.reach!, minB = 0, ref?: V3) {
  const k = sm(r.k ?? 1); if (k <= 0) return;
  const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]), side = view === 'side', sq = Math.sqrt(p.sq), sx = dir * S / sq, sy = S * p.sq;
  const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
  const hipY = Math.max(drop(p.lL), drop(p.lR)) + p.y, tr = -p.lean + p.tilt;
  const local = (at: V3): [number, number] => {
  let [wx, wy, wz] = at; const nx = Math.sin(yaw), nz = Math.cos(yaw), den = (wx - cam.x) * nx + (wz - cam.z) * nz;
  if (Math.abs(den) > 1e-4) { const q = Math.min(3, Math.max(0.3, ((c.p[0] - cam.x) * nx + (c.p[2] - cam.z) * nz) / den)); wx = cam.x + (wx - cam.x) * q; wz = cam.z + (wz - cam.z) * q; wy = cam.y + (wy - cam.y) * q; }
  wx -= c.p[0]; wz -= c.p[2];
  const x = (wx * Math.cos(yaw) - wz * Math.sin(yaw)) / sx - p.x, y = (wy - c.p[1]) / sy - hipY;
  return [x * Math.cos(-tr) - y * Math.sin(-tr), x * Math.sin(-tr) + y * Math.cos(-tr)]; };
  const t = local(r.p), t0 = ref && local(ref);
  const L = (r.hand ?? 'R') === 'L', s = L && !side ? -1 : 1, shx = side ? (L ? -0.025 : 0.02) : (L ? -SK.SX : SK.SX), st = L ? p.stL : p.stR;
  // work in the arm's own mirrored frame (the limb's "+x side"): shoulder sh, hand target T
  const sh: [number, number] = [s * shx, SK.SY * p.tsy + p.sh], T: [number, number] = [s * t[0], t[1]], L1 = SK.UA * st, L2 = SK.FA * st;
  const dmin = minB > 0 ? Math.sqrt(L1 * L1 + L2 * L2 - 2 * L1 * L2 * Math.cos(minB)) : 0;
  // two IK solutions: keep the one with the LOWER elbow (an arm holding something near the body never wings up above the shoulder)
  const sol = (w: [number, number], b: 1 | -1) => { const [u, e] = ik(w[0], w[1], sh[0], sh[1], L1, L2, b); return {u, e, ey: sh[1] - L1 * Math.cos(u), ex: sh[0] + L1 * Math.sin(u)}; };
  const dl = Math.hypot(T[0] - sh[0], T[1] - sh[1]) || 1; let d: [number, number] = [(T[0] - sh[0]) / dl, (T[1] - sh[1]) / dl], best = sol(T, -1), bend: 1 | -1 = -1;
  for (let it = 0; it < 4; it++) {   // the hand extends 0.035 along the FOREARM: aim the wrist at target - 0.035 * forearm direction (fixed point, 3-4 passes)
    let w: [number, number] = [T[0] - d[0] * 0.035, T[1] - d[1] * 0.035]; const dw = Math.hypot(w[0] - sh[0], w[1] - sh[1]);
    if (dw < dmin) w = [sh[0] + (w[0] - sh[0]) / (dw || 1) * dmin, sh[1] + (w[1] - sh[1]) / (dw || 1) * dmin];
    if (it === 0) { const w0: [number, number] = t0 ? [s * t0[0], t0[1]] : w, A1 = sol(w0, 1), A2 = sol(w0, -1); bend = side ? -1 : (A1.ey <= A2.ey + (minB > 0 ? 0.1 : 0) ? 1 : -1); const C = bend === 1 ? A1 : A2, D = bend === 1 ? A2 : A1; if (!side && minB === 0 && C.ex < sh[0] * 0.6 && D.ex > C.ex && D.ey < sh[1] + 0.05) bend = bend === 1 ? -1 : 1; }   // pick the branch once (reach2: the elbow stays OUTWARD unless the other is 10 cm lower)
    best = sol(w, bend); const ang = best.u + best.e; d = [Math.sin(ang), -Math.cos(ang)];
  }
  const a: Arm = [best.u, best.e, 0]; if (L) { p.aL = blendArm(p.aL, a, k); p.hL = k > 0.6 ? (r.grip ?? 'fist') : p.hL; } else { p.aR = blendArm(p.aR, a, k); p.hR = k > 0.6 ? (r.grip ?? 'fist') : p.hR; }
}
/** REACH2: both hands to the two grip points of one object, elbows open (>= ELBOW_MIN) */
function applyReach2(p: Pose, c: PersonP, view: View, dir: number, cam: THREE.Vector3, S: number) {
  const r = c.reach2!, q = r.ref, g0 = q && assignGrips(q.pA, q.pB, c.p, cam), g = !q ? assignGrips(r.pA, r.pB, c.p, cam) : g0!.R === q.pA ? {R: r.pA, L: r.pB} : {R: r.pB, L: r.pA};
  applyReach(p, c, view, dir, cam, S, {p: g.R, k: r.k, hand: 'R', grip: r.grip}, ELBOW_MIN, g0?.R);
  applyReach(p, c, view, dir, cam, S, {p: g.L, k: r.k, hand: 'L', grip: r.grip}, ELBOW_MIN, g0?.L);
}

/** SIT on a seat of any height: feet stay on the floor, the hip lands on the seat top (+ body cushion). Front view: thighs
 *  foreshorten toward the camera; side view: thighs go forward, shins hang to the floor. k blends from the standing pose. */
export const SEAT_CUSHION = 0.04;   // hip joint above the seat surface (the body card's bottom rests on the seat)
/** hip height above the feet of a leg pose (body units) */
const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
/** both legs for hips at height hip1 with the feet flat on the floor (knees forward in side view, apart in front view) */
/** the sit-down blend 0..1 of sit_chair, lf frames after the act starts (same curve the rig uses): for the stage and the SEAT gate */
export const sitK = (lf: number) => cl(entry(lf, 12).e);
function legsFor(hip1: number, view: View): [Leg, Leg] {
  if (view === 'side') {
    const ca = (hip1 - SK.S * Math.cos(0.05) - SK.FH) / SK.T;
    // thighs forward (+), shins hanging back under the knees: the first side-view sit bent the thighs backward, so the sitter
    // squatted in front of the chair with her feet under it (tea-bag review 3)
    if (ca >= 0.05) { const a = Math.acos(cl(ca, 0.05, 1)); return [[a + 0.02, -a + 0.05 - 0.02, 0, 0], [a, -a + 0.05, 0, 0]]; }
    const a = 1.5, cb = cl((hip1 - SK.FH - SK.T * Math.cos(a)) / SK.S, -1, 1), ab = Math.acos(cb); return [[a + 0.02, ab - a - 0.02, 0, 0], [a, ab - a, 0, 0]];
  }
  // knees apart, shins back under them: a front-view sitter must not read as a short stander
  const ha = 0.3, kb = -0.22, lift = cl(1 - (hip1 - SK.S * Math.cos(ha + kb) - SK.FH) / (SK.T * Math.cos(ha)), 0, 0.95);
  return [[ha, kb, 0, lift], [ha, kb, 0, lift]];
}
const AN = ANTICIP;   // anticipation frames: a small move the other way before every pose change (spring.ts: 4 frames, 12 % overshoot, settled 6 frames after)
const SPR = new Map<number, SpringP>(), spr = (d: number) => { let q = SPR.get(d); if (!q) SPR.set(d, q = springFor(OVERSHOOT, d)); return q; };
/** entry of a pose: pre = the wind-up (0..1..0 over AN frames), e = progress (closed-form under-damped spring: overshoots by 12 %, within 2 % of 1 `dur` frames after the wind-up) */
const entry = (lf: number, dur = SETTLE) => ({pre: lf < AN ? Math.sin((Math.PI * lf) / AN) : 0, e: springStep(lf - AN, spr(dur))});
/** the gestures that pop in on their key (no entry() of their own): a wind-up before, the spring (entry().e) after */
const GEST = new Set<ActName>(['point', 'wave', 'flex', 'cheer', 'wink', 'eureka', 'present']);
function windUp(p: Pose, lf: number) {   // body dips and both arms swing back a little during the AN frames before the gesture
  const {pre} = entry(lf); p.y -= 0.014 * pre; p.tsy -= 0.02 * pre; p.tilt -= 0.03 * pre;
  p.aR = [p.aR[0] - 0.3 * pre, p.aR[1], p.aR[2]]; p.aL = [p.aL[0] - 0.3 * pre, p.aL[1], p.aL[2]];
}
/** horizontal foot position of a leg (body units; side view: + forward, front view: outward of its hip) */
const footX = (l: Leg, view: View) => SK.T * Math.sin(l[0]) + SK.S * Math.sin(l[0] + l[1]);
/** front-view legs for hips at `hip` with each foot straight under its hip (knees out, shins back in): nothing slides sideways */
function legsUnder(hip: number): [Leg, Leg] { const ha = 0.3, kb = -0.6, lift = cl(1 - (hip - SK.S * Math.cos(ha + kb) - SK.FH) / (SK.T * Math.cos(ha)), 0, 0.95); return [[ha, kb, 0, lift], [ha, kb, 0, lift]]; }
/** lower (or raise) the hips to `hip` (body units) with the feet planted, by weight k (k > 1 = overshoot) */
function lowerTo(p: Pose, view: View, hip: number, k: number, legs?: [Leg, Leg], pin?: 'L' | 'R') {
  const hip0 = Math.max(drop(p.lL), drop(p.lR)) + p.y, [lL, lR] = legs ?? (view === 'side' ? legsFor(hip, view) : legsUnder(hip)), kk = cl(k, 0, 1);
  pinFeet(p, view, () => { const la = (x: Leg, y: Leg) => x.map((v, i) => lerp(v, y[i], kk)) as Leg; p.lL = la(p.lL, lL); p.lR = la(p.lR, lR); }, pin);
  p.y = lerp(hip0, hip, k) - Math.max(drop(p.lL), drop(p.lR));
}
/** change the legs with `fn` and move the hips (p.x) so the feet stay where they stood (side view: the hips go back as the knees go forward) */
function pinFeet(p: Pose, view: View, fn: () => void, pin?: 'L' | 'R') {
  const at = () => pin === 'L' ? footX(p.lL, view) : pin === 'R' ? footX(p.lR, view) : (footX(p.lL, view) + footX(p.lR, view)) / 2;   // pin: the foot that stays (the other steps)
  const before = at(); fn();
  if (view === 'side') p.x -= at() - before;
}
function applySit(p: Pose, c: PersonP, view: View, S: number) {
  const st = c.sit!, legacy = st === true, k = legacy ? 1 : sm((st as any).k ?? 1); if (k <= 0) return;
  const hip0 = Math.max(drop(p.lL), drop(p.lR)) + p.y;
  const hip1 = legacy ? SEAT_HIP : (((st as any).y + SEAT_CUSHION - c.p[1]) / (S * p.sq));
  const [lL, lR] = legsFor(hip1, view);
  if (legacy) {   // legacy chair (kept bit-identical for older videos): fixed dangling legs, hip at 0.5
    if (view === 'side') { p.lL = [-1.45, 1.4, 0, 0]; p.lR = [-1.4, 1.35, 0, 0]; } else { p.lL = [0.16, 0, 0, 0.82]; p.lR = [0.16, 0, 0, 0.82]; }
    p.y += SEAT_HIP - Math.max(drop(p.lL), drop(p.lR)); return; }
  const la = (x: Leg, y: Leg) => x.map((v, i) => lerp(v, y[i], k)) as Leg, set = () => { p.lL = la(p.lL, lL); p.lR = la(p.lR, lR); };
  if (SIT_ACTS.includes(c.act!)) pinFeet(p, view, set); else set();   // the sit acts keep their feet planted; older sits stay as they were
  p.y = lerp(hip0, hip1, k) - Math.max(drop(p.lL), drop(p.lR));
  p.lean += 0.16 * Math.sin(Math.PI * cl(k)) * (view === 'side' ? 1 : 0);   // lean forward as the hips go down
  p.tsy *= 1 - 0.03 * Math.sin(Math.PI * cl(k));                                   // weight shifts onto the seat
}

function viseme(f: number, s: number): Vis8 {   // the old random flapping: used only when the story has no viseme track (chars/visemes.ts)
  const k = Math.floor((f + s * 5) / 3), h = hash(k * 7.13 + s);
  if (Math.floor((f + s * 11) / 3) % 6 === 5) return 'R';
  return h < 0.12 ? 'R' : h < 0.55 ? 'A' : h < 0.8 ? 'E' : 'O';
}
export function computePose(c: PersonP, f: number, view: View, dir: number, cam?: THREE.Vector3): Pose {
  const L = LOOKS[c.who], s = c.seed ?? (c.who.length * 1.37 + c.p[0] * 3.1 + c.p[2] * 1.7);
  const ctx: Ctx = {f, t: f / 30, lf: c.lf ?? f, s, view, pace: c.pace ?? 1.45, dir, pointUp: !!c.pointUp, scale: L.scale ?? 1};
  let p = ACTS[c.act ?? 'idle'](ctx); p.expr = c.expr ?? 'neutral';
  if (c.act && GEST.has(c.act) && ctx.lf < AN) windUp(p, ctx.lf);
  if (c.from && (c.k ?? 1) < 1) {
    const q = ACTS[c.from.act]({...ctx, lf: 999}); q.expr = c.from.expr ?? p.expr;
    p = blend(q, p, sm(c.k ?? 1));
  }
  if (c.talk) { const m = mouthAt(f); if (m) { p.vis = m.v; p.ms = [m.sx, m.sy]; } else p.vis = viseme(f, s); }
  const tw = c.talkW ?? (c.talk ? 1 : 0);   // the head goes with the talking and comes to rest slowly: switched on and off with each word it jerks
  if (tw) { p.hd += tw * 0.02 * Math.sin(f * 0.11 + s); p.hy += tw * 0.002 * Math.abs(Math.sin(f * 0.11 + s)); p.brow += tw * 0.008 * Math.pow(pos(Math.sin(f * 0.11 + s)), 3); }
  if (c.hold && cam) applyGrip(p, c, view, dir, cam, L.scale ?? 1);
  if (c.basket && !c.hold) applyCarry(p, c, view, L.scale ?? 1);
  if (SIT_ACTS.includes(c.act!) && !c.sit) c = {...c, sit: {y: c.p[1] + 0.45 * 0.6, k: cl(entry(c.lf ?? f, 12).e)}};   // a real 0.45 m chair (x RS)
  else if (SIT_ACTS.includes(c.act!) && typeof c.sit === 'object' && c.sit.k === undefined) c = {...c, sit: {...c.sit, k: cl(entry(c.lf ?? f, 12).e)}};   // a planned seat: same entry curve
  if (c.sit) applySit(p, c, view, L.scale ?? 1);
  if (c.reach && cam) applyReach(p, c, view, dir, cam, L.scale ?? 1, c.reach, 0, c.reach.ref);
  if (c.reach2 && cam) applyReach2(p, c, view, dir, cam, L.scale ?? 1);
  // FACES: gaze -> pupils + 3/4 turn + head roll (RC: 7/10 faces look off-lens toward the partner/object, heads tilt 5-15 deg)
  if (view !== 'side') {
    let g: number | null = null;
    if (c.gaze === 'cam') g = 0;
    else if (c.gaze && cam) { const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]), dx = (c.gaze[0] - c.p[0]) * Math.cos(yaw) - (c.gaze[2] - c.p[2]) * Math.sin(yaw);
      g = cl(dx / 0.9, -1, 1) * dir * (view === 'back' ? -1 : 1); }
    const a = c.from && (c.k ?? 1) < 1 ? sm(c.k ?? 1) : 1;
    if (g !== null) { p.look = lerp(p.look, g, a); p.turn = lerp(p.turn, 0.55 * g, a); p.hd += -0.13 * g + (c.gaze === 'cam' ? 0.05 * (hash(s) - 0.5) : 0); }
    else { const d0 = hash(s * 1.9) > 0.5 ? 1 : -1; p.turn += 0.22 * d0; p.look += 0.35 * d0; p.hd += -0.05 * d0; }   // never dead-front symmetric
  }
  p.hd += c.hd ?? 0; p.lean += c.lean ?? 0; p.sq *= c.sq ?? 1;
  if (p.expr === 'rage' || p.expr === 'smug') p.blink = false;   // a stare does not blink
  if (c.blink !== undefined) p.blink = c.blink;
  if (c.head3q) p.turn = view === 'side' ? 0.85 : 0.75;
  if (c.look !== undefined) p.look = c.look;
  if (c.turn !== undefined) p.turn = c.turn;
  if (c.sweat) p.sweat = 1;
  return p;
}

const SEAT_HIP = 0.5;   // chair seat (street.tsx: top at 0.47) + cushion of the body sack

// ---------- rendering ----------
const NOINK = 3;
const unit = new THREE.PlaneGeometry(1, 1);
const blobGeo = new THREE.PlaneGeometry(1, 1);
/** CONTACT SHADOW: a soft radial falloff (no hard circle edge), tinted dark toward the ground colour */
let _blobMat: THREE.MeshBasicMaterial | null = null;
const blobMat = () => _blobMat ?? (_blobMat = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d')!, r = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  r.addColorStop(0, 'rgba(0,0,0,0.95)'); r.addColorStop(0.4, 'rgba(0,0,0,0.7)'); r.addColorStop(0.75, 'rgba(0,0,0,0.25)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshBasicMaterial({color: '#1a1410', map: t, transparent: true, opacity: 0.8, depthWrite: false}); })());
const mats = new Map<string, THREE.MeshLambertMaterial>();
const TINT = new THREE.Color('#ffffff');
const FAR = 0.74;
/** FACES: heads + face layers take only FACE_LIT of the scene tint (RC faces stay white in every light) */
const FACE_LIT = 0.2, WHITE = new THREE.Color('#ffffff');
const isFace = (k: string) => /^(head|eyes|brows|mouth|acc)/.test(k);
const tintOf = (m: THREE.MeshLambertMaterial, k: string) => { const far = k.endsWith('#far'); if (isFace(k)) m.color.copy(WHITE).lerp(TINT, FACE_LIT).multiplyScalar(far ? 0.93 : 1); else m.color.copy(TINT).multiplyScalar(far ? FAR : 1); };
/** global light tint of all characters (mood: warm store -> blue night) */
export function setCharTint(c: THREE.Color) { TINT.copy(c); mats.forEach((m, k) => tintOf(m, k)); }
function mat(p: PartTex, far = false, add?: string) {
  const k = p.key + (far ? '#far' : '') + (add ? '+' + add : ''); let m = mats.get(k);
  if (!m) { m = cardMaterial(p.tex, !isFace(k), /^head:/.test(p.key) && !far ? {w: p.w, h: p.h, ax: p.ax, ay: p.ay, rx: p.w / 2.8, ry: p.h / 3.0} : undefined); tintOf(m, k); if (add) m.color.add(new THREE.Color(add).multiplyScalar(isFace(k) ? FACE_LIT * 2 : 1)); mats.set(k, m); }   // FACES: toneMapped off -> no tone-map grey on white faces
  return m;
}
/** BLEND - LOCAL LIGHT: practical lights (a lantern, a lamp, a fire) add their colour to cards near them, so a character lit by a lamp
 *  IS lit by it (same light space as the set; a card that ignores the lamp beside it reads as pasted on). The set registers its
 *  practicals every frame with setLocalLights([{p, c, i, r}]) before the characters render (same pattern as setWind). */
export type LocalLight = {p: [number, number, number]; c: string; i: number; r: number};
let LOCAL: LocalLight[] = [];
export const setLocalLights = (l: LocalLight[]) => { LOCAL = l; };
/** a fire / lamp registers itself for this frame (Fire in set/effects.tsx): the list restarts on the first call of each frame */
let LOCAL_F = -1;
export const addLocalLight = (f: number, l: LocalLight) => { if (f !== LOCAL_F) { LOCAL = []; LOCAL_F = f; } LOCAL.push(l); };
export function localLightAt(q: [number, number, number]): string | undefined {
  const acc = new THREE.Color(0, 0, 0); let any = false;
  for (const L of LOCAL) { const d = Math.hypot(L.p[0] - q[0], L.p[1] - q[1], L.p[2] - q[2]), w = L.i * Math.pow(cl(1 - d / L.r), 2); if (w > 0.01) { acc.add(new THREE.Color(L.c).multiplyScalar(w)); any = true; } }
  if (!any) return undefined;
  const qz = (v: number) => Math.round(Math.min(1, v) * 24) / 24;   // quantised: a bounded material cache
  return '#' + new THREE.Color(qz(acc.r), qz(acc.g), qz(acc.b)).getHexString();
}
const AddCtx = React.createContext<string | undefined>(undefined);
const Part: React.FC<{p: PartTex; x?: number; y?: number; z?: number; sx?: number; sy?: number; far?: boolean}> = ({p, x = 0, y = 0, z = 0, sx = 1, sy = 1, far}) => {
  const add = React.useContext(AddCtx);
  return <mesh geometry={unit} material={mat(p, far, add)} position={[(p.w / 2 - p.ax) * sx + x, (p.ay - p.h / 2) * sy + y, z]} scale={[p.w * sx, p.h * sy, 1]} layers={NOINK} userData={{pk: p.key + (far ? '#far' : '')}} />;
};
/** BLEND - CAST SHADOW: cards are flat, so an invisible 3D body (legs, torso, head at the pose's real heights) casts the character's
 *  shadow onto grass, stumps and props, like the hidden shadow casters of HD-2D games. The blob stays as the contact shadow. */
const proxyMat = new THREE.MeshBasicMaterial({colorWrite: false, depthWrite: false});
const capGeo = new THREE.CapsuleGeometry(1, 1, 4, 10), ballGeo = new THREE.SphereGeometry(1, 12, 8);
const discGeo = new THREE.CylinderGeometry(1, 1, 1, 18);
const ShadowProxy: React.FC<{p: V3; hip: number; S: number; head: number; seated: boolean; hat?: boolean}> = ({p, hip, S, head, seated, hat}) => (
  <group position={p}>
    {[-1, 1].map((sx) => <mesh key={sx} geometry={capGeo} material={proxyMat} castShadow position={[sx * 0.05 * S, hip / 2, seated ? 0.12 * S : 0]} scale={[0.038 * S, Math.max(0.01, hip / 2 - 0.038 * S), 0.038 * S]} />)}
    <mesh geometry={capGeo} material={proxyMat} castShadow position={[0, hip + 0.24 * S, 0]} scale={[0.16 * S, 0.14 * S, 0.1 * S]} />
    <mesh geometry={ballGeo} material={proxyMat} castShadow position={[0, head, 0]} scale={[0.24 * S, 0.24 * S, 0.2 * S]} />
    {hat && <mesh geometry={discGeo} material={proxyMat} castShadow position={[0, head + 0.1 * S, 0]} scale={[0.34 * S, 0.02 * S, 0.34 * S]} />}
  </group>);
const IF: React.FC<{t: InkFill; sy?: number; far?: boolean; z?: number}> = ({t, sy = 1, far, z = 0}) => <><Part p={t.ink} sy={sy} far={far} z={z} /><Part p={t.fill} sy={sy} far={far} z={z + 0.0015} /></>;

const ZT: Record<View, {lL: number; lR: number; body: number; aL: number; aR: number; head: number}> = {
  front: {lL: 0, lR: 0.0004, body: 0.012, aL: 0.02, aR: 0.026, head: 0.036},
  side: {lL: -0.009, lR: 0.004, body: 0.012, aL: -0.004, aR: 0.026, head: 0.036},
  back: {lL: 0, lR: 0.0004, body: 0.012, aL: 0.003, aR: 0.006, head: 0.036},
};

/** SEATED CARD DEPTH: a flat card on a seat is partly behind the seat's front (roots, rim) and loses its shins. The card is slid
 *  SEAT_FRONT m toward the camera along the camera ray and shrunk by the same ratio: identical on screen, but in front of the seat.
 *  Props held by a seated character must use the same transform (cardScreenSlide) so they stay in the hand. */
export const SEAT_FRONT = 0.35;
export function cardScreenSlide(c: PersonP, cam: THREE.Vector3): number {
  if (!c.sit || c.sit === true) return 1; const k = sm(c.sit.k ?? 1); if (k <= 0) return 1;
  const d = Math.hypot(c.p[0] - cam.x, c.p[1] - cam.y, c.p[2] - cam.z); return Math.max(0.5, 1 - (SEAT_FRONT * k) / Math.max(0.5, d));
}
export const slidePoint = (q: THREE.Vector3, cam: THREE.Vector3, s: number) => cam.clone().add(q.clone().sub(cam).multiplyScalar(s));
/** the shovel in the hands of a digging character: tip on the floor, shaft through both hands (same digKin as the pose). The world's own `shovel` object is hidden (vis) while it is in the hands. */
const DigTool: React.FC<{f: number; hip: number}> = ({f, hip}) => {
  const d = digKin(f / 30, hip);
  return <group position={[d.tip[0], d.tip[1], 0]} rotation={[0, 0, d.th]}><group scale={[1.8, 1, 1.8]}><Mdl src="shovel" p={[0, 0, 0]} h={DIG_L} ry={0} /></group></group>;
};
export const Character: React.FC<{c: PersonP; f: number; cam: THREE.Vector3; vel?: THREE.Vector3 | null}> = ({c, f, cam, vel}) => {
  const L = LOOKS[c.who], S = L.scale ?? 1, hk = L.headK ?? 1, big = !!L.bigArms;
  const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]);
  // ---- view from motion relative to the camera: across = side view (facing the way it moves), toward = front, away = back
  let view: View = c.view && c.view !== 'auto' ? c.view : 'front', dir = c.dir ?? 1;
  const sp = vel ? Math.hypot(vel.x, vel.z) : 0;
  if (vel && sp > 0.0015) {
    const vx = (vel.x * Math.cos(yaw) - vel.z * Math.sin(yaw)) / sp, vz = (vel.x * Math.sin(yaw) + vel.z * Math.cos(yaw)) / sp;
    if (!c.view || c.view === 'auto') view = Math.abs(vx) > 0.6 ? 'side' : vz >= 0 ? 'front' : 'back';
    if (c.dir === undefined) dir = vx >= 0 ? 1 : -1;
  }
  if (view !== 'side' && c.dir === undefined) dir = 1;
  const p = computePose(c, f, view, dir, cam);
  // SECONDARY MOTION (chars/secondary.ts): hair, tie and coat tails trail the root's velocity (position function at f-24 .. f+1, closed-form springs)
  const roots = c.bg ? null : rootTrack(), sec = roots ? secAngles((g) => { const q = roots(g, c.who, c.seed) ?? c.p; return q[0] * Math.cos(yaw) - q[2] * Math.sin(yaw); }, f, dir) : null;
  const side = view === 'side', back = view === 'back', sg = side ? 1 : -1, Z = ZT[view];
  // ---- textures (cached)
  // how far a limb of the tall cast bows, from how bent its joint is: three steps, so few textures are drawn
  const bow = (bend: number) => TALL ? Math.round(Math.max(-1, Math.min(1, -bend / 1.0)) * 2) / 2 * 0.016 : 0;
  const thigh = limbTex('leg', SK.T), shin = limbTex('shin', SK.S),   /* SHAPE: tapered lower segments */ foot = footTex(side ? 'side' : 'front', L.shoe ?? '#2a1d1a', L.outfit === 'dress');
  const ua = limbTex(big ? 'bigU' : 'arm', SK.UA, FACE), fa = limbTex(big ? 'bigF' : 'fore', SK.FA, FACE);
  const ex = EXPR[p.expr], eyeK = p.blink && ex.e !== 'closed' && ex.e !== 'happy' ? (ex.e === 'wink' ? 'wink' : 'blink') : ex.e;
  // ---- ground solve: the lower foot stays on the floor
  const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
  const hipY = Math.max(drop(p.lL), drop(p.lR)) + p.y;
  const torsoRot = -p.lean + p.tilt;
  const leg = (l: Leg, s: number, x: number, z: number, far: boolean) => (
    <group position={[x, 0, z]} rotation={[0, 0, s * l[0]]}>
      <IF t={TALL ? limbTex('leg', SK.T, FACE, bow(s * l[1])) : thigh} sy={1 - l[3]} far={far} />
      <group position={[0, -SK.T * (1 - l[3]), 0]} rotation={[0, 0, s * l[1]]}>
        <IF t={TALL ? limbTex('shin', SK.S, FACE, bow(s * l[1])) : shin} far={far} />
        <group position={[0, -SK.S, 0]} rotation={[0, 0, -s * (l[0] + l[1]) + s * l[2]]}><IF t={foot} far={far} z={0.0002} /></group>
      </group>
    </group>);
  const arm = (a: Arm, s: number, x: number, z: number, far: boolean, st: number, hand: HandK, basket: boolean) => {
    const ht = handTex(hand, big, FACE), ft = fingersTex(hand, big, FACE), comp = -(torsoRot + s * (a[0] + a[1] + a[2]));
    return (
      <group position={[x, SK.SY * p.tsy + p.sh, z]} rotation={[0, 0, s * a[0]]}>
        <IF t={TALL && !big ? limbTex('arm', SK.UA, FACE, bow(s * a[1])) : ua} sy={st} far={far} />
        <group position={[0, -SK.UA * st, 0]} rotation={[0, 0, s * a[1]]}>
          <IF t={TALL && !big ? limbTex('fore', SK.FA, FACE, bow(s * a[1])) : fa} sy={st} far={far} />
          <group position={[0, -SK.FA * st, 0]} rotation={[0, 0, s * a[2]]}>
            <IF t={ht} far={far} z={0.0004} />
            {ft && <IF t={ft} far={far} z={0.0009} />}
            {basket && <group rotation={[0, 0, comp + p.swing]}><Part p={basketTex()} z={-0.0012} far={far} /></group>}
          </group>
        </group>
      </group>);
  };
  const shx = side ? [-0.025, 0.02] : [-SK.SX, SK.SX], hipx = side ? [-0.012, 0.012] : [-SK.HX, SK.HX];
  const hv: View = c.head3q && view !== 'back' ? 'front' : view;   // the head may face the camera a little more than the body does
  const turn = hv === 'side' ? 1.15 : p.turn, rx = SK.RX * hk, ry = SK.RY * hk;
  const hat = hatTex(c.who, hv);
  const drip = (f * 0.004) % 0.09;
  const sl = cardScreenSlide(c, cam), gp = sl === 1 ? c.p : slidePoint(new THREE.Vector3(...c.p), cam, sl).toArray() as V3;
  const sy0 = S * p.sq, hipW = hipY * sy0, headW = (hipY + SK.NECK * p.tsy + SK.HC * hk * HEAD) * sy0;
  const quarter = TALL && !side && !back && (!!c.head3q || Math.abs(turn) > 0.4), faceView = quarter ? '3q' as const : hv;
  const add = localLightAt([c.p[0], c.p[1] + headW * 0.6, c.p[2]]);
  // in bed: c.p is the top of the pillow; the body is under the blanket, so only a tilted head and two resting hands are drawn (dir 1 = body to screen right)
  if (c.act === 'lying_in_bed') return (<AddCtx.Provider value={add}>
    <group position={gp} rotation={[0, yaw, 0]} scale={sl}><group scale={[dir * S, S, S]}>
      <group position={[0, ry * 0.8, Z.head]} rotation={[0, 0, 0.52]}>
        <Part p={headTex(c.who, view)} />
        <group position={[0, p.lookY * hk, 0.002]} scale={[hk, hk, 1]}>
          <Part p={eyesTex(eyeK, 0)} y={-0.004} z={0.001} />
          <Part p={browsTex(ex.b)} y={0.066} z={0.0015} />
          <Part p={mouthTex(ex.m, p.vis)} y={-0.112} z={0.001} />
          <Part p={accTex(c.who)} z={0.002} />
        </group>
      </group>
      {[[0.34, 0.1], [0.46, 0.07]].map(([hx, hy], i) => <group key={i} position={[hx, hy, Z.head + 0.004 + i * 0.002]} rotation={[0, 0, 1.25 + i * 0.2]}>
        <IF t={fa} />
        <group position={[0, -SK.FA, 0]}><IF t={handTex('open', big, FACE)} z={0.0004} /></group>
      </group>)}
    </group></group>
  </AddCtx.Provider>);
  return (<AddCtx.Provider value={add}>
    {!c.bg && <ShadowProxy p={c.p} hip={hipW} S={S} head={headW} seated={!!c.sit} hat={!!hat} />}
    <group position={gp} rotation={[0, yaw, 0]} scale={sl}>
      <mesh geometry={blobGeo} material={blobMat()} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]} scale={[0.78 * S, 0.42 * S, 1]} renderOrder={1} />
      <group scale={[dir * S / Math.sqrt(p.sq), S * p.sq, S]}>
        <group position={[0, hipY, 0]}>
          <group position={[c.sit ? p.x : 0, 0, 0]}>{/* seated, the hips go back onto the seat and the legs start at the hips: without this a gap opens between body and thigh */}
            {leg(p.lL, sg, hipx[0], Z.lL, side)}
            {leg(p.lR, 1, hipx[1], Z.lR, false)}
          </group>
          {c.act === 'dig' && <group position={[0, 0, 0.015]}><DigTool f={c.lf ?? f} hip={hipY} /></group>}
          <group position={[p.x, 0, 0]} rotation={[0, 0, torsoRot]}>
            {sec && hasTails(c.who) && (view === 'side' ? [-0.6] : [-1, 1]).map((k) => { const [tx, ty] = tailPos(c.who, view); return <group key={k} position={[tx * k, -ty * p.tsy, Z.body - 0.002]} rotation={[0, 0, sec.tail]}><Part p={tailTex(c.who)} /></group>; })}
            <Part p={bodyTex(c.who, view)} z={Z.body} sy={p.tsy} />
            {sec && hasTie(c.who, view) && (() => { const [tx, ty] = tiePos(view); return <group position={[tx, -ty * p.tsy, 0]}><Part p={tiePatchTex(c.who, view)} z={Z.body + 0.0008} sy={p.tsy} /><group rotation={[0, 0, sec.tie]}><Part p={tieTex(c.who)} z={Z.body + 0.0014} /></group></group>; })()}
            {arm(p.aL, sg, shx[0], Z.aL, side, p.stL, p.hL, false)}
            {arm(p.aR, 1, shx[1], Z.aR, false, p.stR, p.hR, !!c.basket)}
            <group position={[0, SK.NECK * p.tsy + p.sh * 0.6 + p.hy, Z.head]} rotation={[0, 0, p.hd]}>
              <group scale={[HEAD, HEAD, 1]}><group position={[0, SK.HC * hk, 0]}>
                <Part p={headTex(c.who, faceView, Math.sign(turn) || 1)} />
                {sec && !hairHides(c.who) && (hairIsLock(c.who)
                  ? (side ? [-0.9] : [-1, 1]).map((k) => <group key={k} position={[rx * 0.98 * k, -ry * 0.1, -0.0025]} rotation={[0, 0, sec.hair]}><Part p={hairTex(c.who)} /></group>)
                  : <group position={[side ? -rx * 0.3 : rx * 0.12, ry * 0.88, -0.0025]} rotation={[0, 0, -sec.hair]}><Part p={hairTex(c.who)} /></group>)}
                {/* FACES: 3/4 turn - features slide up to ~0.16 m*turn toward the look side and compress; eyes sit low and close under the brows */}
                {!back && <group position={[(hv === 'side' ? 0.12 : quarter ? 0.07 : 0.16) * turn * hk, p.lookY * hk, 0.002]} scale={[hk * (1 - 0.22 * Math.min(1, Math.abs(turn))), hk, 1]}>
                  <Part p={eyesTex(eyeK, p.look * 2.2)} x={p.look * 0.024} y={-0.004} z={0.001} />
                  <Part p={browsTex(ex.b)} x={p.look * 0.014} y={0.066 + p.brow} z={0.0015} />
                  <Part p={mouthTex(ex.m, p.vis)} x={p.look * 0.016 + (hv === 'side' ? 0.012 : 0)} y={-0.112} z={0.001} sx={p.ms?.[0]} sy={p.ms?.[1]} />
                  <Part p={accTex(c.who)} z={0.002} />
                </group>}
                {hat && <Part p={hat} y={p.hat} x={side ? 0.01 : 0} z={0.006} />}
                {p.sweat > 0.5 && !back && <Part p={sweatTex()} x={rx * 0.92} y={ry * 0.45 - drip} z={0.008} />}
              </group></group>
            </group>
          </group>
        </group>
      </group>
    </group>
  </AddCtx.Provider>);
};
