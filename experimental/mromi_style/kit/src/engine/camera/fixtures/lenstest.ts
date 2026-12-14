// Self-check for the physical lens, handheld and shot types (REALISM_PLAN 4.1-4.3). Run: tools/lenstest.sh. No story needed.
import {handheld, hhEase, seedOf, HH_ROT_DEG} from '../handheld';
import * as THREE from 'three';
import {assertFiniteCam, blockedBy, coverage, pickClear, NEAR, type Box} from '../guard';
import {direct, fovOf, focalOf, cInfPx, LENS_FOV, type Shot, type SetupX} from '../direct';
let bad = 0; const ok = (c: boolean, m: string) => { if (!c) { bad++; console.log('FAIL', m); } else console.log('ok  ', m); };
const throws = (f: () => unknown, re: RegExp, m: string) => { try { f(); ok(false, m + ' (did not throw)'); } catch (e) { ok(re.test(String(e)), m); } };
const same = (a: {rot: number[]; pos: number[]}, b: typeof a) => JSON.stringify(a) === JSON.stringify(b);
// ---- handheld
const S = seedOf('s3'), N = 900, seq = Array.from({length: N}, (_, f) => handheld(f, S));
ok(same(handheld(123, S), handheld(123, S)), 'handheld: same frame twice = identical');
ok([0, 1, 77, 450, 899].every((f) => same(handheld(f, S), seq[f])), 'handheld: frame f alone = frame f inside a sequence (chunked render)');
ok(!same(handheld(10, 1), handheld(10, 2)), 'handheld: different seeds differ');
const rm = Math.max(...seq.map((h) => Math.hypot(...h.rot))), pm = Math.max(...seq.map((h) => Math.hypot(...h.pos)));
ok(rm <= 1.2 + 1e-9 && rm >= 0.4, `handheld: peak rotation ${rm.toFixed(2)} deg within 0.4-1.2`);
ok(pm <= 3 + 1e-9 && pm >= 1, `handheld: peak translation ${pm.toFixed(2)} cm within 1-3`);
ok(Math.hypot(...HH_ROT_DEG) <= 1.2 + 1e-9, 'handheld: amplitudes cap the rotation at 1.2 deg by construction');
ok(Math.hypot(...handheld(40, S, hhEase(0)).rot) === 0 && hhEase(6) === 1 && hhEase(3) === 0.5 && hhEase(900) === 1, 'handheld: amplitude ramps in over the first 6 frames');
// ---- lens
ok(Math.abs(fovOf(35) - 39.2) < 0.1 && Math.abs(fovOf(24) - 54.8) < 0.1 && Math.abs(focalOf(fovOf(85)) - 85) < 1e-9, 'lens: 24 / 35 mm = 54.8 / 39.2 deg vertical, focalOf inverts fovOf');
ok(LENS_FOV.wide > LENS_FOV.normal && LENS_FOV.normal > LENS_FOV.long && LENS_FOV.long > LENS_FOV.macro, 'lens: old enum maps to 24 / 35 / 85 / 100 mm');
const soft = cInfPx(50, 2.8, 2 * 0.6), sharp = cInfPx(24, 8, 3 * 0.6);
ok(Math.abs(soft - 17.6) < 0.1 && soft * 0.47 > 5 && soft * 0.47 < 12, `lens: 50 mm f/2.8 at 2 m = ${soft.toFixed(1)} px at infinity (x0.47 look scale = ${(soft * 0.47).toFixed(1)}): clearly soft, not smeared`);
ok(Math.abs(sharp - 0.93) < 0.02 && sharp * 0.47 < 0.6, `lens: 24 mm f/8 at 3 m = ${sharp.toFixed(2)} px: nearly everything sharp`);
ok(cInfPx(50, 2.8, 1.2) > cInfPx(50, 5.6, 1.2) && cInfPx(85, 2.8, 1.2) > cInfPx(50, 2.8, 1.2) && cInfPx(50, 2.8, 0.6) > cInfPx(50, 2.8, 3), 'lens: blur grows with focal length, wider aperture, nearer focus');
// ---- direct(): shot fields -> take keys
const W: [string, number, number][] = [['The', 0.1, 0.3], ['old', 0.3, 0.6], ['lantern', 0.6, 1.2], ['was', 1.3, 1.5], ['the', 1.5, 1.6], ['key', 1.6, 2.0]];
const sh = (o: Partial<Shot>): Shot => ({name: 's1', intent: 'tension', sub: 'woman', from: 'MS', start: 'old', land: 'key', why: 'she sees it', ...o});
const key = (o: Partial<Shot>, i = 0) => direct([sh(o)], W, {s1: 0})[0].keys[i] as SetupX;
ok(Math.abs(key({focal: 50}, 1).fov - fovOf(50)) < 1e-9 && key({focal: 50}, 1).lx!.fstop === 8, 'direct: focal 50 sets the fov, fstop defaults to 8 (deep focus, REFERENCE_GAP R0-5)');
ok(Math.abs(key({lens: 'long'}, 0).fov - fovOf(85)) < 1e-9, 'direct: old lens "long" = 85 mm');
ok(key({rig: 'handheld', fstop: 8}, 1).lx!.rig === 'handheld' && key({fstop: 8}, 1).lx!.fstop === 8, 'direct: rig and fstop reach the key');
{ const p = key({pull: {to: 'man', at_word: 'was', dur: 0.4}}, 1).lx!.pull!; ok(p.to === 'man' && p.t0 === 1.3 && p.dur === 0.4, 'direct: pull at_word resolves to seconds'); }
throws(() => key({focal: 60}), /focal 60 mm not one of/, 'direct: focal outside the set');
throws(() => key({fstop: 0.5}), /fstop 0.5 outside/, 'direct: fstop out of range');
throws(() => key({pull: {to: 3, dur: 1}}), /pull needs at_word or at_s/, 'direct: pull without a time');
throws(() => key({type: 'ots'}), /ots needs fg/, 'direct: ots without fg');
throws(() => key({type: 'insert'}), /insert needs a prop/, 'direct: insert on a person');
{ const k = key({type: 'ots', fg: 'man', side: -1}, 1); ok(k.lx!.ots!.fg === 'man' && k.lx!.ots!.side === -1 && Math.abs(k.fov - fovOf(85)) < 1e-9 && k.el === 6, 'direct: ots = 85 mm, el 6, fg and side on the key'); }
{ const k = key({type: 'insert', sub: 'prop:lamp', from: 'CU'}, 1); ok(Math.abs(k.fov - fovOf(100)) < 1e-9 && k.lx!.fstop === 8, 'direct: insert = 100 mm, fstop defaults to 8 (a shot asks for a shallow insert with fstop)'); }
// ---- guards (camera/guard.ts): a non-finite camera throws with its shot (it rendered BLACK); an insert camera is clear of the neighbouring props
{ const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), cam = (o: object = {}) => ({p: V(1, 1, 5), l: V(1, 1, -5), fov: 40, fd: 3, cInf: 2, roll: 0, yaw: 0, pitch: 0, shot: 's16', key: 's161', ...o});
  let n = 0; try { assertFiniteCam(cam(), 1.5); n++; } catch { /* must not throw */ }
  ok(n === 1, 'guard: a finite camera passes');
  throws(() => assertFiniteCam(cam({p: V(NaN, 1, 5)}), 27.4), /shot s16 key s161 at 27.40 s has a non-finite p/, 'guard: NaN position throws with the shot name');
  throws(() => assertFiniteCam(cam({fov: Infinity}), 1), /non-finite fov/, 'guard: infinite fov throws');
  throws(() => assertFiniteCam(cam({l: V(1, 1, 5)}), 1), /zero view direction/, 'guard: camera on its look-at throws');
  // insert: subject (a bowl) on a bench, a second bowl beside the camera and a flower in front of the lens (the 21_microwave s6 / s2 layout)
  const sub: Box = {id: 'bowl', c: [0, 0.7, 0], h: [0.13, 0.16, 0.13]}, at = V(...sub.c), nb: Box[] = [{id: 'bowl2', c: [0.2, 0.66, 0.3], h: [0.12, 0.06, 0.12]}, {id: 'flower', c: [-0.1, 0.7, 0.25], h: [0.06, 0.06, 0.06]}, {id: 'pan', c: [0.05, 0.62, 0.3], h: [0.1, 0.03, 0.1]}];
  const fov0 = 69, el0 = 0, az0 = 0;   // the engine's solveFit, reduced to a search: turn / raise the view, narrow the fov by m, back off until the whole subject box is in the frame
  const cams = (f: {dAz: number; dEl: number; m: number}) => { const fov = 2 * Math.atan(Math.tan(fov0 * Math.PI / 360) / f.m) * 180 / Math.PI, az = (az0 + f.dAz) * Math.PI / 180, el = (el0 + f.dEl) * Math.PI / 180;
    for (let d = 0.25; d < 9; d += 0.01) { const p = at.clone().add(V(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(d)), pc = new THREE.PerspectiveCamera(fov, 9 / 16, NEAR, 450);
      pc.position.copy(p); pc.lookAt(at); pc.updateMatrixWorld(true); pc.updateProjectionMatrix();
      if ([-1, 1].every((x) => [-1, 1].every((y) => [-1, 1].every((z) => { const q = V(sub.c[0] + x * sub.h[0], sub.c[1] + y * sub.h[1], sub.c[2] + z * sub.h[2]).project(pc); return Math.abs(q.x) < 0.95 && Math.abs(q.y) < 0.95 && q.z < 1; })))) return {p, pc, fov}; }
    throw new Error('fixture: no fit'); };
  const f0 = {dAz: 0, dEl: 0, m: 1}, c0 = cams(f0);
  ok(blockedBy(c0, at, nb) !== null, `insert: the framing as solved (${c0.p.distanceTo(at).toFixed(2)} u from the subject, 0.08 u from the other bowl) is blocked`);
  ok(Math.max(...nb.map((o) => coverage(c0.p, at, o, c0.fov))) > 0.25, 'insert: the blocked framing really has a prop over a quarter of the frame');
  const fix = pickClear(at, nb, (f) => [cams(f)]);
  ok(fix !== null, 'insert: a clear camera exists');
  if (fix) { const {p, pc} = cams(fix);
    const cov = Math.max(...nb.map((o) => coverage(p, at, o, cams(fix).fov)));
    ok(blockedBy({p, fov: cams(fix).fov}, at, nb) === null && cov <= 0.25, `insert: no other prop covers more than a quarter of the frame (worst ${(100 * cov).toFixed(0)} %; the solved framing had ${(100 * Math.max(...nb.map((o) => coverage(c0.p, at, o, c0.fov)))).toFixed(0)} %)`);
    ok(p.distanceTo(at) >= 8 * NEAR, `insert: ${p.distanceTo(at).toFixed(2)} u from the subject (>= 8 x near)`);
    const n = at.clone().project(pc); ok(Math.hypot(n.x, n.y) < 0.02, 'insert: subject centred');
    ok([-1, 1].every((x) => [-1, 1].every((y) => [-1, 1].every((z) => { const q = V(sub.c[0] + x * sub.h[0], sub.c[1] + y * sub.h[1], sub.c[2] + z * sub.h[2]).project(pc); return Math.abs(q.x) < 1 && Math.abs(q.y) < 1 && q.z < 1; }))), 'insert: the whole subject box is inside the frame and in front of the camera'); }
}
console.log(bad ? `FAIL (${bad})` : 'PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
