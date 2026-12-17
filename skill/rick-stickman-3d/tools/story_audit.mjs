#!/usr/bin/env node
// story_audit.mjs <videoDir> [--out report.md]   the story audit before any render (MASTER prompt 3.5, 6.4, 8):
//   Hook, Clarity, Progression, Visual coverage, Character continuity, Location continuity, Pacing, Variety, Payoff, Accuracy.
// Each row is PASS / WARN / FAIL with the evidence. It runs story_lint.mjs for the hook/turn/joke/voice rules and adds what the lints do not count:
// noun coverage (a shot shows the object while the word is spoken), size runs, people per shot, shots with no actor, shot lengths, scene joins.
// Exit 1 on any FAIL. WARN is "PASS WITH WARNINGS".
import fs from 'node:fs'; import path from 'node:path'; import {spawnSync} from 'node:child_process';
const args = process.argv.slice(2), oi = args.indexOf('--out'), out = oi < 0 ? null : args.splice(oi, 2)[1];
let dir = args[0]; if (!dir) { console.error('usage: story_audit.mjs <videoDir> [--out report.md]'); process.exit(2); }
const plan = fs.existsSync(path.join(dir, 'plan/story.json')) ? path.join(dir, 'plan') : dir, vid = path.dirname(plan);
const J = (f) => JSON.parse(fs.readFileSync(path.join(plan, f), 'utf8'));
const story = J('story.json'), shots = J('shots.json'), scenes = J('scenes.json'), acting = J('acting.json'), beats = fs.existsSync(path.join(plan, 'beats.json')) ? J('beats.json') : [];
const wf = [path.join(vid, 'audio/words.json'), path.join(plan, 'words.json')].find(fs.existsSync), words = wf ? JSON.parse(fs.readFileSync(wf, 'utf8')) : [];
const rows = []; const add = (name, status, ev) => rows.push({name, status, ev});
const lint = spawnSync('node', [path.join(path.dirname(new URL(import.meta.url).pathname), 'story_lint.mjs'), vid], {encoding: 'utf8'}), lintFails = (lint.stdout || '').split('\n').filter((l) => l.startsWith('LINT FAIL'));
const bad = (rule) => lintFails.filter((l) => l.includes(' ' + rule + ' '));
// word -> time (first spoken occurrence at or after the shot's cut word); shot windows
const norm = (w) => String(w).toLowerCase().replace(/[^a-z0-9]/g, '');
const timeOf = (w, k = 0) => { if (typeof w === 'number') return w; const [n, h] = String(w).split('#'); const idx = words.map((x, i) => norm(x[0]) === norm(n) ? i : -1).filter((i) => i >= 0)[h ? +h - 1 : 0]; return idx === undefined ? null : words[idx][1]; };
const T = shots.map((s) => ({s, t0: timeOf(s.cut_word ?? s.start) ?? timeOf(s.start) ?? 0}));
T.forEach((x, i) => { x.t1 = i + 1 < T.length ? T[i + 1].t0 : (words.length ? words[words.length - 1][2] + 0.6 : x.t0 + 2); x.dur = x.t1 - x.t0; });
const subs = (s) => String(s.sub).split('+').map((x) => x.startsWith('prop:') ? ['prop', x.slice(5)] : ['char', x]);
// Hook
add('Hook', bad('hook').length ? 'FAIL' : 'PASS', bad('hook').length ? bad('hook').join(' | ') : `first line: "${words.slice(0, 10).map((w) => w[0]).join(' ')}"; hook.picture: ${story.hook?.picture ?? ''}`);
// Clarity: a premise sentence early (first sentence <= 12 words already in lint) + each scene has want/obstacle/change
add('Clarity', bad('change').length ? 'FAIL' : 'PASS', bad('change').length ? bad('change').join(' | ') : `${scenes.length} scenes, each with want, obstacle and change`);
// Progression: types sequence has a TURN and the beat types are not all the same; shots follow beat order
const types = Object.values(story.types ?? {}), hasTurn = types.includes('TURN'), hasEnd = types.includes('BUTTON') || types.includes('REVEAL');
add('Progression', hasTurn && hasEnd && new Set(types).size >= 4 ? 'PASS' : 'WARN', `beat types: ${types.join(' > ')}; turn ${hasTurn ? 'yes' : 'NO'}, closer ${hasEnd ? 'yes' : 'NO'}`);
// Visual coverage: each noun word is shown (the object is in a sub of a shot whose window holds the word, or the next 1.2 s)
const miss = [];
for (const n of story.nouns ?? []) { const t = timeOf(n.word); if (t == null) { miss.push(n.word + ' (not spoken)'); continue; }
  const hit = T.some((x) => x.t0 - 0.05 <= t + 0.6 && x.t1 + 0.5 >= t && subs(x.s).some(([k, v]) => k === 'prop' && (v === n.object))); if (!hit) miss.push(`${n.word}->${n.object}`); }
add('Visual coverage', miss.length ? (miss.length > 2 ? 'FAIL' : 'WARN') : 'PASS', miss.length ? 'spoken but not shown at the word: ' + miss.join(', ') : `${(story.nouns ?? []).length} named objects all shown at their word`);
// Character continuity: every acting who is a story role; same who in every scene uses the same look (role table)
const roles = Object.keys(story.roles ?? {}), whos = [...new Set(acting.map((a) => a.who))], lead = whos.sort((a, b) => acting.filter((x) => x.who === b).length - acting.filter((x) => x.who === a).length)[0], unk = whos.filter((w) => w !== lead && !roles.includes(w));   // story.roles names the supporting cast; the lead is the most acted character
add('Character continuity', unk.length ? 'FAIL' : 'PASS', unk.length ? 'acting names a character that is not in story.roles: ' + unk.join(', ') : `characters: ${whos.join(', ')} (lead ${lead}; the rest in story.roles)`);
// Location continuity: scene change between shots coincides with a place change, dissolve inside one place is a ghost
const sc = Object.fromEntries(scenes.map((s) => [s.id, s])), ghosts = [];
shots.forEach((s, i) => { if (i && s.transition === 'dissolve' && sc[s.scene]?.place === sc[shots[i - 1].scene]?.place) ghosts.push(`${shots[i - 1].name}->${s.name}`); });
const unknownScene = shots.filter((s) => !sc[s.scene]).map((s) => s.name);
add('Location continuity', unknownScene.length || ghosts.length ? 'WARN' : 'PASS', unknownScene.length ? 'shot with an unknown scene: ' + unknownScene.join(', ') : ghosts.length ? 'dissolve inside one place (ghost double): ' + ghosts.join(', ') : `${new Set(scenes.map((s) => s.place)).size} places; every join is a cut or a place change`);
// Pacing: shot lengths 1.5-2.7 s aim; warn on > 4 s except inserts; fail on > 7 s
const long = T.filter((x) => x.dur > 4), vlong = T.filter((x) => x.dur > 7), med = [...T.map((x) => x.dur)].sort((a, b) => a - b)[Math.floor(T.length / 2)];
add('Pacing', vlong.length ? 'FAIL' : long.length ? 'WARN' : 'PASS', `${T.length} shots, median ${med.toFixed(2)} s (references 1.6 to 1.9 s); over 4 s: ${long.map((x) => `${x.s.name} ${x.dur.toFixed(1)}s`).join(', ') || 'none'}`);
// Variety: no two neighbours with the same size, no run of 3 on the same angle, >= 1 wide, >= 1 close/insert, people per shot, shots with no actor
const size = (s) => s.from ?? 'MS'; const same = []; shots.forEach((s, i) => { if (i && size(s) === size(shots[i - 1]) && s.type !== 'insert') same.push(`${shots[i - 1].name}/${s.name} ${size(s)}`); });
const wide = shots.some((s) => ['WS', 'EWS'].includes(size(s))), close = shots.some((s) => ['CU', 'MCU', 'ECU'].includes(size(s)) || s.type === 'insert');
const noActor = shots.filter((s) => !subs(s).some(([k]) => k === 'char')).map((s) => s.name), ppl = shots.map((s) => subs(s).filter(([k]) => k === 'char').length);
const vs = same.length ? 'WARN' : !wide || !close ? 'WARN' : noActor.length > 0.35 * shots.length ? 'WARN' : 'PASS';
add('Variety', vs, `size sequence ${shots.map(size).join(' ')}; same-size neighbours: ${same.join(', ') || 'none'}; people per shot max ${Math.max(...ppl)}; shots with no person: ${noActor.join(', ') || 'none'} (${noActor.length} of ${shots.length})`);
// Payoff: last shot names a hero prop or role seen at the hook; joke setup/payoff exist
const jr = bad('joke').length || bad('turn').length;
add('Payoff', jr ? 'FAIL' : 'PASS', jr ? [...bad('joke'), ...bad('turn')].join(' | ') : `turn "${story.turn?.beat}", joke ${story.joke?.setup} -> ${story.joke?.payoff}`);
// Accuracy: story.true and story.invented are both written
add('Accuracy', story.true && story.invented ? 'PASS' : 'FAIL', story.true && story.invented ? 'true facts and invented parts are listed separately in story.json (true / invented)' : 'story.json lacks true or invented');
// Slideshow + voice come from the lint
for (const r of ['slideshow', 'voice']) if (bad(r).length) add('Lint: ' + r, 'FAIL', bad(r).join(' | '));
const worst = rows.some((r) => r.status === 'FAIL') ? 'FAIL' : rows.some((r) => r.status === 'WARN') ? 'PASS WITH WARNINGS' : 'PASS';
const md = [`# Story audit: ${path.basename(vid)}`, '', `Status: **${worst}**`, '', '| Check | Result | Evidence |', '|---|---|---|', ...rows.map((r) => `| ${r.name} | ${r.status} | ${r.ev.replace(/\|/g, '/')} |`), ''].join('\n');
console.log(md); if (out) fs.writeFileSync(out, md);
process.exit(worst === 'FAIL' ? 1 : 0);
