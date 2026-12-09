// Fixtures for the camera gates' pure rules (camrules.ts): each rule FAILS a minimal bad case and PASSES a minimal good case. Run: tools/camtest.sh
import {thirdsOk, headroomOk, leadOk, moveRuns, unmotivated, variety, sameShot, type Meas, type Kind} from '../../camrules';
let bad = 0;
const t = (name: string, got: boolean, want: boolean) => { const ok = got === want; if (!ok) bad = 1; console.log(`${ok ? 'ok  ' : 'MISS'} ${name}: ${got ? 'PASS' : 'FAIL'} (want ${want ? 'PASS' : 'FAIL'})`); };
// THIRDS
t('THIRDS eyes centred', thirdsOk(0.5), false); t('THIRDS eyes on 1/3', thirdsOk(0.34), true); t('THIRDS centred + symmetry:true', thirdsOk(0.5, true), true);
// HEADROOM
t('HEADROOM 2 %', headroomOk(0.02), false); t('HEADROOM 20 %', headroomOk(0.2), false); t('HEADROOM 8 %', headroomOk(0.08), true);
// LEADROOM
t('LEADROOM facing right, head centred', leadOk(0.5, 1), false); t('LEADROOM facing right, head on 1/3', leadOk(0.34, 1), true); t('LEADROOM facing left, head on 2/3', leadOk(0.66, -1), true); t('LEADROOM facing left, head left', leadOk(0.3, -1), false);
// MOTIVATED: a 0.5 s push from t=1.0 to 1.5 (speeds above the creep floor), words at 3.0 only / at 1.0
const moves = moveRuns(Array.from({length: 60}, (_, i) => (i >= 30 && i < 45 ? 0.01 : 0)), 0);
t('MOTIVATED push found', moves.length === 1 && Math.abs(moves[0].t0 - 1) < 1e-9, true);
t('MOTIVATED no cause', unmotivated(moves, [3.0]).length === 0, false); t('MOTIVATED word 2 frames before start', unmotivated(moves, [1 - 2 / 30]).length === 0, true);
t('MOTIVATED cause 5 frames off', unmotivated(moves, [1 - 5 / 30]).length === 0, false); t('MOTIVATED word on the stop', unmotivated(moves, [1.4]).length === 0, true);
// VARIETY (measured). m(h, cx, az, kind): h = head height / frame height
const m = (h: number, cx: number, az: number, kind: Kind = 'single'): Meas => ({h, cx, cy: 0.5, az, kind});
const sc = (l: Meas[]) => variety(l.map((x, i) => ({name: 's' + i, scene: 'a', m: x})));
const pass = (l: Meas[]) => !sc(l).some((v) => !v.soft);   // the gate verdict: PASS = no hard VARIETY issue
const A = m(0.3, 0.5, 0);
t('VARIETY angle-only tweak (az +8) counts as the same shot', sameShot(A, m(0.3, 0.5, 8)), true);
t('VARIETY 3 same shots (az 0, +8, -6)', pass([A, m(0.3, 0.5, 8), m(0.31, 0.52, -6)]), false);
t('VARIETY 3 shots 2 grades and 40 deg apart', pass([A, m(0.15, 0.5, 40), m(0.5, 0.5, 80)]), true);
const full = [m(0.07, 0.5, 0, 'wide'), m(0.25, 0.4, 30, 'two'), m(0.3, 0.6, -35), m(0.4, 0.5, 70, 'insert')];   // wide, OTS, single, insert
t('VARIETY coverage wide+OTS+single+insert (4 shots)', pass(full), true);
t('VARIETY coverage with no OTS / two-shot (4 shots)', pass([full[0], full[2], m(0.2, 0.5, 90), full[3]]), false);
t('VARIETY coverage with no insert (3 shots): warning only', pass(full.slice(0, 3)) && sc(full.slice(0, 3)).length === 1, true);
process.exit(bad);
