// DIRECTING checks: the camera is directed by story intent (camera/direct.ts), so the gates check the direction, not fixed numbers.
// Hard gate DIRECT:
//   MOTIVE   every take was written with direct(): it has an intent and a non-empty why
//   VARIETY  no move type 3 times in a row. MEASURED, not read from the plan: for each shot (mid-frame) the subject's size (head height / frame
//            height, graded ECU CU MCU MS MW WS), frame centre and camera azimuth round the subject. Two shots are the same when azimuth differs
//            < 15 deg AND the size grade is equal AND the centre moved < 0.08. 3 same shots in a row in a scene fail; a scene of >= 4 shots needs
//            a wide, a two-shot / OTS, a single and an insert (warning COVER at 2-3 shots). Changing `angle` / `amount` alone cannot pass it.
//   LANDING  the move lands on its word: camera speed falls below 20 % of its peak (or to creep speed) within 3 frames of `land`
//            (snap moves: 95 % of the travel done by then)
//   STILL    a near-still camera for > 1 s, unless the intent is calm / shock
//   LENGTH   shots 1.2-8.0 s (ten measured references: median 1.8-5.5 s, long travels 5-12 s)
//   OPENER   the first shot establishes geography (EWS / WS / FS)
//   MOVETIME a move (not a snap) that lasts under 0.45 s from start to land: s10's 21 deg swing in 7 frames read as a jolt.
//   MOTIVATED a camera move (speed above LANDING's creep floor) starts or stops within 3 frames of a subject act / gaze change, a person
//            entering, or a spoken word onset; intent `reveal` is exempt. Replaces ONEMOVE (a push-pull shot is now caught when one of its
//            two moves has no cause).
// Warnings: SHOTLEN outside 1.5-2.5 s; MOVING camera moving < 85 % of frames; MEDIAN median shot outside 1.4-2.5 s;
//   SCREENDIR a walker whose screen direction flips across a cut; RHYTHM shots do not get shorter toward the climax.
import * as THREE from 'three';
import * as TK from '@story/takes';
import {SHOT_REAL, WORDS_REAL} from '@story/timeline';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, oldF, setupAt, charPts, findPerson, propBox, ASPECT} from '../camera/camera';
import {INTENTS} from '../camera/direct';
import {moveRuns, unmotivated, variety, grade, type Meas} from './camrules';
const TAKES = TK.TAKES, SHOTS: {name: string; scene?: string; intent: string}[] = (TK as any).SHOTS ?? [];   // old stories have no plan/shots.json
export type DirIssue = {kind: 'DIRECT' | 'SCREENDIR' | 'RHYTHM' | 'SHOTLEN' | 'MOVING' | 'MEDIAN' | 'COVER'; key: string; f: number; msg: string};
/** camera speed between rt and rt + 1 frame: position travel relative to its subject (anchor) / distance to subject + view turn (rad) + relative fov change */
const st = (c: ReturnType<typeof camAt>) => ({...c, p: c.steady?.p ?? c.p, l: c.steady?.l ?? c.l});   // motion gates read the camera without handheld shake
const speedAt = (rt: number) => { const a = st(camAt(rt)), b = st(camAt(rt + 1 / 30)), d = Math.max(0.5, a.p.distanceTo(a.anchor));
  const fa = a.l.clone().sub(a.p).normalize(), fb = b.l.clone().sub(b.p).normalize();
  return a.p.clone().sub(a.anchor).distanceTo(b.p.clone().sub(b.anchor)) / d + fa.angleTo(fb) + Math.abs(b.fov - a.fov) / Math.max(1, a.fov); };
const mcam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
/** the picture of a shot at its middle: subject size / centre, camera azimuth, and what kind of shot it is */
function measure(name: string, starts: [string, number][]): Meas {
  const i = starts.findIndex((x) => x[0] === name), rt = (starts[i][1] + (i + 1 < starts.length ? starts[i + 1][1] : TOTAL / 30)) / 2, c = camAt(rt), s = setupAt(rt).s, f = oldF(rt), st = stage(f), vel = velocities(f, st);
  applyCam(mcam, c); const P = (v: THREE.Vector3) => v.clone().project(mcam), az = Math.atan2(c.p.x - c.anchor.x, c.p.z - c.anchor.z) * 180 / Math.PI;
  const who = s.sub.map((x) => (x.includes(':') ? x.split(':') : ['char', x])).filter(([k]) => ['char', 'arms', 'hand'].includes(k)).map(([, a]) => findPerson(st, a)).filter((j) => j >= 0);
  if (!who.length) {   // insert: a prop / position / vehicle; its box height (ponytail: a 1 m tall stand-in for cars / carts / meters)
    const [k, a] = s.sub[0].split(':'), [pp, h] = ['prop', 'pos'].includes(k) ? propBox(k, a) : [[0, 0.8, 0] as any, [0, 0.5, 0] as any], ctr = new THREE.Vector3(...pp), n = P(ctr);
    return {h: Math.abs(P(ctr.clone().add(new THREE.Vector3(0, h[1], 0))).y - P(ctr.clone().sub(new THREE.Vector3(0, h[1], 0))).y) / 2, cx: (n.x + 1) / 2, cy: (n.y + 1) / 2, az, kind: 'insert'}; }
  const q = who.map((j) => charPts(st.people[j], f, c.p, vel[j])), hh = q.reduce((t, r) => t + (P(r.top).y - P(r.chin).y) / 2, 0) / q.length, n = q.map((r) => P(r.head)), cx = n.reduce((t, v) => t + v.x, 0) / n.length, cy = n.reduce((t, v) => t + v.y, 0) / n.length;
  const seen = st.people.filter((o, j) => !o.bg && (() => { const v = P(charPts(o, f, c.p, vel[j]).head); return v.z < 1 && Math.abs(v.x) < 1.3 && Math.abs(v.y) < 1.3; })()).length;
  return {h: hh, cx: (cx + 1) / 2, cy: (cy + 1) / 2, az, kind: grade(hh) >= 5 ? 'wide' : seen >= 2 ? 'two' : grade(hh) === 4 ? 'wide' : 'single'};
}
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
  for (const v of variety(dirs.map((t) => ({name: t.name, scene: SHOTS.find((x) => x.name === t.name)?.scene ?? '', m: measure(t.name, starts)}))))
    if (v.soft) out.push({kind: 'COVER', key: v.name, f: Math.round((SHOT_REAL[v.name] ?? 0) * 30), msg: v.msg}); else D(v.name, SHOT_REAL[v.name] ?? 0, v.msg);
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
    if (d < 1.2 || d > 8.0) D(name, t0, `${name}: LENGTH - ${d.toFixed(2)} s (shots are 1.2-8.0 s; references: median 1.8-5.5 s, long travelling takes 5-8 s)`);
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
  // MOTIVATED: events = a person's act / gaze change (a jump of the gaze target, not a pursuit), a person entering, a word onset
  const ev: number[] = WORDS_REAL.map((w) => w[1]); { const prev = new Map<string, {act: string; gz: string; x: number; z: number}>();
    for (let fr = 0; fr < TOTAL; fr++) for (const p of stage(oldF(fr / 30)).people) { const v = p.gaze && p.gaze !== 'cam' ? p.gaze : undefined, gz = p.gaze === 'cam' ? 'cam' : v ? 'v' : '', a = String(p.act), q = prev.get(p.who);
      if (!q || q.act !== a || q.gz !== gz || (v && Math.hypot(v[0] - q.x, v[2] - q.z) >= 0.5)) ev.push(fr / 30);
      prev.set(p.who, {act: a, gz, x: v?.[0] ?? 0, z: v?.[2] ?? 0}); } }
  for (let i = 0; i < starts.length; i++) {
    const [n, a] = starts[i], b = a + len(i), fa = Math.round(a * 30), fb = Math.round(b * 30), sp = Array.from({length: fb - fa}, (_, j) => (crosses((fa + j) / 30) ? 0 : speedAt((fa + j) / 30)));
    if (TAKES.find((t) => t.name === n)?.dir?.intent === 'reveal') continue;
    for (const m of unmotivated(moveRuns(sp, a), ev)) D(n, m.t0, `${n}: MOTIVATED - the camera moves ${m.t0.toFixed(2)}-${m.t1.toFixed(2)} s with no subject action, gaze change or word within 3 frames of its start or stop: move on a cause, or hold`);
  }
  return out;
}
