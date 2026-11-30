#!/usr/bin/env node
// Send a finished project to a Kaggle GPU kernel and bring the video back. Wraps tools/kaggle_pack.mjs (pack) + the kaggle CLI (create dataset, push kernel, poll, download).
//   node tools/kaggle_run.mjs <project> --user <kaggle-username> [--tier proof|final] [--probe-only] [--dry]
// Needs for the live path: the `kaggle` CLI (pip install kaggle) and KAGGLE_USERNAME + KAGGLE_KEY in the environment (create the key at kaggle.com/settings -> API; never put it in a file).
// With a Kaggle MCP server instead of the CLI: run this with --dry, it prints the pack folder and the exact steps for the MCP calls.
// Honest limits: GPU type, hours and WebGL backend on Kaggle are unknown until the probe kernel has run (--probe-only first); the kernel has no internet, so the pack includes node_modules and the voice is already rendered into data/.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const a = process.argv.slice(2), TK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), opt = (k, d) => (a.includes('--' + k) ? a[a.indexOf('--' + k) + 1] : d), P = path.resolve(a[0] || ''), user = opt('user', process.env.KAGGLE_USERNAME || ''), tier = opt('tier', 'final'), out = path.resolve(opt('out', 'kaggle-pack'));
if (!a.includes('--sweep') && (!a[0] || !user)) { console.error('usage: kaggle_run.mjs <project> --user <name> [--tier proof|final] [--probe-only] [--dry]'); process.exit(2); }
const sh = (cmd, args, o = {}) => spawnSync(cmd, args, { encoding: 'utf8', ...o }), say = (s) => console.log(s), run = (args, label, soft) => { say(`$ kaggle ${args.join(' ')}`); const r = sh('kaggle', args, { stdio: 'inherit' }); if (r.status && !soft) { console.error(`${label} failed`); process.exit(1); } return r.status; };
if (a.includes('--sweep')) { const l = sh('kaggle', ['kernels', 'list', '--mine', '-v'], {}).stdout || ''; for (const m of l.matchAll(/(vnshhh|[\w-]+)\/(reel-[\w-]+)/g)) if (m[1] === user) { run(['kernels', 'delete', `${m[1]}/${m[2]}`, '-y'], 'sweep kernel', true); } for (const m of (sh('kaggle', ['datasets', 'list', '--mine', '-v'], {}).stdout || '').matchAll(/([\w-]+)\/(reel-[\w-]+)/g)) if (m[1] === user) run(['datasets', 'delete', `${m[1]}/${m[2]}`, '-y'], 'sweep dataset', true); say('swept every reel-* kernel and dataset of this user'); process.exit(0); }
const OUT = path.resolve(opt('result-dir', path.join(path.dirname(P), `${path.basename(P)}-kaggle-out`)));   // outside the project folder: re-running the draft recreates the project and would wipe it
if (!a.includes('--kit') && !fs.existsSync(path.join(P, 'data/narration.wav'))) { console.error('render the voice first (node tools/render_draft.mjs or build_video.mjs): the kernel has no internet and no Kokoro'); process.exit(1); }
const kitDir = opt('kit', ''), pk = kitDir ? sh('node', [path.join(TK, 'tools/kaggle_kit_pack.mjs'), kitDir, '--user', user, '--video', opt('video', ''), '--out', out, '--look', opt('look', 'full'), '--frames', opt('frames', ''), '--concurrency', opt('concurrency', '4'), '--scale', opt('scale', '1'), '--comp', opt('comp', 'Video')], { stdio: 'inherit' }) : sh('node', [path.join(TK, 'tools/kaggle_pack.mjs'), P, '--user', user, '--out', out, '--tier', tier, ...(a.includes('--accum') ? ['--accum', opt('accum', '1')] : []), ...(a.includes('--shots') ? ['--shots', opt('shots', '')] : []), ...(a.includes('--scale') ? ['--scale', opt('scale', '')] : []), ...(a.includes('--probe-only') ? ['--probe-only'] : [])], { stdio: 'inherit' }); if (pk.status) process.exit(pk.status);
let kid; const slug = JSON.parse(fs.readFileSync(path.join(out, 'dataset/dataset-metadata.json'), 'utf8')).id.split('/')[1]; kid = JSON.parse(fs.readFileSync(path.join(out, 'kernel/kernel-metadata.json'), 'utf8')).id;
const haveCli = !sh('kaggle', ['--version']).error, haveKey = !!(process.env.KAGGLE_KEY || process.env.KAGGLE_API_TOKEN || fs.existsSync(path.join(process.env.HOME || '', '.kaggle/kaggle.json')));
if (a.includes('--dry') || !haveCli || !haveKey) {
  say(`\nPack ready in ${out}. ${!haveCli ? 'The kaggle CLI is not installed. ' : ''}${!haveKey ? 'No Kaggle credentials found. ' : ''}Next steps (MCP or CLI, same calls):\n  1. create dataset: kaggle datasets create -p ${out}/dataset --dir-mode tar      (MCP: dataset create from ${out}/dataset, id ${user}/${slug})\n  2. push kernel (GPU on, internet on for the first probe run only): kaggle kernels push -p ${out}/kernel      (kernel ${kid})\n  3. poll: kaggle kernels status ${kid}      until complete\n  4. download: kaggle kernels output ${kid} -p ${OUT}      (the mp4 is in out/)\nThen look at gpu-probe.json in the output before trusting any speed.`); process.exit(0);
}
const cleanup = () => { if (a.includes('--keep')) return say('kept the kernel and dataset on Kaggle (--keep)'); run(['kernels', 'delete', kid, '-y'], 'delete kernel', true); run(['datasets', 'delete', `${user}/${slug}`, '-y'], 'delete dataset', true); say('deleted the kernel and the dataset from Kaggle: nothing is left cached there (the session already ended with the script)'); };
// Kaggle's free GPU quota counts every running or queued session: nothing may be left behind. Cleanup runs once on any exit path (done, failed, Ctrl-C, kill, crash).
let cleaned = false; const cleanOnce = () => { if (cleaned) return; cleaned = true; cleanup(); };
for (const sig of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(sig, () => { say(`${sig}: stopping the Kaggle session`); cleanOnce(); process.exit(130); });
process.on('uncaughtException', (e) => { console.error(e); cleanOnce(); process.exit(1); });
if (a.includes('--cleanup')) { cleanup(); process.exit(0); }
// stale reel-* kernels from a run whose runner died (session resume, crash) are swept first: they would sit in the queue and hold the 2-session limit
for (const m of (sh('kaggle', ['kernels', 'list', '--mine', '-v']).stdout || '').matchAll(/([\w-]+)\/(reel-[\w-]+)/g)) if (m[1] === user) run(['kernels', 'delete', `${m[1]}/${m[2]}`, '-y'], 'sweep stale kernel', true);
const exists = sh('kaggle', ['datasets', 'status', `${user}/${slug}`]).status === 0;   // new version when the dataset is still there, else create
if (exists) run(['datasets', 'version', '-p', path.join(out, 'dataset'), '-m', 'project', '--dir-mode', 'tar'], 'dataset version'); else run(['datasets', 'create', '-p', path.join(out, 'dataset'), '--dir-mode', 'tar'], 'dataset create');
for (let i = 0; i < 60; i++) { const s = (sh('kaggle', ['datasets', 'status', `${user}/${slug}`]).stdout || '').trim(); if (/ready/i.test(s)) break; await new Promise((r) => setTimeout(r, 5000)); }   // a kernel pushed before the dataset is ready runs without it
const cap = opt('timeout', a.includes('--probe-only') ? '600' : '2700');   // hard limit in seconds: a hung run frees its GPU session instead of sitting there for hours
// QUEUE: the free GPU pool can be busy for minutes to an hour. Two sessions are allowed, so two submissions race (the P100 slot is only a retired alias of the T4); the first to start wins and the other is deleted. Nobody re-submits while queued (that only loses the place in line).
const metaF = path.join(out, 'kernel/kernel-metadata.json'), meta0 = JSON.parse(fs.readFileSync(metaF, 'utf8')), maxQ = Number(opt('max-queue', 600));   // seconds in the batch queue before giving up and cleaning (a stuck queue wastes nothing but your time)
const racers = [{ id: meta0.id, acc: opt('accelerator', 'NvidiaTeslaT4') }, ...(a.includes('--race') ? [{ id: `${meta0.id}-b`, acc: 'NvidiaTeslaT4' }] : [])];   // ONE submission by default (two only with --race: the batch queue is Kaggle's, a second copy does not make it faster)
for (const r of racers) { fs.writeFileSync(metaF, JSON.stringify({ ...meta0, id: r.id, title: r.id === meta0.id ? meta0.title : `${meta0.title} b` }, null, 1)); run(['kernels', 'push', '-p', path.join(out, 'kernel'), '--accelerator', r.acc, '-t', cap], 'kernel push', r !== racers[0]); }
let started = false;
for (let t = 0; t < maxQ && !started; t += 5) {
  for (const r of racers) { const s = (sh('kaggle', ['kernels', 'status', r.id]).stdout || ''); if (/running|complete/i.test(s)) { started = true; kid = r.id; say(`${new Date().toISOString().slice(11, 19)} started on ${r.acc} (${r.id})`); break; } }
  if (!started) { if (t > 0 && t % 60 === 0) say(`${new Date().toISOString().slice(11, 19)} still QUEUED after ${t} s (Kaggle batch GPU queue; gives up and cleans at ${maxQ} s)`); await new Promise((r) => setTimeout(r, 5000)); }
}
if (started) for (const r of racers) if (r.id !== kid) run(['kernels', 'delete', r.id, '-y'], 'delete the losing racer', true);
if (!started) { console.error('the GPU queue never released a job: try again later or lower --queue-wait'); cleanOnce(); process.exit(1); }
let last = '', done = false; for (let i = 0; i < 720; i++) { const s = (sh('kaggle', ['kernels', 'status', kid]).stdout || '').trim(); if (s !== last) { say(`${new Date().toISOString().slice(11, 19)} ${s}`); last = s; } if (/complete/i.test(s)) { done = true; break; } if (/error|cancel/i.test(s)) break; await new Promise((r) => setTimeout(r, 20000)); }
const dl = sh('kaggle', ['kernels', 'output', kid, '-p', OUT], { stdio: 'inherit' }), logs = sh('kaggle', ['kernels', 'logs', kid], { encoding: 'utf8' }).stdout || '';
fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(path.join(OUT, 'kernel.log.json'), logs);
cleanOnce();
if (!done) { console.error('kernel did not complete: read kernel.log.json'); process.exit(1); }
say(`downloaded to ${OUT} (open gpu-probe.json first, then out/*.mp4)`);
