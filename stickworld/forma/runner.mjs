// Runs Forma as an EXTERNAL process (never linked/vendored: Forma is GPL-3.0-or-later; see forma/README.md). Optional: every caller must handle `null`.
import { spawnSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
export function findForma() {
  const c = [process.env.FORMA_BIN, path.join(here, '.tool/node_modules/.bin/forma'), 'forma'].filter(Boolean);
  for (const b of c) { const r = spawnSync(b, ['--version'], { encoding: 'utf8' }); if (!r.error && r.status === 0) return { bin: b, version: (r.stdout || '').trim() }; }
  return null; }
export function installHint() { return 'Forma not found. Optional tool, install locally (not committed): npm install --prefix stickworld/forma/.tool forma-3d   (or set FORMA_BIN=/path/to/forma)'; }
// script -> { ok, ms, parts:[{name, V, F, bbox:{min,max}, size, vol, wt}], glb (path), log }
export function runForma(script, outGlb) {
  const F = findForma(); if (!F) return null;
  const t = process.hrtime.bigint(), r = spawnSync(F.bin, ['eval', '--strict', '--scene', '--out', outGlb], { input: script, encoding: 'utf8', maxBuffer: 1 << 26 });
  const ms = Number(process.hrtime.bigint() - t) / 1e6, log = (r.stdout || '') + (r.stderr || '');
  const parts = []; const re = /^- (\w+): V=(\d+) F=(\d+) WT=(\w+) NM=(\d+) B=\d+ g=\S+ vol=(\S+) bbox=\[([^\]]+)\]\.\.\[([^\]]+)\] size=\[([^\]]+)\]/gm; let m;
  while ((m = re.exec(log))) parts.push({ name: m[1], V: +m[2], F: +m[3], wt: m[4] === 'ok' && +m[5] === 0, vol: +m[6], bbox: { min: m[7].split(',').map(Number), max: m[8].split(',').map(Number) }, size: m[9].split(',').map(Number) });
  return { ok: r.status === 0 && /^OK/m.test(log), ms, parts, log, version: F.version, bytes: fs.existsSync(outGlb) ? fs.statSync(outGlb).size : 0 }; }
