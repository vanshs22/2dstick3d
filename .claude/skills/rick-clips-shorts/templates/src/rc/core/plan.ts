// Helpers that turn the generated plan (src/plan.gen.ts, made by plan/plan_src.py) into a camera and times.
// Everything is a pure function of t, so every render tab draws the same frame.
import type { V3 } from "../types";
import { poseAt, withShake } from "./rig";
import type { Beat, BeatPrm, Cam } from "./rig";

export type PlanShot = { id: string; t: number; end: number; mood: string; note?: string };
export type PlanBeat = Beat & { shot: string; prm?: BeatPrm };
export type PlanWord = [string, number, number];

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9'-]/g, "");

/** onset (s) of the nth time a word is spoken; throws with a clear message if the voice never says it */
export const wordTime = (words: PlanWord[], word: string, nth = 1): number => {
  let k = 0;
  for (const w of words) if (norm(w[0]) === norm(word) && ++k === nth) return w[1];
  throw new Error(`wordTime: "${word}" #${nth} is not in the voice-over (src/plan.gen.ts WORDS)`);
};

/** index of the shot that is on screen at t */
export const shotIndex = (shots: PlanShot[], t: number) => {
  let i = 0;
  while (i + 1 < shots.length && t >= shots[i + 1].t) i++;
  return i;
};

const ease = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const mixV = (a: V3, b: V3, u: number): V3 => [a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u];

/** the camera at t: each shot has a base lens (`bases[shot.id]`), its beats move it (core/rig.ts), and a new shot is
 * reached by a slow eased GLIDE of `glide` seconds from where the last shot's camera was (no hard cuts).
 * Check the glide path never passes through a wall or a character (render a few frames inside it). */
export const cameraAt = (shots: PlanShot[], beats: PlanBeat[], bases: Record<string, Cam>, t: number, glide = 0.9): Cam => {
  const at = (i: number) => {
    const s = shots[i];
    const base = bases[s.id];
    if (!base) throw new Error(`cameraAt: no base camera for shot ${s.id}`);
    const bs = beats.filter((b) => b.shot === s.id);
    const p = poseAt(base, bs, s.t, t, bs.map((b) => b.prm));
    return withShake(p, p.shake);
  };
  const i = shotIndex(shots, t);
  const cur = at(i);
  if (i === 0 || t >= shots[i].t + glide) return cur;
  const prev = at(i - 1);
  const u = ease(Math.min(1, Math.max(0, (t - shots[i].t) / glide)));
  return { pos: mixV(prev.pos, cur.pos, u), look: mixV(prev.look, cur.look, u), fov: prev.fov + (cur.fov - prev.fov) * u, roll: (prev.roll ?? 0) + ((cur.roll ?? 0) - (prev.roll ?? 0)) * u };
};
