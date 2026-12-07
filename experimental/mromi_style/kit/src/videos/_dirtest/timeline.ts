// _dirtest: a gate fixture (one break per direction rule), built on the lookbook set. Lookbook: 4 places x 2 shots (wide, medium), 1 s each. No voice: a look test against the reference Shorts, not a story.
export const FPS = 30;
export const WORDS: [string, number, number][] = [['THE', 0.1, 0.4], ['CAMP', 0.4, 1.9], ['THE', 2.1, 2.4], ['DESERT', 2.4, 3.9], ['THE', 4.1, 4.4], ['HARBOUR', 4.4, 5.9], ['THE', 6.1, 6.4], ['STREET', 6.4, 7.9]];
export const CAPS: [number, number][] = [[0, 1], [2, 3], [4, 5], [6, 7]];
export const OLD_TOTAL = 240;
export const SHOT_REAL: Record<string, number> = {a: 0, b: 1.5, c: 3, d: 4.5, e: 6, f: 7.5};
export const SHOT_START: Record<string, number> = Object.fromEntries(Object.entries(SHOT_REAL).map(([k, v]) => [k, Math.round(v * 30)]));
export const WORDS_REAL = WORDS;
export const END_REAL = 8;
export const VOICE_END = 8;
export const WARP: [number, number][] = [[0, 0], [8, 8]];
export const warp = (t: number) => t;
