// 5 NEW reference scenes (Japan window desk, taped desk, door+box, night city window, door sign), 2.5 s each.
export const FPS = 30;
export const OLD_TOTAL = 375;
export const WORDS: [string, number, number][] = [['Japan', 0.3, 0.8], ['no computer', 2.8, 3.4], ['says', 5.3, 5.8], ['than', 7.8, 8.4], ['forever', 10.3, 10.8]];
export const CAPS: [number, number][] = [[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]];
export const SHOT_START: Record<string, number> = {s1: 0, s2: 75, s3: 150, s4: 225, s5: 300};
export const SHOT_REAL: Record<string, number> = {s1: 0, s2: 2.5, s3: 5, s4: 7.5, s5: 10};
export const WORDS_REAL = WORDS;
export const END_REAL = 12.5;
export const VOICE_END = 12.5;
export const WARP: [number, number][] = [[0, 0], [12.5, 12.5]];
export const warp = (t: number) => t;
