// Pure decision rules of the camera gates (no story or three.js imports): check_framing / check_direction measure the picture,
// these decide. tools/camtest.sh runs them on plain numbers (fixtures/cam/camtest.ts).
const EPS = 1e-9;

// ---- composition (check_framing). u = screen x 0..1, gap = fraction of frame height ----
/** the nearer eye on a vertical third line (+-0.06 of the frame width), unless the shot declares symmetry */
export const thirdsOk = (u: number, symmetry = false) => symmetry || Math.abs(u - 1 / 3) <= 0.06 + EPS || Math.abs(u - 2 / 3) <= 0.06 + EPS;
/** space above the head, 5-12 % of the frame height */
export const headroomOk = (gap: number) => gap >= 0.05 - EPS && gap <= 0.12 + EPS;
/** head at screen x u facing right (face = 1) or left (-1): the space in front is >= 1.5x the space behind */
export const leadOk = (u: number, face: 1 | -1) => (face > 0 ? 1 - u : u) + EPS >= 1.5 * (face > 0 ? u : 1 - u);

// ---- MOTIVATED (check_direction). All times in seconds ----
/** camera moves = runs of per-frame speed above thr (gaps under 4 frames merged, runs under 4 frames dropped); speeds[i] is the speed at t0 + i/30 */
export function moveRuns(speeds: number[], t0: number, thr = 0.0035) {
  const runs: {t0: number; t1: number}[] = []; let a = -1, gap = 0;
  const close = (end: number) => { if (a >= 0 && end - a + 1 >= 4) runs.push({t0: t0 + a / 30, t1: t0 + end / 30}); a = -1; };
  speeds.forEach((s, i) => { if (s > thr) { if (a < 0) a = i; gap = 0; } else if (a >= 0 && ++gap >= 4) close(i - gap); });
  close(speeds.length - 1 - gap); return runs;
}
/** moves that neither start nor stop within `tol` frames of an event (subject act / gaze change, word onset) */
export const unmotivated = (moves: {t0: number; t1: number}[], events: number[], tol = 3) =>
  moves.filter((m) => !events.some((e) => Math.abs(e - m.t0) * 30 <= tol + EPS || Math.abs(e - m.t1) * 30 <= tol + EPS));

// ---- VARIETY (check_direction): measured outcomes of a shot ----
/** size grades by the subject's head height as a fraction of frame height (non-person subjects: bounding-box height): ECU CU MCU MS MW WS */
const GRADE_MIN = [0.6, 0.4, 0.28, 0.18, 0.1];
export const GRADES = ['ECU', 'CU', 'MCU', 'MS', 'MW', 'WS'];
export const grade = (h: number) => { const i = GRADE_MIN.findIndex((m) => h >= m); return i < 0 ? 5 : i; };
export type Kind = 'wide' | 'two' | 'single' | 'insert';
/** h: subject height (frame fraction); cx, cy: subject centre (0..1 of the frame); az: camera azimuth round the subject (deg) */
export type Meas = {h: number; cx: number; cy: number; az: number; kind: Kind};
const angDiff = (a: number, b: number) => { const d = Math.abs(a - b) % 360; return d > 180 ? 360 - d : d; };
/** the same picture: azimuth within 15 deg, same size grade, centre moved under 0.08 of the frame */
export const sameShot = (a: Meas, b: Meas) => angDiff(a.az, b.az) < 15 && grade(a.h) === grade(b.h) && Math.hypot(a.cx - b.cx, a.cy - b.cy) < 0.08;
export type VarIssue = {name: string; soft: boolean; msg: string};
/** shots in film order. 3 same shots in a row in a scene fail; a scene needs a wide, a two-shot / OTS, a single and an insert (fail at >= 4 shots, warn at 2-3) */
export function variety(shots: {name: string; scene: string; m: Meas}[]): VarIssue[] {
  const out: VarIssue[] = [], scenes = new Map<string, typeof shots>();
  for (const s of shots) scenes.set(s.scene, [...(scenes.get(s.scene) ?? []), s]);
  for (const [sc, l] of scenes) {
    const fmt = (s: (typeof shots)[0]) => `${s.name} ${GRADES[grade(s.m.h)]} az ${Math.round(s.m.az)}`;
    for (let i = 2; i < l.length; i++) if (sameShot(l[i - 2].m, l[i - 1].m) && sameShot(l[i - 1].m, l[i].m))
      out.push({name: l[i].name, soft: false, msg: `${l[i].name}: VARIETY - 3 shots in a row look the same (${l.slice(i - 2, i + 1).map(fmt).join(', ')}): change the staging or the coverage, not the label`});
    const miss = (['wide', 'two', 'single', 'insert'] as Kind[]).filter((k) => !l.some((s) => s.m.kind === k));
    if (l.length >= 2 && miss.length) out.push({name: l[l.length - 1].name, soft: l.length < 4, msg: `${l[l.length - 1].name}: VARIETY - scene ${sc || '(none)'} (${l.length} shots) has no ${miss.join(' / ')} shot (needs a wide, a two-shot or OTS, a single and an insert)`});
  }
  return out;
}
