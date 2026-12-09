// DRESS gate (hard), REALISM_PLAN section 3 item 2: a bare room is not a set. Per shot, 3 samples (25 %, 50 %, 75 % of the shot's span)
// each cast a low-res grid of rays from the shot camera against every box of the place on screen (nearest hit = object id; a model's box
// is loose, accepted). Structural = ground, any Bx/Pl with a side >= STRUCT_SIDE (walls, floor, ceiling), Practical, Dust.
//   (a) fewer than MIN_DISTINCT distinct non-structural objects hit            -> the shot shows nothing but room
//   (b) one structural family (same pbr, else same id) covers > MAX_FAMILY      -> a flat plaster frame
//   (c) story: fewer than MIN_FG_SHOTS of the shots (inserts excluded: a shot whose subject list names no person) have a foreground object =
//       a non-structural object that is not Scatter ground cover or a flat floor cover (a rug), whose nearest visible point lies within the
//       nearest third of the camera-to-subject distance, that shows none of its pixels inside the subject's screen rect (head box of the
//       people in `sub` + a 15 % margin, min 0.04 NDC) and covers >= FG_COVER of the frame OUTSIDE that rect. The frame edge may cut it.
//       Median of the 3 samples. An over-the-shoulder shot (type ots) counts: its fg person is the foreground. DRESS_REPORT=1 prints every
//       shot's numbers and, when there is none, the closest candidate and how far it is.
// (a) and (b) use the median of the 3 samples and are skipped for a close-up / insert (one non-structural object covers > INSERT_COVER:
// a macro insert of a cup or a coin is legitimately plain). Distinct = distinct object ids (a second chair counts). Waivers: the usual GATE_WAIVERS.
import * as THREE from 'three';
import * as ST from '@story/stage';
import {SHOT_REAL} from '@story/timeline';
import {span, oldF} from '../core/clock';
import {camAt, applyCam, ASPECT, charPts, findPerson} from '../camera/camera';
import {stage, velocities} from '../core/staging';
import type {SetupX} from '../camera/direct';
import {propsOf} from '../plan/plan';
import type {WorldPlan} from '../set/world';

const COLS = 36, ROWS = 64;      // ray grid (portrait frame)
const STRUCT_SIDE = 4;           // kit units: a Bx/Pl with a side this long is a wall, floor or ceiling
const MIN_DISTINCT = 6;          // distinct non-structural objects a shot must show
const MAX_FAMILY = 0.35;         // largest share of the frame one structural family may cover
const INSERT_COVER = 0.4;        // one non-structural object covering more than this = close-up / insert: (a) and (b) skipped
const FG_THIRD = 1 / 3;          // a foreground object's nearest visible point is within this share of the camera-to-subject distance
const FG_COVER = 0.02;           // ... and covers at least this share of the frame outside the subject's rect
const FG_MARGIN = 0.15;          // the subject rect grows by this share of its size (min 0.04 NDC) on every side
const MIN_FG_SHOTS = 0.3;        // share of the non-insert shots that need a foreground object
const FLAT_H = 0.1;              // a flat floor cover (rug, mat: a box lower than this and >= 1 unit wide) is never a foreground object
const TOP = 4;                   // family members named in a message

export type DObj = {id: string; fam: string; structural: boolean; box: THREE.Box3; fgOk?: boolean; ground?: boolean};   // fgOk false = ground cover (Scatter) or flat floor cover: never a foreground object
/** subject of a shot sample: its screen rect (NDC x0 y0 x1 y1) and its distance from the camera */
export type Subj = {rect: [number, number, number, number]; dist: number};
export type Sample = {distinct: number; share: Record<string, number>; members: Record<string, Record<string, number>>; big: number; fg: number; fgId: string; nearId: string; nearR: number};   // nearId/nearR: the closest foreground candidate (outside the rect, >= FG_COVER) and its distance as a share of the subject distance, qualifying or not

/** pure core: what the camera `cam` (matrices up to date) sees of `objs`; `subj` (optional) enables the foreground measure */
export function dressOf(objs: DObj[], cam: THREE.PerspectiveCamera, subj?: Subj): Sample {
  const hit: Record<string, {n: number; out: number; inR: boolean; t: number}> = {}, o = cam.position, live = objs.filter((d) => !d.box.containsPoint(o)), v = new THREE.Vector3(), q = new THREE.Vector3();
  for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
    const nx = ((i + 0.5) / COLS) * 2 - 1, ny = 1 - ((j + 0.5) / ROWS) * 2;
    const ray = new THREE.Ray(o.clone(), v.set(nx, ny, 0.5).unproject(cam).sub(o).normalize().clone());   // clone: the Ray keeps its direction vector
    let best = Infinity, id = '';
    for (const d of live) { const p = ray.intersectBox(d.box, q); if (p) { const t = p.distanceTo(o); if (t < best) { best = t; id = d.id; } } }
    if (!id) continue;
    const h = hit[id] ??= {n: 0, out: 0, inR: false, t: Infinity}, r = subj?.rect, inR = !!r && nx >= r[0] && nx <= r[2] && ny >= r[1] && ny <= r[3];
    h.n++; h.t = Math.min(h.t, best); if (inR) h.inR = true; else h.out++;
  }
  const N = COLS * ROWS, by = new Map(objs.map((d) => [d.id, d])), share: Record<string, number> = {}, members: Record<string, Record<string, number>> = {};
  let distinct = 0, big = 0, fg = 0, fgId = '', nearId = '', nearR = Infinity;
  for (const [id, h] of Object.entries(hit)) {
    const d = by.get(id)!, c = h.n / N;
    if (d.structural) { share[d.fam] = (share[d.fam] ?? 0) + c; (members[d.fam] ??= {})[id] = c; }
    else {
      distinct++; big = Math.max(big, c);
      if (subj && d.fgOk !== false && !h.inR && h.out / N >= FG_COVER) {
        const r = h.t / subj.dist; if (r < nearR) { nearR = r; nearId = id; }
        if (r <= FG_THIRD && h.out / N > fg) { fg = h.out / N; fgId = id; }
      }
    }
  }
  return {distinct, share, members, big, fg, fgId, nearId, nearR};
}

const med = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1];
/** a shot's 3 samples -> failure messages (none for a close-up) and its foreground object (id, '' = none) */
export function judge(S: Sample[]): {msgs: string[]; fg: boolean; fgId: string; fgShare: number} {
  const fgShare = med(S.map((s) => s.fg)), fg = fgShare >= FG_COVER, fgId = fg ? S.find((s) => s.fg === fgShare)?.fgId ?? '' : '', msgs: string[] = [];
  const r = {msgs, fg, fgId, fgShare};
  if (med(S.map((s) => s.big)) > INSERT_COVER) return r;
  const n = med(S.map((s) => s.distinct));
  if (n < MIN_DISTINCT) msgs.push(`${n} distinct dressing objects visible, need ${MIN_DISTINCT} (distinct = object ids, so a second chair counts; walls, floor, ceiling, Practicals and any box with a side >= ${STRUCT_SIDE} do not)`);
  const fams = [...new Set(S.flatMap((s) => Object.keys(s.share)))].map((k) => [k, med(S.map((s) => s.share[k] ?? 0))] as const).sort((a, b) => b[1] - a[1]);
  if (fams[0] && fams[0][1] > MAX_FAMILY) {
    const k = fams[0][0], ids = [...new Set(S.flatMap((s) => Object.keys(s.members[k] ?? {})))].map((id) => [id, S.reduce((t, s) => t + (s.members[k]?.[id] ?? 0), 0) / S.length] as const).sort((a, b) => b[1] - a[1]);
    msgs.push(`${Math.round(fams[0][1] * 100)} % of the frame is ${k} (${ids.slice(0, TOP).map(([id, c]) => `${id} ${Math.round(c * 100)} %`).join(', ')}${ids.length > TOP ? ', ...' : ''}): cover those with real objects (shelves, window, door, pictures, rugs under ${STRUCT_SIDE}, furniture, a different material)`);
  }
  return r;
}

/** the subject of the shot at real time rt, seen from the shot camera `cam` (applied to pc): null for an insert (no person in the subject list) */
function subjectOf(pc: THREE.PerspectiveCamera, c: ReturnType<typeof camAt>, rt: number): Subj | null {
  const f = oldF(rt), st = stage(f), vel = velocities(f, st), P = (v: THREE.Vector3) => v.clone().project(pc);
  const who = c.setup.sub.map((x) => (x.includes(':') ? x.split(':') : ['char', x])).filter(([k]) => ['char', 'arms', 'hand'].includes(k)).map(([, a]) => findPerson(st, a)).filter((j) => j >= 0);
  if (!who.length) return null;
  const pts = who.flatMap((j) => { const r = charPts(st.people[j], f, c.p, vel[j]); return [r.top, r.chin, r.cheekL, r.cheekR]; }).map(P);
  const x0 = Math.min(...pts.map((q) => q.x)), x1 = Math.max(...pts.map((q) => q.x)), y0 = Math.min(...pts.map((q) => q.y)), y1 = Math.max(...pts.map((q) => q.y)), mx = Math.max(FG_MARGIN * (x1 - x0), 0.04), my = Math.max(FG_MARGIN * (y1 - y0), 0.04);
  return {rect: [x0 - mx, y0 - my, x1 + mx, y1 + my], dist: c.p.distanceTo(c.anchor)};
}

export function dress() {
  const W = (ST as any).WORLD as WorldPlan | undefined, PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined, out: {kind: 'DRESS'; key: string; f: number; msg: string}[] = [];
  if (!W || !PL) return out;   // hand-written videos have no world plan
  const box = propsOf(W), cache: Record<string, DObj[]> = {}, pc = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80), rep = !!process.env.DRESS_REPORT;
  const objsOf = (pid: string) => cache[pid] ??= W.places[pid].objects.flatMap((o): DObj[] => {
    const org = W.places[pid].origin, P = o.props ?? {}, pb = o.pbr ?? P.pbr, fam = (Array.isArray(pb) ? pb[0] : pb) ?? o.id;
    if (o.kind === 'ground') return [{id: o.id, fam, structural: true, ground: true, box: new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(org[0] + o.p[0], o.p[1] - 0.01, org[1] + o.p[2]), new THREE.Vector3(o.s![0], 0.02, o.s![1]))}];
    const b = box[o.id]; if (!b) return [];
    return [{id: o.id, fam, structural: (o.kit === 'Bx' || o.kit === 'Pl') && Math.max(...b[1]) >= STRUCT_SIDE, fgOk: o.kit !== 'Scatter' && !(b[1][1] < FLAT_H && Math.max(b[1][0], b[1][2]) >= 1), box: new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...b[0]), new THREE.Vector3(...b[1]))}];
  });
  let shots = 0, withFg = 0;
  for (const name of Object.keys(SHOT_REAL)) {
    const sp = span(name); if (!sp) continue;
    const fr = [0.25, 0.5, 0.75].map((k) => Math.round((sp[0] + k * (sp[1] - sp[0])) * 30)); let insert = false, ots = '';
    const S = fr.map((x) => { const rt = x / 30, c = camAt(rt); applyCam(pc, c); const sj = subjectOf(pc, c, rt); insert = !sj; ots = (c.setup as SetupX).lx?.ots?.fg ?? ''; return dressOf(objsOf(PL(oldF(rt))), pc, sj ?? undefined); });
    const j = judge(S); if (ots) { j.fg = true; j.fgId = 'person:' + ots; }   // an over-the-shoulder shot has a person in the foreground by construction
    if (!insert) { shots++; if (j.fg) withFg++; }
    if (rep) console.log(`DRESS ${name.padEnd(5)} ${insert ? 'insert' : 'shot  '} distinct ${S.map((q) => q.distinct).join('/')} fg ${(j.fgShare * 100).toFixed(1)} % ${j.fgId || (S[1].nearId ? `(nearest candidate ${S[1].nearId} at ${(S[1].nearR * 100).toFixed(0)} % of the subject distance, needs <= ${(FG_THIRD * 100).toFixed(0)})` : '(no candidate outside the head box)')}${j.msgs.length ? '  FAIL ' + j.msgs.join(' | ') : ''}`);
    // a prop-only insert is framed on one prop with a soft wall behind it: the distinct-object and flat-surface rules do not apply to it
    if (!insert) for (const msg of j.msgs) out.push({kind: 'DRESS', key: name, f: fr[1], msg});
  }
  if (rep) console.log(`DRESS foreground: ${withFg} of ${shots} non-insert shots`);
  if (shots && withFg / shots < MIN_FG_SHOTS) out.push({kind: 'DRESS', key: 'story', f: 0, msg: `foreground object in ${withFg} of ${shots} shots (${Math.round(100 * withFg / shots)} %, inserts excluded), need ${MIN_FG_SHOTS * 100} %: a furniture / plant / lamp object in the nearest third of the camera-to-subject distance, covering ${FG_COVER * 100} % of the frame outside the subject's head box (the frame edge may cut it; DRESS_REPORT=1 lists every shot)`});
  return out;
}
