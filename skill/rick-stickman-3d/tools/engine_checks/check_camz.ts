// CAMERA-Z CHECK: the lens must stay on the street side of the shop fronts (awnings stick out about 0.6 m), the kit gates do not know awnings.
//   VIDEO=<id> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/check_camz.ts   (MINZ env, default 4.4)
import {TOTAL} from '../core/clock';
import {camAt} from '../camera/camera';
const MINZ = +(process.env.MINZ ?? 4.4); let bad = 0, first = -1, last = -1, lo = 99;
for (let f = 0; f < TOTAL; f++) { const z = (camAt(f / 30) as any).p.z; if (z < MINZ) { bad++; if (first < 0) first = f; last = f; lo = Math.min(lo, z); } }
if (bad) console.log(`CAMZ f${first}-${last}: camera z ${lo.toFixed(2)} < ${MINZ} (inside a shop front or awning): ${bad} frames; use a closer size (MCU/MS), a wider fov or move the subject nearer the camera`);
console.log(bad ? `CAMZ: FAIL (${bad} frames)` : 'CAMZ: PASS'); process.exit(bad ? 1 : 0);
