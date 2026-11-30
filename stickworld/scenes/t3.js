// t3: open field beside an endless straight road, small character digging (look test vs Instinct Crash ~0.6 s)
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { box, grassField } from './lib.js';
import { car, tree, signBoard } from './props3d.js';
import { HAIR } from '../web/char.js';


function lawnTex(THREE) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 1024; const g = c.getContext('2d');
  for (let y = 0; y < 1024; y += 64) { g.fillStyle = (y / 64) % 2 ? '#467a2c' : '#4d822f'; g.fillRect(0, y, 256, 64); } // mowing stripes
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '20,50,10' : '140,180,80'},${Math.random() * .25})`; g.fillRect(Math.random() * 256, Math.random() * 1024, 2, 5); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 40); return t;
}

export async function build({ THREE, scene, camera, renderer, card, stage, dof, ink, bloom, grade, caption }) {
  const hdr = await new RGBELoader().loadAsync('/assets/cache/sky_cloudy_1k.hdr');
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  scene.background = hdr; scene.environment = hdr; scene.environmentIntensity = 0.9; scene.backgroundIntensity = 1.15; scene.backgroundBlurriness = 0;
  scene.fog = new THREE.Fog(0xc8d4e2, 60, 400);
  const sun = new THREE.DirectionalLight(0xfff2dc, 2.6); sun.position.set(-20, 30, 30); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, far: 120 }); scene.add(sun);
  // ground: field (left), verge, road (right)
  const field = new THREE.Mesh(new THREE.PlaneGeometry(400, 600), new THREE.MeshStandardMaterial({ color: 0x4a7a2a, roughness: 1 }));
  field.rotation.x = -Math.PI / 2; field.position.set(0, 0, 250); field.receiveShadow = true; scene.add(field);
  const far = new THREE.Mesh(new THREE.PlaneGeometry(300, 600), new THREE.MeshStandardMaterial({ color: 0xb8a060, roughness: 1 }));
  far.rotation.x = -Math.PI / 2; far.position.set(152.6, 0.01, 300); scene.add(far); // wheat beyond the fence line
  box(THREE, scene, [3.6, 0.04, 600], [-5.2, 0.02, 300], '#55585e');                       // asphalt
  box(THREE, scene, [0.12, 0.045, 600], [-3.55, 0.02, 300], '#e8e8e0');                    // edge line
  for (let z = 2; z < 600; z += 6) box(THREE, scene, [0.12, 0.045, 3], [-5.2, 0.02, z], '#e8d060'); // centre dashes
  box(THREE, scene, [1.2, 0.03, 600], [-2.9, 0.01, 300], '#9a8a6a');                       // gravel verge
  // fence: posts + wire along the field edge
  for (let z = 3; z < 200; z += 3.2) box(THREE, scene, [0.08, 1.2, 0.08], [2.6, 0.6, z], '#3a3a36');
  for (const y of [0.55, 0.95]) box(THREE, scene, [0.01, 0.01, 200], [2.6, y, 100], '#2a2a2a');
  grassField(THREE, scene, 30000, 2.7, 12, 2, 60, 0.7);           // tall field beyond the fence
  grassField(THREE, scene, 14000, -2.6, 2.6, 0.2, 1.6, 0.42);       // tall tuft strip at the lens
  const lawn = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 200), new THREE.MeshStandardMaterial({ map: lawnTex(THREE), roughness: 1 }));
  lawn.rotation.x = -Math.PI / 2; lawn.position.set(0, 0.015, 100); lawn.receiveShadow = true; scene.add(lawn); // mowed verge
  grassField(THREE, scene, 30000, -2.6, 2.6, 7.6, 70, 0.5);         // tall band behind him, up to the fence
  // far car on the road
  const c1 = car(THREE, { color: '#d8dde4' }); c1.rotation.y = Math.PI / 2; c1.position.set(-5.8, 0, 140); scene.add(c1);
  for (let z = 10; z < 300; z += 28) { const p = box(THREE, scene, [0.22, 7, 0.22], [-8.2, 3.5, z], '#5a4630'); box(THREE, scene, [1.6, 0.12, 0.12], [-8.2, 6.6, z], '#5a4630'); }  // telephone poles
  for (let z = 60; z < 260; z += 45) { const t = tree(THREE, { h: 8, seed: z / 300 }); t.position.set(9 + (z % 7), 0, z); scene.add(t); }
  // foreground canopy (blurred dark leaves at the top of the frame)
  const leaf = new THREE.MeshStandardMaterial({ color: 0x1e2a14, roughness: 1 });
  for (let i = 0; i < 14; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.6 + Math.random() * 0.5, 10, 8), leaf);
    l.position.set(-1.5 + Math.random() * 3.5, 4.6 + Math.random() * 1.0, 7.5 + Math.random() * 1.5); l.scale.y = 0.5; scene.add(l); }
  const hero = card({ action: 'plant', face: 1, outfit: { garment: 'tee', color: '#2a9a90', pocket: '#c8302a', shade: 'rgba(10,40,60,.45)' },
    hair: HAIR.cap('#c8302a', '#f2efe8', '#6a4028'), emotion: 'focused', hold: { 1: 'sapling' }, light: -1 }, 0.55, 4.3, { scale: 1.0 });
  camera.fov = 52; camera.position.set(0.3, 1.25, 0.2); camera.lookAt(-0.6, -1.7, 20);
  stage(hero, 0.04, 0.2);
  // dirt patch + a few clods where he digs
  const dirt = new THREE.Mesh(new THREE.CircleGeometry(0.42, 24), new THREE.MeshStandardMaterial({ color: 0x5a4028, roughness: 1 }));
  dirt.rotation.x = -Math.PI / 2; dirt.position.set(hero.position.x, 0.03, hero.position.z); scene.add(dirt);
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.04 + Math.random() * 0.03, 8, 6), new THREE.MeshStandardMaterial({ color: 0x6a4a2a }));
    c.position.set(hero.position.x + (Math.random() - 0.5) * 0.8, 0.05, hero.position.z + (Math.random() - 0.5) * 0.5); scene.add(c); }

  dof.focus.value = 4.4; dof.range.value = 2.5; dof.maxR.value = 2;
  ink.width.value = 1.2; ink.strength.value = 0.5; bloom.strength = 0.3; bloom.threshold = 1.2;
  grade.sat.value = 0.95; grade.gain.value.set(1.04, 1.0, 0.94);
  caption('a tree');
}
