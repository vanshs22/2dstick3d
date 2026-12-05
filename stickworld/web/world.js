// WORLD: the one spatial truth shared by characters, props, paths, cameras and QC.
// CONVENTIONS (everything else must follow these):
//  * Character ROOT = the sole of the standing feet on the walkable surface. card.position.y = root.y + (h/2 - g0) with h = CARD_H*scale, g0 = (1-GROUND/CH)*h, i.e. the canvas ground line (GROUND px) sits exactly at root.y.
//  * root.y comes ONLY from World.height(x,z) (+ an explicit airborne lift). Clips never move the root: crouch/hide lower the HIPS in the drawing (pose.drop), the feet px stay on the ground line.
//  * Breathing/idle bob moves the torso in the drawing (pose.bob px), never the card.
//  * Surfaces are measured, not assumed: flat wide meshes in the scene (deck, ground, floor) are walkable surfaces; props are obstacles with Box3 footprints and a top height.
import * as THREE from 'three';
import { CW, CH, GROUND } from './char.js';
export const CARD_H = 2.1;   // keep in sync with main.js CARD_H (asserted in World.check)

export function makeWorld(ctx, o = {}) {
  const { scene } = ctx, W = { surfaces: [], obstacles: [], res: o.res ?? 0.12, stepUp: o.stepUp ?? 0.45, refY: o.refY ?? 1.5, water: o.water || (() => false), cast: o.cast || (() => ctx.cast || {}) };
  W.scan = () => {   // flat, wide, upward meshes = floors (deck, pier, planks, ground). Re-run after adding props.
    scene.updateMatrixWorld(true); W.surfaces = []; const b = new THREE.Box3(), s = new THREE.Vector3();
    scene.traverse(m => { if (!m.isMesh || m.userData.card || !m.visible || m.userData.noWalk) return; b.setFromObject(m); b.getSize(s);
      if (m.userData.walkable === true || (s.y < 0.3 && s.x > 1.2 && s.z > 1.2 && !(m.material && m.material.transparent) && !m.userData.noInk)) W.surfaces.push({ box: b.clone(), y: b.max.y, mesh: m, plane: m.geometry.type === 'PlaneGeometry' }); });
    return W; };
  W.addSurface = (box, y, extra = {}) => { W.surfaces.push(Object.assign({ box, y }, extra)); return W; };   // ramps/stairs: pass fn(x,z)->y as extra.fn
  // height of the walkable surface at (x,z): the highest surface within stepUp of `ref` (so a roof or crate top far above is ignored), else the highest overall below ref+stepUp
  W.height = (x, z, ref = W.refY) => { let y = null; for (const s of W.surfaces) { const B = s.box; if (x < B.min.x || x > B.max.x || z < B.min.z || z > B.max.z) continue; const yy = s.fn ? s.fn(x, z) : s.y; if (yy <= ref + W.stepUp && (y === null || yy > y)) y = yy; } return y === null ? 0 : y; };
  W.walkable = (x, z, r = 0.2) => { if (W.water(x, z)) return false; for (const ob of W.obstacles) if (ob.blocks && x > ob.box.min.x - r && x < ob.box.max.x + r && z > ob.box.min.z - r && z < ob.box.max.z + r) return false;
    return W.surfaces.some(s => !s.plane || s.y >= 0) && W.height(x, z) >= 0; };
  // obstacle: footprint + top. cover = something a crouching character can hide behind; blocks = not walkable.
  W.obstacle = (obj, { cover = false, blocks = true, name } = {}) => { scene.updateMatrixWorld(true); const box = new THREE.Box3().setFromObject(obj); const ob = { obj, box, name: name || obj.name, top: box.max.y - W.height((box.min.x + box.max.x) / 2, (box.min.z + box.max.z) / 2), cover, blocks }; W.obstacles.push(ob); return ob; };
  W.put = (obj, x, z, { yaw = 0, scale } = {}) => { if (scale) obj.scale.setScalar(scale); obj.position.set(x, W.height(x, z), z); obj.rotation.y = yaw; if (!obj.parent) scene.add(obj); return obj; };
  // ---- characters
  W.cardOffset = (card) => { const h = card.geometry.parameters.height, g0 = (1 - GROUND / CH) * h; return h / 2 - g0; };
  W.place = (card, x, z, lift = 0) => { const y = W.height(x, z); card.position.set(x, y + W.cardOffset(card) + lift, z); if (card.userData.shadow) card.userData.shadow.position.set(x, y + 0.01, z); card.userData.root = { x, y: y + lift, z, air: lift }; return card; };
  W.root = (card) => card.userData.root || { x: card.position.x, y: card.position.y - W.cardOffset(card), z: card.position.z, air: 0 };
  // snap every cast card to its surface every frame (call after walkers). lift comes from spec.pose.air (px) = intentional loss of contact.
  W.snap = () => { for (const c of Object.values(W.cast())) { const sp = c.userData.spec, air = ((sp.pose && sp.pose.air) || 0) * (c.geometry.parameters.height / CH); c.userData.base ? 0 : 0; W.place(c, c.position.x, c.position.z, 0); c.userData.root.air = air; } };
  // ---- paths: grid A* over walkable cells (obstacle-inflated), then string-pulling. returns [[x,z],...]
  W.route = (a, b, { r = 0.28, bounds = [-6, 3, 6, 18] } = {}) => { const g = W.res, [x0, z0, x1, z1] = bounds, nx = Math.ceil((x1 - x0) / g), nz = Math.ceil((z1 - z0) / g), id = (i, j) => j * nx + i, ok = (i, j) => i >= 0 && j >= 0 && i < nx && j < nz && W.walkable(x0 + i * g, z0 + j * g, r),
      cell = (p) => [Math.max(0, Math.min(nx - 1, Math.round((p[0] - x0) / g))), Math.max(0, Math.min(nz - 1, Math.round((p[1] - z0) / g)))], S = cell(a), T = cell(b);
    if (!ok(...T)) { // nearest free cell to the target
      let best = null; for (let R = 1; R < 40 && !best; R++) for (let di = -R; di <= R; di++) for (let dj = -R; dj <= R; dj++) if (Math.max(Math.abs(di), Math.abs(dj)) === R && ok(T[0] + di, T[1] + dj)) { const d = Math.hypot(di, dj); if (!best || d < best.d) best = { i: T[0] + di, j: T[1] + dj, d }; } if (best) { T[0] = best.i; T[1] = best.j; } }
    const heap = []; const push = (it) => { heap.push(it); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } }, pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; }; push([0, ...S]); const came = new Map(), gs = new Map([[id(...S), 0]]); let found = false;
    while (heap.length) { const [, i, j] = pop(); if (i === T[0] && j === T[1]) { found = true; break; }
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const ni = i + di, nj = j + dj; if (!ok(ni, nj)) continue; const c = gs.get(id(i, j)) + Math.hypot(di, dj); if (c < (gs.get(id(ni, nj)) ?? 1e9)) { gs.set(id(ni, nj), c); came.set(id(ni, nj), [i, j]); push([c + Math.hypot(T[0] - ni, T[1] - nj), ni, nj]); } } }
    if (!found) return [a, b];
    const pts = []; let cur = [T[0], T[1]]; while (cur) { pts.push([x0 + cur[0] * g, z0 + cur[1] * g]); cur = came.get(id(...cur)); } pts.reverse(); pts[0] = a.slice(); pts[pts.length - 1] = [x0 + T[0] * g, z0 + T[1] * g];
    const clear = (p, q) => { const n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / (g * 0.5)); for (let k = 0; k <= n; k++) if (!W.walkable(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n, r)) return false; return true; };
    const out = [pts[0]]; let i = 0; while (i < pts.length - 1) { let j = pts.length - 1; while (j > i + 1 && !clear(pts[i], pts[j])) j--; out.push(pts[j]); i = j; } return out; };
  // ---- cover: where must a character stand so that obstacle `ob` hides them from `eye` (world xyz)? returns [x,z] behind the obstacle (away from the eye), `gap` metres from its footprint
  W.coverSpot = (ob, eye, who = 0, { gap = 0.45, spread = 0.7 } = {}) => { const cx = (ob.box.min.x + ob.box.max.x) / 2, cz = (ob.box.min.z + ob.box.max.z) / 2; let dx = cx - eye[0], dz = cz - eye[2]; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    const hx = (ob.box.max.x - ob.box.min.x) / 2, hz = (ob.box.max.z - ob.box.min.z) / 2, back = Math.abs(dx) * hx + Math.abs(dz) * hz + gap, px = -dz, pz = dx; return [cx + dx * back + px * who * spread, cz + dz * back + pz * who * spread]; };
  // ---- visibility: is point p hidden from eye by any obstacle taller than p above ground?
  W.occluded = (eye, p) => { const e = new THREE.Vector3(...eye), d = new THREE.Vector3(...p).sub(e), n = d.length(); d.normalize(); const rc = new THREE.Ray(e, d); for (const ob of W.obstacles) { const hit = rc.intersectBox(ob.box, new THREE.Vector3()); if (hit && e.distanceTo(hit) < n - 0.02) return true; } return false; };
  // ---- foot contact: world y of the drawn soles vs. the surface under them (positive = hover, negative = sunk)
  W.footContact = (card) => { const A = card.userData.cv && card.userData.cv.anchors; if (!A || !A.feet) return null; const root = W.root(card), out = []; for (const F of A.feet) { const p = card.localToWorld(card.userData.local ? card.userData.local(F) : new THREE.Vector3()); out.push({ y: p.y, ground: W.height(p.x, p.z, p.y + 0.3), d: p.y - W.height(p.x, p.z, p.y + 0.3), lifted: (F.y < GROUND - 4) }); } return { root, feet: out }; };
  W.scan(); return W;
}
