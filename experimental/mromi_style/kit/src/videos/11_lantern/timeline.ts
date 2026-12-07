// 30 s short "The Lantern". Picture timed to the natural-tempo voice (audio/voice.wav); shots cut on words.
export const FPS = 30;
import {GEN_WORDS, SENT_LEN} from './words.gen';
export const WORDS: [string, number, number][] = GEN_WORDS;
export const CAPS: [number, number][] = (() => { const o: [number, number][] = []; let k = 0; for (const n of SENT_LEN) { for (let i = 0; i < n; i += 3) o.push([k + i, Math.min(k + i + 2, k + n - 1)]); k += n; } return o; })();
export const OLD_TOTAL = 900;
export const SHOT_REAL: Record<string, number> = {s1: 0, s2: 3.85, s3: 7.75, s4: 10.75, s5: 13.45, s6: 15.65, s7: 18.45, s8: 20.8, s9: 23.9, s10: 25.9};
export const SHOT_START: Record<string, number> = Object.fromEntries(Object.entries(SHOT_REAL).map(([k, v]) => [k, Math.round(v * 30)]));
export const WORDS_REAL = WORDS;
export const END_REAL = 30;
export const VOICE_END = 30;
export const WARP: [number, number][] = [[0, 0], [30, 30]];
export const warp = (t: number) => t;
