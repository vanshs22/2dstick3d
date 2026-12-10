// ENGINE chars/visemes: the mouth of a talking character from the voice, as a pure function of the frame.
// The track is DATA made at voice time (skill tools/visemes.py: CMUdict phonemes per word -> 8 mouth shapes, 2-frame minimum hold)
// and written to words.gen.ts as GEN_VIS = [[frame, shapeCode], ...] (a run starts at `frame`). A story registers it with setVisemes().
// Shapes: R rest (the expression's own mouth), M closed lips (M B P), A open, E wide, O round (O W), F teeth on lip (F V),
// L tongue between teeth (L TH), I "ee". Codes are the index in VIS_ORDER.
export type Vis8 = 'R' | 'M' | 'A' | 'E' | 'O' | 'F' | 'L' | 'I';
export const VIS_ORDER: Vis8[] = ['R', 'M', 'A', 'E', 'O', 'F', 'L', 'I'];
export type VisTrack = [number, number][];
/** mouth-open amount 0..1 of each shape (tests: the track's openness follows the voice envelope) */
export const OPEN: Record<Vis8, number> = {R: 0, M: 0, F: 0.2, I: 0.3, L: 0.4, E: 0.45, O: 0.65, A: 1};
/** card size (width, height) of each shape's texture relative to A: lets two shapes blend by scaling the card between them */
const SIZE: Record<Vis8, [number, number]> = {R: [0.8, 0.25], M: [0.8, 0.2], A: [1, 1], E: [1.05, 0.55], O: [0.55, 0.9], F: [0.75, 0.35], L: [0.75, 0.5], I: [1.1, 0.3]};
export const BLEND_FRAMES = 2;   // the first frame of a new shape is the half-way blend, the second is the shape

let TRACK: VisTrack | null = null;
/** register the story's viseme track (GEN_VIS); null = none (the rig falls back to its old random flapping) */
export const setVisemes = (t: VisTrack | null | undefined) => { TRACK = t && t.length ? t : null; };
export const hasVisemes = () => TRACK !== null;

/** index of the last key with frame <= f (-1 before the first) */
function runAt(t: VisTrack, f: number): number { let lo = 0, hi = t.length - 1, r = -1; while (lo <= hi) { const m = (lo + hi) >> 1; if (t[m][0] <= f) { r = m; lo = m + 1; } else hi = m - 1; } return r; }

/** the mouth at frame f: the shape to draw, a card scale that blends it with the shape before, and the open amount (0..1, blended).
 *  Pure: depends only on the track and f. */
export function mouthAt(f: number, t: VisTrack | null = TRACK): {v: Vis8; sx: number; sy: number; open: number} | null {
  if (!t) return null;
  const i = runAt(t, Math.floor(f)), cur = VIS_ORDER[i < 0 ? 0 : t[i][1]], prev = VIS_ORDER[i > 0 ? t[i - 1][1] : 0];
  // k: 1 once the shape is fully in, 0.5 on its first frame (a run is at least 2 frames, so the blend never skips a shape)
  const k = i < 0 ? 1 : Math.min(1, (f - t[i][0] + 1) / BLEND_FRAMES);
  const w = (a: number, b: number) => a + (b - a) * k, s = SIZE[cur];
  return {v: cur, sx: w(SIZE[prev][0], s[0]) / s[0], sy: w(SIZE[prev][1], s[1]) / s[1], open: w(OPEN[prev], OPEN[cur])};
}
