// HOLDS CHECK (ours): a prop that a person holds must BE in that hand. The stage gives each hand a world target (`PersonP.hands`), the prop is drawn at the
// same point; this gate proves the rig's hand really arrives there on screen (IK reach, billboard parallax). FAIL = prop floating beside an empty hand.
//   VIDEO=<id> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/check_holds.ts      env HOLD_TOL (m, default 0.075)
import * as THREE from 'three';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, charPts, oldF} from '../camera/camera';
const TOL = +(process.env.HOLD_TOL ?? 0.075); let bad = 0, n = 0, worst = 0, wf = -1, who = ''; const first = new Map<string, number>();
for (let f = 0; f < TOTAL; f++) {
  const rt = f / 30, of = oldF(rt), st = stage(of), vel = velocities(of, st), cam = (camAt(rt) as any).p as THREE.Vector3;
  st.people.forEach((c: any, i: number) => {
    if (!c.hands || (c.hands.k ?? 1) < 0.95) return;
    const q = charPts(c, of, cam, vel[i]); const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]), right = [Math.cos(yaw), -Math.sin(yaw)];
    for (const side of ['L', 'R'] as const) {
      const w = c.hands[side] as [number, number, number] | undefined; if (!w) continue;
      const nx = Math.sin(yaw), nz = Math.cos(yaw), den = (w[0] - cam.x) * nx + (w[2] - cam.z) * nz; let wx = w[0], wy = w[1], wz = w[2];
      if (Math.abs(den) > 1e-4) { const k2 = Math.min(3, Math.max(0.3, ((c.p[0] - cam.x) * nx + (c.p[2] - cam.z) * nz) / den)); wx = cam.x + (wx - cam.x) * k2; wz = cam.z + (wz - cam.z) * k2; wy = cam.y + (wy - cam.y) * k2; }
      const hand = side === 'L' ? q.handL : q.handR, du = ((wx - hand.x) * right[0] + (wz - hand.z) * right[1]), dv = wy - hand.y, d = Math.hypot(du, dv); n++;
      if (d > TOL) { bad++; const k = c.who + side; if (!first.has(k)) first.set(k, f); if (d > worst) { worst = d; wf = f; who = c.who + side; } }
    }
  });
}
for (const [k, f] of first) console.log(`HOLDS ${k}: first miss at f${f}`);
if (bad) console.log(`HOLDS: hand misses its prop by up to ${(worst * 100).toFixed(0)} cm (${who} f${wf}); target out of arm reach or beside the shoulder: move the prop closer to the body (reach is about 0.4 m)`);
console.log(bad ? `HOLDS: FAIL (${bad}/${n} hand-frames)` : `HOLDS: PASS (${n} hand-frames within ${TOL * 100} cm)`); process.exit(bad ? 1 : 0);
