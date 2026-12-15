#!/usr/bin/env node
// story_lint.mjs <planDir|videoDir> [--words <words.json>]   REALISM_PLAN.md sections 6.1-6.4. Exit 1 on any failure.
// Reads story.json (hook {picture,line}, turn {beat}, joke {setup,payoff} = shot names), scenes.json (want, obstacle, change),
// shots.json, acting.json and the voice words ([[word,start,end],...]; audio/words.json). Rules:
//   hook      hook.picture non-empty; first shot has a moving subject in its first 1.5 s (a person of its `sub` whose acting `pose`
//             is not idle/sit_* before 1.5 s, or a camera `move` on the shot) and an object in frame (a non-person `sub` part, its `fg`,
//             or an object held in the first 1.5 s); first sentence <= 12 words, no year and no capitalised name in its first 3 words
//   turn      a beat typed TURN; story.turn.beat names it; story.hook.line non-empty (the line whose expectation the turn reverses)
//   joke      story.joke.setup and .payoff are shot names; their cuts are >= 4 s apart
//   slideshow a shot is literal when its `sub` is only objects, all of them nouns spoken during that shot; > 40 % literal or 3 in a row fails
//   change    every scene has non-empty want, obstacle, change
//   voice     the spoken text (master-animated-shorts section 4): no filler or call-to-action phrase ("did you know", "in this video", "dive in", "fascinating", "subscribe",
//             "like and", "comment below"), no sentence over 26 words, the last sentence under 15 words
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (k) => { const i = args.indexOf(k); return i < 0 ? undefined : args.splice(i, 2)[1]; };
const wordsArg = opt('--words');
let planDir = args[0];
if (!planDir) { console.error('usage: story_lint.mjs <planDir> [--words <words.json>]'); process.exit(2); }
if (fs.existsSync(path.join(planDir, 'plan/story.json'))) planDir = path.join(planDir, 'plan');

const fails = [];
const fail = (rule, file, msg) => fails.push(`LINT FAIL ${rule} ${file}: ${msg}`);
const read = (f) => { try { return JSON.parse(fs.readFileSync(path.join(planDir, f), 'utf8')); } catch (e) { fail('schema', f, `cannot read: ${e.message.split('\n')[0]}`); return null; } };
const story = read('story.json'), shots = read('shots.json'), acting = read('acting.json') ?? [], scenes = read('scenes.json');
const wordsFile = wordsArg ?? [path.join(planDir, 'words.json'), path.join(planDir, '..', 'audio', 'words.json')].find(fs.existsSync);
const words = wordsFile ? JSON.parse(fs.readFileSync(wordsFile, 'utf8')) : [];
const done = () => { fails.forEach((l) => console.log(l)); console.log(fails.length ? `STORY LINT: FAIL (${fails.length})` : 'STORY LINT: PASS'); process.exit(fails.length ? 1 : 0); };
if (!story || !shots || !scenes) done();
if (story.kind === 'lookbook') { console.log('STORY LINT: PASS (lookbook)'); process.exit(0); }
if (!words.length) { fail('ref', 'words.json', 'no voice words (pass --words)'); done(); }

const norm = (s) => String(s).toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const resolve = (ref) => typeof ref === 'number' ? ref : words.filter((x) => norm(x[0]) === norm(ref.split('#')[0]))[(Number(ref.split('#')[1]) || 1) - 1]?.[1] ?? null;
const WHO = new Set(['goldman', 'woman', 'grandma', 'youngman', 'youngwoman', 'shopper', 'shopper2', 'kid', 'magee', 'preacher', 'rancher', 'cop']);
const parts = (sub) => String(sub).split('+').map((p) => p.replace(/^(who|arms|prop|hand):/, '')).filter((p) => !p.startsWith('pos:'));
const text = (v) => typeof v === 'string' && v.trim() !== '';

const T = shots.map((s) => ({ ...s, t: resolve(s.cut_word ?? s.start) })).sort((a, b) => a.t - b.t);
T.forEach((s, i) => { s.end = T[i + 1]?.t ?? Infinity; });
const first = T[0];

// ---- hook
if (!text(story.hook?.picture)) fail('hook', 'story.json', 'hook.picture is empty (one sentence: what is visibly odd in the first 1.5 s)');
const sentence = []; for (const w of words) { sentence.push(w[0]); if (/[.!?]["')]*$/.test(w[0])) break; }
const head = sentence.slice(0, 3);
if (sentence.length > 12) fail('hook', 'words.json', `first sentence is ${sentence.length} words (max 12): "${sentence.join(' ')}"`);
const NUM = /^(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|oh|hundred|thousand)$/i;
head.forEach((w, i) => {
  if (/\b\d{4}\b/.test(w) || (/^(fifteen|sixteen|seventeen|eighteen|nineteen|twenty)$/i.test(norm(w)) && NUM.test(norm(head[i + 1] ?? ''))))
    fail('hook', 'words.json', `date in the first 3 words: "${head.join(' ')}"`);
  else if (i > 0 && /^\p{Lu}/u.test(w) && norm(w) !== 'i') fail('hook', 'words.json', `name "${w}" in the first 3 words: "${head.join(' ')}"`);
});
if (first) {
  const who = parts(first.sub).filter((p) => WHO.has(p)), objs = parts(first.sub).filter((p) => !WHO.has(p));
  const mine = acting.filter((a) => who.includes(a.who));
  const moves = !!first.move || mine.some((a) => (a.pose ?? []).some(([r, p]) => (resolve(r) ?? 99) < 1.5 && !/^(idle|sit_chair|sit_desk|sit_lean_back|sit_side|sit_ground)$/.test(p)));
  const held = mine.some((a) => (a.contacts ?? []).some((c) => (resolve(c.from) ?? 99) < 1.5 && (resolve(c.to) ?? -1) > 0));
  if (!moves) fail('hook', 'shots.json', `first shot "${first.name}" has no moving subject in its first 1.5 s (no acting pose other than idle/sit, no camera move)`);
  if (!objs.length && !first.fg && !held) fail('hook', 'shots.json', `first shot "${first.name}" shows no object (put a prop in sub, set fg, or hold one in the first 1.5 s)`);
}

// ---- turn
const turns = Object.entries(story.types ?? {}).filter(([, t]) => t === 'TURN').map(([b]) => b);
if (!turns.length) fail('turn', 'story.json', 'no beat typed TURN in types');
else if (!turns.includes(story.turn?.beat)) fail('turn', 'story.json', `turn.beat "${story.turn?.beat ?? ''}" is not a TURN beat (${turns.join(', ')})`);
if (!text(story.hook?.line)) fail('turn', 'story.json', 'hook.line is empty (the expectation the turn reverses)');

// ---- joke
const at = (n) => T.find((s) => s.name === n)?.t;
const [a, b] = [story.joke?.setup, story.joke?.payoff].map((n) => (n == null ? undefined : at(n)));
if (a == null || b == null) fail('joke', 'story.json', `joke.setup "${story.joke?.setup ?? ''}" and joke.payoff "${story.joke?.payoff ?? ''}" must both be shot names`);
else if (b - a < 4) fail('joke', 'story.json', `joke setup (${a.toFixed(1)} s) and payoff (${b.toFixed(1)} s) are ${(b - a).toFixed(1)} s apart (min 4)`);

// ---- slideshow
const nouns = (story.nouns ?? []).map((n) => ({ o: n.object, t: resolve(n.word) }));
const lit = T.map((s) => { const p = parts(s.sub), said = nouns.filter((n) => n.t != null && n.t >= s.t - 0.01 && n.t < s.end).map((n) => n.o); return p.length > 0 && p.every((x) => !WHO.has(x) && said.includes(x)); });
const run = lit.map(Number).join('').match(/1{3,}/);
if (lit.filter(Boolean).length > 0.4 * T.length) fail('slideshow', 'shots.json', `${lit.filter(Boolean).length} of ${T.length} shots just show the noun being spoken (max 40 %)`);
if (run) fail('slideshow', 'shots.json', `3 consecutive shots just show the noun spoken: ${T.slice(run.index, run.index + run[0].length).map((s) => s.name).join(', ')}`);

// ---- voice
{ const spoken = words.map((w) => norm(w[0])).join(' ');
  for (const [re, label] of [[/\bdid you know\b/, 'did you know'], [/\bin this video\b/, 'in this video'], [/\bdive in(to)?\b/, 'dive in'], [/\bfascinating\b/, 'fascinating'], [/\bsubscribe\b/, 'subscribe'], [/\blike and\b/, 'like and ...'], [/\bcomment below\b/, 'comment below'], [/\blink in\b/, 'link in ...']])
    if (re.test(spoken)) fail('voice', 'words.json', `the voice says "${label}": filler or a call to action (no intro, no "did you know", no ask for likes or follows)`);
  const sents = []; let cur = []; for (const w of words) { cur.push(w[0]); if (/[.!?]["')]*$/.test(w[0])) { sents.push(cur); cur = []; } } if (cur.length) sents.push(cur);
  for (const x of sents) if (x.length > 26) fail('voice', 'words.json', `a sentence of ${x.length} words (max 26): "${x.slice(0, 8).join(' ')} ..."`);
  const lastS = sents[sents.length - 1] ?? [];
  if (lastS.length >= 15) fail('voice', 'words.json', `the last sentence is ${lastS.length} words (max 14): the closer is short and quotable: "${lastS.join(' ')}"`); }

// ---- change
scenes.forEach((s) => { for (const k of ['want', 'obstacle', 'change']) if (!text(s[k])) fail('change', 'scenes.json', `scene "${s.id}" has no ${k}`); });
done();
