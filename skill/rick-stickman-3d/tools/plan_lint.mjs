#!/usr/bin/env node
// plan_lint.mjs <planDir|videoDir> [--kit <kitDir>] [--words <words.json>]
//   e.g. node skill/rick-stickman-3d/tools/plan_lint.mjs experimental/mromi_style/kit/src/videos/23_name
// --kit defaults to the repo's kit (../../../experimental/mromi_style/kit from this script) when it is there.
// Lints the five plan files (story, world, scenes, acting, shots). Rules: references/PLAN_FILES.md "Lint".
// Also catches what would make plan_build --check throw (start before its cut, a word ref that hits an earlier use of the word,
// a gaze/contact/blocking target that is not in the place on screen) and digits in the script (numerals cannot be aligned).
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { loadPlan } from './lib/planctx.mjs';
import { directionRules, viewerRules } from './lib/direction.mjs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const here = path.dirname(fileURLToPath(import.meta.url));
const repoKit = path.resolve(here, '../../../experimental/mromi_style/kit');
const kitDir = opt('--kit', repoKit);
const wordsArg = opt('--words');
const noStory = (() => { const i = args.indexOf('--no-story'); return i >= 0 && !!args.splice(i, 1); })();   // plan_lint_test.sh only: story rules have story_lint_test.sh
let planDir = args[0];
if (!planDir) { console.error(`usage: plan_lint.mjs <planDir|videoDir> [--kit <kitDir>] [--words <words.json>]   (default kit: ${repoKit})`); process.exit(2); }
const schemaDir = path.join(here, '../templates/plan');
const NAMES = ['story', 'world', 'scenes', 'acting', 'shots'];
// a <videoDir> works too: its plan/ is used
if (planDir && fs.existsSync(path.join(planDir, 'plan/story.json'))) planDir = path.join(planDir, 'plan');

const fails = [];
const fail = (rule, file, msg) => fails.push(`LINT FAIL ${rule} ${file}: ${msg}`);
const finish = () => {
  for (const l of fails) console.log(l);
  console.log(fails.length ? `PLAN LINT: FAIL (${fails.length})` : 'PLAN LINT: PASS');
  process.exit(fails.length ? 1 : 0);
};

// ---- load
const P = {};
for (const n of NAMES) {
  try { P[n] = JSON.parse(fs.readFileSync(path.join(planDir, `${n}.json`), 'utf8')); }
  catch (e) { fail('schema', `${n}.json`, `cannot read: ${e.message.split('\n')[0]}`); }
}
if (fails.length) finish();
const wordsFile = wordsArg ?? [path.join(planDir, 'words.json'), path.join(planDir, '..', 'audio', 'words.json')].find((p) => fs.existsSync(p)) ?? path.join(planDir, 'words.json');   // a video's voice words live in audio/
const words = fs.existsSync(wordsFile) ? JSON.parse(fs.readFileSync(wordsFile, 'utf8')) : [];
const phFile = path.join(kitDir, 'src/engine/set/ph_dims.ts');
if (!fs.existsSync(phFile)) { console.error(`plan_lint: no ${phFile}: pass --kit <kitDir> (the default is ${repoKit}, which has no such kit)`); process.exit(2); }
const phSrc = fs.readFileSync(phFile, 'utf8');
const phBlock = phSrc.slice(phSrc.indexOf('PH_H'), phSrc.indexOf('};', phSrc.indexOf('PH_H')));
const PH_V = Object.fromEntries([...phBlock.matchAll(/^\s*['"]?([\w.-]+)['"]?\s*:\s*([\d.]+)/gm)].map(m => [m[1], +m[2]]));
const PH_H = new Set(Object.keys(PH_V));

// ---- 1. schema (jsonschema via python3). Errors owned by a named rule below are dropped here.
const SCH = Object.fromEntries(NAMES.map(n => [n, JSON.parse(fs.readFileSync(path.join(schemaDir, `${n}.schema.json`), 'utf8'))]));
const py = `
import json, sys
from jsonschema import Draft202012Validator as V
d, plan = sys.argv[1], sys.argv[2]
out = []
for n in ${JSON.stringify(NAMES)}:
    v = V(json.load(open(f"{d}/{n}.schema.json")))
    for e in v.iter_errors(json.load(open(f"{plan}/{n}.json"))):
        out.append([n + ".json", ".".join(map(str, e.absolute_path)), e.message])
print(json.dumps(out))`;
const owned = (file, p, msg) =>
  (file === 'shots.json' && (/^\d+\.(why|intent)$/.test(p) || (/^\d+$/.test(p) && /^'why' is a required/.test(msg)))) ||
  (file === 'acting.json' && /^\d+\.(faces|pose)\.\d+\.1$/.test(p)) ||
  (file === 'scenes.json' && (/^\d+\.layers(\.\w+)?$/.test(p) || (/^\d+$/.test(p) && /^'layers' is a required/.test(msg))));
for (const [file, p, msg] of JSON.parse(execFileSync('python3', ['-c', py, schemaDir, planDir], { encoding: 'utf8' })))
  if (!owned(file, p, msg)) fail('schema', file, `${p || '(root)'}: ${msg.slice(0, 200)}`);

const arr = x => (Array.isArray(x) ? x : []);
const story = P.story, world = P.world?.places ?? {}, scenes = arr(P.scenes), acting = arr(P.acting), shots = arr(P.shots);

// ---- word refs: number = seconds; string = word (case-insensitive, punctuation ignored), word#n = n-th occurrence
const norm = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const resolve = ref => {
  if (typeof ref === 'number') return ref;
  const [w, n] = String(ref).split('#');
  return words.filter(x => norm(x[0]) === norm(w))[(Number(n) || 1) - 1]?.[1] ?? null;
};
const occ = ref => words.filter(x => norm(x[0]) === norm(String(ref).split('#')[0])).map(x => x[1]);   // every time a word is spoken
const checkRef = (ref, file, where) => {
  if (ref == null || typeof ref === 'number') return;
  const [w, n] = String(ref).split('#'), t = occ(ref);
  if (n !== undefined && !(Number(n) >= 1)) fail('ref', file, `${where}: "${ref}": the occurrence after # must be 1 or more`);
  else if (resolve(ref) == null) fail('ref', file, `${where}: word "${ref}" not in the script` + (t.length ? ` (it is spoken ${t.length} time${t.length > 1 ? 's' : ''}, at ${t.join(', ')} s: use ${t.length > 1 ? `${w}#1 to ${w}#${t.length}` : w})` : ''));
};
shots.forEach((s, i) => ['start', 'land', 'cut_word'].forEach(k => checkRef(s[k], 'shots.json', `[${i}] "${s.name}".${k}`)));
shots.forEach((s, i) => checkRef(s.pull?.at_word, 'shots.json', `[${i}] "${s.name}".pull.at_word`));
// script: a numeral in the script is not a word the voice says ("1945" is spoken "nineteen forty five"), so it cannot be aligned and
// its time (and the next word's) is wrong. words.json comes from script.txt: spell numbers out there and run new_video.sh again.
words.forEach(([w, t]) => { if (/\d/.test(w)) fail('script', 'words.json', `the script has "${w}" at ${t} s: a numeral cannot be aligned to the voice; spell it out in script.txt ("nineteen forty five") and run new_video.sh again`); });
acting.forEach((a, i) => {
  for (const k of ['faces', 'gaze', 'pose', 'blocking']) arr(a[k]).forEach((c, j) => checkRef(c[0], 'acting.json', `[${i}].${k}[${j}] ${a.who}`));
  arr(a.contacts).forEach((c, j) => ['from', 'to'].forEach(k => checkRef(c[k], 'acting.json', `[${i}].contacts[${j}].${k} ${a.who}`)));
});
arr(story.nouns).forEach((n, i) => checkRef(n.word, 'story.json', `nouns[${i}]`));

// ---- 2. model
const objs = {}; // id -> object, across places (first wins)
for (const [pid, pl] of Object.entries(world)) for (const o of arr(pl.objects)) {
  objs[o.id] ??= o;
  if (o.kind === 'model' && o.model && !PH_H.has(o.model)) fail('model', 'world.json', `places.${pid} object "${o.id}": model "${o.model}" not in PH_H`);
}

// ---- 2a. licence: every model is in the kit's assets/catalog.json (id, licence, sha256). An unknown model is the 'model' rule's.
// Waive with story.waivers {kind: "LINT", rule: "licence", key: "<model>", why}.
const catFile = path.join(kitDir, 'assets/catalog.json');
const CAT = fs.existsSync(catFile) ? JSON.parse(fs.readFileSync(catFile, 'utf8')) : [];
const catIds = new Set(CAT.map(e => e.id));
const lintWaived = (rule, key) => arr(story.waivers).some(w => w.kind === 'LINT' && w.rule === rule && norm(w.key) === norm(key));
for (const [pid, pl] of Object.entries(world)) for (const o of arr(pl.objects))
  if (o.kind === 'model' && PH_H.has(o.model) && !catIds.has(o.model) && !lintWaived('licence', o.model))
    fail('licence', 'world.json', `places.${pid} object "${o.id}": model ${o.model} is not in the catalog: add it with its licence`);

// ---- 2b. scale: a model is drawn at its real size. An h more than 10 % off PH_H needs a why; PH_H must match the model's own mesh
// (tools/glb_dims.py in the kit) within 10 %, and the model's files must be complete.
const used = new Set();
for (const [pid, pl] of Object.entries(world)) for (const o of arr(pl.objects)) {
  if (o.kind !== 'model' || !o.model || !PH_H.has(o.model)) continue;
  used.add(o.model);
  if (o.h !== undefined && Math.abs(o.h / PH_V[o.model] - 1) > 0.10 && !(o.why && String(o.why).trim()))
    fail('scale', 'world.json', `places.${pid} object "${o.id}": h ${o.h} m is ${(100 * (o.h / PH_V[o.model] - 1)).toFixed(0)} % off the real ${PH_V[o.model]} m of ${o.model}, with no why`);
}
const glbTool = path.join(kitDir, 'tools/glb_dims.py');
if (used.size && fs.existsSync(glbTool)) {
  let mesh = {};
  try { mesh = JSON.parse(execFileSync('python3', [glbTool, path.join(kitDir, 'public/models'), ...used], {encoding: 'utf8'})); }
  catch (e) { fail('scale', 'world.json', `cannot measure the models: ${String(e.message).split('\n')[0]}`); }
  for (const m of used) if (m in mesh) {
    if (mesh[m] == null) fail('scale', 'world.json', `model "${m}": its files in public/models are missing or incomplete`);
    else if (Math.abs(PH_V[m] / mesh[m] - 1) > 0.10) fail('scale', 'world.json', `model "${m}": PH_H ${PH_V[m]} m but its mesh is ${mesh[m]} m (re-run tools/ph_dims.py in the kit)`);
  }
}

// ---- 2c. continuity: the set is drawn from world.json only and never reads the shot or the camera, so a place cannot change
// between shots. The video's set.tsx (next to plan/, or in the plan dir itself) must not import the camera, the takes or the cuts.
for (const f of [path.join(planDir, '..', 'set.tsx'), path.join(planDir, 'set.tsx')]) {
  if (!fs.existsSync(f)) continue;
  const src = fs.readFileSync(f, 'utf8').replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/.*$/gm, '');
  const hit = src.match(/from\s+['"][^'"]*(?:\/camera\/|\/takes|\/timeline)[^'"]*['"]|\b(?:shotAt|camAt|SHOT_REAL|SHOT_START|TAKES)\b/);
  if (hit) fail('continuity', 'set.tsx', `${path.relative(planDir, f)} reads the shot or the camera (${hit[0].trim()}): draw the set from world.json only`);
}

// ---- 3. intent / act / expr (enums read from the schemas)
const INTENT = SCH.shots.$defs.shot.properties.intent.enum;
const EXPR = SCH.acting.items.properties.faces.items.prefixItems[1].enum;
const ACT = SCH.acting.items.properties.pose.items.prefixItems[1].enum;
shots.forEach((s, i) => { if (!INTENT.includes(s.intent)) fail('intent', 'shots.json', `[${i}] "${s.name}": unknown intent "${s.intent}"`); });
acting.forEach((a, i) => {
  arr(a.faces).forEach((f, j) => { if (!EXPR.includes(f[1])) fail('expr', 'acting.json', `[${i}].faces[${j}] ${a.who}: unknown expression "${f[1]}"`); });
  arr(a.pose).forEach((f, j) => { if (!ACT.includes(f[1])) fail('act', 'acting.json', `[${i}].pose[${j}] ${a.who}: unknown act "${f[1]}"`); });
});

// ---- 4. layers + dangling scene/place/beat refs
const sceneById = Object.fromEntries(scenes.map(s => [s.id, s]));
for (const [pid, pl] of Object.entries(world))
  if (!arr(pl.objects).some(o => o.id === pl.landmark)) fail('layers', 'world.json', `places.${pid}: landmark "${pl.landmark}" not in its objects`);
scenes.forEach((s, i) => {
  const pl = world[s.place];
  if (!pl) { fail('ref', 'scenes.json', `[${i}] "${s.id}": place "${s.place}" not in world.json`); return; }
  for (const k of ['fg', 'action', 'landmark']) {
    const id = s.layers?.[k];
    if (!id) fail('layers', 'scenes.json', `[${i}] "${s.id}": layers.${k} missing`);
    else if (!arr(pl.objects).some(o => o.id === id)) fail('layers', 'scenes.json', `[${i}] "${s.id}": layers.${k} "${id}" not in place "${s.place}"`);
  }
});
shots.forEach((s, i) => { if (!sceneById[s.scene]) fail('ref', 'shots.json', `[${i}] "${s.name}": scene "${s.scene}" not in scenes.json`); });
acting.forEach((a, i) => { if (!(a.beat in (story.types ?? {}))) fail('ref', 'acting.json', `[${i}] ${a.who}: beat "${a.beat}" not in story.json types`); });

// ---- 8. why
shots.forEach((s, i) => { if (typeof s.why !== 'string' || !/\S/.test(s.why)) fail('why', 'shots.json', `[${i}] "${s.name}": no why`); });

const EPS = 1e-6;
// ---- timeline: a shot is on screen from its cut (cut_word ?? start) to the next shot's cut; the last runs to story.length
const cuts = shots.map((s, i) => resolve(s.cut_word ?? s.start));
const spans = shots.map((s, i) => ({ s, a: cuts[i], b: i + 1 < shots.length ? cuts[i + 1] : story.length }))
  .filter(x => x.a != null && x.b != null);
const hint = ref => { const t = typeof ref === 'string' ? occ(ref) : []; return t.length > 1 ? ` ("${String(ref).split('#')[0]}" is spoken at ${t.join(', ')} s; a plain word is its first use)` : ''; };
// cuts must run forward in time (a word ref takes the FIRST time the word is spoken: "bag" in "tea bag" is not the later "bag"; use bag#2)
cuts.forEach((c, i) => { if (i && c != null && cuts[i - 1] != null && c <= cuts[i - 1]) fail('cut_order', 'shots.json', `shot ${shots[i].name} cuts at ${c} s, not after ${shots[i - 1].name} (${cuts[i - 1]} s): a word ref hit an earlier use of the word? add #n${hint(shots[i].cut_word ?? shots[i].start)}`); });
// the move must land at least 3 frames before the next cut, or the landing is never seen (engine/camera/direct.ts throws the same)
shots.forEach((sh, i) => { const l = resolve(sh.land), st = resolve(sh.start), n = cuts[i + 1];
  if (l != null && st != null && !(l > st)) fail('land', 'shots.json', `shot ${sh.name} lands at ${l} s, not after its start (${st} s): a word ref hit an earlier use of the word? add #n`);
  else if (l != null && n != null && cuts[i] != null && n > cuts[i] && l > n - 0.1 + EPS) fail('land', 'shots.json', `shot ${sh.name} lands at ${l} s, less than 3 frames before the next cut (${n} s): land on an earlier word`); });
// start_cut: the camera move starts at or after the shot's own cut (engine/camera/direct.ts throws "start .. is before its cut"). The
// first shot cuts at 0. A shock/transition intent moves its start into its frame range first, and needs that many frames cut-to-land.
const FRAMES = {shock: [4, 8], transition: [6, 10]};   // engine/camera/direct.ts INTENTS[].frames
shots.forEach((sh, i) => {
  const cut = i ? cuts[i] : 0, land = resolve(sh.land); let st = resolve(sh.start);
  if (cut == null || st == null || land == null) return;
  const fr = FRAMES[sh.intent];
  if (fr) {
    const room = (land - cut) * 30 + 1e-6;
    if (room < fr[0]) { fail('land', 'shots.json', `shot ${sh.name}: a ${sh.intent} needs ${fr[0]}+ frames between its cut (${cut} s) and its land word (${land} s), it has ${room.toFixed(1)}`); return; }
    const len = (land - st) * 30; if (len < fr[0] || len > fr[1]) st = land - Math.min(room, (fr[0] + fr[1]) / 2) / 30;
  }
  if (st < cut - 1e-6) fail('start_cut', 'shots.json', `shot ${sh.name}: start ${st.toFixed(2)} s is before its cut ${cut.toFixed(2)} s (${sh.cut_word !== undefined ? 'cut_word' : 'start'}): start the move at or after the cut${hint(sh.start)}`);
});
// place_ref: what an acting row points at must exist in the place on screen at that time (engine/plan/plan.ts throws "gaze .. is
// neither a person nor an object of <place>"). The place switches on the cut FRAME, as the camera cuts.
const cutsE = shots.map((s, i) => (i ? cuts[i] : 0));
const placeAt = t => { let cur = shots[0]; shots.forEach((s, i) => { if (cutsE[i] != null && Math.round(cutsE[i] * 30) <= Math.round(t * 30 + 1e-6)) cur = s; }); return sceneById[cur?.scene]?.place; };
const cast = new Set(acting.map(a => a.who));
const inPl = (pid, id) => arr(world[pid]?.objects).some(o => o.id === id);
const ordered = cutsE.every((c, i) => c != null && (!i || c > cutsE[i - 1]));   // with cuts out of order (cut_order) the place on screen is unknown
// A person is drawn only while the place of their latest blocking key is on screen; a gaze/contact target is looked up in the place on
// screen at every drawn frame, so it is checked frame by frame like the engine does. A blocking object key is looked up at its own time.
if (ordered) {
  const end = Math.max(Number(story.length) || 0, words.length ? words.at(-1)[2] : 0), seen = new Set();
  const bad = (who, what, id, t, pid) => { const k = `${who}/${what}/${id}`; if (!seen.has(k)) { seen.add(k); fail('place_ref', 'acting.json', `${who}.${what} "${id}" is not an object of place "${pid}", the place on screen at ${t.toFixed(2)} s with ${who} drawn there: look at an object of "${pid}", or move the key so "${id}"'s place is on screen`); } };
  for (const who of cast) {
    const rows = acting.filter(a => a.who === who), keys = k => rows.flatMap(r => arr(r[k]).map(([ref, v]) => ({t: resolve(ref), v}))).filter(x => x.t != null).sort((p, q) => p.t - q.t);
    const block = keys('blocking').map(b => ({...b, place: placeAt(b.t)})), gaze = keys('gaze');
    const ct = rows.flatMap(r => arr(r.contacts)).map(c => ({...c, t0: resolve(c.from), t1: resolve(c.to)})).filter(c => c.t0 != null && c.t1 != null && c.hand !== 'seat');
    for (const b of block) if (typeof b.v === 'string' && b.place && world[b.place] && !inPl(b.place, b.v)) bad(who, 'blocking', b.v, b.t, b.place);
    for (const c of ct) if (c.hand === 'both') { const pid = placeAt(c.t0); if (pid && world[pid] && !inPl(pid, c.object)) bad(who, 'contact', c.object, c.t0, pid); }
    for (let f = 0; block.length && f <= Math.ceil(end * 30); f++) {
      const t = f / 30, pid = placeAt(t), lb = block.filter(b => b.t <= t + 1e-6).at(-1);
      if (!lb || lb.place !== pid || !world[pid]) continue;
      const g = gaze.filter(x => x.t <= t + 1e-6).at(-1)?.v;
      if (g && g !== 'cam' && !cast.has(g) && !inPl(pid, g)) bad(who, 'gaze', g, t, pid);
      for (const c of ct) if (c.hand !== 'both' && t >= c.t0 && t < c.t1 + 0.2 && !inPl(pid, c.object)) bad(who, 'contact', c.object, t, pid);
    }
  }
}
const subIds = s => String(s.sub ?? '').split('+').filter(p => !p.startsWith('pos:')).map(p => p.replace(/^(who|arms|prop|hand):/, ''));

// ---- 5. face gap (a lookbook is a look test with no performance: skipped, like the story lint)
const whos = P.story.kind === 'lookbook' ? [] : SCH.acting.items.properties.who.enum; // every character, so one on screen with no acting entry still fails
for (const who of whos) {
  const vis = spans.filter(x => subIds(x.s).includes(who) && x.b > x.a).map(x => [x.a, x.b]).sort((p, q) => p[0] - q[0]);
  if (!vis.length) continue;
  const merged = [];
  for (const v of vis) { const m = merged.at(-1); if (m && v[0] <= m[1] + EPS) m[1] = Math.max(m[1], v[1]); else merged.push([...v]); }
  const faces = acting.filter(a => a.who === who).flatMap(a => arr(a.faces).map(f => resolve(f[0]))).filter(t => t != null);
  if (!faces.length) { fail('face_gap', 'acting.json', `${who} is on screen with no faces entry`); continue; }
  for (const [a, b] of merged) {
    const pts = [a, ...faces.filter(t => t > a && t < b).sort((p, q) => p - q), b];
    for (let k = 1; k < pts.length; k++)
      if (pts[k] - pts[k - 1] > 1.0 + EPS) fail('face_gap', 'acting.json', `${who}: no face change ${pts[k - 1].toFixed(2)}-${pts[k].toFixed(2)} s (${(pts[k] - pts[k - 1]).toFixed(2)} s > 1.0) while on screen`);
  }
  // ---- 10. direction: the body is directed too, not only the face. A person on screen needs a gaze and a pose entry, and a new
  // body key (pose, gaze, blocking, a contact starting or ending) at least every 3 s while on screen: a 3 s stretch with no body key
  // is a person standing frozen while the face alone changes. The direction sheet (tools/direction.sh in the kit) prints the result.
  const rows = acting.filter(a => a.who === who);
  if (!rows.some(a => arr(a.gaze).length)) fail('direction', 'acting.json', `${who} is on screen with no gaze entry (where they look is decided, never left to chance)`);
  if (!rows.some(a => arr(a.pose).length)) fail('direction', 'acting.json', `${who} is on screen with no pose entry`);
  const body = rows.flatMap(a => [...['pose', 'gaze', 'blocking'].flatMap(k => arr(a[k]).map(x => x[0])), ...arr(a.contacts).flatMap(c => [c.from, c.to])])
    .map(resolve).filter(t => t != null);
  for (const [a, b] of merged) {
    const pts = [a, ...body.filter(t => t > a && t < b).sort((p, q) => p - q), b];
    for (let k = 1; k < pts.length; k++)
      if (pts[k] - pts[k - 1] > 3.0 + EPS) fail('direction', 'acting.json', `${who}: no body key (pose, gaze, blocking or contact) ${pts[k - 1].toFixed(2)}-${pts[k].toFixed(2)} s (${(pts[k] - pts[k - 1]).toFixed(2)} s > 3.0) while on screen: decide what they do next`);
  }
}

// ---- 6. seat
acting.forEach((a, i) => arr(a.contacts).forEach((c, j) => {
  if (c.hand !== 'seat') return;
  const o = objs[c.object];
  if (!o) fail('ref', 'acting.json', `[${i}].contacts[${j}] ${a.who}: object "${c.object}" not in world.json`);
  else {   // no `seat` in the plan: a catalog model with a probe (tools/model_probe.py --fill) gives seat_y, scaled to the size it is placed at
    const e = o.seat === undefined && o.kind === 'model' ? CAT.find(q => q.id === o.model && q.probe?.seat_y !== undefined) : null;
    const seat = e ? e.probe.seat_y * (o.h ?? PH_V[o.model]) / e.h_m : o.seat;
    if (typeof seat !== 'number' || seat < 0.40 - EPS || seat > 0.50 + EPS)
      fail('seat', 'world.json', `object "${c.object}" (seat contact of ${a.who}, acting [${i}]): seat ${seat === undefined ? 'missing' : +seat.toFixed(3)}${e ? ' (catalog probe)' : ''}, need 0.40-0.50 m`);
  }
}));

// ---- 7. nouns: a shot framing the object (sub or fg) must be on screen within 0.1 s (3 frames at 30 fps) of the word start
const inPlace = (shot, id) => arr(world[sceneById[shot.scene]?.place]?.objects).some(o => o.id === id); // ids resolve against the shot's place
arr(story.nouns).forEach((n, i) => {
  if (!objs[n.object]) { fail('ref', 'story.json', `nouns[${i}]: object "${n.object}" not in world.json`); return; }
  const t = resolve(n.word);
  if (t == null || cuts.some(c => c == null)) return;   // an unresolved ref (rule ref) is reported once, not again as a missing noun
  // an object carried by a person (a 'both' contact) or sat in or on (a 'seat' contact: the driver of a car) is framed with them
  const carriers = acting.filter(a => arr(a.contacts).some(c => (c.hand === 'both' || c.hand === 'seat') && c.object === n.object)).map(a => a.who);
  const framed = spans.some(x => (subIds(x.s).includes(n.object) || subIds(x.s).some(p => carriers.includes(p)) || x.s.fg === n.object || sceneById[x.s.scene]?.layers?.landmark === n.object) && inPlace(x.s, n.object) && x.a <= t + 0.1 + EPS && x.b >= t - 0.1 - EPS);
  if (!framed) fail('noun', 'story.json', `nouns[${i}] "${n.word}" (${t} s): no shot frames "${n.object}" within 0.1 s`);
});

// ---- 8. setting: a place word the voice says (shop, kitchen, ship...) must be on screen as it is said. The place of the shot on
// screen at the word must name it: its id, its kind, or the id/model of one of its objects (a tea shop front: "tea_shop_front").
// The first tea-bag animatic said "ran into his shop" over a bare street with a table. Waive one word with story.waivers
// {kind: "LINT", rule: "setting", key: "<word>", why} only when the word is not a place shown (a past or figurative reference).
const SETTINGS = ['shop', 'store', 'kitchen', 'office', 'house', 'room', 'bedroom', 'cafe', 'restaurant', 'school', 'classroom', 'ship',
  'boat', 'pier', 'harbour', 'harbor', 'beach', 'street', 'park', 'factory', 'workshop', 'garden', 'church', 'hospital', 'station',
  'train', 'market', 'bank', 'library', 'farm', 'forest', 'castle', 'palace', 'lab', 'laboratory', 'warehouse', 'bakery', 'mine'];
const placeNames = (pid) => { const pl = world[pid] ?? {}; return [pid, pl.kind ?? '', ...arr(pl.objects).flatMap(o => [o.id, o.model ?? '', o.kit ?? ''])].join(' ').toLowerCase(); };
words.forEach(([w, t]) => {
  const word = norm(w), base = word.replace(/(es|s)$/, ''), hit = SETTINGS.find(x => x === word || x === base);
  if (!hit || lintWaived('setting', hit)) return;
  const on = spans.find(x => x.a <= t + EPS && x.b > t + EPS); if (!on) return;
  const pid = sceneById[on.s.scene]?.place, names = placeNames(pid), alt = hit === 'harbour' ? 'harbor' : hit === 'harbor' ? 'harbour' : hit;
  if (!names.includes(hit) && !names.includes(alt))
    fail('setting', 'world.json', `the voice says "${w}" at ${t} s over shot ${on.s.name} in place "${pid}", which has no ${hit} (no id, kind or object names it): build the ${hit}, or move the shot there`);
});

// ---- 9. bare_prop: an object a noun points at (the camera shows it as the word is said) must be a real thing, not a bare kit
// box/cylinder/plane: a white cube read as nothing in the first tea-bag animatic. Use a model or a built kit prop (Pouch, Teacup,
// Sign...). Waive with story.waivers {kind: "LINT", rule: "bare_prop", key: "<object id>", why}.
const BARE = ['Bx', 'Cyl', 'Pl'];
[...new Set(arr(story.nouns).map(n => n.object))].forEach(id => {
  const o = objs[id];
  if (o && o.kind === 'kit' && BARE.includes(o.kit) && !lintWaived('bare_prop', id))
    fail('bare_prop', 'world.json', `object "${id}" is a story noun but a bare ${o.kit}: the viewer must recognise it; use a model or a kit prop`);
});

// ---- 9b. primitive_noun: a story noun or scene layer (fg, action, landmark) that is a hand-built kit prop while the catalog has a real
// model for that noun (the noun word, or the kit name lower-cased: Chair -> chair, Cam -> camera). A kit with no catalog match
// passes. Waive with {kind: "LINT", rule: "primitive_noun", key: "<object id>", why}.
const HAND = ['Car', 'Monitor', 'Cam', 'CoffeePot', 'Stove', 'Tin', 'Pot', 'Plate', 'Chair', 'CafeTable', 'Teacup', 'Shaker', 'Spuds', 'Ticket', 'Pouch', 'Bx', 'Cyl', 'Pl'];
const KIT_NOUN = { Cam: 'camera', CoffeePot: 'coffee pot', CafeTable: 'cafe table' };
const sceneObj = (s, id) => arr(world[s.place]?.objects).find(o => o.id === id);
const PN = [...arr(story.nouns).map(n => [n.object, objs[n.object], String(n.word).split('#')[0].toLowerCase()]),
  ...scenes.flatMap(s => ['fg', 'action', 'landmark'].map(k => [s.layers?.[k], sceneObj(s, s.layers?.[k])]))];
const donePN = new Set();
for (const [id, o, word] of PN) {
  if (!o || o.kind !== 'kit' || !HAND.includes(o.kit) || lintWaived('primitive_noun', id)) continue;
  const noun = [word, KIT_NOUN[o.kit] ?? o.kit.toLowerCase()].find(w => w && CAT.some(e => arr(e.nouns).includes(w)));
  if (!noun || donePN.has(`${id}/${noun}`)) continue; donePN.add(`${id}/${noun}`);
  fail('primitive_noun', 'world.json', `noun '${noun}' (object "${id}") is a hand-built kit ${o.kit} but the catalog has a real model '${CAT.filter(e => arr(e.nouns).includes(noun)).map(e => e.id).join("', '")}': use it, or waive with a reason`);
}

// ---- 11. realness: a place looks like the real one. Its kind names what it is (a tea shop, a kitchen, a harbour); each kind has
// the fittings a viewer expects, and every group must be present among the place's object ids, models or kits. An interior also
// needs a floor, walls, a ceiling and a light. A vehicle (car, bus, boat...) is a model, never a bare box. The first tea shop was
// a table in a void. Waive one place or object with story.waivers {kind: "LINT", rule: "realness", key: "<place or object id>", why}.
const FIT = [
  [/\b(cafe|caf\u00e9|restaurant|tea ?shop|coffee|diner|bar|pub|bakery)\b/, {seating: /chair|stool|bench|seat|sofa/, table: /table|counter|bar/, sign: /sign|menu|board/, light: /lamp|light|practical|lantern|candle/, wares: /cup|mug|plate|shel|jar|bottle|tea|coffee|cake|bread/, opening: /window|door|shopfront|front/}],
  [/\b(shop|store|market|stall)\b/, {counter: /counter|table|stall|desk/, wares: /shel|crate|jar|box|basket|rack|goods|bag/, sign: /sign|board|shopfront/, light: /lamp|light|practical|lantern/}],
  [/\bkitchen\b/, {worktop: /counter|worktop|table|island/, cooker: /stove|oven|cooker|hob|kettle|pot|pan/, storage: /cupboard|cabinet|shel|fridge|drawer/, light: /lamp|light|practical|window/}],
  [/\b(office|study)\b/, {desk: /desk|table/, chair: /chair|seat/, work: /computer|laptop|monitor|paper|book|file|phone/, light: /lamp|light|practical|window/}],
  [/\b(classroom|school)\b/, {desks: /desk|table/, chairs: /chair|bench|seat/, board: /board|blackboard|whiteboard/}],
  [/\bbedroom\b/, {bed: /bed/, light: /lamp|light|practical|window/}],
  [/\b(street|road|lane|city|town|village)\b/, {road: /road|street|lane|pavement|walk|cobble/, buildings: /building|facade|house|apartment|shopfront|wall|factory|shop/, furniture: /lamp|bench|bin|trash|hydrant|sign|car|seating|bollard|crate/}],
  [/\b(harbour|harbor|port|pier|dock|quay|wharf)\b/, {ground: /quay|pier|dock|deck|wharf|plank|ground|beach|sand/, water: /sea|water|river|ocean/, moorings: /boat|ship|bollard|crate|barrel|rope|net|lantern|lamp/}],
  [/\bbeach\b/, {sand: /sand|beach/, water: /sea|water|ocean/}],
];
const INTERIOR = /\b(interior|inside|room|indoors?|shop|store|cafe|caf\u00e9|restaurant|kitchen|office|classroom|bedroom|bakery|diner|pub|bar)\b/;
const VEHICLE = /\b(car|bus|truck|lorry|van|taxi|boat|ship|bike|bicycle|tram|train|cart)\b/;
for (const [pid, pl] of Object.entries(world)) {
  if (lintWaived('realness', pid)) continue;
  const kind = String(pl.kind ?? '').toLowerCase(), names = arr(pl.objects).map(o => [o.id, o.model ?? '', o.kit ?? ''].join(' ').toLowerCase().replace(/_/g, ' ')).join(' | ');
  const exterior = /\b(exterior|outside|street|front)\b/.test(kind) && !/\b(interior|inside)\b/.test(kind);
  // the head noun is the last place word ("restaurant kitchen interior" is a kitchen): pick the list whose word matches latest
  const hit = FIT.map(([re, groups]) => [kind.search(re), groups]).filter(([i]) => i >= 0).sort((a, b) => b[0] - a[0])[0];
  if (hit) {
    const miss = Object.entries(hit[1]).filter(([, g]) => !g.test(names)).map(([k]) => k);
    if (miss.length) fail('realness', 'world.json', `place "${pid}" (${pl.kind}) is missing what a real one has: ${miss.join(', ')}. Build them (a model or a kit prop) or waive`);
  }
  if (INTERIOR.test(kind) && !exterior) {
    const need = {floor: arr(pl.objects).some(o => o.kind === 'ground') || /floor/.test(names), walls: /wall/.test(names), ceiling: /ceiling|roof/.test(names), light: /lamp|light|practical|lantern|candle/.test(names)};
    const miss = Object.entries(need).filter(([, v]) => !v).map(([k]) => k);
    if (miss.length) fail('realness', 'world.json', `place "${pid}" is an interior (${pl.kind}) with no ${miss.join(', ')}: a room has a floor, walls, a ceiling and a light`);
  }
  for (const o of arr(pl.objects)) {
    const n = `${o.id} ${o.model ?? ''}`.toLowerCase().replace(/_/g, ' ');
    if (VEHICLE.test(n) && o.kind === 'kit' && BARE.includes(o.kit) && !lintWaived('realness', o.id))
      fail('realness', 'world.json', `object "${o.id}" in "${pid}" is a vehicle built as a bare ${o.kit}: use a model (a car must look like a car)`);
  }
}

// ---- 12. keywords: a word the voice says that names a thing built in the world (an object id or model token: bag, crate, cup, ship,
// lamp...) must be a story noun, so the noun rule and the engine gate NOUNVIS check it is on screen, in frame and big enough as it is
// said. The first teabag animatic listed three nouns and said "tea bag", "tins", "bags" and "wrapper" over shots with none in them.
// Structure words (wall, floor, road, window...) are exempt. Waive a word with {kind: "LINT", rule: "keywords", key: "<word>", why}.
const STRUCT = new Set(['wall', 'floor', 'ground', 'road', 'pavement', 'kerb', 'quay', 'sea', 'sky', 'window', 'door', 'ceiling', 'cord', 'back', 'left', 'right',
  'main', 'side', 'east', 'west', 'far', 'north', 'south', 'lane', 'modular', 'urban', 'apartments', 'facade', 'wet', 'sand', 'beach', 'light', 'carried', 'stack',
  'the', 'and', 'old', 'new', 'big', 'small', 'one', 'two', 'three', 'hanging', 'street', 'town', 'city', 'cliff', 'coastal', 'coast', 'land']);
const sing = (w) => w.replace(/(ies)$/, 'y').replace(/(es|s)$/, (m, g, o) => (m === 'es' && !/(sh|ch|x|ss|oe)es$/.test(w) ? 'e' : ''));
const tokOf = (o) => `${o.id} ${o.model ?? ''}`.toLowerCase().split(/[^a-z]+/).filter(t => t.length >= 3 && !STRUCT.has(t));
const OBJ_TOK = new Map(); for (const [pid, pl] of Object.entries(world)) for (const o of arr(pl.objects)) if (o.kind !== 'ground') for (const t of tokOf(o)) OBJ_TOK.set(sing(t), o.id);
const NOUN_W = new Set(arr(story.nouns).map(n => sing(norm(String(n.word).split('#')[0]))));
const seenKW = new Set();
words.forEach(([w, t]) => {
  const k = sing(norm(w)); if (!OBJ_TOK.has(k) || NOUN_W.has(k) || seenKW.has(k) || lintWaived('keywords', k)) return; seenKW.add(k);
  fail('keywords', 'story.json', `the voice says "${norm(w)}" at ${t} s and the world has ${OBJ_TOK.get(k)}, but "${norm(w)}" is not in story.nouns: add {word: "${norm(w)}", object: "${OBJ_TOK.get(k)}"} so it is checked on screen (or waive it)`);
});

// ---- 13. era (REALISM_PLAN 5.2): a character that declares an era (acting.json who: era / outfit / body) must be dressed for the story's year.
// story.json `year` (a number, or a list when the story cuts between times) is required then; the era's span comes from the kit's
// src/engine/chars/wardrobe/<era>.json (from..to). Also: the outfit must exist in the era, and a character's rows must not disagree.
{
  const wdir = path.join(kitDir, 'src/engine/chars/wardrobe'), wf = (e) => { try { return JSON.parse(fs.readFileSync(path.join(wdir, `${e}.json`), 'utf8')); } catch { return null; } };
  const years = [].concat(story.year ?? []), seen = new Map(); let noYear = false;
  const fits = (y) => (fs.existsSync(wdir) ? fs.readdirSync(wdir).filter((f) => f.endsWith('.json')).map((f) => wf(f.slice(0, -5))).filter((w) => w && y >= w.from && y <= w.to).map((w) => w.era) : []);
  acting.forEach((a, i) => {
    if (!(a.era || a.outfit || a.body)) return;
    const sig = JSON.stringify([a.era, a.outfit, a.body]), prev = seen.get(a.who);
    if (prev) { if (prev.sig !== sig) fail('era', 'acting.json', `[${i}] ${a.who}: era / outfit / body differ from row [${prev.i}]: one character is one person, give the same values on every row that has them`); return; }
    seen.set(a.who, {sig, i});
    if (a.outfit && !a.era) return fail('era', 'acting.json', `[${i}] ${a.who}: outfit "${a.outfit}" needs an era`);
    if (!a.era) return;
    const w = wf(a.era);
    if (!w) return fail('era', 'acting.json', `[${i}] ${a.who}: no wardrobe file ${path.relative(process.cwd(), path.join(wdir, `${a.era}.json`))}`);
    if (a.outfit && !(a.outfit in w.outfits)) return fail('era', 'acting.json', `[${i}] ${a.who}: era ${a.era} has no outfit "${a.outfit}" (${Object.keys(w.outfits).join(', ')})`);
    if (!years.length) return noYear || (noYear = !!fail('era', 'story.json', `${a.who} declares era ${a.era}: story.json needs "year" (a number, or a list when the story cuts between times) so the era can be checked`) || 1);
    if (!years.some((y) => y >= w.from && y <= w.to))
      fail('era', 'acting.json', `[${i}] ${a.who}: era ${a.era} (${w.from}-${w.to}) does not cover the story year${years.length > 1 ? 's' : ''} ${years.join(', ')}; ` +
        (years.map((y) => [y, fits(y)]).map(([y, f]) => (f.length ? `${y} is "${f.join('" / "')}"` : `${y} has no wardrobe: leave era out`)).join('; ')));
  });
}

// ---- 13a. handheld (REFERENCE_QUALITY_PLAN section 0): the references are never shaken (camera rest 8 %, no added shake). rig:"handheld" is rejected.
shots.forEach((sh, i) => { if (sh.rig === 'handheld' && !lintWaived('handheld', sh.name)) fail('handheld', 'shots.json', `[${i}] ${sh.name}: rig "handheld" is removed (references are never shaken): drop it, and chain 2-4 eased keys for movement`); });

// ---- 13b. setpieces: each scene names its 3 defining set pieces and one piece of legible lettering (the references' sets are detailed and
// story-specific). The ids must exist in the scene's place. A plan that gives ANY scene setPieces / sign opts in: every scene then needs both (FAIL).
// Before that it is only a LINT WARN, so the older stories (15-24) keep building. Waive with story.waivers {kind:"LINT", rule:"setpieces", key:"<scene id>", why}.
{ const optIn = scenes.some(sc => sc.setPieces || sc.sign), warn = [];
  for (const sc of scenes) {
    if (lintWaived('setpieces', sc.id)) continue;
    const ids = new Set(arr(world[sc.place]?.objects).map(o => o.id)), bad = [];
    if (!sc.setPieces) bad.push('no setPieces[3]'); else {
      if (new Set(sc.setPieces).size !== 3) bad.push('setPieces must be 3 different ids');
      for (const id of sc.setPieces) if (!ids.has(id)) bad.push(`setPieces "${id}" is not an object of place "${sc.place}"`);
      for (const id of sc.setPieces) { const o = arr(world[sc.place]?.objects).find(q => q.id === id); if (o && (o.kind === 'ground' || o.kit === 'Scatter')) bad.push(`setPieces "${id}" is ground / scatter filler, not a set piece`); } }
    if (!sc.sign) bad.push('no sign'); else { const o = arr(world[sc.place]?.objects).find(q => q.id === sc.sign);
      if (!o) bad.push(`sign "${sc.sign}" is not an object of place "${sc.place}"`); else if (!(o.kit === 'Sign' || o.text)) bad.push(`sign "${sc.sign}" has no lettering (a Sign kit or an object with "text")`); }
    if (bad.length) (optIn ? (x) => fail('setpieces', 'scenes.json', x) : (x) => warn.push(x))(`scene "${sc.id}": ${bad.join('; ')}`);
  }
  for (const w of warn) console.log(`LINT WARN setpieces scenes.json: ${w}`); }

// ---- 13c. hero: `hero` (head heights) is for a model; hand/table props are 0.8-1.2; a bigger value is for a deliberate giant and needs a why.
for (const [pid, pl] of Object.entries(world)) for (const o of arr(pl.objects)) if (o.hero !== undefined) {
  if (o.kind !== 'model') fail('hero', 'world.json', `places.${pid} object "${o.id}": hero applies to a model, not a ${o.kind}`);
  else if (o.hero > 1.5 && !(o.why && String(o.why).trim())) fail('hero', 'world.json', `places.${pid} object "${o.id}": hero ${o.hero} head heights is more than a hand/table prop (0.8-1.2) and has no why`);
  if (o.h !== undefined) fail('hero', 'world.json', `places.${pid} object "${o.id}": has both hero and h: hero wins, delete h`);
}

// ---- 13d. lexicon (WORD TO PICTURE): a verb or noun the voice says must be SEEN as it is said. references/lexicon.json lists the words the engine can
// show (dug -> a person in pose dig beside a pit, melted -> a furnace with a fire, plugged -> plug + socket, died -> sparks ...) and what must be on screen:
// every need must hold at the word's time, in the place of the shot on screen, near the shot's subject (its id is in `sub`, or it stands within 2.6 units of a
// person / prop / pos the shot frames), and, for an object with `vis`, a Burst or a Fire window, it must be active then. Second part: a spoken word that a catalog
// model names (assets/catalog.json `nouns`: snail, potato, plug...) needs an object of that model somewhere in the world. Waive a word with
// {kind: "LINT", rule: "lexicon", key: "<word>", why}. Without this, a script that says "snails ate his potato" could ship with no snail in the world.
{
  const lexFile = path.join(here, '../references/lexicon.json');
  const LEX = fs.existsSync(lexFile) ? JSON.parse(fs.readFileSync(lexFile, 'utf8')) : [];
  const allObjs = Object.entries(world).flatMap(([pid, pl]) => arr(pl.objects).map(o => ({ ...o, pid })));
  const placeAt = t => sceneById[spans.find(x => x.a <= t + EPS && x.b > t + EPS)?.s.scene]?.place;
  const keyT = (who) => arr(acting).filter(a => a.who === who).flatMap(a => arr(a.blocking).map(([r, v]) => ({ t: resolve(r), v }))).filter(k => k.t != null).sort((a, b) => a.t - b.t);
  const personAt = (who, t) => { const k = keyT(who).filter(k => k.t <= t + EPS).pop(); if (!k) return null;
    const pl = placeAt(k.t); if (Array.isArray(k.v)) return { p: k.v, pl };
    const o = allObjs.find(q => q.id === k.v && q.pid === pl); return o ? { p: [o.p[0], o.p[2]], pl } : null; };
  const people = new Set(acting.map(a => a.who));
  const subjectPts = (shot, t) => String(shot.sub ?? '').split('+').flatMap(tok => {
    if (tok.startsWith('pos:')) { const [x, , z] = tok.slice(4).split(',').map(Number); return [[x, z]]; }
    const id = tok.replace(/^(who|arms|prop|hand):/, '');
    if (people.has(id)) { const q = personAt(id, t); return q && q.pl === placeAt(t) ? [q.p] : []; }
    const o = allObjs.find(q => q.id === id && q.pid === placeAt(t)); return o ? [[o.p[0], o.p[2]]] : []; });
  const active = (o, t) => {
    const near = [t - 0.3, t, t + 0.4];
    if (o.vis) return near.some(q => o.vis.some(([a, b]) => q >= a && q < b));
    if (o.kit === 'Burst') { const P = o.props ?? {}, at = P.at ?? 0; return near.some(q => { let age = q - at; if (age < 0) return false; if (P.every) age %= P.every; return age <= 1.8; }); }
    if (o.kit === 'Fire') { const on = o.props?.on; return !on || near.some(q => q >= on[0] && q < on[1]); }
    return true; };
  const posed = (act, t, shot) => acting.some(a => arr(a.pose).some(([r, v], i, L) => { const t0 = resolve(r), t1 = i + 1 < L.length ? resolve(L[i + 1][0]) : 1e9;
    return v === act && t0 != null && t0 - 0.3 <= t && t < t1 + 0.3 && (shot ? true : true); }));
  const seen = new Set();
  words.forEach(([w, t]) => {
    const word = norm(w), ent = LEX.find(e => e.words.includes(word)); if (!ent || lintWaived('lexicon', word)) return;
    const on = spans.find(x => x.a <= t + EPS && x.b > t + EPS); if (!on) return;
    const pid = sceneById[on.s.scene]?.place, pts = subjectPts(on.s, t), ids = subIds(on.s), miss = [];
    for (const need of ent.needs) {
      if (need.pose) { if (!posed(need.pose, t, on.s)) miss.push(`a person in pose "${need.pose}" (acting.json pose)`); continue; }
      const hit = allObjs.some(o => o.pid === pid && (need.model ? o.model === need.model : o.kit === need.kit) && (!need.kind || o.props?.kind === need.kind) && active(o, t)
        && (ids.includes(o.id) || pts.some(([x, z]) => Math.hypot(x - o.p[0], z - o.p[2]) <= 2.6)));
      if (!hit) miss.push(need.model ? `an object of model "${need.model}"` : `a "${need.kit}" kit object${need.kind ? ` of kind "${need.kind}"` : ''}`);
    }
    if (miss.length && !seen.has(`${ent.words[0]}@${on.s.name}`)) { seen.add(`${ent.words[0]}@${on.s.name}`);
      fail('lexicon', 'story.json', `the voice says "${word}" at ${t} s over shot ${on.s.name}, which must show ${ent.show}: missing ${miss.join(' and ')} active at ${t} s in place "${pid}" and near the shot's subject`); }
  });
  // catalog nouns: the voice names a thing the catalog has a model for; the world must build it
  const STOPN = new Set(['building', 'wall', 'power', 'one', 'five', 'main', 'mains', 'part', 'bit', 'piece', 'pieces', 'bits', 'hole', 'ground', 'steel', 'copper', 'nickel', 'mica', 'litter', 'junk', 'rubbish', 'cord', 'cable', 'outlet', 'socket', 'samples', 'sample', 'dig', 'pit']);
  const wm = new Set(allObjs.map(o => o.model).filter(Boolean)), doneN = new Set();
  words.forEach(([w, t]) => { const k = sing(norm(w)); if (k.length < 4 || STOPN.has(k) || doneN.has(k) || lintWaived('lexicon', k)) return;
    const ents = CAT.filter(e => arr(e.nouns).includes(k) || arr(e.nouns).includes(norm(w))); if (!ents.length) return; doneN.add(k);
    if (!ents.some(e => wm.has(e.id))) fail('lexicon', 'world.json', `the voice says "${norm(w)}" at ${t} s and the catalog has ${ents.map(e => e.id).join(' / ')} for it, but no object of that model is in the world: build it (or waive "${k}" with a reason)`); });
}

// ---- 13e. DIRECTION (references/DIRECTION_CHECKLIST.md): cut, emotion, placement, depth, beats. How a picture follows the one before, what the faces show,
// where people stand, whether the set has depth, and whether the plan does what beats.json (the written storyboard) says.
if (!noStory) {
  const warns = [];
  try { const C = loadPlan(planDir, kitDir, wordsFile), wn = (rule, file, msg) => warns.push(`LINT WARN ${rule} ${file}: ${msg}`); directionRules(C, fail, wn); viewerRules(C, fail, wn); }
  catch (e) { fail('direction', 'plan', `the direction rules crashed: ${String(e.stack).split('\n').slice(0, 3).join(' | ')}`); }
  for (const w of warns) console.log(w);
}

// ---- 14. story (REALISM_PLAN 6): hook, TURN, JOKE, slideshow, scene want/obstacle/change live in story_lint.mjs; its failures count here
if (!noStory) { const r = spawnSync(process.execPath, [path.join(here, 'story_lint.mjs'), planDir, ...(wordsArg ? ['--words', wordsArg] : [])], {encoding: 'utf8'});
  for (const l of r.stdout.split('\n')) { const m = l.match(/^LINT FAIL (\S+) /); if (m && !lintWaived(m[1])) fails.push(l); } }

finish();
