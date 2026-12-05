// Asset registry + generator driver. generate(name, params, {lod}) -> manifest (and GLB files) cached by content hash under assets/forma/.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { fileURLToPath } from 'node:url';
import { runForma } from './runner.mjs'; import { bboxToScene } from './coords.mjs'; import { PALETTES, LOD, rng } from './kit.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(here, '../assets/forma');
export const GENERATORS = {}; for (const f of fs.readdirSync(path.join(here, 'assets')).filter(f => f.endsWith('.mjs'))) { const g = (await import('./assets/' + f)).default; GENERATORS[g.name] = g; }
// stable key: asset + resolved params + style + lod  (the browser loader recomputes the same string to find the files in index.json)
export const keyOf = (name, params = {}, style = 'nightHarbour') => { const g = GENERATORS[name]; if (!g) throw new Error(`unknown asset '${name}' (have: ${Object.keys(GENERATORS).join(', ')})`); const p = { ...g.defaults, ...params }; const s = (o) => JSON.stringify(Object.keys(o).sort().map(k => [k, o[k]])); return `${name}|${s(p)}|${style}`; };
export function generate(name, params = {}, { style = 'nightHarbour', lods = [0, 1, 2], tint = 1, force = false } = {}) {
  const g = GENERATORS[name], key = keyOf(name, params, style) + (tint !== 1 ? `|tint${tint}` : ''), hash = crypto.createHash('sha1').update(key).digest('hex').slice(0, 8), p = { ...g.defaults, ...params };
  fs.mkdirSync(OUT, { recursive: true }); const base = `${name}__${hash}`, mf = path.join(OUT, base + '.json');
  if (!force && fs.existsSync(mf)) return JSON.parse(fs.readFileSync(mf, 'utf8'));
  const pal = { name: style, tint }, out = { name, key, params: p, style, hash, files: {}, lods: {}, formaVersion: null };
  for (const lod of lods) { const spec = g.build(p, { pal, L: LOD(lod), rand: rng(p.seed ?? 1), lod }); const glb = path.join(OUT, `${base}_lod${lod}.glb`), r = runForma(spec.script, glb);
    if (!r) return null; if (!r.ok) throw new Error(`forma failed for ${name} lod${lod}:\n${r.log.slice(0, 1500)}\n--- script ---\n${spec.script.slice(0, 3000)}`);
    const parts = r.parts.filter(q => spec.parts ? spec.parts.includes(q.name) : true); if (parts.some(q => !q.wt)) throw new Error(`${name} lod${lod}: not watertight: ${parts.filter(q => !q.wt).map(q => q.name)}`);
    const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]; for (const q of parts) for (let i = 0; i < 3; i++) { mn[i] = Math.min(mn[i], q.bbox.min[i]); mx[i] = Math.max(mx[i], q.bbox.max[i]); }
    const bb = { min: mn, max: mx }; out.formaVersion = r.version; out.files[lod] = `${base}_lod${lod}.glb`;
    out.lods[lod] = { file: out.files[lod], parts: parts.length, verts: parts.reduce((a, q) => a + q.V, 0), faces: parts.reduce((a, q) => a + q.F, 0), bytes: r.bytes, genMs: +r.ms.toFixed(1), bboxForma: bb, bboxScene: bboxToScene(bb) };
    if (lod === lods[0]) { out.dims = { w: +(mx[0] - mn[0]).toFixed(3), l: +(mx[1] - mn[1]).toFixed(3), h: +(mx[2] - mn[2]).toFixed(3) }; out.bboxScene = out.lods[lod].bboxScene; out.bboxForma = bb;
      const sc = spec.meta || {}; out.pivot = sc.pivot || 'plan centre (x=0,y=0), z=0 at ground contact'; out.groundContact = { y: +mn[2].toFixed(3), kind: sc.ground || 'base' }; out.topY = sc.top ?? +mx[2].toFixed(3);
      out.collision = (sc.collision || [{ box: [bb.min, bb.max] }]).map(c => ({ ...c, box: c.box.map(b => b.slice()) })); out.collisionScene = out.collision.map(c => { const s = bboxToScene({ min: c.box[0], max: c.box[1] }); return { ...c, box: [s.min, s.max] }; });
      out.materials = [...new Set(spec.script.match(/mat\("(\w+)"/g).map(s => s.slice(5, -1)))]; out.lights = sc.lights || []; out.tags = sc.tags || []; } }
  fs.writeFileSync(mf, JSON.stringify(out, null, 1)); return out; }
// index.json: key -> manifest file (browser loader reads it; no hashing needed in the browser)
export function writeIndex() { const idx = { _defaults: Object.fromEntries(Object.values(GENERATORS).map(g => [g.name, g.defaults])) }; for (const f of fs.readdirSync(OUT).filter(f => f.endsWith('.json') && f !== 'index.json')) { const m = JSON.parse(fs.readFileSync(path.join(OUT, f), 'utf8')); idx[m.key] = f; } fs.writeFileSync(path.join(OUT, 'index.json'), JSON.stringify(idx, null, 1)); return idx; }
