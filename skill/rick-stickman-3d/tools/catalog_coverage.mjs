#!/usr/bin/env node
// catalog_coverage.mjs <planDir> --kit <kitDir>
// One line per story noun: the noun, the world object it points at, and the catalog model(s) that cover it or "NO ASSET". A report: exit 0.
// A noun is covered by its object when that is a catalog model, else by catalog entries listing the noun word (or the kit name) in nouns.
import fs from 'node:fs';
import path from 'node:path';
const args = process.argv.slice(2);
const i = args.indexOf('--kit'), kit = i < 0 ? null : args.splice(i, 2)[1];
let dir = args[0];
if (!dir || !kit) { console.error('usage: catalog_coverage.mjs <planDir> --kit <kitDir>'); process.exit(2); }
if (fs.existsSync(path.join(dir, 'plan/story.json'))) dir = path.join(dir, 'plan');
const J = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const story = J(path.join(dir, 'story.json')), places = J(path.join(dir, 'world.json')).places;
const cat = J(path.join(kit, 'assets/catalog.json'));
const objs = {}; for (const pl of Object.values(places)) for (const o of pl.objects ?? []) objs[o.id] ??= o;
for (const n of story.nouns ?? []) {
  const o = objs[n.object], w = String(n.word).split('#')[0].toLowerCase(), what = !o ? 'missing' : o.kind === 'model' ? `model ${o.model}` : `${o.kind} ${o.kit ?? ''}`.trim();
  const ids = o?.kind === 'model' ? (cat.some(e => e.id === o.model) ? [o.model] : [])
    : cat.filter(e => (e.nouns ?? []).some(x => x === w || x === w.replace(/e?s$/, '') || x === (o?.kit ?? '').toLowerCase())).map(e => e.id);
  console.log(`${n.word.padEnd(10)} -> ${n.object.padEnd(12)} (${what.padEnd(14)}) ${ids.length ? ids.join(', ') : 'NO ASSET'}`);
}
