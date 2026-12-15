// planctx.mjs: load a kit video's plan files once and answer the questions the direction tools ask
//   (what is on screen at time t, who stands where, what face / pose / gaze a person has, which objects are near the subject).
// Used by lib/direction.mjs (the lint rules) and tools/plan_beats.mjs (the BEATS.md sheet). It never writes anything.
import fs from 'node:fs';
import path from 'node:path';

export const arr = x => (Array.isArray(x) ? x : []);
export const norm = s => String(s).toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
export const SIZES = ['ECU', 'CU', 'MCU', 'MS', 'FS', 'WS', 'EWS'];
const EPS = 1e-6;

export function loadPlan(planDir, kitDir, wordsArg) {
  if (fs.existsSync(path.join(planDir, 'plan/story.json'))) planDir = path.join(planDir, 'plan');
  const rd = (n, d) => { try { return JSON.parse(fs.readFileSync(path.join(planDir, `${n}.json`), 'utf8')); } catch { return d; } };
  const story = rd('story', {}), world = rd('world', {}).places ?? {}, scenes = arr(rd('scenes', [])), acting = arr(rd('acting', [])), shots = arr(rd('shots', []));
  const beats = fs.existsSync(path.join(planDir, 'beats.json')) ? rd('beats', null) : null;
  const audio = path.join(planDir, '..', 'audio');
  const wf = wordsArg ?? [path.join(planDir, 'words.json'), path.join(audio, 'words.json')].find(p => fs.existsSync(p));
  const words = wf ? JSON.parse(fs.readFileSync(wf, 'utf8')) : [];
  const sf = path.join(audio, 'sentences.json');
  const sentences = fs.existsSync(sf) ? JSON.parse(fs.readFileSync(sf, 'utf8')) : [];
  // real sizes: PH_H (height m) and PH_EXT (x, y, z extents m) from the kit
  const phSrc = fs.readFileSync(path.join(kitDir, 'src/engine/set/ph_dims.ts'), 'utf8');
  const blk = (name) => { const i = phSrc.indexOf(`export const ${name}`); return i < 0 ? '' : phSrc.slice(i, phSrc.indexOf('};', i)); };
  const PH_V = Object.fromEntries([...blk('PH_H').matchAll(/^\s*['"]?([\w.-]+)['"]?\s*:\s*([\d.]+)/gm)].map(m => [m[1], +m[2]]));
  const PH_EXT = Object.fromEntries([...blk('PH_EXT').matchAll(/^\s*['"]?([\w.-]+)['"]?\s*:\s*\[([\d.,\s-]+)\]/gm)].map(m => [m[1], m[2].split(',').map(Number)]));
  const catFile = path.join(kitDir, 'assets/catalog.json');
  const CAT = fs.existsSync(catFile) ? JSON.parse(fs.readFileSync(catFile, 'utf8')) : [];

  const resolve = ref => {
    if (typeof ref === 'number') return ref;
    const [w, n] = String(ref).split('#');
    return words.filter(x => norm(x[0]) === norm(w))[(Number(n) || 1) - 1]?.[1] ?? null;
  };
  const sceneById = Object.fromEntries(scenes.map(s => [s.id, s]));
  const cuts = shots.map((s, i) => (i ? resolve(s.cut_word ?? s.start) : 0));
  const length = Math.max(Number(story.length) || 0, words.length ? words.at(-1)[2] : 0);
  const spans = shots.map((s, i) => ({ s, i, a: cuts[i], b: i + 1 < shots.length ? cuts[i + 1] : length })).filter(x => x.a != null && x.b != null);
  const shotAt = t => spans.find(x => x.a <= t + EPS && x.b > t + EPS);
  const placeAt = t => sceneById[shotAt(t)?.s.scene]?.place;
  const allObjs = Object.entries(world).flatMap(([pid, pl]) => arr(pl.objects).map(o => ({ ...o, pid })));
  const objIn = (pid, id) => allObjs.find(o => o.pid === pid && o.id === id);
  const cast = new Set(acting.map(a => a.who));
  const subIds = s => String(s.sub ?? '').split('+').filter(p => !p.startsWith('pos:')).map(p => p.replace(/^(who|arms|prop|hand):/, ''));
  const waived = (rule, key) => arr(story.waivers).some(w => w.kind === 'LINT' && w.rule === rule && norm(w.key) === norm(key));

  const keysOf = (who, k) => acting.filter(a => a.who === who).flatMap(a => arr(a[k]).map(([r, v]) => ({ t: resolve(r), v }))).filter(x => x.t != null).sort((p, q) => p.t - q.t);
  const last = (list, t) => list.filter(x => x.t <= t + EPS).at(-1);
  // position of a person at t: [x, z] and the place of the key (a person is drawn only while that place is on screen)
  const posAt = (who, t, depth = 0) => {
    const k = last(keysOf(who, 'blocking'), t); if (!k) return null;
    const pl = placeAt(k.t);
    if (Array.isArray(k.v)) return { p: [k.v[0], k.v[1]], pl };
    if (cast.has(k.v) && depth < 2) { const q = posAt(k.v, t, depth + 1); return q ? { p: q.p, pl } : null; }
    const o = objIn(pl, k.v); return o ? { p: [o.p[0], o.p[2]], pl } : null;
  };
  const faceAt = (who, t) => last(keysOf(who, 'faces'), t + 0.05)?.v ?? null;
  const poseAt = (who, t) => last(keysOf(who, 'pose'), t + 0.05)?.v ?? null;
  const gazeAt = (who, t) => last(keysOf(who, 'gaze'), t + 0.05)?.v ?? null;
  // the points a shot frames at t (people, objects, pos:)
  const subjectPts = (shot, t) => String(shot.sub ?? '').split('+').flatMap(tok => {
    if (tok.startsWith('pos:')) { const [x, , z] = tok.slice(4).split(',').map(Number); return [[x, z]]; }
    const id = tok.replace(/^(who|arms|prop|hand):/, '');
    if (cast.has(id)) { const q = posAt(id, t); return q && q.pl === placeAt(t) ? [q.p] : []; }
    const o = objIn(placeAt(t), id); return o ? [[o.p[0], o.p[2]]] : [];
  });
  // an object with a `vis` window, a Burst or a Fire is active only part of the time
  const active = (o, t) => {
    const near = [t - 0.3, t, t + 0.4];
    if (o.vis) return near.some(q => o.vis.some(([a, b]) => q >= a && q < b));
    if (o.kit === 'Burst') { const P = o.props ?? {}, at = P.at ?? 0; return near.some(q => { let age = q - at; if (age < 0) return false; if (P.every) age %= P.every; return age <= 1.8; }); }
    if (o.kit === 'Fire') { const on = o.props?.on; return !on || near.some(q => q >= on[0] && q < on[1]); }
    return true;
  };
  // footprint radius (m) of a placed model: half its smaller horizontal extent, scaled when h is set. Hero-scaled props are small: skipped (null).
  const footprint = o => {
    if (o.kind !== 'model' || !PH_EXT[o.model] || o.hero !== undefined || o.on) return null;
    const [ex, ey, ez] = PH_EXT[o.model], k = o.h && PH_V[o.model] ? o.h / PH_V[o.model] : 1;
    if (ey * k < 0.45) return null;                      // rugs, pits, plates, low clutter: you can step on or over them
    return 0.5 * Math.min(ex, ez) * k;
  };
  return { planDir, kitDir, story, world, scenes, acting, shots, beats, words, sentences, PH_V, PH_EXT, CAT, resolve, sceneById, cuts, spans, shotAt, placeAt, allObjs, objIn, cast, subIds, waived,
    keysOf, posAt, faceAt, poseAt, gazeAt, subjectPts, active, footprint, length };
}

export const fmt = t => (t == null ? '?' : t.toFixed(2));
