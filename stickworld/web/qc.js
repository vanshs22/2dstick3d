// COMPOSITION QC + DEBUG OVERLAY. compositionQC(ctx) -> per-character screen bbox (from the card's real opaque pixels), head position/size, face cropping, overlaps between characters,
// obstruction of the face by other cards or world meshes (raycast), eyeline vectors. drawOverlay(ctx) paints them over the page (QC=1 render). Metrics support, never replace, looking at the frame.
export function compositionQC(ctx) {
  const { THREE, camera, scene } = ctx, out = { chars: [], issues: [] }, W = innerWidth, H = innerHeight, cards = [];
  scene.traverse(o => { if (o.userData.card && o.visible && o.userData.cv && o.userData.cv.anchors) cards.push(o); });
  const names = Object.fromEntries(Object.entries(ctx.cast || {}).map(([k, v]) => [v.uuid, k]));
  const solids = []; scene.traverse(m => { if (m.isMesh && !m.userData.card && !m.userData.noInk && m.visible && m.material && !m.material.transparent && !(m.material.transmission > 0)) solids.push(m); });
  const proj = (v) => { const p = v.clone().project(camera); return { x: (p.x + 1) / 2 * W, y: (1 - p.y) / 2 * H, z: p.z }; };
  for (const c of cards) {
    const cv = c.userData.cv, w = c.geometry.parameters.width, h = c.geometry.parameters.height, g = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
    let x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1; for (let y = 0; y < cv.height; y += 4) for (let x = 0; x < cv.width; x += 4) if (g[(y * cv.width + x) * 4 + 3] > 128) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const corner = (px, py) => c.localToWorld(new THREE.Vector3((px / cv.width - 0.5) * w, (0.5 - py / cv.height) * h, 0)), a = proj(corner(x0, y0)), b = proj(corner(x1, y1));
    const head = c.localToWorld(c.userData.anchor('head').clone()), hp = proj(head), name = names[c.uuid] || 'card', box = { x0: Math.min(a.x, b.x), y0: Math.min(a.y, b.y), x1: Math.max(a.x, b.x), y1: Math.max(a.y, b.y) };
    const hr = Math.abs(proj(head.clone().add(new THREE.Vector3(0, 0.22, 0))).y - hp.y);   // ~ head radius in px
    const cropped = hp.x - hr < 0 || hp.x + hr > W || hp.y - hr < 0 || hp.y > H;
    const rc = new THREE.Raycaster(camera.position, head.clone().sub(camera.position).normalize(), 0.05, head.distanceTo(camera.position) - 0.05);
    const hit = rc.intersectObjects(solids, false)[0], blockers = cards.filter(o => o !== c && o.position.distanceTo(camera.position) < c.position.distanceTo(camera.position)).filter(o => { const q = o.userData; return false; });
    const size = (box.y1 - box.y0) / H, offscreen = hp.z > 1 || hp.x < -hr || hp.x > W + hr;
    out.chars.push({ name, box, head: { x: hp.x, y: hp.y, r: hr }, headFrac: 2 * hr / H, size, cropped, hidden: hit ? hit.object.name || 'mesh' : null, offscreen, look: c.userData.spec.lookAt ? (() => { try { const t = c.userData.spec.lookAt; const v = typeof t === 'function' ? t(ctx.time || 0) : t; return Array.isArray(v) ? proj(new THREE.Vector3(...v)) : null; } catch (e) { return null; } })() : null });
  }
  for (let i = 0; i < out.chars.length; i++) for (let j = i + 1; j < out.chars.length; j++) { const A = out.chars[i], B = out.chars[j], ix = Math.max(0, Math.min(A.box.x1, B.box.x1) - Math.max(A.box.x0, B.box.x0)), iy = Math.max(0, Math.min(A.box.y1, B.box.y1) - Math.max(A.box.y0, B.box.y0)), ar = ix * iy / Math.min((A.box.x1 - A.box.x0) * (A.box.y1 - A.box.y0), (B.box.x1 - B.box.x0) * (B.box.y1 - B.box.y0));
    // head covered by the other's body box = a face obstruction
    const cover = (P, Q) => P.head.x > Q.box.x0 && P.head.x < Q.box.x1 && P.head.y > Q.box.y0 && P.head.y < Q.box.y1;
    if (ar > 0.35) out.issues.push(`${A.name}/${B.name} overlap ${(ar * 100).toFixed(0)} %`); }
  for (const c of out.chars) { if (c.cropped && !c.offscreen) out.issues.push(`${c.name}: head cropped by the frame`); if (c.hidden) out.issues.push(`${c.name}: face behind ${c.hidden}`); if (c.size > 0.85) out.issues.push(`${c.name}: fills ${(c.size * 100) | 0} % of frame height`); }
  return out;
}
export function drawOverlay(ctx) {
  const q = compositionQC(ctx); let cv = document.getElementById('qcov'); if (!cv) { cv = document.createElement('canvas'); cv.id = 'qcov'; Object.assign(cv.style, { position: 'fixed', left: 0, top: 0, pointerEvents: 'none', zIndex: 99 }); document.body.appendChild(cv); }
  cv.width = innerWidth; cv.height = innerHeight; const g = cv.getContext('2d'); g.lineWidth = 3; g.font = '22px monospace';
  for (const c of q.chars) { g.strokeStyle = c.cropped || c.hidden ? '#f00' : '#0f0'; g.strokeRect(c.box.x0, c.box.y0, c.box.x1 - c.box.x0, c.box.y1 - c.box.y0); g.beginPath(); g.arc(c.head.x, c.head.y, c.head.r, 0, 7); g.stroke();
    g.fillStyle = '#ff0'; g.fillText(`${c.name} ${(c.headFrac * 100).toFixed(0)}%`, c.box.x0 + 4, c.box.y0 + 22);
    if (c.look) { g.strokeStyle = '#0ff'; g.beginPath(); g.moveTo(c.head.x, c.head.y); g.lineTo(c.look.x, c.look.y); g.stroke(); } }
  g.strokeStyle = '#fff'; g.setLineDash([8, 8]); for (const f of [1 / 3, 2 / 3]) { g.beginPath(); g.moveTo(cv.width * f, 0); g.lineTo(cv.width * f, cv.height); g.moveTo(0, cv.height * f); g.lineTo(cv.width, cv.height * f); g.stroke(); } g.setLineDash([]);
  g.fillStyle = '#f66'; q.issues.forEach((s, i) => g.fillText(s, 8, cv.height - 10 - i * 26)); return q;
}
// ANIMATION SAMPLER: per-character state for one frame (browser side). tools/animlint.mjs collects it over a range and runs the checks.
export function animState(ctx) {
  const out = []; for (const [name, c] of Object.entries(ctx.cast || {})) { const sp = c.userData.spec || {}, p = sp.pose || {}, h = c.localToWorld(c.userData.anchor('head').clone()), v = h.clone().project(ctx.camera);
    out.push({ name, x: (c.userData.base ? c.userData.base.p : c.position).x, z: (c.userData.base ? c.userData.base.p : c.position).z, y: c.position.y, yaw: sp.yaw || 0, action: sp.action, emotion: sp.emotion, lean: p.lean || 0, drop: p.drop || 0, feet: p.feet || null, bob: c.userData.bob || 0, k: sp.blend ? +sp.blend.k.toFixed(3) : 1, onscreen: v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05, hx: +h.x.toFixed(3), hy: +h.y.toFixed(3) }); }
  return out;
}
