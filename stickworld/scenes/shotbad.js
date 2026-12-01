// deliberately broken staging: proves the SHOT ISSUE checks fire (inside an object, overlapping, face cut by the edge)
import { box } from './lib.js';
export async function build({ THREE, scene, camera, card }) {
  scene.add(new THREE.HemisphereLight(0xffffff, 0x666666, 2)); box(THREE, scene, [20, 0.1, 20], [0, -0.05, 0], '#7a9a5a');
  box(THREE, scene, [1, 2.5, 1], [-1, 1.25, 0], '#8a5a3a');                  // a wardrobe...
  card({ action: 'stand' }, -1, 0);                                          // ...with a character inside it
  card({ action: 'talk' }, 0.8, 0); card({ action: 'stand' }, 0.95, 0.1);    // two characters overlapping
  card({ action: 'wave' }, 2.6, 0.5);                                         // face at the frame edge
  camera.fov = 45; camera.position.set(0.3, 1.4, 4.5); camera.lookAt(0.3, 1.1, 0);
}
