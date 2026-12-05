// node tools/sem_test.mjs : checks the semantic planner on narration with causes, groups, pronouns and profile words
import assert from 'node:assert';
import { parseEvents, planMicro } from '../web/semantics.js';
const world = { actors: ['m1', 'm2', 'm3', 'tudor'], objects: ['ice', 'crate'], groups: { merchants: ['m1', 'm2', 'm3'] }, alias: { m1: /first merchant/, m3: /third merchant/ }, objAlias: { ice: /block|ice/ } };
const ev = parseEvents('The merchants started laughing when they saw the enormous block of ice. The nervous first merchant hid behind the crate. Tudor stayed calm.', world);
console.log(ev.map(e => `${e.frame.id}[${e.agents}]${e.object ? '->' + e.object : ''}${e.isCause ? ' CAUSE' : ''}${e.cause ? ' <-cause' : ''}${e.profile ? ' ' + e.profile : ''}`).join(' | '));
assert.equal(ev[0].frame.id, 'notice'); assert.ok(ev[0].isCause, 'when-clause is the cause and comes first'); assert.equal(ev[1].frame.id, 'laugh'); assert.ok(ev[1].cause === ev[0]);
assert.deepEqual(ev[0].agents, ['m1', 'm2', 'm3'], "'they' resolves to the previous agents"); assert.equal(ev.find(e => e.frame.id === 'hide').profile, 'nervous'); assert.equal(ev.find(e => e.frame.id === 'hide').object, 'crate');
const plan = planMicro(ev, world); console.log(plan.map(p => `${p.kind}:${p.subject || p.object || '-'}:${(p.t1 - p.t0).toFixed(1)}`).join(' ')); assert.ok(plan.length >= 8 && plan[0].kind === 'establish'); console.log('OK');
