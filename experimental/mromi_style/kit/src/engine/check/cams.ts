// CAMS: where the engine's camera really is, per shot, at the shot's middle frame (the frame check_dress.ts / check_set.ts judge).
//   VIDEO=<id> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/cams.ts      (tools/cams.sh <video> does this)
// Table: shot, middle frame, take key, camera x y z, look-at x y z, focal (mm), distance camera -> subject, subject height as a share of the frame
// height, place, the place's floor extents and whether the camera stands over them. Units are kit units (1 u = 1/RS m). Nothing is judged here.
import * as THREE from 'three';
import * as ST from '@story/stage';
import {SHOT_REAL} from '@story/timeline';
import {span, oldF} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, setupAt, charPts, findPerson, propBox, ASPECT} from '../camera/camera';
import {focalOf, RS} from '../camera/direct';
import type {WorldPlan} from '../set/world';

const pc = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80), W = (ST as any).WORLD as WorldPlan | undefined, PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined;
const f1 = (n: number) => n.toFixed(1), f2 = (n: number) => n.toFixed(2);
const rows: string[][] = [['shot', 'frame', 'key', 'camera x,y,z', 'look-at x,y,z', 'focal', 'dist', 'subj%H', 'place', 'floor bounds x z', 'cam on floor']];
for (const name of Object.keys(SHOT_REAL).sort((a, b) => SHOT_REAL[a] - SHOT_REAL[b])) {
  const sp = span(name); if (!sp) continue;
  const fr = Math.round((sp[0] + sp[1]) / 2 * 30), rt = fr / 30, f = oldF(rt), c = camAt(rt); applyCam(pc, c);
  const s = setupAt(rt).s, st = stage(f), vel = velocities(f, st), P = (v: THREE.Vector3) => v.clone().project(pc);
  // subject points: person = head top .. feet; prop = box top .. bottom (union over the shot's subjects, like check_framing's bb)
  let lo = 1e9, hi = -1e9; const ctr: THREE.Vector3[] = [], names: string[] = [];
  for (const sub of s.sub) {
    const [k, arg] = sub.includes(':') ? sub.split(':') : ['char', sub]; names.push(arg);
    try {
      if (k === 'char' || k === 'arms' || k === 'hand') { const i = findPerson(st, arg); if (i < 0) continue; const q = charPts(st.people[i], f, c.p, vel[i]);
        for (const v of [q.top, q.feet]) { const y = P(v).y; lo = Math.min(lo, y); hi = Math.max(hi, y); } ctr.push(q.top.clone().lerp(q.feet, 0.5)); }
      else if (k === 'car' || k === 'meter' || k === 'cart') { const o = (k === 'car' ? st.cars : k === 'meter' ? st.meters : st.carts)[+arg]; if (o) ctr.push(new THREE.Vector3(o.p[0], 0.9, o.p[2])); }
      else { const [pp, h] = propBox(k, arg), v = new THREE.Vector3(...pp); ctr.push(v);
        const hy = Array.isArray(h) ? h[1] : +h;   // pos:x,y,z,r gives a radius, a prop a half-size box
        for (const d of [hy, -hy]) { const y = P(v.clone().add(new THREE.Vector3(0, d, 0))).y; lo = Math.min(lo, y); hi = Math.max(hi, y); } }
    } catch (e) { /* a subject that cannot be located stays out of the row */ }
  }
  const mid = ctr.length ? ctr.reduce((a, b) => a.add(b), new THREE.Vector3()).multiplyScalar(1 / ctr.length) : null;
  const pid = PL ? PL(f) : '-', pl = W?.places[pid];
  const fl = pl ? pl.objects.filter((o) => o.kind === 'ground').map((o) => [pl.origin[0] + o.p[0], pl.origin[1] + o.p[2], o.s![0] / 2, o.s![1] / 2]) : [];
  const on = fl.some(([x, z, hw, hd]) => Math.abs(c.p.x - x) <= hw && Math.abs(c.p.z - z) <= hd);
  rows.push([name, String(fr), c.key, `${f1(c.p.x)},${f1(c.p.y)},${f1(c.p.z)}`, `${f1(c.l.x)},${f1(c.l.y)},${f1(c.l.z)}`, `${Math.round(focalOf(c.fov))}mm`,
    mid ? f1(mid.distanceTo(c.p)) : '-', hi > lo ? String(Math.round((hi - lo) / 2 * 100)) : '-', pid, fl.length ? `${f1(Math.min(...fl.map((q) => q[0] - q[2])))}..${f1(Math.max(...fl.map((q) => q[0] + q[2])))} ${f1(Math.min(...fl.map((q) => q[1] - q[3])))}..${f1(Math.max(...fl.map((q) => q[1] + q[3])))}${fl.length > 1 ? ` (${fl.length} pieces)` : ''}` : '-', fl.length ? (on ? 'yes' : 'NO') : '-']);
}
const w = rows[0].map((_, j) => Math.max(...rows.map((r) => r[j].length)));
console.log(rows.map((r) => r.map((x, j) => x.padEnd(w[j])).join('  ').trimEnd()).join('\n'));
console.log(`\nunits: kit units, RS = ${RS} (1 m of the real thing = ${f2(RS)} u). dist = camera to the subject centre; subj%H = the subject's height as a share of the frame height.`);
