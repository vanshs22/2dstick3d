#!/usr/bin/env node
// Kit scaffold: script + words + BEAT SHEET -> the five files of an animated-shorts-kit video (timeline.ts, stage.ts, takes.ts, solids.ts, look.ts, set.tsx), then the checks.
//   node tools/kit_scaffold.mjs <kitDir> <beats.json> --script script.txt --words words.json --voice voice.wav [--no-check]
// beats.json: { id, tod: 'day'|'golden', beats: { <name>: { cars?, meters?, cast: [{ who, at:[x,z] | route:[[x,z],..], pace?, start?, after?:[act,expr], acts?: [[frame|"word", act, expr]], expr?, gaze?:[x,y,z]|"cam" }], camera: [{ at: "start"|"word", sub, size, az?, el?, fov?, opts? }] } }, kicks?: [{ beat, word, a, z }] }
// Defaults that encode the skill (docs/styles/kit/KIT-ENGINE.md): constant-speed routes (0.62 m/s x pace), walkers filmed from the side (az 12-25 for travel along x), el 6, fov 40, every key pushes 1.05, DOF comes from the engine size table.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const a = process.argv.slice(2), TK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), opt = (k, d) => (a.includes('--' + k) ? a[a.indexOf('--' + k) + 1] : d);
const kit = path.resolve(a[0] || ''), sheet = a[1] && fs.existsSync(a[1]) ? JSON.parse(fs.readFileSync(a[1], 'utf8')) : null;
if (!sheet || !fs.existsSync(path.join(kit, 'src/engine'))) { console.error('usage: kit_scaffold.mjs <kitDir> <beats.json> --script s.txt --words w.json --voice v.wav'); process.exit(2); }
const id = sheet.id, V = path.join(kit, 'src/videos', id), names = Object.keys(sheet.beats);
const BEATSECS = (() => { const sc = fs.existsSync(opt('script', '')) ? fs.readFileSync(opt('script', ''), 'utf8') : '', per = {}; for (const m of sc.matchAll(/\[(\w+)\]([^\[]*)/g)) per[m[1]] = m[2].trim().split(/\s+/).length / 2.7; return per; })();   // about 2.7 words per second
// 0. BEAT-SHEET LINT (cinematography rules from the references; fail = fix the sheet before anything is generated)
{ const bad = [], warn = [], keys = names.flatMap((n) => (sheet.beats[n].camera || []).map((c) => ({ n, ...c }))), sizes = keys.map((k) => k.size), rank = { ECU: 0, CU: 1, MCU: 2, MS: 3, FS: 4, WS: 5, EWS: 6 };
  for (const n of names) if (!(sheet.beats[n].camera || []).length) bad.push(`beat ${n}: no camera key`);
  for (let i = 2; i < sizes.length; i++) if (sizes[i] === sizes[i - 1] && sizes[i] === sizes[i - 2]) bad.push(`three ${sizes[i]} keys in a row (${keys[i].n}): vary the shot size`);
  if (!sizes.some((z) => rank[z] <= 1)) warn.push('no close-up (CU/ECU): the emotional beat needs one');
  if (!sizes.some((z) => rank[z] >= 4)) warn.push('no wide (FS/WS): open the film with an establishing shot if the set allows (street cars force MS from the shop side)');
  if (new Set(keys.map((k) => Math.round((k.az ?? 15) / 45))).size < 3) warn.push('fewer than 3 distinct camera azimuth sectors: add angle variety');
  if (!keys.some((k) => (k.el ?? 6) <= 0 || (k.el ?? 6) >= 14)) warn.push('no low (el<=0) or high (el>=14) angle in the film');
  for (const n of names) { const b = sheet.beats[n]; if ((b.cars || []).some((c) => !c.drive) && (b.camera || []).every((k) => Math.abs(k.az ?? 15) < 120 && (k.el ?? 6) < 14 && !String(k.sub).startsWith('prop:') === false ? false : Math.abs(k.az ?? 15) < 120 && (k.el ?? 6) < 14)) warn.push(`beat ${n}: parked cars sit behind the street-side lens; use az 150-180 (turn-around) so the car shows, or el >= 14`); }
  { const sc = fs.existsSync(opt('script', '')) ? fs.readFileSync(opt('script', ''), 'utf8') : '', per = {}; for (const m of sc.matchAll(/\[(\w+)\]([^\[]*)/g)) per[m[1]] = m[2].trim().split(/\s+/).length;   // words per beat (about 2.7 words/s)
    for (const n of names) { const secs = (per[n] || 0) / 2.7, b = sheet.beats[n], acts = (b.cast || []).reduce((a, c) => a + (c.acts ? c.acts.length : c.route ? 2 : 1), 0), ks = (b.camera || []).length;
      if (secs > 3.4 && ks < Math.ceil(secs / 3.4)) bad.push(`beat ${n} (~${secs.toFixed(1)} s) has ${ks} camera key: add a push or an angle change every 3 s`);
      if (secs > 2.5 && (b.cast || []).filter((c) => !c.route).length && acts < Math.ceil(secs / 1.6)) warn.push(`beat ${n} (~${secs.toFixed(1)} s): only ${acts} acts for standing cast; the references change pose/expression every 0.5-1.5 s`); } }
  if (!keys.some((k) => String(k.sub).startsWith('prop:'))) warn.push('no macro on the story object (prop: key): the references cut to the key noun (bell, sign, drawing) in a close-up');
  for (const n of names) { const ks = sheet.beats[n].camera || []; for (let i = 1; i < ks.length; i++) if (ks[i].size === ks[i - 1].size && Math.abs((ks[i].az ?? 15) - (ks[i - 1].az ?? 15)) < 25) warn.push(`beat ${n}: keys ${i} and ${i + 1} share size and angle: climb the scale ladder (WS>MS>CU>macro) or change the angle`); }
  { const ser = (a) => JSON.stringify((a || []).filter((q) => !q.drive && !q.dyn)); const ref = ser(sheet.beats[names[0]].cars), serm = (a) => JSON.stringify((a || []).map((q) => q.p)), refm = serm(sheet.beats[names[0]].meters);
    for (const n of names) { if (ser(sheet.beats[n].cars) !== ref) bad.push(`beat ${n}: parked cars differ from beat ${names[0]} (colour/position/shape must be identical in every shot: continuity)`); if (serm(sheet.beats[n].meters) !== refm) bad.push(`beat ${n}: meters differ from beat ${names[0]}`); } }
  { const lex = sheet.nouns || {}, sc = fs.existsSync(opt('script', '')) ? fs.readFileSync(opt('script', ''), 'utf8') : '';   // every named object must get a camera key on it in its beat (the camera lands on the noun)
    for (const m of sc.matchAll(/\[(\w+)\]([^\[]*)/g)) for (const [w, sub] of Object.entries(lex)) if (new RegExp('\\b' + w + 's?\\b', 'i').test(m[2]) && sheet.beats[m[1]] && !(sheet.beats[m[1]].camera || []).some((k) => String(k.sub) === sub || (Array.isArray(k.sub) && k.sub.includes(sub)))) bad.push(`beat ${m[1]}: the line says "${w}" but no camera key frames ${sub}`); }
  { const SC = JSON.parse(fs.readFileSync(path.join(TK, 'tools/lib/world_scale.json'), 'utf8')), inb = (z, bands) => bands.some(([a, b]) => z >= a && z <= b);   // real-world scale + placement
    for (const o of sheet.scenery || []) { const R = SC[o.kind]; if (!R) { bad.push(`scenery kind ${o.kind} is not in world_scale.json`); continue; }
      if (R.height && o.h != null && (o.h < R.height[0] || o.h > R.height[1])) bad.push(`scenery ${o.kind} at ${o.p}: height ${o.h} m outside ${R.height} (real-world scale)`);
      if (R.z && !inb(o.p[1], R.z)) bad.push(`scenery ${o.kind} at z ${o.p[1]}: allowed bands ${JSON.stringify(R.z)} (not in the road, not inside a shop)`); }
    for (const row of [(o) => o.p[1] < 14, (o) => o.p[1] >= 14]) { const tr = (sheet.scenery || []).filter((o) => o.kind === 'tree' && row(o)).map((o) => o.p[0]).sort((a, b) => a - b); for (let i = 1; i < tr.length; i++) if (tr[i] - tr[i - 1] < SC.tree.spacing[0]) bad.push(`trees ${tr[i - 1]} and ${tr[i]} closer than ${SC.tree.spacing[0]} m on one sidewalk`); }
    if (!(sheet.scenery || []).some((o) => o.kind === 'tree')) warn.push('no trees in the scenery: real streets have them (sidewalk pits every 8-12 m)');
    if (!(sheet.extras || []).length) warn.push('no background people: a real street is never empty'); }
  { const VB = JSON.parse(fs.readFileSync(path.join(TK, 'tools/lib/kit_verbs.json'), 'utf8')), sc2 = fs.existsSync(opt('script', '')) ? fs.readFileSync(opt('script', ''), 'utf8') : '';   // verb grammar: the line says it, the cast must DO it
    for (const m of sc2.matchAll(/\[(\w+)\]([^\[]*)/g)) { const b = sheet.beats[m[1]]; if (!b) continue; const acts = new Set((b.cast || []).flatMap((c) => (c.acts || []).map((a) => 'act:' + a[1]))), holds = new Set([...(b.holds || []).map((h) => 'hold:' + h.prop), ...(b.motions || []).flatMap((q) => ({ coinInsert: ['hold:coins'], writeTicket: ['hold:pen', 'hold:pad'], tearPlace: ['hold:ticket'], crank: ['hold:wrench'] }[q.name] || []))]);
      for (const [k, v] of Object.entries(VB)) { if (k.startsWith('_')) continue; if (!/\?/.test(m[2]) && !(sheet.verbWaivers || []).some((w) => w.beat === m[1] && k.split('|').includes(w.verb)) && new RegExp('\\b(' + k + ')\\b', 'i').test(m[2].replace(/"[^"]*"/g, '')) && !v.need.some((q) => acts.has(q) || holds.has(q))) bad.push(`beat ${m[1]}: the line says "${k.split('|')[0]}" but the cast has none of ${v.need.join(' / ')} (show: ${v.show})`); } } }
  { const WHY = ['hook', 'establish', 'reveal', 'emphasis', 'reaction', 'follow', 'pov', 'transition', 'geography', 'macro', 'crosssection'], ks = names.flatMap((n) => (sheet.beats[n].camera || []).map((c, i) => ({ n, i, ...c })));   // cinematic motive per key
    for (const k of ks) { if (!k.why) { bad.push(`beat ${k.n} key ${k.i + 1} (${k.sub}): no "why" (motive: ${WHY.join('|')})`); continue; } if (!WHY.includes(k.why)) bad.push(`beat ${k.n} key ${k.i + 1}: why "${k.why}" is not in ${WHY.join('|')}`);
      if ((k.el ?? 6) >= 14 && !['establish', 'geography', 'follow', 'reveal'].includes(k.why)) bad.push(`beat ${k.n} key ${k.i + 1}: a high angle (el ${k.el}) needs motive establish/geography/follow/reveal, not ${k.why}`);
      if ((k.el ?? 6) <= 1 && !['reveal', 'emphasis', 'hook', 'reaction', 'pov', 'macro'].includes(k.why)) bad.push(`beat ${k.n} key ${k.i + 1}: a low angle (el ${k.el}) means power/threat: motive reveal/emphasis/hook/reaction, not ${k.why}`);
      if (k.why === 'reveal' && !/^(prop:|car:|meter:)/.test(String(k.sub))) bad.push(`beat ${k.n} key ${k.i + 1}: a reveal frames an object (prop:/car:), not ${k.sub}`);
      if (k.why === 'reaction' && !['MCU', 'CU', 'ECU', 'MS'].includes(k.size)) bad.push(`beat ${k.n} key ${k.i + 1}: a reaction is MS or closer`); }
    for (const k of ks) { const pu = k.opts?.push ?? 1, ar = k.opts?.arc ?? 0; if (pu > 1.04 && !['emphasis', 'reveal', 'hook', 'tension'].includes(k.why)) bad.push(`beat ${k.n} key ${k.i + 1}: push ${pu} without a push motive (${k.why}): pushes are for emphasis/reveal/hook`); if (ar && !['follow', 'reveal', 'establish'].includes(k.why)) bad.push(`beat ${k.n} key ${k.i + 1}: orbit ${ar} without a reason (${k.why}): an orbit is for follow/reveal/establish`); }
    for (const n of names) { const b = sheet.beats[n], moved = new Set((b.motions || []).length ? ['pad', 'ticket', 'pen', 'coin', 'wrench'] : []); for (const k of (b.camera || [])) { const m = /^prop:(\w+)/.exec(String(k.sub)); if (m && moved.has(m[1])) bad.push(`beat ${n}: camera key targets prop:${m[1]} but a motion moves it (the key looks at the old spot, e.g. a car fender): frame the owner (MCU/CU) instead`); }
      if ((b.cast || []).some((c) => (c.acts || []).some((a) => a[1] === 'kick')) && !(b.camera || []).some((k) => ['MS', 'FS', 'WS'].includes(k.size))) bad.push(`beat ${n}: a kick needs a key at size MS or wider so the leg and the target are both in frame (an MCU/CU never shows the foot)`); }
    { const w = (k) => (BEATSECS[k.n] || 3) / Math.max(1, (sheet.beats[k.n].camera || []).length), tot = ks.reduce((a, k) => a + w(k), 0) || 1, chr = (k) => !/^(prop|car):/.test(String(k.sub)), close = ks.filter((k) => chr(k) && ['MCU', 'CU', 'ECU'].includes(k.size)).reduce((a, k) => a + w(k), 0) / tot, env = ks.filter((k) => !chr(k) || ['WS', 'EWS', 'FS'].includes(k.size)).reduce((a, k) => a + w(k), 0) / tot;
      const BUD = { 'stickman-world-story': [0.12, 0.4], 'world-story-3d': [0.6, 0.1], 'realistic-3d-story': [1, 0] }[sheet.meta?.style || 'stickman-world-story'] || [0.12, 0.4];   // per-style budgets: [max share of character close-ups, min share of place/prop/wide]
      if (close > BUD[0]) bad.push(`shot-size budget: character close-ups (MCU/CU/ECU on a person) take ${(close * 100).toFixed(0)} % of the film, max ${(BUD[0] * 100).toFixed(0)} % for this style (references: a head wider than 30 % of the frame is on screen only 2-4 % of the time; the camera lives in wide and medium shots, props and places)`);
      if (env < BUD[1]) bad.push(`shot-size budget: only ${(env * 100).toFixed(0)} % of the film is place/prop/car or wide (WS/FS), min ${(BUD[1] * 100).toFixed(0)} % for this style (references show no character head in about half of the frames)`); }
    if (!ks.some((k) => k.why === 'establish')) warn.push('no establishing key: the viewer never sees where we are'); if (!ks.some((k) => k.why === 'reveal')) warn.push('no reveal key (object close-up)');
    for (let i = 1; i < ks.length; i++) if (ks[i].n === ks[i - 1].n && ks[i].why === ks[i - 1].why && ks[i].sub === ks[i - 1].sub) warn.push(`beat ${ks[i].n}: two ${ks[i].why} keys on ${ks[i].sub} in a row: say something new or drop one`);
    // axis (180 degree) rule: dialogue beats keep the lens on one side of the action line
    for (const n of names) { const b = sheet.beats[n], two = (b.cast || []).filter((c) => !c.route).length >= 2, ss = (b.camera || []).filter((k) => !String(k.sub).startsWith('prop:') && !String(k.sub).startsWith('car:')).map((k) => Math.sign(Math.sin(((k.az ?? 15) - 180) * Math.PI / 180) || 1)); if (two && new Set(ss).size > 1) warn.push(`beat ${n}: camera crosses the action axis (az sides ${[...new Set(ss)]}): keep one side in a two-person beat unless a motive says otherwise`); } }
  if (!sheet.atmos) warn.push('no atmos (dust/light shafts): references carry depth cues in every shot');
  if (!sheet.kicks || !sheet.kicks.length) warn.push('no camera kick on an impact word');
  for (const w of warn) console.log('LINT warn', w); if (bad.length) { for (const w of bad) console.log('LINT FAIL', w); process.exit(1); } }
fs.rmSync(V, { recursive: true, force: true }); fs.cpSync(path.join(kit, 'src/videos/01_example'), V, { recursive: true });
fs.copyFileSync(path.join(TK, 'tools/lib/motions.ts'), path.join(V, 'motions.ts'));   // our motion library (min-jerk hand motions, object states)
// 1. timeline from the real voice (the kit's own tool)
fs.mkdirSync(path.join(kit, 'public', id), { recursive: true }); fs.copyFileSync(path.resolve(opt('voice', '')), path.join(kit, 'public', id, 'voice.wav'));
const tl = spawnSync('python3', [path.join(kit, 'src/engine/tools/timeline.py'), path.resolve(opt('script', '')), path.resolve(opt('words', '')), path.join(kit, 'public', id, 'voice.wav'), path.join(V, 'timeline.ts')], { encoding: 'utf8' }); if (tl.status) { console.error(tl.stderr); process.exit(1); }
const when = (beat, x) => (typeof x === 'number' ? String(x) : `W('${beat}', '${x}')`);   // frame number or a word of the beat
const num = (v) => (typeof v === 'number' ? +v.toFixed(3) : v);
// 2. stage.ts
let sw = '';
for (const n of names) {
  const b = sheet.beats[n]; sw += `    case '${n}': {\n`;
  for (const c of b.cast || []) {
    const id2 = c.who, pace = c.pace ?? 1.4, exprMove = c.exprMove ?? 'worried', after = c.after ?? ['idle', c.expr ?? 'neutral'];
    const gaze = c.gaze === 'cam' ? `'cam'` : c.gaze ? JSON.stringify(c.gaze) : 'undefined';
    const cy = c.carry?.coins ? (pv) => `T.coins = [{p: [${pv}[0] + ${c.carry.coins[0]}, ${c.carry.coins[1]}, ${pv}[2] + ${c.carry.coins[2]}], n: 5, t: lf / 30}]; ` : () => '';   // carried prop follows its owner every frame
    if (c.route) {
      sw += `      { const r = route(${JSON.stringify(c.route)}, ${pace}, lf, ${c.start ?? 0}); ${cy('r.p')}P.push({...(${c.bg ? '{bg: true}' : '{}'}), who: '${id2}', p: r.p, act: r.moving ? 'walk' : '${after[0]}', pace: ${pace}, expr: r.moving ? '${exprMove}' : '${after[1]}', gaze: ${gaze}}); }\n`;
    } else {
      const acts = (c.acts || [[0, 'idle', c.expr ?? 'neutral']]).map(([t, ac, ex]) => `[${when(n, t)}, '${ac}', '${ex}']`).join(', ');
      sw += `      ${cy(`[${c.at[0]}, 0, ${c.at[1]}]`)}P.push({who: '${id2}', p: [${c.at[0]}, 0, ${c.at[1]}], ...seq(lf, [${acts}]), gaze: ${gaze}});\n`;
    }
  }
  for (const k of b.cars || []) sw += k.drive?.path ? `      { const q = pathAt(${JSON.stringify(k.drive.path)}, Math.max(0, Math.min(1, (s.t - ${k.drive.t0 ?? 0}) / ${(k.drive.t1 ?? 1) - (k.drive.t0 ?? 0)}))); K.push({p: [q[0], 0, q[1]], ry: ${k.ry ?? 0}, col: '${k.col ?? '#a8443a'}'}); }\n` : k.drive ? `      K.push({p: [${k.drive.from[0]} + (${k.drive.to[0]} - ${k.drive.from[0]}) * Math.max(0, Math.min(1, (s.t - ${k.drive.t0 ?? 0}) / ${(k.drive.t1 ?? 1) - (k.drive.t0 ?? 0)})), 0, ${k.drive.from[1]}], ry: ${k.ry ?? 0}, col: '${k.col ?? '#a8443a'}'});\n` : `      K.push(${JSON.stringify(k)});\n`;   // drive: a car crossing the street in the background (parallax)
  for (const m of b.meters || []) { const { coinCycle, ...mm } = m; sw += coinCycle ? `      Mt.push({...${JSON.stringify(mm)}, coin: (lf / 30 * ${coinCycle}) % 1});\n` : `      Mt.push(${JSON.stringify(mm)});\n`; }   // coinCycle: a coin drops into the slot every 1/coinCycle seconds
  if (b.things) sw += `      Object.assign(T, ${JSON.stringify(b.things)});\n`;
  for (const h of b.holds || []) {   // HOLDS: a hand reaches a world target next to its owner; the prop is drawn at the same point (set.tsx), so it is in the fingers by construction
    const side = h.side ?? (h.at[0] <= 0 ? 'R' : 'L'), t0 = h.t0 ?? 0, t1 = h.t1 ?? 1, ramp = h.ramp ?? 0.05, wob = h.wander ? `+ Math.sin(lf * 0.55) * ${h.wander} , Math.cos(lf * 0.43) * ${h.wander * 0.6}` : '';
    sw += `      { const o: any = P.find((q) => q.who === '${h.who}'); if (o && s.t >= ${t0} && s.t <= ${t1}) { const kk = Math.max(0, Math.min(1, (s.t - ${t0}) / ${ramp}, (${t1} - s.t) / ${ramp})), w: V3 = [o.p[0] + ${h.at[0]}${h.wander ? ` + Math.sin(lf * 0.55) * ${h.wander}` : ''}, o.p[1] + ${h.at[1]}${h.wander ? ` + Math.cos(lf * 0.43) * ${h.wander * 0.6}` : ''}, o.p[2] + ${h.at[2]}]; o.hands = {...(o.hands || {}), ${side}: w, k: kk, pose: '${h.pose ?? 'fist'}'}; (T as any).holds = [...((T as any).holds || []), {prop: '${h.prop}', who: '${h.who}', side: '${side}', p: w, t: lf / 30}]; } }\n`;
  }
  for (const m of b.motions || []) {   // MOTIONS: a named human motion (tools/lib/motions.ts) from t0 for dur seconds, in the beat's local time
    const dur = m.dur ?? 2, par = JSON.stringify(m.params || {}), fn = m.name;
    sw += `      { const o: any = P.find((q) => q.who === '${m.who}'); const tt = lf / 30 - ${m.t0 ?? 0}; if (o && tt >= 0 && tt <= ${dur}) applyOut(o, (MO as any).${fn}(tt, o.p, {...${par}, dur: ${dur}${m.carryEnd !== undefined ? '' : ''}}), MO.envelope(tt, ${dur}), T, Mt, ${m.meter ?? -1}); }\n`;
  }
  sw += `      break; }\n`;
}
const stage = `// GENERATED by tools/kit_scaffold.mjs from beats.json (${id}). Edit the beat sheet, not this file.
import {TOTAL, shotAt, W, type V3} from '../../engine/core/clock';
import {autoGaze} from '../../engine/core/staging';
import {PersonP, seq} from '../../engine/chars/rig';
import * as MO from './motions';
import type {CarP, MeterP, Things} from '../../engine/kits/downtown/street';
import type {CartP} from '../../engine/kits/grocery/store';
export {TOTAL, shotAt};
export type Stage = {people: PersonP[]; carts: CartP[]; extra: string[]; cars: CarP[]; meters: MeterP[]; things: Things; clock: number; nStoryCars: number};
// constant-speed routes: a walker covers 0.62 x pace metres per second (leg swing 0.44 rad on 0.36 m legs), so the feet never slide
const STEP = 0.62;
type Pt = [number, number];
function route(pts: Pt[], pace: number, lf: number, start = 0): {p: V3; moving: boolean} {
  if (lf <= start) return {p: [pts[0][0], 0, pts[0][1]], moving: false};
  let d = Math.max(0, lf - start) / 30 * STEP * pace;
  for (let i = 1; i < pts.length; i++) { const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); if (d <= L) { const u = d / L; return {p: [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, 0, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u], moving: true}; } d -= L; }
  const e = pts[pts.length - 1]; return {p: [e[0], 0, e[1]], moving: false};
}
const EXTRAS: any[] = ${JSON.stringify(sheet.extras || [])}, SH0 = 0;   // background people walk the far/near sidewalks on global frames\n/** merge one motion's output into the frame: hand IK targets (eased in/out), prop transforms, meter parameters */
function applyOut(o: any, r: MO.Out, k: number, T: any, Mt: any[], mi: number) {
  if (r.hand) { o.hands = {...(o.hands || {}), ...(r.hand.L ? {L: r.hand.L} : {}), ...(r.hand.R ? {R: r.hand.R} : {}), k, pose: r.hand.pose || 'fist'}; }
  if (r.props) T.holds = [...(T.holds || []), ...r.props];
  if (mi >= 0 && Mt[mi]) { if (r.meterCoin !== undefined) Mt[mi].coin = r.meterCoin; if (r.meterRise !== undefined) Mt[mi].rise = r.meterRise; }
  if (r.look && !o.gaze) o.gaze = r.look;
}
function pathAt(pts: Pt[], u: number): Pt {   // a car follows a polyline at constant speed (pull out of a lane, glide along it, pull into a space)
  const L = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1])), tot = L.reduce((a, b) => a + b, 0); let d = u * tot;
  for (let i = 0; i < L.length; i++) { if (d <= L[i] || i === L.length - 1) { const k = L[i] ? Math.min(1, d / L[i]) : 1; return [pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]; } d -= L[i]; }
  return pts[pts.length - 1];
}
export function stage(f: number): Stage {
  const s = shotAt(f), lf = s.lf, P: PersonP[] = [], K: CarP[] = [], Mt: MeterP[] = [], T: Things = {};
  switch (s.name) {
${sw}  }
  for (const e of EXTRAS) { const r = e.route ? route(e.route, e.pace ?? 1.2, f - SH0, 0) : null; P.push({who: e.who, p: r ? r.p : [e.at[0], 0, e.at[1]], act: r && r.moving ? 'walk' : 'idle', pace: e.pace ?? 1.2, expr: 'neutral', bg: true} as any); }\n  autoGaze(P, Mt);
  return {people: P, carts: [], extra: [], cars: K, meters: Mt, things: T, clock: ${Array.isArray(sheet.clock) ? `${sheet.clock[0]} + (${sheet.clock[1]} - ${sheet.clock[0]}) * f / TOTAL` : sheet.clock ?? 5.8}, nStoryCars: K.length};
}
`;
fs.writeFileSync(path.join(V, 'stage.ts'), stage);
// 1b. KEY DURATIONS from the real word times: a move needs time to arrive and hold (a 0.8 s key never settled: the sign CU was a blur of the car next to it)
{ const t = fs.readFileSync(path.join(V, 'timeline.ts'), 'utf8'), WORDS = JSON.parse(t.match(/export const WORDS: [^=]*= (\[.*\]);/)[1]), SR = JSON.parse(t.match(/export const SHOT_REAL: [^=]*= (\{.*\});/)[1]), nm = (x) => x.toLowerCase().replace(/[^a-z0-9']/g, ''), order = Object.keys(SR), end = (n) => { const i = order.indexOf(n); return i + 1 < order.length ? SR[order[i + 1]] : WORDS[WORDS.length - 1][2]; }, short = [];
  for (const n of names) { const ks = sheet.beats[n].camera || [], ts = ks.map((c) => { if (c.at === 'start' || c.at == null) return SR[n]; const w = WORDS.find((q) => q[1] >= SR[n] - 0.01 && nm(q[0]) === nm(c.at)); return w ? w[1] : null; });
    ts.forEach((a, i) => { const b = i + 1 < ts.length ? ts[i + 1] : end(n); if (a != null && b != null && b - a < 1.0) short.push(`beat ${n} key ${i + 1} (${ks[i].sub}) holds ${(b - a).toFixed(2)} s < 1.0 s: move the key earlier, drop it, or merge`); }); }
  for (const m of short) console.log('LINT FAIL', m); if (short.length) process.exit(1); }
// 3. takes.ts
let tk = '';
for (const n of names) {
  const b = sheet.beats[n], keys = (b.camera || []).map((c, i) => {
    const sub = Array.isArray(c.sub) ? (c.sub.length === 1 ? `'${c.sub[0]}'` : JSON.stringify(c.sub)) : `'${c.sub}'`, at = c.at === 'start' || c.at == null ? `R.${n}` : `T('${n}', '${c.at}')`;
    const kd = Math.max(1.2, (BEATSECS[n] || 3) / Math.max(1, (b.camera || []).length)), PUSHY = ['emphasis', 'reveal', 'hook', 'tension'].includes(c.why), auto = PUSHY ? +Math.min(1.35, 1 + 0.08 * kd).toFixed(3) : 1.02;   // pushes only on emphasis/reveal/hook (the references push on the named object); every other hold only breathes (1.02 over the key is invisible)
    const o = { ...(c.opts || {}) }; o.push = Math.max(o.push ?? 0, auto);   // no automatic orbit: an arc exists only when the sheet asks for it and says why
    const cutKey = o.cut; delete o.cut; const same = i > 0 && JSON.stringify(c.sub) === JSON.stringify(b.camera[i - 1].sub);   // a new subject is a CUT on the word (a dolly drifts past scenery); the same subject glides
    if (i && !o.move && !cutKey && same) { o.move = 'dolly'; o.dur = o.dur ?? 0.8; o.lead = o.lead ?? 0.3; }
    return `    K(${at}, ${sub}, '${c.size}', ${c.az ?? 15}, ${c.el ?? 6}, ${c.fov ?? 40}, ${JSON.stringify(o).replace(/"([a-z0-9]+)":/gi, '$1:').replace(/"/g, "'")})`;
  });
  const grp = []; (b.camera || []).forEach((c, i) => { if (i === 0 || JSON.stringify(c.sub) !== JSON.stringify(b.camera[i - 1].sub) || Math.abs((c.az ?? 180) - (b.camera[i - 1].az ?? 180)) > 40 || c.cut) grp.push([]); grp[grp.length - 1].push(keys[i]); });   // a NEW SUBJECT, an az change over 40 degrees (a glide would swing through the character) or `cut:true` is a hard cut on its word (its own take); the same subject glides inside one take
  grp.forEach((g, gi) => { tk += `  {name: '${gi ? n + '_' + gi : n}', why: ${JSON.stringify(b.why || n)}, keys: [\n${g.join(',\n')}]},\n`; });
}
const props = Object.entries(sheet.props || {}).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(', ');
const kicks = (sheet.kicks || []).map((k) => `{t: T('${k.beat}', '${k.word}'), a: ${k.a ?? 1}, z: ${k.z ?? 0.03}}`).join(', ');
fs.writeFileSync(path.join(V, 'takes.ts'), `// GENERATED by tools/kit_scaffold.mjs (${id})
import {K, type Take, type Kick, type Whip, type Flash, type Props} from '../../engine/camera/takes_api';
import {T} from '../../engine/core/clock';
import {SHOT_REAL as R} from './timeline';
export const PROPS: Props = {${props}};
export const TAKES: Take[] = [
${tk}];
export const KICKS: Kick[] = [${kicks}];
export const WHIPS: Whip[] = [];
export const FLASHES: Flash[] = [];
`);
// 4. solids (street + the grocery set, so people and cameras cannot pass through the shop door leaves, counter, boards) and look
const gp = fs.readFileSync(path.join(TK, 'examples-kit/lastloaf/solids.ts'), 'utf8'); fs.writeFileSync(path.join(V, 'solids.ts'), gp.replace(/(export const GATE_WAIVERS[^=]*= \[)/, `$1\n${(sheet.waivers || []).map((w) => '  ' + JSON.stringify(w) + ',').join('\n')}`));   // waivers need a written reason (sheet.waivers: [{key, kind, why}])
const lkSR = JSON.parse(fs.readFileSync(path.join(V, 'timeline.ts'), 'utf8').match(/export const SHOT_REAL: [^=]*= (\{.*\});/)[1]);
const todList = [[0, sheet.tod || 'golden'], ...(sheet.todAt || []).map((x) => [Math.round(lkSR[x.beat] * 30), x.tod])];   // light per beat: todAt: [{beat, tod}] (day for the story, golden for the closing-time button)
const lk = fs.readFileSync(path.join(V, 'look.ts'), 'utf8').replace(/export const TOD: \[number, Tod\]\[\] = \[\[0, '[a-z]+'\]\];/, `export const TOD: [number, Tod][] = ${JSON.stringify(todList)};`); fs.writeFileSync(path.join(V, 'look.ts'), lk);
// 5. set.tsx: voice + cars + meters
let st = fs.readFileSync(path.join(V, 'set.tsx'), 'utf8').replace(/voice: null/, `voice: '${id}/voice.wav'`).replace("({d, f, st, tod}) =>", "({d, f, st, tod, cam}) =>").replace("import {Car} from '../../engine/kits/downtown/street';", "import {Car, ThingsView} from '../../engine/kits/downtown/street';");
if (!/Meter/.test(st)) st = st.replace("import {Car, ThingsView} from '../../engine/kits/downtown/street';", "import {Car, Meter, ThingsView} from '../../engine/kits/downtown/street';").replace('{st.cars.map((c, i) => <Car key={i} c={c} />)}', '{st.cars.map((c, i) => <Car key={i} c={c} />)}\n  {st.meters.map((m, i) => <Meter key={i} c={m} />)}\n  <ThingsView t={{...st.things, coins: undefined}} f={f} cam={cam} />');
// own 3D props: sheet.pad = [{beat, p, ry, s, from, to}] a sketch pad whose drawing is DRAWN by a moving pen (progress from..to over the beat); sheet.atmos = {dust, shafts} depth cues of the references (floating particles, light beams)
if ((sheet.pad || sheet.atmos) && !/PadProp|Atmos/.test(st)) {
  st = st.replace("import type {Stage} from './stage';", "import type {Stage} from './stage';\nimport {shotAt} from './stage';\nimport {oldF} from '../../engine/camera/camera';");
  st += `
const PADS: any[] = ${JSON.stringify(sheet.pad || [])};
import {padLines as MOLINES_FN} from './motions';
const MOLINES = MOLINES_FN(5);
const KIND = '${sheet.padKind || 'car'}', TITLE = ${JSON.stringify(sheet.padTitle || 'ROSA CAR')};
const STROKES: [number, number][][] = KIND === 'ticket' ? MOLINES.map((ln) => ln.map(([u, v]) => [u * 512, v * 640] as [number, number])) : (() => { const L = (a: [number, number], b: [number, number], n = 10) => Array.from({length: n + 1}, (_, i) => [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n] as [number, number]);
  const arc = (cx: number, cy: number, r: number, n = 18) => Array.from({length: n + 1}, (_, i) => [cx + Math.cos(i / n * 6.3) * r, cy + Math.sin(i / n * 6.3) * r] as [number, number]);
  return [[...L([60, 380], [60, 330]), ...L([60, 330], [150, 270]), ...L([150, 270], [300, 270]), ...L([300, 270], [395, 330]), ...L([395, 330], [455, 340]), ...L([455, 340], [455, 380]), ...L([455, 380], [60, 380], 20)], [...L([170, 280], [150, 330]), ...L([150, 330], [380, 330], 14), ...L([380, 330], [330, 282]), ...L([330, 282], [170, 280], 12)], arc(145, 388, 38), arc(145, 388, 12, 10), arc(385, 388, 38), arc(385, 388, 12, 10), ...[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => L([80 + i * 40, 470], [100 + i * 40, 500], 3))]; })();
const NSEG = STROKES.reduce((a, q) => a + q.length, 0);
const padCache = new Map<number, {tx: THREE.CanvasTexture; tip: [number, number]}>();
const padAt = (p01: number) => { const k = Math.round(Math.min(1, Math.max(0, p01)) * 24); const hit = padCache.get(k); if (hit) return hit;
  const c = document.createElement('canvas'); c.width = 512; c.height = 640; const g = c.getContext('2d')!;
  g.fillStyle = '#f4ecd6'; g.fillRect(0, 0, 512, 640); g.strokeStyle = '#241726'; g.lineWidth = 7; g.lineCap = 'round'; g.lineJoin = 'round';
  g.font = '900 34px Impact, sans-serif'; g.fillStyle = '#241726'; g.textAlign = 'center'; g.fillText(TITLE, 256, 90); g.fillRect(70, 105, 372, 5);
  let left = Math.round(NSEG * k / 24), tip: [number, number] = [60, 380];
  for (const q of STROKES) { if (left <= 0) break; const n = Math.min(left, q.length); g.beginPath(); g.moveTo(q[0][0], q[0][1]); for (let i = 1; i < n; i++) g.lineTo(q[i][0], q[i][1]); g.stroke(); tip = q[n - 1]; left -= n; }
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; const r = {tx, tip}; padCache.set(k, r); return r; };
export const PadProp: React.FC<{f: number; st: Stage}> = ({f, st}) => {   // every held / placed prop is drawn from the motion state at the exact world point the hand reaches
  const hl: any[] = (st.things as any).holds || []; if (!hl.length) return null;
  const sc = 0.7, W = 0.3 * sc, H = 0.375 * sc;
  return (<>{hl.map((h, i) => {
    if (h.prop === 'pad') { const {tx} = padAt(h.prog ?? 0); return <group key={i} position={h.p} rotation={[0, Math.PI, 0]}><mesh scale={[W, H, 1]}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={tx} side={THREE.DoubleSide} /></mesh></group>; }
    if (h.prop === 'ticket') { const {tx} = padAt(1); return <group key={i} position={h.p} rotation={[0, Math.PI, h.state === 'HELD' ? 0.08 : 0]}><mesh scale={[W, H, 1]}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={tx} side={THREE.DoubleSide} /></mesh></group>; }
    if (h.prop === 'pen') return <group key={i} position={h.p} rotation={[0, 0, h.rot ?? -0.75]}><mesh position={[0, 0.07, 0]}><cylinderGeometry args={[0.011, 0.011, 0.14, 10]} /><meshBasicMaterial color="#c23a2b" /></mesh><mesh position={[0, 0.005, 0]}><coneGeometry args={[0.011, 0.03, 10]} /><meshBasicMaterial color="#241726" /></mesh></group>;
    if (h.prop === 'coin') return <mesh key={i} position={h.p} rotation={[1.2, 0, 0.4]}><cylinderGeometry args={[0.045, 0.045, 0.012, 14]} /><meshToonMaterial color="#f2c23a" /></mesh>;
    if (h.prop === 'coins') return <group key={i}>{Array.from({length: 5}, (_, j) => <mesh key={j} position={[h.p[0] + (j % 3 - 1) * 0.06, h.p[1] + Math.floor(j / 3) * 0.04, h.p[2]]} rotation={[1.2, 0, j]}><cylinderGeometry args={[0.045, 0.045, 0.012, 14]} /><meshToonMaterial color="#f2c23a" /></mesh>)}</group>;
    if (h.prop === 'wrench') return <group key={i} position={h.p} rotation={[0, 0, h.rot ?? 0]}><mesh position={[-0.1, 0, 0]}><boxGeometry args={[0.24, 0.035, 0.02]} /><meshToonMaterial color="#8b9097" /></mesh><mesh position={[-0.23, 0, 0]}><torusGeometry args={[0.035, 0.014, 6, 10]} /><meshToonMaterial color="#8b9097" /></mesh></group>;
    return null; })}</>); };
export const CoinsProp: React.FC<{st: Stage}> = () => null;
const AT: any = ${JSON.stringify(sheet.atmos || null)};
const dustGeo = (() => { let g: THREE.BufferGeometry | null = null; return () => { if (g) return g; g = new THREE.BufferGeometry(); const n = 220, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const s = Math.sin(i * 12.9898) * 43758.5453; a[i * 3] = (s - Math.floor(s)) ; a[i * 3 + 1] = (Math.sin(i * 78.233) * 43758.5453) % 1; a[i * 3 + 2] = (Math.sin(i * 39.346) * 43758.5453) % 1; } g.setAttribute('position', new THREE.BufferAttribute(a, 3)); return g; }; })();
const shaftTex = (() => { let t: THREE.CanvasTexture | null = null; return () => { if (t) return t; const c = document.createElement('canvas'); c.width = 64; c.height = 256; const g = c.getContext('2d')!; const gr = g.createLinearGradient(0, 0, 64, 0); gr.addColorStop(0, 'rgba(255,235,190,0)'); gr.addColorStop(0.5, 'rgba(255,235,190,1)'); gr.addColorStop(1, 'rgba(255,235,190,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 256); const v = g.createLinearGradient(0, 0, 0, 256); v.addColorStop(0, 'rgba(0,0,0,1)'); v.addColorStop(1, 'rgba(0,0,0,0)'); g.globalCompositeOperation = 'destination-in'; g.fillStyle = v; g.fillRect(0, 0, 64, 256); t = new THREE.CanvasTexture(c); return t; }; })();
export const Atmos: React.FC<{f: number}> = ({f}) => {
  if (!AT) return null; const geo = React.useMemo(() => dustGeo(), []), tx = React.useMemo(() => shaftTex(), []); const dot = React.useMemo(() => { const k = document.createElement('canvas'); k.width = k.height = 32; const q = k.getContext('2d')!; const r = q.createRadialGradient(16, 16, 0, 16, 16, 16); r.addColorStop(0, '#fff'); r.addColorStop(1, '#000'); q.fillStyle = r; q.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(k); }, []); const c = AT.c ?? [5, 1.8, 7], r = AT.r ?? [9, 4, 9];
  const pos = geo.getAttribute('position') as THREE.BufferAttribute, base = React.useMemo(() => Float32Array.from(pos.array as Float32Array), []);
  for (let i = 0; i < pos.count; i++) { const bx = base[i * 3], by = base[i * 3 + 1], bz = base[i * 3 + 2]; const fx = ((bx % 1) + 1) % 1, fy = ((by % 1) + 1) % 1, fz = ((bz % 1) + 1) % 1; pos.setXYZ(i, c[0] + (fx - 0.5) * r[0] + Math.sin(f * 0.013 + i) * 0.25, c[1] + (((fy - f * 0.0018 * (1 + (i % 3) * 0.4)) % 1 + 1) % 1 - 0.5) * r[1], c[2] + (fz - 0.5) * r[2] + Math.cos(f * 0.011 + i * 2) * 0.25); }
  pos.needsUpdate = true;
  return (<>
    {AT.dust !== false && <points geometry={geo} frustumCulled={false}><pointsMaterial color="#fff0d0" map={dot} alphaMap={dot} size={0.07} sizeAttenuation transparent opacity={0.55} depthWrite={false} blending={THREE.AdditiveBlending} /></points>}
    {(AT.shafts ?? []).map((q: any, i: number) => <mesh key={i} position={q.p} rotation={[0, 0, q.rz ?? -0.5]} scale={[q.w ?? 1.4, q.h ?? 9, 1]}><planeGeometry args={[1, 1]} /><meshBasicMaterial map={tx} transparent opacity={(q.o ?? 0.16) * (0.85 + 0.15 * Math.sin(f * 0.02 + i))} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} /></mesh>)}
  </>); };
`;
  st = st.replace('{st.meters.map((m, i) => <Meter key={i} c={m} />)}', '{st.meters.map((m, i) => <Meter key={i} c={m} />)}\n  <PadProp f={f} st={st} />\n  <CoinsProp st={st} />\n  <Atmos f={f} />');
}
// REAL-WORLD SCENERY (ours, real sizes in metres): trees in sidewalk pits, benches, traffic lights, extra parked/driving cars with their own colours. Each has a contact shadow disc and sits on y 0.
if (sheet.scenery && !/SceneryProp/.test(st)) {
  st = st.replace("import type {Stage} from './stage';", "import type {Stage} from './stage';\nimport {LOOK_RAMP} from '../../engine/look/look';");
  st += `
const SCN: any[] = ${JSON.stringify(sheet.scenery)};
const tmat = (c: string) => new THREE.MeshToonMaterial({color: c, gradientMap: LOOK_RAMP});
const Pit: React.FC<{r?: number}> = ({r = 0.6}) => <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]}><circleGeometry args={[r, 20]} /><meshBasicMaterial color="#000" transparent opacity={0.22} depthWrite={false} /></mesh>;
const Tree: React.FC<{p: [number, number]; h: number; seed: number}> = ({p, h, seed}) => { const M = React.useMemo(() => ({bark: tmat('#6b4a32'), g1: tmat('#4e8a3a'), g2: tmat('#5fa045'), g3: tmat('#3f7432'), pit: tmat('#8d7a60')}), []); const r = h * 0.3, rnd = (i: number) => { const x = Math.sin(seed * 12.9 + i * 78.2) * 43758.5; return x - Math.floor(x); };
  return (<group position={[p[0], 0, p[1]]}><Pit r={r * 0.9} /><mesh material={M.pit} position={[0, 0.04, 0]}><cylinderGeometry args={[0.7, 0.7, 0.08, 14]} /></mesh>
    <mesh material={M.bark} position={[0, h * 0.27, 0]} castShadow><cylinderGeometry args={[0.16, 0.26, h * 0.54, 10]} /></mesh>
    {[0, 1, 2, 3, 4, 5].map((i) => { const a = i * 1.1 + seed, rr = r * (0.55 + 0.3 * rnd(i)), y = h * (0.62 + 0.2 * rnd(i + 9)); return <mesh key={i} material={[M.g1, M.g2, M.g3][i % 3]} position={[Math.cos(a) * rr * 0.7, y, Math.sin(a) * rr * 0.7]} scale={[rr, rr * 0.85, rr]} castShadow><icosahedronGeometry args={[1, 1]} /></mesh>; })}
    <mesh material={M.g2} position={[0, h * 0.86, 0]} scale={[r * 0.7, r * 0.6, r * 0.7]} castShadow><icosahedronGeometry args={[1, 1]} /></mesh></group>); };
const Bench: React.FC<{p: [number, number]; ry: number}> = ({p, ry}) => { const w = React.useMemo(() => tmat('#8a5a34'), []), m = React.useMemo(() => tmat('#2c2c34'), []);
  return (<group position={[p[0], 0, p[1]]} rotation={[0, ry, 0]}><Pit r={0.9} />{[-0.75, 0.75].map((x) => <mesh key={x} material={m} position={[x, 0.22, 0]}><boxGeometry args={[0.06, 0.44, 0.42]} /></mesh>)}
    <mesh material={w} position={[0, 0.46, 0]} castShadow><boxGeometry args={[1.7, 0.06, 0.45]} /></mesh><mesh material={w} position={[0, 0.78, 0.2]} rotation={[0.12, 0, 0]} castShadow><boxGeometry args={[1.7, 0.4, 0.05]} /></mesh></group>); };
const TLight: React.FC<{p: [number, number]; ry: number}> = ({p, ry}) => { const m = React.useMemo(() => tmat('#2f3a34'), []);
  return (<group position={[p[0], 0, p[1]]} rotation={[0, ry, 0]}><Pit r={0.35} /><mesh material={m} position={[0, 1.8, 0]} castShadow><cylinderGeometry args={[0.06, 0.08, 3.6, 8]} /></mesh>
    <mesh material={m} position={[0, 3.55, 0.12]} castShadow><boxGeometry args={[0.34, 0.95, 0.28]} /></mesh>
    {['#d83a2c', '#e6b030', '#3aa05a'].map((c, i) => <mesh key={i} position={[0, 3.82 - i * 0.3, 0.27]}><circleGeometry args={[0.11, 14]} /><meshBasicMaterial color={c} /></mesh>)}</group>); };
export const SceneryProp: React.FC = () => (<>{SCN.map((o, i) => o.kind === 'tree' ? <Tree key={i} p={o.p} h={o.h ?? 7} seed={i + 1} /> : o.kind === 'bench' ? <Bench key={i} p={o.p} ry={o.ry ?? 0} /> : o.kind === 'tlight' ? <TLight key={i} p={o.p} ry={o.ry ?? 0} /> : null)}</>);
`;
  st = st.replace('<PadProp f={f} st={st} />', '<SceneryProp />\n  <PadProp f={f} st={st} />');
}
fs.writeFileSync(path.join(V, 'set.tsx'), st);
// 6. checks (the kit's gates + our slide and walk-view checks)
fs.mkdirSync(path.join(kit, 'src/engine/check'), { recursive: true }); for (const f of ['check_slide.ts', 'check_walkview.ts', 'check_camz.ts', 'check_holds.ts']) fs.copyFileSync(path.join(TK, 'examples-kit/_engine_checks', f), path.join(kit, 'src/engine/check', f));
// 7. SOUND (Drive cartoon-audio-short rules): music 50 % of the voice, SFX on words, music stops before the twist + sting; mixed into public/<id>/voice.wav (the dry voice stays where it is)
if (sheet.sound) {
  const t = fs.readFileSync(path.join(V, 'timeline.ts'), 'utf8'), WORDS = JSON.parse(t.match(/export const WORDS: [^=]*= (\[.*\]);/)[1]), SR = JSON.parse(t.match(/export const SHOT_REAL: [^=]*= (\{.*\});/)[1]), nm = (x) => x.toLowerCase().replace(/[^a-z0-9']/g, '');
  const at = (beat, w) => { if (!w || w === 'start') return SR[beat]; const q = WORDS.find((x) => x[1] >= SR[beat] - 0.01 && nm(x[0]) === nm(w)); return q ? q[1] : SR[beat]; };
  const cues = { dur: 0, musicStop: sheet.sound.musicStop ? at(sheet.sound.musicStop.beat, sheet.sound.musicStop.at) : null, sfx: (sheet.sound.sfx || []).map((x) => ({ t: at(x.beat, x.at), kind: x.kind })) };
  const dry = path.resolve(opt('voice', '')); fs.writeFileSync(path.join(V, 'cues.json'), JSON.stringify(cues, null, 1));
  const r = spawnSync('python3', [path.join(TK, 'tools/kit_sound.py'), dry, path.join(V, 'cues.json'), path.join(kit, 'public', id, 'voice.wav')], { encoding: 'utf8' }); console.log(r.stdout.trim() || r.stderr.trim());
}
{ const rows = ['# PLAN (generated from the beat sheet)', '', '| beat | line | set | camera (why, size, angle, move) | cast / holds | sfx |', '|---|---|---|---|---|---|'], sc3 = fs.existsSync(opt('script', '')) ? fs.readFileSync(opt('script', ''), 'utf8') : '', line = {}; for (const m of sc3.matchAll(/\[(\w+)\]([^\[]*)/g)) line[m[1]] = m[2].trim();
  for (const n of names) { const b = sheet.beats[n]; rows.push(`| ${n} | ${line[n] || ''} | ${(b.cars || []).length} cars, ${(b.meters || []).length} meter | ${(b.camera || []).map((k) => `${k.why || '?'}: ${k.size} az${k.az ?? 15} el${k.el ?? 6} on ${k.sub}${k.at && k.at !== 'start' ? ' @' + k.at : ''}`).join('<br>')} | ${(b.cast || []).map((c) => c.who + (c.route ? ' walks' : ' ' + (c.acts || []).map((a) => a[1]).join('>'))).join('; ')}${(b.holds || []).length ? '<br>holds: ' + (b.holds || []).map((h) => h.who + ' ' + h.prop).join(', ') : ''} | ${(sheet.sfx || []).filter((x) => x.beat === n).map((x) => x.at + ':' + x.kind).join(', ')} |`); }
  fs.writeFileSync(path.join(V, 'PLAN.md'), rows.join('\n') + '\n'); if (opt('plan', '')) fs.writeFileSync(path.resolve(opt('plan', '')), rows.join('\n') + '\n'); }
console.log(`wrote ${V}: timeline.ts stage.ts takes.ts solids.ts look.ts set.tsx (${names.length} beats)`);
if (a.includes('--no-check')) process.exit(0);
const run = (f) => new Promise((res) => { const p = spawnSync('npx', ['tsx', '--tsconfig', `src/videos/${id}/tsconfig.json`, `src/engine/check/${f}`], { cwd: kit, env: { ...process.env, VIDEO: id }, encoding: 'utf8', timeout: 290000 }); res((p.stdout + p.stderr).trim().split('\n').filter((l) => /FAIL|PASS|WALKVIEW|SLIDE|CAMZ|HOLDS|WAIVED|warn/.test(l)).slice(-12).join('\n')); });
const out = await Promise.all(['gates.ts', 'check_slide.ts', 'check_walkview.ts', 'check_camz.ts', 'check_holds.ts'].map(run));
console.log(out.join('\n')); process.exit(/FAIL/.test(out.join('\n')) ? 1 : 0);
