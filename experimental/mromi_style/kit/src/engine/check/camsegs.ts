// Camera segments of a frame range, classified by the camera's own displacement each frame: along its view (PUSH IN / PULL OUT),
// vertical (CRANE UP / DOWN), sideways (TRACK/ARC), a lens change with the camera still (ZOOM IN / OUT) or nothing (HOLD).
// Runs under 4 frames are folded into the one before. Used by the direction sheet and the ONEMOVE gate.
import {camAt} from '../camera/camera';
export type Seg = {k: string; trav: number; t0: number; t1: number; d0: number; d1: number; fov0: number; fov1: number; y0: number; y1: number};
export function camSegs(fa: number, fb: number): Seg[] {
  const segs: Seg[] = []; let prev = camAt(fa / 30);
  for (let fr = fa + 1; fr < fb; fr++) {
    const c = camAt(fr / 30), mv = c.p.distanceTo(prev.p), dy = c.p.y - prev.p.y;
    let ax = 0; const fw = prev.l.clone().sub(prev.p).normalize(), dv = c.p.clone().sub(prev.p), ax0 = dv.dot(fw), lat = Math.hypot(dv.x - ax0 * fw.x, dv.z - ax0 * fw.z); ax = ax0;
    // a lens change decides IN or OUT by the frame width at the subject (focus * tan(fov/2)): a snap zoom that backs the camera
    // off to hold the framing still reads as going in (s13), so it is a ZOOM, not a PUSH then a PULL
    const tn = (f: number) => Math.tan((f * Math.PI) / 360), dw = c.focus * tn(c.fov) - prev.focus * tn(prev.fov), lens = Math.abs(c.fov - prev.fov) >= 0.02;
    if (lens) ax = Math.abs(dw) / tn(c.fov);
    const k = lens ? (dw < 0 ? 'ZOOM IN' : 'ZOOM OUT') : mv < 0.0015 ? 'HOLD'
      : Math.abs(ax) >= lat && Math.abs(ax) >= Math.abs(dy) ? (ax > 0 ? 'PUSH IN' : 'PULL OUT') : Math.abs(dy) > lat ? (dy > 0 ? 'CRANE UP' : 'CRANE DOWN') : 'TRACK/ARC';
    const s = segs[segs.length - 1];
    if (s && s.k === k) { s.trav += Math.abs(ax); s.t1 = fr / 30; s.d1 = c.focus; s.fov1 = c.fov; s.y1 = c.p.y; }
    else segs.push({k, trav: Math.abs(ax), t0: (fr - 1) / 30, t1: fr / 30, d0: prev.focus, d1: c.focus, fov0: prev.fov, fov1: c.fov, y0: prev.p.y, y1: c.p.y});
    prev = c;
  }
  if (segs.length) segs[segs.length - 1].t1 = fb / 30;
  const S: Seg[] = []; for (const s of segs) { const p = S[S.length - 1]; if (p && s.t1 - s.t0 < 4 / 30) { if (p.k === s.k) p.trav += s.trav; p.t1 = s.t1; p.d1 = s.d1; p.fov1 = s.fov1; p.y1 = s.y1; } else S.push({...s}); }
  return S;
}
/** seconds of going in (PUSH IN, ZOOM IN) and of going out (PULL OUT, ZOOM OUT) in a shot, counting only segments that travel >= 3 % of the subject distance (breathing
 *  of a few centimetres while a subject sits down is not a move) */
export const pushPull = (S: Seg[]) => { const big = (s: Seg) => s.trav >= 0.03 * Math.max(0.3, s.d0);
  return {push: S.filter((s) => /IN$/.test(s.k) && big(s)).reduce((a, s) => a + s.t1 - s.t0, 0), pull: S.filter((s) => /OUT$/.test(s.k) && big(s)).reduce((a, s) => a + s.t1 - s.t0, 0)}; };
