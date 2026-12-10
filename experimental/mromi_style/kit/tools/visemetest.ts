// Self-test of chars/visemes.ts, chars/spring.ts, chars/secondary.ts (REALISM_PLAN 5.3 / 5.4 / 5.6). Run by visemetest.sh:
//   npx tsx --tsconfig src/videos/_plantest/tsconfig.json tools/visemetest.ts <keys.json from visemes.py + voice.wav> <voice.wav> [keys.json made without the wav]
import fs from 'node:fs';
import {springFor, springStep, springVel, staggerFrames, ANTICIP, OVERSHOOT, SETTLE} from '../src/engine/chars/spring';
import {mouthAt, VIS_ORDER, OPEN, type VisTrack} from '../src/engine/chars/visemes';
import {follow, secAngles, PARTS, WALK_V} from '../src/engine/chars/secondary';
let bad = 0; const ok = (c: boolean, m: string) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++; };
const J = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const keys: VisTrack = J.keys;

// ---- 4: closed-form spring = the ODE (RK4), 12 % overshoot, settled in 6 frames, 4-frame anticipation
{
  const sp = springFor(OVERSHOOT, SETTLE); let x = 0, v = 0, worst = 0; const h = 0.01, acc = (x: number, v: number) => sp.w * sp.w * (1 - x) - 2 * sp.zeta * sp.w * v;
  for (let i = 1; i <= 3000; i++) { // RK4 to t = 30
    const k1v = acc(x, v), k1x = v, k2v = acc(x + h / 2 * k1x, v + h / 2 * k1v), k2x = v + h / 2 * k1v, k3v = acc(x + h / 2 * k2x, v + h / 2 * k2v), k3x = v + h / 2 * k2v, k4v = acc(x + h * k3x, v + h * k3v), k4x = v + h * k3v;
    x += h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x); v += h / 6 * (k1v + 2 * k2v + 2 * k3v + k4v);
    if (i % 25 === 0) worst = Math.max(worst, Math.abs(x - springStep(i * h, sp)), Math.abs(v - springVel(i * h, sp)));
  }
  ok(worst < 1e-6, `springStep / springVel match RK4 integration of the ODE (worst error ${worst.toExponential(1)})`);
  let peak = 0, tPeak = 0, settle = 0; for (let t = 0; t <= 40; t += 0.01) { const s = springStep(t, sp); if (s > peak) { peak = s; tPeak = t; } if (Math.abs(s - 1) > 0.02) settle = t; }
  ok(Math.abs(peak - 1 - OVERSHOOT) < 1e-3, `overshoot ${(peak - 1).toFixed(4)} (want ${OVERSHOOT}), peak at ${tPeak.toFixed(2)} frames`);
  ok(settle <= SETTLE + 0.5, `within 2 % of the target ${settle.toFixed(2)} frames after the move starts (want about ${SETTLE}); wind-up ${ANTICIP} frames before`);
  for (const z of [0.5, 1, 2]) { const q = {zeta: z, w: 1}; ok(Math.abs(springStep(0, q)) < 1e-12 && Math.abs(springStep(60, q) - 1) < 1e-6 && springStep(5, q) > 0, `zeta ${z}: starts at 0, ends at 1`); }
  ok([1, 2, 3, 4, 5, 9].every((r) => staggerFrames(r) >= 2 && staggerFrames(r) <= 4) && staggerFrames(0) === 0, `stagger: ${[0, 1, 2, 3, 4].map(staggerFrames).join(',')} frames for ranks 0..4 (2-4 after the first)`);
}
// ---- 3: viseme track
{
  let minRun = 1e9; for (let i = 0; i < keys.length - 1; i++) minRun = Math.min(minRun, keys[i + 1][0] - keys[i][0]);
  ok(minRun >= 2, `every mouth shape holds at least 2 frames (shortest run ${minRun}); ${keys.length} keys`);
  ok(new Set(keys.map((k) => k[1])).size === 8, `all 8 shapes occur: ${[...new Set(keys.map((k) => VIS_ORDER[k[1]]))].join('')}`);
  const seq = Array.from({length: 400}, (_, f) => mouthAt(f, keys)), shuffled = [...Array(400).keys()].sort((a, b) => ((a * 7919) % 401) - ((b * 7919) % 401));
  ok(shuffled.every((f) => JSON.stringify(mouthAt(f, keys)) === JSON.stringify(seq[f])), 'mouthAt(f) alone equals mouthAt(f) in a sequence (400 frames, shuffled order)');
  let maxJump = 0; for (let f = 1; f < 400; f++) maxJump = Math.max(maxJump, Math.abs(seq[f]!.open - seq[f - 1]!.open));
  ok(maxJump <= 0.5 + 1e-9, `blending: the open amount never jumps by more than half a step per frame (max ${maxJump.toFixed(2)}, hard cuts would be up to 1.0)`);
  const f0 = keys.find((k) => k[1] === 2)![0], a = mouthAt(f0, keys)!, b = mouthAt(f0 + 1, keys)!;
  ok(a.v === 'A' && a.sx < 1 + 1e-9 && b.sx === 1 && b.sy === 1, `a new shape starts half-blended (scale ${a.sy.toFixed(2)}) and is whole on the next frame`);
  // waveform envelope vs mouth openness
  const buf = fs.readFileSync(process.argv[3]); let o = 12, sr = 0, ch = 1, dOff = 0, dLen = 0;
  while (o + 8 <= buf.length) { const id = buf.toString('ascii', o, o + 4), n = buf.readUInt32LE(o + 4); if (id === 'fmt ') { ch = buf.readUInt16LE(o + 10); sr = buf.readUInt32LE(o + 12); } if (id === 'data') { dOff = o + 8; dLen = Math.min(n, buf.length - dOff); break; } o += 8 + n + (n & 1); }
  const nS = Math.floor(dLen / 2 / ch), X = (i: number) => buf.readInt16LE(dOff + i * 2 * ch) / 32768, nF = Math.floor(nS / sr * 30), env: number[] = [], op: number[] = [];
  for (let f = 0; f < nF; f++) { const i0 = Math.floor(((f - 0.5) / 30) * sr), i1 = Math.floor(((f + 1.5) / 30) * sr); let s = 0, c = 0; for (let i = Math.max(0, i0); i < Math.min(nS, i1); i++) { s += X(i) ** 2; c++; } env.push(Math.sqrt(s / Math.max(1, c))); op.push(mouthAt(f, keys)!.open); }
  const m = (a: number[]) => a.reduce((x, y) => x + y, 0) / a.length, corr = (a: number[], b: number[]) => { const ma = m(a), mb = m(b); let sab = 0, saa = 0, sbb = 0;
    for (let f = 0; f < a.length; f++) { sab += (a[f] - ma) * (b[f] - mb); saa += (a[f] - ma) ** 2; sbb += (b[f] - mb) ** 2; } return sab / Math.sqrt(saa * sbb); };
  const r = corr(env, op);
  console.log(`CORRELATION mouth-open vs voice RMS envelope: r = ${r.toFixed(3)} over ${nF} frames (${(nF / 30).toFixed(1)} s, ${sr} Hz)`);
  ok(r > 0.4, `mouth-open energy correlates with the waveform envelope (r ${r.toFixed(3)} > 0.4)`);
  if (process.argv[4]) { const raw: VisTrack = JSON.parse(fs.readFileSync(process.argv[4], 'utf8')).keys; console.log(`CORRELATION without the audio refinement (phonemes spread over the whisper word times): r = ${corr(env, op.map((_, f) => mouthAt(f, raw)!.open)).toFixed(3)}`); }
  // a random-flapping control: the same openness values in scrambled order must not correlate
  const sh = op.map((_, f) => op[(f * 7919 + 13) % nF]), rs = corr(env, sh); ok(Math.abs(rs) < r - 0.2, `control: the same mouth values in scrambled order give r ${rs.toFixed(3)}`);
  void OPEN;
}
// ---- 6: secondary motion is a pure function of the frame
{
  // a person who walks right from frame 30 to 90 at walking pace, then stops; lateral(g) is the position function
  const lat = (g: number) => WALK_V * Math.max(0, Math.min(g, 90) - 30);
  const ref = Array.from({length: 160}, (_, f) => secAngles(lat, f, 1));
  const order = [...Array(160).keys()].sort((a, b) => ((a * 104729) % 163) - ((b * 104729) % 163));
  ok(order.every((f) => JSON.stringify(secAngles(lat, f, 1)) === JSON.stringify(ref[f])), 'secAngles at frame f alone equals frame f in a sequence (160 frames, shuffled order)');
  ok(ref[10].tie === 0 && ref[10].hair === 0 && ref[10].tail === 0, 'standing still: no motion');
  const steady = ref[85].tie, peak = Math.min(...ref.slice(30, 90).map((r) => r.tie)), after = Math.max(...ref.slice(90, 130).map((r) => r.tie));
  ok(steady < -0.5 * PARTS.tie.gain && peak <= steady - 0.05 && after > 0.05, `walking right: tie trails left (steady ${steady.toFixed(2)} rad, start overshoot ${peak.toFixed(2)}), swings forward when the walk stops (+${after.toFixed(2)})`);
  ok(Math.abs(ref[159].tie) < 0.01, `settles after the stop (frame 159: ${ref[159].tie.toFixed(4)} rad)`);
  const flip = secAngles(lat, 85, -1); ok(Math.abs(flip.tie + steady) < 1e-12, 'mirrored card (dir -1): the angle flips sign with it');
  // chunk invariance: a second "renderer" that only ever knows the position function gives identical frames
  const lat2 = (g: number) => lat(g); ok(secAngles(lat2, 75, 1).tail === ref[75].tail, 'independent evaluation of frame 75 (a chunked render) is identical');
  void follow;
}
console.log(bad ? `VISEME TEST: FAIL (${bad})` : 'VISEME TEST: PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
