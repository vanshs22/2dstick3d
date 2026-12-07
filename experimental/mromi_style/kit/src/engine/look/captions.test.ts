// self-test of the caption chunker: npx tsx src/engine/look/captions.test.ts -> PASS
import {chunkCaps} from './captions';
const W = (s: string, gaps: Record<number, number> = {}) => { let t = 0; return s.split(' ').map((w, i) => { t += gaps[i] ?? 0; const r: [string, number, number] = [w, t, t + 0.3]; t += 0.3; return r; }); };
const txt = (s: string, g?: Record<number, number>) => { const w = W(s, g); return chunkCaps(w).map(([a, b]) => w.slice(a, b + 1).map((x) => x[0]).join(' ')); };
let bad = 0; const eq = (got: string[], want: string[]) => { if (JSON.stringify(got) !== JSON.stringify(want)) { bad++; console.log('FAIL', JSON.stringify(got), '!=', JSON.stringify(want)); } };
eq(txt('She lit the lantern.'), ['She lit', 'the lantern.']);
eq(txt('in the middle of the night'), ['in the middle', 'of the night']);
eq(txt('Harbour lights were lit by hand'), ['Harbour', 'lights', 'were lit', 'by hand']);
eq(txt('Wait. Then run!'), ['Wait.', 'Then run!']);
eq(txt('the old man', {2: 0.5}), ['the old', 'man']);   // a pause > 0.25 s splits
eq(txt('to'), ['to']);
// no chunk ends on a function word unless a break forces it; no chunk is longer than 3 words
const big = W('a lamp at the end of the old pier was the only light for the boats coming in at night');
for (const [a, b] of chunkCaps(big)) { if (b - a > 2) { bad++; console.log('FAIL long', a, b); }
  if (['a', 'the', 'of', 'at', 'for', 'in', 'was'].includes(big[b][0]) && b + 1 < big.length) { bad++; console.log('FAIL stranded', big[b][0]); } }
console.log(bad ? `FAIL ${bad}` : 'PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
