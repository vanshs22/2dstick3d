// ONE placement table for the set: set.tsx renders from it, solids.ts builds the collision boxes from it, stage.ts sits people
// on its seats and takes props from it. Sizes come from tools/model_probe.py (glTF bounds at the placed height; seat = raycast top).
//   model_probe.py public/models tree_stump_01 0.3   -> hx .373 hz .417 top .30 seat .284
//   model_probe.py public/models wooden_crate_02 0.42 -> hx .239 hz .528 top .42 seat .42
//   model_probe.py public/models Lantern_01 0.22      -> hx .046 hz .036 top .22
//   model_probe.py public/models stone_fire_pit 0.24  -> hx .448 hz .443
export type V3 = [number, number, number];
/** src, position, height, yaw, solid half sizes [hx, hz] (the body, not stray roots), seat top (if people sit on it) */
export type Item = {src: string; p: V3; h: number; ry?: number; solid?: [number, number]; seat?: number; seatR?: number; wind?: number};
export const X = 0;
export const ITEMS: Record<string, Item> = {
  fire: {src: 'stone_fire_pit', p: [X + 0.55, 0, 7.95], h: 0.24, solid: [0.42, 0.42]},
  stumpA: {src: 'tree_stump_01', p: [X - 0.95, 0, 8.75], h: 0.3, solid: [0.28, 0.28], seat: 0.284, seatR: 0.32},
  stumpB: {src: 'tree_stump_01', p: [X - 2.55, 0, 9.45], h: 0.3, ry: 2, solid: [0.28, 0.28], seat: 0.284, seatR: 0.32},
  crate: {src: 'wooden_crate_02', p: [X - 1.6, 0, 8.6], h: 0.42, solid: [0.24, 0.5]},
  rock1: {src: 'rock_moss_set_01', p: [X - 6, 0, 6], h: 0.8, solid: [0.7, 0.5]},
  rock2: {src: 'rock_moss_set_01', p: [X + 6.5, 0, 6.2], h: 0.6, ry: 2, solid: [0.5, 0.4]},
};
/** the lantern's resting place: on the crate's near edge (top of the crate), its handle top is what the hand grabs */
export const LANTERN_H = 0.22;
export const LANTERN_REST: V3 = [X - 1.42, 0.42, 8.6];
export const TENT: V3 = [X - 4.6, 0, 6.0];
export const TREES: [number, number, number, number][] = [[-12, 3, 0, 8], [-8, 1, 1, 10], [-3.5, 1.5, 0, 8.5], [1, 0, 1, 11], [6, 2, 0, 8], [10, 1, 1, 10], [14, 3, 0, 8.5], [-15, 5, 1, 9.5], [17, 4, 0, 9], [-7.5, 5.2, 2, 4.2], [5.2, 5.0, 2, 3.6]];
/** SIT ON THE FRONT EDGE: a character is a flat card at its hip point. Seated at the seat CENTRE, the front half of the seat mesh
 *  is nearer the camera than the card and hides the legs (reads as a torso growing out of the stump). Hips go on the edge that
 *  faces the camera (people sit forward on a stump anyway); the legs then hang in front of the seat, feet on the floor. */
export const SEAT_EDGE = 0.26;
export const SEATS = Object.fromEntries(Object.entries(ITEMS).filter(([, v]) => v.seat !== undefined).map(([k, v]) => [k, {p: v.p, top: v.seat!, r: v.seatR ?? Math.min(...v.solid!)}]));
