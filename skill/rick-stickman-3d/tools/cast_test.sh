#!/usr/bin/env bash
# Asserts the casting rules (kit src/engine/chars/castparts.ts): same id -> same person; setting one body field leaves the others alone;
# the skin dial goes light -> dark; every outfit of every era resolves; every body value stays in its range.
set -eu
here="$(cd "$(dirname "$0")" && pwd)"; KIT="${KIT:-$here/../../../experimental/mromi_style/kit}"; cd "$KIT"
f="$KIT/.cast_test.ts"; trap 'rm -f "$f"' EXIT
cat > "$f" <<'TS'
import {resolveCast, skinTone, ERAS, HAIR12, BODY_RANGE} from './src/engine/chars/castparts';
import assert from 'node:assert';
const base = {look: {skin: '#f2d6bd', hair: '#222', hairStyle: 'part', outfit: 'suit', main: '#fff', second: '#fff', accent: '#f00', scale: 1}, shape: {w: 1, h: 1, jaw: 0, sq: 2, sk: 0, lean: 0, tilt: 0}};
const a = resolveCast('goldman', base, {era: 'today'}), b = resolveCast('goldman', base, {era: 'today'});
assert.deepStrictEqual(a, b, 'same id, same person');
assert.notDeepStrictEqual(a.look, resolveCast('woman', base, {era: 'today'}).look, 'another id, another person');
const c = resolveCast('goldman', base, {era: 'today', outfit: a.look.outfit && undefined, body: {height: 1.1}});
assert.strictEqual(c.look.scale, 1.1); assert.strictEqual(c.look.wide, a.look.wide); assert.strictEqual(c.look.nose, a.look.nose); assert.strictEqual(c.look.hairStyle, a.look.hairStyle);
const lum = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)).reduce((s, v) => s + v, 0);
for (let t = 0; t < 1; t += 0.05) assert(lum(skinTone(t)) >= lum(skinTone(t + 0.05)), 'skin gets darker');
assert.strictEqual(resolveCast('x', base, {body: {height: 9, skin: -3}}).look.scale, BODY_RANGE.height[1]);
assert.strictEqual(resolveCast('x', base, {body: {height: 0.9}}).look.hairStyle, 'part', 'body only: the preset keeps what is not named');
let n = 0;
for (const [era, E] of Object.entries(ERAS) as [string, any][]) for (const [name, O] of Object.entries(E.outfits) as [string, any][]) {
  const r = resolveCast('man', base, {era: era as any, outfit: name}); n++;
  assert(HAIR12.includes(r.look.hairStyle), `${era}/${name} hair`); assert(r.look.layers.length > 0, `${era}/${name} layers`); assert(['suit', 'vest', 'overalls', 'dress', 'kid'].includes(O.shape), `${era}/${name} shape`);
}
assert.throws(() => resolveCast('x', base, {era: 'today', outfit: 'nope'}));
console.log(`CAST TEST PASS (${n} outfits)`);
TS
npx tsx "$f"
