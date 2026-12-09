// ENGINE camera/handheld: operator shake for shots with `rig:"handheld"`. A PURE function of the frame number and a seed, so a chunked
// render (any frame range, any order) and the gates compute the identical camera. camAt() adds it to position and look target.
// Bounds (guaranteed by construction, checked in tools/lenstest.sh): every axis is a weighted sum of 3 sines with weights summing to 1,
// so |axis| <= its amplitude; rotation <= sqrt(0.8^2 + 0.8^2 + 0.4^2) = 1.2 deg, translation <= sqrt(2^2 + 2^2 + 1^2) = 3 cm.
export const HH_ROT_DEG = [0.8, 0.8, 0.4] as const;   // yaw, pitch, roll amplitude
export const HH_POS_CM = [2, 2, 1] as const;           // right, up, forward amplitude
const LAYERS = [{hz: 0.7, w: 0.6}, {hz: 1.9, w: 0.3}, {hz: 4.3, w: 0.1}];   // breathing sway, hand tremor, fast jitter
const hash = (n: number) => { const v = Math.sin(n * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
/** string -> seed (a shot name gives that shot its own shake) */
export const seedOf = (s: string) => { let h = 7; for (const c of s) h = (h * 31 + c.charCodeAt(0)) % 9973; return h; };
const axis = (f: number, seed: number, i: number) =>
  LAYERS.reduce((a, L, j) => a + L.w * Math.sin(2 * Math.PI * (f / 30) * L.hz * (0.85 + 0.3 * hash(seed + i * 7 + j)) + 6.2832 * hash(seed * 3 + i * 11 + j * 5)), 0);
/** shake at frame f (any real number): rot = [yaw, pitch, roll] in degrees, pos = [right, up, forward] in cm. ease = 0..1 amplitude (shot start ramp). */
export function handheld(f: number, seed = 1, ease = 1) {
  const r = HH_ROT_DEG.map((a, i) => a * ease * axis(f, seed, i)), p = HH_POS_CM.map((a, i) => a * ease * axis(f, seed, i + 3));
  return {rot: r as [number, number, number], pos: p as [number, number, number]};
}
/** amplitude ramp: 0 at the shot's first frame, 1 from frame 6 (shotFrame = frames since the cut) */
export const hhEase = (shotFrame: number) => Math.max(0, Math.min(1, shotFrame / 6));
