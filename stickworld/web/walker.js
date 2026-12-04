// WALKER: a character follows a path with planted feet, turns toward a target when it stops, and blends back to idle.
// walker(ctx, card, { path: [[x,z],...], speed: m/s, t0, faceTo: [x,z] | name, turn: 0.4 s, cheat: yaw offset toward camera }) -> update(t)
// Walk phase = distance / (0.588 m x card scale): the stance foot's sweep equals the body's ground speed (see ACTIONS.walk), so feet do not slide.
const STRIDE = 0.588;
export function walker(ctx, card, o) {
  const pts = o.path.map(p => ({ x: p[0], z: p[1] })), seg = []; let L = 0;
  for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z); seg.push([L, L + d, i]); L += d; }
  const sp = card.userData.spec, scale = card.userData.scale || 1, speed = o.speed ?? 1.2, t0 = o.t0 ?? 0, turn = o.turn ?? 0.4, tEnd = t0 + L / speed + 0.0;
  const at = (d) => { for (const [a, b, i] of seg) if (d <= b + 1e-9) { const u = (d - a) / Math.max(1e-6, b - a), p = pts[i - 1], q = pts[i]; return { x: p.x + (q.x - p.x) * u, z: p.z + (q.z - p.z) * u, yaw: Math.atan2(q.x - p.x, q.z - p.z) }; }
    const p = pts[pts.length - 1], q = pts[pts.length - 2] || p; return { x: p.x, z: p.z, yaw: Math.atan2(p.x - q.x, p.z - q.z) }; };
  const face = o.faceTo ? (() => { const f = o.faceTo; return Array.isArray(f) ? { x: f[0], z: f[1] } : null; })() : null;
  return function update(t) {
    const d = Math.min(L, Math.max(0, (t - t0) * speed)), p = at(d), walking = t >= t0 && t < tEnd;
    card.position.x = p.x; card.position.z = p.z;
    let yaw = p.yaw;
    if (!walking && t >= tEnd) { const tgt = o.faceTo && (face || (ctx.cast[o.faceTo] && ctx.cast[o.faceTo].position)); if (tgt) { const want = Math.atan2(tgt.x - p.x, tgt.z - p.z), k = Math.min(1, (t - tEnd) / turn), dy = Math.atan2(Math.sin(want - yaw), Math.cos(want - yaw)); yaw = yaw + dy * (0.5 - 0.5 * Math.cos(Math.PI * k)); } }
    sp.yaw = yaw + (o.cheat || 0); sp.action = walking ? 'walk' : (o.idle || 'stand'); sp.t = walking ? d / (STRIDE * scale) : 0; sp.fast = false;
    return { walking, x: p.x, z: p.z, dist: d };
  };
}
