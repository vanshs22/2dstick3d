// Fixture for reach2 (two-hand IK) and the sit poses. Runs on the _bodytest video (a kettle lift + three seated poses): tools/bodytest.sh
import assert from 'node:assert';
import * as THREE from 'three';
import {stage, velocities} from '../../../core/staging';
import {camAt, oldF, charPts, viewOf} from '../../../camera/camera';
import {computePose, elbowAngle, ELBOW_MIN, assignGrips, SEAT_CUSHION} from '../../../chars/rig';
import {probeOf, seatM, carry2, gripsAt, HOLD_Y} from '../../../plan/plan';
import {RS} from '../../../set/kit';
import {body, handMisses} from '../../check_body';
import * as STORY from '@story/solids';
import * as ST from '@story/stage';
const WORLD = (STORY as any).SEATS as Record<string, {top: number}>, CONTACTS = (STORY as any).CONTACTS as any[];
const world = (ST as any).WORLD.places.studio.objects as any[];
const obj = (id: string) => world.find((o) => o.id === id);
const near = (a: number, b: number, tol: number, m: string) => assert(Math.abs(a - b) <= tol, `${m}: ${a} vs ${b} (tol ${tol})`);

// ---- 1. catalog probes -> grips and seat heights (pure) ----
const kp = probeOf(obj('kettle'))!;
assert(kp.grip && kp.grip.length === 2, 'kettle has two grips');
near(kp.k, 0.5 / 0.305, 1e-6, 'kettle probe scale = placed h / catalog h');
assert(kp.grip[0][1] > 0 && kp.grip[0][1] < kp.top_y, 'a grip is at body height, inside the top');
near(seatM(obj('chair_0'))!, 0.447, 0.002, 'painted chair seat_y from the probe (no seat in the plan)');
near(seatM({...obj('chair_0'), h: 0.956 * 2})!, 0.894, 0.003, 'a chair drawn twice as high has twice the seat height');
near(WORLD['chair_0'].top, 0.447 * RS, 0.002, 'SEATS top = seat_y * RS');
assert.strictEqual(seatM({...obj('chair_0'), seat: 0.5})!, 0.5, 'a seat in the plan wins over the probe');

// ---- 2. carry2: the object follows the hands, the grips straddle the hold point across the body ----
const rest = {p: [-7, 0.54, 3.6] as [number, number, number], ry: 0}, hold = (): [number, number, number] => [-7, HOLD_Y, 4.08];
for (const t of [0, 1.1, 1.4, 1.8, 2.5, 5.9, 6.3, 6.8, 8]) {
  const c = carry2(kp, rest, hold, null, 1, 6, t), [a, b] = gripsAt(kp, c.p, c.ry);
  if (t >= 1.8 && t <= 6) { near((a[0] + b[0]) / 2, -7, 1e-6, `t=${t} grip midpoint x on the hold point`); near((a[1] + b[1]) / 2, HOLD_Y, 1e-6, `t=${t} grip height`); near(a[2], b[2], 1e-6, 'grip axis across the body (same z)'); }
  assert(c.hands >= 0 && c.hands <= 1, 'hand weight 0..1');
}
near(carry2(kp, rest, hold, null, 1, 6, 8).p[1], 0.54, 1e-9, 'set back on the counter'); near(carry2(kp, rest, hold, null, 1, 6, 0).hands, 0, 1e-9, 'hands off before the contact');

// ---- 3. frames of the _bodytest video ----
let nHold = 0, nSit = 0, worstElbow = 9, worstMiss = 0;
const side = new Map<string, {lean: number; aL0: number; thigh: number; dir: number; hip: number}>();
for (let fr = 0; fr < 400; fr += 3) {
  const rt = fr / 30, f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt);
  st.people.forEach((p, i) => {
    const {view, dir} = viewOf(p, c.p, vel[i]), pose = computePose(p, f, view, dir, c.p), q = charPts(p, f, c.p, vel[i]);
    if (p.reach2 && (p.reach2.k ?? 1) >= 0.999) {   // both hands on the grips: each within 1.5 cm, elbows open
      nHold++; for (const m of handMisses(q, p.p, c.p, {hand: 'both', p: p.reach2.pA, p2: p.reach2.pB})) { worstMiss = Math.max(worstMiss, m.d); assert(m.d < 0.015, `f${fr} ${m.hand} hand ${m.d.toFixed(3)} m from its grip`); }
      for (const a of [pose.aL, pose.aR]) { worstElbow = Math.min(worstElbow, elbowAngle(a)); assert(elbowAngle(a) >= ELBOW_MIN - 1e-6, `f${fr} elbow ${(elbowAngle(a) * 57.3).toFixed(0)} deg < 35`); }
      const g = assignGrips(p.reach2.pA, p.reach2.pB, p.p, c.p); assert(q.handL.distanceTo(q.handR) > 0.02 || g.L === g.R, 'two separate hands');
    }
    if (p.sit && p.sit !== true && p.sit.k === 1) {
      nSit++; assert.strictEqual(view, 'side', `${p.who} is drawn in profile`);
      near(q.hips.y, WORLD[p.sit.id!].top + SEAT_CUSHION, 0.01, `f${fr} ${p.who} hips on ${p.sit.id}`);
      if (fr >= 150) { assert(elbowAngle(pose.aL) >= ELBOW_MIN && elbowAngle(pose.aR) >= ELBOW_MIN, `${p.who} seated elbows open`); side.set(p.act!, {lean: pose.lean, aL0: pose.aL[0], thigh: pose.lL[0], dir, hip: q.hips.y}); }
    }
  });
}
assert(nHold > 20 && nSit > 20, `enough frames checked (${nHold} hold, ${nSit} sit)`);
const d = side.get('sit_desk')!, b = side.get('sit_lean_back')!, s = side.get('sit_side')!;
assert(d.thigh * d.dir > 0.3 && b.thigh * b.dir > 0.3 && s.thigh * s.dir > 0.3, 'thighs point the way the seat faces (toward the desk)');
assert(d.lean > 0.1, 'sit_desk leans toward the desk'); assert(b.lean < -0.15, 'sit_lean_back leans back'); assert(Math.abs(s.lean) < 0.05 && s.aL0 < -0.05, 'sit_side: upright, one arm back over the chair');

// a crate on the floor is below the arms' reach: it stays a plain carry (no reach2, HELD without a yaw)
{ const st = stage(oldF(4)); assert(!st.people.find((p) => p.who === 'woman')!.reach2, 'floor crate: no reach2'); assert.strictEqual(((ST as any).HELD(oldF(4)).crate_floor as number[]).length, 3, 'floor crate: legacy carry'); }
// ---- 4. the CONTACT gate checks BOTH hands ----
const iss = () => body().filter((x) => x.kind === 'CONTACT');
assert.deepStrictEqual(body().map((x) => `${x.kind} ${x.msg}`), [], 'the fixture video has no SEAT / CONTACT issue');
const fr = 114, rt = fr / 30, f = oldF(rt), P = stage(f).people.find((p) => p.who === 'goldman')!.reach2!, SHIFT = 0.15;
const g = assignGrips(P.pA, P.pB, stage(f).people.find((p) => p.who === 'goldman')!.p, camAt(rt).p);
CONTACTS.push({f: fr, who: 'goldman', hand: 'both', p: g.R, p2: g.L}); assert.strictEqual(iss().length, 0, 'both hands on their grips: pass');
CONTACTS.length = 0; CONTACTS.push({f: fr, who: 'goldman', hand: 'both', p: g.R, p2: [g.L[0] - SHIFT, g.L[1], g.L[2]]});   // the left grip is 15 cm off: the left hand floats
const bad = iss(); console.log(bad.map((x) => x.msg).join('\n'));
assert(bad.length === 1 && /left hand/.test(bad[0].msg), 'a floating left hand fails CONTACT (and only the left one)');
CONTACTS.length = 0; CONTACTS.push({f: fr, who: 'goldman', hand: 'both', p: [g.R[0] + SHIFT, g.R[1], g.R[2]], p2: g.L}); const bad2 = iss();
assert(bad2.length === 1 && /right hand/.test(bad2[0].msg), 'a floating right hand fails CONTACT');
console.log(`worst hand miss ${(worstMiss * 100).toFixed(2)} cm over ${nHold} hold frames, smallest elbow ${(worstElbow * 57.3).toFixed(0)} deg`);
console.log('BODYTEST PASS');
