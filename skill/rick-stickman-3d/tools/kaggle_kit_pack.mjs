#!/usr/bin/env node
// Pack a Remotion "kit" project (the animated-shorts-kit engine + src/videos/<id>) for a Kaggle T4 kernel.
//   node tools/kaggle_kit_pack.mjs <kitDir> --user <kaggle-user> --video <id> [--out kaggle-pack] [--look full|lite] [--frames 0-119] [--concurrency 4] [--scale 1]
// The payload is ONE non-archive file (Kaggle keeps it as one blob); node_modules and out/ are left out, the kernel runs npm ci.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const a = process.argv.slice(2), TK = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), opt = (k, d) => (a.includes('--' + k) ? a[a.indexOf('--' + k) + 1] : d);
const kit = path.resolve(a[0] || ''), user = opt('user', ''), video = opt('video', ''), out = path.resolve(opt('out', 'kaggle-pack'));
if (!a[0] || !fs.existsSync(path.join(kit, 'src/videos', video)) || !/^[a-z0-9-]+$/i.test(user)) { console.error('usage: kaggle_kit_pack.mjs <kitDir> --user <name> --video <id> [--out dir] [--look full|lite] [--frames a-b] [--concurrency n] [--scale s]'); process.exit(2); }
const slug = `reel-kit-${video.toLowerCase().replace(/[^a-z0-9]+/g, '-')}`.slice(0, 50).replace(/-$/, '');
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(path.join(out, 'dataset'), { recursive: true }); fs.mkdirSync(path.join(out, 'kernel'), { recursive: true });
const tar = spawnSync('tar', ['-czf', path.join(out, 'dataset', `${slug}.payload`), '--exclude=node_modules', '--exclude=./out', '--exclude=.git', '-C', kit, '.'], { encoding: 'utf8' }); if (tar.status) { console.error(tar.stderr); process.exit(1); }
fs.writeFileSync(path.join(out, 'dataset/dataset-metadata.json'), JSON.stringify({ title: slug, id: `${user}/${slug}`, licenses: [{ name: 'CC0-1.0' }] }, null, 1));
const cfg = { comp: opt('comp', 'Video'), video, look: opt('look', 'full'), frames: opt('frames', ''), concurrency: +opt('concurrency', '4'), scale: opt('scale', '1') };
fs.writeFileSync(path.join(out, 'kernel/kernel.py'), fs.readFileSync(path.join(TK, 'kaggle/kernel_kit.py'), 'utf8').replace('__CFG__', JSON.stringify(cfg)));
fs.writeFileSync(path.join(out, 'kernel/kernel-metadata.json'), JSON.stringify({ id: `${user}/${slug}-render`, title: `${slug} render`, code_file: 'kernel.py', language: 'python', kernel_type: 'script', is_private: true, enable_gpu: true, enable_internet: true, dataset_sources: [`${user}/${slug}`], competition_sources: [], kernel_sources: [] }, null, 1));
console.log(`packed ${out}: dataset ${slug}.payload (${(fs.statSync(path.join(out, 'dataset', slug + '.payload')).size / 1048576).toFixed(1)} MB), kernel ${user}/${slug}-render, video ${video}, look ${cfg.look}`);
