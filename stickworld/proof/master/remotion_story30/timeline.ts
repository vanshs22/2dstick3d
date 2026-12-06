// 30 s short: "The Career Development Room". 7 shots; WORDS drive captions AND the camera moves (takes land on words).
export const FPS = 30;
const S: [number, string][] = [
  [0.2, 'In Japan, nobody gets fired.'], [2.4, 'They just move your desk.'],
  [4.8, 'First, they take your computer.'], [7.2, 'Then your phone.'],
  [9.1, 'Then the boss arrives with a box.'], [11.9, 'Inside: a key.'],
  [13.8, 'Your friends move to the new tower.'], [16.4, 'You stay behind.'],
  [18.3, 'Your new office: the Career Development Room.'], [21.4, 'Population: you.'],
  [23.0, 'No work. No calls. No computer.'],
  [26.1, "Thirty years later, he's still there."],
];
export const WORDS: [string, number, number][] = S.flatMap(([t0, s]) => s.split(' ').map((w, i) => [w, t0 + i * 0.3, t0 + i * 0.3 + 0.26] as [string, number, number]));
export const CAPS: [number, number][] = (() => { const o: [number, number][] = []; let k = 0; for (const [, s] of S) { const n = s.split(' ').length; for (let i = 0; i < n; i += 2) o.push([k + i, Math.min(k + i + 1, k + n - 1)]); k += n; } return o; })();
export const OLD_TOTAL = 900;
export const SHOT_REAL: Record<string, number> = {s1: 0, s2: 4.6, s3: 9.0, s4: 13.6, s5: 18.2, s6: 22.8, s7: 26.0};
export const SHOT_START: Record<string, number> = Object.fromEntries(Object.entries(SHOT_REAL).map(([k, v]) => [k, Math.round(v * 30)]));
export const WORDS_REAL = WORDS;
export const END_REAL = 30;
export const VOICE_END = 30;
export const WARP: [number, number][] = [[0, 0], [30, 30]];
export const warp = (t: number) => t;
