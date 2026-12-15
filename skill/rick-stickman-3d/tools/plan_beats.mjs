#!/usr/bin/env node
// plan_beats.mjs <videoDir> [--kit <kitDir>]                 write <videoDir>/review/BEATS.md: the whole film, sentence by sentence, as the plan will draw it
// plan_beats.mjs --init <videoDir> [--write|--print]         a beats.json SKELETON from the sentences (fill every field BEFORE the plan files; see DIRECTION_CHECKLIST.md)
// plan_beats.mjs --derive <videoDir> [--write|--print]       beats.json derived from the plan as it is now (for old videos and tests; edit the `show` and `link.why`)
// beats.json = the written storyboard, one beat per sentence:
//   {"show": "what the picture is, in words", "subjects": [ids on screen], "action": [acts or "none"], "face": [expressions or "none"], "camera": "<move>|static", "link": {"kind": "...", "why": "..."}}
// plan_lint rule `beats` checks the plan does what the beats say. BEATS.md is what you read before every render: every word, the picture under it, and what changes at each cut.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadPlan, arr, norm, SIZES, fmt } from './lib/planctx.mjs';

const args = process.argv.slice(2);
const flag = k => { const i = args.indexOf(k); return i >= 0 && !!args.splice(i, 1); };
const opt = (k, d) => { const i = args.indexOf(k); return i < 0 ? d : args.splice(i, 2)[1]; };
const here = path.dirname(fileURLToPath(import.meta.url));
const kit = opt('--kit', path.resolve(here, '../../../experimental/mromi_style/kit'));
const INIT = flag('--init'), DERIVE = flag('--derive'), WRITE = flag('--write'), PRINT = flag('--print');
const vdir = args[0];
if (!vdir) { console.error('usage: plan_beats.mjs [--init|--derive] <videoDir> [--write|--print] [--kit <kitDir>]'); process.exit(2); }
const C = loadPlan(vdir, kit);
const { sentences, spans, shots, acting, resolve, cast, subIds, placeAt, shotAt, posAt, faceAt, poseAt, gazeAt, keysOf, allObjs, subjectPts, active, waived, story } = C;
if (!sentences.length) { console.error(`no audio/sentences.json next to ${vdir}/plan: run new_video.sh first`); process.exit(2); }
const span = n => [sentences[n][0], sentences[n + 1]?.[0] ?? C.length];
const people = s => subIds(s).filter(id => cast.has(id));
const out = [];

if (INIT || DERIVE) {
  const B = sentences.map(([t0, text], n) => {
    if (INIT) return { sentence: text, show: 'TODO what the picture is', subjects: [], action: ['none'], face: ['none'], camera: 'static', link: { kind: 'none', why: 'TODO how this picture hands over to the next' } };
    const [a, b] = span(n), on = spans.filter(x => x.a < b - 0.05 && x.b > a + 0.05);
    const subjects = [...new Set(on.flatMap(x => subIds(x.s)))];
    const ppl = subjects.filter(id => cast.has(id));
    const acts = [...new Set(ppl.flatMap(w => keysOf(w, 'pose').filter(k => k.t < b && k.t >= a - 0.3 || poseAt(w, a) === k.v && k.t < b).map(k => k.v)).filter(v => !['idle', 'talk', 'present'].includes(v)))];
    const faces = [...new Set(ppl.map(w => faceAt(w, a)).filter(Boolean))];
    const nx = spans.find(x => x.a >= b - 0.05), cur = on.at(-1);
    const link = !nx ? { kind: 'none', why: 'the last picture' } : nx.s.scene !== cur?.s.scene ? { kind: 'place', why: `cuts from ${cur?.s.scene} to ${nx.s.scene} (derived: edit)` } : { kind: 'match', why: `stays in ${cur?.s.scene} with ${subIds(nx.s).join('+')} (derived: edit)` };
    return { sentence: text, show: `${on.map(x => x.s.name).join(' > ')}: ${on.map(x => x.s.why).join(' / ')}`.slice(0, 240), subjects, action: acts.length ? acts : ['none'], face: faces.length ? faces.slice(0, 2) : ['none'], camera: on[0]?.s.move ?? 'static', link };
  });
  const json = JSON.stringify(B, null, 1);
  if (PRINT) process.stdout.write(json + '\n');
  if (WRITE || !PRINT) { const f = path.join(C.planDir, 'beats.json'); fs.writeFileSync(f, json + '\n'); console.error(`wrote ${f} (${B.length} beats)`); }
  process.exit(0);
}

// ---- BEATS.md
const lex = fs.existsSync(path.join(here, '../references/lexicon.json')) ? JSON.parse(fs.readFileSync(path.join(here, '../references/lexicon.json'), 'utf8')) : [];
const sz = s => `${s.from}${s.to && s.to !== s.from ? '>' + s.to : ''}`;
const flags = [];
out.push(`# BEATS: ${path.basename(path.resolve(vdir))}  (${C.length.toFixed(1)} s, ${words().length} words, ${shots.length} shots)\n`);
function words() { return C.words; }
// shot list
out.push('## Shot list\n', '| shot | in | out | s | size | move | angle / side | lens | scene (place) | subject | cut in |', '|---|---|---|---|---|---|---|---|---|---|---|');
spans.forEach(x => { const s = x.s;
  out.push(`| ${s.name} | ${fmt(x.a)} | ${fmt(x.b)} | ${(x.b - x.a).toFixed(1)} | ${sz(s)} | ${s.move ?? '-'} ${s.curve ?? ''} | ${s.angle ?? '-'} / ${s.side ?? 0} | ${s.focal ?? s.lens ?? '-'}mm f${s.fstop ?? 8}${s.focus ? ' focus ' + s.focus : ''}${s.pull ? ' pull>' + s.pull.to : ''} | ${s.scene} (${placeAt(x.a + 0.05)}) | ${s.sub} | ${s.transition ?? story.joins ?? 'dissolve4'} |`); });
out.push('');
// events per second: what changes on screen
const ev = [];
spans.forEach(x => ev.push([x.a, `cut ${x.s.name}`]));
for (const who of cast) for (const k of ['pose', 'faces', 'gaze', 'blocking']) keysOf(who, k).forEach(e => ev.push([e.t, `${who} ${k}:${Array.isArray(e.v) ? 'move' : e.v}`]));
allObjs.forEach(o => { if (o.kit === 'Burst') ev.push([o.props?.at ?? 0, `${o.id} burst`]); if (o.vis) o.vis.forEach(([a]) => ev.push([a, `${o.id} appears`])); if (o.path) o.path.forEach(p => ev.push([p[0], `${o.id} moves`])); });
ev.sort((p, q) => p[0] - q[0]);
const gaps = []; let prev = 0;
for (const [t] of [...ev.filter(e => e[0] >= 0 && e[0] <= C.length), [C.length]]) { if (t - prev > 1.2) gaps.push([prev, t]); prev = Math.max(prev, t); }
out.push(`## Sentences\n`);
sentences.forEach(([t0, text], n) => {
  const [a, b] = span(n), on = spans.filter(x => x.a < b - 0.05 && x.b > a + 0.05), beat = arr(C.beats)[n];
  out.push(`### ${n + 1}. ${fmt(a)}-${fmt(b)} s  "${text}"`);
  if (beat) out.push(`- BEAT show: ${beat.show}`, `- BEAT subjects: ${arr(beat.subjects).join(', ') || '-'}; action ${arr(beat.action).join('/')}; face ${arr(beat.face).join('/')}; camera ${beat.camera}; link ${beat.link?.kind}: ${beat.link?.why}`);
  else out.push('- BEAT: none written (beats.json)');
  on.forEach(x => { const s = x.s, t = Math.max(a, x.a) + 0.1;
    out.push(`- SHOT ${s.name} (${fmt(x.a)}-${fmt(x.b)}): ${sz(s)} ${s.move ?? ''} ${s.angle ?? ''} on ${s.sub}. ${s.why}`);
    for (const w of people(s)) { const q = posAt(w, t); out.push(`  - ${w}${q ? ` at [${q.p.join(', ')}]` : ' (no position)'}: pose ${poseAt(w, t)}, face ${faceAt(w, t)}${keysOf(w, 'faces').some(k => k.t > t && k.t < x.b) ? ' > ' + keysOf(w, 'faces').filter(k => k.t > t && k.t < x.b).map(k => k.v).join(' > ') : ''}, looks at ${gazeAt(w, t)}`); }
    const pts = subjectPts(s, t), pl = placeAt(t);
    const near = allObjs.filter(o => o.pid === pl && o.p && pts.some(([px, pz]) => Math.hypot(px - o.p[0], pz - o.p[2]) <= 2.6) && !['ground', 'Bx'].includes(o.kind === 'kit' ? o.kit : o.kind) && !/^(garden_land|garden_dirt|garden_paving)/.test(o.id)).map(o => o.id + (active(o, t) ? '' : '(off)'));
    out.push(`  - near the subject (<= 2.6 m): ${near.slice(0, 16).join(', ') || 'NOTHING (an empty frame)'}${near.length > 16 ? ` +${near.length - 16}` : ''}`);
    if (!near.length) flags.push(`${s.name}: nothing within 2.6 m of the subject`); });
  const seenW = new Set();
  C.words.filter(w => w[1] >= a - 0.01 && w[1] < b).forEach(([w, t]) => { const e = lex.find(l => l.words.includes(norm(w))); if (e && !seenW.has(e.words[0])) { seenW.add(e.words[0]); const sp = shotAt(t); out.push(`- WORD "${norm(w)}" ${fmt(t)} s must show ${e.show} -> on screen: ${sp?.s.name}`); } });
  const nx = spans.find(x => x.a >= b - 0.05), last = on.at(-1);
  if (nx && last) { const d = SIZES.indexOf(nx.s.from) - SIZES.indexOf(last.s.to ?? last.s.from);
    out.push(`- CUT to ${nx.s.name} at ${fmt(nx.a)}: ${last.s.to ?? last.s.from} -> ${nx.s.from} (${d === 0 ? 'same size' : d > 0 ? d + ' steps wider' : -d + ' steps closer'}), ${last.s.scene === nx.s.scene ? 'same scene' : last.s.scene + ' -> ' + nx.s.scene}, ${(last.s.transition ?? story.joins ?? 'dissolve4')} / ${nx.s.transition ?? story.joins ?? 'dissolve4'}`); }
  out.push('');
});
out.push('## Quiet stretches (nothing on screen changes for more than 1.2 s: a cut, a pose, a face, a look, a step, a burst, an appearing prop)\n');
out.push(gaps.length ? gaps.map(([p, q]) => `- ${fmt(p)}-${fmt(q)} s (${(q - p).toFixed(1)} s)`).join('\n') : '- none');
if (gaps.length) flags.push(`${gaps.length} quiet stretch${gaps.length > 1 ? 'es' : ''} over 1.2 s`);
out.push('', '## Flags\n', flags.length ? flags.map(f => `- ${f}`).join('\n') : '- none');
const dir = path.join(C.planDir, '..', 'review'); fs.mkdirSync(dir, { recursive: true });
fs.writeFileSync(path.join(dir, 'BEATS.md'), out.join('\n') + '\n');
console.log(`wrote ${path.join(dir, 'BEATS.md')}: ${sentences.length} sentences, ${spans.length} shots, ${gaps.length} quiet stretches, ${flags.length} flags`);
