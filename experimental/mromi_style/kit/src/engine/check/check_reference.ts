// REFERENCE gates (REFERENCE_QUALITY_PLAN section 0 / phase C): the numbers measured on the ten Rick's Clips references (164 shots, REFERENCE_GAP.md).
//   PACE      words per second of the whole story 3.3-3.9 (references 3.4-3.8; 0.1 slack). Skipped for a story with no narration.
//   LONGTAKE  a story of 25 s or more has at least one take of 5 s or longer whose camera travels (moves in >= 70 % of its frames).
//   HEADFILL  single / two-shot MS, FS and WS: head width (the skull ellipse, hat brim excluded) is 0.15-0.25 of the frame width (0.02 slack either side). Measured on story 22 and 25: the engine's MS gives a head
//             28-49 % of the width, 2x the references (~1/5), so a two-shot is framed FS or WS; a single is an MCU (exempt) because camrules.variety only calls a shot a `single` when the head is >= 18 % of the frame height. Close-ups are exempt (bigger by design), so are EWS and the story's
//             first shot (it establishes geography).
//   PROPSCALE a prop that is the subject of an insert and is hand / table sized (real height <= 0.8 m) is drawn 0.8-1.2 head heights tall
//             (references: median 0.94 of the head). Set `hero: <head heights>` on its model in world.json (engine/set/hero.ts), or waive the
//             prop id with a reason when it must stay life-size. Doors, vehicles, animals and furniture (> 0.8 m) are not gated.
import * as THREE from 'three';
import {SHOT_REAL, WORDS_REAL} from '@story/timeline';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, oldF, setupAt, charPts, findPerson, propBox, TAKES, PROPS, ASPECT} from '../camera/camera';
import * as ST from '@story/stage';
import {HEAD_H, longestKit} from '../set/hero';
import {RS} from '../camera/direct';

export type RefIssue = {kind: 'PACE' | 'LONGTAKE' | 'HEADFILL' | 'PROPSCALE'; key: string; f: number; msg: string};
export const PACE_BAND: [number, number] = [3.3, 3.9], HEAD_BAND: [number, number] = [0.13, 0.27], HERO_BAND: [number, number] = [0.8, 1.2], HAND_MAX_M = 0.8;
const moveSpeed = (rt: number) => { const g = (t: number) => { const c = camAt(t); return {p: (c.steady?.p ?? c.p), l: (c.steady?.l ?? c.l), a: c.anchor, fov: c.fov}; };
  const a = g(rt), b = g(rt + 1 / 30), d = Math.max(0.5, a.p.distanceTo(a.a)), fa = a.l.clone().sub(a.p).normalize(), fb = b.l.clone().sub(b.p).normalize();
  return a.p.clone().sub(a.a).distanceTo(b.p.clone().sub(b.a)) / d + fa.angleTo(fb) + Math.abs(b.fov - a.fov) / Math.max(1, a.fov); };
const cam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);

export function reference(): RefIssue[] {
  const out: RefIssue[] = [], end = TOTAL / 30;
  const starts = Object.entries(SHOT_REAL).sort((a, b) => a[1] - b[1]);
  // PACE
  if (WORDS_REAL.length > 10) { const wps = WORDS_REAL.length / end;
    if (wps < PACE_BAND[0] || wps > PACE_BAND[1]) out.push({kind: 'PACE', key: 'all', f: 0, msg: `PACE - ${wps.toFixed(2)} words/s (${WORDS_REAL.length} words in ${end.toFixed(1)} s); references 3.4-3.8: ${wps < PACE_BAND[0] ? 'write more words or shorten the story' : 'cut words or lengthen the story'}`}); }
  // LONGTAKE
  if (end >= 25) {
    const ok = starts.some(([, t0], i) => { const d = (i + 1 < starts.length ? starts[i + 1][1] : end) - t0; if (d < 5) return false;
      let mv = 0, n = 0; for (let rt = t0; rt < t0 + d - 1 / 30; rt += 1 / 30) { n++; if (moveSpeed(rt) > 0.0015) mv++; } return n > 0 && mv / n >= 0.7; });
    if (!ok) out.push({kind: 'LONGTAKE', key: 'all', f: 0, msg: 'LONGTAKE - no take of 5 s or more with a travelling camera (references: one long travelling take of 5-12 s in about half of the stories): chain 2-4 eased keys over one beat'}); }
  // HEADFILL: mid-shot head width as a fraction of the frame width
  starts.forEach(([name, t0], i) => {
    const d = (i + 1 < starts.length ? starts[i + 1][1] : end) - t0, rt = t0 + d / 2, s = setupAt(rt).s;
    if (!['MS', 'FS', 'WS'].includes(s.size) || i === 0) return;
    const f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt); applyCam(cam, c);
    const who = s.sub.map((x: string) => (x.includes(':') ? x.split(':') : ['char', x])).filter(([k]: string[]) => ['char', 'arms'].includes(k)).map(([, a]: string[]) => findPerson(st, a)).filter((j: number) => j >= 0);
    if (!who.length || who.length > 2) return;   // inserts and group shots are not gated
    const P = (v: THREE.Vector3) => v.clone().project(cam);
    for (const j of who) { const q = charPts(st.people[j], f, c.p, vel[j]), n = P(q.head); if (n.z >= 1 || Math.abs(n.x) > 1.2) continue;
      // the skull, not the hat: cheekL / cheekR sit at the hat brim's half-width (1.4 x a head for a fedora), so the width is taken from the head ellipse (head to chin = its height; rx / ry = 0.258 / 0.252)
      const dir = q.cheekR.clone().sub(q.cheekL).normalize(), rx = (q.head.distanceTo(q.chin) - 0.01) * (0.258 / 0.252), w = Math.abs(P(q.head.clone().addScaledVector(dir, rx)).x - P(q.head.clone().addScaledVector(dir, -rx)).x) / 2;
      if (w < HEAD_BAND[0] || w > HEAD_BAND[1]) out.push({kind: 'HEADFILL', key: name, f: Math.round(rt * 30), msg: `${name}: HEADFILL - ${st.people[j].who}'s head is ${(w * 100).toFixed(0)} % of the frame width in a ${s.size} (want 15-25 %): ${w < HEAD_BAND[0] ? 'move in or pick a closer size' : 'pull back'}`}); }
  });
  // PROPSCALE: props that are the subject of an insert shot. A model object is measured on its longest side (hero, else h / real size); a kit object by its box.
  const WORLD = (ST as any).WORLD as {places: Record<string, {objects: any[]}>} | undefined, objs = WORLD ? Object.values(WORLD.places).flatMap((pl) => pl.objects) : [];
  const seen = new Set<string>();
  for (const tk of TAKES) for (const k of (tk as any).keys ?? []) for (const sub of (k.sub ?? []) as string[]) {
    if (!sub.startsWith('prop:')) continue; const id = sub.slice(5); if (seen.has(id) || !PROPS[id]) continue; seen.add(id);
    const o = objs.find((q) => q.id === id), L = (o && longestKit(o)) ?? Math.max(...(propBox('prop', id)[1] as number[])), real = L / RS;
    if (real > HAND_MAX_M) continue;
    const r = L / HEAD_H;
    if (r < HERO_BAND[0] || r > HERO_BAND[1]) out.push({kind: 'PROPSCALE', key: id, f: Math.round((SHOT_REAL[tk.name] ?? 0) * 30), msg: `${id}: PROPSCALE - ${r.toFixed(2)} head heights on its longest side (${real.toFixed(2)} m real) as the subject of ${tk.name}; hand/table props are drawn 0.8-1.2 heads: set "hero": 1 on the model in world.json, or waive with a reason`}); }
  return out;
}
