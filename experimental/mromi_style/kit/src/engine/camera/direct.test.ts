// Self-check for direct(): npx tsx src/engine/camera/direct.test.ts  -> prints PASS (exit 1 on a failure)
import {direct, INTENTS, timeOf, whipsOf, type Shot, type Intent} from './direct';
const W: [string, number, number][] = [['The', 0.1, 0.3], ['old', 0.3, 0.6], ['lantern', 0.6, 1.2], ['was', 1.3, 1.5], ['the', 1.5, 1.6], ['key', 1.6, 2.0], ['to', 2.1, 2.2], ['the', 2.2, 2.3], ['night', 2.3, 2.9]];
let bad = 0; const ok = (c: boolean, m: string) => { if (!c) { bad++; console.log('FAIL', m); } };
const throws = (f: () => unknown, re: RegExp, m: string) => { try { f(); ok(false, m + ' (did not throw)'); } catch (e) { ok(re.test(String(e)), `${m}: ${e}`); } };
const sh = (o: Partial<Shot>): Shot => ({name: 's1', intent: 'tension', sub: 'woman', from: 'MS', start: 'old', land: 'key', why: 'she sees it', ...o});
// every intent -> a take of 2+ keys whose travel lands on the land word (within 1 frame)
for (const it of Object.keys(INTENTS) as Intent[]) {
  const [t] = direct([sh({intent: it, start: 'lantern', land: 'key'})], W, {s1: 0});
  ok(t.keys.length >= 2, `${it}: ${t.keys.length} keys`);
  const k = t.keys[1], end = k.at - (k.lead ?? 0) + (k.dur ?? 0);
  ok(Math.abs(end - 1.6) <= 1 / 30, `${it}: lands at ${end.toFixed(3)} not 1.6`);
  ok(t.keys.every((x) => x.arc === 0), `${it}: keys must set arc 0 (no default drift)`);
}
// word refs: case-insensitive, #n occurrence, seconds
ok(timeOf('the#2', W) === 1.5 && timeOf('THE#3', W) === 2.2 && timeOf(1.25, W) === 1.25, 'timeOf refs');
// a shock snaps in 4-8 frames ending on its word
{ const [t] = direct([sh({intent: 'shock', start: 'old', land: 'night'})], W, {s1: 0}); const d = (t.keys[1].dur ?? 0) * 30; ok(d >= 4 && d <= 8 && t.keys[1].ease === 'snap', `shock length ${d} f`); }
// negatives: what the direction rules forbid
throws(() => direct([sh({intent: 'relation', amount: 2})], W, {s1: 0}), /amount 2 outside 0-1/, 'amount out of range');
{ const [t] = direct([sh({intent: 'relation', amount: 1})], W, {s1: 0}); ok(Math.abs(t.keys[1].az - t.keys[0].az) <= 40, 'max swing within 40 deg'); }
// a snap move is not smeared by operator smoothing (it must land on its word)
{ const [t] = direct([sh({intent: 'shock', start: 'old', land: 'night'})], W, {s1: 0}); ok(t.keys[1].smooth === 0, 'snap keeps smooth 0'); }
throws(() => direct([sh({intent: 'shock', start: 'the', land: 'old'})], W, {s1: 0.25}), /needs 4\+ frames between its cut/, 'shock too close to its cut');
throws(() => timeOf('the#0', W), /occurrence must be 1/, 'word ref #0');
ok(JSON.stringify(whipsOf([sh({intent: 'transition', land: 'night'})], W)) === JSON.stringify([{t: 2.3, s: 1}]), 'whipsOf centres the whip on its land word');
throws(() => direct([sh({start: 'lamp'})], W), /word "lamp" not in the voice/, 'unknown word');
throws(() => direct([sh({intent: 'dance' as Intent})], W), /unknown intent "dance"/, 'unknown intent');
throws(() => direct([sh({why: ' '})], W), /has no why/, 'shot without why');
throws(() => direct([sh({start: 'key', land: 'old'})], W), /must be after start/, 'land before start');
throws(() => direct([sh({land: 'night'}), sh({name: 's2'})], W, {s1: 0, s2: 2.0}), /before the next cut/, 'lands too close to the next cut');
console.log(bad ? `FAIL (${bad})` : 'PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
