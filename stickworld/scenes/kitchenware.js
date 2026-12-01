// Kitchenware with REAL silhouettes: every utensil must read as itself at a glance (ladle = deep round bowl on a
// long curved handle with a hook; turner = slotted flat blade on a bent neck; whisk = wire balloon; pan = flared rim +
// long handle). Built from lathe profiles, tubes along curves and extruded outlines, never sticks with boxes on.
// Real sizes in metres; handles slightly thick (>= 1.2 cm) so the ink pass draws them.
const M = (THREE, color, o = {}) => new THREE.MeshStandardMaterial(Object.assign({ color, roughness: 0.6 }, o));
const steel = (T) => M(T, '#c9ced6', { metalness: 0.75, roughness: 0.28 });
function add(g, m, pos = [0, 0, 0], rot = [0, 0, 0]) { m.position.set(...pos); m.rotation.set(...rot); m.castShadow = m.receiveShadow = true; g.add(m); return m; }
const lathe = (T, pts, mat, seg = 28) => new T.Mesh(new T.LatheGeometry(pts.map(([x, y]) => new T.Vector2(x, y)), seg), Object.assign(mat, { side: T.DoubleSide }));
const tube = (T, pts, r, mat) => new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))), 24, r, 8), mat);
const extrude = (T, shape, depth, mat) => { const g = new T.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelSize: 0.002, bevelThickness: 0.002, bevelSegments: 1 }); g.translate(0, 0, -depth / 2); return new T.Mesh(g, mat); };
function rrect(T, w, h, r) { const s = new T.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s; }

// --- single utensils. Origin = the END OF THE HANDLE (where it hangs / where the hand is), utensil pointing DOWN (-y).
export function ladle(T, { len = 0.32 } = {}) { const g = new T.Group(), m = steel(T);
  add(g, tube(T, [[0, 0, 0], [0, -0.02, 0.012], [0, -len * 0.5, 0.01], [0, -len, -0.015]], 0.007, m));         // handle with a hook curl at the top
  add(g, tube(T, [[0, 0, 0], [0, 0.03, -0.01], [0, 0.02, -0.03], [0, -0.005, -0.025]], 0.006, m));
  const bowl = lathe(T, [[0, -0.045], [0.03, -0.04], [0.046, -0.02], [0.05, 0], [0.048, 0.003]], m); add(g, bowl, [0, -len - 0.003, -0.04], [Math.PI * 0.08, 0, 0]);   // deep hemispherical bowl
  return g; }
export function woodenSpoon(T, { len = 0.3 } = {}) { const g = new T.Group(), m = M(T, '#b07a40', { roughness: 0.7 });
  add(g, new T.Mesh(new T.CylinderGeometry(0.008, 0.011, len * 0.78, 10), m), [0, -len * 0.39, 0]);
  const b = add(g, new T.Mesh(new T.SphereGeometry(0.03, 16, 10), m), [0, -len * 0.86, 0]); b.scale.set(0.9, 1.45, 0.35);   // oval flat bowl
  return g; }
export function turner(T, { len = 0.33 } = {}) { const g = new T.Group(), m = steel(T), h = M(T, '#1e1e22', { roughness: 0.5 });
  add(g, new T.Mesh(new T.CylinderGeometry(0.011, 0.013, 0.13, 12), h), [0, -0.065, 0]);                              // black grip
  add(g, tube(T, [[0, -0.13, 0], [0, -0.2, 0.004], [0, -0.24, 0.02]], 0.005, m));                                       // neck, bent forward
  const s = rrect(T, 0.075, 0.095, 0.012); for (let i = 0; i < 3; i++) { const p = new T.Path(), x = -0.022 + i * 0.022; p.moveTo(x - 0.004, -0.03); p.lineTo(x + 0.004, -0.03); p.lineTo(x + 0.004, 0.03); p.lineTo(x - 0.004, 0.03); p.lineTo(x - 0.004, -0.03); s.holes.push(p); }
  add(g, extrude(T, s, 0.003, m), [0, -0.29, 0.03], [0.25, 0, 0]);                                                      // slotted blade
  return g; }
export function whisk(T, { len = 0.28 } = {}) { const g = new T.Group(), m = steel(T);
  add(g, new T.Mesh(new T.CylinderGeometry(0.012, 0.012, 0.11, 12), m), [0, -0.055, 0]);
  for (let i = 0; i < 6; i++) { const a = i * Math.PI / 6, w = 0.032, pts = [];
    for (let k = 0; k <= 16; k++) { const t = k / 16 * Math.PI; pts.push([Math.cos(a) * Math.sin(t) * w * (1 + Math.sin(t) * 0.5), -0.11 - (1 - Math.cos(t)) / 2 * (len - 0.11), Math.sin(a) * Math.sin(t) * w * (1 + Math.sin(t) * 0.5)]); }
    add(g, tube(T, pts, 0.0018, m)); }
  return g; }
export function chefKnife(T) { const g = new T.Group(), s = new T.Shape();   // lying flat: blade along +x
  s.moveTo(0, 0); s.lineTo(0.2, 0); s.quadraticCurveTo(0.21, 0.01, 0.17, 0.035); s.quadraticCurveTo(0.08, 0.045, 0, 0.045); s.lineTo(0, 0);
  add(g, extrude(T, s, 0.003, steel(T)), [0, 0.003, 0], [-Math.PI / 2, 0, 0]);
  add(g, new T.Mesh(new T.BoxGeometry(0.12, 0.022, 0.026), M(T, '#2a1c14')), [-0.06, 0.012, -0.022]);
  return g; }

// --- pans. Origin = bottom centre.
export function fryingPan(T, { r = 0.13, color = '#26262a' } = {}) { const g = new T.Group(), body = M(T, color, { metalness: 0.45, roughness: 0.4 });
  add(g, lathe(T, [[0, 0], [r * 0.8, 0], [r * 0.92, 0.01], [r, 0.045], [r * 1.02, 0.048]], body));
  add(g, new T.Mesh(new T.CylinderGeometry(r * 0.8, r * 0.8, 0.003, 28), M(T, '#3a3a40', { metalness: 0.3 })), [0, 0.003, 0]);
  add(g, tube(T, [[r * 0.98, 0.04, 0], [r + 0.08, 0.06, 0], [r + 0.2, 0.08, 0]], 0.011, M(T, '#1a1a1a')));
  return g; }
export function saucepan(T, { r = 0.09, h = 0.1, color = '#c94a32' } = {}) { const g = new T.Group(), body = M(T, color, { roughness: 0.35 });
  add(g, lathe(T, [[0, 0], [r * 0.95, 0], [r, 0.01], [r, h], [r * 1.04, h + 0.004]], body));
  add(g, lathe(T, [[0, h + 0.035], [r * 0.3, h + 0.03], [r * 0.95, h + 0.008], [r * 1.02, h + 0.004]], M(T, '#e8e0d0', { roughness: 0.4 })));   // domed lid
  add(g, new T.Mesh(new T.SphereGeometry(0.014, 12, 8), M(T, '#1a1a1a')), [0, h + 0.04, 0]);
  add(g, tube(T, [[r * 0.98, h * 0.8, 0], [r + 0.06, h * 0.85, 0], [r + 0.17, h * 0.95, 0]], 0.01, M(T, '#1a1a1a')));
  return g; }

// --- assemblies used by places
// rail on the wall with S-hooks and REAL utensils hanging (ladle, turner, whisk, wooden spoon)
export function utensilRail(T, { len = 0.6 } = {}) { const g = new T.Group(), m = steel(T);
  add(g, new T.Mesh(new T.CylinderGeometry(0.009, 0.009, len, 10), m), [0, 0, 0.045], [0, 0, Math.PI / 2]);
  for (const x of [-len / 2, len / 2]) add(g, new T.Mesh(new T.CylinderGeometry(0.008, 0.008, 0.05, 8), m), [x, 0, 0.022], [Math.PI / 2, 0, 0]);
  const kit = [ladle, turner, whisk, woodenSpoon];
  kit.forEach((f, i) => { const x = -len / 2 + 0.08 + i * (len - 0.16) / (kit.length - 1);
    add(g, tube(T, [[x, 0.008, 0.045], [x, -0.012, 0.06], [x, -0.03, 0.05]], 0.003, m));   // S-hook
    const u = f(T); u.position.set(x, -0.03, 0.05); g.add(u); });
  return g; }
// ceramic crock on the worktop with utensils standing in it, fanned out
export function utensilCrock(T, { color = '#3c6e9e' } = {}) { const g = new T.Group();
  add(g, lathe(T, [[0, 0], [0.055, 0], [0.06, 0.02], [0.058, 0.14], [0.062, 0.15]], M(T, color, { roughness: 0.3 })));
  add(g, new T.Mesh(new T.CircleGeometry(0.056, 20), M(T, '#2a2a2a')), [0, 0.13, 0], [-Math.PI / 2, 0, 0]);
  [[woodenSpoon, -0.2, 0.1], [turner, 0.18, -0.05], [ladle, 0.05, 0.22], [whisk, -0.08, -0.2]].forEach(([f, rz, rx], i) => {
    const u = f(T); u.rotation.set(Math.PI + rx, i * 0.8, rz); u.position.set(Math.sin(i * 1.7) * 0.015, 0.05, Math.cos(i * 1.7) * 0.015); g.add(u); });   // flipped: handles up
  g.userData.top = 0.15; return g; }
// wall rail with a frying pan and a saucepan hanging by their handles
export function hangingPans(T) { const g = new T.Group();
  add(g, new T.Mesh(new T.CylinderGeometry(0.009, 0.009, 0.7, 8), steel(T)), [0, 0, 0.035], [0, 0, Math.PI / 2]);
  for (const [x, r, color] of [[-0.18, 0.13, '#26262a'], [0.18, 0.1, '#b8703a']]) {   // hung by the handle hole: handle UP, pan flat against the wall, base toward the wall
    const p = fryingPan(T, { r, color }); p.rotation.set(Math.PI / 2, 0, Math.PI / 2, 'ZYX'); p.position.set(x, -(r + 0.2), 0.035); g.add(p);
    add(g, tube(T, [[x, 0.008, 0.035], [x, -0.012, 0.05], [x, -0.03, 0.04]], 0.003, steel(T))); }   // S-hook
  return g; }
// knife block: angled wooden block with handles sticking out at the slant
export function knifeBlock(T) { const g = new T.Group(), wood = M(T, '#8a5a30', { roughness: 0.7 });
  const b = add(g, new T.Mesh(new T.BoxGeometry(0.11, 0.22, 0.16), wood), [0, 0.1, 0], [-0.35, 0, 0]);
  for (let i = 0; i < 4; i++) { const hnd = new T.Mesh(new T.CylinderGeometry(0.011, 0.013, 0.11, 10), M(T, '#1e1e22', { roughness: 0.5 }));
    hnd.position.set(-0.035 + i * 0.023, 0.12 + 0.055, 0.0); b.add(hnd); hnd.castShadow = true; }
  return g; }
// chopping in progress: board, knife, sliced carrot rounds and a halved onion
export function prepBoard(T) { const g = new T.Group();
  add(g, new T.Mesh(new T.BoxGeometry(0.4, 0.022, 0.26), M(T, '#c8955a', { roughness: 0.75 })), [0, 0.011, 0]);
  const k = chefKnife(T); k.position.set(-0.02, 0.022, 0.09); k.rotation.y = 0.2; g.add(k);
  const carrot = M(T, '#f07a1a', { roughness: 0.6 });
  add(g, new T.Mesh(new T.CylinderGeometry(0.016, 0.01, 0.14, 12), carrot), [0.08, 0.04, -0.06], [0, 0, Math.PI / 2]);
  for (let i = 0; i < 6; i++) add(g, new T.Mesh(new T.CylinderGeometry(0.016, 0.016, 0.008, 12), carrot), [-0.06 - (i % 3) * 0.035, 0.026, -0.05 + Math.floor(i / 3) * 0.035]);
  const on = M(T, '#e8d2a0', { roughness: 0.5 }); add(g, new T.Mesh(new T.SphereGeometry(0.035, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), on), [0.13, 0.022, 0.06]);
  g.userData.top = 0.022; return g; }
