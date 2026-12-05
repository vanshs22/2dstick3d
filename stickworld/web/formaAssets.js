// OPTIONAL bridge: Forma-generated GLB assets -> three.js scene graph. Forma only supplies geometry+PBR colours; three.js keeps lighting, shadows, camera, world, animation.
// Coordinate contract (mirrors forma/coords.mjs): units = metres; Forma Z-up -> glTF Y-up by Forma's exporter; the asset front (Forma +y) is turned to three +z by a PI yaw on the wrapper.
//   so a Forma point (x, y, z) lands at wrapper-local (-x, z, y).  Origin = asset origin (plan centre, z=0 ground/waterline contact unless the manifest says otherwise).
// Never throws when assets are missing: returns null so callers keep their existing props (Forma is optional).
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const loader = new GLTFLoader(), cache = {}; let index = null;
const getIndex = async () => index || (index = fetch('/assets/forma/index.json', { cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null));
export const formaKey = (idx, name, params = {}, style = 'nightHarbour', tint = 1) => { const p = { ...(idx._defaults[name] || {}), ...params }; return `${name}|${JSON.stringify(Object.keys(p).sort().map(k => [k, p[k]]))}|${style}` + (tint !== 1 ? `|tint${tint}` : ''); };
// ---- procedural surface detail (Forma exports flat PBR colours; the look of wood/brick/rope comes from here, driven by the material ROLE name)
const tcache = {}, rnd = (s => () => ((s = (s * 16807) % 2147483647) / 2147483647))(12345);
function tex(THREE, kind, size = 256) { if (tcache[kind]) return tcache[kind]; const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'); g.fillStyle = '#d8d8d8'; g.fillRect(0, 0, size, size);
  const line = (a, b, c2, d, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(a, b); g.lineTo(c2, d); g.stroke(); };
  if (kind === 'wood') { for (let i = 0; i < 90; i++) { const x = rnd() * size, w = 0.5 + rnd() * 1.6; g.globalAlpha = 0.1 + rnd() * 0.22; line(x, 0, x + (rnd() - 0.5) * 8, size, rnd() < 0.5 ? '#6a6a6a' : '#f4f4f4', w); } g.globalAlpha = 0.25; for (let i = 0; i < 6; i++) { const x = rnd() * size, y = rnd() * size; g.fillStyle = '#7a7a7a'; g.beginPath(); g.ellipse(x, y, 3 + rnd() * 5, 9 + rnd() * 12, 0, 0, 7); g.fill(); } }
  else if (kind === 'brick') { g.fillStyle = '#9a9a9a'; g.fillRect(0, 0, size, size); const bh = size / 8, bw = size / 4; for (let r = 0; r < 8; r++) for (let k = -1; k < 5; k++) { const x = k * bw + (r % 2) * bw / 2, sh = 190 + rnd() * 55 | 0; g.fillStyle = `rgb(${sh},${sh - 6},${sh - 12})`; g.fillRect(x + 2, r * bh + 2, bw - 4, bh - 4); } }
  else if (kind === 'rope') { for (let i = 0; i < size; i += 6) { g.globalAlpha = 0.5; line(i, 0, i + 20, size, '#777', 2); } }
  else if (kind === 'slate') { for (let r = 0; r < 12; r++) for (let k = 0; k < 8; k++) { const sh = 170 + rnd() * 70 | 0; g.fillStyle = `rgb(${sh},${sh},${sh})`; g.fillRect(k * 32 + (r % 2) * 16, r * 21, 30, 19); } }
  else { for (let i = 0; i < 1200; i++) { g.globalAlpha = 0.12; g.fillStyle = rnd() < 0.5 ? '#888' : '#fff'; g.fillRect(rnd() * size, rnd() * size, 2 + rnd() * 4, 2 + rnd() * 4); } }
  g.globalAlpha = 1; const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; return (tcache[kind] = t); }
const ROLE_TEX = [[/^wood/, 'wood', 0.9], [/^brick/, 'brick', 1.4], [/^rope/, 'rope', 0.25], [/^roof/, 'slate', 2.0], [/^hull/, 'wood', 1.2], [/^(plaster|stone|canvas|iron|stucco|concrete|asphalt|leaf|grass|cloud)/, 'noise', 1.0], [/^brick/, 'brick', 1.4], [/^bark/, 'wood', 0.5]];
// box-projected UVs (the GLB has none): each vertex projects along its dominant normal axis, in metres / scale
// box-project UVs per TRIANGLE (axis from the face normal): per-vertex axis picks gave sliver/zero-area UV tris whose bump derivatives went NaN and blacked out the bloom pass
function boxUV(geo, scale) { if (geo.attributes.uv) return geo; const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, uv = new Float32Array(p.count * 2);
  for (let t = 0; t < p.count; t += 3) { const ux = p.getX(t + 1) - p.getX(t), uy = p.getY(t + 1) - p.getY(t), uz = p.getZ(t + 1) - p.getZ(t), vx = p.getX(t + 2) - p.getX(t), vy = p.getY(t + 2) - p.getY(t), vz = p.getZ(t + 2) - p.getZ(t);
    const ax = Math.abs(uy * vz - uz * vy), ay = Math.abs(uz * vx - ux * vz), az = Math.abs(ux * vy - uy * vx); if (ax + ay + az < 4e-6) g.userData.sliver = true;   // sliver tris (area < 2e-6 m2) make bump-map derivatives blow up -> NaN -> bloom turns the frame black
    for (let k = 0; k < 3; k++) { const i = t + k; let u, v; if (ax >= ay && ax >= az) { u = p.getZ(i); v = p.getY(i); } else if (ay >= az) { u = p.getX(i); v = p.getZ(i); } else { u = p.getX(i); v = p.getY(i); } uv[2 * i] = u / scale; uv[2 * i + 1] = v / scale; } }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g; }
let THREE;
function styleMesh(m, o) { m.castShadow = o.cast !== false; m.receiveShadow = true; const role = m.material.name || m.name, hit = ROLE_TEX.find(([re]) => re.test(role)); m.material = m.material.clone();
  if (hit && o.detail !== false) { m.geometry = boxUV(m.geometry, hit[2]); const t = tex(THREE, hit[1]); m.material.map = t; m.material.bumpMap = m.geometry.userData.sliver ? null : t; m.material.bumpScale = hit[1] === 'brick' ? 1.6 : 0.9; m.material.needsUpdate = true; }
  if (o.wear !== undefined && /^wood|^hull|^rope/.test(role)) m.material.roughness = Math.min(1, m.material.roughness + o.wear * 0.1);
  if (m.material.emissiveIntensity !== undefined && m.material.emissive && m.material.emissive.getHex() > 0) m.userData.emissive = true; }
// formaAsset(THREE, name, params, {style, lod: 'auto'|0|1|2, lights, detail, wear}) -> Group (wrapper) | null.   group.userData: manifest, size, top, collision (scene frame), key
export async function formaAsset(T, name, params = {}, o = {}) { THREE = T; const idx = await getIndex(); if (!idx) return null;
  let key = formaKey(idx, name, params, o.style, o.tint), file = idx[key];
  if (!file && !o.noGen) { try { const r = await fetch('/__forma_gen?name=' + encodeURIComponent(name) + '&params=' + encodeURIComponent(JSON.stringify(params)) + '&style=' + encodeURIComponent(o.style || 'nightHarbour')); if (r.ok) { index = null; const i2 = await getIndex(); file = i2 && i2[key]; } } catch (e) { /* no generator (static hosting): fall through */ } }
  if (!file) { console.error(`FORMA MISSING ${key}: run  node forma/cli.mjs build <spec>  (asset skipped, caller keeps its fallback)`); return null; }
  const mf = await (cache[file] = cache[file] || fetch('/assets/forma/' + file).then(r => r.json())), lods = Object.keys(mf.files).map(Number).sort();
  const load = (l) => (cache[mf.files[l]] = cache[mf.files[l]] || loader.loadAsync('/assets/forma/' + mf.files[l]).then(g => g.scene));
  const mk = async (l) => { const s = (await load(l)).clone(true); s.traverse(m => m.isMesh && styleMesh(m, o)); const w = new THREE.Group(); w.add(s); return w; };
  const g = new THREE.Group(); g.name = name; let inner;
  if (o.lod === undefined || o.lod === 'auto') { const L = new THREE.LOD(); const dist = o.lodDist || [0, 14, 40]; for (const l of lods) L.addLevel(await mk(l), dist[l] ?? dist[dist.length - 1]); inner = L; } else inner = await mk(lods.includes(o.lod) ? o.lod : lods[0]);
  inner.rotation.y = Math.PI; g.add(inner);   // front (+y Forma) -> +z
  const b = mf.bboxScene; g.userData = { manifest: mf, key, forma: true, size: new THREE.Vector3(b.max[0] - b.min[0], b.max[1] - b.min[1], b.max[2] - b.min[2]), top: mf.topY, bbox: b, collision: mf.collisionScene, model: 'forma:' + name };
  if (o.lights) for (const L of mf.lights || []) { const pl = new THREE.PointLight(L.color, L.intensity * (o.lightScale ?? 1), L.distance, 1.6); pl.position.set(-L.pos[0], L.pos[2], L.pos[1]); g.add(pl); }
  return g; }
// place on the world: x,z plan position; the asset's z=0 contact goes at world y (default: World.height)
export function placeForma(g, W, x, z, { y, yaw = 0, scale = 1 } = {}) { g.rotation.y = yaw; g.scale.setScalar(scale); g.position.set(x, y ?? (W ? W.height(x, z) : 0), z); return g; }
// register collision from the manifest: solid -> obstacle (cover/blocks), walkable -> World surface at its top
export function registerForma(W, g, { cover, blocks } = {}) { g.updateMatrixWorld(true); const out = [];
  for (const c of g.userData.collision || []) { const b = new THREE.Box3(new THREE.Vector3(...c.box[0]), new THREE.Vector3(...c.box[1])).applyMatrix4(g.matrixWorld);
    if (c.kind === 'walkable') out.push(W.addSurface(b, b.max.y)); else { const ob = { obj: g, box: b, name: g.name, top: b.max.y - W.height((b.min.x + b.max.x) / 2, (b.min.z + b.max.z) / 2), cover: cover ?? !!c.cover, blocks: blocks ?? true }; W.obstacles.push(ob); out.push(ob); } } return out; }
