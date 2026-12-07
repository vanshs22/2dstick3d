// Self-test of engine/plan/plan.ts planPeople: a paced walk, a seat, and a move too fast for a walk.
//   npx tsx --tsconfig src/videos/_plantest/tsconfig.json tools/plan_test.ts -> PASS (any story tsconfig: the engine needs @story/*)
import {planPeople, GAIT_V, SEAT_EDGE} from '../src/engine/plan/plan';
import {RS} from '../src/engine/set/kit';
const W: any = {places: {room: {origin: [10, 0], kind: 'room', landmark: 'chair', objects: [{id: 'chair', kind: 'model', model: 'x', p: [1, 0, 5], seat: 0.45}]}}};
const shots: any = [{name: 's1', scene: 'sc', intent: 'calm', sub: 'woman', from: 'MS', start: 0, land: 1, why: 't'}];
const scenes: any = [{id: 'sc', place: 'room', time: 'day'}];
const words: [string, number, number][] = [['go', 1, 1.2], ['sit', 4, 4.3]];
const row = (blocking: any, pose: any): any => ({beat: 'b', who: 'woman', emotion: 'calm', energy: 0.5, faces: [[0, 'happy']], gaze: [], pose, contacts: [], blocking});
let bad = 0; const ok = (c: boolean, m: string) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) bad++; };
// walk from x 0 to the chair (x 1) between "go" and "sit", then sit
const P = planPeople([row([['go', [0, 5 + SEAT_EDGE]], ['sit', 'chair']], [[0, 'idle'], ['sit', 'sit_chair']])], words, W, shots, scenes);
const mid = P(75)[0], sat = P(150)[0];
ok(mid.act === 'walk' && mid.view === 'side' && mid.dir === 1, `walking at 2.5 s (act ${mid.act}, view ${mid.view})`);
ok(Math.abs((mid.pace ?? 0) - 1 / (3 * GAIT_V.walk!)) < 1e-6, `pace = distance / (time x walk speed): ${mid.pace?.toFixed(3)}`);
ok(Math.abs(mid.p[0] - 10.5) < 1e-6, `origin added, half way at x ${mid.p[0]}`);
ok(sat.act === 'sit_chair' && typeof sat.sit === 'object' && Math.abs((sat.sit as any).y - 0.45 * RS) < 1e-9 && (sat.sit as any).id === 'chair', 'sits on the chair at its seat height');
ok(Math.abs(sat.p[2] - (5 + SEAT_EDGE)) < 1e-9, 'feet at the seat front edge');
// the same walk in 0.3 s is far too fast: the build must refuse it
let threw = '';
try { planPeople([row([[3.7, [0, 5]], ['sit', 'chair']], [[0, 'idle']])], words, W, shots, scenes); } catch (e: any) { threw = e.message; }
ok(/pace/.test(threw), `too-fast move refused: ${threw.slice(0, 70)}`);
console.log(bad ? `PLAN TEST: FAIL (${bad})` : 'PLAN TEST: PASS'); (globalThis as any).process.exit(bad ? 1 : 0);
