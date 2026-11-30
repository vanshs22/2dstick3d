// OUR MOTION LIBRARY (copied into every kit video by tools/kit_scaffold.mjs). Human hand motions as pure functions of time:
// min-jerk easing, curved paths (a hand never travels in a straight line), anticipation and settle, props driven by an object STATE
// (HELD in the fingers, ON the pad, FALLING into a slot, PLACED on the car), so nothing hangs, floats or appears from nowhere.
// Output: hand targets in WORLD space (the rig's applyHands IK reaches them), prop transforms, meter parameters.
// Screen-right is world -x for the street cameras (they look along +z), so a hand on the screen-right side is at x - dx.
export type V3 = [number, number, number];
export type HandPose = 'fist' | 'open' | 'point' | 'thumb';
export type Out = {hand?: {L?: V3; R?: V3; pose?: HandPose}; props?: {prop: string; p: V3; rot?: number; prog?: number; state?: string}[]; meterCoin?: number; meterRise?: number; look?: V3};
const cl = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const mj = (t: number) => { t = cl(t); return t * t * t * (t * (6 * t - 15) + 10); };          // minimum-jerk ease: zero speed and acceleration at both ends
export const seg = (t: number, a: number, b: number) => mj((t - a) / Math.max(1e-6, b - a));
const mix = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];
const arc = (a: V3, b: V3, u: number, lift: number): V3 => { const p = mix(a, b, u); p[1] += lift * Math.sin(Math.PI * u); return p; };   // curved path: the hand rises on the way
const add = (a: V3, d: V3): V3 => [a[0] + d[0], a[1] + d[1], a[2] + d[2]];
const sgn = (side: 'L' | 'R') => (side === 'R' ? -1 : 1);       // world x offset of the screen-right (R) / screen-left (L) arm
export const rest = (o: V3, side: 'L' | 'R'): V3 => [o[0] + sgn(side) * 0.17, o[1] + 0.52, o[2] - 0.04];   // hand hanging relaxed at the hip

/** A coin is held in the fingers, lifted on an arc to the slot, pushed in, released (it drops into the slot), the hand returns. dur about 1.8 s */
export function coinInsert(t: number, o: V3, p: {slot: V3; side: 'L' | 'R'; dur?: number}): Out {
  const D = p.dur ?? 1.8, u = t / D, r0 = rest(o, p.side), hover = add(p.slot, [0, 0.03, -0.10]), slot = add(p.slot, [0, -0.01, -0.03]);
  let h: V3, coin = true, mc = 0;
  if (u < 0.30) h = arc(r0, hover, seg(u, 0, 0.30), 0.07);                                 // lift with a small arc, coin pinched between the fingers
  else if (u < 0.40) h = add(hover, [0, 0.004 * Math.sin((u - 0.30) * 60), 0]);            // a short aim: the hand settles
  else if (u < 0.52) h = mix(hover, slot, seg(u, 0.40, 0.52));                            // push the coin to the slot
  else { h = arc(slot, r0, seg(u, 0.56, 1), 0.05); if (u >= 0.54) coin = false; }          // release: the coin leaves the fingers, the hand retracts
  const cp = coin ? add(h, [0, 0.025, -0.015]) : slot;
  if (u >= 0.52) mc = seg(u, 0.52, 0.80);                                                  // the meter's own nickel drops into the slot
  return {hand: {[p.side]: h, pose: 'fist'} as any, props: coin ? [{prop: 'coin', p: cp, state: 'HELD'}] : [], meterCoin: mc, look: p.slot};
}

/** Writing a ticket: pad held at the chest by the off hand, the pen hand follows the SAME lines the pad draws (tip = line head), a lift between lines. */
export const PAD_W = 0.21, PAD_H = 0.26;
export const padLines = (n = 5): [number, number][][] => Array.from({length: n}, (_, i) => { const v = 0.34 + i * 0.105, len = 0.5 + 0.28 * ((i * 37) % 10) / 10; return Array.from({length: 14}, (_, j) => [0.13 + (len * j) / 13, v + 0.012 * Math.sin(j * 1.7 + i)] as [number, number]); });
export function writeTicket(t: number, o: V3, p: {dur: number; pad?: V3; lines?: number; penSide?: 'L' | 'R'}): Out {
  const n = p.lines ?? 5, pen = p.penSide ?? 'R', off = pen === 'R' ? 'L' : 'R', pc = p.pad ?? add(o, [0.03, 0.80, -0.12]), L = padLines(n), u = cl(t / p.dur), per = 1 / n;
  const li = Math.min(n - 1, Math.floor(u / per)), lu = (u - li * per) / per, writing = lu < 0.82;                     // 82 % writing, 18 % carriage return (pen lifted)
  const line = L[li], k = writing ? lu / 0.82 : 1, idx = Math.min(line.length - 1, Math.floor(k * (line.length - 1))), fr = k * (line.length - 1) - idx;
  const a = line[idx], b = line[Math.min(line.length - 1, idx + 1)], uv: [number, number] = writing ? [a[0] + (b[0] - a[0]) * fr, a[1] + (b[1] - a[1]) * fr] : mix([line[line.length - 1][0], line[0][1], 0], [L[Math.min(n - 1, li + 1)][0][0], L[Math.min(n - 1, li + 1)][0][1], 0], seg(lu, 0.82, 1)).slice(0, 2) as [number, number];
  const tip: V3 = [pc[0] - (uv[0] - 0.5) * PAD_W, pc[1] + (0.5 - uv[1]) * PAD_H, pc[2] - (writing ? 0.012 : 0.04)];   // pad-local u runs to screen-right = world -x
  const prog = li / n + (writing ? (lu / 0.82) / n * 0.82 + 0 : 1 / n * 0.82) ;                                         // drawn fraction of the sheet
  const penHand = add(tip, [-0.04, 0.045, -0.02]), padHand = add(pc, [(off === 'L' ? 1 : -1) * (PAD_W / 2 - 0.015), -PAD_H / 2 + 0.05, -0.03]);
  const hand: any = {pose: 'fist'}; hand[pen] = penHand; hand[off] = padHand;
  return {hand, props: [{prop: 'pad', p: pc, prog: cl(prog), state: 'ON_PAD'}, {prop: 'pen', p: tip, rot: -0.75, state: 'HELD'}], look: pc};
}

/** Tear the ticket off, carry it (it hangs from the pinched corner), tuck it under the wiper at `place`, step back. t0..: tear 0.9 s, carry until `carryEnd`, place 0.9 s, retract 0.5 s. */
export function tearPlace(t: number, o: V3, p: {pad?: V3; place: V3; carryEnd: number; side?: 'L' | 'R'}): Out {
  const side = p.side ?? 'R', pc = p.pad ?? add(o, [0.03, 0.80, -0.12]), corner: V3 = add(pc, [sgn(side) * (PAD_W / 2 - 0.02), PAD_H / 2 - 0.02, -0.02]), pull: V3 = add(corner, [sgn(side) * 0.07, 0.07, -0.06]);
  const carry = (tt: number): V3 => add(rest(o, side), [0, 0.2 + 0.012 * Math.sin(tt * 11), -0.04]), place: V3 = add(p.place, [0, 0.02, -0.05]), tEnd = p.carryEnd, tPlace = tEnd + 0.9;
  let h: V3, state = 'ON_PAD';
  if (t < 0.4) h = arc(rest(o, side), corner, seg(t, 0, 0.4), 0.05);                         // reach the corner of the sheet
  else if (t < 0.9) { h = mix(corner, pull, seg(t, 0.4, 0.9)); state = t > 0.7 ? 'TORN' : 'ON_PAD'; }   // pull: the sheet tears off with a small recoil
  else if (t < 1.4) { h = arc(pull, carry(t), seg(t, 0.9, 1.4), 0.03); state = 'HELD'; }
  else if (t < tEnd) { h = carry(t); state = 'HELD'; }
  else if (t < tPlace) { h = arc(carry(tEnd), place, seg(t, tEnd, tPlace), 0.05); state = 'HELD'; }
  else { h = mix(place, rest(o, side), seg(t, tPlace + 0.15, tPlace + 0.65)); state = 'PLACED'; }
  const sheet = add(h, [sgn(side) * 0.0, -0.11, 0]), placedAt = add(p.place, [0, -0.06, -0.04]);
  const pos = state === 'PLACED' ? placedAt : state === 'ON_PAD' ? pc : sheet;
  const off: 'L' | 'R' = side === 'R' ? 'L' : 'R', padHand = add(pc, [sgn(off) * (PAD_W / 2 - 0.015), -PAD_H / 2 + 0.05, -0.03]), hold = t < 1.4, hand: any = {[side]: h, pose: 'fist'}; if (hold) hand[off] = padHand;   // the off hand keeps the pad until the sheet is away
  return {hand, props: [{prop: 'ticket', p: pos, state}, ...(hold ? [{prop: 'pad', p: pc, prog: 1, state: 'ON_PAD'}] : [])], look: p.place};
}

/** A wrench turns a bolt: the hand rocks on an arc around the bolt, the meter pops up out of its base as it is tightened. */
export function crank(t: number, o: V3, p: {bolt: V3; side: 'L' | 'R'; dur: number; turns?: number}): Out {
  const u = cl(t / p.dur), r0 = rest(o, p.side), n = p.turns ?? 4, th = 0.7 * Math.sin(Math.PI * 2 * n * seg(u, 0.18, 0.85)) * (u > 0.18 && u < 0.85 ? 1 : 0);
  const base = add(p.bolt, [0, 0.0, -0.08]), h = u < 0.18 ? arc(r0, add(base, [0.07, 0.0, 0]), seg(u, 0, 0.18), 0.05) : u > 0.85 ? arc(add(base, [0.07, 0, 0]), r0, seg(u, 0.85, 1), 0.05) : add(base, [0.07 * Math.cos(th), 0.07 * Math.sin(th), 0]);
  return {hand: {[p.side]: h, pose: 'fist'} as any, props: [{prop: 'wrench', p: h, rot: th, state: 'HELD'}], meterRise: seg(u, 0.25, 0.9), look: p.bolt};
}

/** envelope for the IK weight: eases in/out so the arm never snaps (0.15 s) */
export const envelope = (t: number, dur: number, ramp = 0.15) => Math.min(seg(t, 0, ramp), seg(dur - t, 0, ramp));
