// Self-check for the physical lens, handheld and shot types (REALISM_PLAN 4.1-4.3). Run: tools/lenstest.sh. No story needed.
import {handheld, hhEase, seedOf, HH_ROT_DEG} from '../handheld';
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
ok(Math.abs(key({focal: 50}, 1).fov - fovOf(50)) < 1e-9 && key({focal: 50}, 1).lx!.fstop === 2.8, 'direct: focal 50 sets the fov, fstop defaults to 2.8');
ok(Math.abs(key({lens: 'long'}, 0).fov - fovOf(85)) < 1e-9, 'direct: old lens "long" = 85 mm');
ok(key({rig: 'handheld', fstop: 8}, 1).lx!.rig === 'handheld' && key({fstop: 8}, 1).lx!.fstop === 8, 'direct: rig and fstop reach the key');
{ const p = key({pull: {to: 'man', at_word: 'was', dur: 0.4}}, 1).lx!.pull!; ok(p.to === 'man' && p.t0 === 1.3 && p.dur === 0.4, 'direct: pull at_word resolves to seconds'); }
throws(() => key({focal: 60}), /focal 60 mm not one of/, 'direct: focal outside the set');
throws(() => key({fstop: 0.5}), /fstop 0.5 outside/, 'direct: fstop out of range');
throws(() => key({pull: {to: 3, dur: 1}}), /pull needs at_word or at_s/, 'direct: pull without a time');
throws(() => key({type: 'ots'}), /ots needs fg/, 'direct: ots without fg');
throws(() => key({type: 'insert'}), /insert needs a prop/, 'direct: insert on a person');
{ const k = key({type: 'ots', fg: 'man', side: -1}, 1); ok(k.lx!.ots!.fg === 'man' && k.lx!.ots!.side === -1 && Math.abs(k.fov - fovOf(85)) < 1e-9 && k.el === 6, 'direct: ots = 85 mm, el 6, fg and side on the key'); }
{ const k = key({type: 'insert', sub: 'prop:lamp', from: 'CU'}, 1); ok(Math.abs(k.fov - fovOf(100)) < 1e-9 && k.lx!.fstop === 2.8, 'direct: insert = 100 mm f/2.8'); }
console.log(bad ? `FAIL (${bad})` : 'PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
