// node tools/animlint.mjs <scene> <a-b> [fps=30]  -> animation QC from per-frame character state (no screenshots).
// Checks: root sliding while not walking, frozen active poses, abrupt pose jumps, yaw flips, group action sync (everyone doing the same thing at once), repeated cycles are flagged by the frozen/sync checks.
import { spawnSync } from 'node:child_process';
const [scene, range, fps = 30] = process.argv.slice(2);
const r = spawnSync('node', ['render.mjs', scene, range, 'out/_anim'], { env: { ...process.env, ANIM: '1', FAST: '1' }, encoding: 'utf8', maxBuffer: 1e9 });
const F = r.stdout.split('\n').filter(l => l.startsWith('ANIM ')).map(l => JSON.parse(l.slice(5))), issues = [], MOVE = new Set(['walk', 'run']), ACTIVE = new Set(['pull', 'push', 'lift', 'laughBend', 'slapKnee', 'tearWipe', 'touch', 'grab', 'carry', 'cheer', 'gasp', 'doubleTake']);
const names = [...new Set(F.flatMap(f => f.s.map(c => c.name)))], by = (n) => F.map(f => ({ f: f.f, ...f.s.find(c => c.name === n) }));
for (const n of names) { const A = by(n); let still = 0;
  for (let i = 1; i < A.length; i++) { const a = A[i - 1], b = A[i], dt = (b.f - a.f) / fps || 1 / fps, sp = Math.hypot(b.x - a.x, b.z - a.z) / dt;
    if (!MOVE.has(b.action) && sp > 0.3) issues.push(`${n} f${b.f}: slides ${sp.toFixed(2)} m/s while '${b.action}'`);
    const dl = Math.abs(b.lean - a.lean) / dt, dd = Math.abs(b.drop - a.drop) / dt; if (b.k === 1 && a.k === 1 && (dl > 9 || dd > 1800)) issues.push(`${n} f${b.f}: abrupt pose change (lean ${dl.toFixed(1)}/s, drop ${dd.toFixed(0)}/s)`);
    let dy = Math.abs(b.yaw - a.yaw); dy = Math.min(dy, 2 * Math.PI - dy); if (dy / dt > 8) issues.push(`${n} f${b.f}: yaw flips ${(dy * 57.3).toFixed(0)} deg in one step`);
    const same = a.action === b.action && a.emotion === b.emotion && a.lean === b.lean && a.drop === b.drop && Math.abs(a.bob - b.bob) < 1e-6 && Math.abs(a.hy - b.hy) < 1e-4; still = same && b.onscreen ? still + dt : 0;
    if (still > 1.2 && ACTIVE.has(b.action)) { issues.push(`${n} f${b.f}: frozen '${b.action}' for ${still.toFixed(1)} s`); still = -99; } } }
for (const f of F) { const on = f.s.filter(c => c.onscreen); if (on.length >= 3) { const m = {}; on.forEach(c => m[c.action] = (m[c.action] || 0) + 1); const [a, k] = Object.entries(m).sort((x, y) => y[1] - x[1])[0]; if (k === on.length && ACTIVE.has(a) && a !== 'pull') issues.push(`f${f.f}: all ${k} visible characters perform '${a}' together`); } }
const uniq = [...new Set(issues.map(s => s.replace(/ f\d+/, '')))];
console.log(`${F.length} frames, ${names.length} characters, ${issues.length} findings`); uniq.slice(0, 40).forEach(s => console.log(' -', s));
process.exit(issues.length ? 1 : 0);
