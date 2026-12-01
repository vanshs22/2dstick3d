// set: porch at night in a snowy small town (shared by every shot in this place; continuity lives here)
import { tex, box, lantern, snow } from '../scenes/lib.js';
import { building, lampPost, fence, tree, bench, broom, mailbox, wallLamp, barrel, signBoard } from '../scenes/props3d.js';
const at = (o, x, y, z, ry = 0) => { o.position.set(x, y, z); o.rotation.y = ry; return o; };
export function build({ THREE, scene }, state = {}) {
  scene.background = new THREE.Color(0x1a2a5a);
  scene.fog = new THREE.Fog(0x2a3d78, 12, 45);
  scene.add(new THREE.HemisphereLight(0xa8b8f0, 0x6a5060, 2.2));
  const moon = new THREE.DirectionalLight(0x9db4ff, 0.9); moon.position.set(6, 10, 12); scene.add(moon);
  const fill = new THREE.DirectionalLight(0x9fb4ff, 0.6); fill.position.set(0, -3, 8); scene.add(fill); // bounce from snow: lights ceiling blue
  const planks = tex(THREE, 'planks', { base: '#b07a50', seam: '#4a2c1c', n: 10 });
  const ceil = tex(THREE, 'planks', { base: '#aebce2', seam: '#5a6690', n: 14 });
  const clap = tex(THREE, 'clap', { base: '#3f8a8a', seam: '#1f4a50', n: 16 });
  // porch: floor, left wall, ceiling, posts, railing
  box(THREE, scene, [3.6, 0.15, 7], [0, -0.075, 3], planks, { rep: [3, 6] });
  box(THREE, scene, [0.15, 3, 7], [1.0, 1.5, 3], clap, { rep: [4, 3] });
  box(THREE, scene, [3.6, 0.1, 7], [0, 2.62, 3], ceil, { rep: [3, 6], rot: true });
  box(THREE, scene, [3.6, 0.25, 0.2], [0, 2.48, 5.9], '#efe6d8');
  for (const x of [-1.6, 0.9]) box(THREE, scene, [0.16, 2.62, 0.16], [x, 1.31, 5.9], '#efe6d8');
  box(THREE, scene, [3.2, 0.08, 0.1], [0, 1.0, 5.9], '#efe6d8'); box(THREE, scene, [3.2, 0.08, 0.1], [0, 0.15, 5.9], '#efe6d8');
  for (let x = -1.5; x <= 1.5; x += 0.22) box(THREE, scene, [0.05, 0.85, 0.05], [x, 0.58, 5.9], '#e6dccb');
  box(THREE, scene, [0.12, 1.1, 0.9], [0.92, 1.7, 2.6], '#d6c19a'); // window frame on the wall
  box(THREE, scene, [0.1, 2.2, 1.0], [0.93, 1.1, 4.2], '#5a3a28');                   // door
  const ground = box(THREE, scene, [60, 0.1, 40], [0, -0.6, 26], '#dfe8ff');
  // lanterns (warm practicals with bloom)
 lantern(THREE, scene, [-1.25, 2.2, 0.7], 1.15, false);
  const cl = new THREE.PointLight(0xb8c8ff, 6, 6, 1.5); cl.position.set(0, 1.2, 3.5); scene.add(cl);   // snow bounce lights the ceiling blue
  scene.add(snow(THREE, 600, [-8, 8], [0, 8], [3, 30]));
  // porch dressing: bench (a seat for blocking), broom against the wall, wall lamp, doormat, barrel
  scene.add(at(bench(THREE, { w: 1.4 }), 0.72, 0, 3.5, -Math.PI / 2));
  const b = broom(THREE); at(b, 0.86, 0, 4.9); b.rotation.z = 0.18; scene.add(b);
  scene.add(at(wallLamp(THREE, { k: 0.3 }), 0.93, 2.05, 1.9, -Math.PI / 2));
  scene.add(at(barrel(THREE), -1.35, 0, 4.9));
  box(THREE, scene, [0.9, 0.02, 0.6], [0.7, 0.01, 3.8], '#8a2a2a');
  // the street: real buildings across the road (depth, eaves, porches, lit windows, snow roofs), lamps, picket fences, pines
  const cols = ['#b0503a', '#d9c7a0', '#5a7a9a', '#c08a40', '#8a5a8a', '#6a8a6a'];
  for (let i = 0; i < 6; i++) scene.add(at(building(THREE, { w: 5.5, d: 6, floors: 1 + (i % 2), color: cols[i], lit: 1.6, snow: true, porch: i % 3 === 0, sign: i === 2 ? 'GENERAL STORE' : null }), -13 + i * 6.2, -0.55, 17 + (i % 2) * 1.2, 0));   // fronts face the porch (building fronts are -z)
  for (let i = 0; i < 3; i++) scene.add(at(lampPost(THREE, { on: 1 }), -7 + i * 7, -0.55, 12));
  for (let i = 0; i < 5; i++) scene.add(at(fence(THREE, { len: 5 }), -12 + i * 6, -0.55, 13.2));
  for (let i = 0; i < 6; i++) scene.add(at(tree(THREE, { kind: 'pine', h: 6 + (i % 3), leaf: '#3a5a4a', seed: i / 7 }), -16 + i * 6.5, -0.55, 31));
  scene.add(at(mailbox(THREE), 2.2, -0.55, 8));
  return { seats: { bench: [0.72, 3.5] } };
}
