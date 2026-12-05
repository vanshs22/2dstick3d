// Stickman character system v2 (our own): skeleton + IK + reach solver + action library + layered outfits + emotions.
// Look matched to the references' close-ups: wide ellipse head (w/h ~1.1) with a warm shadow crescent and a brushy dark
// outline heavier at the bottom; bean torso that tilts with the pose; painted clothes (pattern, folds, shadow side, rim
// light, collar shadow); smooth noodle limbs ~0.13 head radius thick; round hands; shoe feet.
// Canvas 800x1000, ground y=GROUND, feet centred on x=400. facing f=+1 means the character faces screen-right.
// Authoring: drawStick({ outfit, hair, emotion, action, ... }). Everything is optional; see SPEC at the bottom.
export const INK = '#21171b';
export const CW = 800, CH = 1000, GROUND = 976;
const SS = new URLSearchParams(location.search).get('fast') ? 1 : 2;   // card supersampling: drawn in 800x1000 logical px onto a 2x canvas (sharp at close-ups)

const V = (x, y) => ({ x, y }), add = (a, b) => V(a.x + b.x, a.y + b.y), sub = (a, b) => V(a.x - b.x, a.y - b.y), mul = (a, k) => V(a.x * k, a.y * k);
const rot = (v, a) => V(v.x * Math.cos(a) - v.y * Math.sin(a), v.x * Math.sin(a) + v.y * Math.cos(a));
const len = (v) => Math.hypot(v.x, v.y), clamp = (x, a, b) => Math.max(a, Math.min(b, x));

// two-bone IK. bend=+1/-1 chooses the side of the middle joint.
export function ik(S, T, a, b, bend) {
  const d0 = sub(T, S), d = clamp(len(d0), Math.abs(a - b) + 1, a + b - 0.5), u = mul(d0, 1 / (len(d0) || 1));
  const ang = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  return { E: add(S, mul(rot(u, bend * ang), a)), T: add(S, mul(u, d)), reached: len(d0) <= a + b - 0.5 };
}

// ---------------- body proportions (scale with headR) ----------------
function body(r) { return { r, rx: r * 1.08, ry: r * 0.97, limb: r * 0.18, torso: r * 2.3, tw: r * 1.58, thigh: r * 1.28, shin: r * 1.32, upper: r * 1.15, fore: r * 1.12 }; }

// ---------------- actions: semantic verbs -> pose goals, props, gaze, emotion, fx ----------------
// Hand targets are in canvas px relative to the feet centre (x right, y up from the ground; f = facing).
// Use 'ground' style targets (y ~ 0..40) for anything done at the ground: the reach solver bends/crouches the body for you.
export const LANDMARKS = ['side', 'hang', 'hip', 'belly', 'chest', 'cross', 'shaft', 'front', 'reach', 'point', 'present', 'shoulderUp', 'lap', 'overhead', 'wave', 'chin', 'mouth', 'forehead', 'ear', 'cheek'];
const HEADMARKS = ['chin', 'mouth', 'forehead', 'ear', 'cheek'];
export const ACTIONS = {
  stand:    (f) => ({ hands: ['side', 'side'] }),
  idle:     (f) => ({ hands: ['side', 'hip'], lean: 0.02 * f }),
  talk:     (f) => ({ hands: ['side', 'front'], emotion: 'talk', lean: 0.04 * f, headTilt: 0.06 * f, front: 'gesture' }),
  argue:    (f) => ({ hands: ['hip', 'reach'], lean: 0.08 * f, emotion: 'angry', shapes: ['fist', 'open'] }),
  point:    (f) => ({ hands: ['side', 'point'], lean: 0.05 * f, gaze: [f, 0.2], front: 'point' }),
  wave:     (f) => ({ hands: ['side', 'wave'], emotion: 'happy', lean: -0.03 * f, front: 'wave' }),
  shrug:    (f) => ({ hands: ['shoulderUp', 'shoulderUp'], emotion: 'confused', shapes: ['open', 'open'] }),
  hips:     (f) => ({ hands: ['hip', 'hip'], bendArms: -1, emotion: 'smug' }),
  crossed:  (f) => ({ hands: ['cross', 'cross'], emotion: 'smug' }),
  think:    (f) => ({ hands: ['belly', 'chin'], emotion: 'thinking', gaze: [0.4, 0.6] }),
  facepalm: (f) => ({ hands: ['side', 'forehead'], emotion: 'annoyed', shapes: ['fist', 'open'] }),
  hold:     (f) => ({ hands: ['side', 'front'] }),
  holdLow:  (f) => ({ hands: ['side', 'hang'] }),
  holdUp:   (f) => ({ hands: ['side', 'present'], gaze: [f * 0.6, 0.5] }),
  read:     (f) => ({ hands: ['chest', 'chest'], gaze: [f * 0.6, -0.4], headDown: 0.12 }),
  drink:    (f) => ({ hands: ['side', 'mouth'], gaze: [0, 0.2] }),
  carry:    (f) => ({ hands: ['chest', 'chest'], lean: -0.06 * f }),
  push:     (f) => ({ hands: ['reach', 'reach'], lean: 0.32 * f, feet: [-110 * f, 40 * f], emotion: 'strain', shapes: ['open', 'open'] }),
  pull:     (f) => ({ hands: ['front', 'reach'], lean: -0.25 * f, feet: [-20 * f, 110 * f], emotion: 'strain' }),
  hammer:   (f) => ({ hands: ['reach', 'present'], lean: 0.12 * f, gaze: [f * 0.6, -0.5], emotion: 'focused' }),
  dig:      (f) => ({ hands: [[120, 380], [150, 250]], lean: 0.3 * f, feet: [-90 * f, 60 * f], gaze: [f * 0.5, -0.8], emotion: 'focused', fx: ['dust'] }),
  // planting / working at the ground: hands to a spot in front of the feet. The reach solver bends the torso and knees.
  plant:    (f) => ({ hands: [[110, 60], [160, 62]], feet: [-95 * f, 50 * f], gaze: [f * 0.4, -1], emotion: 'focused', fx: ['dust'], ground: true }),
  pickup:   (f) => ({ hands: [[95, 30], [140, 32]], feet: [-70 * f, 70 * f], gaze: [f * 0.4, -1], ground: true, maxLean: 0.5, maxDrop: 260 }),   // real squat: back fairly upright, hips sink, knees forward
  kneel:    (f) => ({ kneel: true, hands: [[150, 160], [200, 170]], gaze: [f * 0.4, -0.8] }),
  crouch:   (f) => ({ drop: 170, hands: [[120, 210], [190, 200]], feet: [-70, 70] }),
  sit:      (f) => ({ sit: 150, hands: [[90, 215], [150, 220]] }),
  sitLaugh: (f) => ({ sit: 150, hands: ['belly', 'belly'], lean: -0.08 * f, headTilt: -0.12 * f, emotion: 'laugh' }),   // laughing at the table: leans back, holds the belly                  // seat height = knee height (~0.45 m)
  sitFloor: (f) => ({ sit: 40, hands: [[-150, 60], [150, 200]] }),
  // WALK: t = cycles walked (distance / stride, stride = 0.588 m x card scale). The STANCE foot moves backward at a CONSTANT speed equal to the
  // body's speed (linear sweep), so planted feet do not slide on the ground; the swing foot lifts and moves forward with an ease. Arms counter-swing.
  walk:     (f, t = 0) => {
    const foot = (x) => { x = ((x % 1) + 1) % 1; if (x < 0.5) return [70 - 280 * x, 0]; const u = (x - 0.5) * 2, e = 0.5 - 0.5 * Math.cos(Math.PI * u); return [-70 + 140 * e, Math.sin(Math.PI * u) * 34]; };
    const [a, la] = foot(t), [b, lb] = foot(t + 0.5), s = Math.sin(t * Math.PI * 2);
    return { feet: [a, b], footLift: [la, lb], hands: [[-s * 90 - 30, 350], [s * 90 + 30, 350]],   /* authored facing right: drawStick mirrors by f (multiplying here too flipped the sweep for left-facing walkers) */ bob: Math.abs(Math.cos(t * Math.PI * 2)) * 10, lean: 0.06 * f }; },
  run:      (f, t = 0) => { const s = Math.sin(t * Math.PI * 2); return { feet: [s * 120, -s * 120], footLift: [Math.max(0, -s) * 90, Math.max(0, s) * 90], hands: [[-s * 150 - 60, 300], [s * 150 + 60, 300]], lean: 0.25 * f, drop: 30, emotion: 'strain' }; },
  jump:     (f) => ({ air: 160, hands: ['overhead', 'overhead'], emotion: 'happy', shapes: ['open', 'open'] }),
  fall:     (f) => ({ lean: -0.9 * f, drop: 120, hands: [[-260, 520], [260, 600]], emotion: 'shocked', fx: ['impact'] }),
  lie:      (f) => ({ lie: true, hands: [[-150, 330], [150, 330]], emotion: 'sleepy' }),
  sleep:    (f) => ({ lie: true, hands: [[-150, 330], [150, 330]], emotion: 'sleepy', fx: ['zzz'] }),
  // --- acting library (authored facing right; hands in px above ground or landmarks) ---
  laughBend: (f) => ({ lean: 0.42 * f, drop: 36, hands: ['belly', 'belly'], emotion: 'laugh' }),                      // doubled over, hands on knees
  tearWipe:  (f) => ({ hands: ['side', 'cheek'], emotion: 'laugh', lean: 0.1 * f, headTilt: 0.1 * f, shapes: ['fist', 'open'] }),   // wiping a tear
  slapKnee:  (f) => ({ lean: 0.22 * f, drop: 18, hands: ['hang', 'belly'], emotion: 'laugh' }),
  doubleTake:(f) => ({ lean: -0.16 * f, drop: 10, hands: ['cheek', 'cheek'], emotion: 'shocked', shapes: ['open', 'open'] }),
  gasp:      (f) => ({ lean: -0.1 * f, hands: ['chest', 'side'], emotion: 'awe', shapes: ['open', 'fist'] }),
  doubt:     (f) => ({ hands: ['cross', 'cross'], emotion: 'suspicious', lean: -0.03 * f, headTilt: -0.08 * f }),
  grab:      (f) => ({ lean: 0.3 * f, drop: 24, hands: ['reach', 'reach'], emotion: 'focused', shapes: ['fist', 'fist'] }),
  lift:      (f) => ({ lean: -0.08 * f, drop: 34, hands: ['chest', 'chest'], emotion: 'strain', shapes: ['open', 'open'] }),
  windUp:    (f) => ({ lean: -0.25 * f, drop: 14, hands: ['overhead', 'side'], emotion: 'focused' }),
  throwFwd:  (f) => ({ lean: 0.32 * f, drop: 10, hands: ['point', 'side'], emotion: 'strain', front: 'point' }),
  handOver:  (f) => ({ lean: 0.08 * f, hands: ['present', 'side'], emotion: 'happy', shapes: ['open', 'fist'] }),
  touch:     (f) => ({ lean: 0.18 * f, drop: 12, hands: ['reach', 'side'], emotion: 'awe', shapes: ['open', 'fist'] }),
  cheer:    (f) => ({ hands: ['overhead', 'overhead'], emotion: 'laugh', fx: ['sparkle'], shapes: ['open', 'open'] }),
  scared:   (f) => ({ hands: ['cheek', 'cheek'], lean: -0.1 * f, drop: 30, emotion: 'scared', fx: ['sweat'], shapes: ['open', 'open'] }),
};

// ---------------- emotions -> face parts (+ optional face tint / fx) ----------------
export const EMOTIONS = {
  neutral: { eyes: 'dot', brows: [0, 0], mouth: 'flat' },
  talk: { eyes: 'dot', brows: [0.15, -0.15], mouth: 'open' },
  happy: { eyes: 'dot', brows: [-0.2, 0.2], mouth: 'smile' },
  laugh: { eyes: 'closed', brows: [-0.3, 0.3], mouth: 'grin' },
  smug: { eyes: 'lid', brows: [-0.4, 0.4], mouth: 'smirk' },
  focused: { eyes: 'lid', brows: [0.35, -0.35], mouth: 'flat' },
  thinking: { eyes: 'dot', brows: [0.5, -0.1], mouth: 'smirk' },
  annoyed: { eyes: 'lid', brows: [0.5, -0.5], mouth: 'frown' },
  angry: { eyes: 'dot', brows: [0.8, -0.8], mouth: 'open', tint: 'rgba(200,40,60,.35)', fx: ['steam'] },
  rage: { eyes: 'dot', brows: [0.9, -0.9], mouth: 'teeth', tint: 'rgba(110,40,140,.55)', fx: ['steam'] },
  shocked: { eyes: 'wide', brows: [-0.6, 0.6], mouth: 'o' },
  scared: { eyes: 'wide', brows: [-0.7, 0.7], mouth: 'wavy', sweat: true },
  sad: { eyes: 'dot', brows: [-0.6, 0.6], mouth: 'frown', tears: true },
  sleepy: { eyes: 'closed', brows: [0, 0], mouth: 'flat' },
  sick: { eyes: 'lid', brows: [-0.3, 0.3], mouth: 'wavy', tint: 'rgba(90,170,60,.45)' },
  confused: { eyes: 'dot', brows: [0.6, 0.3], mouth: 'wavy' },
  suspicious: { eyes: 'lid', brows: [0.55, 0.05], mouth: 'smirk' },               // one brow down, one raised, sly mouth
  worried: { eyes: 'dot', brows: [-0.55, 0.65], mouth: 'wavy', sweat: true },
  excited: { eyes: 'wide', brows: [-0.5, 0.5], mouth: 'grin' },
  delighted: { eyes: 'closed', brows: [-0.5, 0.5], mouth: 'smile' },
  smugger: { eyes: 'lid', brows: [-0.5, 0.55], mouth: 'smirk' },
  awe: { eyes: 'wide', brows: [-0.7, 0.7], mouth: 'open' },
  strain: { eyes: 'closed', brows: [0.6, -0.6], mouth: 'teeth', sweat: true },
  nervous: { eyes: 'lid', brows: [-0.4, 0.4], mouth: 'wavy', sweat: true },
};

// ---------------- painting helpers ----------------
const ink = (g, w) => { g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); };
let SHADE = { x: 2.5, y: 2.5 };   // shadow-side offset for the heavy half of every ink line (set per character from its light side)
function noodle(g, A, E, B, w) {
  const path = () => { g.beginPath(); g.moveTo(A.x, A.y); g.quadraticCurveTo(2 * E.x - (A.x + B.x) / 2, 2 * E.y - (A.y + B.y) / 2, B.x, B.y); };
  path(); ink(g, w); g.save(); g.translate(SHADE.x, SHADE.y); path(); ink(g, w * 0.85); g.restore();   // ink thicker on the shadow side
}
function dot(g, P, r, col = INK) { g.beginPath(); g.ellipse(P.x, P.y, r, r * 0.92, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); }
// hands: fist (round), open (mitten palm + thumb, oriented along the forearm), point (fist + index finger)
function hand(g, P, dirV, kind, limb, side = 1) {
  // mitten hands: a soft rounded palm along the forearm direction plus a thumb on the inner side (side = ±1)
  const a = Math.atan2(dirV.y, dirV.x), r = limb * 1.25;
  g.save(); g.translate(P.x, P.y); g.rotate(a); g.fillStyle = INK;
  if (kind === 'open') {
    g.beginPath(); g.ellipse(r * 0.9, 0, r * 1.35, r * 1.0, 0, 0, Math.PI * 2); g.fill();
    for (const k of [-0.6, -0.2, 0.2, 0.6]) { g.beginPath(); g.ellipse(r * 2.05, k * r * 1.3, r * 0.42, r * 0.3, 0, 0, Math.PI * 2); g.fill(); }   // finger bumps
    g.beginPath(); g.ellipse(r * 0.5, side * r * 1.15, r * 0.6, r * 0.34, side * 0.7, 0, Math.PI * 2); g.fill();
  } else {
    g.beginPath(); g.ellipse(r * 0.35, 0, r * 1.1, r * 0.95, 0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.ellipse(r * 0.2, side * r * 0.85, r * 0.5, r * 0.32, side * 0.5, 0, Math.PI * 2); g.fill();          // thumb
    if (kind === 'point') { g.beginPath(); g.moveTo(r, 0); g.lineTo(r * 3.2, 0); g.lineWidth = limb * 0.9; g.lineCap = 'round'; g.strokeStyle = INK; g.stroke(); }
  }
  g.restore();
}
function shoe(g, P, f, r, col = INK) {
  // shaped shoe: heel at the ankle, rounded toe toward the facing side, a lighter sole line and a glint on the toe cap
  const x = P.x, y = P.y; g.beginPath(); g.moveTo(x - f * r * 0.7, y); g.lineTo(x - f * r * 0.75, y - r * 0.85);
  g.quadraticCurveTo(x + f * r * 0.2, y - r * 1.1, x + f * r * 1.35, y - r * 0.55); g.quadraticCurveTo(x + f * r * 1.85, y - r * 0.1, x + f * r * 1.5, y); g.closePath();
  g.fillStyle = col; g.fill(); if (col !== INK) ink(g, 4);
  g.beginPath(); g.moveTo(x - f * r * 0.7, y - 1); g.lineTo(x + f * r * 1.5, y - 1); g.lineWidth = 3; g.strokeStyle = '#6a5a50'; g.stroke();
  g.beginPath(); g.ellipse(x + f * r * 0.95, y - r * 0.6, r * 0.28, r * 0.12, -0.3 * f, 0, Math.PI * 2); g.fillStyle = 'rgba(255,255,255,.35)'; g.fill();
}
// pattern + cel shading inside a closed path (box: centre, half sizes, angle)
function paint(g, pathFn, box, o) {
  const { x, y, w, h, ang = 0 } = box;
  g.save(); pathFn(); g.clip(); g.translate(x, y); g.rotate(ang);
  const P = o.pattern;
  if (P === 'stripes' || P === 'pinstripe') { g.strokeStyle = o.patCol || 'rgba(0,0,0,.18)'; g.lineWidth = P === 'pinstripe' ? 2 : 3; for (let k = -w * 1.2; k < w * 1.2; k += P === 'pinstripe' ? 9 : 22) { g.beginPath(); g.moveTo(k, -h * 1.3); g.lineTo(k, h * 1.3); g.stroke(); } }
  if (P === 'hstripes' || P === 'ribbed') { g.strokeStyle = o.patCol || 'rgba(0,0,0,.2)'; g.lineWidth = P === 'ribbed' ? 2.5 : 14; for (let k = -h * 1.3; k < h * 1.3; k += P === 'ribbed' ? 9 : 40) { g.beginPath(); g.moveTo(-w * 1.3, k); g.lineTo(w * 1.3, k); g.stroke(); } }
  if (P === 'plaid') { g.strokeStyle = o.patCol || 'rgba(0,0,0,.22)'; g.lineWidth = 8; for (let k = -w * 1.3; k < w * 1.3; k += 34) { g.beginPath(); g.moveTo(k, -h * 1.3); g.lineTo(k, h * 1.3); g.stroke(); g.beginPath(); g.moveTo(-w * 1.3, k); g.lineTo(w * 1.3, k); g.stroke(); } }
  if (P === 'dots') { g.fillStyle = o.patCol || 'rgba(255,255,255,.6)'; for (let a = -w * 1.2; a < w * 1.2; a += 30) for (let b = -h * 1.2; b < h * 1.2; b += 30) { g.beginPath(); g.arc(a + ((b / 30) % 2) * 15, b, 5, 0, 7); g.fill(); } }
  g.globalAlpha = 0.07; g.strokeStyle = '#000'; g.lineWidth = 1; for (let k = -h * 1.3; k < h * 1.3; k += 4) { g.beginPath(); g.moveTo(-w * 1.3, k); g.lineTo(w * 1.3, k + 6); g.stroke(); }   // fabric weave
  g.globalAlpha = 1;
  g.filter = 'blur(10px)';
  g.fillStyle = o.shadow; g.beginPath(); g.ellipse(-o.light * w * 0.75, h * 0.1, w * 0.6, h * 1.0, 0, 0, Math.PI * 2); g.fill();   // shadow side
  g.globalAlpha = 0.6; g.beginPath(); g.ellipse(0, h * 0.85, w * 1.0, h * 0.25, 0, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1;    // ground-facing bottom
  if (o.neck) { g.fillStyle = 'rgba(30,10,30,.4)'; g.beginPath(); g.ellipse(0, -h * 0.98, w * 0.5, h * 0.13, 0, 0, Math.PI * 2); g.fill(); }  // head shadow
  g.filter = 'blur(4px)'; g.fillStyle = 'rgba(255,246,228,.38)'; g.beginPath(); g.ellipse(o.light * w * 0.78, -h * 0.15, w * 0.1, h * 0.65, 0, 0, Math.PI * 2); g.fill(); // rim light
  g.filter = 'none';
  g.strokeStyle = 'rgba(30,10,30,.25)'; g.lineWidth = 3;                                                                  // cloth folds
  for (const [a, b, c, d] of [[-0.45, 0.1, -0.2, 0.7], [0.3, 0.0, 0.42, 0.55], [-0.1, 0.55, 0.15, 0.85]]) { g.beginPath(); g.moveTo(a * w, b * h); g.quadraticCurveTo((a + c) * w * 0.5 + 8, (b + d) * h * 0.5, c * w, d * h); g.stroke(); }
  g.restore();
}

// ---------------- props held in hands (P = hand, f = facing, d = arm direction) ----------------
export const PROPS = {
  lantern: { grip: 'hang', draw(g, P) { const x = P.x, y = P.y; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y + 30); ink(g, 4);
    g.beginPath(); g.ellipse(x, y + 40, 30, 13, 0, 0, Math.PI * 2); g.fillStyle = '#8a2a1e'; g.fill(); ink(g, 5);
    const gr = g.createRadialGradient(x, y + 92, 4, x, y + 92, 48); gr.addColorStop(0, '#fffbe0'); gr.addColorStop(0.45, '#ffcb52'); gr.addColorStop(1, '#d4801c');
    g.beginPath(); g.ellipse(x, y + 92, 34, 48, 0, 0, Math.PI * 2); g.fillStyle = gr; g.fill(); ink(g, 5);
    g.strokeStyle = 'rgba(120,60,10,.6)'; g.lineWidth = 3; for (const k of [-15, 0, 15]) { g.beginPath(); g.moveTo(x + k, y + 48); g.lineTo(x + k * 1.2, y + 136); g.stroke(); }
    g.beginPath(); g.ellipse(x, y + 140, 26, 10, 0, 0, Math.PI * 2); g.fillStyle = '#8a2a1e'; g.fill(); ink(g, 5); }, glow: [0, 92] },
  shovel: { grip: 'shaft', draw(g, P, f) { const top = V(P.x - f * 45, P.y - 250), bot = V(P.x + f * 40, P.y + 330); shaft(g, top, bot, '#c8924a');
    blade(g, bot, Math.atan2(bot.y - top.y, bot.x - top.x), '#9aa0a8', '#5a6068'); } },
  spade: { grip: 'shaft', draw(g, P, f) { const top = V(P.x - f * 20, P.y - 60), bot = V(P.x + f * 70, P.y + 200); shaft(g, top, bot, '#c8924a'); blade(g, bot, Math.atan2(bot.y - top.y, bot.x - top.x), '#9aa0a8', '#5a6068', 0.6); } },
  sapling: { grip: 'base', draw(g, P, f) { const x = P.x + f * 6, y = P.y; g.beginPath(); g.moveTo(x, y + 6); g.quadraticCurveTo(x + 8, y - 70, x - 4, y - 150); ink(g, 13); g.strokeStyle = '#6a4428'; g.lineWidth = 8; g.stroke();
    for (const [dx, dy, r] of [[-34, -150, 36], [26, -168, 40], [-4, -205, 42], [34, -120, 28], [-38, -110, 26]]) { g.beginPath(); g.ellipse(x + dx, y + dy, r, r * 0.8, 0, 0, Math.PI * 2); g.fillStyle = '#4f9a3a'; g.fill(); ink(g, 4); }
    g.beginPath(); g.ellipse(x, y + 16, 38, 22, 0, 0, Math.PI * 2); g.fillStyle = '#6a4428'; g.fill(); ink(g, 4); } },
  hammer: { grip: 'shaft', draw(g, P, f) { const top = V(P.x + f * 20, P.y - 120), bot = V(P.x - f * 6, P.y + 40); shaft(g, bot, top, '#b07a40');
    g.save(); g.translate(top.x, top.y); g.rotate(Math.atan2(top.y - bot.y, top.x - bot.x)); g.beginPath(); g.roundRect(-14, -45, 40, 90, 8); g.fillStyle = '#707880'; g.fill(); ink(g, 5); g.restore(); } },
  book: { grip: 'two', draw(g, P, f) { g.save(); g.translate(P.x, P.y - 30); g.rotate(-0.1 * f); g.beginPath(); g.roundRect(-70, -50, 140, 100, 6); g.fillStyle = '#9a3a2a'; g.fill(); ink(g, 5); g.fillStyle = '#f4ead0'; g.fillRect(-62, -44, 124, 88); g.strokeStyle = 'rgba(0,0,0,.3)'; g.lineWidth = 2; for (let k = -30; k < 40; k += 12) { g.beginPath(); g.moveTo(-50, k); g.lineTo(-6, k); g.moveTo(8, k); g.lineTo(50, k); g.stroke(); } g.beginPath(); g.moveTo(0, -44); g.lineTo(0, 44); ink(g, 3); g.restore(); } },
  paper: { grip: 'pinch', draw(g, P, f, o = {}) { g.save(); g.translate(P.x + f * 40, P.y - 70); g.rotate(0.06 * f); g.beginPath(); g.rect(-60, -80, 120, 160); g.fillStyle = '#f6efdc'; g.fill(); ink(g, 4);
    g.fillStyle = '#2a2020'; g.font = 'bold 20px Georgia'; g.textAlign = 'center'; g.fillText(o.text || 'NOTICE', 0, -48); g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; for (let k = -25; k < 60; k += 14) { g.beginPath(); g.moveTo(-45, k); g.lineTo(45, k); g.stroke(); } g.restore(); } },
  cup: { grip: 'hold', draw(g, P) { g.beginPath(); g.roundRect(P.x - 22, P.y - 46, 44, 52, 8); g.fillStyle = '#e8e0d0'; g.fill(); ink(g, 5); g.beginPath(); g.arc(P.x + 26, P.y - 22, 12, -1.3, 1.3); ink(g, 5); } },
  box: { grip: 'two', draw(g, P, f) { g.beginPath(); g.roundRect(P.x - 70, P.y - 90, 150, 110, 6); g.fillStyle = '#c89a5a'; g.fill(); ink(g, 5); g.beginPath(); g.moveTo(P.x - 70, P.y - 50); g.lineTo(P.x + 80, P.y - 50); ink(g, 3); } },
  bag: { grip: 'hang', draw(g, P) { g.beginPath(); g.moveTo(P.x - 20, P.y); g.quadraticCurveTo(P.x, P.y - 30, P.x + 20, P.y); ink(g, 5); g.beginPath(); g.roundRect(P.x - 45, P.y, 90, 100, 18); g.fillStyle = '#c8a070'; g.fill(); ink(g, 5); } },
  sword: { grip: 'shaft', draw(g, P, f) { const tip = V(P.x + f * 60, P.y - 300); g.beginPath(); g.moveTo(P.x, P.y); g.lineTo(tip.x, tip.y); g.lineWidth = 22; g.strokeStyle = INK; g.stroke(); g.lineWidth = 14; g.strokeStyle = '#cfd6de'; g.stroke(); g.beginPath(); g.moveTo(P.x - 30, P.y - 8); g.lineTo(P.x + 30, P.y + 8); ink(g, 14); } },
  coin: { grip: 'pinch', draw(g, P) { g.beginPath(); g.arc(P.x, P.y - 18, 16, 0, 7); g.fillStyle = '#e8b830'; g.fill(); ink(g, 4); } },
};
function shaft(g, A, B, col) { g.beginPath(); g.moveTo(A.x, A.y); g.lineTo(B.x, B.y); g.lineWidth = 19; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 11; g.strokeStyle = col; g.stroke(); }
function blade(g, P, ang, c1, c2, k = 1) { g.save(); g.translate(P.x, P.y); g.rotate(ang - Math.PI / 2); g.scale(k, k);
  g.beginPath(); g.moveTo(-40, 0); g.lineTo(40, 0); g.quadraticCurveTo(46, 72, 0, 112); g.quadraticCurveTo(-46, 72, -40, 0); g.closePath();
  const gr = g.createLinearGradient(-40, 0, 40, 0); gr.addColorStop(0, c1); gr.addColorStop(1, c2); g.fillStyle = gr; g.fill(); ink(g, 6); g.restore(); }

// ---------------- ITEMS: object-first props. The object is placed first; hands go to its GRIPS; tools put their TIP on a POINT.
// Local coords in canvas px, origin at the object's centre. grips: L/R = the character's left/right hand, main = one-hand grip.
export const ITEMS = {
  book:      { carry: 'chest', grips: { R: [-72, 10], L: [72, 10], main: [-72, 10] }, points: { page: [30, -5] },
    draw(g) { g.beginPath(); g.roundRect(-80, -55, 160, 110, 6); g.fillStyle = '#9a3a2a'; g.fill(); ink(g, 5); g.fillStyle = '#f4ead0'; g.fillRect(-72, -48, 144, 96);
      g.strokeStyle = 'rgba(0,0,0,.3)'; g.lineWidth = 2; for (let k = -34; k < 42; k += 12) { g.beginPath(); g.moveTo(-60, k); g.lineTo(-8, k); g.moveTo(8, k); g.lineTo(60, k); g.stroke(); } g.beginPath(); g.moveTo(0, -48); g.lineTo(0, 48); ink(g, 3); } },
  newspaper: { carry: 'face', grips: { R: [-105, 20], L: [105, 20], main: [-105, -40] }, points: { page: [0, 0] },
    draw(g, o) { g.beginPath(); g.rect(-110, -75, 220, 150); g.fillStyle = '#efe9da'; g.fill(); ink(g, 4); g.fillStyle = '#2a2020'; g.font = 'bold 26px Georgia'; g.textAlign = 'center'; g.fillText(o.text || 'DAILY NEWS', 0, -42);
      g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; for (let k = -20; k < 66; k += 11) { g.beginPath(); g.moveTo(-96, k); g.lineTo(-6, k); g.moveTo(6, k); g.lineTo(96, k); g.stroke(); } } },
  notepad:   { carry: 'chest', grips: { R: [-55, 30], L: [-55, 30], main: [-55, 30] }, points: { page: [10, -5] },
    draw(g) { g.beginPath(); g.rect(-60, -75, 120, 150); g.fillStyle = '#f6f2e4'; g.fill(); ink(g, 4); g.strokeStyle = 'rgba(60,90,160,.4)'; g.lineWidth = 2; for (let k = -50; k < 70; k += 14) { g.beginPath(); g.moveTo(-48, k); g.lineTo(48, k); g.stroke(); }
      g.strokeStyle = '#3a3a3a'; g.lineWidth = 3; g.beginPath(); g.moveTo(-40, -30); g.bezierCurveTo(-20, -40, 0, -20, 20, -32); g.stroke(); } },
  spoon:     { tool: true, grips: { main: [0, 0] }, tip: [0, 150], angle: 0.8,   // held tilted ~45° like a real stir
    draw(g) { g.beginPath(); g.moveTo(0, -40); g.lineTo(0, 120); g.lineWidth = 14; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 8; g.strokeStyle = '#c8924a'; g.stroke();
      g.beginPath(); g.ellipse(0, 138, 17, 24, 0, 0, Math.PI * 2); g.fillStyle = '#b8823a'; g.fill(); ink(g, 5); } },
  pen:       { tool: true, grips: { main: [0, 0] }, tip: [0, 52], angle: -0.5,
    draw(g) { g.beginPath(); g.moveTo(0, -38); g.lineTo(0, 46); g.lineWidth = 11; g.strokeStyle = INK; g.lineCap = 'round'; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#d8b040'; g.stroke(); g.beginPath(); g.moveTo(-4, 44); g.lineTo(0, 54); g.lineTo(4, 44); g.fillStyle = INK; g.fill(); } },
  box:       { carry: 'chest', grips: { R: [-78, 20], L: [78, 20], main: [0, 55] },
    draw(g) { g.beginPath(); g.roundRect(-80, -60, 160, 120, 6); g.fillStyle = '#c89a5a'; g.fill(); ink(g, 5); g.beginPath(); g.moveTo(-80, -20); g.lineTo(80, -20); ink(g, 3); g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(-12, -60, 24, 120); } },
  tray:      { carry: 'chest', grips: { R: [-95, 6], L: [95, 6], main: [0, 6] },
    draw(g) { g.beginPath(); g.roundRect(-100, -6, 200, 16, 5); g.fillStyle = '#b8b8c0'; g.fill(); ink(g, 4); g.beginPath(); g.roundRect(-30, -50, 40, 44, 6); g.fillStyle = '#f0ece4'; g.fill(); ink(g, 4); } },
  map:       { carry: 'face', grips: { R: [-115, 20], L: [115, 20], main: [-115, -50] }, points: { x: [30, 10] },
    draw(g) { g.beginPath(); g.rect(-120, -80, 240, 160); g.fillStyle = '#e8d8a8'; g.fill(); ink(g, 4); g.strokeStyle = '#7a5a30'; g.lineWidth = 3; g.beginPath(); g.moveTo(-90, 40); g.bezierCurveTo(-40, -30, 10, 60, 60, -20); g.stroke(); g.strokeStyle = '#b02020'; g.lineWidth = 6; g.beginPath(); g.moveTo(20, 0); g.lineTo(40, 20); g.moveTo(40, 0); g.lineTo(20, 20); g.stroke(); } },
};

// ---------------- hair / headwear (drawn over the head: x,y centre, rx, ry, f facing) ----------------
// ---------------- hair (reference: a thin cap hugging the skull, hairline well ABOVE the brows, a part + swoop, the face
// stays big; women parted and smoothed to the ears with a small knot; back view covers the back of the head to the nape).
// hairCap(g, x, y, rx, ry, f, view, o): o = { col, line (hairline height, 0.3 low .. 0.6 high), part (-1..1, side of the
// part in the character's facing), drop (how far the sides come down, 0 = ear top), knot, sprouts, long }
const EP = (x, y, rx, ry, t, k = 1.04) => [x + Math.cos(t) * rx * k, y + Math.sin(t) * ry * k];
function hairCap(g, x, y, rx, ry, f, view, o) {
  const col = o.col, dark = 'rgba(0,0,0,.22)', drop = o.drop ?? 0.1;
  const L = o.long, wavy = (x0, y0, x1, y1, n) => { for (let k = 1; k <= n; k++) { const u = k / n, mx = x0 + (x1 - x0) * (u - 0.5 / n), my = y0 + (y1 - y0) * (u - 0.5 / n) + ry * 0.12; g.quadraticCurveTo(mx, my, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); } };
  const strandsIn = (pts) => { g.strokeStyle = 'rgba(0,0,0,.2)'; g.lineWidth = 3; for (const [a, b, c, d] of pts) { g.beginPath(); g.moveTo(a, b); g.quadraticCurveTo((a + c) / 2 + rx * 0.08, (b + d) / 2, c, d); g.stroke(); } };
  if (L && view !== 'back') {   // the mass BEHIND head and neck: follows the skull, flares a little, falls to the shoulders, wavy ends
    g.save(); g.globalCompositeOperation = 'destination-over'; g.beginPath();
    if (view === 'side') { g.moveTo(x - f * rx * 0.2, y - ry * 0.95); g.quadraticCurveTo(x - f * rx * 1.3, y - ry * 0.6, x - f * rx * 1.15, y + ry * 0.5);
      g.quadraticCurveTo(x - f * rx * 1.05, y + ry * L * 0.9, x - f * rx * 0.85, y + ry * L); wavy(x - f * rx * 0.85, y + ry * L, x - f * rx * 0.05, y + ry * (L - 0.15), 3); g.quadraticCurveTo(x, y + ry * 0.6, x - f * rx * 0.2, y + ry * 0.2); }
    else { g.moveTo(x - rx * 0.5, y - ry * 0.98); g.quadraticCurveTo(x - rx * 1.28, y - ry * 0.75, x - rx * 1.2, y + ry * 0.9);   /* top follows the skull: no corners */ g.quadraticCurveTo(x - rx * 1.18, y + ry * L * 0.9, x - rx * 1.1, y + ry * L);
      wavy(x - rx * 1.1, y + ry * L, x + rx * 1.1, y + ry * L, 5); g.quadraticCurveTo(x + rx * 1.18, y + ry * L * 0.9, x + rx * 1.2, y + ry * 0.9); g.quadraticCurveTo(x + rx * 1.28, y - ry * 0.75, x + rx * 0.5, y - ry * 0.98); }
    g.closePath(); g.fillStyle = col; g.fill(); ink(g, rx * 0.06); g.restore(); }
  if (o.knot) { const kx = view === 'side' ? x - f * rx * 0.55 : x, ky = view === 'side' ? y - ry * 0.9 : y - ry * 1.08;   // bun: on top (front/back), back-top (side)
    g.save(); g.globalCompositeOperation = 'destination-over'; g.beginPath(); g.ellipse(kx, ky, rx * 0.3, ry * 0.24, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, rx * 0.06);
    g.strokeStyle = dark; g.lineWidth = 3; g.beginPath(); g.arc(kx, ky + ry * 0.05, rx * 0.17, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); g.restore(); }
  const capPath = () => {
  g.beginPath();
  if (view === 'back') {   // the whole back of the head down to the nape, slightly scalloped at the bottom
    const [ax, ay] = EP(x, y, rx, ry, 0.62), [bx, by] = EP(x, y, rx, ry, Math.PI - 0.62);
    if (L) { g.moveTo(x + rx * 1.04, y); g.ellipse(x, y, rx * 1.04, ry * 1.04, 0, 0, Math.PI, true);   // long: one shape from the crown to the shoulders
      g.quadraticCurveTo(x - rx * 1.2, y + ry * L * 0.8, x - rx * 1.08, y + ry * L); wavy(x - rx * 1.08, y + ry * L, x + rx * 1.08, y + ry * L, 5); g.quadraticCurveTo(x + rx * 1.2, y + ry * L * 0.8, x + rx * 1.04, y); }
    else { g.moveTo(ax, ay); g.ellipse(x, y, rx * 1.04, ry * 1.04, 0, 0.62, Math.PI - 0.62, true);
    g.quadraticCurveTo(x - rx * 0.4, by + ry * 0.12, x, by + ry * 0.06); g.quadraticCurveTo(x + rx * 0.4, ay + ry * 0.12, ax, ay); }
  } else if (view === 'side') {   // top + back half; hairline from the forehead top to just behind the ear
    const t0 = -Math.PI / 2 + f * (0.95 - (o.line ?? 0.6) * 0.6), t1 = f > 0 ? Math.PI - 0.5 : 0.5, [ax, ay] = EP(x, y, rx, ry, t0), [bx, by] = EP(x, y, rx, ry, t1);
    g.moveTo(ax, ay); g.ellipse(x, y, rx * 1.04, ry * 1.04, 0, t0, t1, f > 0);
    g.quadraticCurveTo(x - f * rx * 0.42, y + ry * 0.3, x - f * rx * 0.3, y);   /* down behind the ear */ g.quadraticCurveTo(x - f * rx * 0.05, y - ry * 0.55, ax, ay);
  } else {   // front / three-quarter: sides to the ears, hairline above the brows with a part and a swoop
    const line = o.line ?? 0.6, px = x + (o.part ?? 0.3) * f * rx * 0.7 + f * rx * 0.1, tL = Math.PI + 0.3 - drop, tR = -0.25 + drop;   // temples: the forehead and brows stay clear
    const [lx, ly] = EP(x, y, rx, ry, tL), [qx, qy] = EP(x, y, rx, ry, tR);
    g.moveTo(lx, ly); g.ellipse(x, y, rx * 1.04, ry * 1.04, 0, tL, tR + Math.PI * 2, false);
    g.quadraticCurveTo(x + rx * 0.9, y - ry * line * 1.05, px, y - ry * line);                       // right side sweeps up to the part
    g.quadraticCurveTo(x - rx * 0.6, y - ry * (line + 0.02), lx, ly);                                // the fuller side swoops down over the temple
  }
  g.closePath(); };
  if (L && view === 'front') for (const sd of [-1, 1]) {   // locks framing the face: from the temple down OUTSIDE the cheek to a tapered tip; far side narrower in 3/4
    const w = sd === f ? -0.1 : 0.12, ox = x + sd * rx * 1.02;   // facing side in 3/4: the lock stays off the cheek
    g.beginPath(); g.moveTo(x + sd * rx * 0.55, y - ry * 0.72); g.quadraticCurveTo(x + sd * rx * (0.9 - w), y + ry * 0.2, ox - sd * rx * 0.02, y + ry * (L - 0.25));
    g.quadraticCurveTo(ox + sd * rx * 0.12, y + ry * (L - 0.1), ox + sd * rx * 0.16, y + ry * (L - 0.3)); g.quadraticCurveTo(x + sd * rx * 1.22, y + ry * 0.35, x + sd * rx * 0.74, y - ry * 0.6); g.closePath();   /* top tucked INSIDE the cap */
    g.fillStyle = col; g.fill(); ink(g, rx * 0.05); strandsIn([[x + sd * rx * 0.88, y - ry * 0.2, x + sd * rx * 1.02, y + ry * (L - 0.45)]]); }
  capPath(); g.fillStyle = col; g.fill();
  g.save(); g.clip();   // painted sheen + a few strands following the swoop (refs: one soft highlight, no texture noise)
  g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = rx * 0.07; g.beginPath(); g.arc(x - f * rx * 0.1, y + ry * 0.15, rx * 0.86, Math.PI * 1.28, Math.PI * 1.55); g.stroke();
  g.strokeStyle = dark; g.lineWidth = 3; for (const k of [0.25, 0.55]) { g.beginPath(); g.arc(x + f * rx * 0.2, y + ry * 0.4, rx * (0.95 - k * 0.3), Math.PI * 1.15, Math.PI * 1.6); g.stroke(); }
  if (L && view === 'back') { strandsIn([[x - rx * 0.5, y + ry * 0.3, x - rx * 0.6, y + ry * (L - 0.1)], [x + rx * 0.45, y + ry * 0.3, x + rx * 0.55, y + ry * (L - 0.1)], [x, y + ry * 0.35, x + rx * 0.05, y + ry * (L - 0.05)]]);
    g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y - ry * 1.0); g.quadraticCurveTo(x + rx * 0.04, y - ry * 0.4, x, y + ry * 0.3); g.stroke(); }
  g.restore(); capPath(); ink(g, rx * 0.065);   // outline the CAP (the strand arcs above left their own path behind)
  if (o.sprouts && view !== 'back') for (let i = 0; i < o.sprouts; i++) { const a = -Math.PI / 2 + (i - (o.sprouts - 1) / 2) * 0.32, [sx, sy] = EP(x, y, rx, ry, a, 1.02);   // kid: a few strands sticking up
    g.beginPath(); g.moveTo(sx, sy); g.quadraticCurveTo(sx + Math.cos(a) * 14 + f * 8, sy - 22, sx + Math.cos(a) * 26 + f * 14, sy - 30); ink(g, 6); }
}
const capStyle = (o) => { const fn = (g, x, y, rx, ry, f, back, side) => hairCap(g, x, y, rx, ry, f, back ? 'back' : side ? 'side' : 'front', o); fn.views = true; return fn; };
export const HAIR = {
  bald: () => () => {},
  side: (col = '#3a2a2a') => capStyle({ col, line: 0.66, part: -0.6, drop: 0.1 }),                // man: side part, neat
  short: (col = '#4a3020') => capStyle({ col, line: 0.62, part: 0.4, drop: 0.05, sprouts: 0 }),  // boy / young man: short, swept
  kid: (col = '#5a3820') => capStyle({ col, line: 0.6, part: 0.3, drop: 0.0, sprouts: 3 }),       // small kid: short with a few strands up
  bun: (col = '#5a3a2a') => capStyle({ col, line: 0.64, part: 0, drop: 0.3, knot: true }),       // woman: centre part, smoothed to the ears, knot on top
  long: (col = '#c89040') => capStyle({ col, line: 0.62, part: 0, drop: 0.38, long: 1.7 }),     // long hair to the shoulders, behind the head
  turban: (col = '#f0e8d8', fold = 'rgba(0,0,0,.2)') => (g, x, y, rx, ry, f, back) => {   // wrapped cloth: a tall dome, three diagonal folds, a tail at the back
    g.beginPath(); g.ellipse(x, y - ry * 0.3, rx * 1.1, ry * 1.0, 0, Math.PI, 0); g.lineTo(x + rx * 1.06, y - ry * 0.22); g.quadraticCurveTo(x, y - ry * 0.5, x - rx * 1.06, y - ry * 0.22); g.closePath(); g.fillStyle = col; g.fill();
    g.save(); g.clip(); g.strokeStyle = fold; g.lineWidth = 4; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(x - rx * 1.1, y - ry * (0.35 + k * 0.5)); g.quadraticCurveTo(x, y - ry * (0.95 + k * 0.5), x + rx * 1.1, y - ry * (0.2 + k * 0.5)); g.stroke(); } g.restore();
    g.beginPath(); g.ellipse(x, y - ry * 0.3, rx * 1.1, ry * 1.0, 0, Math.PI, 0); g.quadraticCurveTo(x, y - ry * 0.5, x - rx * 1.1, y - ry * 0.3); ink(g, rx * 0.065); },
  beanie: (col = '#4a8a5a', stripe = '#e0c060') => (g, x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y - ry * 0.22, rx * 1.01, ry * 0.92, 0, Math.PI, 0); g.closePath(); g.fillStyle = col; g.fill(); ink(g, rx * 0.07);
    g.save(); g.clip(); g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 3; for (let k = -rx; k < rx; k += 12) { g.beginPath(); g.moveTo(x + k, y - ry * 1.2); g.lineTo(x + k, y); g.stroke(); }
    g.strokeStyle = stripe; g.lineWidth = ry * 0.11; for (const k of [0.38, 0.66]) { g.beginPath(); g.moveTo(x - rx, y - ry * (0.2 + k * 0.7)); g.lineTo(x + rx, y - ry * (0.2 + k * 0.7)); g.stroke(); } g.restore();
    g.beginPath(); g.roundRect(x - rx * 1.04, y - ry * 0.32, rx * 2.08, ry * 0.2, 8); g.fillStyle = col; g.fill(); ink(g, 5);
    g.beginPath(); g.ellipse(x, y - ry * 1.12, rx * 0.2, ry * 0.18, 0, 0, Math.PI * 2); g.fillStyle = stripe; g.fill(); ink(g, 4); },
  cap: (col = '#c8302a', panel = '#f2efe8', hair = '#6a4028') => (g, x, y, rx, ry, f, back) => {
    if (back) {   // seen from behind: crown, back strap opening with the snap band, hair at the nape; the brim is hidden by the head
      g.save(); g.globalCompositeOperation = 'destination-over'; g.beginPath(); g.ellipse(x, y + ry * 0.05, rx * 0.95, ry * 0.55, 0, 0, Math.PI); g.fillStyle = hair; g.fill(); g.restore();
      g.beginPath(); g.ellipse(x, y - ry * 0.34, rx * 1.03, ry * 0.86, 0, Math.PI, 0); g.closePath(); g.fillStyle = col; g.fill(); ink(g, rx * 0.07);
      g.beginPath(); g.moveTo(x - rx * 0.3, y - ry * 0.36); g.quadraticCurveTo(x, y - ry * 0.78, x + rx * 0.3, y - ry * 0.36); g.closePath(); g.fillStyle = hair; g.fill(); ink(g, 4);
      g.fillStyle = col; g.fillRect(x - rx * 0.3, y - ry * 0.42, rx * 0.6, ry * 0.08); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; for (const k of [-0.6, 0.6]) { g.beginPath(); g.moveTo(x + k * rx, y - ry * 1.05); g.quadraticCurveTo(x + k * rx * 0.5, y - ry * 0.7, x + k * rx * 0.9, y - ry * 0.36); g.stroke(); }
      g.beginPath(); g.ellipse(x, y - ry * 1.18, rx * 0.12, ry * 0.07, 0, 0, Math.PI * 2); g.fill(); ink(g, 3); return; }
    g.save(); g.globalCompositeOperation = 'destination-over'; g.beginPath(); g.ellipse(x - f * rx * 0.78, y - ry * 0.05, rx * 0.4, ry * 0.48, 0, 0, Math.PI * 2); g.fillStyle = hair; g.fill(); g.lineWidth = 9; g.strokeStyle = INK; g.stroke(); g.restore();  // hair tuft behind the head
    g.beginPath(); g.ellipse(x, y - ry * 0.34, rx * 1.03, ry * 0.86, 0, Math.PI, 0); g.closePath(); g.fillStyle = col; g.fill(); ink(g, rx * 0.07);
    g.save(); g.clip(); g.beginPath(); g.ellipse(x + f * rx * 0.25, y - ry * 0.62, rx * 0.62, ry * 0.78, 0, 0, Math.PI * 2); g.fillStyle = panel; g.fill(); ink(g, 4);
    g.strokeStyle = 'rgba(0,0,0,.18)'; g.lineWidth = 3; g.beginPath(); g.moveTo(x + f * rx * 0.25, y - ry * 1.3); g.lineTo(x + f * rx * 0.25, y - ry * 0.35); g.stroke(); g.restore();
    g.beginPath(); g.ellipse(x + f * rx * 0.5, y - ry * 0.32, rx * 0.78, ry * 0.15, f * 0.07, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, rx * 0.06);
    g.beginPath(); g.ellipse(x, y - ry * 1.18, rx * 0.12, ry * 0.07, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, 3); },
  fedora: (col = '#4a4040', band = '#2a2020') => (g, x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y - ry * 0.5, rx * 1.45, ry * 0.2, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, 5);
    g.beginPath(); g.moveTo(x - rx * 0.8, y - ry * 0.55); g.quadraticCurveTo(x - rx * 0.85, y - ry * 1.5, x, y - ry * 1.3); g.quadraticCurveTo(x + rx * 0.85, y - ry * 1.5, x + rx * 0.8, y - ry * 0.55); g.closePath(); g.fillStyle = col; g.fill(); ink(g, 5);
    g.fillStyle = band; g.fillRect(x - rx * 0.8, y - ry * 0.78, rx * 1.6, ry * 0.18); },
  tophat: (col = '#222') => (g, x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y - ry * 0.6, rx * 1.2, ry * 0.17, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, 5); g.beginPath(); g.roundRect(x - rx * 0.62, y - ry * 1.85, rx * 1.24, ry * 1.25, 6); g.fillStyle = col; g.fill(); ink(g, 5); g.fillStyle = '#8a2020'; g.fillRect(x - rx * 0.62, y - ry * 0.85, rx * 1.24, ry * 0.15); },
  helmet: (col = '#8a9098') => (g, x, y, rx, ry) => { g.beginPath(); g.ellipse(x, y - ry * 0.2, rx * 1.1, ry * 0.95, 0, Math.PI, 0); g.closePath(); const gr = g.createLinearGradient(x - rx, 0, x + rx, 0); gr.addColorStop(0, '#d8dce0'); gr.addColorStop(1, col); g.fillStyle = gr; g.fill(); ink(g, 6); g.beginPath(); g.moveTo(x, y - ry * 1.15); g.lineTo(x, y - ry * 0.2); ink(g, 5); },
  hardhat: (col = '#f0b020') => (g, x, y, rx, ry, f) => { g.beginPath(); g.ellipse(x, y - ry * 0.35, rx * 1.0, ry * 0.85, 0, Math.PI, 0); g.closePath(); g.fillStyle = col; g.fill(); ink(g, 6); g.beginPath(); g.ellipse(x + f * rx * 0.1, y - ry * 0.35, rx * 1.3, ry * 0.12, 0, 0, Math.PI * 2); g.fillStyle = col; g.fill(); ink(g, 5); },
  crown: (col = '#e8b830') => (g, x, y, rx, ry) => { g.beginPath(); g.moveTo(x - rx * 0.6, y - ry * 0.75); for (let k = 0; k <= 4; k++) { g.lineTo(x - rx * 0.6 + k * rx * 0.3, y - ry * (k % 2 ? 1.0 : 1.35)); } g.lineTo(x + rx * 0.6, y - ry * 0.75); g.closePath(); g.fillStyle = col; g.fill(); ink(g, 5); },
  chef: () => (g, x, y, rx, ry) => { for (const [dx, dy, r] of [[-0.4, 1.25, 0.42], [0.35, 1.3, 0.45], [0, 1.45, 0.45]]) { g.beginPath(); g.arc(x + dx * rx, y - dy * ry, r * rx, 0, 7); g.fillStyle = '#fafafa'; g.fill(); ink(g, 5); } g.beginPath(); g.roundRect(x - rx * 0.75, y - ry * 1.05, rx * 1.5, ry * 0.4, 6); g.fillStyle = '#fafafa'; g.fill(); ink(g, 5); },
};
function strands(g, x, y, rx, ry) { g.strokeStyle = 'rgba(255,255,255,.14)'; g.lineWidth = 3; for (const k of [0.2, 0.42, 0.62]) { g.beginPath(); g.arc(x, y + ry * 0.3, rx * (1 - k * 0.25), Math.PI * 1.2, Math.PI * 1.45); g.stroke(); } }

// ---------------- outfits: torso garment shapes + details ----------------
// garment: shirt | tee | sweater | turtleneck | dress | gown | robe | coat | suit | vest | overalls | apron-dress | armor | tunic | uniform
const LONG = { dress: 1, gown: 1, robe: 1, 'apron-dress': 1 }, KNEE = { coat: 1, tunic: 0.5 };

// ---------------- the character ----------------
export function drawStick(spec = {}) {
  const c = document.createElement('canvas'); c.width = CW * SS; c.height = CH * SS; const g = c.getContext('2d'); g.scale(SS, SS);
  const s = Object.assign({ skin: '#f7e4d2', skinShade: '#e2aa90', headR: 116, face: 1, light: -1, action: 'stand', t: 0, outfit: {} }, spec);
  const o = Object.assign({ garment: 'shirt', color: '#c8402f', shade: 'rgba(55,10,55,.45)' }, s.outfit);
  const B = body(s.headR), f = s.face, f0 = s.face;
  SHADE = { x: -(s.light || -1) * 3, y: 3 };   // light from the left -> heavier line on the right and bottom
  // view: front (default) | side (profile toward f) | back (camera behind: no face, own-left hand on the picture-left)
  const view = s.view || 'front', BACK = view === 'back', SIDE_V = view === 'side';
  if (SIDE_V) B.tw *= 0.68;
  const act = Object.assign({ feet: [-28, 66], hands: [[-150, 330], [150, 330]], lean: 0, drop: 0 }, (ACTIONS[s.action] || ACTIONS.stand)(f, s.t, s), s.pose || {});
  const em = Object.assign({}, EMOTIONS[s.emotion || act.emotion || 'neutral'], s.face_ || {});
  if (s.emoMix) { const A = EMOTIONS[s.emoMix.from || 'neutral'], B = EMOTIONS[s.emoMix.to || 'neutral'], k = Math.max(0, Math.min(1, s.emoMix.k));   // expression TRANSITION: brows glide, eyes/mouth swap at the midpoint
    Object.assign(em, { eyes: k < 0.5 ? A.eyes : B.eyes, mouth: k < 0.5 ? A.mouth : B.mouth, brows: [A.brows[0] + (B.brows[0] - A.brows[0]) * k, A.brows[1] + (B.brows[1] - A.brows[1]) * k], tint: k < 0.5 ? A.tint : B.tint, sweat: k < 0.5 ? A.sweat : B.sweat }); }
  if (s.blink && em.eyes !== 'closed') em.eyes = 'closed';   // film life: blinks every 1.3-3.3 s (web/motion.js life())
  const issues = [];
  // --- lying: draw the standing figure rotated onto the ground
  if (act.lie) { const tmp = drawStick(Object.assign({}, spec, { action: 'stand', emotion: s.emotion || act.emotion, pose: null }));
    const k = 0.82; g.save(); g.translate(400, GROUND - B.r * 1.0); g.rotate(-f * Math.PI / 2); g.scale(k, k); g.drawImage(tmp, -400, -560); g.restore();
    c.anchors = tmp.anchors; c.issues = []; return c; }
  // --- reach solver: find lean/drop so both hands reach their targets (bend at the hips first, then the knees)
  const hipH = B.thigh + B.shin - 26; // slight natural knee bend
  // --- POSE BLEND (film motion): s.blend = { action, pose, k } eases FROM that pose (k=0) TO this one (k=1; >1 = overshoot,
  // <0 = anticipation). Posture numbers and default hand targets are interpolated, so a change of action never snaps.
  const BL = s.blend ? (() => { const A = Object.assign({ feet: [-28, 66], hands: [[-150, 330], [150, 330]], lean: 0, drop: 0 }, (ACTIONS[s.blend.action] || ACTIONS.stand)(f, s.blend.t ?? s.t, s), s.blend.pose || {});
    const k = s.blend.k, mix = (a, b, kk = k) => a + (b - a) * kk, dA = A.sit !== undefined ? hipH - A.sit : A.drop + (A.bob || 0);
    return { A, k, mix, dA }; })() : null;
  if (BL) { act.feet = act.feet.map((v, i) => BL.mix(BL.A.feet[i], v)); act.headTilt = BL.mix(BL.A.headTilt || 0, act.headTilt || 0, s.blend.kHead ?? BL.k); }
  const feet = act.feet.map((dx, k) => V(400 + dx * f, GROUND - (act.air || 0) - ((act.footLift || [0, 0])[k])));
  let lean = act.lean, drop = act.drop + (act.bob || 0);
  if (act.sit !== undefined) drop = hipH - act.sit;
  if (act.kneel) drop = B.shin + 10;
  if (BL) { lean = BL.mix(BL.A.lean, lean); drop = BL.mix(BL.dA, drop); }
  // --- hand roles -> targets. Index 0 = the character's RIGHT hand = screen-left (cards face the camera), 1 = LEFT = screen-right.
  // A role overrides the action's default target for that hand, so posture always follows what each hand is doing.
  const roles = s.hands || {}, shape = ['fist', 'fist'], hold = Object.assign({}, s.hold || {}), roled = new Set();
  // hand goals: a LANDMARK name (body-relative, see LANDMARKS) or a raw [dx, dy] (ground-relative px, facing-right authored)
  const want = act.hands.map(h => typeof h === 'string' ? h : V(400 + h[0] * f, GROUND - h[1] - (act.air || 0)));
  if (s.reach) for (const [h, xy] of Object.entries(s.reach)) want[(h === 'R') !== BACK ? 0 : 1] = V(xy[0], xy[1]);   // world-touch targets (main.js projects them onto the card)
  const handT = want.map(w => typeof w === 'string' ? V(400, 500) : w);
  if (f < 0) { want.reverse(); handT.reverse(); if (act.shapes) act.shapes = [...act.shapes].reverse(); } // mirrored: keep index 0 on the screen-left shoulder
  (BACK ? [['R', 1, 1], ['L', 0, -1]] : [['R', 0, -1], ['L', 1, 1]]).forEach(([h, k, side]) => {
    // action-authored targets are facing-relative: re-sort them so index 0 is the screen-left one
    const role = roles[h]; if (!role) return; roled.add(k);
    const [kind, arg] = role.split(':'), X = (dx) => 400 + side * dx, Y = (dy) => GROUND - dy - (act.air || 0);
    if (kind === 'free') want[k] = 'side';
    if (kind === 'rest') want[k] = LANDMARKS.includes(arg) ? arg : 'side';                 // rest:chin, rest:hip, rest:chest …
    if (kind === 'gesture') { want[k] = 'front'; shape[k] = 'open'; }                      // open palm in front of the chest, elbow down
    if (kind === 'wave') { want[k] = 'wave'; shape[k] = 'open'; }                          // arm raised beside the head
    if (kind === 'point') { want[k] = 'point'; shape[k] = 'point'; }                       // toward where the head looks
    if (kind === 'hold') { const grip = PROPS[arg]?.grip || 'hold'; hold[k] = arg;
      want[k] = grip === 'hang' ? 'hang' : grip === 'shaft' ? 'shaft' : grip === 'two' ? 'chest' : 'front'; }
    if (kind === 'work') { /* keep the action's own target (ground work, hammering) */ }
  });
  // action defaults are authored as [back, front] for facing right; make sure index 0 is the screen-left hand
  const frontI = f > 0 ? 1 : 0;
  if (!s.hands && act.front) shape[frontI] = act.front === 'point' ? 'point' : 'open';
  if (!s.hands && act.shapes) act.shapes.forEach((x, k) => (shape[k] = x));
  if (s.hands) for (const [h, k] of [['R', 0], ['L', 1]]) if (!roles[h] && act.hands) { /* undeclared hand keeps the action target */ }
  const frame = (ln, dr) => { const hip = V(400 + (act.hipX || 0) - f * (act.sit !== undefined ? B.thigh * 0.55 : 0) + Math.sin(ln) * -B.torso * 0.18, GROUND - hipH + dr - (act.air || 0));
    const up = rot(V(0, -1), ln), sd = rot(V(1, 0), ln), at = (lx, ly) => add(hip, add(mul(sd, lx), mul(up, ly)));
    const q = (BACK || SIDE_V ? 0 : f), shw = (k) => B.tw * (q === 0 ? 0.36 : (k === (q > 0 ? 1 : 0) ? 0.4 : 0.31)), shy = (k) => B.torso - 58 - (q !== 0 && k !== (q > 0 ? 1 : 0) ? -8 : 0);
    return { hip, up, sd, at, sh: [at(-shw(0), shy(0)), at(shw(1), shy(1))] }; };   // 3/4 turn: far shoulder narrower and lower
  // --- landmarks: named body points computed from the CURRENT skeleton (lean, crouch, head tilt), so a named target can't miss
  const headOf = (Fr) => { const hd = act.headDown ?? (act.ground ? 0.2 : 0); return add(add(Fr.at(0, B.torso), mul(Fr.up, B.ry * 0.6)), V(f * B.r * hd * 0.6, B.r * hd * 0.5)); };
  const lm = (n, k, Fr) => { const sd = k ? 1 : -1, TW = B.tw, T = B.torso, H = headOf(Fr), rx = B.rx, ry = B.ry, f = BACK ? 0 : f0;   // back view: forward = into the screen
    switch (n) {
      case 'side': return Fr.at(sd * TW * 0.6 + f * 18, T * (sd === f ? -0.03 : 0.07));            case 'hang': return Fr.at(sd * TW * 0.66, -T * 0.08);
      case 'hip': return Fr.at(sd * TW * 0.5, T * 0.3);               case 'belly': return Fr.at(sd * TW * 0.1, T * 0.33);
      case 'chest': return Fr.at(sd * TW * 0.2 + f * 45, T * 0.48);  case 'cross': return Fr.at(-sd * TW * 0.34, T * 0.5);
      case 'shaft': return Fr.at(sd * TW * 0.58, T * 0.2);            case 'front': return Fr.at(f * TW * 0.72 + sd * 18, T * 0.56);
      case 'reach': return Fr.at(f * TW * 1.35, T * 0.72);            case 'point': return Fr.at(f * TW * 2.4, T * 1.05);
      case 'present': return Fr.at(f * TW * 1.05, T * 1.2);           case 'shoulderUp': return Fr.at(sd * TW * 1.0, T * 1.08);
      case 'lap': return add(Fr.hip, V(f * 80 + sd * 25, -20));
      case 'overhead': return add(H, V(sd * rx * 1.3, -ry * 1.85));   case 'wave': return add(H, V(sd * rx * 1.55, -ry * 0.9));
      case 'chin': return add(H, V(f * rx * 0.12 + sd * rx * 0.22, ry * 0.95)); case 'mouth': return add(H, V(f * rx * 0.3, ry * 0.55));
      case 'forehead': return add(H, V(f * rx * 0.1, -ry * 0.42));    case 'ear': return add(H, V(sd * rx * 1.02, 0));
      case 'cheek': return add(H, V(sd * rx * 0.72, ry * 0.35));
    } issues.push(`unknown landmark '${n}'`); return Fr.at(0, T * 0.5); };
  const resolveTargets = (Fr) => want.forEach((w, k) => { if (typeof w === 'string') handT[k] = lm(w, k, Fr); });
  resolveTargets(frame(lean, drop));
  // --- objects (object-first staging). Built from s.objects and from hand roles: hold:<ITEM> on both hands = two-hand
  // object at its carry place; hold:<ITEM> on one hand = held by its main grip; write:<ITEM> = pen in that hand, tip on the
  // item's page (the item itself must be held by the other hand or rest on a table/lap).
  const objs = (s.objects || []).map(o => Object.assign({}, o));
  const itemHands = {};
  for (const [h, r] of Object.entries(roles)) { const [kind, arg] = r.split(':'); if (kind === 'hold' && ITEMS[arg]) (itemHands[arg] = itemHands[arg] || []).push(h);
    if (kind === 'write') objs.push({ item: 'pen', hands: { [h]: 'main' }, tipTo: { item: arg, point: 'page' } }); }
  for (const [it, hs] of Object.entries(itemHands)) if (!objs.some(o => o.item === it)) objs.push({ item: it, at: ITEMS[it].carry, hands: Object.fromEntries(hs.map(h => [h, hs.length > 1 ? h : 'main'])) });
  for (const o of objs) for (const h of Object.keys(o.hands || {})) { delete hold[h === 'R' ? 0 : 1]; shape[h === 'R' ? 0 : 1] = 'fist'; }
  const HI = (h) => ((h === 'R') !== BACK ? 0 : 1), PXM = CH / 2.1;                        // px per metre (card is 2.1 m)
  function placeObjects(Fr) {
    const one = (o) => o.hands && Object.keys(o.hands).length === 1 ? HI(Object.keys(o.hands)[0]) : null;
    for (const o of objs) { const I = ITEMS[o.item]; o.ang = o.angle ?? I.angle ?? 0;
      if (o.tipTo) continue;
      let P;
      const side = one(o) === null ? f : (one(o) === 1 ? 1 : -1);
      if (Array.isArray(o.at)) P = V(400 + o.at[0] * f, GROUND - o.at[1]);
      else if (o.at === 'face') P = Fr.at(f * 70, B.torso * 0.78);                       // raised reading height, below the chin
      else if (o.at === 'lap') P = add(Fr.hip, V(f * 90, -30));
      else if (o.at === 'table') P = V(400 + f * 170, GROUND - (o.height ?? 0.75) * PXM - 6);
      else if (o.at === 'ground') P = V(400 + f * 170, GROUND - 8);
      else P = one(o) !== null ? Fr.at(side * 70, B.torso * 0.5) : Fr.at((BACK ? 0 : f) * 55, B.torso * 0.5);   // chest: one-hand items sit on the holding hand's side
      // auto-repair: hands need room. Slide the object down/forward until every grip is >= 62 % of arm length from its shoulder
      for (let it = 0; it < 20 && o.hands; it++) { let tight = false;
        for (const [h, gname] of Object.entries(o.hands)) { const I = ITEMS[o.item], gp = I.grips[gname] || I.grips.main, gx = gname === 'L' || gname === 'R' ? gp[0] : gp[0] * f;
          if (len(sub(add(P, rot(V(gx, gp[1]), o.ang)), Fr.sh[HI(h)])) < (B.upper + B.fore) * 0.62) tight = true; }
        if (!tight) break; P = add(P, V(f * 6, 14)); }
      o.P = P; }
    for (const o of objs) if (o.tipTo && o.tipTo.abs) { const I = ITEMS[o.item], T = V(...o.tipTo.abs); o.ang = (I.angle || 0) * (f || 1);
      if (I.tip[0] === 0 && I.tip[1] > 0) { const C = V((Fr.sh[0].x + Fr.sh[1].x) / 2, (Fr.sh[0].y + Fr.sh[1].y) / 2);   // a tool dipped into something (spoon in a pot): its handle leans back TOWARD the body, never away
        o.ang = Math.max(-0.5, Math.min(0.5, Math.atan2(C.x - T.x, T.y - C.y))); }   // stir with the spoon fairly upright: the hand stays over the pot, never at the face
      o.P = sub(T, rot(V(I.tip[0], I.tip[1]), o.ang)); o.tipAt = T; }
    for (const o of objs) if (o.tipTo && !o.tipTo.abs) { const I = ITEMS[o.item], tgt = objs.find(x => x.item === o.tipTo.item);
      if (!tgt) { issues.push(`${o.item}: writes on '${o.tipTo.item}' but nothing holds or supports it`); o.P = Fr.at(f * 120, B.torso * 0.5); continue; }
      const pt = ITEMS[tgt.item].points?.[o.tipTo.point] || [0, 0], T = add(tgt.P, rot(V(pt[0] * f, pt[1]), tgt.ang));
      o.ang = (I.angle || 0) * f; o.P = sub(T, rot(V(I.tip[0], I.tip[1]), o.ang)); o.tipAt = T; }
    for (const o of objs) for (const [h, gname] of Object.entries(o.hands || {})) { const I = ITEMS[o.item];
      const gp = I.grips[gname] || I.grips.main; const gx = (o.item === 'pen' ? gp[0] : (gname === 'L' || gname === 'R' ? (BACK ? -gp[0] : gp[0]) : gp[0] * f));   // back view: own-left grip is on the picture-left
      handT[HI(h)] = add(o.P, rot(V(gx, gp[1]), o.ang)); }
  }
  placeObjects(frame(lean, drop));
  const arm = B.upper + B.fore - 4;
  for (let it = 0; it < 60; it++) {
    const F = frame(lean, drop); let worst = 0, dir = 0; resolveTargets(F); if (objs.length) placeObjects(F);
    // only targets BELOW the shoulders make the body bend; raised or far targets just get a straight arm toward them
    for (let k = 0; k < 2; k++) { if (typeof want[k] === 'string' || handT[k].y < F.sh[k].y + 20) continue; /* landmarks move with the body: never bend for them */ const d = len(sub(handT[k], F.sh[k])) - arm; if (d > worst) { worst = d; dir = Math.sign(handT[k].x - F.sh[k].x) || f; } }
    if (worst <= 0) break;
    if (act.sit !== undefined) break;
    const maxLean = act.maxLean ?? 0.75, maxDrop = act.maxDrop ?? B.thigh * 1.3;   // squat-style actions keep the back up and sink the hips instead
    if (Math.abs(lean) < maxLean) lean += dir * 0.03;                 // hinge at the hips first...
    if (Math.abs(lean) > Math.min(0.35, maxLean * 0.8) && drop < maxDrop) drop += 6;   // ...then bend the knees to get lower
    else if (Math.abs(lean) >= maxLean && drop >= maxDrop) { issues.push('hand target out of reach'); break; }
  }
  // feet must stay planted: lower the hips until both feet are within leg reach (unless jumping / lifting a foot)
  for (let it = 0; it < 40 && act.sit === undefined && !act.air && !act.kneel; it++) {
    const Fh = frame(lean, drop); let bad = false;
    for (let k = 0; k < 2; k++) { if ((act.footLift || [0, 0])[k]) continue; const H = Fh.at((k ? 1 : -1) * B.tw * 0.17 * (f > 0 ? 1 : -1), 16); if (len(sub(feet[k], H)) > B.thigh + B.shin - 3) bad = true; }
    if (!bad) break; drop += 5;
  }
  const F = frame(lean, drop), { hip, up, at } = F;
  if (objs.length) { placeObjects(F);
    const task = objs.find(o => o.tipTo) || objs.find(o => !ITEMS[o.item].tool);
    if (task && !(s.pose && s.pose.gaze)) { const hd = add(at(0, B.torso), mul(up, B.ry * 0.6)), d = sub(task.tipAt || task.P, hd), L = len(d) || 1;
      act.gaze = [d.x / L, -d.y / L]; if (d.y > 40) act.headDown = Math.min(0.28, d.y / 900); } }
  resolveTargets(F); if (objs.length) placeObjects(F);   // final targets on the final body
  if (BL) { const wA = BL.A.hands.map(h => typeof h === 'string' ? h : V(400 + h[0] * f, GROUND - h[1])); if (f < 0) wA.reverse();
    for (let j = 0; j < 2; j++) { if (roled.has(j) || objs.some(o => o.hands && Object.keys(o.hands).some(h => HI(h) === j))) continue;   // a hand holding / doing something keeps its job
      const pA = typeof wA[j] === 'string' ? lm(wA[j], j, F) : wA[j]; const kh = s.blend.kHand ? s.blend.kHand[f > 0 ? 1 - j : j] : BL.k; handT[j] = V(BL.mix(pA.x, handT[j].x, kh), BL.mix(pA.y, handT[j].y, kh)); } }   // the far hand trails (follow-through)
  const neck = at(0, B.torso);
  const headDown = act.headDown ?? (act.ground ? 0.2 : 0);
  const head = add(add(neck, mul(up, B.ry * 0.6)), V(f * B.r * headDown * 0.6 + (BACK || SIDE_V ? 0 : f) * B.rx * 0.1, B.r * headDown * 0.5));   // 3/4: head leads toward the facing side
  // --- legs (behind the torso). Knees bend toward the facing side; kneeling puts the back knee on the ground.
  const long = LONG[o.garment] && o.hem !== 'knee', knee = o.hem === 'knee' ? 0.6 : (KNEE[o.garment] || 0);   // outfit.hem: 'knee' shows the stick legs (the refs have both: floor-length dresses and knee-length coats)
  const legCol = o.pants;
  for (let k = 0; k < 2; k++) {
    const H = at((k ? 1 : -1) * B.tw * 0.17 * (f > 0 ? 1 : -1), 16);
    let foot = feet[k];
    if (act.sit !== undefined) foot = V(hip.x + f * (B.thigh + 20) + (k ? 14 : -14), GROUND);
    if (act.kneel && k === 0) foot = V(hip.x - f * B.shin * 0.9, GROUND);
    const { E, T, reached } = ik(H, foot, B.thigh, B.shin, -f);
    if (!reached && !act.air && act.sit === undefined && !(act.footLift || [0, 0])[k]) issues.push('foot off the ground');   // seated: feet may dangle
    if (legCol) { noodle(g, H, E, T, B.limb * 2.3); g.save(); g.lineWidth = B.limb * 1.7; g.strokeStyle = legCol; g.lineCap = 'round'; g.beginPath(); g.moveTo(H.x, H.y); g.quadraticCurveTo(2 * E.x - (H.x + T.x) / 2, 2 * E.y - (H.y + T.y) / 2, T.x, T.y); g.stroke(); g.restore(); }
    else noodle(g, H, E, T, B.limb);
    shoe(g, T, f, B.limb * 1.55, o.shoes || INK);
  }
  // --- arms (back one first)
  const hands = [], glows = [];   // glows: canvas points of light-emitting props (only these may bloom)
  const drawArm = (k) => {
    // natural elbow: of the two IK solutions take the LOWER elbow (elbows hang down / out), unless the action asks otherwise
    const a = ik(F.sh[k], handT[k], B.upper, B.fore, 1), b = ik(F.sh[k], handT[k], B.upper, B.fore, -1);
    const out = (x) => Math.abs(x.E.x - F.hip.x), low = handT[k].y > F.sh[k].y - 10;   // hand below the shoulder?
    const score = (x) => x.E.y + (act.bendArms === -1 ? 3 : low && ['side', 'hang', 'hip', 'shaft'].includes(want[k]) ? 0.6 : 0) * out(x);   // elbows hang low; only hanging/hip hands bow outward                        // elbows hang low; low hands also a bit outward
    let { E, T, reached } = score(a) > score(b) ? a : b;
    if (!reached && typeof want[k] !== 'string' && handT[k].y >= F.sh[k].y + 20) issues.push(`hand ${k} short of ground target`);
    const u1 = sub(F.sh[k], E), u2 = sub(T, E), ang = Math.acos(clamp((u1.x * u2.x + u1.y * u2.y) / ((len(u1) * len(u2)) || 1), -1, 1));
    if (ang < (HEADMARKS.includes(want[k]) ? 0.24 : 0.6)) issues.push(`${k ? 'L (picture-right)' : 'R (picture-left)'} arm folded into a zig-zag (elbow ${Math.round(ang * 57)}°): move the hand target away from the shoulder`);
    noodle(g, F.sh[k], E, T, B.limb);
    const SL = { coat: 'long', suit: 'long', sweater: 'long', turtleneck: 'long', robe: 'long', armor: 'long', uniform: 'long', shirt: 'short', tee: 'short', dress: 'short', gown: 'short', overalls: 'short', vest: 'none', 'apron-dress': 'short' }[o.garment] || 'short';
    const slc = o.sleeve || (o.garment === 'overalls' || o.garment === 'vest' ? (o.shirt || '#f2ede4') : o.garment === 'dress' && o.top ? o.top : o.color);
    if (SL !== 'none' && o.sleeves !== false) {            // sleeve over the arm: ink rim + cloth colour + cuff line
      const mid = (A, B2, t) => add(A, mul(sub(B2, A), t)), end = SL === 'long' ? mid(E, T, 0.82) : mid(F.sh[k], E, 0.55);
      const path = () => { g.beginPath(); g.moveTo(F.sh[k].x, F.sh[k].y); if (SL === 'long') { g.quadraticCurveTo(E.x, E.y, end.x, end.y); } else g.lineTo(end.x, end.y); };
      path(); g.lineCap = 'round'; g.lineWidth = B.limb * 3.3; g.strokeStyle = INK; g.stroke(); path(); g.lineWidth = B.limb * 2.2; g.strokeStyle = slc; g.stroke();
      const dv = sub(end, SL === 'long' ? E : F.sh[k]), L = len(dv) || 1, nx = -dv.y / L, ny = dv.x / L;
      g.beginPath(); g.moveTo(end.x + nx * B.limb * 1.6, end.y + ny * B.limb * 1.6); g.lineTo(end.x - nx * B.limb * 1.6, end.y - ny * B.limb * 1.6); ink(g, 4);
    }
    hand(g, T, sub(T, E), shape[k], B.limb, (T.x < 400 ? 1 : -1)); return T; };
  const back = f > 0 ? 0 : 1, front = 1 - back;
  // draw order: a passive hand behind the body; any active hand (gesture, wave, point, holding, raised) in front of it
  const objHand = (k) => objs.some(o => Object.keys(o.hands || {}).some(h => HI(h) === k));
  const active = (k) => shape[k] !== 'fist' || hold[k] || objHand(k) || handT[k].y < F.sh[k].y - 30;
  const behind = BACK ? [0, 1] : [0, 1].filter(k => k === back && !active(k)), inFront = [0, 1].filter(k => !behind.includes(k));   // back view: arms/props are in FRONT of the character = behind the card
  if (BACK) for (const o of objs) { g.save(); g.translate(o.P.x, o.P.y); g.rotate(o.ang); ITEMS[o.item].draw(g, o); g.restore(); }   // behind the body when seen from the back
  for (const k of behind) { hands[k] = drawArm(k); if (hold[k]) { const P = PROPS[hold[k]]; P.draw(g, hands[k], f, s.holdOpts || {}); if (P.glow) glows.push(add(hands[k], V(P.glow[0], P.glow[1]))); } }
  // --- torso garment
  const groundY = GROUND - hip.y;
  const bottom = long ? groundY + 4 : knee ? Math.min(groundY * knee + 40, groundY) : 16;
  const T = B.torso, w = B.tw / 2;
  const bodyPath = () => { g.save(); g.translate(hip.x, hip.y); g.rotate(lean); g.beginPath();
    const flare = long ? 1.25 : knee ? 1.1 : 1;
    const q3 = (BACK || SIDE_V ? 0 : f), bL = q3 < 0 ? 1.07 : q3 > 0 ? 0.94 : 1, bR = q3 > 0 ? 1.07 : q3 < 0 ? 0.94 : 1;   // 3/4: belly side rounder, back side straighter
    g.moveTo(-w * 0.76, -T + 34); g.bezierCurveTo(-w * 0.98 * bL, -T * 0.55, -w * 1.08 * flare * bL, bottom * 0.4 - 30, -w * 0.92 * flare, bottom - 12);
    g.quadraticCurveTo(0, bottom + (long ? 10 : 28), w * 0.92 * flare, bottom - 12); g.bezierCurveTo(w * 1.08 * flare * bR, bottom * 0.4 - 30, w * 0.98 * bR, -T * 0.55, w * 0.76, -T + 34);
    g.quadraticCurveTo(0, -T - 20, -w * 0.76, -T + 34); g.closePath(); g.restore(); };
  const inBody = (fn) => { g.save(); bodyPath(); g.clip(); g.translate(hip.x, hip.y); g.rotate(lean); fn(); g.restore(); };
  bodyPath(); g.fillStyle = o.color; g.fill();
  const G = o.garment;
  inBody(() => {
    if (o.top) { g.fillStyle = o.top; g.fillRect(-w * 2, -T - 40, w * 4, T * 0.48); }
    if (!BACK && (G === 'suit' || G === 'coat')) { g.fillStyle = o.shirt || '#f2ede4'; g.beginPath(); g.moveTo(-w * 0.32, -T - 20); g.lineTo(0, -T * 0.35); g.lineTo(w * 0.32, -T - 20); g.fill(); if (o.tie !== false) { g.fillStyle = o.tie || '#a02020'; g.beginPath(); g.moveTo(-10, -T + 8); g.lineTo(10, -T + 8); g.lineTo(14, -T * 0.42); g.lineTo(0, -T * 0.34); g.lineTo(-14, -T * 0.42); g.closePath(); g.fill(); } g.beginPath(); g.moveTo(-w * 0.32, -T - 20); g.lineTo(0, -T * 0.35); g.lineTo(w * 0.32, -T - 20); ink(g, 4); }
    if (G === 'vest') { g.fillStyle = o.shirt || '#f2ede4'; g.fillRect(-w * 2, -T - 40, w * 4, T * 0.2); g.beginPath(); g.moveTo(-w * 0.4, -T - 20); g.lineTo(0, -T * 0.4); g.lineTo(w * 0.4, -T - 20); g.fill(); }
    if (!BACK && G === 'overalls') { g.fillStyle = o.shirt || '#e8c040'; g.fillRect(-w * 2, -T - 40, w * 4, T * 0.5); g.fillStyle = o.color; g.fillRect(-w * 0.5, -T * 0.62, w, T); for (const k of [-1, 1]) { g.fillRect(k * w * 0.4 - 8, -T - 30, 16, T * 0.4); } g.beginPath(); g.rect(-w * 0.5, -T * 0.62, w, T * 0.4); ink(g, 4); }
    if (!BACK && (G === 'apron-dress' || o.apron)) { g.fillStyle = o.apron || '#f0e6d2'; g.beginPath(); g.roundRect(-w * 0.58, -T * 0.5, w * 1.16, long ? T * 0.6 + groundY : bottom + T * 0.5 - 6, 30); g.fill(); ink(g, 4); }
    if (G === 'robe' || o.sash) { g.fillStyle = o.sash || '#e0b040'; g.save(); g.rotate(-0.12); g.fillRect(-w * 1.5, -T * 0.32, w * 3, 26); g.restore(); }
    if (G === 'uniform' || o.belt) { g.fillStyle = o.belt || '#2a2020'; g.fillRect(-w * 1.5, -T * 0.16, w * 3, 22); g.fillStyle = '#d8b040'; g.fillRect(-14, -T * 0.16, 28, 22); }
    if (G === 'armor') { const gr = g.createLinearGradient(-w, 0, w, 0); gr.addColorStop(0, '#e0e4e8'); gr.addColorStop(1, '#6a7078'); g.fillStyle = gr; g.fillRect(-w * 2, -T - 40, w * 4, T + 80); g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 4; for (let k = -T * 0.7; k < 0; k += T * 0.22) { g.beginPath(); g.moveTo(-w * 1.2, k); g.quadraticCurveTo(0, k + 18, w * 1.2, k); g.stroke(); } }
  });
  paint(g, bodyPath, { x: hip.x + up.x * (T - bottom) * 0.5, y: hip.y + up.y * (T - bottom) * 0.5, w: w * 1.05, h: (T + bottom) * 0.5, ang: lean },
    { light: s.light * f, shadow: o.shade, pattern: o.pattern, patCol: o.patCol, neck: true });
  inBody(() => {
    if (o.collar || G === 'turtleneck' || G === 'sweater') { g.fillStyle = o.collar || o.color; g.fillRect(-w * 2, -T - 40, w * 4, 72); g.strokeStyle = 'rgba(0,0,0,.25)'; g.lineWidth = 3; for (let k = -w; k < w; k += 10) { g.beginPath(); g.moveTo(k, -T - 30); g.lineTo(k, -T + 30); g.stroke(); } g.beginPath(); g.moveTo(-w, -T + 32); g.lineTo(w, -T + 32); ink(g, 3); }
    if (BACK) { g.fillStyle = 'rgba(0,0,0,.22)'; g.beginPath(); g.ellipse(0, -T + 6, w * 0.45, 22, 0, 0, Math.PI); g.fill();   // back of the collar
      if (['coat', 'suit', 'uniform', 'robe'].includes(G)) { g.beginPath(); g.moveTo(0, -T + 30); g.lineTo(0, 40); ink(g, 3); }      // centre back seam / vent
      if (G === 'overalls') { g.fillStyle = o.shirt || '#e8c040'; g.fillRect(-w * 2, -T - 40, w * 4, T * 0.62); g.fillStyle = o.color; g.fillRect(-w * 0.55, -T * 0.42, w * 1.1, 30); g.strokeStyle = o.color; g.lineWidth = 16; for (const k of [-1, 1]) { g.beginPath(); g.moveTo(k * w * 0.45, -T); g.lineTo(-k * w * 0.2, -T * 0.4); g.stroke(); } }
      if (o.apron || G === 'apron-dress') { g.fillStyle = o.apron || '#f0e6d2'; g.fillRect(-w * 1.2, -T * 0.42, w * 2.4, 14); for (const k of [-1, 1]) { g.beginPath(); g.ellipse(k * 22, -T * 0.4, 22, 12, k * 0.4, 0, Math.PI * 2); g.fill(); ink(g, 3); } } }
    if (!BACK && G === 'shirt' && !o.collar) { g.fillStyle = o.shirtCollar || 'rgba(255,255,255,.0)'; g.beginPath(); g.moveTo(-34, -T + 4); g.lineTo(0, -T + 40); g.lineTo(34, -T + 4); ink(g, 4); }
  });
  if (!BACK && o.buttons) for (let i = 0; i < o.buttons; i++) { const P = at((BACK || SIDE_V ? 0 : f) * w * 0.22, T - 70 - i * 40); dot(g, P, 7, '#f3e6cc'); ink(g, 2.5); }
  if (!BACK && o.pocket) { const P = at(-s.light * f * w * 0.42, 50); g.save(); g.translate(P.x, P.y); g.rotate(lean); g.beginPath(); g.roundRect(-22, -20, 44, 38, 6); g.fillStyle = o.pocket; g.fill(); ink(g, 4); g.restore(); }
  if (!BACK && o.badge) { const P = at(f * w * 0.4, T - 90); dot(g, P, 15, o.badge); ink(g, 3); }
  bodyPath(); ink(g, B.r * 0.095);
  g.save(); g.translate(SHADE.x * 1.4, SHADE.y * 1.4); bodyPath(); ink(g, B.r * 0.08); g.restore();   // shadow-side weight
  g.save(); g.beginPath(); g.rect(0, hip.y - 40, CW, CH); g.clip(); bodyPath(); ink(g, B.r * 0.13); g.restore();   // heavier lower outline
  if (!BACK) for (const o of objs) { g.save(); g.translate(o.P.x, o.P.y); g.rotate(o.ang); if (!ITEMS[o.item].tool && f < 0) g.scale(1, 1); ITEMS[o.item].draw(g, o); g.restore(); }
  // --- front arm + prop
  for (const k of inFront) { hands[k] = drawArm(k); if (hold[k]) { const P = PROPS[hold[k]]; P.draw(g, hands[k], f, s.holdOpts || {}); if (P.glow) glows.push(add(hands[k], V(P.glow[0], P.glow[1]))); } }
  // --- character-logic validator (geometry, verb-agnostic)
  for (const o of objs) {
    for (const [h, gname] of Object.entries(o.hands || {})) { const k = HI(h), d = len(sub(hands[k], handT[k]));
      if (d > 12) issues.push(`${h} hand (${h === 'L' ? 'picture-right' : 'picture-left'}) misses the ${gname} grip of ${o.item} by ${Math.round(d)} px`); }
    const supported = Object.keys(o.hands || {}).length || ['table', 'ground', 'lap'].includes(o.at) || Array.isArray(o.at);
    if (!supported) issues.push(`${o.item} floats: no hand holds it and nothing supports it`);
  }
  for (const k of [0, 1]) { const S = F.sh[k], T = hands[k], { E } = ik(S, handT[k], B.upper, B.fore, 1);
    if (!BACK && len(sub(T, head)) < B.rx * 0.85 && !HEADMARKS.includes(want[k]))   /* back view: the arm is legitimately behind the head */ issues.push(`hand ${k ? 'L (picture-right)' : 'R (picture-left)'} is inside the head`); }
  const com = (hip.x + at(0, B.torso).x * 1.4 + head.x) / 3.4, fx0 = Math.min(...feet.map(p => p.x)) - 70, fx1 = Math.max(...feet.map(p => p.x)) + 70;
  if (!act.air && !act.lie && act.sit === undefined && !['run', 'fall', 'push', 'pull'].includes(s.action) && (com < fx0 || com > fx1)) issues.push('off balance: body weight is outside the feet');
  // --- head: wide ellipse, warm crescent, brushy outline heavier at the bottom
  const tilt = lean * 0.25 + (act.headTilt || 0), { rx, ry } = B;
  // hand-drawn asymmetry (seeded per character so it stays the same every shot): lumpy outline, uneven features
  let sd = [...JSON.stringify([s.seed ?? '', o.color, s.skin])].reduce((a, ch) => (a * 31 + ch.charCodeAt(0)) >>> 0, 7);
  const rnd = () => ((sd = (sd * 1664525 + 1013904223) >>> 0) / 4294967296);
  const A = { p1: rnd() * 6.3, p2: rnd() * 6.3, a2: 0.025 + rnd() * 0.02, a3: 0.012 + rnd() * 0.015, chin: (rnd() - 0.5) * 0.08,
    eyeK: 0.9 + rnd() * 0.12, eyeDy: (rnd() - 0.5) * 7, browDy: (rnd() - 0.5) * 8, browA: (rnd() - 0.5) * 0.25, mouthDx: (rnd() - 0.5) * 12, mouthA: (rnd() - 0.5) * 0.12 };
  const headPath = () => { g.beginPath(); for (let i = 0; i <= 72; i++) { const t = i / 72 * Math.PI * 2;
      const k = 1 + A.a2 * Math.sin(2 * t + A.p1) + A.a3 * Math.sin(3 * t + A.p2) + (Math.sin(t) > 0 ? A.chin * Math.sin(t) * Math.cos(t) : 0); // sin(t)>0 = lower half
      const px = Math.cos(t) * rx * k, py = Math.sin(t) * ry * k * (Math.sin(t) < 0 ? 0.97 : 1); // slightly flatter crown
      const X = head.x + px * Math.cos(tilt) - py * Math.sin(tilt), Y = head.y + px * Math.sin(tilt) + py * Math.cos(tilt);
      i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); };
  if (s.hairBack) s.hairBack(g, head.x, head.y, rx, ry, f);
  headPath(); g.fillStyle = s.skin; g.fill();
  g.save(); headPath(); g.clip(); g.filter = 'blur(9px)';
  g.globalAlpha = 0.8; g.fillStyle = s.skinShade; g.beginPath(); g.ellipse(head.x - s.light * f * rx * 0.55, head.y + ry * 0.5, rx * 0.95, ry * 0.68, 0, 0, Math.PI * 2); g.fill();
  if (em.tint) { g.globalAlpha = 1; g.fillStyle = em.tint; g.fillRect(head.x - rx, head.y - ry, rx * 2, ry * 2); }
  g.globalAlpha = 1; g.fillStyle = 'rgba(255,255,255,.5)'; g.beginPath(); g.ellipse(head.x + s.light * f * rx * 0.35, head.y - ry * 0.45, rx * 0.35, ry * 0.24, 0, 0, Math.PI * 2); g.fill();
  g.filter = 'none'; g.restore();
  headPath(); ink(g, B.r * 0.09);
  g.save(); g.translate(SHADE.x * 1.4, SHADE.y * 1.2); headPath(); ink(g, B.r * 0.07); g.restore();   // shadow-side weight
  g.save(); headPath(); g.clip(); g.translate(0, 3); headPath(); g.restore(); g.save(); g.beginPath(); g.rect(0, head.y + ry * 0.2, CW, CH); g.clip(); headPath(); ink(g, B.r * 0.13); g.restore(); // heavier lower outline
  if (BACK && !(s.hair && s.hair.views)) { g.save(); headPath(); g.clip(); g.fillStyle = s.hairColor || '#4a3020'; g.fillRect(head.x - rx * 1.2, head.y - ry * 1.2, rx * 2.4, ry * (s.bald ? 0 : 1.85)); g.restore(); headPath(); ink(g, B.r * 0.09); }
  if (s.hair) s.hair(g, head.x, head.y, rx, ry, BACK ? -f : f, BACK, SIDE_V);
  if (!BACK) {
  // --- face: features shift toward the facing side and toward the gaze
  const gz = act.gaze || [0, 0], fx = head.x + (BACK || SIDE_V ? 0 : f) * rx * 0.24 + gz[0] * rx * 0.08, fy = head.y + gz[1] * -ry * 0.08;
  const ex = rx * (BACK || SIDE_V ? 0.33 : 0.29), ey = fy - ry * 0.02;
  for (const k of [-1, 1]) {
    if (SIDE_V && k !== f) continue;
    const far = !SIDE_V && k !== f;   // the eye on the far side of a 3/4 face
    const x = SIDE_V ? head.x + f * rx * 0.45 : fx + k * ex * (far ? 0.85 : 1), y = ey + (k > 0 ? A.eyeDy : 0) - (far ? 4 : 0), px = gz[0] * 7, py = -gz[1] * 6;
    g.save(); g.translate(x, y); const ek = (k > 0 ? A.eyeK : 1) * (far ? 0.86 : 1.04); g.scale(ek, ek); g.translate(-x, -y);
    if (em.eyes === 'dot') { g.beginPath(); g.ellipse(x + px, y + py, 10, 14, 0, 0, Math.PI * 2); g.fillStyle = INK; g.fill(); g.beginPath(); g.arc(x + px + 3, y + py - 5, 3, 0, 7); g.fillStyle = '#fff'; g.fill(); }
    if (em.eyes === 'wide') { g.beginPath(); g.ellipse(x, y, 20, 24, 0, 0, Math.PI * 2); g.fillStyle = '#fff'; g.fill(); ink(g, 4.5); dot(g, V(x + px, y + py), 7); }
    if (em.eyes === 'lid') { g.beginPath(); g.ellipse(x, y + 4, 26, 17, 0, 0, Math.PI * 2); g.fillStyle = '#fff'; g.fill(); g.save(); g.clip(); dot(g, V(x + px, y + 9 + py * 0.5), 9); g.fillStyle = s.skin; g.fillRect(x - 28, y - 16, 56, 18); g.restore();
      g.beginPath(); g.ellipse(x, y + 4, 26, 17, 0, 0, Math.PI * 2); ink(g, 4.5); g.beginPath(); g.moveTo(x - 26, y + 2); g.lineTo(x + 26, y + 2); ink(g, 6); }
    if (em.eyes === 'closed') { g.beginPath(); g.moveTo(x - 20, y + 4); g.quadraticCurveTo(x, y - 4, x + 20, y + 4); ink(g, 6); }
    g.restore();
    const a = em.brows[k < 0 ? 0 : 1] + (k > 0 ? A.browA : 0), by = y - 34 + (k > 0 ? A.browDy : 0); g.beginPath(); g.moveTo(x - 24, by - a * k * 10); g.quadraticCurveTo(x, by - 4 - a * k * 2, x + 24, by + a * k * 10); ink(g, 10);
  }
  const my = fy + ry * 0.42, mx = SIDE_V ? head.x + f * rx * 0.62 : fx + f * 4 + A.mouthDx;
  g.save(); g.translate(mx, my); g.rotate(A.mouthA); g.translate(-mx, -my);
  const M = em.mouth;
  if (M === 'flat') { g.beginPath(); g.moveTo(mx - 20, my); g.lineTo(mx + 20, my); ink(g, 6); }
  if (M === 'smile') { g.beginPath(); g.arc(mx, my - 14, 24, 0.3, Math.PI - 0.3); ink(g, 6); }
  if (M === 'smirk') { g.beginPath(); g.moveTo(mx - 22, my + 2); g.quadraticCurveTo(mx + 6, my + 8, mx + f * 24, my - 8); ink(g, 6); }
  if (M === 'frown') { g.beginPath(); g.arc(mx, my + 16, 22, Math.PI * 1.15, Math.PI * 1.85); ink(g, 6); }
  if (M === 'wavy') { g.beginPath(); g.moveTo(mx - 24, my); for (let k = 0; k < 4; k++) g.quadraticCurveTo(mx - 18 + k * 12, my + (k % 2 ? 8 : -8), mx - 12 + k * 12, my); ink(g, 5); }
  if (M === 'open' || M === 'o') { g.beginPath(); g.ellipse(mx, my, M === 'o' ? 14 : 17, M === 'o' ? 18 : 21, 0, 0, Math.PI * 2); g.fillStyle = '#3a1418'; g.fill(); ink(g, 5); if (M === 'open') { g.beginPath(); g.ellipse(mx, my + 10, 10, 6, 0, 0, Math.PI * 2); g.fillStyle = '#d9636b'; g.fill(); } }
  if (M === 'grin' || M === 'teeth') { g.beginPath(); g.moveTo(mx - 40, my - 8); g.quadraticCurveTo(mx, my + (M === 'grin' ? 34 : 18), mx + 40, my - 8); g.closePath(); g.fillStyle = '#fff'; g.fill(); ink(g, 5); if (M === 'teeth') for (let k = -24; k <= 24; k += 12) { g.beginPath(); g.moveTo(mx + k, my - 6); g.lineTo(mx + k, my + 10); ink(g, 2); } }
  g.restore();
  if (s.mustache) { g.beginPath(); g.ellipse(mx - 21, my - 20, 30, 15, -0.3, 0, Math.PI * 2); g.ellipse(mx + 21, my - 20, 30, 15, 0.3, 0, Math.PI * 2); g.fillStyle = s.mustache === true ? INK : s.mustache; g.fill(); }
  if (s.beard) { g.beginPath(); g.ellipse(mx, my + 18, rx * 0.6, ry * 0.4, 0, 0, Math.PI); g.fillStyle = s.beard; g.fill(); ink(g, 4); }
  if (s.glasses) for (const k of [-1, 1]) { g.beginPath(); g.arc(fx + k * ex, ey + 2, 24, 0, 7); ink(g, 5); }
  if (s.blush !== false && !SIDE_V) for (const k of [-1, 1]) { g.save(); g.filter = 'blur(6px)'; g.beginPath(); g.ellipse(fx + k * ex * 1.25, ey + ry * 0.3, 20, 11, 0, 0, Math.PI * 2); g.fillStyle = 'rgba(235,110,110,.22)'; g.fill(); g.restore(); }
  if (s.lashes) for (const k of [-1, 1]) { if (SIDE_V && k !== f) continue; const x = (SIDE_V ? head.x + f * rx * 0.45 : fx + k * ex) + k * 10, y = ey - 8; for (const d of [0, 7]) { g.beginPath(); g.moveTo(x + k * d, y + d * 0.3); g.lineTo(x + k * (d + 9), y - 9 + d * 0.5); ink(g, 3.5); } }
  if (em.sweat || s.sweat) { const x = head.x + f * rx * 0.82, y = head.y - ry * 0.55; g.beginPath(); g.moveTo(x, y - 24); g.quadraticCurveTo(x + 18, y + 8, x, y + 14); g.quadraticCurveTo(x - 18, y + 8, x, y - 24); g.fillStyle = '#86cdf3'; g.fill(); ink(g, 3.5); }
  if (em.tears) for (const k of [-1, 1]) { g.beginPath(); g.ellipse(fx + k * ex, ey + 34, 6, 12, 0, 0, Math.PI * 2); g.fillStyle = '#86cdf3'; g.fill(); }
  }
  const gc = document.createElement('canvas'); gc.width = CW; gc.height = CH; const gg = gc.getContext('2d');
  for (const P of glows) { const gr = gg.createRadialGradient(P.x, P.y, 0, P.x, P.y, 48); gr.addColorStop(0, 'rgba(255,240,200,1)'); gr.addColorStop(0.5, 'rgba(255,180,90,.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); gg.fillStyle = gr; gg.fillRect(P.x - 50, P.y - 50, 100, 100); }
  c.glow = gc;
  c.anchors = { hands, feet, head, hip, view, glows, fx: [...(act.fx || []), ...(em.fx || [])] };
  c.issues = issues;
  return c;
}
