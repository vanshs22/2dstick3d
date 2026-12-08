// DIRECTION SHEET: what the film does, frame by frame, read back from the real camera and stage (not from the plan's intent).
// Run: tools/direction.sh <video>  ->  src/videos/<v>/review/DIRECTION.md
// Per shot: the words said; the camera's segments (PUSH IN / PULL OUT / TRACK / CRANE / HOLD) with start, end, distance, lens
// and height; and every change of every character on screen (act, face, gaze target, sit, reach, hands) at the frame it happens.
// It exists so every second of the film is decided and readable before a render: a sitter facing the wrong way, a dead stretch
// with nobody moving, a push that never lands, all show up here as text.
import * as ST from '@story/stage';
import {SHOT_REAL, WORDS_REAL, END_REAL} from '@story/timeline';
import {camAt, oldF} from '../camera/camera';
import {camSegs} from './camsegs';
import {propsOf} from '../plan/plan';
import type {WorldPlan} from '../set/world';

const W = (ST as any).WORLD as WorldPlan | undefined, PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined;
const box = W ? propsOf(W) : {};
const f1 = (x: number) => x.toFixed(1), f2 = (x: number) => x.toFixed(2);
const cuts = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]);
/** name a gaze point: a person (nearest head) or a world object of the place, else 'off' */
function gazeName(g: any, f: number, me: string): string {
  if (!g) return 'none'; if (g === 'cam') return 'CAMERA';
  let best = 'off', bd = 0.45;
  for (const q of ST.stage(f).people) if (q.who !== me) { const d = Math.hypot(q.p[0] - g[0], q.p[2] - g[2]); if (d < bd) { bd = d; best = q.who; } }
  const pid = PL ? PL(f) : undefined;
  if (best === 'off' && W && pid) for (const o of W.places[pid].objects) { const b = box[o.id]; if (!b) continue;
    const d = Math.hypot(b[0][0] - g[0], b[0][1] - g[1], b[0][2] - g[2]); if (d < bd + 0.3) { bd = d - 0.3; best = o.id; } }
  return best;
}
const HELD = (ST as any).HELD as ((f: number) => Record<string, number[]>) | undefined;
/** the object a person carries at f: a HELD object that moves with them (lift, carry, set down) */
function carrying(q: any, f: number): string { if (!HELD) return ''; const a = HELD(f), b = HELD(f + 4);
  for (const id of Object.keys(a)) if (JSON.stringify(a[id]) !== JSON.stringify(b[id]) || /carry/.test(q.act ?? '')) return id; return ''; }
const desc = (q: any, f: number) => ({
  act: (q.act ?? 'idle') + (q.view === 'side' ? ` (side, facing ${q.dir === -1 ? 'left' : 'right'})` : ''),
  face: q.expr ?? 'neutral', gaze: gazeName(q.gaze, f, q.who),
  body: q.sit ? `seated on ${q.sit.id ?? 'seat'}${(q.sit.k ?? 1) < 1 ? ' (sitting down)' : ''}` : 'standing',
  hands: carrying(q, f) ? `carrying ${carrying(q, f)}` : q.reach ? `${q.reach.hand ?? 'R'} hand reaches${(q.reach.k ?? 1) < 1 ? ' (moving)' : ''}` : q.hold ? 'holding' : 'free',
  talk: q.talk ? 'talking' : '',
});
const out: string[] = ['# Direction sheet (read back from the camera and stage; regenerate with tools/direction.sh)', ''];
for (let i = 0; i < cuts.length; i++) {
  const [name, a] = cuts[i], b = i + 1 < cuts.length ? cuts[i + 1][1] : END_REAL, fa = Math.round(a * 30), fb = Math.round(b * 30);
  const said = (WORDS_REAL as any[]).filter((w) => w[1] >= a - 0.01 && w[1] < b - 0.01).map((w) => w[0]).join(' ');
  const c0 = camAt(fa / 30);
  out.push(`## ${name}  ${f2(a)}-${f2(b)} s (${f1(b - a)} s)  place: ${PL ? PL(oldF(fa / 30)) : '?'}`, `Words: "${said}"`, '', 'Camera:');
  const S = camSegs(fa, fb);
  for (const s of S) out.push(`- ${f2(s.t0)}-${f2(s.t1)} s  ${s.k.padEnd(10)} dist ${f2(s.d0)}->${f2(s.d1)}  lens ${f1(s.fov0)}->${f1(s.fov1)} deg  height ${f2(s.y0)}->${f2(s.y1)}`);
  // characters: state at the cut, then every change
  out.push('', 'Characters:');
  let last: Record<string, any> = {};
  for (let fr = fa; fr < fb; fr++) {
    const f = oldF(fr / 30);
    for (const q of ST.stage(f).people) {
      const d = desc(q, f), was = last[q.who];
      if (!was) out.push(`- ${f2(fr / 30)} s  ${q.who}: ${d.act}; face ${d.face}; looks at ${d.gaze}; ${d.body}; hands ${d.hands}${d.talk ? '; ' + d.talk : ''}`);
      else { const ch = (Object.keys(d) as (keyof typeof d)[]).filter((k) => d[k] !== was[k]).map((k) => `${k} -> ${d[k] || 'quiet'}`);
        if (ch.length) out.push(`- ${f2(fr / 30)} s  ${q.who}: ${ch.join('; ')}`); }
      last[q.who] = d;
    }
  }
  if (!Object.keys(last).length) out.push('- nobody on stage (insert or card)');
  out.push('');
}
console.log(out.join('\n'));
