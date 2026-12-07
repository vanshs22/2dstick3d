// Office recreation of 5 reference frames (2.5 s each).
export const FPS = 30;
export const OLD_TOTAL = 375;
export const WORDS: [string, number, number][] = [['like', 0.3, 0.8], ['coworkers', 2.8, 3.4], ['Then', 5.3, 5.8], ['someone', 7.8, 8.4], ['walks', 10.3, 10.8]];
export const CAPS: [number, number][] = [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]];
export const SHOT_START: Record<string, number> = {clock: 0, open: 75, pair: 150, boss: 225, wide: 300};
export const SHOT_REAL: Record<string, number> = {clock: 0, open: 2.5, pair: 5, boss: 7.5, wide: 10};
export const WORDS_REAL = WORDS;
export const END_REAL = 12.5;
export const VOICE_END = 12.5;
export const WARP: [number, number][] = [[0, 0], [12.5, 12.5]];
export const warp = (t: number) => t;
