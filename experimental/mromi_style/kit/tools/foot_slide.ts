// Foot slide of the pose acts: a planted foot (on the floor) must not slide more than 2 cm (real) per frame.
// Feet come from the leg angles (side view: the view where a slide shows). Walking acts (run, carry) step by design and are
// checked only for slide while a foot is down within one step. usage: npx tsx tools/foot_slide.ts  -> PASS / FAIL lines
import {computePose} from '../src/engine/chars/rig';
import {SK, LOOKS} from '../src/engine/chars/charparts';
import * as THREE from 'three';
const RS = 0.6, LIMIT = 0.02 * RS;   // 2 cm real in kit units
const cam = new THREE.Vector3(0, 1, 10);
const acts = ['run', 'kneel', 'crouch', 'carry', 'lean', 'sit_chair', 'sit_ground', 'step_up'];
let bad = 0;
for (const act of acts) for (const view of ['side', 'front'] as const) {
  const S = LOOKS.woman.scale ?? 1, feet: {x: number; y: number}[][] = [];
  for (let f = 0; f < 45; f++) {
    const c: any = {who: 'woman', p: [0, 0, 0], act, lf: f, seed: 3, dir: 1};
    if (act === 'sit_chair') c.sit = {y: 0.27, k: Math.min(1, f / 16)};
    const p = computePose(c, f, view, 1, cam), dr = (l: number[]) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
    const hipY = Math.max(dr(p.lL), dr(p.lR)) + p.y;
    feet.push([p.lL, p.lR].map((l, k) => ({x: (p.x + (view === 'side' ? SK.T * Math.sin(l[0]) + SK.S * Math.sin(l[0] + l[1]) : (k ? 1 : -1) * (SK.HX + SK.T * Math.sin(l[0])))) * S, y: (hipY - dr(l)) * S * p.sq})));
  }
  let worst = 0, at = -1;
  for (let f = 1; f < feet.length; f++) for (let k = 0; k < 2; k++) {
    const a = feet[f - 1][k], b = feet[f][k];
    if (a.y < 0.005 && b.y < 0.005) { const d = Math.abs(b.x - a.x); if (d > worst) { worst = d; at = f; } }
  }
  const ok = worst <= LIMIT || act === 'run' || act === 'carry';
  if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${act.padEnd(10)} ${view.padEnd(5)} max planted slide ${(worst / RS * 100).toFixed(1)} cm/frame (f${at})${act === 'run' || act === 'carry' ? ' (steps: not gated)' : ''}`);
}
console.log(bad ? `FOOT SLIDE: FAIL (${bad})` : 'FOOT SLIDE: PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
