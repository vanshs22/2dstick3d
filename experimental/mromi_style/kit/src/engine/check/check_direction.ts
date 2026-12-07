// DIRECTING checks (shot-director review list turned into numbers). Hard gate DIRECT:
//   - every take is SEALED: a start key and an end key (>= 2 keys), and has ONE main move (at most one key with a `move`)
//   - the FIRST shot establishes geography (EWS / WS / FS)
//   - at least one HELD BEAT: a shot >= 1.5 s whose camera travels < 10 % of its distance to the subject and turns < 6 deg
//   - shot length 1.0 - 5.0 s (Rick's Clips cut every 2-4 s; a 5 s+ shot needs a waiver)
// Warnings: SCREENDIR a walker whose screen direction flips across a cut; RHYTHM shots do not get shorter toward the climax.
import * as THREE from 'three';
import {TAKES} from '@story/takes';
import {SHOT_REAL} from '@story/timeline';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, oldF} from '../camera/camera';
export type DirIssue = {kind: 'DIRECT' | 'SCREENDIR' | 'RHYTHM'; key: string; f: number; msg: string};
export function direction(): DirIssue[] {
  const out: DirIssue[] = [], end = TOTAL / 30;
  const starts = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]);
  const len = (i: number) => (i + 1 < starts.length ? starts[i + 1][1] : end) - starts[i][1];
  TAKES.forEach((tk) => {
    const f = Math.round((SHOT_REAL[tk.name] ?? 0) * 30);
    if (tk.keys.length < 2) out.push({kind: 'DIRECT', key: tk.name, f, msg: `${tk.name}: unsealed (one key) - give the move a start and an end key`});
    const moves = tk.keys.filter((k) => k.move).length;
    if (moves > 1) out.push({kind: 'DIRECT', key: tk.name, f, msg: `${tk.name}: ${moves} moves - one main move per shot`});
  });
  const first = TAKES.find((t) => t.name === starts[0][0]);
  if (first && !['EWS', 'WS', 'FS'].includes(first.keys[0].size)) out.push({kind: 'DIRECT', key: first.name, f: 0, msg: `first shot is ${first.keys[0].size}: open on geography (EWS/WS/FS)`});
  let held = 0; const L: number[] = [];
  starts.forEach(([name, t0], i) => {
    const d = len(i); L.push(d);
    if (d < 1.0 || d > 5.0) out.push({kind: 'DIRECT', key: name, f: Math.round(t0 * 30), msg: `${name}: ${d.toFixed(2)} s (keep shots 1-5 s)`});
    const a = camAt(t0 + 0.05), b = camAt(t0 + d - 0.05);
    const fa = a.l.clone().sub(a.p).normalize(), fb = b.l.clone().sub(b.p).normalize();
    const dist = Math.max(0.5, a.p.distanceTo(a.anchor)), tr = a.p.distanceTo(b.p), turn = fa.angleTo(fb) * 57.3;
    if (d >= 1.5 && tr / dist < 0.10 && turn < 6) held++;
  });
  if (!held) out.push({kind: 'DIRECT', key: 'all', f: 0, msg: 'no held beat: give one shot >= 1.5 s an (almost) still camera before the reveal'});
  // screen direction of walkers across cuts
  for (let i = 1; i < starts.length; i++) {
    const tc = starts[i][1], sx = (rt: number) => { const f = oldF(rt), st = stage(f), v = velocities(f, st), c = camAt(rt), o: Record<string, number> = {};
      const right = c.l.clone().sub(c.p).cross(new THREE.Vector3(0, 1, 0)).setY(0).normalize();
      st.people.forEach((p, j) => { const w = v[j]; if (w && Math.hypot(w.x, w.z) > 0.01) o[p.who] = Math.sign(w.dot(right)); }); return o; };
    const A = sx(tc - 0.1), B = sx(tc + 0.1);
    for (const w of Object.keys(A)) if (B[w] !== undefined && A[w] !== B[w]) out.push({kind: 'SCREENDIR', key: starts[i][0], f: Math.round(tc * 30), msg: `${w} walks screen-${A[w] > 0 ? 'right' : 'left'} then screen-${B[w] > 0 ? 'right' : 'left'} across the cut`});
  }
  const h = Math.floor(L.length / 2), m1 = L.slice(0, h).reduce((a, b) => a + b, 0) / Math.max(1, h), m2 = L.slice(h, -1).reduce((a, b) => a + b, 0) / Math.max(1, L.length - h - 1);
  if (m2 > m1 * 1.1) out.push({kind: 'RHYTHM', key: 'all', f: 0, msg: `second-half shots (${m2.toFixed(2)} s) longer than first-half (${m1.toFixed(2)} s): tighten toward the climax`});
  return out;
}
