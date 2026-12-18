// ENGINE core/tracks: deterministic key tracks, same JSON and same maths as skill/rick-stickman-blender/tools/animation_lib.py (Track.at). Frame in, value out; no clock, no randomness.
export type TrackJ = {keys: [number, number | number[]][]; ease: 'linear' | 'smooth' | 'in' | 'out' | 'inout'};
const EASE: Record<TrackJ['ease'], (t: number) => number> = {linear: (t) => t, smooth: (t) => t * t * (3 - 2 * t), in: (t) => t * t, out: (t) => 1 - (1 - t) ** 2, inout: (t) => 0.5 - 0.5 * Math.cos(Math.PI * t)};
const lerp = (a: number | number[], b: number | number[], k: number): number | number[] => Array.isArray(a) ? a.map((x, i) => x + ((b as number[])[i] - x) * k) : a + ((b as number) - a) * k;
export function trackAt(t: TrackJ, f: number): number | number[] {
  const K = [...t.keys].sort((p, q) => p[0] - q[0]);
  if (f <= K[0][0]) return K[0][1];
  if (f >= K[K.length - 1][0]) return K[K.length - 1][1];
  for (let i = 0; i + 1 < K.length; i++) { const [f0, v0] = K[i], [f1, v1] = K[i + 1]; if (f >= f0 && f <= f1) return lerp(v0, v1, EASE[t.ease]((f - f0) / Math.max(f1 - f0, 1e-9))); }
  return K[0][1];
}
