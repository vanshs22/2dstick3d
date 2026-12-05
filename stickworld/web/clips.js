// BODY CLIPS: time-based performances with real mechanics, registered as ACTIONS so drawStick, perform() blending and the director all use them unchanged.
// A clip is (f, t, s) -> pose patch. t = LOCAL seconds since the clip started (drive it with driveCast). s.profile (PROFILES) scales amplitude, speed, tension, posture, glance rate, so the same clip reads differently for a nervous clerk and a confident captain.
// Units are the card's: lean in radians (+ = forward for f = +1), drop = hip sink in px (standing hip height 275, a deep crouch ~250), hands = [dx, dy] px from the feet (authored facing right), feet = [dx, dx].
import { ACTIONS } from './char.js';
import { perform, E, clamp } from './motion.js';
export const PROFILES = {
  neutral: { amp: 1, speed: 1, tension: 0.2, glance: 0.4, posture: 0 },
  confident: { amp: 0.8, speed: 0.9, tension: 0.1, glance: 0.15, posture: -0.04 },
  nervous: { amp: 0.9, speed: 1.15, tension: 0.9, glance: 1, posture: 0.06 },
  funny: { amp: 1.4, speed: 1.1, tension: 0.3, glance: 0.4, posture: 0 },
  serious: { amp: 0.6, speed: 0.85, tension: 0.4, glance: 0.1, posture: -0.02 },
  angry: { amp: 1.2, speed: 1.25, tension: 1, glance: 0.2, posture: 0.08 },
};
const P = (s) => Object.assign({}, PROFILES.neutral, PROFILES[(s && s.profile) || 'neutral'] || s?.profile);
const ss = (t, a, b) => E.smooth((t - a) / (b - a)), lerp = (a, b, k) => a + (b - a) * k, TAU = Math.PI * 2;
const tremble = (t, pr, amp = 2) => pr.tension * amp * (Math.sin(t * 31) * 0.6 + Math.sin(t * 47 + 1) * 0.4);
const liftHeavyRef = (f, t, s) => CLIPS.liftHeavy(f, t, s);
export const CLIPS = {
  // LIFT: squat (hips down, back hinged forward, hands to the load), brace, drive up with knees and a growing lean back; the load is heavy so the first half of the rise is slow and trembles.
  liftHeavy: (f, t, s) => { const pr = P(s); t *= pr.speed; const dn = ss(t, 0, 0.45), brace = ss(t, 0.45, 0.8), up = E.ref(clamp((t - 0.8) / 1.3)), eff = Math.sin(clamp((t - 0.7) / 1.4) * Math.PI);
    const drop = lerp(0, 205, dn) - 175 * up + (s.hideDrop ? 0 : 0), lean = lerp(0, 0.38, dn) * (1 - up) + -0.14 * up + (brace > 0 ? 0.03 * Math.sin(t * 9) * (1 - up) : 0);
    const hy = lerp(330, 62, dn) * (1 - up) + 410 * up + (up === 0 ? 0 : 0);
    return { drop: drop * pr.amp + tremble(t, pr, 3) * eff, lean: lean * f * pr.amp, feet: [-70 * (0.4 + dn * 0.6), 70], hands: [[110 + 20 * up, hy], [165 + 20 * up, hy + 4]], shapes: ['fist', 'fist'], emotion: eff > 0.15 ? 'strain' : 'focused', bob: -2 * eff, headDown: 0.25 * (1 - up) }; },
  // CARRY while walking: back leans away from the load, steps shorter and heavier
  carryWalk: (f, t, s) => { const w = ACTIONS.walk(f, t * 0.8), pr = P(s), back = s.carryRole === 'back'; return Object.assign(w, { hands: back ? [[135, 400], [165, 404]] : [[-95, 395], [-125, 399]], lean: (back ? -0.1 : 0.06) * f * pr.amp, bob: w.bob * 1.4 + 14, emotion: 'strain', feet: w.feet.map(x => x * 0.75), footLift: w.footLift.map(x => x * 0.7), shapes: ['fist', 'fist'] }); },
  // PUT DOWN: the lift played backwards (hands lead the load down, knees bend, back leans, release at the ground) over s.putDur (2.1 s by default)
  putDown: (f, t, s) => liftHeavyRef(f, Math.max(0, (s.putDur ?? 2.1) - t), s),
  // SIGNAL: one arm up and a beckoning wave (all clear / follow me), the other at the side
  signal: (f, t, s) => { const w = Math.sin(t * TAU * 1.6); return { lean: 0.04 * f, hands: [[170 + 30 * w, 520 + 40 * Math.abs(w)], 'side'], shapes: ['open', 'fist'], feet: [-30, 56], emotion: 'happy', headTilt: 0.06 * f, gaze: [f * 0.6, 0.1] }; },
  // LISTEN: attentive, small nods, weight settling; hands per personality (crossed when tense, at the side when relaxed)
  listen: (f, t, s) => { const pr = P(s), nod = Math.max(0, Math.sin(t * 2.1 * pr.speed)) * 0.5; return { lean: 0.03 * f, headTilt: 0.07 * f, headDown: 0.05 * nod, hands: [pr.tension > 0.5 ? 'cross' : 'side', 'side'], feet: [-26, 48], hipX: 6 * Math.sin(t * 0.7) * f, emotion: 'focused', gaze: [f * 0.8, 0.1] }; },
  // DRAG on a rope behind: leaning away from the load, short hauling steps (hands behind the hips); PUSH WALK: leaning into the load, arms out in front
  dragWalk: (f, t, s) => { const w = ACTIONS.walk(f, t * 0.7), pr = P(s); return Object.assign(w, { hands: [[-95, 360], [-125, 364]], lean: -0.2 * f * pr.amp, drop: 22, bob: w.bob * 1.3 + 10, emotion: 'strain', feet: w.feet.map(x => x * 0.7), footLift: w.footLift.map(x => x * 0.7), shapes: ['fist', 'fist'] }); },
  pushWalk: (f, t, s) => { const w = ACTIONS.walk(f, t * 0.7), pr = P(s); return Object.assign(w, { hands: [[175, 330], [200, 326]], lean: 0.3 * f * pr.amp, drop: 18, emotion: 'strain', feet: w.feet.map(x => x * 0.7), footLift: w.footLift.map(x => x * 0.7), shapes: ['open', 'open'] }); },
  pushHeavy: (f, t, s) => CLIPS.pushWalk(f, 0, s),
  // HIDE: look at the cover, then fold down behind it: knees, back round, hands to the knees, head tucked; hold with breathing. s.hideDrop = how deep the cover needs (default full crouch).
  hide: (f, t, s) => { const pr = P(s), dn = E.ref(clamp((t - 0.18) / 0.55)), D = s.hideDrop ?? 268, anticip = Math.sin(clamp(t / 0.18) * Math.PI) * -14;
    return { drop: D * dn * (0.96 + 0.04 * pr.amp) + anticip + 2.5 * Math.sin(t * 5) * dn, lean: (0.78 * dn) * f, feet: [-62, 62 + 18 * dn], hands: [[105, 150 * (1 - dn) + 130], [160, 150 * (1 - dn) + 135]], headDown: 0.3 * dn, emotion: dn > 0.4 ? 'scared' : 'worried', headTilt: 0.05 * f }; },
  // PEEK: from the crouch, rise only as far as the eyes clear the cover (s.peekDrop), look, and duck back; period 2.2 s.
  peek: (f, t, s) => { const pr = P(s), c = (t * pr.speed) % 2.2, D = s.hideDrop ?? 268, Pk = s.peekDrop ?? D - 118, up = ss(c, 0.1, 0.5) * (1 - ss(c, 1.4, 1.7));
    return { drop: lerp(D, Pk, up), lean: lerp(0.78, 0.3, up) * f, feet: [-62, 80], hands: [[105, 175], [165, 180 + 40 * up]], headDown: lerp(0.3, 0, up), headTilt: 0.18 * up * f, gaze: [f * 0.9, 0.1], emotion: up > 0.5 ? 'worried' : 'scared' }; },
  // PULL a heavy line: braced wide stance, lean back through the pull, weight shifts onto the rear foot, recover with a small step. s.phase offsets the cycle per worker.
  pullHeavy: (f, t, s) => { const pr = P(s), c = ((t * pr.speed) / 1.3 + (s.phase || 0)) % 1, u = ss(c, 0.0, 0.5) * (1 - ss(c, 0.62, 0.95)), step = ss(c, 0.7, 0.9) * (1 - ss(c, 0.9, 1));
    return { lean: (-0.1 - 0.26 * u * pr.amp) * f, drop: 8 + 24 * u * pr.amp, hipX: -34 * u * f, feet: [-14 - 18 * u, 118 - 22 * u + 14 * step], footLift: [0, 18 * step], hands: ['front', 'reach'], bendArms: 1, emotion: u > 0.3 ? 'strain' : 'focused', bob: -3 * u }; },
  // LAUGH with the whole body: onset anticipation (quick inhale lean back), then bounce at ~5 Hz with a slow fold forward/back; shoulders, head and belly hands all take part. Decays into a tear wipe after 2 s.
  laughBody: (f, t, s) => { const pr = P(s), env = ss(t, 0, 0.35) * (1 - 0.55 * ss(t, 2.0, 3.0)), br = Math.sin(t * 5.2 * TAU * 0.5 * pr.speed), fold = Math.sin(t * 1.3 * pr.speed) * 0.5 + 0.5, wipe = ss(t, 2.0, 2.4);
    const inh = Math.sin(clamp(t / 0.3) * Math.PI) * -0.12;
    return { lean: (inh + env * (0.1 + 0.28 * fold) * pr.amp + 0.035 * br * env) * f, drop: 36 * env * fold * pr.amp + 9 * Math.abs(br) * env * pr.amp, headTilt: -0.16 * env * f, hands: wipe > 0.5 ? ['side', 'cheek'] : ['belly', 'belly'], shapes: ['open', 'open'], feet: [-34, 52], emotion: 'laugh', bob: -6 * Math.abs(br) * env }; },
  cry: (f, t, s) => { const pr = P(s), env = ss(t, 0, 0.6), sob = Math.sin(t * 2.4 * TAU * 0.5 * pr.speed);
    return { headDown: 0.3 * env, lean: 0.12 * env * f, drop: 18 * env + 7 * Math.max(0, sob) * env, hands: ['cheek', 'cheek'], shapes: ['fist', 'fist'], feet: [-26, 40], emotion: 'sad', bob: -3 * Math.max(0, sob) * env }; },
  // NERVOUS idle: weight shifting from foot to foot, rubbing the hands, darting glances (more with profile.glance)
  nervous: (f, t, s) => { const pr = P(s), sh = Math.sin(t * 0.8 * TAU * 0.4), gl = Math.floor(t * (0.6 + pr.glance * 0.8)), dir = [-0.9, 0.7, 0.2, -0.5, 0.95][gl % 5], snap = E.out(clamp(((t * (0.6 + pr.glance * 0.8)) % 1) / 0.12));
    return { hipX: 14 * sh * f, lean: 0.03 + 0.02 * sh, feet: [-28 + 6 * sh, 66 - 6 * sh], hands: [t % 2 < 1 ? 'cross' : 'chin', 'cross'], gaze: [dir * snap + (1 - snap) * 0, 0.1], emotion: 'nervous', drop: 3 + 2 * Math.abs(sh) }; },
  // STARTLE: pre-flinch, fast recoil (small hop, lean back, hands up), damped overshoot settle
  startle: (f, t, s) => { const pr = P(s), k = ss(t, 0.05, 0.16), damp = Math.exp(-5 * Math.max(0, t - 0.16)) * Math.cos(14 * Math.max(0, t - 0.16));
    return { lean: (0.05 * (1 - k) - 0.34 * pr.amp * (t < 0.16 ? k : damp)) * f, air: 26 * pr.amp * Math.max(0, Math.sin(clamp((t - 0.1) / 0.3) * Math.PI)), hands: ['shoulderUp', 'shoulderUp'], shapes: ['open', 'open'], drop: -8 * k + 22 * Math.max(0, 1 - ss(t, 0.3, 0.7)) * 0, emotion: 'shocked', feet: [-34, 58 + 20 * k] }; },
  // ANGRY: forward-set chest, fists, a jab every ~0.9 s, high-frequency tension
  angry: (f, t, s) => { const pr = P(s), c = (t * pr.speed) % 0.9, jab = ss(c, 0.2, 0.32) * (1 - ss(c, 0.4, 0.6));
    return { lean: (0.12 + 0.1 * jab) * f * pr.amp, drop: 16 + tremble(t, pr, 2.5), hands: [jab > 0.3 ? 'reach' : 'hip', 'hip'], shapes: ['fist', 'fist'], feet: [-34, 74], emotion: 'angry', headTilt: -0.04 * f }; },
  // STUMBLE and recover: a trip forward with a catch step, arms out, then straighten
  stumble: (f, t, s) => { const pr = P(s), fall = ss(t, 0.05, 0.4) * (1 - ss(t, 0.7, 1.4)), step = ss(t, 0.3, 0.6) * (1 - ss(t, 0.9, 1.4));
    return { lean: 0.62 * fall * f * pr.amp, drop: 60 * fall, hands: [[-130, 520 - 260 * fall], [200, 480 - 230 * fall]], feet: [-30 - 30 * step, 66 + 110 * step], footLift: [0, 40 * step * (1 - step) * 4], emotion: fall > 0.3 ? 'shocked' : 'worried' }; },
  // LOOK AROUND: head sweeps left-right-left with pauses, body still; a scout checking that nobody is watching
  lookAround: (f, t, s) => { const pr = P(s), c = (t * pr.speed) % 3.2, g = c < 0.6 ? -0.9 * ss(c, 0, 0.25) : c < 1.4 ? -0.9 + 1.8 * ss(c, 0.6, 0.9) : c < 2.2 ? 0.9 : 0.9 - 0.9 * ss(c, 2.2, 2.6);
    return { gaze: [g, 0.05], headTilt: 0.05 * g * f, hands: ['side', 'side'], lean: 0.04, emotion: 'worried' }; },
};
Object.assign(ACTIONS, CLIPS);
// drive a cast from perform() tracks: sets action, local clip time (spec.t), previous-clip time for blends, profile. tracks: { name: [{ t, action, emotion, dur, pose, gaze, profile?, phase? }] }
export function driveCast(cast, tracks, t, profiles = {}) {
  for (const [k, c] of Object.entries(cast)) { const tr = tracks[k]; if (!tr) continue; const st = perform(tr, t), sp = c.userData.spec; let i = 0; while (i + 1 < tr.length && tr[i + 1].t <= t) i++;
    const cur = tr[i], prev = tr[i - 1];
    Object.assign(sp, { action: st.action, emotion: st.emotion, blend: st.blend ? Object.assign({}, st.blend, { t: prev ? Math.max(0, t - prev.t) : 0 }) : undefined, emoMix: st.emoMix, pose: Object.assign({}, st.pose), t: Math.max(0, t - cur.t), profile: cur.profile || profiles[k] || 'neutral', phase: cur.phase || 0, hideDrop: cur.hideDrop, peekDrop: cur.peekDrop }); }
}
