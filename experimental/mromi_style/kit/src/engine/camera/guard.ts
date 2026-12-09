// ENGINE camera/guard: two pure checks the camera and render share (no story needed, so tools/lenstest.sh can test them).
//  1. assertFiniteCam: a camera with a NaN / Infinity position, aim, fov or focus renders as a BLACK frame (three's matrices go NaN, every
//     pixel is discarded and only the HTML caption is left). It throws instead, with the shot name, key and time.
//  2. clearInsert: an insert (ECU / CU on a prop) is framed from a few tenths of a kit unit. On a crowded bench that camera lands inside
//     the neighbouring prop (an out-of-focus wedge of its wall) or behind it. pickClear finds the nearest azimuth / elevation / distance where
//     no other prop in front of the subject covers more than a quarter of the frame (a prop across the near plane counts as covering all of it); a longer lens keeps the framing.
import * as THREE from 'three';

/** the render camera's near plane (render/Video.tsx: ThreeCanvas camera prop) */
export const NEAR = 0.05;
/** a box: centre and half extents, kit units */
export type Box = {id: string; c: [number, number, number]; h: [number, number, number]; person?: boolean};

export function assertFiniteCam(c: {p: THREE.Vector3; l: THREE.Vector3; fov: number; fd: number; cInf: number; roll: number; yaw: number; pitch: number; shot: string; key: string}, rt: number) {
  const bad = (['p', 'l'] as const).filter((k) => !c[k].toArray().every(Number.isFinite)).concat((['fov', 'fd', 'cInf', 'roll', 'yaw', 'pitch'] as const).filter((k) => !Number.isFinite(c[k])) as any);
  if (bad.length || !(c.fov > 1 && c.fov < 170) || c.p.distanceToSquared(c.l) < 1e-12)
    throw new Error(`camera: shot ${c.shot} key ${c.key} at ${rt.toFixed(2)} s has a ${bad.length ? 'non-finite ' + bad.join(', ') : c.p.distanceToSquared(c.l) < 1e-12 ? 'zero view direction' : 'fov outside 1-170 deg (' + c.fov + ')'}: it would render a black frame`);
}

/** share (0-1) of the 9:16 frame that box o covers, seen from p aimed at `at` with vertical fov `fov` deg; 0 for a box wholly behind the near plane; a corner behind it is projected from the near plane (a box across the lens covers everything) */
export function coverage(p: THREE.Vector3, at: THREE.Vector3, o: Box, fov: number): number {
  const f = at.clone().sub(p).normalize(), r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize(), u = new THREE.Vector3().crossVectors(r, f), T = Math.tan(fov * Math.PI / 360);
  let x0 = 9, x1 = -9, y0 = 9, y1 = -9, front = 0;
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) {
    const v = new THREE.Vector3(o.c[0] + sx * o.h[0], o.c[1] + sy * o.h[1], o.c[2] + sz * o.h[2]).sub(p), zz = v.dot(f), z = Math.max(zz, NEAR); if (zz > NEAR) front++;
    const x = v.dot(r) / (z * T * 9 / 16), y = v.dot(u) / (z * T); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  if (!front) return 0;
  return Math.max(0, Math.min(1, x1) - Math.max(-1, x0)) * Math.max(0, Math.min(1, y1) - Math.max(-1, y0)) / 4;
}
/** a person standing across the camera plane (some of the body from 0.1 behind to 0.4 in front of the lens): projected, her feet and head land on
 *  opposite sides of the lens and the FGBLOCK gate (and a viewer) reads a full-frame body, whatever the lateral distance */
function straddles(p: THREE.Vector3, f: THREE.Vector3, o: Box): boolean {
  let lo = 1e9, hi = -1e9;
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) { const d = new THREE.Vector3(o.c[0] + sx * o.h[0], o.c[1] + sy * o.h[1], o.c[2] + sz * o.h[2]).sub(p).dot(f); lo = Math.min(lo, d); hi = Math.max(hi, d); }
  return hi > -0.1 && lo < 0.4;
}
/** a camera at p (vertical fov `fov`, aimed at the subject point `at`) is blocked by the first box that stands nearer than the subject (or beside
 *  the lens) and covers more than `maxCover` (a quarter) of the frame: a wall of out-of-focus wood or a boulder across the picture. A prop that
 *  is small in the picture, behind the camera or out of frame never blocks (dressing in the foreground is wanted). null = clear */
export function blockedBy(c: {p: THREE.Vector3; fov: number}, at: THREE.Vector3, boxes: Box[], maxCover = 0.25): string | null {
  const {p} = c, f = at.clone().sub(p), dS = f.length();
  for (const o of boxes) { if (o.person && straddles(p, f.clone().divideScalar(dS), o)) return o.id;
    if (new THREE.Vector3(...o.c).sub(p).dot(f) / dS < dS && coverage(p, at, o, c.fov) > maxCover) return o.id; }
  return null;
}

/** a change to an insert camera: rotate about the subject by dAz (azimuth) and dEl (raise the camera), back off by m along the view axis (fov narrowed by m: same framing) */
export type Fix = {dAz: number; dEl: number; m: number};
/** `cams(fix)` = the camera positions of every key of the take under that change. Never more than 48 deg round (the set is dressed for the
 *  shot's side): |dAz| <= 24 first, then 48; inside that the smallest m, then the smallest raise, then the smallest |dAz|. First change where no camera is blocked wins; null = none. */
export function pickClear(at: THREE.Vector3, boxes: Box[], cams: (f: Fix) => {p: THREE.Vector3; fov: number}[]): Fix | null {
  for (const maxA of [24, 48]) for (const m of [1, 1.35, 1.8, 2.4, 3.2, 4.5]) for (const dEl of [0, 12, 24, 36, 48, 60]) for (let a = 0; a <= maxA; a += 8) for (const sg of a ? [1, -1] : [1]) {
    const f = {dAz: a * sg, dEl, m}; if (cams(f).every((c) => !blockedBy(c, at, boxes))) return f;
  }
  return null;
}
