// SET gates (hard), from the plan's world (stage.ts WORLD) and carried objects (stage.ts HELD):
//   SUPPORT  an object above the floor with no `on` (what it rests on), an `on` that is not an object of the same place, a bottom
//            that is not on that object's top (+-2 cm, or +-10 % of its own height when smaller; a model's top is measured
//            under the object with tools/model_probe.py, not taken from its box), or a centre outside that object's footprint. A floating silk bag passed
//            every gate in the first tea-bag animatic: objects were never checked against what holds them.
//   CARRY    a carried object (a 'both' contact) whose bottom is not on the carrier's lower hand (+-4 cm) or whose centre is more than
//            12 cm (horizontal) from the middle of the hands, as the shot camera sees them. The first animatic's crate hung at the
//            knees beside dangling arms while CONTACT passed: CONTACT only checks grab frames.
import * as THREE from 'three';
import {execFileSync} from 'node:child_process';
import * as ST from '@story/stage';
import {TOTAL} from '../core/clock';
import {camAt, oldF, charPts, applyCam, ASPECT} from '../camera/camera';
import {propsOf} from '../plan/plan';
import type {WorldPlan} from '../set/world';
type I = {kind: 'SUPPORT' | 'CARRY' | 'SETBLOCK' | 'CAMROOM'; key: string; f: number; msg: string};
export function setChecks(): I[] {
  const W = (ST as any).WORLD as WorldPlan | undefined, HELD = (ST as any).HELD as ((f: number) => Record<string, number[]>) | undefined, out: I[] = [];
  if (!W) return out;   // hand-written videos have no world plan
  const box = propsOf(W);
  for (const [pid, pl] of Object.entries(W.places)) for (const o of pl.objects) {
    if (o.kind === 'ground' || !box[o.id]) continue;
    const [c, s] = box[o.id], bottom = c[1] - s[1] / 2, on = (o as any).on as string | undefined;
    if (bottom < 0.01 || on === 'wall') continue;
    const P = (m: string) => out.push({kind: 'SUPPORT', key: pid, f: 0, msg: `${o.id}: ${m}`});
    if (!on) { P(`bottom ${bottom.toFixed(2)} above the floor with no "on" (name what it rests on)`); continue; }
    if (!pl.objects.some((q) => q.id === on) || !box[on]) { P(`on "${on}": not an object of ${pid}`); continue; }
    const [sc, ss] = box[on], so = pl.objects.find((q) => q.id === on)!, tol = Math.min(0.02, 0.1 * s[1]);   // a 6 cm sachet shows a 1 cm gap
    let top = sc[1] + ss[1] / 2;
    if (so.kind === 'model') {   // a model's real top under the object (a box top is the mesh's highest point: lids, rims and stacks are lower)
      const dx = c[0] - sc[0], dz = c[2] - sc[2], ry = so.ry ?? 0, lx = dx * Math.cos(ry) - dz * Math.sin(ry), lz = dx * Math.sin(ry) + dz * Math.cos(ry);
      const r = JSON.parse(execFileSync('python3', ['tools/model_probe.py', 'public/models', so.model!, String(ss[1]), String(Math.max(0.005, Math.min(s[0], s[2]) / 3)), String(lx), String(lz)]).toString());
      top = sc[1] - ss[1] / 2 + r.seat;
    }
    if (Math.abs(bottom - top) > tol) P(`bottom ${bottom.toFixed(3)} but ${on}'s top is ${top.toFixed(3)} (${bottom > top ? 'floating' : 'sunk'} ${Math.abs(bottom - top).toFixed(3)})`);
    if (Math.abs(c[0] - sc[0]) > ss[0] / 2 || Math.abs(c[2] - sc[2]) > ss[2] / 2) P(`centre is off ${on}'s footprint`);
  }
  // SETBLOCK: every 3rd frame, each face inside the frame must be visible past every set box of the place on screen
  const PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined, pc = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
  if (PL) for (let fr = 0; fr < TOTAL; fr += 3) {
    const rt = fr / 30, f = oldF(rt), c = camAt(rt), pid = PL(f), pl = W.places[pid];
    applyCam(pc, c);
    if (/interior|inside|room/i.test(pl.kind)) {   // CAMROOM: the camera stands over the room's floor
      const fl = pl.objects.filter((o) => o.kind === 'ground').map((o) => [pl.origin[0] + o.p[0], pl.origin[1] + o.p[2], o.s![0] / 2, o.s![1] / 2]);
      if (!fl.some(([x, z, hw, hd]) => Math.abs(c.p.x - x) <= hw && Math.abs(c.p.z - z) <= hd))
        out.push({kind: 'CAMROOM', key: c.key, f: fr, msg: `camera at ${c.p.x.toFixed(1)},${c.p.z.toFixed(1)} is outside the ${pid} floor`});
      const ceil = box['ceiling'] && pl.objects.some((o) => o.id === 'ceiling') ? box['ceiling'][0][1] - box['ceiling'][1][1] / 2 : Infinity;
      if (c.p.y > ceil - 0.05) out.push({kind: 'CAMROOM', key: c.key, f: fr, msg: `camera at height ${c.p.y.toFixed(2)} is above the ${pid} ceiling (${ceil.toFixed(2)})`});
    }
    for (const me of ST.stage(f).people) {
      const h = charPts(me, f, c.p).head, n = h.clone().project(pc);
      if (n.z > 1 || Math.abs(n.x) > 0.9 || Math.abs(n.y) > 0.9) continue;   // not on screen
      const ray = new THREE.Ray(c.p.clone(), h.clone().sub(c.p).normalize()), d = h.distanceTo(c.p);
      for (const o of pl.objects) { const b = box[o.id]; if (!b || o.kind === 'ground') continue;
        const [bc, bs] = b, B = new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...bc), new THREE.Vector3(...bs));
        if (B.containsPoint(c.p)) continue;   // the camera inside a box (a whole room or building) is the framing gates' business
        const hit = ray.intersectBox(B, new THREE.Vector3());
        if (hit && hit.distanceTo(c.p) < d - 0.05) { out.push({kind: 'SETBLOCK', key: c.key, f: fr, msg: `${me.who}'s face is behind ${o.id}`}); break; } }
    }
  }
  if (!HELD) return out;
  for (let fr = 0; fr < TOTAL; fr += 2) {
    const rt = fr / 30, f = oldF(rt), held = HELD(f), cam = camAt(rt), people = ST.stage(f).people;
    for (const [id, q] of Object.entries(held)) {
      if (q[1] < 0.05 || !box[id]) continue;   // on the floor: set down
      const y7 = (d: number) => HELD(oldF(Math.max(0, rt + d / 30)))[id]?.[1] ?? 0;
      if (Math.abs(y7(-7) - q[1]) > 0.03 || Math.abs(y7(7) - q[1]) > 0.03) continue;   // the 0.2 s lift / set-down: it moves between floor and hands
      const o = Object.values(W.places).find((pl) => pl.objects.some((x) => x.id === id))!, org = o.origin, w: number[] = [q[0] + org[0], q[1], q[2] + org[1]];
      const me = people.reduce((a, b) => Math.hypot(b.p[0] - w[0], b.p[2] - w[2]) < Math.hypot(a.p[0] - w[0], a.p[2] - w[2]) ? b : a);
      const h = charPts(me, f, cam.p), lo = Math.min(h.handL.y, h.handR.y), mx = (h.handL.x + h.handR.x) / 2, mz = (h.handL.z + h.handR.z) / 2;
      if (Math.abs(lo - w[1]) > 0.04) out.push({kind: 'CARRY', key: cam.key, f: fr, msg: `${id} bottom ${w[1].toFixed(2)} but ${me.who}'s lower hand is at ${lo.toFixed(2)}`});
      else if (Math.hypot(mx - w[0], mz - w[2]) > 0.12) out.push({kind: 'CARRY', key: cam.key, f: fr, msg: `${id} is ${Math.hypot(mx - w[0], mz - w[2]).toFixed(2)} m from ${me.who}'s hands`});
    }
  }
  return out;
}
