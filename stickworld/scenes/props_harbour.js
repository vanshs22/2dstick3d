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
// HERO ICE: a block you can frame as the star of a shot: bevelled, translucent blue with a frosted core, bright edges, slow glints, and optional dripping
function iceTexture(T) { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#e8f8ff'); gr.addColorStop(0.45, '#9fd8f4'); gr.addColorStop(1, '#5aa8d8'); g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  let sd = 11; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  g.globalAlpha = 0.5; for (let i = 0; i < 26; i++) { g.strokeStyle = i % 3 ? '#ffffff' : '#3a8ac0'; g.lineWidth = 0.8 + r() * 1.6; g.beginPath(); let x = r() * 256, y = r() * 256; g.moveTo(x, y); for (let k = 0; k < 5; k++) { x += (r() - 0.5) * 60; y += (r() - 0.3) * 50; g.lineTo(x, y); } g.stroke(); }   // fractures
  g.globalAlpha = 0.55; for (let i = 0; i < 70; i++) { g.fillStyle = '#ffffff'; g.beginPath(); g.arc(r() * 256, r() * 256, 0.8 + r() * 2.4, 0, 7); g.fill(); }   // trapped air bubbles
  g.globalAlpha = 0.35; const fr = g.createRadialGradient(128, 128, 60, 128, 128, 180); fr.addColorStop(0, 'rgba(255,255,255,0)'); fr.addColorStop(1, 'rgba(255,255,255,1)'); g.globalAlpha = 0.55; g.fillStyle = fr; g.fillRect(0, 0, 256, 256);   // frost toward the edges
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; }
export function heroIce(T, { w = 1.7, h = 1.3, d = 1.3, ctx = null } = {}) { const g = new T.Group();
  // Solid-looking ice WITHOUT three.js transmission: transmission re-renders the opaque scene (character cards included) into the block, which showed ghost cards inside it.
  // Thickness is faked with a darker inner core + internal fracture sheets and bubbles; a fresnel rim gives the bright edge; surface stays glossy.
  const mat = new T.MeshPhysicalMaterial({ map: iceTexture(T), color: '#78b4d6', roughness: 0.4, metalness: 0, transparent: true, opacity: 0.9, clearcoat: 0.45, clearcoatRoughness: 0.18, envMapIntensity: 0.85, emissive: '#2f7fb0', emissiveIntensity: 0.06 });
  mat.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n  float fr = pow(1.0 - abs(dot(normalize(vNormal), normalize(vViewPosition))), 2.6); totalEmissiveRadiance += vec3(0.55, 0.85, 1.0) * fr * 0.45;'); };
  const shell = new T.Mesh(new RoundedBoxGeometry(w, h, d, 6, 0.09), mat); shell.castShadow = false; shell.receiveShadow = true; g.add(shell);
  const core = new T.Mesh(new RoundedBoxGeometry(w * 0.78, h * 0.76, d * 0.78, 4, 0.18), new T.MeshBasicMaterial({ color: '#4f9ccc', transparent: true, opacity: 0.55, depthWrite: false })); core.userData.noInk = true; g.add(core);
  for (let i = 0; i < 9; i++) { const f = new T.Mesh(new T.PlaneGeometry(w * (0.25 + 0.08 * (i % 4)), h * (0.2 + 0.07 * (i % 3))), new T.MeshBasicMaterial({ color: '#d8f2ff', transparent: true, opacity: 0.22, side: T.DoubleSide, depthWrite: false }));
    f.position.set(((i * 37) % 11 - 5) * w * 0.05, ((i * 53) % 9 - 4) * h * 0.06, ((i * 29) % 7 - 3) * d * 0.07); f.rotation.set(((i * 17) % 5) * 0.5, ((i * 41) % 7) * 0.45, ((i * 23) % 6) * 0.3); f.userData.noInk = true; g.add(f); }   // internal fracture sheets
  for (let i = 0; i < 26; i++) { const b = new T.Mesh(new T.SphereGeometry(0.012 + (i % 4) * 0.004, 6, 5), new T.MeshBasicMaterial({ color: '#f2fbff', transparent: true, opacity: 0.55 })); b.position.set(((i * 47) % 13 - 6) / 13 * w * 0.8, ((i * 31) % 11 - 5) / 11 * h * 0.8, ((i * 19) % 9 - 4) / 9 * d * 0.8); b.userData.noInk = true; g.add(b); }   // trapped bubbles
  g.userData.shell = shell; g.userData.size = [w, h, d]; return g; }
export function dripEmitter(ctx, pos, { n = 3, h = 0.9, color = '#bfe8ff' } = {}) { const T = ctx.THREE, ds = []; for (let i = 0; i < n; i++) { const m = new T.Mesh(new T.SphereGeometry(0.025, 8, 6), new T.MeshBasicMaterial({ color })); m.userData.noInk = true; ctx.scene.add(m); ds.push(m); }
  ctx.activity.custom((t) => ds.forEach((m, i) => { const ph = (t * 0.7 + i / n) % 1; m.position.set(pos[0] + (i - 1) * 0.35, pos[1] - ph * ph * h, pos[2] + (i % 2) * 0.2); m.scale.set(1, 1 + ph * 1.2, 1); m.visible = ph < 0.97; })); }
// LIFT RIG: a visible block-and-tackle + sling so a load hangs from a derrick believably, a haul line down to the crew, and a pendulum sway with inertia
// (the hook is pulled in steps by the crew, the load lags behind it, the ropes tilt with it). hook/der come from derrick(); ice is a child of hook (ice.position = (0,-L,0)).
export function liftRig(ctx, { der: der0, hook, ice, dims, haul = [], sway = 0.07 }) {
  const T = ctx.THREE, V = (...a) => new T.Vector3(...a), rope = M(T, '#c8b890', { roughness: 1 }), iron = M(T, '#2a2a30', { metalness: 0.6, roughness: 0.4 }), wood = M(T, '#5a3d22');
  const der = der0.children[0].userData.hook ? der0.children[0] : der0; der.userData.rope.visible = false; const L = -ice.position.y, lines = [];
  const seg = (a, b, r = 0.014, mat = rope) => { const m = new T.Mesh(new T.CylinderGeometry(r, r, 1, 5), mat); ctx.scene.add(m); lines.push({ m, a, b }); return m; };
  const tipW = () => der.localToWorld(V(der.userData.boom * 0.93, der.userData.h - 0.42, 0)), ringW = () => hook.localToWorld(V(0, 0.12, 0));
  const blk = (par) => { const g = new T.Group(); add(g, new T.Mesh(new T.BoxGeometry(0.2, 0.34, 0.16), wood)); for (const s of [-1, 1]) { const w = add(g, new T.Mesh(new T.CylinderGeometry(0.08, 0.08, 0.05, 12), iron), [0, s * 0.07, 0], [Math.PI / 2, 0, 0]); } par.add(g); return g; };
  const tipBlk = blk(ctx.scene), hookBlk = blk(hook); hookBlk.position.set(0, 0.28, 0);
  for (const dz of [-0.05, 0, 0.05]) seg(() => tipW().add(V(0, 0, dz)), () => ringW().add(V(0, 0.2, dz)), 0.012);   // three falls of the tackle
  const cs = []; for (const sx of [-1, 1]) for (const sz of [-1, 1]) cs.push([sx * dims.w * 0.38, dims.h / 2 - 0.02, sz * dims.d * 0.38]);
  for (const c of cs) seg(() => hook.localToWorld(V(0, 0.08, 0)), () => ice.localToWorld(V(...c)), 0.016);   // four sling legs from the ring to the load
  for (const y of [0.24, -0.24]) { const o = 0.045, w = dims.w + 0.04, d = dims.d + 0.04, hy = dims.h * y;    // strapping around the block
    for (const [sx, sz, bx, bz] of [[0, 1, w, 0.05], [0, -1, w, 0.05], [1, 0, 0.05, d], [-1, 0, 0.05, d]]) { const m = new T.Mesh(new T.BoxGeometry(bx, 0.07, bz), rope); m.position.set(sx * w / 2, hy, sz * d / 2); ice.add(m); } }
  const foot = () => der.localToWorld(V(0.18, 1.0, 0.25)), hold = []; for (const c of haul) { seg(tipW, foot, 0.012); const hh = () => c.position.clone().add(V(0, 0.95, 0)); seg(foot, hh, 0.013); }
  seg(() => ringW(), () => ringW().add(V(0, 0.01, 0)), 0.0001);
  ctx.activity.custom((t) => { const w = 1.6, th = sway * Math.sin(w * t - 0.9) * (0.8 + 0.3 * Math.sin(0.5 * t)), pulse = 0.5 - 0.5 * Math.cos(2 * Math.PI * (t - 0.25) / 1.3);
    hook.position.x = (hook.userData.x0 ??= hook.position.x) + 0.05 * Math.sin(w * t + 0.2); hook.position.y = (hook.userData.y0 ??= hook.position.y) + 0.06 * pulse;
    ice.position.set(L * Math.sin(th), -L * Math.cos(th), 0); ice.rotation.z = -th * 0.7; ice.rotation.y = 0.05 * Math.sin(0.9 * t);
    ctx.scene.updateMatrixWorld(true); tipBlk.position.copy(tipW()); tipBlk.rotation.y = 0; tipBlk.updateMatrixWorld(true);
    for (const { m, a, b } of lines) { const A = a(), B = b(), d = B.clone().sub(A), len = d.length() || 1e-3; m.position.copy(A).addScaledVector(d, 0.5); m.scale.set(1, len, 1); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); } });
  return { tipBlk, hookBlk };
}
