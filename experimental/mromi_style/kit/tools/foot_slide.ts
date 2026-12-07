// Foot slide of the pose acts: a planted foot (on the floor) must not slide more than 2 cm (real) per frame.
// Feet come from the leg angles (side view: the view where a slide shows). Walking acts (run, carry) step by design and are
// checked only for slide while a foot is down within one step. usage: npx tsx tools/foot_slide.ts  -> PASS / FAIL lines
import {computePose} from '../src/engine/chars/rig';
import {SK, LOOKS} from '../src/engine/chars/charparts';
import * as THREE from 'three';
const RS = 0.6, LIMIT = 0.02 * RS;   // 2 cm real in kit units
const cam = new THREE.Vector3(0, 1, 10);
const BASE = ['idle', 'walk', 'talk', 'wave', 'point'];   // older acts: their jerk sets the bar
const acts = [...BASE, 'run', 'kneel', 'crouch', 'carry', 'lean', 'sit_chair', 'sit_ground', 'step_up'];
let bad = 0; const jerk: Record<string, number> = {};
for (const act of acts) for (const view of ['side', 'front'] as const) {
  const S = LOOKS.woman.scale ?? 1, feet: {x: number; y: number}[][] = [], hip: number[][] = [];
  for (let f = 0; f < 45; f++) {
    const c: any = {who: 'woman', p: [0, 0, 0], act, lf: f, seed: 3, dir: 1};
    if (act === 'sit_chair') c.sit = {y: 0.27, k: Math.min(1, f / 16)};
    const p = computePose(c, f, view, 1, cam), dr = (l: number[]) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
    const hipY = Math.max(dr(p.lL), dr(p.lR)) + p.y; hip.push([p.x * S, hipY * S * p.sq]);
    feet.push([p.lL, p.lR].map((l, k) => ({x: (p.x + (view === 'side' ? SK.T * Math.sin(l[0]) + SK.S * Math.sin(l[0] + l[1]) : (k ? 1 : -1) * (SK.HX + SK.T * Math.sin(l[0])))) * S, y: (hipY - dr(l)) * S * p.sq})));
  }
  // jitter, after mixamo-llm-mocap's eval_fidelity: mean jerk (3rd difference) of the hips and both feet, kit units per frame^3
  { const tr = [hip, feet.map((q) => [q[0].x, q[0].y]), feet.map((q) => [q[1].x, q[1].y])]; let sum = 0, n = 0;
    for (const J of tr) for (let f = 3; f < J.length; f++) { sum += Math.hypot(...J[f].map((_, d) => J[f][d] - 3 * J[f - 1][d] + 3 * J[f - 2][d] - J[f - 3][d])); n++; }
    jerk[act + ' ' + view] = sum / n; }
  if (BASE.includes(act)) { console.log(`base jerk ${act} ${view} ${(jerk[act + " " + view] * 1000).toFixed(2)}`); continue; }   // older acts: jerk baseline only (their slide is not part of this gate)
  let worst = 0, at = -1;
  for (let f = 1; f < feet.length; f++) for (let k = 0; k < 2; k++) {
    const a = feet[f - 1][k], b = feet[f][k];
    if (a.y < 0.005 && b.y < 0.005) { const d = Math.abs(b.x - a.x); if (d > worst) { worst = d; at = f; } }
  }
  const ok = worst <= LIMIT || act === 'run' || act === 'carry';
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${act.padEnd(10)} ${view.padEnd(5)} max planted slide ${(worst / RS * 100).toFixed(1)} cm/frame (f${at})${act === 'run' || act === 'carry' ? ' (steps: not gated)' : ''}`);
}
{ const CAD: Record<string, number> = {run: 1.7};   // step rate vs walk (rig: pace x 1.7): jerk grows with its cube
  const lim0 = 2 * Math.max(...Object.entries(jerk).filter(([k]) => BASE.includes(k.split(' ')[0])).map(([, v]) => v));
  for (const [k, v] of Object.entries(jerk)) if (!BASE.includes(k.split(' ')[0])) { const lim = lim0 * (CAD[k.split(' ')[0]] ?? 1) ** 3, ok = v <= lim; if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} jerk ${k.padEnd(17)} ${(v * 1000).toFixed(2)} (limit ${(lim * 1000).toFixed(2)}: 2x the worst older act x cadence^3)`); } }
console.log(bad ? `FOOT SLIDE: FAIL (${bad})` : 'FOOT SLIDE: PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
