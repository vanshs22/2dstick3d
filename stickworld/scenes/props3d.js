// 3D prop library: every object is built as real volumes (depth, overhangs, recessed openings, bevels) so the ink pass
// finds silhouettes and creases and the key light makes form shadows. Real-world scale in metres (see SCENE_LOGIC §4).
// All builders: (THREE, opts) -> THREE.Group (not added to the scene; caller places it).
import { tex } from './lib.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const M = (THREE, color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.85 }, o));
function mesh(THREE, geo, mat, pos = [0, 0, 0], rot = [0, 0, 0]) { const m = new THREE.Mesh(geo, mat); m.position.set(...pos); m.rotation.set(...rot); m.castShadow = m.receiveShadow = true; return m; }
const Box = (THREE, w, h, d) => new THREE.BoxGeometry(w, h, d);
function textTex(THREE, lines, { bg = '#f2e8cc', fg = '#2a1a14', w = 512, h = 256, font = 'Georgia', border = '#6a3a20' } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  g.fillStyle = bg; g.fillRect(0, 0, w, h); g.strokeStyle = border; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
  g.fillStyle = 'rgba(0,0,0,.06)'; for (let i = 0; i < 300; i++) g.fillRect(Math.random() * w, Math.random() * h, 3, 1); // grain
  g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle';
  const n = lines.length; lines.forEach((t, i) => { const fs = Math.min(h / (n + 0.6), (w * 1.6) / Math.max(4, t.length)); g.font = `bold ${fs}px ${font}`; g.fillText(t, w / 2, h * (i + 0.8) / (n + 0.6)); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------- building: storeys, clapboard/brick walls, recessed framed windows, door with step, eaves, roof, chimney, optional porch + sign
export function building(THREE, o = {}) {
  const { w = 6, d = 6, floors = 2, color = '#c9b48a', trim = '#efe6d8', roof = '#6a3a2a', wall = 'clap', lit = 0, door = '#5a3a28', porch = false, sign = null, snow = false } = o;
  const g = new THREE.Group(), H = floors * 3;
  const wt = tex(THREE, wall === 'brick' ? 'planks' : 'clap', { base: color, seam: 'rgba(0,0,0,.35)', n: wall === 'brick' ? 24 : 18 });
  const wallMat = new THREE.MeshStandardMaterial({ map: wt, roughness: 0.9 }); wt.repeat.set(w / 3, H / 3);
  g.add(mesh(THREE, Box(THREE, w, H, d), wallMat, [0, H / 2, 0]));
  g.add(mesh(THREE, Box(THREE, w + 0.2, 0.25, d + 0.2), M(THREE, trim), [0, 0.12, 0]));                 // plinth
  for (let f = 1; f < floors; f++) g.add(mesh(THREE, Box(THREE, w + 0.12, 0.14, d + 0.12), M(THREE, trim), [0, f * 3, 0])); // belt course
  // roof: gable with overhang (eaves), plus snow cap
  const rh = Math.min(w, d) * 0.42, roofGeo = new THREE.CylinderGeometry(0.01, (Math.max(w, d) + 0.9) * 0.71, rh, 4, 1);
  const r = mesh(THREE, roofGeo, M(THREE, snow ? '#eef2fb' : roof), [0, H + rh / 2, 0], [0, Math.PI / 4, 0]); r.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); g.add(r);
  g.add(mesh(THREE, Box(THREE, 0.6, 1.6, 0.6), M(THREE, '#8a4a3a'), [w * 0.25, H + rh * 0.6, -d * 0.15]));  // chimney
  // windows on the front face (-z): frame proud of the wall, glass recessed, sill below
  const glass = lit ? M(THREE, '#ffd38a', { emissive: '#ffb050', emissiveIntensity: lit }) : M(THREE, '#3a4a60', { roughness: 0.2, metalness: 0.3 });
  const cols = Math.max(1, Math.floor(w / 2));
  for (let f = 0; f < floors; f++) for (let k = 0; k < cols; k++) {
    const x = -w / 2 + (k + 0.5) * (w / cols); if (f === 0 && k === Math.floor(cols / 2)) continue;  // door bay
    const y = f * 3 + 1.7, z = -d / 2;
    g.add(mesh(THREE, Box(THREE, 1.0, 1.35, 0.12), M(THREE, trim), [x, y, z - 0.03]));
    g.add(mesh(THREE, Box(THREE, 0.8, 1.15, 0.1), glass, [x, y, z - 0.01]));
    g.add(mesh(THREE, Box(THREE, 0.06, 1.15, 0.14), M(THREE, trim), [x, y, z - 0.05])); g.add(mesh(THREE, Box(THREE, 0.8, 0.06, 0.14), M(THREE, trim), [x, y, z - 0.05]));
    g.add(mesh(THREE, Box(THREE, 1.2, 0.1, 0.25), M(THREE, trim), [x, y - 0.72, z - 0.1]));          // sill
  }
  const dx = -w / 2 + (Math.floor(cols / 2) + 0.5) * (w / cols);
  g.add(mesh(THREE, Box(THREE, 1.3, 2.4, 0.14), M(THREE, trim), [dx, 1.2, -d / 2 - 0.03]));
  g.add(mesh(THREE, Box(THREE, 1.05, 2.15, 0.1), M(THREE, door), [dx, 1.1, -d / 2 - 0.05]));
  g.add(mesh(THREE, new THREE.SphereGeometry(0.05, 8, 6), M(THREE, '#d8b040', { metalness: 0.8 }), [dx + 0.38, 1.05, -d / 2 - 0.12]));
  g.add(mesh(THREE, Box(THREE, 1.6, 0.18, 0.6), M(THREE, '#8a8070'), [dx, 0.09, -d / 2 - 0.3]));         // step
  if (porch) { g.add(mesh(THREE, Box(THREE, w, 0.12, 2.2), M(THREE, '#8a6040'), [0, 0.35, -d / 2 - 1.1]));
    g.add(mesh(THREE, Box(THREE, w + 0.3, 0.12, 2.5), M(THREE, roof), [0, 2.9, -d / 2 - 1.2], [0.12, 0, 0]));
    for (const x of [-w / 2 + 0.15, w / 2 - 0.15]) g.add(mesh(THREE, new THREE.CylinderGeometry(0.08, 0.08, 2.55, 8), M(THREE, trim), [x, 1.6, -d / 2 - 2.1])); }
  if (sign) { const s = signBoard(THREE, { lines: [sign], w: Math.min(w * 0.8, 4), h: 0.8 }); s.position.set(0, 3 * Math.min(floors, 1) - 0.2, -d / 2 - 0.12); g.add(s); }
  return g;
}

// ---------- 1930s-style rounded car: body, cabin, fenders, wheels with hubcaps, headlights, bumpers
export function car(THREE, o = {}) {
  const { color = '#d8a030', chrome = '#d8dde4' } = o, g = new THREE.Group(), body = M(THREE, color, { roughness: 0.35, metalness: 0.2 });
  const main = mesh(THREE, new THREE.CapsuleGeometry(0.55, 2.6, 6, 16), body, [0, 0.75, 0], [0, 0, Math.PI / 2]); main.scale.set(1, 1, 1.45); g.add(main);
  const cab = mesh(THREE, new THREE.SphereGeometry(0.9, 18, 12), body, [-0.25, 1.15, 0]); cab.scale.set(1.15, 0.6, 0.85); g.add(cab);
  const glass = M(THREE, '#8ab4d8', { roughness: 0.1, metalness: 0.5 });
  for (const z of [-0.62, 0.62]) { const w = mesh(THREE, new THREE.BoxGeometry(1.1, 0.35, 0.04), glass, [-0.25, 1.32, z]); g.add(w); }
  for (const [x, z] of [[1.05, -0.72], [1.05, 0.72], [-1.15, -0.72], [-1.15, 0.72]]) {
    const fender = mesh(THREE, new THREE.SphereGeometry(0.48, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), body, [x, 0.42, z]); fender.scale.set(1.3, 1, 0.75); g.add(fender);
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.36, 0.36, 0.26, 18), M(THREE, '#1a1a1a'), [x, 0.36, z], [Math.PI / 2, 0, 0]));
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.17, 0.17, 0.28, 14), M(THREE, chrome, { metalness: 0.9, roughness: 0.2 }), [x, 0.36, z], [Math.PI / 2, 0, 0]));
  }
  for (const z of [-0.42, 0.42]) g.add(mesh(THREE, new THREE.SphereGeometry(0.14, 12, 8), M(THREE, '#fff6d0', { emissive: '#fff0c0', emissiveIntensity: o.lights ? 3 : 0.2 }), [1.95, 0.85, z]));
  for (const x of [2.05, -2.05]) g.add(mesh(THREE, Box(THREE, 0.12, 0.14, 1.7), M(THREE, chrome, { metalness: 0.9, roughness: 0.25 }), [x, 0.45, 0]));
  return g; // length ~4.3 m along x
}

// ---------- sign board on posts (readable text, unlit face so it stays legible), with bevelled frame
export function signBoard(THREE, o = {}) {
  const { lines = ['SIGN'], w = 2, h = 1, post = 0, bg, fg, border } = o, g = new THREE.Group();
  const face = new THREE.MeshBasicMaterial({ map: textTex(THREE, lines, { bg, fg, border }) });
  g.add(mesh(THREE, Box(THREE, w + 0.12, h + 0.12, 0.12), M(THREE, border || '#6a3a20'), [0, post + h / 2, 0.04]));
  const f = mesh(THREE, new THREE.PlaneGeometry(w, h), face, [0, post + h / 2, -0.03], [0, Math.PI, 0]); g.add(f);
  if (post) for (const x of [-w * 0.4, w * 0.4]) g.add(mesh(THREE, Box(THREE, 0.1, post + h * 0.6, 0.1), M(THREE, '#4a3a2a'), [x, (post + h * 0.6) / 2, 0.12]));
  return g;
}

// ---------- tree: tapered trunk with real branches, leaf clusters at branch ends (irregular, not lollipops)
export function tree(THREE, o = {}) {
  const { h = 7, leaf = '#4f8a32', bark = '#5a4030', kind = 'oak', seed = Math.random() } = o, g = new THREE.Group();
  let s = Math.floor(seed * 1e6) || 1; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const barkM = M(THREE, bark, { roughness: 1 }), leafM = M(THREE, leaf, { roughness: 0.9, flatShading: true }), leafDark = M(THREE, new THREE.Color(leaf).multiplyScalar(0.62).getStyle(), { roughness: 1, flatShading: true });
  if (kind === 'pine') {
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.12, 0.22, h * 0.35, 8), barkM, [0, h * 0.17, 0]));
    for (let i = 0; i < 4; i++) g.add(mesh(THREE, new THREE.ConeGeometry(h * (0.28 - i * 0.05), h * 0.32, 9), leafM, [0, h * (0.32 + i * 0.16), 0], [0, r(), 0]));
    return g;
  }
  const trunkH = h * 0.45; g.add(mesh(THREE, new THREE.CylinderGeometry(h * 0.025, h * 0.045, trunkH, 9), barkM, [0, trunkH / 2, 0]));
  for (let i = 0; i < 5; i++) {
    const a = i / 5 * Math.PI * 2 + r(), tilt = 0.5 + r() * 0.45, L = h * (0.28 + r() * 0.15);
    const b = mesh(THREE, new THREE.CylinderGeometry(h * 0.008, h * 0.02, L, 6), barkM, [0, 0, 0]);
    b.position.set(Math.sin(a) * Math.sin(tilt) * L / 2, trunkH * (0.85 + r() * 0.2) + Math.cos(tilt) * L / 2, Math.cos(a) * Math.sin(tilt) * L / 2);
    b.rotation.set(Math.cos(a) * tilt, 0, -Math.sin(a) * tilt); g.add(b);
    const tip = new THREE.Vector3(Math.sin(a) * Math.sin(tilt) * L, trunkH + Math.cos(tilt) * L, Math.cos(a) * Math.sin(tilt) * L);
    // many small clusters per branch, light on top, dark underneath: reads as foliage, not a lollipop
    for (let k = 0; k < 7; k++) { const up = r(); const c = mesh(THREE, new THREE.IcosahedronGeometry(h * (0.055 + r() * 0.05), 0), up > 0.45 ? leafM : leafDark,
      [tip.x + (r() - 0.5) * h * 0.26, tip.y + (up - 0.45) * h * 0.18, tip.z + (r() - 0.5) * h * 0.26]); c.scale.y = 0.75; c.rotation.set(r() * 3, r() * 3, 0); g.add(c); }
  }
  for (let k = 0; k < 6; k++) g.add(mesh(THREE, new THREE.IcosahedronGeometry(h * (0.08 + r() * 0.05), 0), k % 2 ? leafM : leafDark, [(r() - 0.5) * h * 0.2, trunkH + h * (0.25 + r() * 0.15), (r() - 0.5) * h * 0.2]));
  return g;
}

export function broom(THREE) { const g = new THREE.Group();
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.018, 0.018, 1.3, 8), M(THREE, '#b08040'), [0, 0.85, 0]));
  const head = mesh(THREE, new THREE.ConeGeometry(0.16, 0.35, 10, 1, true), M(THREE, '#d8b860', { side: 2 }), [0, 0.17, 0]); head.scale.z = 0.4; g.add(head);
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.06, 0.06, 0.05, 10), M(THREE, '#8a2020'), [0, 0.36, 0])); return g; }
export function bench(THREE, o = {}) { const { w = 1.6 } = o, g = new THREE.Group(), wood = M(THREE, o.color || '#9a6a3a');
  for (let k = 0; k < 3; k++) g.add(mesh(THREE, Box(THREE, w, 0.05, 0.12), wood, [0, 0.45, -0.15 + k * 0.15]));
  for (let k = 0; k < 2; k++) g.add(mesh(THREE, Box(THREE, w, 0.12, 0.04), wood, [0, 0.62 + k * 0.17, 0.24], [-0.15, 0, 0]));
  for (const x of [-w / 2 + 0.1, w / 2 - 0.1]) for (const z of [-0.15, 0.2]) g.add(mesh(THREE, Box(THREE, 0.06, 0.45, 0.06), M(THREE, '#3a3a3a'), [x, 0.22, z]));
  g.userData.seat = { h: 0.45 }; return g; }
export function lampPost(THREE, o = {}) { const g = new THREE.Group(), iron = M(THREE, '#2a2a30', { metalness: 0.5, roughness: 0.5 });
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.06, 0.1, 4, 10), iron, [0, 2, 0])); g.add(mesh(THREE, new THREE.CylinderGeometry(0.16, 0.2, 0.3, 10), iron, [0, 0.15, 0]));
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.15, 0.25, 0.45, 6), M(THREE, '#ffe0a0', { emissive: '#ffc060', emissiveIntensity: o.on ? 4 : 0.2 }), [0, 4.2, 0]));
  g.add(mesh(THREE, new THREE.ConeGeometry(0.32, 0.25, 6), iron, [0, 4.55, 0]));
  if (o.on) { const L = new THREE.PointLight(0xffb060, o.on * 10, 14, 1.6); L.position.set(0, 4.1, 0); g.add(L); } return g; }
export function fence(THREE, o = {}) { const { len = 6, h = 1.0, color = '#efe6d8', picket = true } = o, g = new THREE.Group(), m = M(THREE, color);
  for (const y of [h * 0.3, h * 0.8]) g.add(mesh(THREE, Box(THREE, len, 0.08, 0.05), m, [0, y, 0]));
  for (let x = -len / 2; x <= len / 2; x += picket ? 0.18 : 2) g.add(mesh(THREE, picket ? new THREE.CylinderGeometry(0.035, 0.035, h, 4) : Box(THREE, 0.1, h + 0.2, 0.1), m, [x, h / 2, 0.04]));
  return g; }
export function bush(THREE, o = {}) { const g = new THREE.Group(), m = M(THREE, o.color || '#3f7a2e', { flatShading: true });
  for (let i = 0; i < 5; i++) g.add(mesh(THREE, new THREE.IcosahedronGeometry(0.35 + Math.random() * 0.2, 1), m, [(Math.random() - 0.5) * 0.8, 0.3 + Math.random() * 0.25, (Math.random() - 0.5) * 0.5])); return g; }
export function barrel(THREE) { const g = new THREE.Group(); g.add(mesh(THREE, new THREE.CylinderGeometry(0.28, 0.25, 0.85, 14), M(THREE, '#8a5a30'), [0, 0.42, 0]));
  for (const y of [0.15, 0.7]) g.add(mesh(THREE, new THREE.TorusGeometry(0.285, 0.02, 6, 20), M(THREE, '#3a3a3a', { metalness: 0.6 }), [0, y, 0], [Math.PI / 2, 0, 0])); return g; }
export function crate(THREE) { const g = new THREE.Group(); g.add(mesh(THREE, Box(THREE, 0.6, 0.6, 0.6), M(THREE, '#b08850'), [0, 0.3, 0]));
  for (const s of [-1, 1]) g.add(mesh(THREE, Box(THREE, 0.62, 0.08, 0.62), M(THREE, '#8a6a3a'), [0, 0.3 + s * 0.22, 0])); return g; }
export function mailbox(THREE) { const g = new THREE.Group(); g.add(mesh(THREE, Box(THREE, 0.08, 1.1, 0.08), M(THREE, '#5a4030'), [0, 0.55, 0]));
  g.add(mesh(THREE, new THREE.CapsuleGeometry(0.14, 0.3, 4, 10), M(THREE, '#3a5a9a'), [0, 1.2, 0], [0, 0, Math.PI / 2])); return g; }
export function wallLamp(THREE, o = {}) { const g = new THREE.Group(); g.add(mesh(THREE, Box(THREE, 0.06, 0.06, 0.3), M(THREE, '#2a2a2a'), [0, 0, 0.15]));
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.1, 0.13, 0.28, 6), M(THREE, '#ffe0a0', { emissive: '#ffb050', emissiveIntensity: 1.3 }), [0, -0.12, 0.3]));
  g.add(mesh(THREE, new THREE.ConeGeometry(0.16, 0.12, 6), M(THREE, '#2a2a2a'), [0, 0.06, 0.3]));
  const L = new THREE.PointLight(0xffa850, (o.k || 1) * 4, 6, 1.6); L.position.set(0, -0.15, 0.4); g.add(L); return g; }

// ---------- trees scattered on terrain, avoiding skip(x,z) zones (paths, the action area)
export function scatterTrees(THREE, scene, n, { x0, x1, z0, z1 }, heightAt = () => 0, { scale = [0.5, 0.9], skip = null, kind = 'oak', leaf = '#4f8a32', seed = 1 } = {}) {
  let s = seed * 9973 + 7; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < n; i++) { const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0); if (skip && skip(x, z)) continue;
    const t = tree(THREE, { h: 7 * (scale[0] + r() * (scale[1] - scale[0])), kind, leaf, seed: r() }); t.position.set(x, heightAt(x, z), z); t.rotation.y = r() * 6.3; scene.add(t); }
}

// ---------- roller-coaster loop: 2 rail pairs, ties, zig-zag lattice between inner/outer rails, cross braces, X-braced towers.
// shape: 'bent' = the squarish "bent loop" of the reference; 'round' = circle. Size in metres; origin at the bottom centre.
export function coasterLoop(THREE, { w = 12, h = 14, gauge = 1, shape = 'bent', color = '#5a3a2a', brace = '#6a3a26' } = {}) {
  const g = new THREE.Group(), pw = shape === 'bent' ? 0.45 : 1, pts = [];
  for (let k = 0; k <= 72; k++) { const a = k / 72 * Math.PI * 2, sx = Math.sign(Math.sin(a)) * Math.abs(Math.sin(a)) ** pw, sy = Math.sign(Math.cos(a)) * Math.abs(Math.cos(a)) ** pw;
    pts.push(new THREE.Vector3(sx * w / 2, h / 2 - sy * h / 2, Math.sin(a * 0.5) * 0.4)); }
  const curve = new THREE.CatmullRomCurve3(pts, true), cy = h / 2;
  const rail = (sc, dz, t) => { const p = curve.getPointAt(((t % 1) + 1) % 1); return new THREE.Vector3(p.x * sc, cy + (p.y - cy) * sc, p.z + dz); };
  const steel = M(THREE, color, { roughness: 0.55, metalness: 0.45 }), bm = M(THREE, brace, { roughness: 0.7, metalness: 0.3 });
  for (const sc of [1, 1.07]) for (const dz of [-gauge / 2, gauge / 2]) { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p.x * sc, cy + (p.y - cy) * sc, p.z + dz)), true); g.add(mesh(THREE, new THREE.TubeGeometry(c, 300, 0.09, 8, true), steel)); }
  const strut = (A, B, rad = 0.035, m = bm) => { const d = new THREE.Vector3().subVectors(B, A), s = mesh(THREE, new THREE.CylinderGeometry(rad, rad, d.length(), 5), m);
    s.position.copy(A).addScaledVector(d, 0.5); s.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); g.add(s); };
  for (let k = 0; k < 120; k++) { const t = k / 120, t2 = (k + 0.5) / 120;
    for (const dz of [-gauge / 2, gauge / 2]) strut(rail(1, dz, t), rail(1.07, dz, t2));
    if (k % 3 === 0) strut(rail(1.07, -gauge / 2, t), rail(1.07, gauge / 2, t), 0.05, M(THREE, '#3a2a20')); }
  for (const x of [-w / 2 - 0.6, w / 2 + 0.6]) { for (const dz of [-0.4, 0.4]) strut(new THREE.Vector3(x, 0, dz), new THREE.Vector3(x, h * 0.8, dz), 0.07, steel);
    for (let y = 0.4; y < h * 0.8 - 1; y += 1.4) { strut(new THREE.Vector3(x, y, -0.4), new THREE.Vector3(x, y + 1.4, 0.4)); strut(new THREE.Vector3(x, y, 0.4), new THREE.Vector3(x, y + 1.4, -0.4)); } }
  return g;
}

// ================= KITCHEN FITTINGS (procedural: the scan library has no counters/sink/fridge) =================
// kitchenRun: a run of base cabinets (doors, handles, plinth), worktop with front lip, tiled splashback; optional sink;
// `gaps` leave room for appliances (stove) placed separately. Origin: back-left-bottom of the run at x=0..len, z=0..depth.
export function kitchenRun(THREE, { len = 4, depth = 0.62, h = 0.9, body = '#e8e0cc', door = '#7a9a8a', top = '#d9cdb5', tile = '#eef2ee', gaps = [], sink = null, splash = 0.6, lowSplash = null } = {}) {   // lowSplash [x, w]: under a window the tiles stop at 0.2 m
  const g = new THREE.Group(), inGap = (x) => gaps.some(([gx, gw]) => Math.abs(x - gx) < gw / 2 + 0.02);
  const tileT = tex(THREE, 'tiles', { base: tile, seam: '#b8bcb8' }); tileT.repeat.set(len * 4, splash * 4);
  const tm = new THREE.MeshStandardMaterial({ map: tileT, roughness: 0.4 }), seg = (x0, x1, sh) => { if (x1 > x0) g.add(mesh(THREE, Box(THREE, x1 - x0, sh, 0.02), tm, [(x0 + x1) / 2, h + 0.04 + sh / 2, 0.01])); };
  if (lowSplash) { const a = lowSplash[0] - lowSplash[1] / 2, b = lowSplash[0] + lowSplash[1] / 2; seg(0, a, splash); seg(a, b, 0.2); seg(b, len, splash); } else seg(0, len, splash);
  for (let x = 0.3; x < len; x += 0.6) { if (inGap(x)) continue;                                                   // one 60 cm unit
    g.add(mesh(THREE, Box(THREE, 0.6, h - 0.1, depth - 0.04), M(THREE, body), [x, 0.1 + (h - 0.1) / 2, depth / 2]));
    g.add(mesh(THREE, Box(THREE, 0.56, h - 0.2, 0.025), M(THREE, door), [x, 0.1 + (h - 0.2) / 2 + 0.03, depth - 0.01]));
    g.add(mesh(THREE, Box(THREE, 0.14, 0.022, 0.03), M(THREE, '#c8b070', { metalness: 0.6, roughness: 0.3 }), [x, h - 0.17, depth + 0.02]));    // handle
    g.add(mesh(THREE, Box(THREE, 0.6, 0.1, depth - 0.1), M(THREE, '#3a3028'), [x, 0.05, depth / 2 - 0.04])); }       // plinth
  for (let x0 = 0, i = 0; x0 < len; i++) {                                                                          // worktop pieces between gaps
    const gp = gaps.filter(([gx]) => gx > x0).sort((a, b) => a[0] - b[0])[0], x1 = gp ? gp[0] - gp[1] / 2 : len;
    if (x1 > x0 + 0.05) g.add(mesh(THREE, Box(THREE, x1 - x0, 0.04, depth + 0.03), M(THREE, top, { roughness: 0.45 }), [(x0 + x1) / 2, h + 0.02, depth / 2 + 0.015]));
    x0 = gp ? gp[0] + gp[1] / 2 : len; if (i > 10) break; }
  if (sink !== null) {                                                                                             // inset steel basin + tap
    g.add(mesh(THREE, Box(THREE, 0.62, 0.05, 0.46), M(THREE, '#b8bcc4', { metalness: 0.7, roughness: 0.25 }), [sink, h + 0.025, depth / 2]));
    g.add(mesh(THREE, Box(THREE, 0.52, 0.02, 0.38), M(THREE, '#5a6068', { metalness: 0.6, roughness: 0.3 }), [sink, h + 0.04, depth / 2]));
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.018, 0.022, 0.16, 10), M(THREE, '#d0d4da', { metalness: 0.9, roughness: 0.2 }), [sink, h + 0.09, 0.1]));   // low tap: stays under a window sill
    const spout = mesh(THREE, new THREE.TorusGeometry(0.09, 0.016, 8, 16, Math.PI), M(THREE, '#d0d4da', { metalness: 0.9, roughness: 0.2 }), [sink, h + 0.17, 0.19], [0, Math.PI / 2, 0]); g.add(spout); }
  g.userData.top = h + 0.04; g.userData.kind = 'counter';
  return g;
}
// wall cabinets above a run (leave the stove's hood zone and the window free with `skip`)
export function wallCabinets(THREE, { len = 4, depth = 0.34, h = 0.7, y = 1.5, body = '#e8e0cc', door = '#7a9a8a', skip = [] } = {}) {
  const g = new THREE.Group();
  for (let x = 0.3; x < len; x += 0.6) { if (skip.some(([sx, sw]) => Math.abs(x - sx) < sw / 2 + 0.25)) continue;
    g.add(mesh(THREE, Box(THREE, 0.6, h, depth), M(THREE, body), [x, y + h / 2, depth / 2]));
    g.add(mesh(THREE, Box(THREE, 0.56, h - 0.06, 0.022), M(THREE, door), [x, y + h / 2, depth + 0.01]));
    g.add(mesh(THREE, Box(THREE, 0.022, 0.14, 0.03), M(THREE, '#c8b070', { metalness: 0.6, roughness: 0.3 }), [x + 0.22, y + 0.12, depth + 0.03])); }
  return g;
}
export function fridge(THREE, { color = '#eef0ec' } = {}) {   // 1950s fridge: body, freezer + main door (gaps, seals), chrome handles, hinges, badge, vent grille, feet
  const g = new THREE.Group(), w = 0.72, d = 0.66, h = 1.72, body = M(THREE, color, { roughness: 0.3 }), chrome = M(THREE, '#d0d4da', { metalness: 0.85, roughness: 0.2 }), dark = M(THREE, '#2a2a2a');
  g.add(mesh(THREE, new RoundedBoxGeometry(w, h - 0.08, d, 3, 0.06), body, [0, 0.08 + (h - 0.08) / 2, 0]));
  const fz = h * 0.68;                                                                                            // freezer door split line
  for (const [y0, y1] of [[0.12, fz - 0.01], [fz + 0.01, h - 0.03]]) {                                           // two doors standing proud, with seals
    g.add(mesh(THREE, new RoundedBoxGeometry(w - 0.03, y1 - y0, 0.05, 2, 0.02), body, [0, (y0 + y1) / 2, d / 2 + 0.02]));
    g.add(mesh(THREE, Box(THREE, w - 0.05, 0.008, 0.06), dark, [0, y0, d / 2 + 0.01])); }
  g.add(mesh(THREE, Box(THREE, 0.035, 0.42, 0.05), chrome, [w / 2 - 0.09, fz - 0.32, d / 2 + 0.07]));               // main handle
  g.add(mesh(THREE, Box(THREE, 0.035, 0.2, 0.05), chrome, [w / 2 - 0.09, fz + 0.18, d / 2 + 0.07]));                // freezer handle
  for (const y of [0.25, fz - 0.1, fz + 0.1, h - 0.15]) g.add(mesh(THREE, Box(THREE, 0.03, 0.07, 0.04), chrome, [-w / 2 + 0.03, y, d / 2 + 0.04]));   // hinges
  g.add(mesh(THREE, Box(THREE, 0.16, 0.035, 0.01), chrome, [0, h - 0.12, d / 2 + 0.05]));                            // badge
  for (let k = 0; k < 5; k++) g.add(mesh(THREE, Box(THREE, w - 0.12, 0.01, 0.01), dark, [0, 0.03 + k * 0.016, d / 2 - 0.02]));   // vent grille
  for (const x of [-w / 2 + 0.06, w / 2 - 0.06]) g.add(mesh(THREE, new THREE.CylinderGeometry(0.025, 0.03, 0.06, 10), chrome, [x, 0.03, d / 2 - 0.08]));
  g.userData.kind = 'fridge'; return g;
}
// curtains: two gathered panels + rod (for a window of width w, height h)
export function curtains(THREE, { w = 1.4, h = 1.3, color = '#e8a0a0' } = {}) {
  const g = new THREE.Group(), cm = M(THREE, color, { roughness: 0.95, side: 2 });
  for (const s of [-1, 1]) { const geo = new THREE.PlaneGeometry(w * 0.3, h, 10, 1), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 40) * 0.025); geo.computeVertexNormals();
    g.add(mesh(THREE, geo, cm, [s * (w / 2 + 0.02), h / 2, 0.05])); }
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.012, 0.012, w + 0.6, 8), M(THREE, '#8a6a40'), [0, h + 0.03, 0.06], [0, 0, Math.PI / 2]));
  return g;
}
// utensil rail with hanging ladles/spatulas
export function utensilRail(THREE, { len = 0.8 } = {}) {
  const g = new THREE.Group(), steel = M(THREE, '#c0c4ca', { metalness: 0.8, roughness: 0.3 }), wood = M(THREE, '#9a6a3a');
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.01, 0.01, len, 8), steel, [0, 0, 0.04], [0, 0, Math.PI / 2]));
  for (let i = 0; i < 5; i++) { const x = -len / 2 + 0.1 + i * (len - 0.2) / 4;
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.008, 0.008, 0.26, 6), i % 2 ? wood : steel, [x, -0.15, 0.05]));
    g.add(mesh(THREE, i % 2 ? Box(THREE, 0.06, 0.07, 0.01) : new THREE.SphereGeometry(0.035, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2), i % 2 ? wood : steel, [x, -0.3, 0.05], [Math.PI, 0, 0])); }
  return g;
}

// wall shelf with spice/storage jars (glass + coloured contents + lids)
export function jarShelf(THREE, { len = 0.9 } = {}) {
  const g = new THREE.Group(), wood = M(THREE, '#9a6a3a');
  g.add(mesh(THREE, Box(THREE, len, 0.03, 0.2), wood, [0, 0, 0.1]));
  for (const x of [-len / 2 + 0.05, len / 2 - 0.05]) g.add(mesh(THREE, Box(THREE, 0.03, 0.12, 0.18), wood, [x, -0.06, 0.09]));
  const fills = ['#c84a2a', '#e0b030', '#6a8a3a', '#f0e8d8', '#7a4a2a', '#d07030'];
  for (let i = 0; i < 6; i++) { const x = -len / 2 + 0.1 + i * (len - 0.2) / 5, hgt = 0.12 + (i % 3) * 0.03;
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.04, 0.04, hgt * 0.8, 14), M(THREE, fills[i], { roughness: 0.8 }), [x, 0.015 + hgt * 0.4, 0.1]));
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.045, 0.045, hgt, 14), new THREE.MeshStandardMaterial({ color: '#dff0f0', transparent: true, opacity: 0.35, roughness: 0.05 }), [x, 0.015 + hgt / 2, 0.1]));
    g.add(mesh(THREE, new THREE.CylinderGeometry(0.047, 0.047, 0.02, 14), M(THREE, i % 2 ? '#b03020' : '#d0d4da', { metalness: 0.4 }), [x, 0.025 + hgt, 0.1])); }
  return g;
}
// knife block with handles
export function knifeBlock(THREE) { const g = new THREE.Group();
  const b = mesh(THREE, Box(THREE, 0.12, 0.2, 0.15), M(THREE, '#8a5a30'), [0, 0.1, 0], [0.25, 0, 0]); g.add(b);
  for (let i = 0; i < 4; i++) g.add(mesh(THREE, Box(THREE, 0.022, 0.1, 0.03), M(THREE, '#1a1a1a'), [-0.04 + i * 0.027, 0.24, -0.02 + (i % 2) * 0.03], [0.25, 0, 0]));
  return g; }
// dish rack with plates standing in it
export function dishRack(THREE) { const g = new THREE.Group(), wire = M(THREE, '#c8ccd0', { metalness: 0.7, roughness: 0.3 });
  g.add(mesh(THREE, Box(THREE, 0.42, 0.02, 0.3), wire, [0, 0.01, 0]));
  for (let i = 0; i < 6; i++) { const x = -0.16 + i * 0.065; g.add(mesh(THREE, new THREE.CylinderGeometry(0.11, 0.11, 0.012, 24), M(THREE, i % 2 ? '#f4f0e8' : '#a8c8d8', { roughness: 0.3 }), [x, 0.12, 0], [0, 0, Math.PI / 2])); }
  return g; }
// two pans hanging on a wall rail
export function hangingPans(THREE) { const g = new THREE.Group(), cu = M(THREE, '#b8703a', { metalness: 0.7, roughness: 0.35 }), iron = M(THREE, '#2a2a2a', { metalness: 0.4 });
  g.add(mesh(THREE, new THREE.CylinderGeometry(0.01, 0.01, 0.7, 8), M(THREE, '#c0c4ca', { metalness: 0.8 }), [0, 0, 0.03], [0, 0, Math.PI / 2]));
  for (const [x, r, m] of [[-0.18, 0.13, cu], [0.18, 0.1, iron]]) { g.add(mesh(THREE, Box(THREE, 0.025, 0.2, 0.012), m, [x, -0.1, 0.04]));
    g.add(mesh(THREE, new THREE.CylinderGeometry(r, r * 0.9, 0.05, 24), m, [x, -0.2 - r, 0.05], [Math.PI / 2, 0, 0])); }
  return g; }
// tea towel hanging over a bar
export function teaTowel(THREE, { color = '#d84a4a' } = {}) { const g = new THREE.Group(), geo = new THREE.PlaneGeometry(0.28, 0.42, 6, 1), p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 22) * 0.012); geo.computeVertexNormals();
  const c = document.createElement('canvas'); c.width = 64; c.height = 96; const x = c.getContext('2d'); x.fillStyle = '#f4f0e8'; x.fillRect(0, 0, 64, 96); x.fillStyle = color; for (let k = 6; k < 64; k += 14) x.fillRect(k, 0, 5, 96); x.fillRect(0, 10, 64, 6); x.fillRect(0, 80, 64, 6);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  g.add(mesh(THREE, geo, new THREE.MeshStandardMaterial({ map: t, roughness: 0.95, side: 2 }), [0, -0.21, 0.03])); return g; }
