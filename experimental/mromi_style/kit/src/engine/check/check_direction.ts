// DIRECTING checks: the camera is directed by story intent (camera/direct.ts), so the gates check the direction, not fixed numbers.
// Hard gate DIRECT:
//   MOTIVE   every take was written with direct(): it has an intent and a non-empty why
//   VARIETY  no move type 3 times in a row; no two shots with the same (move, from, to, angle, amount)
//   LANDING  the move lands on its word: camera speed falls below 20 % of its peak (or to creep speed) within 3 frames of `land`
//            (snap moves: 95 % of the travel done by then)
//   STILL    a near-still camera for > 1 s, unless the intent is calm / shock
//   LENGTH   shots 1.2-3.0 s (reference median 1.4-2.5 s)
//   OPENER   the first shot establishes geography (EWS / WS / FS)
//   MOVETIME a move (not a snap) that lasts under 0.45 s from start to land: s10's 21 deg swing in 7 frames read as a jolt.
//   ONEMOVE  a shot that both pushes in and pulls out (each >= 0.2 s, by the camera's own travel along its view): one shot is one
//            decided move (the 3d-animator rule: one move = one curve, one eased progress). The tea-bag direction sheet showed
//            s10 pulling out then pushing in within 1.6 s, an undecided camera.
// Warnings: SHOTLEN outside 1.5-2.5 s; MOVING camera moving < 85 % of frames; MEDIAN median shot outside 1.4-2.5 s;
//   SCREENDIR a walker whose screen direction flips across a cut; RHYTHM shots do not get shorter toward the climax.
import * as THREE from 'three';
import {TAKES} from '@story/takes';
import {SHOT_REAL} from '@story/timeline';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, oldF} from '../camera/camera';
import {INTENTS} from '../camera/direct';
import {camSegs, pushPull} from './camsegs';
export type DirIssue = {kind: 'DIRECT' | 'SCREENDIR' | 'RHYTHM' | 'SHOTLEN' | 'MOVING' | 'MEDIAN'; key: string; f: number; msg: string};
/** camera speed between rt and rt + 1 frame: position travel relative to its subject (anchor) / distance to subject + view turn (rad) + relative fov change */
const speedAt = (rt: number) => { const a = camAt(rt), b = camAt(rt + 1 / 30), d = Math.max(0.5, a.p.distanceTo(a.anchor));
  const fa = a.l.clone().sub(a.p).normalize(), fb = b.l.clone().sub(b.p).normalize();
  return a.p.clone().sub(a.anchor).distanceTo(b.p.clone().sub(b.anchor)) / d + fa.angleTo(fb) + Math.abs(b.fov - a.fov) / Math.max(1, a.fov); };
export function direction(): DirIssue[] {
  const out: DirIssue[] = [], end = TOTAL / 30, D = (key: string, t: number, msg: string) => out.push({kind: 'DIRECT', key, f: Math.round(t * 30), msg});
  const starts = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]);
  const len = (i: number) => (i + 1 < starts.length ? starts[i + 1][1] : end) - starts[i][1];
  // MOTIVE
  TAKES.forEach((tk) => {
    const t = SHOT_REAL[tk.name] ?? 0;
    if (!tk.dir || !INTENTS[tk.dir.intent as keyof typeof INTENTS]) D(tk.name, t, `${tk.name}: MOTIVE - no story intent (write the shot in shots.json and build it with direct())`);
    if (!tk.why || !tk.why.trim()) D(tk.name, t, `${tk.name}: MOTIVE - no why`);
  });
  // VARIETY
  const dirs = TAKES.filter((t) => t.dir).sort((a, b) => (SHOT_REAL[a.name] ?? 0) - (SHOT_REAL[b.name] ?? 0));
  for (let i = 2; i < dirs.length; i++) if (dirs[i].dir!.move === dirs[i - 1].dir!.move && dirs[i].dir!.move === dirs[i - 2].dir!.move)
    D(dirs[i].name, SHOT_REAL[dirs[i].name] ?? 0, `${dirs[i].name}: VARIETY - ${dirs[i].dir!.move} three times in a row (${dirs[i - 2].name}, ${dirs[i - 1].name}, ${dirs[i].name})`);
  const sig = new Map<string, string>();
  for (const t of dirs) { const d = t.dir!, k = [d.move, d.from, d.to, d.angle, d.amount].join('/');
    if (sig.has(k)) D(t.name, SHOT_REAL[t.name] ?? 0, `${t.name}: VARIETY - same move as ${sig.get(k)} (${k}): vary the move, size, angle or amount`); else sig.set(k, t.name); }
  // LANDING: sp[j] = speed over frame (start + (j-1)/30); the land frame is j = n + 1
  const cutsT = starts.map((x) => x[1]), crosses = (t: number) => cutsT.some((c) => c > t + 1e-6 && c <= t + 1 / 30 + 1e-6);   // a cut is a jump, not a move
  for (const t of dirs) { const d = t.dir!, n = Math.max(2, Math.round((d.land - d.start) * 30));
    const sp = Array.from({length: n + 6}, (_, j) => { const rt = d.start + (j - 1) / 30; return crosses(rt) ? 0 : speedAt(rt); }), peak = Math.max(...sp.slice(1, n + 1));
    if (peak < 1e-4 || d.curve === 'lin') continue;   // a constant-speed move (calm drift) does not land by design
    if (d.curve === 'snap') { const tot = sp.slice(1).reduce((a, b) => a + b, 0), done = sp.slice(1, n + 4).reduce((a, b) => a + b, 0);
      if (done / tot < 0.95) D(t.name, d.land, `${t.name}: LANDING - snap only ${(100 * done / tot).toFixed(0)} % done 3 frames after its word`); continue; }
    const j0 = n + 1, ok = [0, 1, 2, 3].some((k) => sp[j0 + k - 1] < Math.max(0.2 * peak, 0.0035));   // 0.0035: the post-landing creep (direct() aims 0.0025) is not the move
    if (!ok) D(t.name, d.land, `${t.name}: LANDING - the move is still at ${(100 * sp[j0 + 2] / peak).toFixed(0)} % of its peak speed 3 frames after its land word`); }
  // LENGTH, STILL, film-level warnings
  const first = TAKES.find((t) => t.name === starts[0][0]);
  if (first && !['EWS', 'WS', 'FS'].includes(first.keys[0].size)) D(first.name, 0, `${first.name}: OPENER - first shot is ${first.keys[0].size}: open on geography (EWS/WS/FS)`);
  const L: number[] = []; let moving = 0, frames = 0;
  starts.forEach(([name, t0], i) => {
    const d = len(i); L.push(d); const tk = TAKES.find((t) => t.name === name), calm = !!tk?.dir && ['calm', 'shock'].includes(tk.dir.intent);
    if (d < 1.2 || d > 3.0) D(name, t0, `${name}: LENGTH - ${d.toFixed(2)} s (shots are 1.2-3.0 s; aim 1.5-2.5 s)`);
    else if (d < 1.5 || d > 2.5) out.push({kind: 'SHOTLEN', key: name, f: Math.round(t0 * 30), msg: `${name}: ${d.toFixed(2)} s (aim 1.5-2.5 s)`});
    let run = 0;
    for (let rt = t0; rt < t0 + d - 1 / 30; rt += 1 / 30) { frames++;
      if (crosses(rt) || speedAt(rt) > 0.0015) { moving++; run = 0; } else if (++run > 30 && !calm) { D(name, rt, `${name}: STILL - camera near-still for over 1 s (give the beat a move, or intent calm)`); break; } }
  });
  if (frames && moving / frames < 0.85) out.push({kind: 'MOVING', key: 'all', f: 0, msg: `camera moving ${(100 * moving / frames).toFixed(0)} % of frames (references 89-99 %)`});
  const med = [...L].sort((a, b) => a - b)[Math.floor(L.length / 2)];
  if (med !== undefined && (med < 1.4 || med > 2.5)) out.push({kind: 'MEDIAN', key: 'all', f: 0, msg: `median shot ${med.toFixed(2)} s (references 1.4-2.5 s)`});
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
  for (const tk of TAKES) { const d = tk.dir;   // MOVETIME
    if (d && d.curve !== 'snap' && d.land - d.start < 0.45) D(tk.name, d.start, `${tk.name}: MOVETIME - the ${d.move} lasts ${(d.land - d.start).toFixed(2)} s (start ${d.start.toFixed(2)}, land ${d.land.toFixed(2)}): a move needs >= 0.45 s; land on a later word`); }
  for (let i = 0; i < starts.length; i++) {   // ONEMOVE
    const [n, a] = starts[i], b = i + 1 < starts.length ? starts[i + 1][1] : end, {push, pull} = pushPull(camSegs(Math.round(a * 30), Math.round(b * 30)));
    if (push >= 0.2 && pull >= 0.2) D(n, a, `${n}: ONEMOVE - pushes in ${push.toFixed(1)} s and pulls out ${pull.toFixed(1)} s in one shot: decide one move (tools/direction.sh shows the segments)`);
  }
  return out;
}
