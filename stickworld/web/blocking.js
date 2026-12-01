// Blocking + continuity: the director's sheet. Every character in every shot must declare what each body part does.
// resolve(film, shotIndex) -> { cards: [{ name, spec, at }], issues: [...] }   (works in node and in the browser)
//
// film = {
//   cast:   { <name>: { outfit, hair: [fn, ...args], seed, mustache, ... } },      // identity: constant for the whole film
//   places: { <place>: { set: '<set module>', time: 'day|golden|dusk|night|dawn', weather: 'clear|snow|rain|fog', seats: { <id>: [x,z] } } },
//   shots: [{ id, place, words, time?, weather?, cut?: 'dissolve|cut|continuous',
//     props: { <item>: { holder?: <name>, hand?: 'L'|'R', at?: [x,z], state?: '...' } },
//     chars: { <name>: {
//       at: [x, z],                       // ground position in the set (metres)
//       stance: 'stand|walk|run|sit:<seat>|kneel|crouch|lie|jump',  // what the body rests on
//       action: '<ACTIONS key>',          // the verb the body performs (see char.js ACTIONS)
//       hands: { L: Role, R: Role },      // Role = 'free' | 'gesture' | 'hold:<item>' | 'touch:<target>' | 'rest:<where>'
//       gaze: '<name>|<item>|cam|work|away|[x,y,z]',   // who/what the head looks at ('work' = own hands)
//       emotion: '<EMOTIONS key>',
//       says?: true,                      // speaking in this shot (mouth open on its words, faces the listener)
//     } } }]
// }
import { ACTIONS, ITEMS, PROPS, EMOTIONS } from './char.js';
// Hands are the character's OWN left/right. Cards face the viewer, so own-L shows on the picture's RIGHT.
export const SIDE = { L: 'own left = picture-right', R: 'own right = picture-left' };
export const TWO_HANDED = new Set(['box', 'book', 'shovel']);
const NEEDS = { plant: ['sapling'], dig: ['shovel', 'spade'], hammer: ['hammer'], read: ['book', 'paper'], drink: ['cup'], carry: ['box', 'bag'] };
const GROUND_WORK = new Set(['plant', 'dig', 'pickup']);

export function resolve(film, i) {
  const shot = film.shots[i], prev = film.shots[i - 1], next = film.shots[i + 1], issues = [];
  const place = film.places[shot.place] || (issues.push(`shot ${shot.id}: unknown place ${shot.place}`), {});
  const props = shot.props || {}, cards = [];
  const err = (m) => issues.push(`shot ${shot.id}: ${m}`);
  for (const [name, c] of Object.entries(shot.chars || {})) {
    const who = film.cast[name]; if (!who) { err(`${name} is not in the cast`); continue; }
    for (const k of ['at', 'stance', 'action', 'hands', 'gaze', 'emotion']) if (c[k] === undefined) err(`${name}: missing ${k}`);
    if (!c.hands) continue;
    // hands: every hand declared; held items exist, are assigned to this hand, two-handed items use both
    const hold = {};
    for (const h of ['L', 'R']) {
      const role = c.hands[h]; if (!role) { err(`${name}: hand ${h} (${SIDE[h]}) has no role`); continue; }
      const [kind, arg] = role.split(':');
      if (!['free', 'gesture', 'wave', 'point', 'work', 'hold', 'write', 'touch', 'rest'].includes(kind)) err(`${name}: hand ${h} (${SIDE[h]}) role '${role}' unknown`);
      if (kind === 'hold') { const p = props[arg]; if (!p) err(`${name}: holds '${arg}' but the shot has no such prop`);
        else if (p.holder !== name) err(`${name}: holds '${arg}' but its holder is ${p.holder}`); hold[h] = arg; }
      if ((kind === 'hold' || kind === 'write') && !ITEMS[arg] && !PROPS[arg]) err(`${name}: '${arg}' is not in the item library (add it to ITEMS/PROPS in char.js with grips)`);
      if (kind === 'write') { const other = c.hands[h === 'L' ? 'R' : 'L'] || '', onSurface = (c.objects || []).some(o => o.item === arg && ['table', 'lap', 'ground'].includes(o.at));
        if (other !== `hold:${arg}` && !onSurface) err(`${name}: writes on '${arg}' but the other hand doesn't hold it and it isn't on a table/lap`); }
      if (kind === 'touch' && !(arg in props) && !(arg in (shot.chars || {})) && arg !== 'ground') err(`${name}: hand ${h} (${SIDE[h]}) touches unknown '${arg}'`);
    }
    for (const it of Object.values(hold)) if (TWO_HANDED.has(it) && !(hold.L === it && hold.R === it) && c.action !== 'dig' && c.action !== 'holdLow') err(`${name}: '${it}' is two-handed (or say why not)`);
    for (const [it, p] of Object.entries(props)) if (p.holder === name && !Object.values(hold).includes(it)) err(`${name}: is the holder of '${it}' but no hand holds it`);
    // a verb the engine doesn't know must be thought through: body, tool, contact, effect (SCENE_LOGIC §1)
    if (!ACTIONS[c.action]) { const t = c.task || {}; const miss = ['body', 'tool', 'contact', 'effect'].filter(k => !t[k]);
      if (miss.length) err(`${name}: unknown verb '${c.action}': declare task.${miss.join(', task.')} and give pose.hands/lean/feet that do it`); }
    // action needs a tool; ground work needs the hands at the ground
    if (NEEDS[c.action] && !NEEDS[c.action].some(t => Object.values(hold).includes(t) || props[t])) err(`${name}: '${c.action}' needs one of ${NEEDS[c.action]}`);
    if (GROUND_WORK.has(c.action) && c.gaze !== 'work') err(`${name}: works at the ground, so gaze must be 'work'`);
    // stance: seats exist; stance and action agree
    const [st, seat] = c.stance.split(':');
    if (st === 'sit' && !(place.seats || {})[seat]) err(`${name}: sits on '${seat}' but the place has no such seat`);
    if (st === 'sit' && !c.action.startsWith('sit')) err(`${name}: stance sit but action '${c.action}'`);
    if (st === 'lie' && !['lie', 'sleep', 'fall'].includes(c.action)) err(`${name}: stance lie but action '${c.action}'`);
    // gaze target exists; facing follows the gaze (screen sign from x, the camera-space check happens in the renderer)
    let face = c.face;
    const tgt = shot.chars?.[c.gaze]?.at || props[c.gaze]?.at || (Array.isArray(c.gaze) ? [c.gaze[0], c.gaze[2]] : null);
    if (!['cam', 'work', 'away'].includes(c.gaze) && !Array.isArray(c.gaze) && !tgt) err(`${name}: gaze target '${c.gaze}' not in the shot`);
    if (face === undefined) face = tgt ? Math.sign(tgt[0] - c.at[0]) || 1 : 1;      // world +x; renderer flips for camera side
    if (c.says && (c.gaze === 'away')) err(`${name}: speaks but looks away from everyone`);
    // expression vs speech: only speakers move their mouth; an open mouth on a listener must be a reaction (shock/fear)
    const mouth = EMOTIONS[c.emotion]?.mouth;
    if (c.emotion && !EMOTIONS[c.emotion]) err(`${name}: emotion '${c.emotion}' unknown (EMOTIONS keys: ${Object.keys(EMOTIONS).join(', ')})`);
    if (!c.says && ['talk'].includes(c.emotion)) err(`${name}: emotion 'talk' but says is not set (who is speaking?)`);
    if (!c.says && mouth === 'open' && !['angry'].includes(c.emotion)) err(`${name}: mouth open while not speaking`);
    if (c.says && ['sleepy'].includes(c.emotion)) err(`${name}: speaks while asleep`);
    // clothing vs weather / scale sanity
    const garment = who.outfit?.garment || 'shirt', wx = shot.weather || place.weather;
    if (['snow', 'rain'].includes(wx) && ['tee', 'vest', 'overalls'].includes(garment) && place.indoors !== true) err(`${name}: wears '${garment}' outdoors in ${wx} (give a coat/sweater or mark the place indoors)`);
    if (who.height && (who.height < 0.5 || who.height > 1.3)) err(`${name}: height ${who.height} is outside 0.5-1.3 (1 = adult 1.75 m)`);
    // continuity with the previous shot in the same place
    if (prev && prev.place === shot.place && prev.chars?.[name] && shot.cut !== 'dissolve') {
      const p = prev.chars[name], d = Math.hypot(p.at[0] - c.at[0], p.at[1] - c.at[1]);
      if (d > 1.2 && !['walk', 'run'].includes(p.stance) && !['walk', 'run'].includes(c.stance)) err(`${name}: jumped ${d.toFixed(1)} m since the last shot without walking (add a walk or a dissolve)`);
      for (const [it, pp] of Object.entries(prev.props || {})) if (pp.holder === name && props[it] && props[it].holder !== name && !['give', 'put', 'drop'].some(v => (p.action + c.action).includes(v)))
        err(`${name}: had '${it}' last shot, now ${props[it].holder || 'nobody'} has it, with no hand-off`);
      if ((prev.time || place.time) !== (shot.time || place.time) && shot.cut !== 'dissolve') err(`time changed inside a place without a dissolve`);
    }
    // look ahead: an item needed in the next shot must already be in hand or visibly picked up now
    if (next && next.place === shot.place) for (const [it, np] of Object.entries(next.props || {}))
      if (np.holder === name && !(props[it]?.holder === name) && c.action !== 'pickup') err(`${name}: holds '${it}' next shot but neither holds nor picks it up now`);
    // build the renderer spec
    const handIdx = (h) => (h === 'R') === (face > 0) ? 1 : 0;                         // front hand = index 1 when facing right
    // hand roles go straight to the drawer: R = screen-left hand, L = screen-right (cards face the camera)
    const spec = Object.assign({}, who, { action: c.action, emotion: c.emotion, face, seed: name,
      hands: Object.fromEntries(Object.entries(c.hands).map(([h, r]) => [h, r.startsWith('touch') ? 'work' : r])), objects: c.objects, pose: c.pose });
    if (!ACTIONS[c.action]) spec.action = 'stand';   // unknown verbs are built from pose + roles + objects
    if (c.gaze === 'cam') spec.pose = Object.assign({}, spec.pose, { gaze: [0, 0] });
    if (c.says && spec.emotion === 'neutral') spec.emotion = 'talk';
    cards.push({ name, spec, at: c.at, gaze: c.gaze, face, holdLR: hold, yaw: c.facing !== undefined ? c.facing * Math.PI / 180 : undefined,
      summary: `${name}: L [${SIDE.L}] ${c.hands.L} | R [${SIDE.R}] ${c.hands.R} | gaze ${c.gaze} | ${c.action}/${c.emotion}` });
  }
  for (const [it, p] of Object.entries(props)) if (p.holder && !shot.chars?.[p.holder]) err(`prop '${it}' held by ${p.holder} who is not in the shot`);
  return { cards, issues, place };
}

// CLI: node web/blocking.js film.json  -> prints every issue of every shot (exit 1 if any)
if (typeof process !== 'undefined' && process.argv?.[1]?.endsWith('blocking.js')) {
  const fs = await import('node:fs'); const film = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  let n = 0; film.shots.forEach((sh, i) => { const r = resolve(film, i); console.log(`shot ${sh.id}`); for (const c of r.cards) console.log('  ' + c.summary); for (const m of r.issues) { console.log('  ISSUE ' + m); n++; } });
  console.log(n ? `${n} blocking issue(s)` : 'blocking OK'); process.exit(n ? 1 : 0);
}
