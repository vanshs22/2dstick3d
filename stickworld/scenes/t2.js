// t2: night porch argument (layout matched to Grave Bell ~20.5 s for the look test)
import { HAIR } from '../web/char.js';
import { tex, box, lantern, snow, house } from './lib.js';

export async function build({ THREE, scene, camera, card, dof, ink, bloom, grade, caption }) {
  scene.background = new THREE.Color(0x1a2a5a);
  scene.fog = new THREE.Fog(0x2a3d78, 12, 45);
  scene.add(new THREE.HemisphereLight(0xa8b8f0, 0x6a5060, 2.2));
  const moon = new THREE.DirectionalLight(0x9db4ff, 0.9); moon.position.set(6, 10, 12); scene.add(moon);
  const fill = new THREE.DirectionalLight(0x9fb4ff, 0.6); fill.position.set(0, -3, 8); scene.add(fill); // bounce from snow: lights ceiling blue
  for (let i = 0; i < 4; i++) { const l = new THREE.PointLight(0xffb060, 12, 12, 1.6); l.position.set(-6 + i * 4, 3, 13); scene.add(l); } // street lamps
  const planks = tex(THREE, 'planks', { base: '#b07a50', seam: '#4a2c1c', n: 10 });
  const ceil = tex(THREE, 'planks', { base: '#9aa8d4', seam: '#55608a', n: 14 });
  const clap = tex(THREE, 'clap', { base: '#3f8a8a', seam: '#1f4a50', n: 16 });
  // porch: floor, left wall, ceiling, posts, railing
  box(THREE, scene, [3.6, 0.15, 7], [0, -0.075, 3], planks, { rep: [3, 6] });
  box(THREE, scene, [0.15, 3, 7], [1.25, 1.5, 3], clap, { rep: [4, 3] });
  box(THREE, scene, [3.6, 0.1, 7], [0, 2.9, 3], ceil, { rep: [3, 6], rot: true });
  box(THREE, scene, [3.6, 0.25, 0.2], [0, 2.75, 5.9], '#efe6d8');
  for (const x of [-1.6, 1.6]) box(THREE, scene, [0.16, 2.9, 0.16], [x, 1.45, 5.9], '#efe6d8');
  box(THREE, scene, [3.2, 0.08, 0.1], [0, 1.0, 5.9], '#efe6d8'); box(THREE, scene, [3.2, 0.08, 0.1], [0, 0.15, 5.9], '#efe6d8');
  for (let x = -1.5; x <= 1.5; x += 0.22) box(THREE, scene, [0.05, 0.85, 0.05], [x, 0.58, 5.9], '#e6dccb');
  box(THREE, scene, [0.12, 1.1, 0.9], [1.17, 1.7, 2.6], '#d6c19a'); // window frame on the wall
  box(THREE, scene, [0.1, 2.2, 1.0], [1.18, 1.1, 4.2], '#5a3a28');                   // door
  // street beyond: snow ground, houses with warm windows
  const ground = box(THREE, scene, [60, 0.1, 40], [0, -0.6, 26], '#dfe8ff');
  for (let i = 0; i < 7; i++) house(THREE, scene, -9 + i * 3.4, 18 + (i % 2) * 2, ['#b0503a', '#d9c7a0', '#5a7a9a', '#c08a40'][i % 4]);
  for (let i = 0; i < 5; i++) house(THREE, scene, -7 + i * 4, 26, ['#8a5a8a', '#d9c7a0', '#5a6a8a'][i % 3], 0.9);
  // lanterns (warm practicals with bloom)
  lantern(THREE, scene, [1.1, 2.1, 3.2], 0.9); lantern(THREE, scene, [-1.3, 2.45, 0.6], 1.15, false);
  lantern(THREE, scene, [-0.62, 0.45, 1.35], 0.55, false);
  scene.add(snow(THREE, 600, [-8, 8], [0, 8], [3, 30]));
  // cast
  card({ body: '#c8392b', stripes: 'rgba(120,20,20,.35)', buttons: true, mustache: true, eyes: 'lid', brows: [-0.5, 0.5], mouth: 'flat',
    hair: HAIR.side('#3a2a2a'), sweat: true, look: [0.3, 0], light: 1, arms: { l: [[-60, 150], [-130, 120]], r: [[60, 120], [40, 20]] } }, 0.62, 1.7, { scale: 1.05 });
  card({ body: '#e48a6a', dress: true, top: '#3a8a8a', eyes: 'dot', brows: [0.7, -0.4], mouth: 'open', hair: HAIR.bun('#6a4030', '#e8d6b0'),
    look: [0.4, 0], light: 1, headR: 118, arms: { l: [[-90, 130], [-40, 230]], r: [[90, 140], [60, 250]] } }, -0.22, 1.5, { scale: 0.9 });
  card({ body: '#8ab0c8', dress: true, eyes: 'dot', brows: [0.3, -0.3], mouth: 'frown', hair: HAIR.beanie('#4a8a5a', '#e0c060'), light: 1 }, 0.12, 4.3, { scale: 0.88 });
  camera.fov = 50; camera.position.set(0.05, 1.3, -1.25); camera.lookAt(0.25, 1.62, 5); camera.rotation.z += 0.01;
  dof.focus.value = 2.6; dof.range.value = 2.0; dof.maxR.value = 4;
  ink.width.value = 1.8; bloom.strength = 0.7; bloom.threshold = 1.0;
  grade.sat.value = 1.22; grade.gain.value.set(1.02, 1.0, 1.04);
  caption('No, you');
}
