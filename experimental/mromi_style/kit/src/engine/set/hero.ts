// HERO SCALE (REFERENCE_QUALITY_PLAN section 0): the references draw a held or table prop about one head tall (median 0.94 of the head over 16 props),
// not at real size. A world.json model object with `hero: <head heights>` is drawn so that its LONGEST side is that many heads (a flat coin is one head
// wide, not one head thick), whatever the model's real size. Doors, vehicles, furniture and animals stay life-size (no `hero`).
// The PROPSCALE gate (check/check_reference.ts) checks the result for every prop an insert shows.
import {SK} from '../chars/charparts';
import {PH_H, PH_EXT} from './ph_dims';
import {RS} from '../camera/direct';
/** one head's height in kit units (the rig's head ellipse, hat and hair excluded) */
export const HEAD_H = 2 * SK.RY;
/** the model's longest real side in metres (from its mesh); falls back to its height */
export const longestM = (model: string): number => { const e = PH_EXT[model]; return e ? Math.max(e[0], e[1], e[2]) : PH_H[model] ?? 0.3; };
/** kit-unit HEIGHT of a model drawn `ratio` head heights on its longest side (what <Mdl h> takes) */
export const heroH = (model: string, ratio: number) => ratio * HEAD_H * ((PH_H[model] ?? longestM(model)) / longestM(model));
/** longest side of a model object as placed, in kit units (the PROPSCALE gate's measure): hero, else its `h` (or real) size */
export const longestKit = (o: {model?: string; hero?: number; h?: number}): number | undefined => {
  if (!o.model) return undefined; if (o.hero !== undefined) return o.hero * HEAD_H;
  const k = (o.h ?? PH_H[o.model] ?? longestM(o.model)) / (PH_H[o.model] ?? longestM(o.model)); return longestM(o.model) * k * RS; };
