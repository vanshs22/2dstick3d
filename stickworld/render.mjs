// node render.mjs <scene> <frames e.g. 0,30> [outdir]  -> out/<scene>_<f>.png (page screenshot incl. captions)
import http from 'node:http'; import fs0 from 'node:fs'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || (fs0.existsSync('/opt/node-tools/node_modules/playwright/index.js') ? '/opt/node-tools/node_modules/playwright/index.js' : 'playwright'));   // Colab/Kaggle: npm i playwright
const [scene, framesArg = '0', outDir = 'out'] = process.argv.slice(2);
// pre-flight: syntax-check every engine/scene/set module so a broken edit fails fast with file:line instead of hanging the page
import { spawnSync } from 'node:child_process';
for (const dir of ['web', 'scenes', 'sets']) for (const f of fs.readdirSync(path.join(path.dirname(new URL(import.meta.url).pathname), dir)).filter(f => f.endsWith('.js'))) {
  const r = spawnSync(process.execPath, ['--check', path.join(path.dirname(new URL(import.meta.url).pathname), dir, f)], { encoding: 'utf8' });
  if (r.status) { console.error(`SYNTAX ERROR in ${dir}/${f}\n${r.stderr.split('\n').slice(0, 5).join('\n')}`); process.exit(2); } }
const root = path.dirname(new URL(import.meta.url).pathname);
const types = { '.js': 'text/javascript', '.html': 'text/html', '.png': 'image/png', '.jpg': 'image/jpeg', '.hdr': 'application/octet-stream', '.glb': 'model/gltf-binary', '.json': 'application/json', '.gltf': 'model/gltf+json', '.bin': 'application/octet-stream' };
let formaMod = null;   // on-demand Forma generation (optional): the page asks for a missing asset, we generate it with the external Forma process and rewrite index.json
const srv = http.createServer(async (q, r) => {
  if (q.url.startsWith('/__forma_gen')) { try { const u = new URL(q.url, 'http://x'); formaMod = formaMod || await import('./forma/index.mjs'); const mf = formaMod.generate(u.searchParams.get('name'), JSON.parse(u.searchParams.get('params') || '{}'), { style: u.searchParams.get('style') || 'nightHarbour' }); if (mf) formaMod.writeIndex(); r.writeHead(mf ? 200 : 501); return r.end(mf ? 'ok' : 'forma not installed'); } catch (e) { console.error('forma gen failed:', String(e.message).slice(0, 400)); r.writeHead(500); return r.end('fail'); } }
  const p = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(r); }).listen(0);
const port = srv.address().port;
// GPU=1 tries the machine's GPU (Colab/Kaggle NVIDIA) through ANGLE; default is CPU SwiftShader. The WebGL renderer in use is printed.
const b = await chromium.launch({ args: process.env.GPU ? ['--use-angle=' + (process.env.ANGLE || 'vulkan'), '--enable-features=Vulkan', '--ignore-gpu-blocklist', '--enable-gpu-rasterization'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: +(process.env.VW || (process.env.FAST ? 360 : 1080)), height: +(process.env.VH || (process.env.FAST ? 640 : 1920)) } });
pg.on('console', m => (m.type() === 'error' || process.env.LOGALL) && console.error('page:', m.type(), m.text())); pg.on('pageerror', e => console.error('pageerror:', e.stack));
await pg.goto(`http://localhost:${port}/web/index.html?scene=${scene}&exp=${process.env.EXP||1.25}&w=${process.env.VW || (process.env.FAST ? 360 : 1080)}&h=${process.env.VH || (process.env.FAST ? 640 : 1920)}${process.env.FAST ? '&fast=1' : ''}`);
await pg.waitForFunction('window.ready === true', null, { timeout: 180000 });
console.log('WebGL renderer:', await pg.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'); const e = g && g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown'; }));
fs.mkdirSync(path.join(root, outDir), { recursive: true });
const frames = framesArg.split(',').flatMap(x => { const m = x.match(/^(\d+)-(\d+)(?::(\d+))?$/); if (!m) return [+x]; const o = []; for (let i = +m[1]; i <= +m[2]; i += +(m[3] || 1)) o.push(i); return o; });   // 0,30 or 0-299 or 0-299:10
const skip = process.env.RESUME ? (f) => fs.existsSync(path.join(root, outDir, `${scene}_${String(f).padStart(4, '0')}.png`)) : () => false;
for (const f of frames.filter(f => !skip(f))) {
  const t = Date.now(); await pg.evaluate(([f, nc]) => { window.ctx.hideChars = !!nc; return window.renderFrame(f); }, [f, process.env.NOCHARS]);
  if (process.env.MASK) await pg.evaluate(() => { const c = window.ctx, T = c.THREE, ch = Object.values(c.c3 || {}).map(x => x.root).concat([c.lunch]).filter(Boolean), keep = [], white = new T.MeshBasicMaterial({ color: 0xffffff }); ch.forEach(r => r.traverse(m => { if (m.isMesh) { keep.push([m, m.material]); m.material = white; } })); const bg = c.scene.background, fog = c.scene.fog; c.scene.overrideMaterial = null; c.scene.background = new T.Color(0); c.scene.fog = null; const all = []; c.scene.traverse(m => { if (m.isMesh && !keep.find(k => k[0] === m)) { all.push([m, m.material]); m.material = new T.MeshBasicMaterial({ color: 0 }); } }); c.renderer.setRenderTarget(null); c.renderer.toneMapping = T.NoToneMapping; c.renderer.render(c.scene, c.camera); });
  if (process.env.QC) { const q = await pg.evaluate(() => window.qcOverlay()); if (q.issues.length) console.log('QC', f, q.issues.join(' | ')); }
  if (process.env.DBG) console.log('DBG', JSON.stringify(await pg.evaluate(process.env.DBG)));
  if (process.env.QCX) { console.log('QCX ' + JSON.stringify(await pg.evaluate(() => window.qcx()))); continue; }
  if (process.env.ANIM) { console.log('ANIM ' + JSON.stringify({ f, s: await pg.evaluate(() => window.animState()) })); continue; }
  if (process.env.EXPORT) { const b64 = await pg.evaluate(async () => { const { GLTFExporter } = await import('three/addons/exporters/GLTFExporter.js'); const c = window.ctx, hide = []; const objs = [...Object.values(c.c3 || {}).map(x => x.root), ...Object.values(c.cast || {}), c.lunch].filter(Boolean); objs.forEach(o => { hide.push([o, o.visible]); o.visible = false; });
      c.scene.traverse(o => { if (o.isLight || (o.isMesh && o.material && o.material.isShaderMaterial)) {   /* lights + the sky dome (it would enclose the scene and block sun/env) */ hide.push([o, o.visible]); o.visible = false; } }); const bg = c.scene.background, env = c.scene.environment; c.scene.background = null; c.scene.environment = null;
      const buf = await new GLTFExporter().parseAsync(c.scene, { binary: true, onlyVisible: true, maxTextureSize: 2048 }); hide.forEach(([o, v]) => o.visible = v); c.scene.background = bg; c.scene.environment = env; let s = ''; const u = new Uint8Array(buf); for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); });
    fs.writeFileSync(process.env.EXPORT, Buffer.from(b64, 'base64')); console.log('exported', process.env.EXPORT, fs.statSync(process.env.EXPORT).size); continue; }
  const out = path.join(root, outDir, `${scene}${process.env.TAG || ''}_${String(f).padStart(4, '0')}.png`);
  await pg.screenshot({ path: out, fullPage: true }); console.log(out, Date.now() - t, 'ms');
}
await b.close(); srv.close();
