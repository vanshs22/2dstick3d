// Real-world models (Poly Haven, CC0, real metre scale) styled to sit in our toon world.
// Fetch first: python3 tools/fetch_model.py get <id> ...   Search: python3 tools/fetch_model.py search <words>
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const loader = new GLTFLoader(), cache = {};

// model(THREE, id, { height, scale, sat }) -> Group with its origin at the bottom centre (sits on whatever y you give it).
// height: force a real height in metres (only when the story needs a different size); otherwise the scanned scale is kept.
// real-world height ranges (m) by keyword in the model id. Scans are NOT reliably scaled (a 2.3 m 'chair', a 32 m 'pinnace'),
// so anything outside its range is rescaled to the middle of it. First matching keyword wins; add kinds as stories need them.
export const REAL_HEIGHT = [
  ['shell', 0.05, 0.12], ['anthurium', 0.25, 0.6], ['calathea', 0.25, 0.6], ['plate', 0.015, 0.05], ['bowl', 0.05, 0.15], ['kettle', 0.2, 0.3], ['buns', 0.05, 0.12], ['lime', 0.04, 0.07], ['spoon', 0.25, 0.35], ['teapot', 0.12, 0.22], ['tea_set', 0.1, 0.25], ['apple', 0.06, 0.1], ['onion', 0.06, 0.1], ['lemon', 0.05, 0.08], ['cup', 0.08, 0.12], ['jug', 0.18, 0.3], ['cutting_board', 0.015, 0.04], ['bucket', 0.25, 0.35],
  ['clock', 0.25, 0.45], ['basket', 0.1, 0.45], ['pot', 0.12, 0.3], ['pan', 0.05, 0.12], ['lifebuoy', 0.6, 0.8], ['lamp', 0.35, 0.9], ['lantern', 0.25, 0.45],
  ['stool', 0.45, 0.75], ['chair', 0.85, 1.05], ['armchair', 0.8, 1.0], ['sofa', 0.75, 0.95], ['table', 0.72, 0.8], ['desk', 0.72, 0.8], ['stove', 0.85, 0.95],
  ['shelf', 1.6, 2.0], ['cabinet', 0.8, 2.0], ['bed', 0.45, 1.2], ['barrel', 0.8, 1.0], ['crate', 0.4, 0.7],
  ['sapling', 0.4, 1.2], ['shrub', 0.5, 1.5], ['bush', 0.5, 1.5], ['island_tree', 6, 9], ['palm', 6, 9], ['tree', 5, 12],
  ['cannon', 0.7, 1.3], ['ladder', 2, 4], ['chest', 0.4, 0.7], ['truck', 1.0, 1.3], ['rocks_small', 0.3, 0.8], ['rock', 0.8, 2.5], ['boulder', 0.8, 2.5], ['pinnace', 1.2, 2.5], ['ship', 12, 35], ['car', 1.4, 1.7],
];
export function realHeight(id) { const k = id.toLowerCase(); const r = REAL_HEIGHT.find(([w]) => new RegExp(`(^|_)${w}(e?s)?(_|\\d|$)`).test(k)); return r ? [r[1], r[2]] : null; }   // whole words: 'car' must not match 'carved'
export async function model(THREE, id, { height, scale = 1, sat = 1.15 } = {}) {
  cache[id] = cache[id] || loader.loadAsync(`/assets/cache/models/${id}/${id}_1k.gltf`).then(g => g.scene);
  const o = (await cache[id]).clone(true);
  o.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true;
    // painted look: matte, no mirror metal, slightly richer colour (scans are greyish next to the toon world)
    m.material = m.material.clone(); m.material.roughness = Math.max(0.55, m.material.roughness ?? 1); m.material.metalness = Math.min(0.25, m.material.metalness ?? 0);
    if (m.material.color && sat !== 1) { const hsl = {}; m.material.color.getHSL(hsl); m.material.color.setHSL(hsl.h, Math.min(1, hsl.s * sat), hsl.l); } });
  const b = new THREE.Box3().setFromObject(o), sz = b.getSize(new THREE.Vector3());
  const rh = realHeight(id);
  if (!height && rh && (sz.y * scale < rh[0] || sz.y * scale > rh[1])) { height = (rh[0] + rh[1]) / 2; const k = height / (sz.y * scale);
    // a big correction means the scan is probably a different object (a throne, not a chair; a ship, not a dinghy): don't distort silently
    console.error(`${k < 0.5 || k > 2 ? 'MODEL REJECT' : 'MODEL SCALE'} ${id}: scan is ${(sz.y * scale).toFixed(2)} m tall, expected ${rh[0]}-${rh[1]} m${k < 0.5 || k > 2 ? ' -> pick another model (search the catalog) or pass an explicit height if this object really is unusual' : ', rescaled to ' + height.toFixed(2) + ' m'}`); }
  if (!rh && !height) console.error(`MODEL SCALE ${id}: no real-size entry; add it to REAL_HEIGHT in web/models.js`);
  o.scale.setScalar(height ? height / (sz.y || 1) : scale);
  const b2 = new THREE.Box3().setFromObject(o), c = b2.getCenter(new THREE.Vector3());
  o.position.set(-c.x, -b2.min.y, -c.z);
  const g = new THREE.Group(); g.add(o); g.userData.size = b2.getSize(new THREE.Vector3()); g.userData.model = id;
  return g;
}

// topOf(group): world y of the top surface (to put things ON a table/shelf/counter)
export const topOf = (g) => g.position.y + (g.userData.top ?? g.userData.size.y) * g.scale.y;   // userData.top = working surface (a worktop, not its splashback)
