// WALK-VIEW CHECK: a walker must be seen from the side or three-quarter, never head-on, and his view must not flicker.
//   (a) a walk of more than 1 s in FRONT/BACK view (travelling along the lens axis: marching in place, sway reads as a left-right glitch)
//   (b) the view or the mirror direction changes more than once inside 0.5 s
// VIDEO=<id> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/check_walkview.ts
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, oldF, viewOf} from '../camera/camera';
const head = new Map<string, number>(), hist = new Map<string, string[]>(), out = new Map<string, string>(); let bad = 0;
for (let f = 0; f < TOTAL; f++) {
  const rt = f / 30, of = oldF(rt), st = stage(of), vel = velocities(of, st), c = camAt(rt);
  st.people.forEach((p, i) => {
    if ((p as any).bg) return;   // background extras far off-axis are exempt
    const v = vel[i]; if (!v || Math.hypot(v.x, v.z) < 0.0015) { head.delete(p.who); hist.delete(p.who); return; }
    const {view, dir} = viewOf(p, c.p, v), tag = `${view}${dir}`, h = hist.get(p.who) ?? []; h.push(tag); if (h.length > 15) h.shift(); hist.set(p.who, h);
    const flips = h.filter((x, k) => k && x !== h[k - 1]).length;
    if (flips > 1) { const k = `${p.who} flicker`; if (!out.has(k)) out.set(k, `f${f} ${p.who}: view/direction flips ${flips}x in 0.5 s (${h.join(' ')})`); bad++; }
    if (view !== 'side') { const n = (head.get(p.who) ?? 0) + 1; head.set(p.who, n); if (n > 30) { const k = `${p.who} headon`; if (!out.has(k)) out.set(k, `f${f} ${p.who}: walks head-on (${view}) for more than 1 s: shoot walkers from the side or three-quarter (camera 55-125 degrees off the travel direction)`); bad++; } } else head.set(p.who, 0);
  });
}
for (const m of out.values()) console.log('WALKVIEW', m);
console.log(bad ? `WALKVIEW: FAIL (${bad} frame hits)` : 'WALKVIEW: PASS'); process.exit(bad ? 1 : 0);
