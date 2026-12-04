// WORLD ACTIVITY: things in a set that move by themselves (the references keep water, boats, smoke, flags, birds and crowds moving in every shot).
// Everything is a pure function of film time t (s), so any frame renders alone. ctx.activity.add* in build(); the engine calls run(t) each frame.
export function makeActivity(ctx) {
  const { THREE } = ctx, list = []; let N = 0;
  const A = {
    count: () => list.length, run(t) { for (const f of list) f(t); },
    // a ship / boat / barge rocking on water: heave, pitch and roll with slightly different periods so it never looks mechanical
    rock(obj, { amp = 0.06, pitch = 0.025, roll = 0.03, period = 5.5, phase = 0 } = {}) { const y0 = obj.position.y, rx0 = obj.rotation.x, rz0 = obj.rotation.z;
      list.push((t) => { const w = t * 2 * Math.PI / period + phase; obj.position.y = y0 + Math.sin(w) * amp; obj.rotation.x = rx0 + Math.sin(w * 0.83 + 1) * pitch; obj.rotation.z = rz0 + Math.sin(w * 1.07) * roll; }); N++; },
    // water: scroll the normal map in two directions so the ripples travel, and breathe the roughness
    water(mesh, { vx = 0.012, vy = 0.007 } = {}) { const nm = mesh.material.normalMap; if (!nm) return; list.push((t) => { nm.offset.set(t * vx, t * vy); }); N++; },
    // smoke / steam / breath: sprites rise, grow and fade in a loop, staggered; wind drifts them
    smoke(pos, { n = 14, h = 2.2, rate = 0.35, size = 0.5, grow = 2.2, color = '#e8e8ea', wind = [0.5, 0, 0.1], opacity = 0.6 } = {}) {
      const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, color); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 64, 64);
      const tex = new THREE.CanvasTexture(c), sp = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0 })); s.userData.noInk = true; ctx.scene.add(s); sp.push(s); }
      list.push((t) => sp.forEach((s, i) => { const ph = (t * rate + i / n) % 1; s.position.set(pos[0] + wind[0] * ph * h * 0.6 + Math.sin(i * 2.3 + ph * 3) * 0.08 * (1 + ph * 3), pos[1] + ph * h, pos[2] + wind[2] * ph * h * 0.6);
        s.scale.setScalar(size * (1 + ph * grow)); s.material.opacity = opacity * Math.sin(Math.PI * Math.min(1, ph * 1.15)) * (1 - ph * 0.5); })); N++; },
    // falling snow / rain / ash: Points in a box, looping; sways with a per-flake phase
    fall(box, { n = 700, speed = 0.8, size = 0.06, color = 0xffffff, sway = 0.25, opacity = 0.85 } = {}) { const [x0, x1, y0, y1, z0, z1] = box, p = new Float32Array(n * 3), ph = new Float32Array(n), r = (k) => ((Math.sin(k * 127.1) * 43758.5453) % 1 + 1) % 1;
      for (let i = 0; i < n; i++) { p[i * 3] = x0 + r(i) * (x1 - x0); p[i * 3 + 2] = z0 + r(i + 999) * (z1 - z0); ph[i] = r(i + 5000); }
      const gm = new THREE.BufferGeometry(); gm.setAttribute('position', new THREE.BufferAttribute(p, 3)); const pts = new THREE.Points(gm, new THREE.PointsMaterial({ color, size, transparent: true, opacity, depthWrite: false })); ctx.scene.add(pts);
      list.push((t) => { const a = gm.attributes.position.array; for (let i = 0; i < n; i++) { const u = ((ph[i] + t * speed / (y1 - y0)) % 1 + 1) % 1; a[i * 3 + 1] = y1 - u * (y1 - y0); a[i * 3] = x0 + r(i) * (x1 - x0) + Math.sin(t * 0.9 + ph[i] * 40) * sway; } gm.attributes.position.needsUpdate = true; }); N++; return pts; },
    // a flag / banner / cloth hanging from a pole: sways about its vertical axis with a travelling wave
    flag(obj, { amp = 0.35, period = 2.4, phase = 0 } = {}) { const r0 = obj.rotation.y; list.push((t) => { obj.rotation.y = r0 + Math.sin(t * 2 * Math.PI / period + phase) * amp + Math.sin(t * 5.3 + phase) * amp * 0.25; }); N++; },
    // seabirds: simple V-wings circling a centre, flapping
    gulls(center, { n = 4, radius = 8, height = 7, speed = 0.25, scale = 0.5 } = {}) { const c = document.createElement('canvas'); c.width = 64; c.height = 32; const g = c.getContext('2d'); g.strokeStyle = '#f4f4f4'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(4, 8); g.quadraticCurveTo(20, 22, 32, 14); g.quadraticCurveTo(44, 22, 60, 8); g.stroke();
      const tex = new THREE.CanvasTexture(c), sp = []; for (let i = 0; i < n; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthWrite: false })); s.userData.noInk = true; ctx.scene.add(s); sp.push(s); }
      list.push((t) => sp.forEach((s, i) => { const a = t * speed + i * 6.28 / n, flap = 0.7 + 0.3 * Math.sin(t * 6 + i * 2); s.position.set(center[0] + Math.cos(a) * radius * (1 + i * 0.12), height + Math.sin(t * 0.7 + i) * 0.8, center[2] + Math.sin(a) * radius * (1 + i * 0.12)); s.scale.set(scale * 2, scale * flap, 1); })); N++; },
    // dust motes / pollen / embers drifting through a lit volume
    motes(box, { n = 90, size = 0.03, color = 0xfff0c0, speed = 0.12, opacity = 0.7 } = {}) { const [x0, x1, y0, y1, z0, z1] = box, p = new Float32Array(n * 3), s0 = []; for (let i = 0; i < n; i++) s0.push([Math.random(), Math.random(), Math.random(), Math.random() * 6.28]);
      const gm = new THREE.BufferGeometry(); gm.setAttribute('position', new THREE.BufferAttribute(p, 3)); const pts = new THREE.Points(gm, new THREE.PointsMaterial({ color, size, transparent: true, opacity, depthWrite: false })); ctx.scene.add(pts);
      list.push((t) => { const a = gm.attributes.position.array; s0.forEach((q, i) => { a[i * 3] = x0 + q[0] * (x1 - x0) + Math.sin(t * speed * 3 + q[3]) * 0.3; a[i * 3 + 1] = y0 + (((q[1] + t * speed * 0.1) % 1) * (y1 - y0)); a[i * 3 + 2] = z0 + q[2] * (z1 - z0) + Math.cos(t * speed * 2 + q[3]) * 0.3; }); gm.attributes.position.needsUpdate = true; }); N++; },
    // anything: a custom function of time
    custom(fn) { list.push(fn); N++; },
  };
  return A;
}
