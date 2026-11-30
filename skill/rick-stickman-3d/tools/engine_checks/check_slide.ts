// SLIDE CHECK: a walking person's ground speed must equal STEP x pace (leg swing 0.44 rad on 0.36 m legs = about 0.62 m per walk cycle), otherwise the feet slide.
// Also flags a walk act while standing still, and a speed jump between frames.   VIDEO=<id> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/check_slide.ts
import {TOTAL} from '../core/clock';
import {stage} from '@story/stage';
import {LOOKS} from '../chars/charparts';
const STEP = 0.62; let bad = 0; const seen = new Set<string>(), run = new Map<string, number>(), live = new Set<string>();   // a defect must last 3 frames in a row (one-frame blips at route ends and shot cuts are not sliding)
let prev = stage(0);
for (let f = 1; f < TOTAL; f++) {
  const cur = stage(f);
  cur.people.forEach((p, i) => { const q = prev.people.find((x) => x.who === p.who); if (!q) return;
    const v = Math.hypot(p.p[0] - q.p[0], p.p[2] - q.p[2]) * 30, sc = (LOOKS as any)[p.who]?.scale ?? 1, want = STEP * (p.pace ?? 1.45) * sc, key = (m: string) => `${p.who} ${m}`;
    const note = (m: string) => { const k = key(m.startsWith('walk act') ? 'still' : m.startsWith('speed') ? 'speed' : 'glide'); live.add(k); const n = (run.get(k) ?? 0) + 1; run.set(k, n); if (n >= 3) { if (!seen.has(k)) { seen.add(k); console.log(`SLIDE f${f} ${p.who}: ${m}`); } bad++; } };
    if (p.act === 'walk' && v < 0.1) note(`walk act but standing still (${v.toFixed(2)} m/s)`);
    else if (p.act === 'walk' && Math.abs(v - want) > 0.25 * want) note(`speed ${v.toFixed(2)} m/s but pace ${p.pace ?? 1.45} needs ${want.toFixed(2)} m/s (feet slide)`);
    else if (p.act !== 'walk' && p.act !== 'tiredWalk' && v > 0.15) note(`moves at ${v.toFixed(2)} m/s without a walk act (gliding)`);
  });
  for (const k of [...run.keys()]) if (!live.has(k)) run.delete(k); live.clear();
  prev = cur;
}
console.log(bad ? `SLIDE: FAIL (${bad} frame hits)` : 'SLIDE: PASS'); process.exit(bad ? 1 : 0);
