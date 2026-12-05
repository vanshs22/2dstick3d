#!/usr/bin/env node
// node forma/cli.mjs build <spec.mjs>      build every asset a scene lists (export const FORMA = [[name, params, {style}], ...])
// node forma/cli.mjs gen <name> [k=v ...]   one asset;  node forma/cli.mjs list
import path from 'node:path'; import { GENERATORS, generate, writeIndex } from './index.mjs'; import { findForma, installHint } from './runner.mjs';
const [cmd, a, ...rest] = process.argv.slice(2);
if (cmd === 'list') { for (const g of Object.values(GENERATORS)) console.log(g.name.padEnd(12), JSON.stringify(g.defaults)); process.exit(0); }
if (!findForma()) { console.error(installHint()); process.exit(3); }
const show = (m) => console.log(`${m.name.padEnd(10)} ${m.hash} dims ${m.dims.w}x${m.dims.l}x${m.dims.h} m  ` + Object.values(m.lods).map((l, i) => `lod${i}: ${l.faces}f ${(l.bytes / 1024).toFixed(0)}KB ${l.genMs}ms`).join(' | '));
if (cmd === 'gen') { const p = {}; for (const kv of rest) { const [k, v] = kv.split('='); p[k] = isNaN(+v) ? (v === 'true' ? true : v === 'false' ? false : v) : +v; } show(generate(a, p, { force: true })); writeIndex(); }
else if (cmd === 'build') { const spec = (await import(path.resolve(a))).FORMA; for (const [n, p, o] of spec) show(generate(n, p || {}, { ...(o || {}), force: !!process.env.FORCE })); writeIndex(); console.log('index.json updated'); }
else console.log('usage: build <spec.mjs> | gen <name> [k=v] | list');
