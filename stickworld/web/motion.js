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

// PERFORMANCE: a character's key poses on the timeline -> the spec patch for time t. How a human moves between poses:
//  - anticipation: a small counter-move first (k dips below 0), then the move, an overshoot (k > 1) and a settle;
//  - timing from the size of the change: small changes 0.25 s, big body changes (sit<->stand, reach) 0.5-0.7 s;
//  - the eyes/head lead: the new gaze arrives ~0.1 s BEFORE the body starts;
//  - an emotion change happens behind a blink (eyes shut across the middle of the change), never a pop;
//  - between keys the pose is held but alive (life(): breathing, blinks).
// track: [{ t, action, emotion, pose, gaze, dur, ease: 'pop'|'smooth' }] (t in s, sorted). Returns { action, blend, emotion, pose, blink }.
export function perform(track, t) {
  let i = 0; while (i + 1 < track.length && track[i + 1].t <= t) i++;
  const cur = track[i], prev = track[i - 1], next = track[i + 1], out = { action: cur.action, emotion: cur.emotion, pose: Object.assign({}, cur.pose) };
  const dur = cur.dur ?? 0.6;   // a human arm/torso change takes 0.5-0.7 s; faster only for a deliberate snap (mark spec.fast)
  // OVERLAPPING ACTION / FOLLOW-THROUGH (12 principles): parts never start and stop together. The head leads by 2 frames,
  // the body follows, the leading hand arrives with the body and the other hand trails 3 frames behind and settles last.
  const lag = 0.1 / dur;   // ~3 frames
  const curve = (u) => { const v = clamp((u - 0.12) / 0.88); return u < 0.12 ? -0.04 * Math.sin(clamp(u) / 0.12 * Math.PI)   // anticipation: a small dip the other way
      : E.ref(v) + (cur.ease === 'smooth' ? 0 : 0.05 * Math.sin(Math.PI * clamp((v - 0.55) / 0.45))); };                   // move (speed peak at 40 %), 5 % overshoot, settle
  if (prev && t < cur.t + dur * (1 + lag)) {
    const u = (t - cur.t) / dur, k = curve(clamp(u));
    out.blend = { action: prev.action, pose: prev.pose, k, kHead: curve(clamp(u + lag * 0.7)), kHand: [k, curve(clamp(u - lag))] };
    if ((prev.emotion || '') !== (cur.emotion || '')) { out.emoMix = { from: prev.emotion || 'neutral', to: cur.emotion || 'neutral', k: clamp((u - 0.1) / 0.6) }; if (u < 0.5) out.emotion = prev.emotion; if (u > 0.35 && u < 0.6) out.blink = true; } }
  out.quiet = !!out.blend || (next && next.t - t < 0.35);   // no idle blink right before / during a change: two blinks in a row read as a twitch
  const g = next && next.gaze && t >= next.t - 0.1 ? next.gaze : cur.gaze;   // head leads
  if (g) out.pose.gaze = g;
  return out;
}

// CAMERA MOVES (decoded from the reference, refs/GRAMMAR_DECODED.md): the camera HOLDS with a slow creep, then makes a
// short move that ENDS at `at`. Two kinds only:
//   drift: 1.0-1.6 s (pan up to 2.2 s), push to x1.2-1.45 or pull to x0.7-0.85, E.ref (speed peak at 40 %)
//   burst: 0.3-0.5 s, push to x2-3 or pull to x0.4-0.6, E.out, with motion blur; ~1 per 11 s, mostly in the first 16 % (the hook)
// start = { pos, look, fov }; moves = [{ at, dur, to: { pos, look, fov }, burst, why }] sorted by `at`. Moves never overlap and
// never run for the whole gap between two landings (that is the drifting that made zooms feel random).
const sizeOf = (c) => Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]) * Math.tan(c.fov * Math.PI / 360);   // apparent size of the subject is 1 / this
export function camMoves(start, moves, t, { creep = 0.012 } = {}) {
  let from = start, t0 = -1e9, cur = start;
  for (const m of moves) { const s0 = m.at - m.dur; if (t >= m.at) { from = m.to; t0 = m.at; cur = m.to; continue; }
    if (t >= s0) { const u = (t - s0) / m.dur, e = (m.burst ? E.out : E.ref)(u);
      const pts = [from.pos, ...(m.via || []), m.to.pos], n = pts.length - 1, x = e * n, k = Math.min(n - 1, Math.floor(x));
      return { pos: catmull(pts[Math.max(0, k - 1)], pts[k], pts[k + 1], pts[Math.min(n, k + 2)], x - k), look: lerp3(from.look, m.to.look, e), fov: lerp(from.fov, m.to.fov, e), roll: lerp(from.roll || 0, m.to.roll || 0, e), moving: true }; }
    break; }
  const hold = Math.max(0, t - Math.max(t0, 0));   // creep: ~1.2 %/s of fov and a 4 mm/s drift, never perfectly still
  return { pos: cur.pos.map((v, k) => v + 0.004 * Math.sin(t * (0.7 + k * 0.23) + k)), look: cur.look, fov: cur.fov * (1 - creep * Math.min(hold, 4)), roll: cur.roll || 0, moving: false };
}
// Lint a move list. Returns issue strings (empty = fine). Limits are the reference's measured sizes.
export function lintMoves(start, moves, total, t0 = 0) {
  const bad = []; let prev = start, prevAt = t0, bursts = 0;
  moves.forEach((m, i) => { const sc = sizeOf(prev) / sizeOf(m.to), s0 = m.at - m.dur;
    if (s0 < prevAt - 1e-6) bad.push(`move ${i} (lands ${m.at.toFixed(2)} s) overlaps the previous move: moves need their own time, with a hold between`);
    if (m.burst) { bursts++; if (m.dur > 0.55) bad.push(`move ${i}: a burst lasts 0.3-0.5 s, not ${m.dur}`); if (sc > 3.8 || sc < 0.2) bad.push(`move ${i}: burst scale x${sc.toFixed(2)} is outside the reference's x0.25-3.7`); }
    else { if (m.dur < 0.6 || m.dur > 2.4) bad.push(`move ${i}: a drift lasts 0.6-2.4 s, not ${m.dur}`); if (sc > 2.0 || sc < 0.3) bad.push(`move ${i} (${m.why || ''}): drift scale x${sc.toFixed(2)} is outside the reference's drift range x0.30-2.0 (push p10-p75 x1.07-1.99, pull p10-p90 x0.30-0.88): make it a burst on purpose or shrink it`); }
    if (Math.abs((m.to.roll || 0) - (prev.roll || 0)) > 5 && !m.drama) bad.push(`move ${i}: roll ${(m.to.roll || 0)} deg without drama:true (reference median 1.9 deg)`);
    prev = m.to; prevAt = m.at; });
  if (total && bursts > Math.ceil(total / 8)) bad.push(`${bursts} bursts in ${total} s: the reference uses about one per 11 s`);
  const gaps = moves.map((m, i) => (m.at - m.dur) - (i ? moves[i - 1].at : t0)); if (gaps.some(g => g > 4.5)) bad.push('a hold longer than 4.5 s with no move: the reference moves every ~2.5 s');
  return bad;
}
