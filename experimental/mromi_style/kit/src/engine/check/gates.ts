// ENGINE GATES: a version may only be rendered / sent when every gate is 0 (or explicitly waived by the story with a reason).
//   npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/gates.ts        (render.command runs it first)
// Gates
//   LOGIC     people through people / cars / buildings / meters / tables (check_logic: PP PCAR CC PS PM PT)
//   FLOOR     a standing person, cart or car not on the floor (sunk or floating); a carried basket below the floor
//   CAMIN     camera inside set geometry, a car or a cart, or under the floor (check_framing)
//   CAMFACE   camera closer than 0.5 m to any character's head that is in view (camera inside / grazing a face)
//   CROP      the subject's face cut by the frame (unless the setup is marked ecu)
//   OCCL      the subject hidden behind set geometry / a car / a person for >= 5 frames
//   FGBLOCK   a non-subject in the foreground covering the subject
//   SEAT      seated with no measured seat under the hips / hips not on the seat top / feet off the floor (check_body)
//   CONTACT   a grab where the hand misses the prop's grab point by > 4 cm (check_body)
//   SUPPORT   an object above the floor not resting on the object it names (check_set)
//   CARRY     a carried object not on the carrier's hands (check_set)
//   CAMROOM   the camera of an interior shot outside the room's floor (check_set)
//   NOUNVIS   a story noun the voice names is on screen, in the frame and big enough as it is said (check_set)
//   ROLEVIS   a story.json role (mother, neighbour) is seen on screen, not hidden behind another person, as the voice says the word (check_set)
//   SETBLOCK  a wall, counter or other set object between the camera and an on-screen face (check_set)
//   DRESS     a shot showing < 6 dressing objects or > 35 % of one wall material; < 40 % of shots with a foreground object (check_dress)
//   DIRECT    camera direction: MOTIVE VARIETY MOTIVATED LANDING STILL LENGTH (check_direction). MOTIVATED replaces ONEMOVE (renamed: a move
//             needs a cause, not just one direction); VARIETY now compares the measured picture (size, centre, azimuth), not plan fields
//   THIRDS    single CU / MCU / MS: eyes not on a vertical third (shots.json `symmetry: true` exempts)  (check_framing)
//   HEADROOM  single MCU / MS: head-top gap outside 5-12 % of the frame height (check_framing; was a soft warning)
//   LEADROOM  single head turned: space in front of the face < 1.5x the space behind (check_framing)
//   PACE      words per second outside 3.3-3.9 (check_reference; references 3.4-3.8)
//   LONGTAKE  a story of 25 s+ with no travelling take of 5 s+ (check_reference)
//   HEADFILL  single / two-shot MS-FS with the head outside 15-25 % of the frame width (check_reference)
//   PROPSCALE an insert's hand/table prop not 0.8-1.2 head heights tall: set `hero` on it (check_reference, engine/set/hero.ts)
// Soft warnings (printed, never block): HOLD (a story noun leaves the picture before its word ends + 0.3 s), EDGE, OFFC, SIZE, HANDS, FEET, COVER, CAPT, SIGN, MISS, SCREENDIR, RHYTHM, SHOTLEN, MOVING, MEDIAN
import * as THREE from 'three';
import {TOTAL} from '../core/clock';
import {stage, velocities} from '../core/staging';
import {camAt, applyCam, oldF, charPts, ASPECT} from '../camera/camera';
import {check} from './check_framing';
import {logic} from './check_logic';
import {body} from './check_body';
import {direction} from './check_direction';
import {cards} from './check_cards';
import {setChecks} from './check_set';
import {dress} from './check_dress';
import {reference} from './check_reference';
import {GATE_WAIVERS} from '@story/solids';

const HARD = ['LOGIC', 'FLOOR', 'CAMIN', 'CAMFACE', 'CROP', 'OCCL', 'FGBLOCK', 'SEAT', 'CONTACT', 'DIRECT', 'CARD', 'SUPPORT', 'CARRY', 'SETBLOCK', 'CAMROOM', 'NOUNVIS', 'ROLEVIS', 'DRESS', 'THIRDS', 'HEADROOM', 'LEADROOM', 'PACE', 'LONGTAKE', 'HEADFILL', 'PROPSCALE'];
type G = {kind: string; key: string; f: number; msg: string};
const out: G[] = [];

// ---- LOGIC ----
for (const i of logic()) out.push({kind: 'LOGIC', key: i.shot, f: i.f, msg: i.msg});

for (const i of body()) out.push(i);
for (const i of direction()) out.push(i);
for (const i of cards()) out.push(i);
for (const i of setChecks()) out.push(i);
for (const i of dress()) out.push(i);
for (const i of reference()) out.push(i);

// ---- FLOOR + CAMFACE (every real frame) ----
const cam = new THREE.PerspectiveCamera(40, ASPECT, 0.05, 80);
for (let fr = 0; fr < TOTAL; fr++) {
  const rt = fr / 30, f = oldF(rt), st = stage(f), vel = velocities(f, st), c = camAt(rt); applyCam(cam, c);
  st.people.forEach((p, i) => {
    if (!p.inCar && !p.sit && Math.abs(p.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `${p.who} ${p.p[1] > 0 ? 'floating' : 'sunk'} y=${p.p[1].toFixed(2)}`});
    if (p.bg && Math.abs(p.p[0] - c.p.x) > 32) return;
    const q = charPts(p, f, c.p, vel[i]);
    if (q.basket && q.basket.y < -0.04) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `${p.who} basket sinks into the floor (bottom y=${q.basket.y.toFixed(2)})`});   // q.basket = basket bottom; <= 4 cm graze is invisible
    const d = q.head.distanceTo(c.p), n = q.head.clone().project(cam);
    if (d < 0.5 && n.z < 1 && Math.abs(n.x) < 1.3 && Math.abs(n.y) < 1.3) out.push({kind: 'CAMFACE', key: c.key, f: fr, msg: `camera ${d.toFixed(2)} m from ${p.who}'s head`});
  });
  st.carts.forEach((k, j) => { if (Math.abs(k.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `cart ${j} y=${k.p[1].toFixed(2)}`}); });
  st.cars.forEach((k, j) => { if (Math.abs(k.p[1]) > 0.02) out.push({kind: 'FLOOR', key: c.key, f: fr, msg: `car ${j} y=${k.p[1].toFixed(2)}`}); });
}

// ---- framing (every 2nd real frame) ----
for (const i of check(2, 0, TOTAL)) out.push({kind: i.kind, key: i.key, f: i.f, msg: i.msg});

// ---- report ----
// a waiver names a shot (or '*' for every shot), a gate kind, and optionally one rule inside it (e.g. 'LENGTH' of DIRECT)
const waived = (g: G) => (GATE_WAIVERS as {key: string; kind: string; rule?: string}[]).some((w) => (w.key === g.key || w.key === '*') && w.kind === g.kind && (!w.rule || g.msg.includes(w.rule + ' ')));
const groups = new Map<string, G[]>();
for (const g of out) { const k = `${g.kind} ${g.key}${g.kind === 'DIRECT' ? ' ' + (g.msg.match(/([A-Z]{4,}) -/)?.[1] ?? '') : ''}${HARD.includes(g.kind) && waived(g) ? ' ' : ''}`;   /* waived items group apart (a waiver may cover one rule only) */ if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(g); }
let hard = 0, soft = 0, wv = 0;
const lines: string[] = [];
for (const [k, l] of groups) {
  const g = l[0], isHard = HARD.includes(g.kind), w = isHard && waived(g);
  if (isHard && !w) hard += l.length; else if (w) wv += l.length; else soft += l.length;
  lines.push(`${isHard ? (w ? 'WAIVED' : 'FAIL  ') : 'warn  '} ${k.padEnd(22)} x${String(l.length).padStart(3)}  f${l[0].f}-${l[l.length - 1].f}  ${g.msg}`);
}
lines.sort();
console.log(lines.join('\n'));
console.log(`\nGATES: ${hard === 0 ? 'PASS' : 'FAIL'}  hard=${hard}  waived=${wv}  warnings=${soft}`);
process.exit(hard === 0 ? 0 : 1);
