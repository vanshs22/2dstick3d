// Pose sheet: one act per second, the act's name as the "voice" word (the caption labels each act). No audio.
export const FPS = 30;
const ACTS = ['run', 'kneel', 'crouch', 'carry', 'lean', 'sit_chair', 'sit_ground', 'step_up'];
export const WORDS: [string, number, number][] = ACTS.map((a, i) => [a.replace('_', ' '), i + 0.05, i + 0.9]);
export const CAPS: [number, number][] = ACTS.map((_, i) => [i, i]);
export const OLD_TOTAL = 240;
export const SHOT_REAL: Record<string, number> = Object.fromEntries(ACTS.map((a, i) => [a, i]));
export const SHOT_START: Record<string, number> = Object.fromEntries(Object.entries(SHOT_REAL).map(([k, v]) => [k, Math.round(v * 30)]));
export const WORDS_REAL = WORDS;
export const END_REAL = 8;
export const VOICE_END = 8;
export const WARP: [number, number][] = [[0, 0], [8, 8]];
export const warp = (t: number) => t;
