// Character generator: spec -> Forma parts (volumetric stylized body) -> BoneDry skeleton + geodesic-voxel skin + walk clip -> skinned GLB (cached).
// Frame: Z-up metres, forward +X, left +Y (BoneDry biped convention). All engines run as EXTERNAL processes.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { spawnSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
import { findForma } from '../forma/runner.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(here, '../assets/char3d');
const f = (n) => (+n).toFixed(4), v3 = (a) => `(${a.map(f).join(',')})`, col = (c) => { const h = c.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255); };
export const GEN_VERSION = 'v7';   // bump when formaScript/boneScript output changes (cache key = spec + this)
export const DEFAULT = { name: 'kid', h: 1.55, headR: 0.2, headSq: 1.0, headTall: 1.08, chestR: 0.15, hipR: 0.14, waist: 0.11, legR: 0.055, armR: 0.042, handR: 0.055, shoeL: 0.17, shoeH: 0.075, neck: 0.05,
  skin: '#f1cfae', shirt: '#d8452f', sleeve: null, pants: '#2a3a5a', shoes: '#2a2420', hair: { style: 'short', color: '#3a2a20' }, hat: null, coat: false, coatLen: 0.55, skirt: false };
const ell = (rx, rz, n = 12, z0 = 0) => { const p = []; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + Math.PI * i / n; p.push([Math.max(0.0015, rx * Math.cos(a)), z0 + rz * (1 + Math.sin(a))]); } return p; };   // lathe profile of an ellipsoid, bottom z0
const prof = (pts) => `revolve([${pts.map(([r, z]) => `(${f(r)},${f(z)})`).join(',')}], segs=24)`;
export function boneTable(s) { const k = s.h / 1.68, K = (a) => a.map((v, i) => v * k), pz = 0.88;   // legs/torso scale with height; head sits on top
  const T = (n, p, h, t, tag) => ({ n, p, h: K(h), t: K(t), tag }), headTop = 1.48 + 0.2 * s.headTall * s.headR / 0.2;
  return [T('pelvis', null, [0, 0, 0.88], [0, 0, 1.06], 'pelvis'), T('spine', 'pelvis', [0, 0, 1.06], [0, 0, 1.28], 'spine'), T('chest', 'spine', [0, 0, 1.28], [0, 0, 1.48], 'chest'), T('head', 'chest', [0, 0, 1.48], [0, 0, headTop], 'head'),
    T('thigh_L', 'pelvis', [0, 0.11, 0.88], [0, 0.11, 0.46], 'leg_L'), T('shin_L', 'thigh_L', [0, 0.11, 0.46], [0, 0.11, 0.05], 'leg_L'), T('foot_L', 'shin_L', [0, 0.11, 0.05], [0.11, 0.11, 0.04], 'foot_L'),
    T('thigh_R', 'pelvis', [0, -0.11, 0.88], [0, -0.11, 0.46], 'leg_R'), T('shin_R', 'thigh_R', [0, -0.11, 0.46], [0, -0.11, 0.05], 'leg_R'), T('foot_R', 'shin_R', [0, -0.11, 0.05], [0.11, -0.11, 0.04], 'foot_R'),
    T('upper_arm_L', 'chest', [0, 0.21, 1.38], [0, 0.36, 1.13], 'arm_L'), T('forearm_L', 'upper_arm_L', [0, 0.36, 1.13], [0, 0.48, 0.90], 'arm_L'),
    T('upper_arm_R', 'chest', [0, -0.21, 1.38], [0, -0.36, 1.13], 'arm_R'), T('forearm_R', 'upper_arm_R', [0, -0.36, 1.13], [0, -0.48, 0.90], 'arm_R')]; }
export function formaScript(s) { s = { ...DEFAULT, ...s, hair: { ...DEFAULT.hair, ...(s.hair || {}) } }; const k = s.h / 1.68, o = [], M = (r, c, rough = 0.7) => ` | mat("${r}", color=${v3(col(c))}, roughness=${rough})`;
  const lim = (name, a, b, r0, r1, role, c) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2];   // tapered capsule from a to b
    const p = prof([[0.001, -r0 * 0.9], [r0 * 0.6, -r0 * 0.75], [r0, 0], [(r0 + r1) / 2, L / 2], [r1, L], [r1 * 0.6, L + r1 * 0.75], [0.001, L + r1 * 0.9]]), ax = Math.atan2(Math.hypot(dx, dy), dz) * 180 / Math.PI, az = Math.atan2(dy, dx) * 180 / Math.PI;
    o.push(`${name} = ${p} | rot(0, ${f(ax)}, 0) | rot(0, 0, ${f(az + (dx === 0 && dy === 0 ? 0 : 0))}) | move(${f(a[0])}, ${f(a[1])}, ${f(a[2])})${M(role, c)}`); };
  const P = (x, y, z) => [x * k, y * k, z * k], armC = s.sleeve || s.shirt, pantsC = s.pants;
  // legs (pants) + shoes
  for (const [sd, y] of [['L', 1], ['R', -1]]) { const hip = P(0, 0.11 * y, 0.9), kn = P(0, 0.11 * y, 0.47), an = P(0, 0.11 * y, 0.1);
    lim(`thigh_${sd}`, hip, kn, s.legR * 1.2, s.legR * 0.95, 'pants', pantsC); lim(`shin_${sd}`, kn, an, s.legR * 0.95, s.legR * 0.8, 'pants', pantsC);
    o.push(`shoe_${sd} = sphere(1.0, segs=20) | scale(${f(s.shoeL * 0.5)}, ${f(s.shoeL * 0.3)}, ${f(s.shoeH * 0.5)}) | move(${f(0.045 * k)}, ${f(0.11 * k * y)}, ${f(s.shoeH * 0.5)})${M('shoes', s.shoes, 0.55)}`); }
  // hips + torso (+ optional coat skirt)
  o.push(`hips = ${prof(ell(s.hipR, 0.15 * k, 14, 0.8 * k))} | scale(1, 1.05, 1)${M('pants', pantsC)}`);
  const tz = 1.0 * k, th = 0.5 * k; o.push(`torso = ${prof([[0.001, tz], [s.hipR * 0.9, tz + 0.02], [s.waist + 0.02, tz + th * 0.3], [s.chestR * 0.95, tz + th * 0.62], [s.chestR, tz + th * 0.82], [s.chestR * 0.7, tz + th * 0.96], [0.001, tz + th]])}${M('shirt', s.shirt, 0.8)}`);
  if (s.tie) o.push(`tie = sphere(1.0, segs=12) | scale(0.02, ${f(0.04)}, ${f(0.12 * k)}) | move(${f(s.chestR * 1.0 + 0.012)}, 0, ${f(1.2 * k)})${M('tie', s.tie, 0.6)}`);
  if (s.coat) o.push(`coat_skirt = ${prof([[0.001, (0.92 - s.coatLen) * k], [s.hipR * 1.95, (0.92 - s.coatLen) * k + 0.01], [s.hipR * 1.6, 0.8 * k], [s.waist + 0.02, 1.06 * k], [0.001, 1.06 * k]])}${M('shirt', s.shirt, 0.85)}`);
  // arms (sleeves) + hands
  for (const [sd, y] of [['L', 1], ['R', -1]]) { const sh = P(0, 0.21 * y, 1.38), el = P(0, 0.36 * y, 1.13), wr = P(0, 0.48 * y, 0.90);
    lim(`uarm_${sd}`, sh, el, s.armR * 1.15, s.armR, 'sleeve', armC); lim(`farm_${sd}`, el, wr, s.armR, s.armR * 0.82, 'sleeve', armC);
    o.push(`hand_${sd} = sphere(${f(s.handR)}, segs=16) | scale(0.9, 0.8, 1.15) | move(${f(wr[0])}, ${f(wr[1] + 0.012 * y)}, ${f(wr[2] - s.handR * 0.7)})${M('skin', s.skin, 0.65)}`); }
  // neck + head (egg: wider than tall at the cheeks, slightly taller)
  const hz = 1.48 * k + s.headR * s.headTall * 0.92;
  o.push(`neck = cyl(${f(s.neck)}, ${f(0.1 * k)}, z0=${f(1.44 * k)})${M('skin', s.skin, 0.65)}`);
  o.push(`head = sphere(1.0, segs=28) | scale(${f(s.headR)}, ${f(s.headR * s.headSq)}, ${f(s.headR * s.headTall)}) | move(0, 0, ${f(hz)})${M('skin', s.skin, 0.6)}`);
  // hair / hat (rigid on the head bone)
  const hr = s.headR, hzT = hz; const hc = s.hair.color;
  if (s.hair.style === 'short') o.push(`hair = sphere(1.0, segs=24) | scale(${f(hr * 1.06)}, ${f(hr * s.headSq * 1.06)}, ${f(hr * s.headTall * 1.0)}) | move(${f(-hr * 0.1)}, 0, ${f(hzT + hr * 0.14)})${M('hair', hc, 0.85)}`);
  if (s.hair.style === 'bun') { o.push(`hair = sphere(1.0, segs=24) | scale(${f(hr * 1.06)}, ${f(hr * s.headSq * 1.06)}, ${f(hr * s.headTall * 0.98)}) | move(${f(-hr * 0.14)}, 0, ${f(hzT + hr * 0.14)})${M('hair', hc, 0.85)}`); o.push(`bun = sphere(${f(hr * 0.42)}, segs=16) | move(${f(-hr * 0.55)}, 0, ${f(hzT + hr * 1.0)})${M('hair', hc, 0.85)}`); }
  if (s.hat && s.hat.style === 'beanie') { o.push(`hat = sphere(1.0, segs=24) | scale(${f(hr * 1.12)}, ${f(hr * s.headSq * 1.12)}, ${f(hr * s.headTall * 0.8)}) | move(${f(-hr * 0.1)}, 0, ${f(hzT + hr * 0.55)})${M('hat', s.hat.color, 0.9)}`); o.push(`hat_pom = sphere(${f(hr * 0.22)}, segs=12) | move(${f(-hr * 0.06)}, 0, ${f(hzT + hr * s.headTall * 1.22)})${M('hat2', s.hat.color2 || '#f0e0b0', 0.9)}`); }
  if (s.hat && s.hat.style === 'chef') { o.push(`hat = cyl(${f(hr * 0.95)}, ${f(hr * 0.5)}, z0=${f(hzT + hr * s.headTall * 0.55)})${M('hat', '#f8f6f0', 0.9)}`); o.push(`hat_top = sphere(${f(hr * 1.05)}, segs=20) | scale(1, 1, 0.8) | move(0, 0, ${f(hzT + hr * s.headTall * 0.55 + hr * 0.62)})${M('hat', '#f8f6f0', 0.9)}`); }
  return o.join('\n') + '\n'; }
// bone table in the glb's Y-up frame (x fwd, y up, z right): Forma/BoneDry Z-up (x,y,z) -> (x,z,-y)
export const bonesYUp = (s) => boneTable({ ...DEFAULT, ...s }).map(b => ({ n: b.n, p: b.p, h: [b.h[0], b.h[2], -b.h[1]], t: [b.t[0], b.t[2], -b.t[1]] }));
export const GAITS = { walk: 'speed=1.3, stride=0.7, step_height=0.1, lean=0.06, bounce=0.03', run: 'speed=3.4, stride=1.5, step_height=0.22, lean=0.2, bounce=0.07' };
export function boneScript(s, gait = 'walk') { s = { ...DEFAULT, ...s }; const B = boneTable(s); const bones = B.map(b => `${b.p ? '' : ''}bone("${b.n}", ${b.p ? `parent="${b.p}", ` : ''}head=${v3(b.h)}, tail=${v3(b.t)}, tag="${b.tag}")`).join(' | ');
  return `asm = load("-")\nrig = skeleton(name="${s.name}") | ${bones} | bind_skin(mesh="asm", res=40, stiffness=0.5, mode="cor")\nclip = rig | animate(name="${gait}", duration=1.0, fps=30, loop=true) | walk_cycle(${GAITS[gait]}) | lint(foot_slide=true, skin_collapse=true, loop_closure=true)\nexport(rig, clip, out=["OUT.glb","OUT.png"])\n`; }
export const BONEDRY = () => process.env.BONEDRY_BIN || '/home/user/wrong-nebula/bonedry/target/release/bonedry';
// spec -> { glb, ms:{forma,bonedry}, cached }
function runGait(s, tmp, glb) { const g = glb.replace('.glb', '_run.glb'); spawnSync(BONEDRY(), ['eval', '--in', tmp, '-e', boneScript(s, 'run').replaceAll('OUT.glb', g).replaceAll('OUT.png', g.replace('.glb', '.png'))], { encoding: 'utf8', maxBuffer: 1 << 26 }); }
export function buildCharacter(spec, { force = false } = {}) { const s = { ...DEFAULT, ...spec, hair: { ...DEFAULT.hair, ...(spec.hair || {}) } }; fs.mkdirSync(OUT, { recursive: true });
  const key = crypto.createHash('sha1').update(JSON.stringify(s) + GEN_VERSION).digest('hex').slice(0, 10), glb = path.join(OUT, `${s.name}_${key}.glb`); if (!force && fs.existsSync(glb)) { if (!fs.existsSync(glb.replace('.glb', '_run.glb'))) runGait(s, glb.replace('.glb', '.parts.glb'), glb); fs.writeFileSync(glb.replace('.glb', '.json'), JSON.stringify({ spec: s, bones: bonesYUp(s) })); return { glb, key, spec: s, cached: true }; }
  const F = findForma(); if (!F) throw new Error('Forma not installed'); const tmp = path.join(OUT, `${s.name}_${key}.parts.glb`); let t = Date.now();
  const r = spawnSync(F.bin, ['eval', '--strict', '--scene', '--out', tmp], { input: formaScript(s), encoding: 'utf8', maxBuffer: 1 << 26 }); if (r.status !== 0) throw new Error('forma: ' + (r.stdout + r.stderr).slice(0, 1500)); const tf = Date.now() - t; t = Date.now();
  const b = spawnSync(BONEDRY(), ['eval', '--in', tmp, '-e', boneScript(s).replaceAll("OUT.glb", glb).replaceAll("OUT.png", glb.replace(".glb", "_walk.png"))], { encoding: 'utf8', maxBuffer: 1 << 26 }); if (!fs.existsSync(glb)) throw new Error('bonedry: ' + (b.stdout + b.stderr).slice(0, 2000));
  runGait(s, tmp, glb);
  fs.writeFileSync(glb.replace('.glb', '.json'), JSON.stringify({ spec: s, bones: bonesYUp(s) }));
  return { glb, key, spec: s, cached: false, ms: { forma: tf, bonedry: Date.now() - t }, lint: (b.stdout + b.stderr).match(/"code": "(\w+)"/g) || [] }; }
if (process.argv[1] === fileURLToPath(import.meta.url)) { const r = buildCharacter(JSON.parse(process.argv[2] || '{}'), { force: true }); console.log(JSON.stringify(r)); }
