#!/usr/bin/env node
// place_scaffold.mjs <recipe> [--id <name>] [--place <key>] [--prefix <p> | --no-prefix] --origin x,z [--room w,d,h] [--kit K] [--merge world.json] [--check]
// Turns a kit recipe (src/engine/kits/recipes/<recipe>.json: REALISM_PLAN.md 3.4/3b.5 "place recipes") into a world.json place:
//   --place <key>   the world.places key (default: --id, else the recipe name)
//   --prefix <p>    object ids become <p>_<id> (default: <id>_ ; "p_" is not doubled); --no-prefix (or --prefix "") keeps the recipe's ids
//   --id <name>     shorthand that sets both of the above; --id "" is the old spelling of --no-prefix (the key is then the recipe name)
//   --origin x,z    the place origin
//   --room w,d,h    resize the room (default: the recipe's own size, built for a standard 5-shot coverage). The shell (floor, walls, ceiling,
//                   baseboard) stretches; furniture keeps its size and its place near the BACK wall (the action strip), only things standing
//                   at a side wall follow that wall, ceiling fixtures follow the ceiling, y of furniture never changes. Smaller than the
//                   recipe: nothing is moved (composites such as a window frame or a table with its plates would come apart); objects that
//                   then lie outside the room are listed on stderr.
// --merge <world.json> writes places.<key> into that file (replacing it if present); without --merge it prints {places:{<key>:...}}.
// --check validates the result against templates/plan/world.schema.json (python3 jsonschema) and that every model is in the catalog.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const flag = (k) => args.includes(`--${k}`);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i < 0 ? d : args[i + 1]; };
const recipeName = args[0];
if (!recipeName || recipeName.startsWith('--')) {
  console.error('usage: place_scaffold.mjs <recipe> [--id <name>] [--place <key>] [--no-prefix | --prefix <p>] --origin x,z [--room w,d,h] [--kit K] [--merge world.json] [--check]');
  process.exit(2);
}
const here = path.dirname(fileURLToPath(import.meta.url));
const kitDir = path.resolve(opt('kit', path.join(here, '../../../experimental/mromi_style/kit')));
const recipeFile = path.join(kitDir, 'src/engine/kits/recipes', `${recipeName}.json`);
if (!fs.existsSync(recipeFile)) { console.error(`place_scaffold: no recipe "${recipeName}" at ${recipeFile}`); process.exit(2); }
const recipe = JSON.parse(fs.readFileSync(recipeFile, 'utf8'));

const idArg = opt('id');
const placeKey = opt('place') ?? (idArg ? idArg : recipeName);               // --id "" used to make a place whose key is "": the key is never empty now
const prefixArg = flag('no-prefix') ? '' : opt('prefix') ?? idArg ?? recipeName;
const [ox, oz] = (opt('origin', '0,0')).split(',').map(Number);
const roomArg = opt('room');
const room = roomArg ? Object.fromEntries(['w', 'd', 'h'].map((k, i) => [k, Number(roomArg.split(',')[i])])) : null;
if (room) for (const k of ['w', 'd', 'h']) if (!Number.isFinite(room[k])) room[k] = recipe.room[k];   // "--room 18,32" keeps the recipe's height
if (idArg === '' && !opt('place')) console.error(`place_scaffold: --id "" keeps the ids unprefixed and the place key is "${placeKey}"; say --place ${placeKey} --no-prefix instead`);

// 1. id prefix (empty = none: a place a story already names its objects in, e.g. the coffee pot's "lab")
const pre = prefixArg ? (prefixArg.endsWith('_') ? prefixArg : `${prefixArg}_`) : '';
const rename = (id) => `${pre}${id}`;
const objects = recipe.objects.map((o) => ({ ...o }));
const idMap = new Map(recipe.objects.map((o) => [o.id, rename(o.id)]));
const byOld = new Map(recipe.objects.map((o, i) => [o.id, objects[i]]));
for (const o of objects) {
  o.id = idMap.get(o.id);
  if (o.on && o.on !== 'wall' && o.on !== 'air') o.on = idMap.get(o.on) ?? o.on;
}
const landmark = idMap.get(recipe.landmark) ?? recipe.landmark;

// 2. room resize. Place-local coordinates: back wall at z = 0, x centred, z grows toward the camera. The shell stretches to the new w/d/h;
// every other object keeps its size AND its position (the action strip stays where the recipe put it, near the back wall), except
//   - things standing within SIDE_NEAR of a side wall (and whatever stands "on" them) move with that wall,
//   - ceiling fixtures (hung "on":"wall", y in the top tenth of the room) follow the ceiling in y,
// y of furniture, models and wall dressing never changes. Shrinking a room moves nothing else (see the header).
// ponytail: a recipe whose shell ids differ from SHELL needs its own tool.
const SHELL = new Set(['floor', 'back_wall', 'wall_left', 'wall_right', 'ceiling', 'baseboard', 'dado']);   // baseboard and dado are bands along the back wall: they only get wider
const SIDE_NEAR = 1.0;
if (room) {
  const R = recipe.room, interior = R.h > 0, dw = (room.w - R.w) / 2, sx = room.w / R.w, sz = room.d / R.d, sy = interior ? room.h / R.h : 1;
  const shift = new Map();   // old id -> x shift (a base's shift is its items')
  const xShift = (o) => {
    if (shift.has(o.id)) return shift.get(o.id);
    const base = o.on && byOld.get(o.on), x = o.p[0];
    const d = base ? xShift(base) : interior && Math.abs(x) > R.w / 2 - SIDE_NEAR ? Math.sign(x) * dw : 0;
    shift.set(o.id, d); return d;
  };
  for (const o of recipe.objects) xShift(o);
  recipe.objects.forEach((r, i) => {
    const o = objects[i], bare = r.id, isShell = SHELL.has(bare), hung = interior && r.on === 'wall' && r.p[1] > 0.9 * R.h;
    if (r.kind === 'ground') {   // floors and ground strips: size and centre scale with the room
      o.p = [r.p[0] * sx, r.p[1], r.p[2] * sz]; o.s = [r.s[0] * sx, r.s[1] * sz];
    } else if (isShell && interior) {
      const S = r.props.s, h = room.h, w = room.w, d = room.d;
      if (bare === 'back_wall') { o.p = [0, h / 2, r.p[2]]; o.props = { ...r.props, s: [w, h, S[2]] }; }
      else if (bare === 'wall_left' || bare === 'wall_right') { o.p = [Math.sign(r.p[0]) * w / 2, h / 2, d / 2]; o.props = { ...r.props, s: [S[0], h, d] }; }
      else if (bare === 'ceiling') { o.p = [0, h + (r.p[1] - R.h), d / 2]; o.props = { ...r.props, s: [w, S[1], d] }; }
      else if (bare === 'baseboard' || bare === 'dado') o.props = { ...r.props, s: [S[0] + (w - R.w), S[1], S[2]] };
    } else if (interior) {
      o.p = [r.p[0] + xShift(r), hung ? r.p[1] * sy : r.p[1], r.p[2]];
    } else o.p = [...r.p];   // exterior (no ceiling, h = 0): only the ground stretches, every object stays where the recipe put it
  });
}

if (room) { const rd = (a) => a.map((v) => Math.round(v * 1000) / 1000); for (const o of objects) { o.p = rd(o.p); if (o.s) o.s = rd(o.s); if (o.props?.s) o.props = { ...o.props, s: rd(o.props.s) }; } }   // 16 * (30 / 16) must be 30, not 30.000000000000004

if (room && recipe.room.h > 0) {   // a shrunk room: say what now lies outside it
  const out = objects.filter((o) => o.kind !== 'ground' && !o.id.endsWith('wall') && o.p && (Math.abs(o.p[0]) > room.w / 2 || o.p[2] > room.d)).map((o) => o.id);
  if (out.length) console.error(`place_scaffold: ${out.length} objects lie outside the ${room.w}x${room.d} room: ${out.slice(0, 8).join(', ')}${out.length > 8 ? ', ...' : ''}`);
}

// 3. layer: fill a default for any object a recipe left untagged (DRESS gate counts fg/mid/bg; "mid" is the least consequential default)
for (const o of objects) if (!o.layer) o.layer = 'mid';

const place = { origin: [ox, oz], kind: recipe.kind, landmark, objects };
if (recipe.stage) console.error(`place_scaffold: stage (world x,z): ${Object.entries(recipe.stage).map(([k, v]) => `${k} ${(ox + v[0]).toFixed(1)},${(oz + v[1]).toFixed(1)}`).join('; ')}`);

// 4. emit: --merge writes into an existing world.json's places, otherwise print {places:{<id>:...}}
const mergeFile = opt('merge');
let outFile = mergeFile ? path.resolve(mergeFile) : null;
let world;
if (mergeFile) {
  world = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, 'utf8')) : { places: {} };
  world.places ??= {};
  world.places[placeKey] = place;
  fs.writeFileSync(outFile, JSON.stringify(world, null, 1));
  console.log(`place_scaffold: wrote places[${JSON.stringify(placeKey)}] (${objects.length} objects) into ${outFile}`);
} else {
  world = { places: { [placeKey]: place } };
  console.log(JSON.stringify(world, null, 1));
}

// 5. --check: schema + catalog
if (flag('check')) {
  const schemaDir = path.join(here, '../templates/plan');
  const tmp = outFile ?? path.join('/tmp', `place_scaffold_${process.pid}.json`);
  if (!outFile) fs.writeFileSync(tmp, JSON.stringify(world));
  const py = `
import json, sys
from jsonschema import Draft202012Validator as V
v = V(json.load(open(sys.argv[1])))
errs = [".".join(map(str, e.absolute_path)) + ": " + e.message for e in v.iter_errors(json.load(open(sys.argv[2])))]
print(json.dumps(errs))`;
  let errs;
  try { errs = JSON.parse(execFileSync('python3', ['-c', py, path.join(schemaDir, 'world.schema.json'), tmp], { encoding: 'utf8' })); }
  finally { if (!outFile) fs.rmSync(tmp, { force: true }); }
  const catFile = path.join(kitDir, 'assets/catalog.json');
  const catIds = new Set((fs.existsSync(catFile) ? JSON.parse(fs.readFileSync(catFile, 'utf8')) : []).map((e) => e.id));
  for (const o of objects) if (o.kind === 'model' && !catIds.has(o.model)) errs.push(`places.${placeKey} object "${o.id}": model "${o.model}" is not in ${catFile}`);
  if (errs.length) { console.error(`place_scaffold --check: FAIL (${errs.length})`); for (const e of errs) console.error(` - ${e}`); process.exit(1); }
  console.log('place_scaffold --check: PASS');
}
