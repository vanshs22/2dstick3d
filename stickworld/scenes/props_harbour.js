// Props for the Tudor remake: winter spruce, ice sledge, derrick crane, Calcutta dome buildings, market stalls, cutaway hull for diagrams, ledger, labels.
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
const M = (T, color, o = {}) => new T.MeshStandardMaterial(Object.assign({ color, roughness: 0.8 }, o));
const add = (g, m, pos = [0, 0, 0], rot = [0, 0, 0]) => { m.position.set(...pos); m.rotation.set(...rot); m.castShadow = m.receiveShadow = true; g.add(m); return m; };
export function spruce(T, { h = 6 } = {}) { const g = new T.Group(); add(g, new T.Mesh(new T.CylinderGeometry(0.12, 0.18, h * 0.25, 8), M(T, '#4a3220')), [0, h * 0.12, 0]);
  for (let i = 0; i < 5; i++) { const k = i / 5, r = (1 - k) * h * 0.2 + 0.25; add(g, new T.Mesh(new T.ConeGeometry(r, h * 0.28, 9), M(T, i % 2 ? '#1f5a3a' : '#276b44', { roughness: 0.9 })), [0, h * 0.2 + k * h * 0.7, 0]);
    add(g, new T.Mesh(new T.ConeGeometry(r * 0.7, h * 0.1, 9), M(T, '#f2f6fb', { roughness: 1 })), [0, h * 0.2 + k * h * 0.7 + h * 0.1, 0]); }   // snow on each tier
  return g; }
export function sledge(T, { n = 6 } = {}) { const g = new T.Group(), wood = M(T, '#7a5230');
  for (const x of [-0.45, 0.45]) { add(g, new T.Mesh(new T.BoxGeometry(0.08, 0.06, 2.0), M(T, '#2a2a30', { metalness: 0.4 })), [x, 0.05, 0]); add(g, new T.Mesh(new T.BoxGeometry(0.08, 0.16, 2.0), wood), [x, 0.16, 0]); }
  add(g, new T.Mesh(new T.BoxGeometry(1.1, 0.07, 2.0), wood), [0, 0.26, 0]);
  for (let i = 0; i < n; i++) { const b = new T.Mesh(new RoundedBoxGeometry(0.5, 0.38, 0.55, 3, 0.03), new T.MeshPhysicalMaterial({ color: '#a8def2', roughness: 0.1, transmission: 0.2, transparent: true, opacity: 0.9, emissive: '#2a6a88', emissiveIntensity: 0.25 })); add(g, b, [(i % 2 - 0.5) * 0.52, 0.49 + Math.floor(i / 6) * 0.38, (Math.floor(i / 2) % 3 - 1) * 0.58]); }
  g.userData.top = 0.7; return g; }
// derrick: mast + boom + rope + hook. userData.hook = the hook group (move it with activity.custom); userData.boomTip = world offset of the boom tip
export function derrick(T, { h = 6, boom = 4 } = {}) { const g = new T.Group(), wood = M(T, '#6a4a2a'), iron = M(T, '#2a2a30', { metalness: 0.5 });
  add(g, new T.Mesh(new T.BoxGeometry(0.5, 0.4, 0.5), M(T, '#5a5a60')), [0, 0.2, 0]); add(g, new T.Mesh(new T.CylinderGeometry(0.14, 0.2, h, 8), wood), [0, h / 2, 0]);
  const b = add(g, new T.Mesh(new T.CylinderGeometry(0.09, 0.12, boom, 8), wood), [boom / 2 * 0.94, h - 0.5, 0], [0, 0, -Math.PI / 2 + 0.12]);
  add(g, new T.Mesh(new T.CylinderGeometry(0.02, 0.02, boom * 0.9, 6), iron), [boom * 0.45, h - 0.2, 0], [0, 0, -Math.PI / 2 + 0.36]);   // stay rope
  const hook = new T.Group(); hook.position.set(boom * 0.93, h - 0.5 - 1.2, 0); const rope = add(hook, new T.Mesh(new T.CylinderGeometry(0.018, 0.018, 3, 6), M(T, '#c8b890')), [0, 1.5, 0]); add(hook, new T.Mesh(new T.TorusGeometry(0.1, 0.03, 6, 12, Math.PI * 1.4), iron), [0, -0.05, 0], [0, 0, Math.PI]);
  g.add(hook); g.userData.hook = hook; g.userData.rope = rope; g.userData.h = h; g.userData.boom = boom; return g; }
// Calcutta colonial building: columned portico, arched windows, dome, balustrade
export function domeBuilding(T, { w = 8, d = 6, h = 7, color = '#efe0b8', dome = '#f6f2ea', trim = '#c8a878' } = {}) { const g = new T.Group();
  add(g, new T.Mesh(new T.BoxGeometry(w, h, d), M(T, color)), [0, h / 2, 0]); add(g, new T.Mesh(new T.BoxGeometry(w + 0.3, 0.3, d + 0.3), M(T, trim)), [0, h, 0]);
  for (let f = 0; f < 2; f++) for (let i = 0; i < Math.floor(w / 1.8); i++) { const x = -w / 2 + 1.1 + i * 1.8; add(g, new T.Mesh(new T.BoxGeometry(0.8, 1.5, 0.1), M(T, '#24303a')), [x, 1.9 + f * 3.2, d / 2 + 0.03]); add(g, new T.Mesh(new T.CylinderGeometry(0.4, 0.4, 0.1, 12, 1, false, 0, Math.PI), M(T, '#24303a')), [x, 2.65 + f * 3.2, d / 2 + 0.03], [Math.PI / 2, 0, 0]); add(g, new T.Mesh(new T.BoxGeometry(1.0, 0.12, 0.2), M(T, trim)), [x, 1.12 + f * 3.2, d / 2 + 0.08]); }
  for (let i = 0; i < 4; i++) add(g, new T.Mesh(new T.CylinderGeometry(0.22, 0.26, h - 1, 12), M(T, '#fbf7ee')), [-1.5 + i * 1.0, (h - 1) / 2 + 0.2, d / 2 + 0.7]);   // portico columns
  add(g, new T.Mesh(new T.BoxGeometry(4.4, 0.4, 1.8), M(T, trim)), [0, h - 0.4, d / 2 + 0.6]);
  const dm = add(g, new T.Mesh(new T.SphereGeometry(w * 0.28, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), M(T, dome, { roughness: 0.5 })), [0, h + 0.15, 0]); add(g, new T.Mesh(new T.CylinderGeometry(w * 0.28, w * 0.28, 0.8, 24), M(T, trim)), [0, h + 0.4, 0]);
  add(g, new T.Mesh(new T.ConeGeometry(0.12, 0.8, 8), M(T, '#d8b040', { metalness: 0.6 })), [0, h + w * 0.28 + 0.9, 0]); return g; }
// market stall: counter, striped awning, poles, goods
export function stall(T, { color = '#d8402a', goods = '#d8a030', w = 2.2 } = {}) { const g = new T.Group(); add(g, new T.Mesh(new T.BoxGeometry(w, 0.9, 0.9), M(T, '#8a5a30')), [0, 0.45, 0]); add(g, new T.Mesh(new T.BoxGeometry(w + 0.1, 0.08, 1.0), M(T, '#a8703a')), [0, 0.92, 0]);
  for (const x of [-w / 2, w / 2]) add(g, new T.Mesh(new T.CylinderGeometry(0.04, 0.04, 2.5, 6), M(T, '#5a3a20')), [x, 1.25, -0.4]);
  const aw = add(g, new T.Mesh(new T.PlaneGeometry(w + 0.5, 1.5, 8, 1), new T.MeshStandardMaterial({ color, side: 2, roughness: 0.8 })), [0, 2.5, 0.05], [-0.9, 0, 0]);
  for (let i = 0; i < 5; i++) add(g, new T.Mesh(new T.SphereGeometry(0.16, 10, 8), M(T, goods)), [-w / 2 + 0.3 + i * (w - 0.6) / 4, 1.1, 0.05]); g.userData.top = 0.96; return g; }
// diagram: hull cutaway (U-shaped wooden hull seen from the end), blocks inside; returns group with userData.{blocks[], sawdust, water}
export function hullSection(T, { w = 4.2, h = 2.6, ice = true, sawdust = 0.28 } = {}) { const g = new T.Group(), wood = M(T, '#8a5a32');
  const shape = new T.Shape(); shape.moveTo(-w / 2, h); shape.quadraticCurveTo(-w / 2 - 0.1, 0.2, -w * 0.28, 0); shape.lineTo(w * 0.28, 0); shape.quadraticCurveTo(w / 2 + 0.1, 0.2, w / 2, h); shape.lineTo(w / 2 - 0.22, h); shape.quadraticCurveTo(w / 2 - 0.3, 0.45, w * 0.26, 0.22); shape.lineTo(-w * 0.26, 0.22); shape.quadraticCurveTo(-w / 2 + 0.3, 0.45, -w / 2 + 0.22, h); shape.lineTo(-w / 2, h);
  const geo = new T.ExtrudeGeometry(shape, { depth: 0.5, bevelEnabled: false }); geo.translate(0, 0, -0.25); add(g, new T.Mesh(geo, wood)); g.userData.blocks = [];
  if (ice) { const inner = w * 0.46; for (let r = 0; r < 3; r++) for (let c = 0; c < 4 - (r === 2 ? 1 : 0); c++) { const b = new T.Mesh(new RoundedBoxGeometry(0.62, 0.5, 0.42, 3, 0.04), new T.MeshPhysicalMaterial({ color: '#9fd8f0', roughness: 0.1, transmission: 0.2, transparent: true, opacity: 0.92, emissive: '#2a7a9a', emissiveIntensity: 0.35 }));
      b.position.set(-1.0 + c * 0.68 + (r === 2 ? 0.34 : 0), 0.5 + r * 0.54, 0); g.add(b); g.userData.blocks.push(b); } }
  if (sawdust) for (const [x, y, sx, sy] of [[-1.5, 1.0, 0.18, 1.6], [1.5, 1.0, 0.18, 1.6], [0, 0.28, 3.4, 0.16], [0, 2.05, 3.4, 0.16]]) add(g, new T.Mesh(new T.BoxGeometry(sx, sy, 0.42), M(T, '#d9b070', { roughness: 1 })), [x, y, 0]);   // sawdust walls floor ceiling
  return g; }
export function heatArrow(T, { color = '#ff6a2a', len = 0.9 } = {}) { const g = new T.Group(); add(g, new T.Mesh(new T.CylinderGeometry(0.07, 0.07, len, 8), new T.MeshBasicMaterial({ color })), [0, 0, 0]); add(g, new T.Mesh(new T.ConeGeometry(0.17, 0.32, 10), new T.MeshBasicMaterial({ color })), [0, -len / 2 - 0.1, 0], [Math.PI, 0, 0]); g.rotation.z = 0; return g; }
export function labelSprite(T, text, { color = '#ffffff', bg = 'rgba(20,24,40,.85)', size = 0.5 } = {}) { const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'); g.fillStyle = bg; g.beginPath(); g.roundRect(4, 4, 504, 120, 28); g.fill(); g.strokeStyle = color; g.lineWidth = 6; g.stroke();
  g.fillStyle = color; let fs = 64; g.font = `bold ${fs}px sans-serif`; while (g.measureText(text).width > 470 && fs > 20) { fs -= 4; g.font = `bold ${fs}px sans-serif`; } g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 256, 68);   /* shrink to fit the plate */ const s = new T.Sprite(new T.SpriteMaterial({ map: new T.CanvasTexture(c), transparent: true, depthTest: false })); s.scale.set(size * 4, size, 1); s.renderOrder = 10; s.userData.noInk = true; return s; }
export function ledger(T) { const g = new T.Group(); add(g, new T.Mesh(new T.BoxGeometry(0.62, 0.05, 0.44), M(T, '#5a2a22')), [0, 0.025, 0]);
  const c = document.createElement('canvas'); c.width = 256; c.height = 180; const x = c.getContext('2d'); x.fillStyle = '#f2e8d0'; x.fillRect(0, 0, 256, 180); x.strokeStyle = '#8a7a5a'; x.lineWidth = 2; for (let i = 0; i < 9; i++) { x.beginPath(); x.moveTo(12, 20 + i * 18); x.lineTo(244, 20 + i * 18); x.stroke(); } x.fillStyle = '#2a2a3a'; x.font = 'bold 20px serif'; for (let i = 0; i < 8; i++) { x.fillText(['1833', '180 tons', '100 tons', 'ice', 'Calcutta', 'profit', '$', 'paid'][i], 20, 16 + i * 18 + (i === 5 ? 0 : 0)); x.fillText(String(40 + i * 33) + '.', 160, 16 + i * 18); }
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; add(g, new T.Mesh(new T.PlaneGeometry(0.56, 0.38), new T.MeshStandardMaterial({ map: t, roughness: 0.9 })), [0, 0.056, 0], [-Math.PI / 2, 0, 0]); g.userData.top = 0.06; return g; }
