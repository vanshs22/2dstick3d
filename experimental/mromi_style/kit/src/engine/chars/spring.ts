// ENGINE chars/spring: closed-form second-order spring (no integration, no state): every value is a pure function of its inputs.
// Used by rig.tsx entry() (anticipation / overshoot / settle of every pose change) and chars/secondary.ts (hair, tie, coat tails).
// All times are in frames (30 fps).

export type SpringP = {zeta: number; w: number};   // damping ratio, natural frequency (rad / frame)

/** a spring that overshoots its target by `overshoot` (0.12 = 12 %) and is within 2 % of it `settle` frames after the move starts.
 *  Peak overshoot of a step response is exp(-pi z / sqrt(1 - z^2)), so z = -ln(os) / sqrt(pi^2 + ln(os)^2); 2 % settling is about 4 / (z w). */
export function springFor(overshoot: number, settle: number): SpringP {
  const os = Math.min(0.95, Math.max(0, overshoot)), zeta = os <= 1e-6 ? 1 : -Math.log(os) / Math.sqrt(Math.PI * Math.PI + Math.log(os) ** 2);
  return {zeta, w: 4 / (zeta * Math.max(1, settle))};
}
/** a spring from damping and period: `period` frames per oscillation of the free (damped) motion */
export const springHz = (zeta: number, period: number): SpringP => ({zeta, w: (2 * Math.PI) / (period * Math.sqrt(Math.max(1e-6, 1 - Math.min(0.999, zeta) ** 2)))});

/** unit step response at t frames (0 for t <= 0, ->1): under-, critically and over-damped closed forms */
export function springStep(t: number, {zeta, w}: SpringP): number {
  if (t <= 0) return 0;
  if (zeta < 0.9999) { const wd = w * Math.sqrt(1 - zeta * zeta), a = zeta * w; return 1 - Math.exp(-a * t) * (Math.cos(wd * t) + (a / wd) * Math.sin(wd * t)); }
  if (zeta < 1.0001) return 1 - Math.exp(-w * t) * (1 + w * t);
  const r = w * Math.sqrt(zeta * zeta - 1), s1 = -zeta * w + r, s2 = -zeta * w - r;
  return 1 - (s2 * Math.exp(s1 * t) - s1 * Math.exp(s2 * t)) / (s2 - s1);
}
/** derivative of springStep (per frame), for tests */
export function springVel(t: number, {zeta, w}: SpringP): number {
  if (t <= 0) return 0;
  if (zeta < 0.9999) { const wd = w * Math.sqrt(1 - zeta * zeta), a = zeta * w; return Math.exp(-a * t) * ((w * w) / wd) * Math.sin(wd * t); }
  if (zeta < 1.0001) return w * w * t * Math.exp(-w * t);
  const r = w * Math.sqrt(zeta * zeta - 1), s1 = -zeta * w + r, s2 = -zeta * w - r;
  return -(s1 * s2 * (Math.exp(s1 * t) - Math.exp(s2 * t))) / (s2 - s1);
}

/** the house rule for every act: 4 frames of wind-up, 12 % overshoot, settled 6 frames after the move starts */
export const ANTICIP = 4, OVERSHOOT = 0.12, SETTLE = 6;
/** group reactions: the person of rank 0 reacts on the beat, rank 1 two frames later, rank 2 four, rank 3 three, ... (2-4 frames, never random) */
export const staggerFrames = (rank: number) => (rank <= 0 ? 0 : 2 + ((rank * 2 - 2) % 3));
