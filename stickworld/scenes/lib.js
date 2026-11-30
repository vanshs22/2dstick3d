// shared world builders: painted procedural textures, boxes, lanterns, snow, houses
const cache = {};
export function tex(THREE, kind, o) {
  const key = kind + JSON.stringify(o); if (cache[key]) return cache[key];
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d');
  g.fillStyle = o.base; g.fillRect(0, 0, 512, 512);
  const step = 512 / o.n;
  for (let i = 0; i < o.n; i++) {
    const y = i * step, v = (Math.sin(i * 12.9898) * 43758.5453) % 1;
    g.fillStyle = `rgba(${v > 0 ? 255 : 0},${v > 0 ? 240 : 0},${v > 0 ? 220 : 30},${Math.abs(v) * 0.12})`; g.fillRect(0, y, 512, step);
    if (kind === 'clap') { const gr = g.createLinearGradient(0, y, 0, y + step); gr.addColorStop(0, 'rgba(255,255,255,.12)'); gr.addColorStop(1, 'rgba(0,0,0,.25)'); g.fillStyle = gr; g.fillRect(0, y, 512, step); }
    g.fillStyle = o.seam; g.fillRect(0, y, 512, 3);
    if (kind === 'planks') for (let x = (i * 137) % 300; x < 512; x += 300) g.fillRect(x, y, 3, step);
    for (let k = 0; k < 6; k++) { g.strokeStyle = 'rgba(0,0,0,.08)'; g.beginPath(); const yy = y + 6 + ((i * 7 + k * 11) % (step - 8)); g.moveTo(0, yy); g.bezierCurveTo(170, yy + 3, 340, yy - 3, 512, yy); g.stroke(); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8;
  return (cache[key] = t);
}
export function box(THREE, scene, size, pos, mat, o = {}) {
  let m;
  if (typeof mat === 'string') m = new THREE.MeshStandardMaterial({ color: mat, roughness: 0.85 });
  else { const t = mat.clone(); t.needsUpdate = true; if (o.rep) t.repeat.set(...o.rep); if (o.rot) { t.rotation = Math.PI / 2; } m = new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }); }
  const b = new THREE.Mesh(new THREE.BoxGeometry(...size), m); b.position.set(...pos);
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
