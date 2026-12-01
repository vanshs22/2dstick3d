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
  if (kind === 'plaster') { for (let k = 0; k < 600; k++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,250,240' : '60,40,30'},${0.015 + r() * 0.02})`; g.beginPath(); g.ellipse(r() * 512, r() * 512, 10 + r() * 40, 8 + r() * 30, r() * 3, 0, 7); g.fill(); } }   // mottled paint (subtle)
  if (kind === 'sand') { for (let k = 0; k < 14000; k++) { g.fillStyle = `rgba(${r() < 0.5 ? '255,250,235' : '120,90,50'},${0.15 + r() * 0.2})`; g.fillRect(r() * 512, r() * 512, 2, 2); }
    g.strokeStyle = 'rgba(120,90,50,.12)'; g.lineWidth = 3; for (let y = 10; y < 512; y += 22) { g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= 512; x += 32) g.lineTo(x, y + Math.sin(x * 0.05 + y) * 4); g.stroke(); } }   // grains + wind ripples
  if (kind === 'tiles') { for (let y = 0; y < 512; y += 64) for (let x = 0; x < 512; x += 64) { shade(x + 2, y + 2, 60, 60, (r() - 0.5) * 0.18); }
    g.fillStyle = o.seam; for (let k = 0; k < 512; k += 64) { g.fillRect(k, 0, 3, 512); g.fillRect(0, k, 512, 3); } }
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

export function grassField(THREE, scene, n, x0, x1, z0, z1, h = 0.45, skip = null) {   // skip(x, z) -> true leaves bare ground (paths, holes)
  const blade = new THREE.BufferGeometry();
  blade.setAttribute('position', new THREE.Float32BufferAttribute([-0.02, 0, 0, 0.02, 0, 0, 0.0, 1, 0.02], 3));
  blade.setAttribute('color', new THREE.Float32BufferAttribute([0.18, 0.35, 0.08, 0.18, 0.35, 0.08, 0.62, 0.8, 0.3], 3));
  blade.computeVertexNormals();
  const m = new THREE.InstancedMesh(blade, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.9 }), n);
  const o = new THREE.Object3D(), c = new THREE.Color();
  for (let i = 0; i < n; i++) {
    const z = z0 + Math.pow(Math.random(), 1.8) * (z1 - z0); // denser near the lens
    const gx = x0 + Math.random() * (x1 - x0); if (skip && skip(gx, z)) { o.position.set(0, -50, 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); continue; }
    o.position.set(gx, 0, z);
    o.rotation.set((Math.random() - 0.5) * 0.5, Math.random() * Math.PI, (Math.random() - 0.5) * 0.5);
    o.scale.set(1 + z * 0.05, h * (0.6 + Math.random() * 0.8), 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix);
    m.setColorAt(i, c.setHSL(0.24 + Math.random() * 0.05, 0.55, 0.42 + Math.random() * 0.18));
  }
  m.userData.noInk = true; m.receiveShadow = true; scene.add(m); return m;
}

// ---------- terrain: flat play area + rolling hills behind it. Returns { mesh, heightAt(x, z) } so props/trees/paths sit ON it.
// flat = [cx, cz, radius]: no hills inside (the action area must be flat and visible from the cameras).
export function terrain(THREE, scene, { size = 300, seg = 140, flat = [0, 10, 20], hill = 6, rise = 0.05, base = '#5a8a38', rep = 70, kind = 'grass' } = {}) {
  const heightAt = (x, z) => { const d = Math.hypot(x - flat[0], z - flat[1]) - flat[2]; if (d <= 0) return 0;
    return Math.max(0, Math.sin(x * 0.05) * Math.cos(z * 0.04) * hill * Math.min(1, d / 20) + d * rise); };
  const geo = new THREE.PlaneGeometry(size, size, seg, seg); geo.rotateX(-Math.PI / 2); geo.translate(flat[0], 0, flat[1]);
  const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, heightAt(p.getX(i), p.getZ(i)));
  geo.computeVertexNormals();
  const t = tex(THREE, kind, { base }); t.repeat.set(rep, rep);
  const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: t, roughness: 1 })); mesh.receiveShadow = true; scene.add(mesh);
  return { mesh, heightAt };
}

// ---------- dirt path along a polyline [[x,z],...]: a ribbon lying on the terrain + skip(x,z) for grassField so grass never covers it
export function dirtPath(THREE, scene, pts, { width = 2, color = '#a8663e', heightAt = () => 0 } = {}) {
  const pos = [], idx = [];
  pts.forEach(([x, z], i) => { const [nx, nz] = pts[Math.min(i + 1, pts.length - 1)], [px, pz] = pts[Math.max(i - 1, 0)];
    let dx = nx - px, dz = nz - pz; const L = Math.hypot(dx, dz) || 1; dx /= L; dz /= L;
    for (const s of [-1, 1]) { const X = x - dz * s * width / 2, Z = z + dx * s * width / 2; pos.push(X, heightAt(X, Z) + 0.04, Z); }
    if (i) { const a = (i - 1) * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: tex(THREE, 'stone', { base: color, seam: new THREE.Color(color).multiplyScalar(0.85).getStyle() }), roughness: 1, side: THREE.DoubleSide }));
  m.receiveShadow = true; m.userData.noInk = true; scene.add(m);
  const segDist = (x, z, [ax, az], [bx, bz]) => { const vx = bx - ax, vz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * vx + (z - az) * vz) / (vx * vx + vz * vz || 1))); return Math.hypot(x - ax - vx * t, z - az - vz * t); };
  return (x, z) => pts.slice(1).some((b, i) => segDist(x, z, pts[i], b) < width / 2 + 0.1);
}

// steam rising from a cooking pot / kettle (soft sprites in a column; world-space)
export function steam(THREE, scene, pos, { n = 9, h = 0.6 } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c);
  for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, opacity: 0.9 - i / n * 0.6 }));
    s.position.set(pos.x + Math.sin(i * 1.7) * 0.05 * i / n * 3, pos.y + i / n * h, pos.z + Math.cos(i * 1.3) * 0.04); s.scale.setScalar(0.1 + i / n * 0.22); s.userData.noInk = true; scene.add(s); }
}
