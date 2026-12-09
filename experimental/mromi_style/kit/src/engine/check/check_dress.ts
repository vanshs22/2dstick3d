// DRESS gate (hard), REALISM_PLAN section 3 item 2: a bare room is not a set. Per shot, 3 samples (25 %, 50 %, 75 % of the shot's span)
// each cast a low-res grid of rays from the shot camera against every box of the place on screen (nearest hit = object id; a model's box
// is loose, accepted). Structural = ground, any Bx/Pl with a side >= STRUCT_SIDE (walls, floor, ceiling), Practical, Dust.
//   (a) fewer than MIN_DISTINCT distinct non-structural objects hit            -> the shot shows nothing but room
//   (b) one structural family (same pbr, else same id) covers > MAX_FAMILY      -> a flat plaster frame
//   story: fewer than MIN_FG_SHOTS of the shots have a foreground object (non-structural, within FG_DIST of the camera, >= FG_COVER of the frame)
// (a) and (b) use the median of the 3 samples and are skipped for a close-up / insert (one non-structural object covers > INSERT_COVER:
// a macro insert of a cup or a coin is legitimately plain). Waivers: the usual GATE_WAIVERS.
import * as THREE from 'three';
import * as ST from '@story/stage';
import {SHOT_REAL} from '@story/timeline';
import {span, oldF} from '../core/clock';
import {camAt, applyCam, ASPECT} from '../camera/camera';
import {propsOf} from '../plan/plan';
import {RS} from '../set/kit';
import type {WorldPlan} from '../set/world';

const COLS = 36, ROWS = 64;      // ray grid (portrait frame)
const STRUCT_SIDE = 4;           // kit units: a Bx/Pl with a side this long is a wall, floor or ceiling
const MIN_DISTINCT = 6;          // distinct non-structural objects a shot must show
const MAX_FAMILY = 0.35;         // largest share of the frame one structural family may cover
const INSERT_COVER = 0.4;        // one non-structural object covering more than this = close-up / insert: (a) and (b) skipped
const FG_DIST = 1.5 * RS;        // 0.9 kit units: a foreground object is this close to the camera
const FG_COVER = 0.03;           // ... and covers at least this share of the frame
const MIN_FG_SHOTS = 0.4;        // share of shots that need a foreground object

export type DObj = {id: string; fam: string; structural: boolean; box: THREE.Box3};
export type Sample = {distinct: number; share: Record<string, number>; big: number; fg: number};

/** pure core: what the camera `cam` (matrices up to date) sees of `objs` */
export function dressOf(objs: DObj[], cam: THREE.PerspectiveCamera): Sample {
  const hit: Record<string, number> = {}, o = cam.position, live = objs.filter((d) => !d.box.containsPoint(o)), v = new THREE.Vector3(), q = new THREE.Vector3();
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
    const ray = new THREE.Ray(o.clone(), v.set(((i + 0.5) / COLS) * 2 - 1, 1 - ((j + 0.5) / ROWS) * 2, 0.5).unproject(cam).sub(o).normalize().clone());   // clone: the Ray keeps its direction vector
    let best = Infinity, id = '';
    for (const d of live) { const p = ray.intersectBox(d.box, q); if (p) { const t = p.distanceTo(o); if (t < best) { best = t; id = d.id; } } }
    if (id) hit[id] = (hit[id] ?? 0) + 1;
  }
  const N = COLS * ROWS, by = new Map(objs.map((d) => [d.id, d])), share: Record<string, number> = {};
  let distinct = 0, big = 0, fg = 0;
  for (const [id, n] of Object.entries(hit)) {
    const d = by.get(id)!, c = n / N;
    if (d.structural) share[d.fam] = (share[d.fam] ?? 0) + c;
    else { distinct++; big = Math.max(big, c); if (c >= FG_COVER && d.box.distanceToPoint(o) <= FG_DIST) fg = Math.max(fg, c); }
  }
  return {distinct, share, big, fg};
}

const med = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1];
/** a shot's 3 samples -> failure messages (none for a close-up) and whether it has a foreground object */
export function judge(S: Sample[]): {msgs: string[]; fg: boolean} {
  const fg = med(S.map((s) => s.fg)) >= FG_COVER, msgs: string[] = [];
  if (med(S.map((s) => s.big)) > INSERT_COVER) return {msgs, fg};
  const n = med(S.map((s) => s.distinct));
  if (n < MIN_DISTINCT) msgs.push(`${n} distinct dressing objects visible, need ${MIN_DISTINCT}`);
  const fams = [...new Set(S.flatMap((s) => Object.keys(s.share)))].map((k) => [k, med(S.map((s) => s.share[k] ?? 0))] as const).sort((a, b) => b[1] - a[1]);
  if (fams[0] && fams[0][1] > MAX_FAMILY) msgs.push(`${Math.round(fams[0][1] * 100)} % of the frame is ${fams[0][0]}: dress the wall (shelves, window, door, pictures)`);
  return {msgs, fg};
}

export function dress() {
  const W = (ST as any).WORLD as WorldPlan | undefined, PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined, out: {kind: 'DRESS'; key: string; f: number; msg: string}[] = [];
  if (!W || !PL) return out;   // hand-written videos have no world plan
  const box = propsOf(W), cache: Record<string, DObj[]> = {}, pc = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
  const objsOf = (pid: string) => cache[pid] ??= W.places[pid].objects.flatMap((o): DObj[] => {
    const org = W.places[pid].origin, P = o.props ?? {}, pb = o.pbr ?? P.pbr, fam = (Array.isArray(pb) ? pb[0] : pb) ?? o.id;
    if (o.kind === 'ground') return [{id: o.id, fam, structural: true, box: new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(org[0] + o.p[0], o.p[1] - 0.01, org[1] + o.p[2]), new THREE.Vector3(o.s![0], 0.02, o.s![1]))}];
    const b = box[o.id]; if (!b) return [];
    return [{id: o.id, fam, structural: (o.kit === 'Bx' || o.kit === 'Pl') && Math.max(...b[1]) >= STRUCT_SIDE, box: new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...b[0]), new THREE.Vector3(...b[1]))}];
  });
  let shots = 0, withFg = 0;
  for (const name of Object.keys(SHOT_REAL)) {
    const sp = span(name); if (!sp) continue;
    const fr = [0.25, 0.5, 0.75].map((k) => Math.round((sp[0] + k * (sp[1] - sp[0])) * 30));
    const S = fr.map((x) => { const rt = x / 30, c = camAt(rt); applyCam(pc, c); return dressOf(objsOf(PL(oldF(rt))), pc); });
    const j = judge(S); shots++; if (j.fg) withFg++;
    for (const msg of j.msgs) out.push({kind: 'DRESS', key: name, f: fr[1], msg});
  }
  if (shots && withFg / shots < MIN_FG_SHOTS) out.push({kind: 'DRESS', key: 'story', f: 0, msg: `foreground object in ${withFg} of ${shots} shots (${Math.round(100 * withFg / shots)} %), need ${MIN_FG_SHOTS * 100} % (an object within ${FG_DIST.toFixed(1)} kit units of the camera covering ${FG_COVER * 100} % of the frame)`});
  return out;
}
