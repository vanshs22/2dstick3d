// Generic place builder: ANY place from a spec (archetype + overrides). Sky/light from time+weather presets, interior rooms or
// exterior terrain (+ sea), real models placed by rules (on top of, against a wall, on a wall, hanging from the ceiling).
//   const P = await buildPlace(ctx, { archetype: 'kitchen', time: 'morning', weather: 'clear', items: [...extra], remove: ['id'] })
//   P.placed[id] -> object, P.seats, P.camHint
import { formaAsset } from '../web/formaAssets.js';
import { tex, box, grassField, terrain, snow } from '../scenes/lib.js';
import { model, topOf } from '../web/models.js';
import * as P3 from '../scenes/props3d.js';
import { ARCHETYPES } from './archetypes.js';

// ---------- time + weather presets: one table so light, sky, fog and exposure always agree
export const TIMES = {
  dawn:    { el: 5,  az: 100, sun: '#ffb38a', I: 1.6, top: '#6a7ab8', hor: '#ffc0a0', hs: '#a8b0e0', hg: '#6a5050', hi: 0.9, exp: 1.0 },
  morning: { el: 24, az: 120, sun: '#fff0d8', I: 2.6, top: '#4f8fe0', hor: '#cfe4f8', hs: '#c8dcff', hg: '#7a6a50', hi: 1.2, exp: 0.95 },
  day:     { el: 55, az: 160, sun: '#fff8ec', I: 3.0, top: '#2a62d0', hor: '#a8cef2', hs: '#bcd8ff', hg: '#5a7a3a', hi: 1.4, exp: 0.85 },
  golden:  { el: 10, az: 250, sun: '#ffb060', I: 2.6, top: '#5a7ad0', hor: '#ffc880', hs: '#c0b8e0', hg: '#7a5a40', hi: 1.0, exp: 0.95 },
  sunset:  { el: 3,  az: 260, sun: '#ff7a50', I: 2.0, top: '#3a3a8a', hor: '#ff9a6a', hs: '#8a80c0', hg: '#5a4050', hi: 0.85, exp: 1.0 },
  noon:    { el: 82, az: 160, sun: '#fffaf0', I: 3.4, top: '#1a5ad0', hor: '#9ccaf8', hs: '#c8e0ff', hg: '#6a8a5a', hi: 1.5, exp: 0.8 },
  dawn2:   { el: 7, az: 100, sun: '#ffb08a', I: 2.2, top: '#4a5aa8', hor: '#ffc0a0', hs: '#a8b8e8', hg: '#8a96b8', hi: 1.1, exp: 1.0 },
  night:   { el: 35, az: 200, sun: '#9db4ff', I: 0.8, top: '#0a1430', hor: '#2a3d78', hs: '#6a80c0', hg: '#2a2440', hi: 0.8, exp: 1.05 },
};
export function sky(ctx0, time = 'day', weather = 'clear') {
  const { THREE, scene } = ctx0;
  const t = Object.assign({}, TIMES[time] || TIMES.day);
  if (weather !== 'clear') { t.I *= 0.3; t.hi *= 1.35; const grey = (c) => new THREE.Color(c).lerp(new THREE.Color('#a8adb5'), 0.65).getStyle(); t.top = grey(t.top); t.hor = grey(t.hor); }
  const c = document.createElement('canvas'); c.width = 4; c.height = 256; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 256);
  gr.addColorStop(0, t.top); gr.addColorStop(0.62, t.hor); gr.addColorStop(1, t.hor); g.fillStyle = gr; g.fillRect(0, 0, 4, 256);
  const st = new THREE.CanvasTexture(c); st.colorSpace = THREE.SRGBColorSpace; scene.background = new THREE.Color(t.hor);
  // sky DOME (not a screen gradient): its horizon is at true eye level, so the sea/land edge meets the sky where it should
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1800, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: new THREE.Color(t.top) }, hor: { value: new THREE.Color(t.hor) } },
    vertexShader: 'varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform vec3 top, hor; varying vec3 vP; void main(){ float e = clamp(vP.y, 0., 1.); gl_FragColor = vec4(mix(hor, top, pow(e, 0.45)), 1.); }' }));
  dome.userData.noInk = true; dome.renderOrder = -1; scene.add(dome);
  scene.fog = new THREE.Fog(t.hor, weather === 'fog' ? 6 : 60, weather === 'fog' ? 45 : 650);   // far haze = horizon colour: land/sea fade INTO the sky
  scene.add(new THREE.HemisphereLight(t.hs, t.hg, t.hi));
  const el = THREE.MathUtils.degToRad(t.el), az = THREE.MathUtils.degToRad(t.az);
  const sun = new THREE.DirectionalLight(t.sun, t.I); sun.position.set(Math.cos(el) * Math.sin(az) * 40, Math.sin(el) * 40, Math.cos(el) * Math.cos(az) * 40);
  if (t.el < 15) { const sd = new THREE.Mesh(new THREE.CircleGeometry(40, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color(t.sun).multiplyScalar(2.2), fog: false }));
    sd.position.copy(sun.position).normalize().multiplyScalar(1700); sd.lookAt(0, 0, 0); sd.userData.noInk = true; scene.add(sd); }   // visible sun near the horizon (blooms)
  sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 20, bottom: -20, far: 150 }); sun.shadow.bias = -0.0005; scene.add(sun);
  if (weather === 'snow' || weather === 'rain') { if (ctx0.activity) ctx0.activity.fall([-10, 10, 0, 8, -2, 30], weather === 'snow' ? { n: 900, speed: 0.7, size: 0.06 } : { n: 1800, speed: 9, size: 0.03, color: 0xaac4e8, sway: 0.02 }); else scene.add(snow(THREE, weather === 'snow' ? 700 : 1500, [-10, 10], [0, 8], [0, 30])); }
  return { sun, exp: t.exp, t };
}

// ---------- interior room: floor, back/left/right walls (front open to the camera), ceiling, skirting, wainscot, window with daylight
function room(ctx, R, sun) {
  const { THREE, scene } = ctx, { w, d, h } = R;
  const fl = tex(THREE, R.floor.kind, R.floor), wl = tex(THREE, R.wall.kind, Object.assign({ seam: '#000' }, R.wall));
  box(THREE, scene, [w, 0.1, d + 1], [0, -0.05, d / 2 - 0.5], fl, { rep: [w / 1.5, (d + 1) / 1.5] });
  const walls = { back: [[w, h, 0.15], [0, h / 2, d]], left: [[0.15, h, d + 1], [-w / 2, h / 2, d / 2 - 0.5]], right: [[0.15, h, d + 1], [w / 2, h / 2, d / 2 - 0.5]] };
  for (const [k, [sz, p]] of Object.entries(walls)) {
    if (R.window && R.window.wall === k) continue;
    box(THREE, scene, sz, p, wl, { rep: [Math.max(sz[0], sz[2]) / 2, h / 2] });
    if (R.wainscot) box(THREE, scene, [Math.max(sz[0], 0.17), 0.9, Math.max(sz[2], 0.17)].map((v, i) => i === 1 ? 0.9 : v), [p[0], 0.45, p[2]], R.wainscot);
    box(THREE, scene, [Math.max(sz[0], 0.19), 0.12, Math.max(sz[2], 0.19)], [p[0], 0.06, p[2]], '#5a3a28');                // skirting
  }
  box(THREE, scene, [w, 0.1, d + 1], [0, h, d / 2 - 0.5], tex(THREE, 'planks', { base: '#d8ccb4', seam: '#8a7a60', n: 12 }), { rep: [w / 1.5, d / 1.5] });
  const W = R.window;
  if (W) {   // the window wall is built in pieces around the opening; the opening shows bright sky and lets the sun in
    const y0 = W.sill, y1 = W.sill + W.h, x0 = W.x - W.w / 2, x1 = W.x + W.w / 2, z = d;
    const piece = (cx, cy, sw, sh) => { box(THREE, scene, [sw, sh, 0.15], [cx, cy, z], wl, { rep: [sw / 2, sh / 2] }); if (R.wainscot && cy - sh / 2 < 0.9) box(THREE, scene, [sw, Math.min(0.9, sh), 0.17], [cx, Math.min(0.9, sh) / 2, z], R.wainscot); };
    piece((-w / 2 + x0) / 2, h / 2, x0 + w / 2, h); piece((x1 + w / 2) / 2, h / 2, w / 2 - x1, h);
    piece(W.x, y0 / 2, W.w, y0); piece(W.x, (y1 + h) / 2, W.w, h - y1);
    for (const [cx, cy, sw, sh] of [[W.x, y0, W.w + 0.2, 0.08], [W.x, y1, W.w + 0.2, 0.08], [x0, (y0 + y1) / 2, 0.08, W.h], [x1, (y0 + y1) / 2, 0.08, W.h], [W.x, (y0 + y1) / 2, 0.05, W.h]]) box(THREE, scene, [sw, sh, 0.2], [cx, cy, z - 0.02], '#f2ece0');
    box(THREE, scene, [W.w + 0.3, 0.06, 0.3], [W.x, y0 - 0.02, z - 0.12], '#f2ece0');                                     // sill
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(W.w, W.h), new THREE.MeshBasicMaterial({ color: '#fff4dc' })); glow.position.set(W.x, (y0 + y1) / 2, z + 0.4); glow.rotation.y = Math.PI; glow.userData.noInk = true; scene.add(glow);
    sun.position.set(W.x * 3 + 6, y1 + 6, z + 12); sun.target.position.set(0, 0, d * 0.35); scene.add(sun.target);       // daylight through the window
    const fill = new THREE.PointLight('#ffe8c8', 6, 6, 1.4); fill.position.set(W.x, y1 - 0.2, z - 0.8); scene.add(fill);
  }
}

// ---------- exterior: terrain (+ sea with a foam line)
function outdoors(ctx, A) {
  const { THREE, scene } = ctx, G = A.ground || { kind: 'grass', base: '#5a8a38' };
  const T = terrain(THREE, scene, { flat: A.flat || [0, 6, 25], base: G.base, kind: G.kind, rep: 60, hill: A.sea ? 0 : 6, rise: A.sea ? 0 : 0.05 });
  if (A.sea) {
    const nc = document.createElement('canvas'); nc.width = nc.height = 256; const ng = nc.getContext('2d'); ng.fillStyle = 'rgb(128,128,255)'; ng.fillRect(0, 0, 256, 256);
    for (let k = 0; k < 900; k++) { const x = Math.random() * 256, y = Math.random() * 256; ng.fillStyle = `rgba(${100 + Math.random() * 56},${110 + Math.random() * 36},255,.5)`; ng.beginPath(); ng.ellipse(x, y, 6 + Math.random() * 10, 2 + Math.random() * 2, 0, 0, 7); ng.fill(); }   // wave ripple normals
    const nt = new THREE.CanvasTexture(nc); nt.wrapS = nt.wrapT = THREE.RepeatWrapping; nt.repeat.set(400, 400);
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshStandardMaterial({ color: A.sea.color, roughness: 0.18, metalness: 0.15, normalMap: nt, normalScale: new THREE.Vector2(0.6, 0.6) }));
    ctx.sea = sea; sea.rotation.x = -Math.PI / 2; sea.position.set(0, 0.05, A.sea.z + 2000); sea.userData.noInk = true; sea.receiveShadow = true; scene.add(sea);
    if (ctx.sunPos && ctx.sunPos.y < 15) {   // glitter path: a bright streak on the water from the horizon toward the camera, under the sun
      const gc = document.createElement('canvas'); gc.width = 64; gc.height = 256; const gg = gc.getContext('2d');
      for (let k = 0; k < 500; k++) { const y = Math.random() * 256, w = (1 - y / 256) * 26 + 4; gg.fillStyle = `rgba(255,220,160,${0.25 + Math.random() * 0.5})`; gg.fillRect(32 - w + Math.random() * w * 2, y, 4 + Math.random() * 6, 1.5); }
      const gl = new THREE.Mesh(new THREE.PlaneGeometry(60, 900), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(gc), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
      gl.rotation.x = -Math.PI / 2; gl.rotation.z = -Math.atan2(ctx.sunPos.x, ctx.sunPos.z); gl.position.set(ctx.sunPos.x / 40 * 450, 0.08, A.sea.z + 450); gl.userData.noInk = true; scene.add(gl); }
    const c = document.createElement('canvas'); c.width = 512; c.height = 64; const g = c.getContext('2d'); g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 6;
    for (let k = 0; k < 3; k++) { g.beginPath(); for (let x = 0; x <= 512; x += 8) g.lineTo(x, 14 + k * 16 + Math.sin(x * 0.04 + k * 2) * 5); g.stroke(); }
    const ft = new THREE.CanvasTexture(c); ft.wrapS = THREE.RepeatWrapping; ft.repeat.set(20, 1);
    if (A.noShore) { /* quay: a hard stone/ice edge, not a sandy beach */ } else {
    const foam = new THREE.Mesh(new THREE.PlaneGeometry(600, 1.2), new THREE.MeshBasicMaterial({ map: ft, transparent: true, opacity: 0.5, depthWrite: false, color: '#d8d0c0' })); foam.rotation.x = -Math.PI / 2; foam.position.set(0, 0.07, A.sea.z + 0.4); foam.userData.noInk = true; scene.add(foam);
    const wet = new THREE.Mesh(new THREE.PlaneGeometry(600, 3), new THREE.MeshStandardMaterial({ color: '#b8a070', roughness: 0.3, transparent: true, opacity: 0.6 })); wet.rotation.x = -Math.PI / 2; wet.position.set(0, 0.06, A.sea.z - 1.2); wet.userData.noInk = true; scene.add(wet);
    }
  }
  if (G.kind === 'grass') grassField(THREE, scene, 60000, -14, 14, -6, 40, 0.3);
  return T;
}

// ---------- items: real models placed by rules
async function placeItems(ctx, A, items) {
  const { THREE, scene } = ctx, placed = {}, R = A.room;
  for (let it of items) {
    let o;
    if (ctx.useForma && !it.forma && !it.id && FORMA_AUTO[it.prop] && !it.noForma) { const [fn, fp] = FORMA_AUTO[it.prop](it.opts || {}); it = { ...it, forma: fn, fp: { ...fp, ...(it.fp || {}) } }; }
    // optional Forma asset (`forma: 'crate', fp: {params}, fstyle`): used when generated GLBs exist, else falls back to it.id / it.prop below
    if (it.forma) { const g = await formaAsset(THREE, it.forma, it.fp || {}, { style: it.fstyle || ctx.formaStyle }); if (g) { o = new THREE.Group(); o.add(g); const b = new THREE.Box3().setFromObject(g); o.userData.size = b.getSize(new THREE.Vector3()); o.userData.top = b.max.y; o.userData.model = it.forma; o.userData.forma = true; } }
    if (o) { /* forma */ } else if (it.id) o = await model(THREE, it.id, { height: it.height });
    else { if (!P3[it.prop]) throw new Error(`unknown prop '${it.prop}' (builders: scenes/props3d.js, scenes/kitchenware.js)`); const raw = P3[it.prop](THREE, it.opts || {}), b = new THREE.Box3().setFromObject(raw), c = b.getCenter(new THREE.Vector3());   // same origin rule as scans: bottom centre
      raw.position.set(-c.x, -b.min.y, -c.z); o = new THREE.Group(); o.add(raw); o.userData.size = b.getSize(new THREE.Vector3()); o.userData.top = raw.userData.top; o.userData.model = it.prop; }
    if (it.id && it.hide) o.traverse(m => { if (it.hide.some(h => (m.name || '').includes(h))) m.visible = false; });   // e.g. a pot being stirred has its lid OFF: { hide: ['lid'] }
    if (it.id && it.fill) { const sz = o.userData.size, d = new THREE.Mesh(new THREE.CircleGeometry(Math.min(sz.x, sz.z) * 0.4, 24), new THREE.MeshStandardMaterial({ color: it.fill, roughness: 0.6 }));
      d.rotation.x = -Math.PI / 2; d.position.y = sz.y * 0.72; o.add(d); }   // contents: soup in a pot, water in a bucket
    const sz = o.userData.size || new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3());
    // procedural props are built with their FRONT toward +z (doors, worktop lip, hooks): on/against a wall they turn to face INTO the room.
    // (Bug found in round 4: a back-wall counter run faced the wall, its splashback stood at the front and hid the worktop.)
    const wallSide = it.wall || it.against;
    o.rotation.y = it.rot ?? ((it.prop || it.forma) && wallSide ? { back: Math.PI, left: Math.PI / 2, right: -Math.PI / 2 }[wallSide] ?? 0 : 0);
    const depth = Math.abs(Math.cos(o.rotation.y)) * sz.z + Math.abs(Math.sin(o.rotation.y)) * sz.x, width = Math.abs(Math.cos(o.rotation.y)) * sz.x + Math.abs(Math.sin(o.rotation.y)) * sz.z;
    if (it.beside) { const b = placed[it.beside]; if (!b) throw new Error(`'${it.id || it.prop}' is beside '${it.beside}', which is not placed (yet)`);
      // beside: sit at the named side of the other object's real edge, turned to face it (chairs at tables, stools at counters)
      const bs = b.userData.size, side = it.side || 'left', gap = (it.gap ?? 0.05) + (side === 'left' || side === 'right' ? width : depth) / 2;
      const off = { left: [-(bs.x / 2 + gap), 0], right: [bs.x / 2 + gap, 0], front: [0, -(bs.z / 2 + gap)], back: [0, bs.z / 2 + gap] }[side];
      o.position.set(b.position.x + off[0] + (it.dx || 0), b.position.y, b.position.z + off[1] + (it.dz || 0));
      if (it.rot === undefined) o.rotation.y = { left: Math.PI / 2, right: -Math.PI / 2, front: 0, back: Math.PI }[side]; }
    else if (it.on) { const b = placed[it.on]; if (!b) throw new Error(`'${it.id || it.prop}' is placed on '${it.on}', which is not placed (yet)`);
      o.position.set(b.position.x + (it.dx || 0), topOf(b) - 0.005, b.position.z + (it.dz || 0));
      // a thing ON a surface stays ON it: keep its footprint inside the support's top (2 cm margin); a plate never hangs off a table edge
      const sb = new THREE.Box3().setFromObject(b), m = 0.02 - (it.overhang || 0), hx = width / 2, hz = depth / 2, x0 = o.position.x, z0 = o.position.z;   // overhang: a pan handle may stick out past the edge
      o.position.x = Math.min(sb.max.x - m - hx, Math.max(sb.min.x + m + hx, o.position.x)); o.position.z = Math.min(sb.max.z - m - hz, Math.max(sb.min.z + m + hz, o.position.z));
      if (Math.hypot(o.position.x - x0, o.position.z - z0) > 0.01) console.error(`PLACE ISSUE ${it.id || it.prop} overhung the edge of ${it.on}; moved ${(Math.hypot(o.position.x - x0, o.position.z - z0) * 100).toFixed(0)} cm inward`);
      // things on one surface never interpenetrate: push the newcomer sideways clear of each earlier neighbour, else report
      const mine = () => { o.updateMatrixWorld(true); return new THREE.Box3().setFromObject(o); }, others = (onSurface[it.on] = onSurface[it.on] || []);
      for (let pass = 0; pass < 3; pass++) for (const q of others) { const A = mine(); if (A.max.x <= q.box.min.x + 0.005 || A.min.x >= q.box.max.x - 0.005 || A.max.z <= q.box.min.z + 0.005 || A.min.z >= q.box.max.z - 0.005) continue;
        const dxp = q.box.max.x - A.min.x + 0.02, dxn = A.max.x - q.box.min.x + 0.02; o.position.x += (A.getCenter(new THREE.Vector3()).x >= q.box.getCenter(new THREE.Vector3()).x ? dxp : -dxn); }
      { const A = mine(); const hit = others.find(q => !(A.max.x <= q.box.min.x + 0.005 || A.min.x >= q.box.max.x - 0.005 || A.max.z <= q.box.min.z + 0.005 || A.min.z >= q.box.max.z - 0.005));
        if (hit) console.error(`PLACE ISSUE COLLISION ${it.id || it.prop} overlaps ${hit.name} on ${it.on}: no room, choose another spot or a smaller object`);
        if (!it.overhang && (A.min.x < sb.min.x - 0.01 || A.max.x > sb.max.x + 0.01)) console.error(`PLACE ISSUE ${it.id || it.prop} pushed off the edge of ${it.on} by its neighbours`);
        others.push({ name: it.id || it.prop, box: A }); } }
    else if (it.against && R) { const a = it.at || [0];
      if (it.against === 'back') o.position.set(a[0], 0, R.d - 0.08 - depth / 2);
      if (it.against === 'left') o.position.set(-R.w / 2 + 0.08 + width / 2, 0, a[0]);
      if (it.against === 'right') o.position.set(R.w / 2 - 0.08 - width / 2, 0, a[0]); }
    else if (it.wall && R) { const y = it.at[1] - sz.y / 2;
      if (it.wall === 'back') o.position.set(it.at[0], y, R.d - 0.08 - sz.z / 2);
      if (it.wall === 'left') { if (it.rot === undefined) o.rotation.y = Math.PI / 2; o.position.set(-R.w / 2 + 0.08 + sz.z / 2, y, it.at[0]); }
      if (it.wall === 'right') { if (it.rot === undefined) o.rotation.y = -Math.PI / 2; o.position.set(R.w / 2 - 0.08 - sz.z / 2, y, it.at[0]); } }
    else if (it.ceiling && R) o.position.set(it.ceiling[0], R.h - sz.y, it.ceiling[1]);
    else o.position.set(it.at[0], (it.y || 0) + (ctx.heightAt ? ctx.heightAt(it.at[0], it.at[1]) : 0), it.at[1]);
    // layout check: nothing mounted on the window wall may cover the window opening
    if (R && R.window && it.prop !== 'curtains' && it.forma !== 'window' && (it.wall === R.window.wall || it.against === R.window.wall)) { const W = R.window; o.updateMatrixWorld(true); let hit = false;
      o.traverse(m => { if (!m.isMesh || hit) return; const bb = new THREE.Box3().setFromObject(m);   // per part: a counter run's tall splashback beside the window is fine
        if (bb.max.x > W.x - W.w / 2 + 0.02 && bb.min.x < W.x + W.w / 2 - 0.02 && bb.max.y > W.sill + 0.05 && bb.min.y < W.sill + W.h - 0.02) hit = true; });
      if (hit) console.error(`PLACE ISSUE ${it.id || it.prop} covers the window opening`); }
    scene.add(o); placed[it.id || it.prop] = placed[it.id || it.prop] || o; (placed.all = placed.all || []).push({ id: it.id || it.prop, o });   // all copies, in order
  }
  return placed;
}

const onSurface = {};   // support id -> footprints already standing on it (reset per place)
// Forma is the default source for procedural props that have a parameterised Forma equivalent (spec.forma === false turns it off; no Forma / generation failure -> the old builder runs)
const FORMA_AUTO = {
  crate: (o) => ['crate', { w: o.w || 0.9, d: o.d || 0.7, h: o.h || 0.7 }], barrel: () => ['barrel', {}], bench: () => ['furniture', { kind: 'bench' }], lampPost: (o) => ['lamp', { h: o.h || 3.4 }],
  building: (o) => ['building', { w: o.w || 7, d: o.d || 5, floors: o.floors || 2, wall: o.wall === 'brick' ? 'brick' : 'plaster', ...(o.roof ? { roof: o.roof } : {}), seed: Math.round(((o.w || 7) * 7 + (o.floors || 2) * 3) % 20) }],
  pier: (o) => ['pier', { len: o.len || 10.2, wid: o.wid || 6.0, deckTop: 0.91 }] };
export async function buildPlace(ctx, spec) {
  ctx.useForma = spec.forma !== false; ctx.formaStyle = spec.formaStyle || (spec.time === 'night' ? 'nightHarbour' : spec.archetype === 'tudor' ? 'tudorWarm' : 'dayClean');
  for (const k in onSurface) delete onSurface[k];
  const A = Object.assign({}, ARCHETYPES[spec.archetype] || {}, spec);
  const S = sky(ctx, spec.time || 'day', spec.weather || 'clear');
  ctx.sunPos = S.sun.position.clone();
  if (A.kind === 'interior') { room(ctx, A.room, S.sun); ctx.scene.fog = null; ctx.scene.background = new ctx.THREE.Color('#2a2420'); }
  else { const T = outdoors(ctx, A); ctx.heightAt = T.heightAt; }
  if (A.sea && ctx.scene.fog) { ctx.scene.fog.near = 25; ctx.scene.fog.far = 280; }   /* sea air: the water lightens into the sky at the horizon (aerial perspective + Fresnel), never a hard dark line */
  const items = (A.items || []).filter(i => !(spec.remove || []).includes(i.id || i.prop)).concat(spec.extra || []);
  const placed = await placeItems(ctx, A, items);
  if (ctx.activity) { if (ctx.sea) ctx.activity.water(ctx.sea); (placed.all || []).forEach((e, i) => { if (/ship|boat|pinnace|barge/.test(e.id || '')) ctx.activity.rock(e.o, { phase: i * 1.7, amp: 0.05, period: 5 + i }); }); }   // water travels, ships rock
  return { placed, sun: S.sun, exp: S.exp, room: A.room };
}
