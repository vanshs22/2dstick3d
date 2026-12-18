// TEMPLATE timeline (placeholder words). For a real video this file is GENERATED:
//   python3 src/engine/tools/timeline.py script.txt words.json ../../../public/<id>/voice.wav timeline.ts
export const FPS = 30;
export const OLD_TOTAL = 180;
export const WORDS: [string, number, number][] = [];
export const CAPS: [number, number][] = [];
export const SHOT_START: Record<string, number> = {wide: 0, inter: 60, hero: 120};
export const SHOT_REAL: Record<string, number> = {wide: 0, inter: 2, hero: 4};
export const WORDS_REAL = WORDS;
export const END_REAL = 6.0;
export const VOICE_END = 6.0;
export const WARP: [number, number][] = [[0, 0], [6, 6]];
export const warp = (t: number) => t;
