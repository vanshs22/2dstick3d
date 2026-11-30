#!/usr/bin/env node
// STORY GATE: the Master Prompt v3 narration rules as code. node tools/kit_story_lint.mjs <script.txt> <story.json>
// story.json: { length: 30|45|60, true: "...", invented: "...", types: { <beat>: HOOK|SETUP|DOUBT|ESCALATE|TURN|REVEAL|BUTTON } }
import fs from 'node:fs';
const [sf, mf] = process.argv.slice(2); if (!sf || !mf) { console.error('usage: kit_story_lint.mjs script.txt story.json'); process.exit(2); }
const meta = JSON.parse(fs.readFileSync(mf, 'utf8')), raw = fs.readFileSync(sf, 'utf8'), beats = [...raw.matchAll(/\[(\w+)\]([^\[]*)/g)].map((m) => ({ n: m[1], t: m[2].trim() }));
const fail = [], warn = [], words = (t) => t.replace(/[“”"]/g, '').split(/\s+/).filter(Boolean), sentences = beats.flatMap((b) => b.t.split(/(?<=[.!?])\s+(?=[A-Z"“])/).map((t) => ({ n: b.n, t })));
const WC = { 30: 100, 45: 150, 60: 205 }, total = sentences.reduce((a, s) => a + words(s.t).length, 0), want = WC[meta.length] || 150;
if (Math.abs(total - want) > 12) fail.push(`word count ${total}, need ${want} +- 12 for a ${meta.length} s short`);
const hook = sentences[0]; if (!hook) { console.error('empty'); process.exit(1); }
const hw = words(hook.t).length; if (hw < 5 || hw > 18) fail.push(`hook is ${hw} words, needs 5-18`);
if (/\?/.test(hook.t)) fail.push('hook is a question: it must be a statement');
if (/^(how|what|why|did you|imagine|ever|so|but|then|meanwhile)\b/i.test(hook.t)) fail.push(`hook starts with a forbidden opener: ${hook.t.split(' ')[0]}`);
if (!/\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand)\b/i.test(hook.t)) fail.push('hook has no specific number');
if (!/^(a|an|the)\s/i.test(hook.t)) warn.push('hook should open on a person named by role ("A young engineer ...")');
for (const s of sentences) { const n = words(s.t).length; if (/\?/.test(s.t)) fail.push(`question to the viewer in ${s.n}: "${s.t}" (no questions, no CTA)`); if (n > 17 && s !== sentences[0]) warn.push(`${s.n}: ${n} words (10-17 wanted)`); if (n < 10 && n > 6) warn.push(`${s.n}: ${n} words (10-17, or a 3-6 word punch)`); }
if (!sentences.some((s) => { const n = words(s.t).length; return n >= 3 && n <= 6; })) fail.push('no short 3-6 word punch line');
if (!sentences.some((s) => /^you see,/i.test(s.t))) fail.push('the REVEAL must be the narrator saying "You see," + the real mechanism');
const quotes = (raw.match(/"[^"]+"/g) || []).length, jokes = sentences.filter((s) => /\b(jokes?|laughs?|mocks?|sneers?|shouts?|scoffs?)\b/i.test(s.t)).length; if (jokes < 2) fail.push(`needs >= 2 jokes/mocking lines by doubters, found ${jokes}`);
for (const s of sentences) { const q = s.t.match(/"([^"]+)"/); if (q && words(q[1]).length > 14) fail.push(`${s.n}: mocking quote is ${words(q[1]).length} words (<= 14)`); }
const nums = new Set((raw.toLowerCase().match(/\b(one hundred fifty|hundred|nickel|five cents|one full hour|one hour|\d+)\b/g) || [])); if (nums.size < 2) fail.push('needs >= 2 specific odd numbers the viewer can read on a prop');
if (/\b(1[0-9]{3}|20[0-9]{2})\b/.test(raw)) fail.push('years are not allowed: say "back then"');
const last = sentences[sentences.length - 1]; if (words(last.t).length > 25) fail.push('the last sentence (payoff image) must be 25 words or less');
const order = ['HOOK', 'SETUP', 'DOUBT', 'ESCALATE', 'TURN', 'REVEAL', 'BUTTON'], seq = beats.map((b) => meta.types?.[b.n]).filter(Boolean); let at = -1; for (const t of seq) { const i = order.indexOf(t); if (i < at) fail.push(`beat order broken at ${t}`); at = Math.max(at, i); }
for (const t of order) if (!seq.includes(t)) fail.push(`missing beat ${t}`);
if (!meta.true || !meta.invented) fail.push('story.json needs "true" (what is real, with sources) and "invented" (doubters/rivals only)');
const secs = beats.map((b) => ({ n: b.n, s: words(b.t).length / 3.5 })); for (const b of secs) if (b.s > 6.5) warn.push(`${b.n}: about ${b.s.toFixed(1)} s, a shot is 4-6 s (one sentence per shot)`);
console.log(`STORY: ${sentences.length} sentences, ${total} words (want ${want}), ${beats.length} shots, jokes ${jokes}`); warn.forEach((w) => console.log('STORY warn', w)); fail.forEach((w) => console.log('STORY FAIL', w)); console.log(fail.length ? `STORY: FAIL (${fail.length})` : 'STORY: PASS'); process.exit(fail.length ? 1 : 0);
