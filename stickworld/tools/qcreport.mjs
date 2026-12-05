// node tools/qcreport.mjs out/x.qcx : production QC over measured per-frame state. Exit 1 on any FAIL. Categories: SPATIAL CHARACTER INTERACTION CAMERA STORY.
import fs from 'node:fs';
const rows = fs.readFileSync(process.argv[2], 'utf8').split('\n').filter(Boolean).map(l => JSON.parse(l)).sort((a, b) => a.f - b.f);
const EQ = { walk: ['walk', 'carryWalk', 'dragWalk', 'pushWalk'], pullHeavy: ['dragWalk', 'pullHeavy'], pushHeavy: ['pushWalk', 'pushHeavy'], carryWalk: ['carryWalk'], stand: ['stand', 'walk'], lookAround: ['lookAround', 'stand'] }; const flags = {}; const add = (cat, key, f, msg) => { const k = cat + ' ' + key; (flags[k] = flags[k] || { cat, msg, frames: [] }).frames.push(f); };
const step = rows.length > 1 ? rows[1].f - rows[0].f : 1, plan = (rows.find(r => r.plan) || {}).plan || [];
let prev = null, still = {};
for (const r of rows) {
  for (const [n, a] of Object.entries(r.actors)) {
    // SPATIAL
    a.feet.forEach((F, k) => { if (!F.lifted && F.d != null && F.d > 0.04) add('SPATIAL', `hover ${n}`, r.f, `${n} foot ${k} hovers ${(F.d * 100).toFixed(0)} cm above the surface`); if (!F.lifted && F.d != null && F.d < -0.04) add('SPATIAL', `sunk ${n}`, r.f, `${n} foot ${k} sunk ${(-F.d * 100).toFixed(0)} cm into the surface`); });
    if (a.walkable === false) add('SPATIAL', `offsurface ${n}`, r.f, `${n} root is not on a walkable surface`);
    if (a.inObstacle) add('SPATIAL', `inobstacle ${n}`, r.f, `${n} root is inside an obstacle`);
    if (Math.abs(a.root[1] - (a.ground + (a.air || 0))) > 0.02) add('SPATIAL', `rooty ${n}`, r.f, `${n} root y ${a.root[1]} != surface ${a.ground}`);
    // CHARACTER
    const sig = a.action + '|' + a.hands.map(h => h.join()).join('|') + a.head.join(); if (still[n] && still[n].sig === sig) still[n].n++; else still[n] = { sig, n: 0, f: r.f };
    if (still[n].n * step >= 45 && !/hide/.test(a.action)) add('CHARACTER', `frozen ${n}`, r.f, `${n} pose unchanged for >= 1.5 s`);
    if (a.inFrame && a.headH > 0.42) add('CAMERA', 'oversizedface', r.f, `a head fills > 42% of the frame height (${n})`);
  }
  // CAMERA
  const vis = Object.values(r.actors).filter(a => a.inFrame && !a.occludedFromCam).length, objIn = Object.values(r.objects).some(o => o.inCam);
  if (vis === 0 && !objIn) add('CAMERA', 'empty', r.f, 'no character and no story object in frame');
  if (vis === 0 && objIn) add('CAMERA', 'objectonly', r.f, 'only an object in frame (no character)');
  if (prev && !r.isCut && r.shot === prev.shot) { const dy = Math.atan2(r.dir[0], r.dir[2]) - Math.atan2(prev.dir[0], prev.dir[2]); const d = Math.abs(Math.atan2(Math.sin(dy), Math.cos(dy))); if (d > 0.35 * step / 3) add('CAMERA', 'yawjump', r.f, `camera yaw changed ${(d * 57).toFixed(0)} deg in one step without a cut`); }
  // INTERACTION
  for (const [n, o] of Object.entries(r.objects)) { if (o.held && o.gripErr != null && o.gripErr > 0.18) add('INTERACTION', `grip ${n}`, r.f, `${n} is ${(o.gripErr * 100).toFixed(0)} cm from the hands that hold it`); if (o.ground != null && o.pos[1] < o.ground - 0.03) add('INTERACTION', `objsunk ${n}`, r.f, `${n} sunk below the surface`); }
  prev = r; }
// INTERACTION/STORY from the plan: every micro-beat's clip must be performed by its agents during its window; hide beats must conceal from the threat
for (const p of plan) { if (!p.clip || !p.agents) continue; const win = rows.filter(r => r.t >= p.t0 + 0.4 && r.t <= p.t1); if (!win.length) continue;
  for (const n of p.agents) { const ok = win.filter(r => r.actors[n] && (r.actors[n].action === p.clip || (EQ[p.clip] || []).includes(r.actors[n].action))).length / win.length; if (ok < 0.5) add('STORY', `clip ${p.id} ${n}`, win[0].f, `beat ${p.id} wants '${p.clip}' for ${n} but only ${(ok * 100).toFixed(0)}% of its frames show it`); }
  if (p.clip === 'hide') { const late = win.filter(r => r.t > p.t0 + 1.0); const hid = late.filter(r => p.agents.every(n => r.actors[n].hiddenFromThreat !== false)).length / Math.max(1, late.length); if (late.length && hid < 0.7) add('INTERACTION', `hide ${p.id}`, late[0].f, `hide beat ${p.id}: heads hidden from the threat only ${(hid * 100).toFixed(0)}% of the time`); } }
let fail = 0; const cats = {}; for (const [k, v] of Object.entries(flags)) { const fr = v.frames, frac = fr.length / rows.length; const bad = frac > 0.04 || fr.length >= 4; cats[v.cat] = (cats[v.cat] || 0) + (bad ? 1 : 0); if (bad) fail++; console.log(`${bad ? 'FAIL' : 'warn'} ${k}: ${v.msg} -- ${fr.length} samples, f${fr[0]}..f${fr[fr.length - 1]}`); }
console.log(`QC ${fail ? 'FAILED' : 'PASSED'}: ${rows.length} samples, ${fail} failing checks`, JSON.stringify(cats)); process.exit(fail ? 1 : 0);
