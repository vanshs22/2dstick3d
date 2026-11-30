// view test: one character facing +z (yaw 0) holding a lantern; frames 0..3 = camera front, side, behind, high
import { box } from './lib.js';
export async function build({ THREE, scene, camera, card, dof, caption }) {
  scene.background = new THREE.Color(0x9ab4cc); scene.add(new THREE.HemisphereLight(0xffffff, 0x667755, 2.2));
  const sun = new THREE.DirectionalLight(0xfff0e0, 1.5); sun.position.set(3, 8, 4); sun.castShadow = true; scene.add(sun);
  box(THREE, scene, [20, 0.1, 20], [0, -0.05, 0], '#7a9a5a');
  card({ action: 'stand', yaw: 0, face: 1, outfit: { garment: 'shirt', color: '#c8392b', buttons: 5, pocket: '#a02020' }, hair: ['cap'], hairColor: '#6a4028', hands: { L: 'hold:lantern', R: 'free' } }, 0, 0);
  dof.maxR.value = 0;
}
export function frame({ camera }, f) {
  const P = [[0, 1.4, 4.5], [4.5, 1.4, 0.2], [0.3, 1.4, -4.5], [0.3, 6.5, 2.2]][f];
  camera.fov = 45; camera.position.set(...P); camera.lookAt(0, 1.0, 0);
}
