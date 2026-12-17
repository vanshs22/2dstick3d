// SPEC EXPORT: the engine's own camera and staging, frame by frame, as JSON, so another renderer (Blender) gets identical cameras.
//   VIDEO=<id> OUT=<file.json> npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/spec_export.ts
// Units: kit units, 1 u = 1/RS m (RS 0.6). y is up. Writes shots (name, start/end s), cams per frame (p, l, fov deg, roll), people per frame, held props, place per frame, words.
import * as fs from 'fs';
import * as ST from '@story/stage';
import {SHOT_REAL, WORDS} from '@story/timeline';
import {span, oldF, TOTAL} from '../core/clock';
import {camAt} from '../camera/camera';
import {RS} from '../camera/direct';
import {heroH} from '../set/hero';
import {PH_H} from '../set/ph_dims';
import {SK} from '../chars/charparts';
const r3 = (n: number) => Math.round(n * 1000) / 1000, v3 = (v: {x: number; y: number; z: number}) => [r3(v.x), r3(v.y), r3(v.z)];
const W = (ST as any).WORLD, PL = (ST as any).PLACE_AT as (f: number) => string, HELD = (ST as any).HELD as ((f: number) => any) | undefined;
// resolved model height in kit units (what <Mdl h> gets): hero heads, else h metres * RS, else the model's real height * RS
const WW = JSON.parse(JSON.stringify(W)); for (const pl of Object.values<any>(WW.places)) for (const o of pl.objects) if (o.kind === 'model') o.hkit = o.hero !== undefined ? heroH(o.model, o.hero) : o.h !== undefined ? o.h * RS : (PH_H[o.model] ?? 1) * RS;
const shots = Object.keys(SHOT_REAL).sort((a, b) => SHOT_REAL[a] - SHOT_REAL[b]).map((n) => ({name: n, span: span(n)}));
const frames: any[] = [];
for (let fr = 0; fr < TOTAL; fr++) {
  const rt = fr / 30, f = oldF(rt), c = camAt(rt), st = ST.stage(f);
  frames.push({fr, shot: c.shot, place: PL ? PL(f) : '', cam: {p: v3(c.p), l: v3(c.l), fov: r3(c.fov), roll: r3(c.roll), fd: r3(c.fd)},
    people: st.people.map((p: any) => ({who: p.who, p: p.p.map(r3), act: p.act, expr: p.expr, dir: p.dir, view: p.view, look: p.look, talk: !!p.talk, lf: p.lf, seed: p.seed, sit: p.sit, reach: p.reach ? {p: p.reach.p.map(r3), k: p.reach.k, hand: p.reach.hand} : undefined})),
    held: HELD ? JSON.parse(JSON.stringify(HELD(f))) : undefined});
}
fs.writeFileSync(process.env.OUT || '/tmp/film_spec.json', JSON.stringify({video: process.env.VIDEO, fps: 30, total: TOTAL, RS, shots, words: WORDS, world: WW, SK, frames}));
console.log('spec_export: ' + frames.length + ' frames, ' + shots.length + ' shots');
