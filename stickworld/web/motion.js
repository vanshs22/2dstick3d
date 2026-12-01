// Motion for films: camera takes, character life, word-timed beats. Everything is a pure function of time (seconds),
// so any frame renders the same on its own. Numbers come from the reference measurements (refs/RICK_MEASURED.md and
// skill references/MOTION.md): one take per location ~3.4-5 s, camera moving 77 % of the time, push-in 53 %,
// pull-back 22 %, crane 13 %, arc/track 12 %; each move ~0.6-1.3 s with its velocity PEAK at ~40 % (soft start,
// longer settle); holds ~0.4 s but always creeping; drama roll 3-5 deg; edits = 3-6 frame dissolves at place/time changes.
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const smoother = (t) => t * t * t * (t * (t * 6 - 15) + 10);
// reference ease: smootherstep on a warped clock so the speed peaks at 40 % of the move, not 50 % (0.5^(1/0.756) = 0.40)
export const E = {
  ref: (t) => smoother(Math.pow(clamp(t), 0.756)),
  out: (t) => 1 - Math.pow(1 - clamp(t), 3),            // whip / reveal: fast start, soft land
  smooth: (t) => smoother(clamp(t)),
  back: (t, s = 1.4) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; },   // pop with overshoot (arrivals, reactions)
};
const catmull = (p0, p1, p2, p3, t) => p1.map((_, k) => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t * t * t));

// A TAKE = camera keys in ONE location: [{ t, pos:[x,y,z], look:[x,y,z], fov, roll, ease, via:[[x,y,z]...] }].
// Put each key's t ON the narration word that names its subject (beat()). Between keys the camera eases (E.ref by
// default) and may curve through `via` points (arcs around a character). After the last key it keeps creeping in.
export function camAt(keys, t, { creep = 0.012, shake = [] } = {}) {
  let c; const K = keys;
  if (t <= K[0].t) c = { pos: K[0].pos, look: K[0].look, fov: K[0].fov, roll: K[0].roll || 0, hold: t - K[0].t };
  else if (t >= K[K.length - 1].t) { const k = K[K.length - 1]; c = { pos: k.pos, look: k.look, fov: k.fov, roll: k.roll || 0, hold: t - k.t }; }
  else { const i = K.findIndex((k, j) => t >= k.t && t <= K[j + 1].t), a = K[i], b = K[i + 1], u = (E[b.ease || 'ref'])((t - a.t) / (b.t - a.t));
    const pts = [a.pos, ...(b.via || []), b.pos], n = pts.length - 1, x = u * n, s = Math.min(n - 1, Math.floor(x));
    c = { pos: catmull(pts[Math.max(0, s - 1)], pts[s], pts[s + 1], pts[Math.min(n, s + 2)], x - s), look: lerp3(a.look, b.look, u), fov: lerp(a.fov, b.fov, u), roll: lerp(a.roll || 0, b.roll || 0, u), hold: 0 }; }
  // never still: during holds the lens creeps in (~1.2 %/s of fov) and the camera breathes a few mm
  if (c.hold > 0) c.fov *= 1 - creep * Math.min(c.hold, 6);
  c.pos = c.pos.map((v, k) => v + 0.004 * Math.sin(t * (0.7 + k * 0.23) + k));
  for (const s of shake) { const d = t - s.t; if (d >= 0 && d < 0.25) { const a = s.a * (1 - d / 0.25) * (Math.floor(d * 30) % 2 ? -1 : 1); c.roll += a * 3; c.look = [c.look[0] + a * 0.03, c.look[1] + a * 0.04, c.look[2]]; } }   // impact kick, 7 frames
  return c;
}
export function applyCam(camera, c) { camera.position.set(...c.pos); camera.fov = c.fov; camera.up.set(0, 1, 0); camera.lookAt(...c.look);
  camera.rotateZ(c.roll * Math.PI / 180); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); }

// Word timing. words = [{ w, s, e }] from timing (voice transcription) or estimate(); beat(words, 'soup') -> start time of that word.
export const estimate = (text, wps = 3.4, t0 = 0.15) => { let t = t0; return text.split(/\s+/).filter(Boolean).map(w => { const d = (w.replace(/[^a-z0-9]/gi, '').length * 0.06 + 0.12) / (wps / 3.4), o = { w, s: t, e: t + d }; t += d + (/[.,!?;:]$/.test(w) ? 0.22 : 0.02); return o; }); };
export const beat = (words, word, nth = 1) => { const k = word.toLowerCase(); let n = 0; const o = words.find(x => x.w.toLowerCase().replace(/[^a-z0-9']/g, '') === k && ++n === nth); if (!o) throw new Error(`beat: word '${word}' (#${nth}) is not in the narration`); return o.s; };

// Character life (use on EVERY visible character, every frame): breathing bob, sway, blinks every 1.3-3.3 s.
export const life = (t, seed = 1) => ({ bob: 0.008 * Math.sin(t * 2.6 + seed * 1.7), sway: 0.012 * Math.sin(t * 1.1 + seed), blink: ((t + seed * 0.37) % (1.3 + (seed * 0.61) % 2)) < 0.12 });
// Pop an action in with anticipation -> overshoot -> settle: returns 0..~1.1..1 over `dur` seconds after t0.
export const act = (t, t0, dur = 0.35) => t < t0 ? 0 : E.back((t - t0) / dur);
