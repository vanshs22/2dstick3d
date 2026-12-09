#!/usr/bin/env node
// place_scaffold.mjs <recipe> --id <placeId> --origin x,z [--room w,d,h] [--kit K] [--merge world.json] [--check]
// Turns a kit recipe (src/engine/kits/recipes/<recipe>.json: REALISM_PLAN.md 3.4/3b.5 "place recipes") into a world.json place:
// prefixes every object id (and its "on") with <placeId>_ (empty --id = no prefix, for a place whose ids a story already names),
// sets the place origin, and (with --room) rescales the shell (floor/walls/ceiling) to a new size while furniture keeps its size.
// --merge <world.json> writes places.<id> into that file (replacing it if present); without --merge it prints {places:{<id>:...}}.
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
  console.error('usage: place_scaffold.mjs <recipe> --id <placeId> --origin x,z [--room w,d,h] [--kit K] [--merge world.json] [--check]');
  process.exit(2);
}
const here = path.dirname(fileURLToPath(import.meta.url));
const kitDir = path.resolve(opt('kit', path.join(here, '../../../experimental/mromi_style/kit')));
const recipeFile = path.join(kitDir, 'src/engine/kits/recipes', `${recipeName}.json`);
if (!fs.existsSync(recipeFile)) { console.error(`place_scaffold: no recipe "${recipeName}" at ${recipeFile}`); process.exit(2); }
const recipe = JSON.parse(fs.readFileSync(recipeFile, 'utf8'));

const placeId = opt('id', recipeName);
const [ox, oz] = (opt('origin', '0,0')).split(',').map(Number);
const roomArg = opt('room');
const room = roomArg ? Object.fromEntries(['w', 'd', 'h'].map((k, i) => [k, Number(roomArg.split(',')[i])])) : null;

// 1. id prefix (empty placeId = no prefix: a place a story already names its objects in, e.g. the coffee pot's "lab")
const pre = placeId ? `${placeId}_` : '';
const rename = (id) => `${pre}${id}`;
const objects = recipe.objects.map((o) => ({ ...o }));
const idMap = new Map(recipe.objects.map((o) => [o.id, rename(o.id)]));
for (const o of objects) {
  o.id = idMap.get(o.id);
  if (o.on && o.on !== 'wall' && o.on !== 'air') o.on = idMap.get(o.on) ?? o.on;
}
const landmark = idMap.get(recipe.landmark) ?? recipe.landmark;

// 2. room rescale: the shell (ground objects, and the Bx ids a recipe names back_wall/wall_left/wall_right/ceiling) stretches to
// the new w/d/h; every other object (furniture, models, window, door...) only moves with the shell, keeping its own size (props.s
// or h untouched). ponytail: no per-recipe custom shell list, just this fixed id set - a recipe with other wall ids needs its own tool.
const SHELL_BX = new Set(['back_wall', 'wall_left', 'wall_right', 'ceiling']);
let sx = 1, sy = 1, sz = 1;
if (room) {
  sx = room.w / recipe.room.w;
  sz = room.d / recipe.room.d;
  sy = recipe.room.h > 0 && room.h != null ? room.h / recipe.room.h : 1;
  for (const o of objects) {
    const bare = o.id.slice(pre.length);
    // y scales only for the shell and things hung on it: a desk stays 0.75 high and a lamp stays on its desk when the room is stretched
    const hung = o.kind === 'ground' || o.on === 'wall' || (o.kind === 'kit' && o.kit === 'Bx' && SHELL_BX.has(bare));
    o.p = [o.p[0] * sx, hung ? o.p[1] * sy : o.p[1], o.p[2] * sz];
    if (o.kind === 'ground') o.s = [o.s[0] * sx, o.s[1] * sz];
    else if (o.kind === 'kit' && o.kit === 'Bx' && SHELL_BX.has(bare)) o.props = { ...o.props, s: [o.props.s[0] * sx, o.props.s[1] * sy, o.props.s[2] * sz] };
  }
}

// 3. layer: fill a default for any object a recipe left untagged (DRESS gate counts fg/mid/bg; "mid" is the least consequential default)
for (const o of objects) if (!o.layer) o.layer = 'mid';

const place = { origin: [ox, oz], kind: recipe.kind, landmark, objects };

// 4. emit: --merge writes into an existing world.json's places, otherwise print {places:{<id>:...}}
const mergeFile = opt('merge');
let outFile = mergeFile ? path.resolve(mergeFile) : null;
let world;
if (mergeFile) {
  world = fs.existsSync(outFile) ? JSON.parse(fs.readFileSync(outFile, 'utf8')) : { places: {} };
  world.places ??= {};
  world.places[placeId] = place;
  fs.writeFileSync(outFile, JSON.stringify(world, null, 1));
  console.log(`place_scaffold: wrote places[${JSON.stringify(placeId)}] (${objects.length} objects) into ${outFile}`);
} else {
  world = { places: { [placeId]: place } };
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
  for (const o of objects) if (o.kind === 'model' && !catIds.has(o.model)) errs.push(`places.${placeId} object "${o.id}": model "${o.model}" is not in ${catFile}`);
  if (errs.length) { console.error(`place_scaffold --check: FAIL (${errs.length})`); for (const e of errs) console.error(` - ${e}`); process.exit(1); }
  console.log('place_scaffold --check: PASS');
}
