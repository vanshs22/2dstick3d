// direction.mjs: the DIRECTION rules of plan_lint (cut, emotion, placement, depth, beats). They look at how one picture follows the next,
// not only at each picture alone. Each rule is waivable with story.waivers {kind:"LINT", rule, key, why}. references/DIRECTION_CHECKLIST.md explains every rule.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { arr, norm, SIZES, fmt } from './planctx.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const ACTIONS = ['idle', 'walk', 'talk', 'push', 'point', 'cross', 'flex', 'shrug', 'slump', 'bounce', 'cheer', 'tired', 'tiredWalk', 'wink', 'lookSide', 'think', 'present', 'proud', 'eureka', 'pull', 'wave', 'run', 'kneel', 'dig', 'crouch', 'carry', 'lean', 'sit_chair', 'sit_ground', 'sit_desk', 'sit_lean_back', 'sit_side', 'step_up'];
export const LINKS = ['match', 'action', 'eyeline', 'graphic', 'contrast', 'reveal', 'time', 'place', 'none'];
const sizeIdx = s => SIZES.indexOf(s);

export function directionRules(C, fail, warn) {
  const { shots, spans, world, scenes, acting, words, sentences, story, resolve, placeAt, shotAt, subIds, subjectPts, posAt, faceAt, poseAt, gazeAt, allObjs, objIn, cast, footprint, waived, sceneById, keysOf } = C;
  const nameOf = s => s.name;
  const isInsert = s => s.type === 'insert' || /^prop:/.test(String(s.sub ?? '')) && subIds(s).every(id => !cast.has(id));
  const peopleOf = s => subIds(s).filter(id => cast.has(id));

  // ---- cut: how a shot follows the previous one (the editing grammar the references follow)
  //  * jump cut: the same subject in the same place, framing changes less than 2 sizes and the angle barely moves
  //  * three shots in a row at the same size, or three inserts in a row: no rhythm, nothing new to learn
  //  * crossing the line: a two-person scene whose camera side flips from one shot to the next (the two swap screen sides)
  //  * an insert of a thing the viewer was never shown the place of (no neighbouring shot frames anything within 4.5 m of it)
  for (let i = 1; i < shots.length; i++) {
    const A = shots[i - 1], B = shots[i];
    if (waived('cut', B.name)) continue;
    const sameScene = A.scene === B.scene;
    const sa = [...subIds(A)].sort().join('+'), sb = [...subIds(B)].sort().join('+');
    if (sameScene && sa === sb) {
      const d = Math.abs(sizeIdx(B.from) - sizeIdx(A.to ?? A.from)), ds = Math.abs((B.side ?? 0) - (A.side ?? 0));
      if (d < 2 && ds < 30 && (A.angle ?? 'eye') === (B.angle ?? 'eye'))
        fail('cut', 'shots.json', `${nameOf(A)} -> ${nameOf(B)}: a jump cut. The same subject (${sa}) in the same place changes only ${d} size step${d === 1 ? '' : 's'} (${A.to ?? A.from} -> ${B.from}), the side moves ${ds} degrees and the angle is the same. Change the size by 2+ steps, or the side by 30+ degrees, or the angle, or cut to a different subject`);
    }
    if (sameScene && peopleOf(A).length >= 2 && peopleOf(B).length >= 2 && A.side !== undefined && B.side !== undefined
      && Math.abs(A.side) >= 10 && Math.abs(B.side) >= 10 && Math.sign(A.side) !== Math.sign(B.side))
      fail('cut', 'shots.json', `${nameOf(A)} -> ${nameOf(B)}: crosses the line. Both frame ${peopleOf(B).join(' and ')} but the camera side flips (${A.side} -> ${B.side}), so the two swap screen sides across the cut. Keep the same sign of side inside one scene (or cut away between them)`);
  }
  for (let i = 2; i < shots.length; i++) {
    const [a, b, c] = [shots[i - 2], shots[i - 1], shots[i]];
    if (a.scene === b.scene && b.scene === c.scene && a.from === b.from && b.from === c.from && a.from === (a.to ?? a.from) && !waived('cut', c.name))
      fail('cut', 'shots.json', `${nameOf(a)}, ${nameOf(b)}, ${nameOf(c)}: three shots in a row start at ${a.from}. Vary the size (wide, medium, close) so each cut shows something new`);
    if (isInsert(a) && isInsert(b) && isInsert(c) && !waived('cut', c.name))
      fail('cut', 'shots.json', `${nameOf(a)}, ${nameOf(b)}, ${nameOf(c)}: three inserts in a row. Show the person or the place between them`);
  }
  shots.forEach((B, i) => {
    if (!isInsert(B) || waived('cut', B.name) || waived('cut_insert', B.name)) return;
    const my = spans.find(x => x.s === B); if (!my) return;
    const pts = subjectPts(B, my.a + 0.1); if (!pts.length) return;
    const pl = placeAt(my.a + 0.05), around = [shots[i - 1], shots[i + 1]].filter(Boolean).filter(n => sceneById[n.scene]?.place === pl);
    const near = around.some(n => { const sp = spans.find(x => x.s === n); if (!sp) return false;
      return [sp.a + 0.1, (sp.a + sp.b) / 2].some(t => subjectPts(n, t).some(([x, z]) => pts.some(([px, pz]) => Math.hypot(x - px, z - pz) <= 4.5))); });
    if (!near) fail('cut', 'shots.json', `${nameOf(B)}: an insert of ${subIds(B).join('+')} with no establishing shot. Neither the shot before nor the one after frames anything within 4.5 m of it in "${pl}", so the viewer is never shown where it is. Frame the object's surroundings in a neighbouring shot (or waive "cut_insert" with a reason)`);
  });

  // ---- emotion: a word that carries a feeling (references/emotion.json) needs that feeling on the face of every person the shot frames
  {
    const f = path.join(HERE, '../../references/emotion.json');
    const EM = fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : [];
    const done = new Set();
    words.forEach(([w, t]) => {
      const word = norm(w), groups = EM.filter(g => g.words.includes(word)); if (!groups.length || waived('emotion', word)) return;
      const on = shotAt(t); if (!on) return;
      const ok = new Set(groups.flatMap(g => g.ok));
      for (const who of peopleOf(on.s)) {
        const q = posAt(who, t); if (!q || q.pl !== placeAt(t)) continue;
        // any face key within 0.6 s before the word to 0.5 s after counts: the face leads the word a little
        const near = keysOf(who, 'faces').filter(k => k.t >= t - 0.6 && k.t <= t + 0.5).map(k => k.v), cur = faceAt(who, t);
        if (![cur, ...near].some(v => ok.has(v)) && !done.has(`${who}@${word}`)) { done.add(`${who}@${word}`);
          fail('emotion', 'acting.json', `the voice says "${word}" at ${fmt(t)} s (${groups.map(g => g.why).join('; ')}) but ${who}'s face is "${cur}". Put one of ${[...ok].join(', ')} on ${who}'s faces within 0.6 s before to 0.5 s after the word`); }
      }
    });
  }

  // ---- placement: where the people stand is part of the picture (right size, right distance, nobody inside a prop)
  //  * two people closer than 0.5 m (inside each other) or, when one shot frames both, farther than 4.0 m (not a conversation)
  //  * a person whose spot is inside a solid prop's footprint (a table, a furnace, a bin), unless that is the prop they stand at, look at or touch
  {
    const seen = new Set();
    const times = new Set();
    spans.forEach(sp => { times.add(sp.a + 0.1); times.add((sp.a + sp.b) / 2); times.add(sp.b - 0.1); });
    for (const t of [...times].sort((p, q) => p - q)) {
      const pl = placeAt(t), on = shotAt(t); if (!on) continue;
      const here = [...cast].map(w => ({ w, q: posAt(w, t) })).filter(x => x.q && x.q.pl === pl);
      for (let i = 0; i < here.length; i++) for (let j = i + 1; j < here.length; j++) {
        const d = Math.hypot(here[i].q.p[0] - here[j].q.p[0], here[i].q.p[1] - here[j].q.p[1]), k = `${here[i].w}/${here[j].w}`;
        const both = peopleOf(on.s).includes(here[i].w) && peopleOf(on.s).includes(here[j].w);
        if (d < 0.5 && !seen.has(k + 'n') && !waived('placement', k)) { seen.add(k + 'n'); fail('placement', 'acting.json', `${here[i].w} and ${here[j].w} stand ${d.toFixed(2)} m apart at ${fmt(t)} s: inside each other. Keep people 0.5 m or more apart`); }
        if (both && d > 4.0 && !seen.has(k + 'f') && !waived('placement', k)) { seen.add(k + 'f'); fail('placement', 'acting.json', `${on.s.name}: ${here[i].w} and ${here[j].w} are framed together but stand ${d.toFixed(1)} m apart at ${fmt(t)} s: not a conversation, and the frame has to be very wide. Bring them within 4 m`); }
      }
      for (const { w, q } of here) {
        const keep = new Set([gazeAt(w, t), ...arr(acting.filter(a => a.who === w).flatMap(a => arr(a.contacts))).filter(c => resolve(c.from) <= t + 0.3 && resolve(c.to) >= t - 0.3).map(c => c.object),
          keysOf(w, 'blocking').filter(b => b.t <= t).at(-1)?.v].filter(Boolean));
        for (const o of allObjs) {
          if (o.pid !== pl || keep.has(o.id)) continue;
          const r = footprint(o); if (r == null || o.p == null) continue;
          const d = Math.hypot(q.p[0] - o.p[0], q.p[1] - o.p[2]);
          if (d < r - 0.05 && !seen.has(`${w}/${o.id}`) && !waived('placement', o.id)) { seen.add(`${w}/${o.id}`);
            fail('placement', 'acting.json', `${w} stands at [${q.p.join(', ')}] at ${fmt(t)} s, ${d.toFixed(2)} m from the centre of "${o.id}" (${o.model}, footprint radius ${r.toFixed(2)} m): inside it. Move ${w} out or have ${w} look at / touch it`); }
        }
      }
    }
  }

  // ---- depth: a place used on screen has a far, a middle and a near layer (a flat set reads as a backdrop); an exterior has a horizon
  {
    const used = new Set(spans.map(sp => sceneById[sp.s.scene]?.place).filter(Boolean));
    for (const pid of used) {
      const pl = world[pid]; if (!pl || waived('depth', pid)) continue;
      const n = l => arr(pl.objects).filter(o => o.layer === l).length;
      const need = { bg: 3, mid: 4, fg: 2 }, miss = Object.entries(need).filter(([l, k]) => n(l) < k).map(([l, k]) => `${n(l)} ${l} (need ${k}+)`);
      if (miss.length) fail('depth', 'world.json', `place "${pid}": too few objects on the layers of the picture: ${miss.join(', ')}. Mark each object's layer (bg far, mid, fg near) so the camera always has depth to move through`);
      const outdoor = /garden|park|street|yard|harbou?r|field|beach|farm|road|exterior|square|market/i.test(`${pid} ${pl.kind ?? ''}`) && !/interior|room|kitchen|office|shop interior/i.test(`${pid}`);
      if (outdoor && !arr(pl.objects).some(o => o.kit === 'Land' || /hill|mountain|skyline|building|facade|tree|forest|sea|ocean/i.test(`${o.id} ${o.model ?? ''}`)))
        fail('depth', 'world.json', `place "${pid}" is outdoors but has no horizon object (kit Land, a hill, tree line, building or sea): the sky meets nothing`);
    }
  }

  // ---- beats: beats.json is the written storyboard (one beat per sentence, made BEFORE the plan files). The plan has to do what it says.
  if (!C.beats) {
    if (sentences.length) warn('beats', 'beats.json', `missing: write a beat for each of the ${sentences.length} sentences first (node tools/plan_beats.mjs --init <videoDir>)`);
  } else if (!waived('beats', 'all')) {
    const B = arr(C.beats), pad = (n) => `beat ${n}`;
    if (B.length !== sentences.length) fail('beats', 'beats.json', `${B.length} beats for ${sentences.length} sentences: exactly one beat per sentence`);
    B.forEach((b, n) => {
      const me = pad(n), s = sentences[n]; if (!s) return;
      const need = ['show', 'subjects', 'action', 'face', 'camera', 'link'];
      for (const k of need) if (b[k] === undefined || (typeof b[k] === 'string' && !b[k].trim())) fail('beats', 'beats.json', `${me}: "${k}" is missing`);
      if (!b.link || !LINKS.includes(b.link.kind) || !String(b.link.why ?? '').trim()) { fail('beats', 'beats.json', `${me}: link needs {kind: ${LINKS.join('|')}, why} (how this picture hands over to the next: match = same shape/colour/place, action = movement continues, eyeline = the look points to it, graphic, contrast, reveal, time, place)`); }
      const t0 = s[0], t1 = sentences[n + 1]?.[0] ?? C.length;
      const on = spans.filter(x => x.a < t1 - 0.05 && x.b > t0 + 0.05);
      if (!on.length) { fail('beats', 'beats.json', `${me} (${t0} s): no shot on screen in the sentence`); return; }
      const first = on[0];
      // every subject is framed by a shot of the sentence (by id in sub, or stands within 2.6 of what the shot frames)
      for (const id of arr(b.subjects)) {
        const framed = on.some(x => subIds(x.s).includes(id) || [x.a + 0.1, (x.a + x.b) / 2].some(t => {
          const o = objIn(placeAt(t), id), q = cast.has(id) ? posAt(id, t) : null, p = q ? q.p : o ? [o.p[0], o.p[2]] : null;
          return p && subjectPts(x.s, t).some(([px, pz]) => Math.hypot(px - p[0], pz - p[1]) <= 2.6); }));
        const exists = cast.has(id) || allObjs.some(o => o.id === id);
        if (!exists) fail('beats', 'beats.json', `${me}: subject "${id}" is not a character or an object of the world`);
        else if (!framed) fail('beats', 'beats.json', `${me} ("${String(s[1]).slice(0, 40)}"): subject "${id}" is not on screen during the sentence (${on.map(x => x.s.name).join(', ')} frame nothing within 2.6 m of it)`);
      }
      // the action is performed (a pose act by someone in the sentence), or "none"
      const acts = arr(b.action).filter(a => a !== 'none');
      for (const a of acts) {
        if (!ACTIONS.includes(a)) { fail('beats', 'beats.json', `${me}: action "${a}" is not an act (${ACTIONS.join(', ')}) or "none"`); continue; }
        const did = acting.some(r => arr(r.pose).some(([ref, v], k, L) => { const p0 = resolve(ref), p1 = k + 1 < L.length ? resolve(L[k + 1][0]) : 1e9; return v === a && p0 != null && p0 < t1 && p1 > t0; }));
        if (!did) fail('beats', 'beats.json', `${me}: action "${a}" is written but no pose "${a}" runs between ${fmt(t0)} and ${fmt(t1)} s`);
      }
      // the face is worn
      for (const f of arr(b.face).filter(f => f !== 'none')) {
        const ppl = arr(b.subjects).filter(id => cast.has(id));
        const worn = ppl.some(w => keysOf(w, 'faces').some(k => k.v === f && k.t >= t0 - 0.3 && k.t < t1) || (faceAt(w, t0) === f));
        if (ppl.length && !worn) fail('beats', 'beats.json', `${me}: face "${f}" is written but none of ${ppl.join(', ')} has it between ${fmt(t0)} and ${fmt(t1)} s`);
      }
      // the camera move matches (any shot of the sentence)
      if (b.camera && b.camera !== 'static' && !on.some(x => (x.s.move ?? '') === b.camera))
        fail('beats', 'beats.json', `${me}: camera "${b.camera}" is written but the shots of this sentence move: ${on.map(x => `${x.s.name}=${x.s.move ?? 'default'}`).join(', ')}`);
    });
    // the link kinds that can be checked: eyeline (the look points at the next shot's subject), match (same place) and action (a person acts through the cut)
    B.forEach((b, n) => {
      if (n + 1 >= B.length || !b.link) return;
      const t1 = sentences[n + 1]?.[0]; const A = shotAt(t1 - 0.05), Nx = shotAt(t1 + 0.05);
      if (!A || !Nx || A.s === Nx.s) return;
      if (b.link.kind === 'place' && A.s.scene !== Nx.s.scene && !sceneById[Nx.s.scene]) fail('beats', 'beats.json', `beat ${n}: link "place" but the next scene is unknown`);
      if (b.link.kind === 'match' && A.s.scene !== Nx.s.scene && !String(b.link.why).trim()) fail('beats', 'beats.json', `beat ${n}: link "match" across two places needs the matching shape or colour in why`);
      if (b.link.kind === 'action') {
        const mover = acting.some(r => arr(r.pose).some(([ref, v], k, L) => { const p0 = resolve(ref), p1 = k + 1 < L.length ? resolve(L[k + 1][0]) : 1e9; return !['idle', 'talk', 'present'].includes(v) && p0 != null && p0 < t1 - 0.2 && p1 > t1 + 0.2; }));
        if (!mover) fail('beats', 'beats.json', `beat ${n}: link "action" but no person is mid-action (a pose other than idle/talk/present) across the cut at ${fmt(t1)} s`);
      }
    });
  }
}
