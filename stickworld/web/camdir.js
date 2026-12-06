// CAMDIR: turns a beat list into cinema.js shots using the measured grammar (skill references/CAMERA_DIRECTOR.md).
// beat = { t0, t1, subjects:[[x,y,z]...] (head points), kind:'hook'|'reveal'|'react'|'talk'|'travel'|'payoff', side?, newPlace? }
// Output shot list for makeRig(): { id,t0,t1,rig,from,to,look,fov,... , dissolve } plus framing numbers for QC.
const MOVE_BY_KIND = { hook: 'push', talk: 'push', react: 'push', reveal: 'pull', payoff: 'pull', travel: 'track' };
const rad = (d) => d * Math.PI / 180;

// distance a camera must stand from a group so it fits in a 9:16 (or any) frame. Horizontal fov = 0.5625 x vertical for 9:16.
export function fitDistance(points, fovV, aspect = 9 / 16, margin = 1.6) {
  const c = [0, 1, 2].map(k => points.reduce((s, p) => s + p[k], 0) / points.length);
  const w = Math.max(0.6, ...points.map(p => Math.hypot(p[0] - c[0], p[2] - c[2]))) * 2, h = Math.max(...points.map(p => p[1])) - Math.min(...points.map(p => p[1])) + 0.5;
  const dV = (h * margin / 2) / Math.tan(rad(fovV) / 2), dH = (w * margin / 2) / (Math.tan(rad(fovV) / 2) * aspect);
  return { c, d: Math.max(dV, dH, 1.5) };   // never closer than 1.5 m: thin foreground gets sliced
}

export function plan(beats, { fov = 55, aspect = 9 / 16, minTake = 3.4, maxTake = 5, az0 = 0, box = null } = {}) {
  const shots = []; let prevMove = null, prevAz = az0;
  for (const b of beats) {
    // split long beats into takes of 3.4-5 s; alternate azimuth so no two takes repeat the same setup (cut-ability)
    const n = Math.max(1, Math.round((b.t1 - b.t0) / ((minTake + maxTake) / 2))), len = (b.t1 - b.t0) / n;
    for (let i = 0; i < n; i++) {
      const t0 = b.t0 + i * len, t1 = t0 + len, { c, d } = fitDistance(b.subjects, fov, aspect);
      let move = i === 0 ? MOVE_BY_KIND[b.kind] || 'push' : (prevMove === 'push' ? 'arc' : 'push');
      if (b.subjects.length === 1 && move === 'arc' && len < 3.4) move = 'push';
      const az = prevAz + (b.side ?? (i % 2 ? 0.5 : -0.35)) + 0.2 * (i + 1) * (shots.length % 2 ? 1 : -1); prevAz = az;
      const h = b.kind === 'hook' || b.kind === 'payoff' ? 1.2 : 1.55;          // low = power, eye = talk
      const cl = (v, lo, hi) => Math.max(lo, Math.min(hi, v));   // interiors: keep the lens inside the room
      const at = (r) => { const q = [c[0] + Math.sin(az) * d * r, h, c[2] + Math.cos(az) * d * r]; if (box) { q[0] = cl(q[0], box[0], box[1]); q[2] = cl(q[2], box[2], box[3]); } return q; };
      const look = [c[0], c[1] - 0.05, c[2]], id = `s${shots.length + 1}`;
      const s = { id, t0, t1, fov, look, kind: b.kind, move, framing: { dist: d, centre: c } };
      if (move === 'push') Object.assign(s, { rig: 'dolly', from: at(1.28), to: at(1), move: { at: 0.2, dur: Math.min(1.3, len - 0.4) } });
      else if (move === 'pull') Object.assign(s, { rig: 'dolly', from: at(1), to: at(1.3), move: { at: 0.2, dur: Math.min(1.3, len - 0.4) } });
      else if (move === 'arc') Object.assign(s, { rig: 'orbit', center: c, a0: az * 180 / Math.PI, a1: az * 180 / Math.PI + 22, radius: d * 1.05, height: h, lookOffset: [0, -0.05, 0], move: { at: 0.2, dur: Math.min(1.3, len - 0.4) } });
      else Object.assign(s, { rig: 'track', subject: b.follow, offset: [d * 0.6, h, 0.5], lookDy: -0.1 });
      s.dissolve = i === 0 && (b.newPlace || shots.length === 0 ? false : !!b.newPlace);   // 3-6 frame dissolve only on place/time change
      if (i === 0 && b.newPlace && shots.length) s.dissolve = true;
      shots.push(s); prevMove = move;
    }
  }
  // exactly ~1 hard cut/video: everything else is move continuity -> mark all non-dissolve boundaries as 'cut' only if the beat kind changes
  return shots;
}

// framing QC (pure math, no GL): every subject head inside the central 90 % of the frame, in front of the camera, >= 1.5 m away.
export function qcShot(shot, camAtT, tSamples = [0.1, 0.5, 0.9], subjectsAt, aspect = 9 / 16) {
  const bad = [];
  for (const q of tSamples) {
    const t = shot.t0 + (shot.t1 - shot.t0) * q, c = camAtT(t), f = Math.tan(rad(c.fov) / 2);
    const fw = new Float64Array(c.look.map((v, k) => v - c.pos[k])), L = Math.hypot(...fw); fw.forEach((_, k) => fw[k] /= L);
    const rt = [fw[2], 0, -fw[0]], rl = Math.hypot(rt[0], rt[2]) || 1; rt[0] /= rl; rt[2] /= rl;
    const up = [rt[1] * fw[2] - rt[2] * fw[1], rt[2] * fw[0] - rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0]];
    for (const p of subjectsAt(t)) {
      const d = p.map((v, k) => v - c.pos[k]), z = d[0] * fw[0] + d[1] * fw[1] + d[2] * fw[2], x = d[0] * rt[0] + d[2] * rt[2], y = d[0] * up[0] + d[1] * up[1] + d[2] * up[2];
      if (z < 1.5) bad.push(`${shot.id}@${q}: subject ${z.toFixed(2)} m from lens (<1.5)`);
      else if (Math.abs(x / z) > f * aspect * 0.9 || Math.abs(y / z) > f * 0.9) bad.push(`${shot.id}@${q}: subject outside safe frame`);
    }
  }
  return bad;
}
