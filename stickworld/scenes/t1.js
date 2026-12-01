// t1: daytime wide - a home-made coaster loop in a park (look test vs Roller Coaster ~2.2 s)
import { HAIR } from '../web/char.js';
import { box, grassField, tex } from './lib.js';
import { tree as tree3d, bench, crate, signBoard, lampPost, fence } from './props3d.js';
const tree = (THREE, scene, x, z, s) => { const t = tree3d(THREE, { h: 7 * s, seed: (x * 13 + z) % 1 }); t.position.set(x, 0, z); scene.add(t); return t; };

export async function build({ THREE, scene, camera, card, stage, dof, ink, bloom, grade, caption }) {
  // saturated blue sky gradient
  const sky = document.createElement('canvas'); sky.width = 4; sky.height = 256; const sg = sky.getContext('2d');
  const gr = sg.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#2a62d0'); gr.addColorStop(0.6, '#5a9ae8'); gr.addColorStop(1, '#a8cef2'); sg.fillStyle = gr; sg.fillRect(0, 0, 4, 256);
  const st = new THREE.CanvasTexture(sky); st.colorSpace = THREE.SRGBColorSpace; scene.background = st;
  scene.fog = new THREE.Fog(0xa8cff5, 40, 160);
  scene.add(new THREE.HemisphereLight(0xbcd8ff, 0x5a7a3a, 1.4));
  const sun = new THREE.DirectionalLight(0xfff0d8, 3.0); sun.position.set(15, 30, -10); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -25, right: 25, top: 25, bottom: -25, far: 120 }); scene.add(sun);
  // ground with rolling hills
  const geo = new THREE.PlaneGeometry(300, 300, 120, 120); const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), y = pos.getY(i); const d = Math.hypot(x, y); pos.setZ(i, d > 18 ? Math.sin(x * 0.05) * Math.cos(y * 0.04) * 6 * Math.min(1, (d - 18) / 20) + (d - 18) * 0.05 : 0); }
  geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: (() => { const t = tex(THREE, 'grass', { base: '#4a8a30' }); t.repeat.set(70, 70); return t; })(), roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.z = 30; ground.receiveShadow = true; scene.add(ground);
  // dirt path toward the ride
  const path = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 30), new THREE.MeshStandardMaterial({ color: 0xa8663e, roughness: 1 })); path.rotation.x = -Math.PI / 2; path.rotation.z = -0.5; path.position.set(-1.2, 0.03, 2); path.scale.set(1.3, 1.6, 1);   // the ref's red-brown path crossing the foreground scene.add(path);
  // coaster: tall squarish loop (the "bent" loop shape) from two rails + cross ties + supports
  const pts = []; for (let k = 0; k <= 64; k++) { const a = k / 64 * Math.PI * 2; const sx = Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.45), sy = Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.45); pts.push(new THREE.Vector3(sx * 6, 7.4 - sy * 7.2, Math.sin(a * 0.5) * 0.4)); }
  const curve = new THREE.CatmullRomCurve3(pts, true);
  const loop = new THREE.Group();
  const steel = new THREE.MeshStandardMaterial({ color: 0x8a5a3a, roughness: 0.6, metalness: 0.4 });
  for (const [dz, sc] of [[-0.5, 1], [0.5, 1], [-0.5, 1.07], [0.5, 1.07]]) { const c2 = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p.x * sc, 7.4 + (p.y - 7.4) * sc, p.z + dz)), true); const t = new THREE.Mesh(new THREE.TubeGeometry(c2, 300, 0.09, 8, true), steel); t.castShadow = true; loop.add(t); }
  for (let k = 0; k < 90; k++) { const p = curve.getPointAt(k / 90); const tie = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.08, 1.1), new THREE.MeshStandardMaterial({ color: 0x3a2a20 })); tie.position.copy(p); loop.add(tie); }
  for (const x of [-6.6, 6.6]) { const p = box(THREE, scene, [0.3, 11, 0.3], [0, 5.5, 0], '#7a4a2e'); scene.remove(p); p.position.x = x; loop.add(p); }
  loop.scale.set(1.25, 1.05, 1.05); loop.position.set(-1, 0, 24); loop.rotation.y = 0.45; scene.add(loop);
  box(THREE, scene, [16, 0.3, 2.2], [-1, 0.15, 22], '#6a5040');                       // base track
  box(THREE, scene, [4, 0.5, 3], [6, 0.25, 19], '#a07a50'); // platform + crates
  for (const [x, z] of [[5, 18], [5.7, 18.4], [5.3, 17.6]]) { const c = crate(THREE); c.position.set(x, 0.5, z); scene.add(c); }
  const ban = signBoard(THREE, { lines: ['OPENING TOMORROW'], w: 3.4, h: 0.7, post: 1.6, bg: '#f6f0e0', fg: '#b02020', border: '#2a4a8a' }); ban.position.set(4.2, 0, 15.5); ban.rotation.y = 0.3; scene.add(ban);
  const bn = bench(THREE); bn.position.set(-6, 0, 12); bn.rotation.y = 0.5; scene.add(bn);
  const lp = lampPost(THREE); lp.position.set(-4.5, 0, 10); scene.add(lp);
  const fn = fence(THREE, { len: 10, picket: false, color: '#8a6a4a' }); fn.position.set(-2, 0, 14); scene.add(fn);
  for (let i = 0; i < 45; i++) { const x = -40 + Math.random() * 80, z = 34 + Math.random() * 40; tree(THREE, scene, x, z, 0.55 + Math.random() * 0.35).position.y = Math.max(0, (Math.hypot(x, z - 30) - 18) * 0.05 + Math.sin(x * 0.05) * Math.cos((z - 30) * 0.04) * 6 * Math.min(1, (Math.hypot(x, z - 30) - 18) / 20)); }
  for (let i = 0; i < 8; i++) tree(THREE, scene, -16 + i * 4.5 + Math.random() * 2, 27 + Math.random() * 3, 0.6);
  grassField(THREE, scene, 90000, -12, 12, -8, 40, 0.3);
  // the inventor, small, by the track
  const inv = card({ action: 'hips', face: -1, outfit: { garment: 'overalls', color: '#3a5a9a', shirt: '#e8c040' }, hair: HAIR.cap('#c8302a', '#f2efe8'), emotion: 'smug', light: 1 }, 0, 0);
  camera.fov = 50; camera.position.set(0.5, 1.6, -9); camera.lookAt(-0.5, 5.2, 22);
  stage(inv, -0.12, 0.03);
  dof.maxR.value = 0; ink.width.value = 1.4; ink.strength.value = 0.6; bloom.strength = 0.2; bloom.threshold = 1.2;
  grade.sat.value = 1.2; caption('shape.');
}
