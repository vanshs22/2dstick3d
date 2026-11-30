#!/usr/bin/env node
// Patches OUR shading pass into a user's animated-shorts-kit copy (the kit itself is never committed; this script only inserts our own lines).
//   node tools/kit_patch_look.mjs <kitDir>      idempotent. Adds cloth/face form shading to every character card (reference: clothes carry a form shadow, soft folds, a rim light; heads read as spheres).
import fs from 'node:fs';
import path from 'node:path';
const KIT = path.resolve(process.argv[2] || '');
for (const DIR of ['chars', 'chars_full']) {   // the FULL look (REMOTION_LOOK=full, what the GPU renders) swaps chars_full in for chars: patch both tiers
const f = path.join(KIT, 'src/engine', DIR, 'charparts.ts');
if (!fs.existsSync(f)) { console.error('usage: kit_patch_look.mjs <kitDir>'); process.exit(2); }
let s = fs.readFileSync(f, 'utf8');
const done = s.includes('shadeCard(');
const FN = done ? '' : `
/** OUR PASS: form shading on a finished card (source-atop = only where the card is opaque). Key light upper left, cool shadow right, neck shadow, belly shadow, folds, rim. */
function shadeCard(c: HTMLCanvasElement, key: string) {
  const kind = key.startsWith('body:') ? 'body' : key.startsWith('head:') ? 'head' : key.startsWith('hat:') ? 'hat' : '';
  if (!kind) return;
  const g = c.getContext('2d')!, w = c.width, h = c.height; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop';
  const side = key.endsWith(':side'); let gr: CanvasGradient;
  if (kind === 'head') {
    gr = g.createRadialGradient(w * 0.38, h * 0.34, 0, w * 0.5, h * 0.5, w * 0.58); gr.addColorStop(0, 'rgba(255,255,255,0.16)'); gr.addColorStop(0.55, 'rgba(255,255,255,0)'); gr.addColorStop(1, 'rgba(80,45,120,0.13)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    gr = g.createLinearGradient(0, h * 0.62, 0, h * 0.98); gr.addColorStop(0, 'rgba(120,70,100,0)'); gr.addColorStop(1, 'rgba(120,70,100,0.10)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  } else {
    gr = g.createLinearGradient(w * 0.12, 0, w * 0.96, 0); gr.addColorStop(0, 'rgba(60,40,90,0)'); gr.addColorStop(0.5, 'rgba(60,40,90,0.10)'); gr.addColorStop(1, 'rgba(40,24,70,' + (kind === 'hat' ? 0.30 : 0.42) + ')'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  }
  if (kind === 'body') {
    gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(25,15,45,0.12)'); gr.addColorStop(0.2, 'rgba(25,15,45,0)'); gr.addColorStop(0.72, 'rgba(25,15,45,0)'); gr.addColorStop(1, 'rgba(25,15,45,0.30)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    let sd = 7; for (let i = 0; i < key.length; i++) sd = (sd * 31 + key.charCodeAt(i)) % 9973; const r = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
    g.strokeStyle = 'rgba(25,14,45,0.20)'; g.lineCap = 'round';   // soft folds: curved strokes across the cloth
    for (let i = 0; i < (side ? 3 : 5); i++) { const x = w * (0.22 + 0.56 * r()), y = h * (0.34 + 0.4 * r()), d = w * (0.12 + 0.1 * r()); g.lineWidth = w * (0.012 + 0.012 * r()); g.beginPath(); g.moveTo(x - d, y - d * 0.5); g.quadraticCurveTo(x, y + d * 0.35, x + d, y - d * 0.15); g.stroke(); }
    gr = g.createLinearGradient(0, 0, w * 0.1, 0); gr.addColorStop(0, 'rgba(255,236,210,0.26)'); gr.addColorStop(1, 'rgba(255,236,210,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);   // rim light on the lit edge
  }
  g.restore();
}
`;
if (!done) {
  s = s.replace("const inkS = (g: G, w = OUT", FN + "const inkS = (g: G, w = OUT");
  s = s.replace("g.scale(ppm, ppm); draw(g);\n", "g.scale(ppm, ppm); draw(g); shadeCard(c, key);\n");
  if (!s.includes('shadeCard(c, key)')) { console.error('mk() not found: kit version differs'); process.exit(1); }
  fs.writeFileSync(f, s); console.log('patched charparts.ts: shadeCard (body, head, hat)');
} else console.log('charparts.ts already patched');

// ---- rig.tsx: HANDS REACH WORLD TARGETS (props held by construction) ----
const rf = path.join(KIT, 'src/engine', DIR, 'rig.tsx'); let r = fs.readFileSync(rf, 'utf8');
if (r.includes('applyHands(')) console.log('rig.tsx already patched');
else {
  const HANDS = `/** OUR PASS: hands reach WORLD targets. A prop is drawn at the same world point, so it is in the fingers by construction (same billboard-corrected 2-bone IK as applyGrip). */
function applyHands(p: Pose, c: PersonP, view: View, dir: number, cam: THREE.Vector3, S: number) {
  const hs = c.hands!, k = hs.k ?? 1; if (k <= 0) return;
  const yaw = Math.atan2(cam.x - c.p[0], cam.z - c.p[2]), side = view === 'side', sq = Math.sqrt(p.sq), sx = dir * S / sq, sy = S * p.sq;
  const drop = (l: Leg) => SK.T * (1 - l[3]) * Math.cos(l[0]) + SK.S * Math.cos(l[0] + l[1]) + SK.FH;
  const hipY = Math.max(drop(p.lL), drop(p.lR)) + p.y, tr = -p.lean + p.tilt, right = [Math.cos(yaw), -Math.sin(yaw)];
  const local = (w: V3): [number, number] => {
    let wx = w[0], wy = w[1], wz = w[2];
    const nx = Math.sin(yaw), nz = Math.cos(yaw), den = (wx - cam.x) * nx + (wz - cam.z) * nz;
    if (Math.abs(den) > 1e-4) { const k2 = Math.min(3, Math.max(0.3, ((c.p[0] - cam.x) * nx + (c.p[2] - cam.z) * nz) / den)); wx = cam.x + (wx - cam.x) * k2; wz = cam.z + (wz - cam.z) * k2; wy = cam.y + (wy - cam.y) * k2; }
    wx -= c.p[0]; wz -= c.p[2];
    const x = (wx * right[0] + wz * right[1]) / sx - p.x, y = (wy + 0.03) / sy - hipY;
    return [x * Math.cos(-tr) - y * Math.sin(-tr), x * Math.sin(-tr) + y * Math.cos(-tr)];
  };
  const solve = (t: [number, number], s: number, shx: number, st: number): Arm => { const [u, e] = ik(s * t[0], t[1], s * shx, SK.SY * p.tsy + p.sh, SK.UA * st, SK.FA * st, side ? -1 : 1); return [u, e, 0]; };
  const pose = hs.pose ?? 'fist';
  if (hs.L) { p.aL = blendArm(p.aL, solve(local(hs.L), side ? 1 : -1, side ? -0.025 : -SK.SX, p.stL), k); p.hL = pose; }
  if (hs.R) { p.aR = blendArm(p.aR, solve(local(hs.R), 1, side ? 0.02 : SK.SX, p.stR), k); p.hR = pose; }
}

`;
  r = r.replace("/** ENGINE v1.1 CARRY:", HANDS + "/** ENGINE v1.1 CARRY:");
  r = r.replace("  hold?: {p: V3; ry: number; sc?: number; id?: number; k?: number};", "  hold?: {p: V3; ry: number; sc?: number; id?: number; k?: number};\n  /** OUR PASS: world targets for the hands (screen-left L / screen-right R), weight k, hand pose */\n  hands?: {L?: V3; R?: V3; k?: number; pose?: HandK};");
  r = r.replace("  if (c.hold && cam) applyGrip(p, c, view, dir, cam, L.scale ?? 1);", "  if (c.hold && cam) applyGrip(p, c, view, dir, cam, L.scale ?? 1);\n  if (c.hands && cam) applyHands(p, c, view, dir, cam, L.scale ?? 1);");
  if (!r.includes('applyHands(p, c, view')) { console.error('rig.tsx: computePose hook not found'); process.exit(1); }
  fs.writeFileSync(rf, r); console.log('patched rig.tsx: applyHands + PersonP.hands');
}

// ---- rig.tsx: KICK act (separate, idempotent) ----
{ let r2 = fs.readFileSync(rf, 'utf8'); if (!r2.includes('kick: (c) =>')) {
  r2 = r2.replace("| 'wink' | 'lookSide'", "| 'kick' | 'wink' | 'lookSide'").replace("const ACTS: Record<ActName, (c: Ctx) => Pose> = {", "const ACTS: Record<ActName, (c: Ctx) => Pose> = {\n  /** OUR PASS: a real kick: wind-up, one leg swings through (side view: thigh forward, front view: foot lifted), body leans back, settle */\n  kick: (c) => { const p = idle(c), u = Math.min(1, c.lf / 20), sw = Math.sin(Math.PI * Math.min(1, u * 1.15)) , wind = Math.sin(Math.PI * Math.min(1, u * 2)) * (u < 0.5 ? -0.25 : 0);\n    if (c.view === 'side') { p.lR = [1.15 * sw + wind, -0.25 * sw, 0, 0]; p.lL = [0.03, 0, 0, 0]; p.lean = -0.08 * sw; } else { p.lR = [0.035, 0, 0, 0.95 * sw]; p.tilt = -0.06 * sw; }\n    p.aL = blendArm(p.aL, armIK(0.22, 0.3, 1), 0.7 * sw); p.aR = blendArm(p.aR, armIK(-0.22, 0.3, 1), 0.7 * sw); return p; },",1);
  if (!r2.includes('kick: (c) =>')) { console.error('rig.tsx: ACTS not found'); process.exit(1); } fs.writeFileSync(rf, r2); console.log('patched rig.tsx: kick act'); } else console.log('kick act already patched'); }
}
