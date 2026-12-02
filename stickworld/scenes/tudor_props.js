// Props for the ice-trade story: ice blocks (translucent blue, bevelled, with a bright edge), stacks, sawdust, pier, dock goods.
const M = (T, color, o = {}) => new T.MeshStandardMaterial(Object.assign({ color, roughness: 0.7 }, o));
const add = (g, m, pos = [0, 0, 0], rot = [0, 0, 0]) => { m.position.set(...pos); m.rotation.set(...rot); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
// one block of cut ice: 0.55 x 0.4 x 0.4 m (they were cut in ~50 cm blocks), pale blue, glassy, slightly cloudy core
export function iceBlock(T, { w = 0.55, h = 0.4, d = 0.4, melt = 0 } = {}) { const g = new T.Group(), k = 1 - 0.18 * melt;
  add(g, new T.Mesh(new RoundedBoxGeometry(w * k, h * k, d * k, 3, 0.035), new T.MeshPhysicalMaterial({ color: '#a8def2', roughness: 0.08, metalness: 0, transmission: 0.25, transparent: true, opacity: 0.88, clearcoat: 1, ior: 1.31, emissive: '#2a6a88', emissiveIntensity: 0.25 })), [0, h * k / 2, 0]);
  add(g, new T.Mesh(new T.BoxGeometry(w * k * 0.7, h * k * 0.6, d * k * 0.7), new T.MeshBasicMaterial({ color: '#e8f8ff', transparent: true, opacity: 0.25 })), [0, h * k / 2, 0]);   // cloudy core
  g.userData.top = h * k; return g; }
// a stack of blocks, brick-bonded: cols x rows x layers
export function iceStack(T, { cols = 3, rows = 2, layers = 3, melt = 0 } = {}) { const g = new T.Group();
  for (let l = 0; l < layers; l++) for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) { const b = iceBlock(T, { melt }); b.position.set((c - (cols - 1) / 2) * 0.58 + (l % 2) * 0.12, l * 0.4, (r - (rows - 1) / 2) * 0.42); g.add(b); }
  g.userData.top = layers * 0.4; return g; }
// sawdust: a low mound of pale warm particles (cone + noisy bumps) and loose scatter
export function sawdustPile(T, { r = 0.9, h = 0.5 } = {}) { const g = new T.Group(), c = '#d9b878';
  add(g, new T.Mesh(new T.ConeGeometry(r, h, 24, 6), M(T, c, { roughness: 1 })), [0, h / 2, 0]);
  for (let i = 0; i < 160; i++) { const a = i * 2.4, rr = r * (0.1 + 0.85 * ((i * 37) % 100) / 100); add(g, new T.Mesh(new T.SphereGeometry(0.02 + 0.015 * ((i * 13) % 5) / 5, 5, 4), M(T, i % 3 ? c : '#c8a060', { roughness: 1 })), [Math.cos(a) * rr, h * (1 - rr / r) * 0.9 + 0.04, Math.sin(a) * rr]); }
  g.userData.top = h; return g; }
// a ice block packed in a sawdust-lined crate (the explanation shot)
export function icePacked(T) { const g = new T.Group();
  add(g, new T.Mesh(new T.BoxGeometry(0.95, 0.12, 0.75), M(T, '#8a5a30')), [0, 0.06, 0]);
  for (const [x, z, w, d] of [[-0.45, 0, 0.06, 0.75], [0.45, 0, 0.06, 0.75], [0, -0.35, 0.95, 0.06], [0, 0.35, 0.95, 0.06]]) add(g, new T.Mesh(new T.BoxGeometry(w, 0.7, d), M(T, '#9a6a3a')), [x, 0.4, z]);
  add(g, new T.Mesh(new T.BoxGeometry(0.84, 0.5, 0.64), M(T, '#d9b878', { roughness: 1 })), [0, 0.3, 0]);
  const b = iceBlock(T, { w: 0.62, h: 0.46, d: 0.46 }); b.position.set(0, 0.56 - 0.0, 0); g.add(b); g.userData.top = 1.05; return g; }
// pier: planks on piles reaching into the water, with bollards
export function pier(T, { len = 9, wid = 3, h = 0.35 } = {}) { const g = new T.Group();
  add(g, new T.Mesh(new T.BoxGeometry(wid, 0.12, len), M(T, '#7a5a38', { roughness: 0.9 })), [0, h, len / 2]);
  for (let z = 0.4; z < len; z += 1.1) { add(g, new T.Mesh(new T.BoxGeometry(wid - 0.06, 0.04, 0.02), M(T, '#3a2a1a')), [0, h + 0.07, z]); for (const x of [-wid / 2 + 0.2, wid / 2 - 0.2]) add(g, new T.Mesh(new T.CylinderGeometry(0.1, 0.12, h + 0.5, 8), M(T, '#4a3220')), [x, (h - 0.5) / 2, z]); }
  for (const z of [1.2, len - 1.2]) for (const x of [-wid / 2 + 0.25, wid / 2 - 0.25]) add(g, new T.Mesh(new T.CylinderGeometry(0.1, 0.13, 0.42, 10), M(T, '#2a2a30', { metalness: 0.4 })), [x, h + 0.27, z]);
  g.userData.top = h + 0.06; return g; }
// sack of goods / spice, bale: dock dressing for Calcutta
export function sack(T, { color = '#d8c8a0' } = {}) { const g = new T.Group(); const m = add(g, new T.Mesh(new T.SphereGeometry(0.28, 12, 10), M(T, color, { roughness: 1 })), [0, 0.2, 0]); m.scale.set(1, 0.85, 0.75); add(g, new T.Mesh(new T.CylinderGeometry(0.06, 0.1, 0.12, 8), M(T, '#8a6a40')), [0, 0.42, 0]); return g; }
export function parasol(T, { color = '#d8402a' } = {}) { const g = new T.Group(); add(g, new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 2.1, 8), M(T, '#6a4a28')), [0, 1.05, 0]);
  add(g, new T.Mesh(new T.ConeGeometry(1.05, 0.38, 16, 1, true), new T.MeshStandardMaterial({ color, side: 2, roughness: 0.8 })), [0, 2.08, 0]); return g; }
