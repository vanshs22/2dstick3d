// BODY LOGIC (seats + hand contact). Hard gates:
//   SEAT     a person flagged seated with no seat under them, hips not on the seat top (+-3 cm), hips outside the seat's footprint,
//            feet off the floor (floating / sunk > 3 cm) while sitting or getting up/down, or hips less than 0.15 m toward the camera
//            from the seat centre (the seat's front half would hide the legs of a flat card), or drawn facing the camera at all
//            (the body hides the bent legs: the sit reads as standing; seated people are drawn side-on, as the seat faces). Story: SEATS in solids.ts
//            {id: {p, top, r}} measured with tools/model_probe.py (raycast seat top) - never a guessed height.
//   CONTACT  on a grab frame the hand is more than 4 cm from the prop's grab point (on the character's card plane, as the camera sees it).
//            Story: CONTACTS in solids.ts [{f, who, hand, p}]. Held props must be PLACED from charPts().hand (no drift by construction).
import * as THREE from 'three';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, oldF, charPts, viewOf, applyCam, ASPECT} from '../camera/camera';
import {computePose, SEAT_CUSHION} from '../chars/rig';
import {SK, LOOKS} from '../chars/charparts';
import {pathAt} from '../set/world';
import * as STORY from '@story/solids';
type Seat = {p: [number, number, number]; top: number; r: number; path?: [number, number, number][]};
type Contact = {f: number; who: string; hand: 'L' | 'R'; p: [number, number, number]};
const SEATS: Record<string, Seat> = (STORY as any).SEATS ?? {};
const CONTACTS: Contact[] = (STORY as any).CONTACTS ?? [];
export type BodyIssue = {kind: 'SEAT' | 'CONTACT'; key: string; f: number; msg: string};
export function body(): BodyIssue[] {
  const out: BodyIssue[] = [];
  for (let fr = 0; fr < TOTAL; fr++) {
    const rt = fr / 30, f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt);
    st.people.forEach((p, i) => {
      if (!p.sit || p.sit === true) return;
      const k = p.sit.k ?? 1, S = LOOKS[p.who].scale ?? 1, {view, dir} = viewOf(p, c.p, vel[i]), pose = computePose(p, f, view, dir, c.p);
      const feet = pose.y * S * pose.sq;   // ground solve: the lowest foot sits at p.y (rig units) above the floor
      if (Math.abs(feet) > 0.03) out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} feet ${feet > 0 ? 'off' : 'into'} the floor by ${Math.abs(feet).toFixed(2)} m (sit k=${k.toFixed(2)})`});
      if (k < 0.999) return;
      let s = p.sit.id ? SEATS[p.sit.id] : undefined;
      /* a seat on a moving object (car) follows its path */
      if (s?.path) { const q = pathAt({path: s.path} as any, rt), q0 = pathAt({path: s.path} as any, 0); s = {...s, p: [s.p[0] + q.x - q0.x, s.p[1], s.p[2] + q.z - q0.z]}; }
      if (!s) { out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} seated on unknown seat '${p.sit.id}' (add it to SEATS)`}); return; }
      if (Math.abs(p.sit.y - s.top) > 0.03) out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} sit.y ${p.sit.y.toFixed(2)} but ${p.sit.id} top is ${s.top.toFixed(2)}`});
      if (Math.hypot(p.p[0] - s.p[0], p.p[2] - s.p[2]) > s.r) out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} hips off ${p.sit.id} (${Math.hypot(p.p[0] - s.p[0], p.p[2] - s.p[2]).toFixed(2)} m from its centre)`});
      // a card seated facing the camera hides its bent legs behind its body: it reads as standing (first tea-bag review)
      if (view === 'front') out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} sits facing the camera: the sit reads as standing. Turn ${p.sit.id} side-on to the camera (ry near +-pi/2) so the side view shows the bent legs`});
      // a card seated at the seat centre is hidden from the hips down by the seat's front half: sit on the camera-facing edge
      if (view === 'front') { const dx = c.p.x - s.p[0], dz = c.p.z - s.p[2], n = Math.hypot(dx, dz) || 1, fwd = ((p.p[0] - s.p[0]) * dx + (p.p[2] - s.p[2]) * dz) / n;
        const cam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80); applyCam(cam, c); const nd = new THREE.Vector3(p.p[0], 0.3, p.p[2]).project(cam);
        if (fwd < 0.15 && nd.z < 1 && Math.abs(nd.x) < 1 && Math.abs(nd.y) < 1) out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} sits ${fwd.toFixed(2)} m toward the camera from ${p.sit.id}'s centre: the seat hides the legs (sit on the front edge, >= 0.15 m)`}); }
      const hip = charPts(p, f, c.p, vel[i]).hips.y;
      if (Math.abs(hip - (s.top + SEAT_CUSHION)) > 0.03) out.push({kind: 'SEAT', key: c.key, f: fr, msg: `${p.who} hip y ${hip.toFixed(2)} not on ${p.sit.id} (${(s.top + SEAT_CUSHION).toFixed(2)})`});
    });
  }
  for (const ct of CONTACTS) {
    const rt = ct.f / 30, f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt), i = st.people.findIndex((q) => q.who === ct.who);
    if (i < 0) { out.push({kind: 'CONTACT', key: c.key, f: ct.f, msg: `${ct.who} not on stage`}); continue; }
    const q = charPts(st.people[i], f, c.p, vel[i]), h = ct.hand === 'L' ? q.handL : q.handR, P = st.people[i].p;
    // the prop point as seen on the character's plane (same projection the REACH IK uses)
    const yaw = Math.atan2(c.p.x - P[0], c.p.z - P[2]), n = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)), t = new THREE.Vector3(...ct.p);
    const den = t.clone().sub(c.p).dot(n), k = new THREE.Vector3(P[0], 0, P[2]).sub(c.p).dot(n) / den, tp = c.p.clone().add(t.clone().sub(c.p).multiplyScalar(k));
    const d = h.distanceTo(tp);
    if (d > 0.04) out.push({kind: 'CONTACT', key: c.key, f: ct.f, msg: `${ct.who} ${ct.hand} hand ${d.toFixed(3)} m from the grab point`});
  }
  return out;
}
