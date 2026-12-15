// SET gates (hard), from the plan's world (stage.ts WORLD) and carried objects (stage.ts HELD):
//   SUPPORT  an object above the floor with no `on` (what it rests on), an `on` that is not an object of the same place, a bottom
//            that is not on that object's top (+-2 cm, or +-10 % of its own height when smaller; a model's top is measured
//            under the object with tools/model_probe.py, not taken from its box), or a centre outside that object's footprint. A floating silk bag passed
//            every gate in the first tea-bag animatic: objects were never checked against what holds them.
//   CARRY    a carried object (a 'both' contact) whose bottom is not on the carrier's lower hand (+-4 cm) or whose centre is more than
//            12 cm (horizontal) from the middle of the hands, as the shot camera sees them. The first animatic's crate hung at the
//            knees beside dangling arms while CONTACT passed: CONTACT only checks grab frames.
//   NOUNVIS  every story noun (story.json nouns: the concrete things the voice names) must be on screen as it is said: within 0.5 s of the
//            word, the object's box is in front of the camera, inside the frame, at least 4.5 % of the frame height tall, in the place on
//            screen and not behind another set box. The first teabag animatic said "tea bag", "tins", "bags" and "wrapper" over shots with
//            no such thing in them.
//   ROLEVIS  every story.json `roles` entry ({character: relation word}: grandma = mother, woman = neighbour) must be seen as the voice says that word: from 0.4 s before to 0.8 s after
//            the character's head is inside the frame, at least 3 % of the frame height tall, and no other person's head is in front of it. The first viewer panel
//            could not tell the mother from the neighbour: she was out of frame at "mother's garden" and hidden behind the other woman at "his neighbour".
import * as THREE from 'three';
import {execFileSync} from 'node:child_process';
import * as ST from '@story/stage';
import {TOTAL} from '../core/clock';
import {camAt, oldF, charPts, applyCam, ASPECT} from '../camera/camera';
import {propsOf} from '../plan/plan';
import {WORDS_REAL} from '@story/timeline';
import {timeOf} from '../camera/direct';
// @ts-ignore json import
import STORY_J from '@story/plan/story.json';
import {pathAt, type WorldPlan} from '../set/world';
type I = {kind: 'SUPPORT' | 'CARRY' | 'SETBLOCK' | 'CAMROOM' | 'NOUNVIS' | 'ROLEVIS' | 'HOLD'; key: string; f: number; msg: string};
export function setChecks(): I[] {
  const W = (ST as any).WORLD as WorldPlan | undefined, HELD = (ST as any).HELD as ((f: number) => Record<string, number[]>) | undefined, out: I[] = [];
  if (!W) return out;   // hand-written videos have no world plan
  const box = propsOf(W);
  for (const [pid, pl] of Object.entries(W.places)) for (const o of pl.objects) {
    if (o.kind === 'ground' || !box[o.id]) continue;
    const [c, s] = box[o.id], bottom = c[1] - s[1] / 2, on = (o as any).on as string | undefined;
    if (bottom < 0.01 || on === 'wall' || on === 'air') continue;
    const P = (m: string) => out.push({kind: 'SUPPORT', key: pid, f: 0, msg: `${o.id}: ${m}`});
    if (!on) { P(`bottom ${bottom.toFixed(2)} above the floor with no "on" (name what it rests on)`); continue; }
    if (!pl.objects.some((q) => q.id === on) || !box[on]) { P(`on "${on}": not an object of ${pid}`); continue; }
    const [sc, ss] = box[on], so = pl.objects.find((q) => q.id === on)!, tol = Math.min(0.02, 0.1 * s[1]);   // a 6 cm sachet shows a 1 cm gap
    let top = sc[1] + ss[1] / 2;
    if (so.kind === 'model') {   // a model's real top under the object (a box top is the mesh's highest point: lids, rims and stacks are lower)
      const dx = c[0] - sc[0], dz = c[2] - sc[2], ry = so.ry ?? 0, lx = dx * Math.cos(ry) - dz * Math.sin(ry), lz = dx * Math.sin(ry) + dz * Math.cos(ry);
      const r = JSON.parse(execFileSync('python3', ['tools/model_probe.py', 'public/models', so.model!, String(ss[1]), String(Math.max(0.005, Math.min(s[0], s[2]) / 3)), String(lx), String(lz)]).toString());
      top = sc[1] - ss[1] / 2 + r.seat;
    }
    if (Math.abs(bottom - top) > tol) P(`bottom ${bottom.toFixed(3)} but ${on}'s top is ${top.toFixed(3)} (${bottom > top ? 'floating' : 'sunk'} ${Math.abs(bottom - top).toFixed(3)})`);
    if (Math.abs(c[0] - sc[0]) > ss[0] / 2 || Math.abs(c[2] - sc[2]) > ss[2] / 2) P(`centre is off ${on}'s footprint`);
  }
  // SETBLOCK: every 3rd frame, each face inside the frame must be visible past every set box of the place on screen
  const PL = (ST as any).PLACE_AT as ((f: number) => string) | undefined, pc = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
  if (PL) for (let fr = 0; fr < TOTAL; fr += 3) {
    const rt = fr / 30, f = oldF(rt), c = camAt(rt), pid = PL(f), pl = W.places[pid];
    applyCam(pc, c);
    if (/interior|inside|room/i.test(pl.kind)) {   // CAMROOM: the camera stands over the room's floor
      const fl = pl.objects.filter((o) => o.kind === 'ground').map((o) => [pl.origin[0] + o.p[0], pl.origin[1] + o.p[2], o.s![0] / 2, o.s![1] / 2]);
      if (!fl.some(([x, z, hw, hd]) => Math.abs(c.p.x - x) <= hw && Math.abs(c.p.z - z) <= hd))
        out.push({kind: 'CAMROOM', key: c.key, f: fr, msg: `camera at ${c.p.x.toFixed(1)},${c.p.z.toFixed(1)} is outside the ${pid} floor`});
      const ceil = box['ceiling'] && pl.objects.some((o) => o.id === 'ceiling') ? box['ceiling'][0][1] - box['ceiling'][1][1] / 2 : Infinity;
      if (c.p.y > ceil - 0.05) out.push({kind: 'CAMROOM', key: c.key, f: fr, msg: `camera at height ${c.p.y.toFixed(2)} is above the ${pid} ceiling (${ceil.toFixed(2)})`});
    }
    for (const me of ST.stage(f).people) {
      const h = charPts(me, f, c.p).head, n = h.clone().project(pc);
      if (n.z > 1 || Math.abs(n.x) > 0.9 || Math.abs(n.y) > 0.9) continue;   // not on screen
      const ray = new THREE.Ray(c.p.clone(), h.clone().sub(c.p).normalize()), d = h.distanceTo(c.p);
      for (const o of pl.objects) { const b = box[o.id]; if (!b || o.kind === 'ground') continue;
        const [bc, bs] = b, B = new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...bc), new THREE.Vector3(...bs));
        if (B.containsPoint(c.p)) continue;   // the camera inside a box (a whole room or building) is the framing gates' business
        const hit = ray.intersectBox(B, new THREE.Vector3());
        if (hit && hit.distanceTo(c.p) < d - 0.05) { out.push({kind: 'SETBLOCK', key: c.key, f: fr, msg: `${me.who}'s face is behind ${o.id}`}); break; } }
    }
  }
  // ROLEVIS
  if (PL) for (const [who, role] of Object.entries(((STORY_J as any).roles ?? {}) as Record<string, string>)) {
    const hit = (WORDS_REAL as any as [string, number, number][]).find((w) => w[0].toLowerCase().replace(/[^a-z]/g, '').replace(/s$/, '').startsWith(role.toLowerCase()));
    if (!hit) continue;
    const t0 = hit[1]; let ok = false, why = `${who} is never in the shot`;
    for (let fr = Math.max(0, Math.round((t0 - 0.4) * 30)); fr <= Math.round((t0 + 0.8) * 30) && !ok; fr += 2) {
      const rt = fr / 30, f = oldF(rt), c = camAt(rt); applyCam(pc, c);
      const ppl = ST.stage(f).people, me = ppl.find((q) => q.who === who); if (!me || PL(f) !== (Object.keys(W.places).find((k) => Math.hypot(me.p[0] - W.places[k].origin[0], me.p[2] - W.places[k].origin[1]) < 40) ?? PL(f))) continue;
      const h = charPts(me, f, c.p).head, n = h.clone().project(pc);
      if (n.z > 1 || Math.abs(n.x) > 0.85 || Math.abs(n.y) > 0.85) { why = `${who} is outside the frame`; continue; }
      const d = h.distanceTo(c.p); let blocked = '';
      for (const o of ppl) { if (o === me) continue; const oh = charPts(o, f, c.p).head, on = oh.clone().project(pc);
        if (oh.distanceTo(c.p) < d && Math.abs(on.x - n.x) < 0.09 && Math.abs(on.y - n.y) < 0.13) blocked = o.who; }
      if (blocked) { why = `${who} is hidden behind ${blocked}`; continue; }
      ok = true;
    }
    if (!ok) out.push({kind: 'ROLEVIS', key: role, f: Math.round(t0 * 30), msg: `"${role}" (${t0.toFixed(2)} s): ${why} from 0.4 s before to 0.8 s after the word (the viewer must see who the ${role} is)`});
  }
  // NOUNVIS
  if (PL) for (const n of ((STORY_J as any).nouns ?? []) as {word: string; object: string}[]) {
    const t0 = timeOf(n.word, WORDS_REAL as any), pid = Object.keys(W.places).find((k) => W.places[k].objects.some((o) => o.id === n.object)), b = box[n.object];
    if (!pid || !b) { out.push({kind: 'NOUNVIS', key: n.word, f: Math.round(t0 * 30), msg: `noun "${n.word}": object ${n.object} is not in the world`}); continue; }
    const [bc, bs] = b, cs: THREE.Vector3[] = []; for (const sx of [-1, 1]) for (const sy of [-1, 1]) for (const sz of [-1, 1]) cs.push(new THREE.Vector3(bc[0] + sx * bs[0] / 2, bc[1] + sy * bs[1] / 2, bc[2] + sz * bs[2] / 2));
    const look = (fr: number): string => {   // '' = the noun is on screen at frame fr, else why not
      const rt = fr / 30, f = oldF(rt), c = camAt(rt); applyCam(pc, c);
      if (PL(f) !== pid) { return `shot is in ${PL(f)}, ${n.object} is in ${pid}`; }
      const hp = HELD?.(f)?.[n.object], oo = Object.values(W.places).flatMap((q) => q.objects).find((q) => q.id === n.object), dl = hp && oo ? new THREE.Vector3(hp[0] - oo.p[0], hp[1] - oo.p[1], hp[2] - oo.p[2]) : oo?.path ? new THREE.Vector3(pathAt(oo, rt).x - oo.p[0], 0, pathAt(oo, rt).z - oo.p[2]) : new THREE.Vector3();   // a carried object is where the hands hold it, not at its rest place
      const ps = cs.map((v) => v.clone().add(dl).project(pc)), inFront = ps.every((q) => q.z < 1), cx = (Math.min(...ps.map((q) => q.x)) + Math.max(...ps.map((q) => q.x))) / 2, cy = (Math.min(...ps.map((q) => q.y)) + Math.max(...ps.map((q) => q.y))) / 2;
      /* size = the larger of the box's height and width (as a share of the frame height): a plate is flat, its height alone read as 1 % */
      const hgt = Math.max((Math.max(...ps.map((q) => q.y)) - Math.min(...ps.map((q) => q.y))) / 2, (Math.max(...ps.map((q) => q.x)) - Math.min(...ps.map((q) => q.x))) / 2 * (9 / 16));
      if (!inFront || Math.abs(cx) > 0.95 || Math.abs(cy) > 0.95) { return `${n.object} is outside the frame`; }
      if (hgt < 0.045) { return `${n.object} is only ${(hgt * 100).toFixed(1)} % of the frame height`; }
      const ctr = new THREE.Vector3(...bc).add(dl), ray = new THREE.Ray(c.p.clone(), ctr.clone().sub(c.p).normalize()), d = ctr.distanceTo(c.p); let blk = '';
      for (const o of W.places[pid].objects) { const q = box[o.id]; if (!q || o.kind !== 'kit' || o.id === n.object) continue;   // only built kit boxes block: a model's box is loose (a pier's box is mostly air)
        const B = new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(...q[0]), new THREE.Vector3(...q[1])); if (B.containsPoint(c.p) || B.containsPoint(ctr)) continue;
        const hit = ray.intersectBox(B, new THREE.Vector3()); if (hit && hit.distanceTo(c.p) < d - bs[1] / 2 - 0.02) { blk = o.id; break; } }
      if (blk) { return `${n.object} is behind ${blk}`; }
      return '';
    };
    let best = '', ok = false;
    for (let fr = Math.round(t0 * 30); fr <= Math.round((t0 + 0.5) * 30) && !ok; fr++) { const r = look(fr); if (!r) ok = true; else best = r; }
    if (!ok) out.push({kind: 'NOUNVIS', key: n.word, f: Math.round(t0 * 30), msg: `"${n.word}" (${t0.toFixed(2)} s): ${best || 'not on screen'}`});
    // HOLD (Master animated shorts, section 8): the proof stays on screen until its word has ended plus 0.3 s (soft: the picture must not leave while the word is still being said)
    if (ok) { const w = (WORDS_REAL as any as [string, number, number][]).find((q) => Math.abs(q[1] - t0) < 1e-6), fe = Math.min(TOTAL - 1, Math.round(((w ? w[2] : t0 + 0.3) + 0.3) * 30)), why = look(fe);
      if (why) out.push({kind: 'HOLD', key: n.word, f: Math.round(t0 * 30), msg: `"${n.word}" (${t0.toFixed(2)} s): gone by ${(fe / 30).toFixed(2)} s, 0.3 s after the word ends (${why}); hold the picture longer or cut on the next word`}); }
  }
  if (!HELD) return out;
  for (let fr = 0; fr < TOTAL; fr += 2) {
    const rt = fr / 30, f = oldF(rt), held = HELD(f), cam = camAt(rt), people = ST.stage(f).people;
    for (const [id, q] of Object.entries(held)) {
      if (q[1] < 0.05 || !box[id] || q.length > 3) continue;   // on the floor: set down. A 4th value (yaw) = held by reach2: the hands are put on the object's grips, the CONTACT gate checks them
      const y7 = (d: number) => HELD(oldF(Math.max(0, rt + d / 30)))[id]?.[1] ?? 0;
      if (Math.abs(y7(-7) - q[1]) > 0.03 || Math.abs(y7(7) - q[1]) > 0.03) continue;   // the 0.2 s lift / set-down: it moves between floor and hands
      const o = Object.values(W.places).find((pl) => pl.objects.some((x) => x.id === id))!, org = o.origin, w: number[] = [q[0] + org[0], q[1], q[2] + org[1]];
      const me = people.reduce((a, b) => Math.hypot(b.p[0] - w[0], b.p[2] - w[2]) < Math.hypot(a.p[0] - w[0], a.p[2] - w[2]) ? b : a);
      const h = charPts(me, f, cam.p), lo = Math.min(h.handL.y, h.handR.y), mx = (h.handL.x + h.handR.x) / 2, mz = (h.handL.z + h.handR.z) / 2;
      if (Math.abs(lo - w[1]) > 0.04) out.push({kind: 'CARRY', key: cam.key, f: fr, msg: `${id} bottom ${w[1].toFixed(2)} but ${me.who}'s lower hand is at ${lo.toFixed(2)}`});
      else if (Math.hypot(mx - w[0], mz - w[2]) > 0.12) out.push({kind: 'CARRY', key: cam.key, f: fr, msg: `${id} is ${Math.hypot(mx - w[0], mz - w[2]).toFixed(2)} m from ${me.who}'s hands`});
    }
  }
  return out;
}
