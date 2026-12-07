// 30 s short: "The Career Development Room". 12 shots; WORDS drive captions AND the camera moves (takes land on words).
export const FPS = 30;
import {GEN_WORDS, SENT_LEN} from './words.gen';   // from the real voice (experimental/mromi_style/audio/make_voice.py)
export const WORDS: [string, number, number][] = GEN_WORDS;
export const CAPS: [number, number][] = (() => { const o: [number, number][] = []; let k = 0; for (const n of SENT_LEN) { for (let i = 0; i < n; i += 2) o.push([k + i, Math.min(k + i + 1, k + n - 1)]); k += n; } return o; })();
export const OLD_TOTAL = 900;
export const SHOT_REAL: Record<string, number> = {s1: 0, s2: 2.4, s3: 4.8, s4: 7.2, s5: 9.1, s6: 11.9, s7: 13.8, s8: 16.4, s9: 18.3, s10: 21.4, s11: 23.0, s12: 26.1};
export const SHOT_START: Record<string, number> = Object.fromEntries(Object.entries(SHOT_REAL).map(([k, v]) => [k, Math.round(v * 30)]));
export const WORDS_REAL = WORDS;
export const END_REAL = 30;
export const VOICE_END = 30;
export const WARP: [number, number][] = [[0, 0], [30, 30]];
export const warp = (t: number) => t;
