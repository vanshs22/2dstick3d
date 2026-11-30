// t3: open field beside an endless straight road, small character digging (look test vs Instinct Crash ~0.6 s)
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { box } from './lib.js';

function grassField(THREE, scene, n, x0, x1, z0, z1, h = 0.45) {
  const blade = new THREE.BufferGeometry();
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-0.02, 0, 0, 0.02, 0, 0, 0.0, 1, 0.02], 3));
  blade.setAttribute('color', new THREE.Float32BufferAttribute([0.18, 0.35, 0.08, 0.18, 0.35, 0.08, 0.62, 0.8, 0.3], 3));
  blade.computeVertexNormals();
  const m = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.9 }), n);
  const o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const z = z0 + Math.pow(Math.random(), 1.8) * (z1 - z0); // denser near the lens
    o.position.set(x0 + Math.random() * (x1 - x0), 0, z);
    o.rotation.set((Math.random() - 0.5) * 0.5, Math.random() * Math.PI, (Math.random() - 0.5) * 0.5);
    o.scale.set(1 + z * 0.05, h * (0.6 + Math.random() * 0.8), 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    m.setColorAt(i, c.setHSL(0.24 + Math.random() * 0.05, 0.55, 0.42 + Math.random() * 0.18));
  }
  m.userData.noInk = true; m.receiveShadow = true; scene.add(m); return m;
}

function lawnTex(THREE) {
  const c = document.createElement('canvas'); c.width = 256; c.height = 1024; const g = c.getContext('2d');
  for (let y = 0; y < 1024; y += 64) { g.fillStyle = (y / 64) % 2 ? '#4a8228' : '#548e2e'; g.fillRect(0, y, 256, 64); } // mowing stripes
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '20,50,10' : '140,180,80'},${Math.random() * .25})`; g.fillRect(Math.random() * 256, Math.random() * 1024, 2, 5); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 40); return t;
}

export async function build({ THREE, scene, camera, renderer, card, dof, ink, bloom, grade, caption }) {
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
  grassField(THREE, scene, 26000, -2.6, 2.6, 0.2, 2.2, 0.55);       // tall tuft strip at the lens
  const lawn = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 200), new THREE.MeshStandardMaterial({ map: lawnTex(THREE), roughness: 1 }));
  lawn.rotation.x = -Math.PI / 2; lawn.position.set(0, 0.015, 100); lawn.receiveShadow = true; scene.add(lawn); // mowed verge
  grassField(THREE, scene, 30000, -2.6, 2.6, 7.6, 70, 0.5);         // tall band behind him, up to the fence
  // dirt patch + a few clods where he digs
  const dirt = new THREE.Mesh(new THREE.CircleGeometry(0.7, 24), new THREE.MeshStandardMaterial({ color: 0x5a4028, roughness: 1 }));
  dirt.rotation.x = -Math.PI / 2; dirt.position.set(0.9, 0.03, 6.2); scene.add(dirt);
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.04 + Math.random() * 0.03, 8, 6), new THREE.MeshStandardMaterial({ color: 0x6a4a2a }));
    c.position.set(0.7 + (Math.random() - 0.5) * 1.1, 0.05, 6.1 + (Math.random() - 0.5) * 0.8); scene.add(c); }
  // far car on the road
  box(THREE, scene, [1.8, 1.2, 4], [-5.8, 0.6, 140], '#d8dde4');
  // foreground canopy (blurred dark leaves at the top of the frame)
  const leaf = new THREE.MeshStandardMaterial({ color: 0x1e2a14, roughness: 1 });
  for (let i = 0; i < 14; i++) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.6 + Math.random() * 0.5, 10, 8), leaf);
    l.position.set(-1.5 + Math.random() * 3.5, 4.6 + Math.random() * 1.0, 7.5 + Math.random() * 1.5); l.scale.y = 0.5; scene.add(l); }
  card({ body: '#2a9a90', eyes: 'lid', brows: [0.2, -0.2], mouth: 'flat', light: -1,
    hair: (g, x, y, r) => { g.fillStyle = '#e8e4e0'; g.beginPath(); g.arc(x, y - r * 0.1, r * 1.0, Math.PI, 0); g.fill();
      g.fillStyle = '#c8302a'; g.beginPath(); g.arc(x, y - r * 0.15, r * 0.98, Math.PI * 1.1, Math.PI * 1.9); g.fill(); g.lineWidth = r * 0.07; g.strokeStyle = '#241a1e'; g.stroke();
      g.fillStyle = '#c8302a'; g.beginPath(); g.ellipse(x + r * 0.55, y - r * 0.2, r * 0.75, r * 0.16, 0.08, 0, Math.PI * 2); g.fill(); g.stroke(); },
    lean: -0.45, legL: -70, legR: 40, arms: { l: [[-60, 150], [40, 240]], r: [[40, 160], [80, 250]] } }, 1.0, 6.4, { scale: 0.95 });
  camera.fov = 52; camera.position.set(0.3, 1.25, 0.2); camera.lookAt(-0.6, -0.9, 20);
  dof.focus.value = 4.8; dof.range.value = 2.5; dof.maxR.value = 2;
  ink.width.value = 1.2; ink.strength.value = 0.5; bloom.strength = 0.3; bloom.threshold = 1.2;
  grade.sat.value = 0.95; grade.gain.value.set(1.04, 1.0, 0.94);
  caption('a tree');
}
