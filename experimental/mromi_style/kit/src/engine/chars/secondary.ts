// ENGINE chars/secondary: secondary motion of hair, tie and coat tails (follow-through of the root's velocity).
// Everything is a PURE FUNCTION OF THE FRAME, so chunked / parallel renders match a sequential one:
//  - the root position comes from a position function (the story's stage(g)), never from state;
//  - the velocity at frame g is the central difference of that function at g-1 and g+1 (so a frame uses f-N .. f+1);
//  - the spring (spring.ts, closed form) answers each velocity step with its analytic step response. No integration.
import * as THREE from 'three';
import {PartTex, LOOKS, SK, INK, Who, View, sackFor} from './charparts';
import {springHz, springStep, type SpringP} from './spring';

type V3 = [number, number, number];
/** world position of a person at frame g (the stage's position function). Registered by core/staging.ts velocities(). */
export type RootTrack = (g: number, who: string, seed: number | undefined) => V3 | null;
let ROOTS: RootTrack | null = null;
export const setRootTrack = (t: RootTrack | null) => { ROOTS = t; };
export const rootTrack = () => ROOTS;

export const WALK_V = 0.229 / 30;   // walk speed in kit units per frame (plan.ts GAIT_V.walk): 1.0 = a walking pace
const N = 24;                       // frames of history; the springs below are within 2 % of rest after ~22

/** per-part spring: damping ratio, period in frames, gain in radians per walking pace */
export const PARTS = {
  hair: {sp: springHz(0.32, 10), gain: 0.26},
  tie: {sp: springHz(0.34, 12), gain: 0.32},
  tail: {sp: springHz(0.40, 15), gain: 0.30},
} as const;

/** the response of a spring hanging from a root that moves along a line: pos(g) = the root's position on that line (kit units) at frame g.
 *  Returns the spring's displacement at frame f in walking paces (+ = the root moves toward +, the part trails toward -).
 *  x(f) = u(f-N) S(N) + sum_{g=f-N+1..f} (u(g) - u(g-1)) S(f-g), with u(g) = (pos(g+1) - pos(g-1)) / 2 / WALK_V and S the step response. */
export function follow(pos: (g: number) => number, f: number, sp: SpringP): number {
  const u = (g: number) => { const d = (pos(g + 1) - pos(g - 1)) / 2; return Math.abs(d) > 0.1 ? 0 : d / WALK_V; };   // > 0.1 u/frame is a cut or a teleport, not motion
  let x = u(f - N) * springStep(N, sp), prev = u(f - N);
  for (let g = f - N + 1; g <= f; g++) { const ug = u(g); x += (ug - prev) * springStep(f - g, sp); prev = ug; }
  return x;
}

export type Sec = {hair: number; tie: number; tail: number};   // radians: rotation of a part hanging from its pivot (z axis, in the card's own mirrored frame)
const LIM = 0.7, clampA = (a: number) => Math.max(-LIM, Math.min(LIM, a));
/** hair / tie / tail angles at frame f for a card that faces `dir` (the card group is mirrored by dir). lateral(g) = root position along the screen x axis. */
export function secAngles(lateral: (g: number) => number, f: number, dir: number): Sec {
  const a = (k: keyof typeof PARTS) => clampA(-PARTS[k].gain * follow(lateral, f, PARTS[k].sp) * dir);
  return {hair: a('hair'), tie: a('tie'), tail: a('tail')};
}

// ---------- textures (own canvases: charparts' mk() is private) ----------
const cache = new Map<string, PartTex>();
export const secCache = cache;   // CharDump exports these textures too (ties, tails, tufts)
function tex(key: string, w: number, h: number, ax: number, ay: number, draw: (g: CanvasRenderingContext2D) => void): PartTex {
  const hit = cache.get(key); if (hit) return hit; const ppm = 1700;
  const c = document.createElement('canvas'); c.width = Math.ceil(w * ppm); c.height = Math.ceil(h * ppm);
  const g = c.getContext('2d')!; g.lineJoin = 'round'; g.lineCap = 'round'; g.translate(ax * ppm, ay * ppm); g.scale(ppm, ppm); draw(g);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const p = {key, tex: t, w, h, ax, ay}; cache.set(key, p); return p;
}
const fillInk = (g: CanvasRenderingContext2D, col: string, w = 0.0085) => { g.fillStyle = col; g.fill(); g.lineWidth = w; g.strokeStyle = INK; g.stroke(); };

/** hair that moves: long styles get a side lock hanging from the ear (anchor = its top), other short styles a cowlick on the crown (anchor = its root) */
export const hairIsLock = (who: Who) => ['bob', 'wave', 'bun'].includes(LOOKS[who].hairStyle);
export const hairHides = (who: Who) => (!!LOOKS[who].hat || LOOKS[who].hairStyle === 'bald') && !hairIsLock(who);   // a hat covers the crown, a bald head has no cowlick
export function hairTex(who: Who): PartTex {
  const L = LOOKS[who];
  if (hairIsLock(who)) return tex(`sec:lock:${L.hair}`, 0.09, 0.19, 0.045, 0.012, (g) => { g.beginPath(); g.moveTo(-0.024, 0); g.quadraticCurveTo(-0.03, 0.09, 0.004, 0.16); g.quadraticCurveTo(0.03, 0.09, 0.024, 0); g.closePath(); fillInk(g, L.hair); });
  return tex(`sec:tuft:${L.hair}`, 0.11, 0.15, 0.055, 0.13, (g) => { g.beginPath(); g.moveTo(-0.02, 0); g.quadraticCurveTo(-0.022, -0.06, 0.016, -0.1); g.quadraticCurveTo(0.024, -0.05, 0.02, 0); g.closePath(); fillInk(g, L.hair); });
}
/** coat tail of a suit jacket (anchor = the top centre, which hides behind the jacket) */
export const hasTails = (who: Who) => LOOKS[who].outfit === 'suit';
export const tailTex = (who: Who): PartTex => { const L = LOOKS[who];
  return tex(`sec:tail:${L.main}`, 0.13, 0.17, 0.065, 0.012, (g) => { g.beginPath(); g.moveTo(-0.04, 0); g.lineTo(-0.047, 0.1); g.quadraticCurveTo(-0.02, 0.138, 0.003, 0.14); g.lineTo(0.047, 0.1); g.lineTo(0.04, 0); g.closePath(); fillInk(g, L.main, 0.0085); }); };
/** the tie. Its knot stays painted into the body; the blade is drawn here (anchor = under the knot) and a patch repaints the V of the shirt
 *  under it, so the painted blade is hidden when the drawn one swings away. Same coordinates as charparts bodyTex (suit, front / side). */
export const hasTie = (who: Who, view: View) => LOOKS[who].outfit === 'suit' && view !== 'back';
export const tiePos = (view: View): [number, number] => [(view === 'side' ? 0.085 + 0.035 : 0), -SK.TOP + 0.062];   // x, y of the pivot in body coordinates (y up is -y: card space)
export const tieTex = (who: Who): PartTex => { const L = LOOKS[who];
  return tex(`sec:tie:${L.accent}`, 0.1, 0.22, 0.05, 0.02, (g) => {
    g.beginPath(); g.moveTo(-0.013, 0); g.lineTo(-0.027, 0.128); g.lineTo(0, 0.163); g.lineTo(0.027, 0.128); g.lineTo(0.013, 0); g.closePath(); fillInk(g, L.accent, 0.006);
    g.beginPath(); g.moveTo(-0.018, 0.058); g.lineTo(0.022, 0.038); g.lineWidth = 0.006; g.strokeStyle = 'rgba(255,255,255,.35)'; g.stroke(); }); };
export const tiePatchTex = (who: Who, view: View): PartTex => { const L = LOOKS[who], side = view === 'side', top = -SK.TOP, [tx, ty] = tiePos(view), cx = side ? 0.085 : 0, vw = side ? 0.04 : 0.078;
  return tex(`sec:patch:${who}:${view}`, 0.1, 0.22, 0.05, 0.02, (g) => {
    g.translate(-tx, -ty);   // body coordinates from here
    g.beginPath(); g.rect(tx - 0.036, ty - 0.002, 0.072, 0.178); g.clip();
    g.fillStyle = L.main; g.fillRect(tx - 0.05, ty - 0.01, 0.1, 0.2);
    g.beginPath(); g.moveTo(cx - vw, top + 0.015); g.lineTo(cx + (side ? 0.01 : 0), top + 0.2); g.lineTo(cx + vw + (side ? 0.06 : 0), top + 0.015); g.closePath(); fillInk(g, L.second, 0.0075);
    const ln = (x0: number, y0: number, x1: number, y1: number, w: number, col: string) => { g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.lineWidth = w; g.strokeStyle = col; g.stroke(); };
    ln(cx - vw, top + 0.015, cx - 0.02, top + 0.22, 0.0075, INK); if (!side) ln(cx + vw, top + 0.015, cx + 0.02, top + 0.22, 0.0075, INK);
    if (!side) ln(0, top + 0.21, 0, top + 0.24, 0.005, 'rgba(36,23,38,.55)'); }); };
/** coat tail anchor: x (half width of the hem * 0.78), y just above the jacket hem, in body coordinates */
export const tailPos = (who: Who, view: View): [number, number] => [sackFor(who, view).b * 0.78, SK.BOT - 0.075];
