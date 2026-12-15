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

// ---------------------------------------------------------------------------------------------------------------------------------------------------
// Rules added after the first viewer panel (scroll test) of 25_toaster: five blind viewers all swiped at 7-8 s and named the same faults.
//  roles   : "mother's garden" then "his neighbour said" over the SAME woman: nobody could tell who she was. A relation word needs its own character, on screen near the word.
//  numbers : "four pounds", "four hundred parts" read aloud over bare props: no viewer saw a price. A spoken amount needs lettering on screen (a Sign or a card).
//  empty   : seven seconds with no person on screen read as a dead game level. No run of shots without a person longer than 4.5 s.
//  join    : a dissolve between two pictures of one place shows as a ghost double (warning only: the references use short dissolves).
export function viewerRules(C, fail, warn) {
  const { story, words, spans, shots, sceneById, cast, subIds, subjectPts, posAt, placeAt, allObjs, shotAt, waived, active } = C;
  const rf = path.join(HERE, '../../references/roles.json');
  const ROLES = fs.existsSync(rf) ? JSON.parse(fs.readFileSync(rf, 'utf8')) : {};
  const roleOf = w => Object.entries(ROLES).find(([, list]) => list.includes(norm(w).replace(/'s$/, '').replace(/’s$/, '')) || list.includes(norm(w)))?.[0];

  // ---- roles
  const roles = story.roles ?? {}, said = new Map();
  words.forEach(([w, t]) => { const r = roleOf(w); if (r && !said.has(r)) said.set(r, t); });
  const byRole = {};
  for (const [who, r] of Object.entries(roles)) {
    if (!cast.has(who)) fail('roles', 'story.json', `roles: "${who}" is not a character of acting.json`);
    (byRole[r] ??= []).push(who);
  }
  for (const [r, ids] of Object.entries(byRole)) if (ids.length > 1) fail('roles', 'story.json', `roles: ${ids.join(' and ')} are both the "${r}": one character per relation`);
  for (const [r, t] of said) {
    if (waived('roles', r)) continue;
    const who = byRole[r]?.[0];
    if (!who) { fail('roles', 'story.json', `the voice says "${r}" at ${fmt(t)} s but story.json roles has no character for it: add "roles": {"<character>": "${r}"} (a different character for each relation: the first viewer panel could not tell a mother from a neighbour)`); continue; }
    // the character is framed as the word is said (0.4 s before to 0.8 s after: a viewer cannot place a face seen a second later)
    const framed = [t - 0.4, t, t + 0.4, t + 0.8].some(q => { const on = shotAt(q); if (!on) return false;
      if (subIds(on.s).includes(who)) { const p = posAt(who, q); return !!p && p.pl === placeAt(q); }
      const p = posAt(who, q); return !!p && p.pl === placeAt(q) && subjectPts(on.s, q).some(([x, z]) => Math.hypot(x - p.p[0], z - p.p[1]) <= 2.6); });
    if (!framed) fail('roles', 'story.json', `the voice says "${r}" at ${fmt(t)} s but "${who}" (the ${r}) is not on screen from 0.4 s before to 0.8 s after it: show them, or the viewer cannot tell who the ${r} is`);
  }
  // the character who is a relation must not be reused for another relation a few seconds later (two words, one face): covered by 'one character per relation'.

  // ---- numbers: a spoken amount needs lettering on screen
  const NUM = new Set('two three four five six seven eight nine ten eleven twelve twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million billion'.split(' '));
  const UNIT = new Set('pounds pound dollars dollar euros euro cents percent parts pieces materials items miles kilos tonnes years'.split(' '));
  const numWord = w => NUM.has(norm(w)) || /^\d/.test(norm(w));
  const UNITS = {one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16, seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60, seventy: 70, eighty: 80, ninety: 90};
  // 'four hundred' -> 400, 'one thousand' -> 1000, 'twenty five' -> 25, 'over one thousand' -> 1000
  const valueOf = ws => { let total = 0, cur = 0; for (const w of ws.map(norm)) { if (/^\d+$/.test(w)) cur += +w; else if (w in UNITS) cur += UNITS[w]; else if (w === 'hundred') cur = (cur || 1) * 100; else if (w === 'thousand') { total += (cur || 1) * 1000; cur = 0; } else if (w === 'million') { total += (cur || 1) * 1e6; cur = 0; } } return total + cur; };
  const signHas = (o, v) => { const txt = String(o.props?.text ?? '').toLowerCase().replace(/,/g, ''); return (txt.match(/\d+/g) ?? []).some(d => +d === v) || new RegExp(`\\b${Object.entries(UNITS).find(([, n]) => n === v)?.[0] ?? '@@'}\\b`).test(txt); };
  const shown = (o, t, v) => o.kit === 'Sign' && signHas(o, v) && active(o, t);
  const doneN = new Set();
  words.forEach(([w, t], i) => {
    if (!numWord(w)) return;
    let j = i; while (j + 1 < words.length && numWord(words[j + 1][0])) j++;
    const unit = norm(words[j + 1]?.[0] ?? ''), tail = norm(words[j][0]);
    if (!(UNIT.has(unit) || tail === 'thousand' || tail === 'million' || tail === 'billion') || waived('numbers', unit || tail) || waived('numbers', String(fmt(t)))) return;
    const k = `${unit}@${Math.round(t)}`; if (doneN.has(k)) return; doneN.add(k);
    const on = shotAt(t); if (!on) return;
    const pts = subjectPts(on.s, t), pid = placeAt(t), ids = subIds(on.s);
    const val = valueOf(words.slice(i, j + 1).map(x => x[0])), ok = allObjs.some(o => o.pid === pid && shown(o, t, val) && (ids.includes(o.id) || pts.some(([x, z]) => Math.hypot(x - o.p[0], z - o.p[2]) <= 2.6)));
    if (!ok) fail('numbers', 'world.json', `the voice says "${words.slice(i, j + 2).map(x => x[0]).join(' ')}" at ${fmt(t)} s over shot ${on.s.name} with no lettering to read (a Sign showing ${val}): put a Sign (kit Sign, text with the number ${val}) within 2.6 m of the subject, visible then (the first viewer panel saw no price)`);
    if (j > i) { /* skip the rest of this number phrase */ }
  });

  // ---- empty: runs of shots with no person
  {
    let run = null; const out = [];
    for (const sp of spans) {
      const has = subIds(sp.s).some(id => cast.has(id));
      if (has) { if (run) out.push(run); run = null; } else if (!run) run = { a: sp.a, b: sp.b, names: [sp.s.name] }; else { run.b = sp.b; run.names.push(sp.s.name); }
    }
    if (run) out.push(run);
    for (const r of out) if (r.b - r.a > 4.5 && !waived('empty', r.names[0])) fail('empty', 'shots.json', `${r.names.join(', ')} (${fmt(r.a)}-${fmt(r.b)} s, ${(r.b - r.a).toFixed(1)} s) show no person: more than 4.5 s of props reads as a dead level. Put a person in frame, or cut back to one`);
  }

  // ---- join: a dissolve inside one place ghosts
  shots.forEach((s, i) => { if (!i) return; const eff = s.transition ?? story.joins ?? 'dissolve4';
    if (eff === 'dissolve4' && shots[i - 1].scene === s.scene && !waived('join', s.name)) warn('join', 'shots.json', `${shots[i - 1].name} -> ${s.name}: a dissolve inside "${s.scene}" shows a ghost double of two compositions. Use transition "cut" (a dissolve is for a change of place or time)`); });
}
