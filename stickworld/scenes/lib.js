import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
// shared world builders: painted procedural textures, boxes, lanterns, snow, houses
const cache = {};
// painted textures: per-board colour variation, grain with knots, nails, worn edges, lap shadows (clapboard), mortar (brick),
// staggered tabs (shingle), irregular stones. Painted, not photographic: flat colour + dark seams + soft wear.
export function tex(THREE, kind, o) {
  const key = kind + JSON.stringify(o); if (cache[key]) return cache[key];
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  let sd = [...key].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 9); const r = () => ((sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296);
  g.fillStyle = o.base; g.fillRect(0, 0, 512, 512);
  const shade = (x, y, w, h, a) => { g.fillStyle = a > 0 ? `rgba(255,245,225,${a})` : `rgba(20,10,30,${-a})`; g.fillRect(x, y, w, h); };
  const n = o.n || 10, step = 512 / n;
  if (kind === 'planks' || kind === 'clap') for (let i = 0; i < n; i++) {
    const y = i * step;
    for (let x0 = -((i * 137) % 300); x0 < 512; x0 += 300) {                  // boards with staggered butt joints
      shade(x0, y, 300, step, (r() - 0.5) * 0.22);                            // per-board tone
      g.strokeStyle = 'rgba(40,20,10,.13)'; g.lineWidth = 1.5;                // grain
      for (let k = 0; k < 7; k++) { const yy = y + 4 + r() * (step - 8); g.beginPath(); g.moveTo(x0, yy); g.bezierCurveTo(x0 + 100, yy + (r() - 0.5) * 6, x0 + 200, yy + (r() - 0.5) * 6, x0 + 300, yy); g.stroke(); }
      if (r() < 0.35) { const kx = x0 + 40 + r() * 220, ky = y + step / 2; g.fillStyle = 'rgba(60,30,15,.35)'; g.beginPath(); g.ellipse(kx, ky, 9, 4, 0, 0, 7); g.fill(); }   // knot
      g.fillStyle = o.seam; g.fillRect(x0, y, 3, step);                         // butt joint
      if (kind === 'planks') { g.fillStyle = 'rgba(30,30,30,.55)'; for (const nx of [x0 + 10, x0 + 290]) for (const ny of [y + step * 0.3, y + step * 0.7]) g.fillRect(nx, ny, 3, 3); }   // nails
    }
    if (kind === 'clap') { const gr = g.createLinearGradient(0, y, 0, y + step); gr.addColorStop(0, 'rgba(255,255,255,.18)'); gr.addColorStop(0.75, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,.38)'); g.fillStyle = gr; g.fillRect(0, y, 512, step); }   // lap shadow
    g.fillStyle = o.seam; g.fillRect(0, y, 512, 3);
    shade(0, y + 3, 512, 2, 0.12);                                              // worn highlight on the board edge
  }
  if (kind === 'brick') for (let i = 0; i < n; i++) { const y = i * step;
    for (let x = (i % 2) * -40; x < 512; x += 80) { shade(x + 2, y + 2, 76, step - 4, (r() - 0.5) * 0.3); g.fillStyle = 'rgba(0,0,0,.08)'; g.fillRect(x + 2, y + step - 8, 76, 6); }
    g.fillStyle = o.seam; g.fillRect(0, y, 512, 4); for (let x = (i % 2) * -40; x < 512; x += 80) g.fillRect(x, y, 4, step); }
  if (kind === 'shingle') for (let i = 0; i < n; i++) { const y = i * step;
    for (let x = (i % 2) * -25; x < 512; x += 50) { shade(x, y, 48, step, (r() - 0.5) * 0.3); g.fillStyle = 'rgba(0,0,0,.3)'; g.fillRect(x, y + step - 5, 48, 5); g.fillStyle = o.seam; g.fillRect(x, y, 2, step); } }
  if (kind === 'stone') for (let k = 0; k < 40; k++) { const x = r() * 512, y = r() * 512, w = 40 + r() * 60, h = 30 + r() * 40;
    g.fillStyle = o.base; g.beginPath(); g.roundRect(x, y, w, h, 10); g.fill(); shade(x, y, w, h, (r() - 0.5) * 0.3); g.lineWidth = 4; g.strokeStyle = o.seam; g.stroke(); }
  if (kind === 'grass') { for (let k = 0; k < 9000; k++) { const x = r() * 512, y = r() * 512, l = 4 + r() * 8; g.strokeStyle = `hsla(${88 + r() * 24},${40 + r() * 25}%,${22 + r() * 22}%,.8)`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 3, y - l); g.stroke(); }
    for (let y = 0; y < 512; y += 128) { g.fillStyle = 'rgba(255,255,220,.05)'; g.fillRect(0, y, 512, 64); } }   // blade strokes + soft mowing stripes
  if (o.dirt) { const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, `rgba(40,25,15,${o.dirt})`); g.fillStyle = gr; g.fillRect(0, 0, 512, 512); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  return (cache[key] = t);
}
export function box(THREE, scene, size, pos, mat, o = {}) {
  let m;
  if (typeof mat === 'string') m = new THREE.MeshStandardMaterial({ color: mat, roughness: 0.85 });
  else { const t = mat.clone(); t.needsUpdate = true; if (o.rep) t.repeat.set(...o.rep); if (o.rot) { t.rotation = Math.PI / 2; } m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }); }
  // rounded edges catch the light like the references' bevelled set pieces (radius ~8 % of the smallest side, max 4 cm)
  const rad = Math.min(0.04, Math.min(...size) * 0.08), geo = rad > 0.004 ? new RoundedBoxGeometry(...size, 2, rad) : new THREE.BoxGeometry(...size);
  const b = new THREE.Mesh(geo, m); b.position.set(...pos);
  b.castShadow = b.receiveShadow = true; scene.add(b); return b;
}
export function lantern(THREE, scene, pos, k = 1, light = true) {
  const g = new THREE.Group(); g.position.set(...pos);
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.11 * k, 16, 12), new THREE.MeshStandardMaterial({ color: 0xffc070, emissive: 0xffa040, emissiveIntensity: 3 }));
  glass.scale.y = 1.35; g.add(glass);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.05 * k, 0.1 * k, 0.07 * k, 12), new THREE.MeshStandardMaterial({ color: 0x8a2a1a }));
  cap.position.y = 0.17 * k; g.add(cap);
  const L = new THREE.PointLight(0xffa050, 6 * k, 6, 1.6); L.castShadow = k > 1.1; if (light) g.add(L);
  scene.add(g); return g;
}
export function snow(THREE, n, xr, yr, zr) {
  const p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { p[i * 3] = xr[0] + Math.random() * (xr[1] - xr[0]); p[i * 3 + 1] = yr[0] + Math.random() * (yr[1] - yr[0]); p[i * 3 + 2] = zr[0] + Math.random() * (zr[1] - zr[0]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  return new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 0.06, transparent: true, opacity: 0.85 }));
}
export function house(THREE, scene, x, z, col, s = 1) {
  const g = new THREE.Group(); g.position.set(x, -0.55, z); g.scale.setScalar(s);
  const body = new THREE.Mesh(new THREE.BoxGeometry(3, 3.6, 3), new THREE.MeshStandardMaterial({ color: col, roughness: 0.9 })); body.position.y = 1.8; g.add(body);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(2.4, 1.6, 4), new THREE.MeshStandardMaterial({ color: 0xe8eefc, roughness: 0.8 }));
  roof.position.y = 4.4; roof.rotation.y = Math.PI / 4; g.add(roof);
  const wm = new THREE.MeshStandardMaterial({ color: 0xffd38a, emissive: 0xffb050, emissiveIntensity: 1.0 });
  for (const [wx, wy] of [[-0.75, 1.2], [0.75, 1.2], [-0.75, 2.7], [0.75, 2.7]]) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.45, 0.6), wm); w.position.set(wx, wy, -1.51); w.rotation.y = Math.PI; g.add(w); }
  scene.add(g); return g;
}

export function grassField(THREE, scene, n, x0, x1, z0, z1, h = 0.45) {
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
