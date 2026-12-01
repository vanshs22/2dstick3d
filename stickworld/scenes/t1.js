// t1: daytime wide - a home-made coaster loop in a park (look test vs Roller Coaster ~2.2 s). Built only from engine builders.
import { HAIR } from '../web/char.js';
import { grassField, terrain, dirtPath } from './lib.js';
import { coasterLoop, scatterTrees, bench, crate, signBoard, lampPost, fence } from './props3d.js';

export async function build({ THREE, scene, camera, card, stage, dof, ink, bloom, grade, caption }) {
  const sky = document.createElement('canvas'); sky.width = 4; sky.height = 256; const sg = sky.getContext('2d');
  const gr = sg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#2a62d0'); gr.addColorStop(0.6, '#5a9ae8'); gr.addColorStop(1, '#a8cef2'); sg.fillStyle = gr; sg.fillRect(0, 0, 4, 256);
  const st = new THREE.CanvasTexture(sky); st.colorSpace = THREE.SRGBColorSpace; scene.background = st;
  scene.fog = new THREE.Fog(0xb8d8f5, 90, 320);
  scene.add(new THREE.HemisphereLight(0xbcd8ff, 0x5a7a3a, 1.4));
  const sun = new THREE.DirectionalLight(0xfff0d8, 3.0); sun.position.set(15, 30, -10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25, far: 120 }); scene.add(sun);
  const { heightAt } = terrain(THREE, scene, { flat: [0, 10, 22], base: '#5a8a38' });
  const onPath = dirtPath(THREE, scene, [[-5, -6], [-2.5, 2], [1, 10], [3, 18]], { width: 2.4, heightAt });
  const loop = coasterLoop(THREE, { w: 12, h: 14.5 }); loop.position.set(-1, 0, 24); loop.rotation.y = 0.45; scene.add(loop);
  for (const [x, z] of [[5, 18], [5.7, 18.4], [5.3, 17.6]]) { const c = crate(THREE); c.position.set(x, 0, z); scene.add(c); }
  const ban = signBoard(THREE, { lines: ['OPENING TOMORROW'], w: 3.4, h: 0.7, post: 1.6, bg: '#f6f0e0', fg: '#b02020', border: '#2a4a8a' }); ban.position.set(4.2, 0, 15.5); ban.rotation.y = 0.3; scene.add(ban);
  const bn = bench(THREE); bn.position.set(-6, 0, 12); bn.rotation.y = 0.5; scene.add(bn);
  const fn = fence(THREE, { len: 10, picket: false, color: '#8a6a4a' }); fn.position.set(-2, 0, 14); scene.add(fn);
  scatterTrees(THREE, scene, 70, { x0: -45, x1: 45, z0: 34, z1: 80 }, heightAt, { scale: [0.5, 0.9], seed: 3 });
  scatterTrees(THREE, scene, 10, { x0: -18, x1: 18, z0: 27, z1: 31 }, heightAt, { scale: [0.55, 0.7], seed: 5 });
  grassField(THREE, scene, 90000, -12, 12, -8, 40, 0.3, onPath);
  const inv = card({ action: 'hips', face: -1, outfit: { garment: 'overalls', color: '#3a5a9a', shirt: '#e8c040' }, hair: HAIR.cap('#c8302a', '#f2efe8'), emotion: 'smug' }, 0, 0);
  camera.fov = 50; camera.position.set(0.5, 1.6, -9); camera.lookAt(-0.5, 5.2, 22);
  stage(inv, -0.12, 0.03);
  dof.focus.value = 30; dof.range.value = 0.8; dof.maxR.value = 3; ink.width.value = 1.4;   /* ref: near grass soft, ride sharp */ ink.strength.value = 0.6; bloom.strength = 0.2; bloom.threshold = 1.2;
  grade.sat.value = 1.02; grade.gain.value.set(1.03, 1.0, 0.95); caption('shape.');
}
