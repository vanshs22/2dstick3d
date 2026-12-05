// Procedural actions on the IK layer. Each action sets pelvis/torso/head and plants feet (leg IK) / places hands (arm IK) in WORLD space, so contact is solved, not faked.
// p: {t (s), w (0..1 blend-in), target:[x,y,z] world (reach/peek), hands:{L:Vector3,R:Vector3} world, seatH, dir}
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z), ease = (x) => x * x * (3 - 2 * x), clamp01 = (x) => Math.min(1, Math.max(0, x));
export const ACTIONS = ['idle', 'wave', 'point', 'shrug', 'crossed', 'hold', 'talk', 'squat', 'sit', 'reach', 'lift', 'carry', 'push', 'hide', 'peek', 'jump', 'fall'];
// stance of both feet in model space (x fwd, z right): where each foot is planted
function stance(ch, ik, { dx = 0.04, wide = 1, sx = 0 } = {}) { const k = ik.k, y = ik.restAnkle; return { L: V(dx * k + sx, y, -0.1015 * k * wide), R: V(dx * k + sx, y, 0.1015 * k * wide) }; }
export function pose(ch, ik, name, p = {}) {
  const k = ik.k, w = p.w ?? 1, t = p.t ?? 0, R = ch.root, toM = (v) => R.worldToLocal(v.clone()), toW = (v) => R.localToWorld(v.clone()), sw = ik.restPelvisY;
  ik.reset(); let pelY = sw, pelX = 0, lean = 0, roll = 0, headPitch = 0, headYaw = 0, st = stance(ch, ik), pole = V(1, 0, 0), feetLift = { L: 0, R: 0 }, armT = {};
  switch (name) {
    case 'wave': { lean = 0.02; const sh = ik.h.upper_arm_R; armT = { L: V(0.04, ik.t.forearm_L.y + 0.04, -0.3 * k), R: V(0.1 * k, sh.y + 0.34 * k, 0.32 * k + Math.sin(t * 7) * 0.09) }; break; }
    case 'point': { lean = 0.06; headYaw = 0; const sh = ik.h.upper_arm_R; armT = { L: V(0.04, ik.t.forearm_L.y + 0.04, -0.3 * k), R: V(0.5 * k, sh.y - 0.02, 0.2 * k) }; break; }
    case 'shrug': { const sh = ik.h.upper_arm_R; armT = { L: V(0.2 * k, sh.y - 0.3 * k, -0.5 * k), R: V(0.2 * k, sh.y - 0.3 * k, 0.5 * k) }; headYaw = 0.0; roll = 0.04; break; }
    case 'crossed': { const sh = ik.h.upper_arm_R; armT = { L: V(0.2 * k, sh.y - 0.3 * k, 0.1 * k), R: V(0.2 * k, sh.y - 0.33 * k, -0.1 * k) }; break; }
    case 'hold': { const sh = ik.h.upper_arm_R; armT = { L: V(0.04, ik.t.forearm_L.y + 0.04, -0.3 * k), R: V(0.14 * k, sh.y - 0.42 * k, 0.26 * k) }; break; }
    case 'talk': { const sh = ik.h.upper_arm_R, g = Math.sin(t * 3.1) * 0.5 + 0.5; armT = { L: V(0.04, ik.t.forearm_L.y + 0.04, -0.3 * k), R: V(0.3 * k, sh.y - 0.28 * k + g * 0.1, 0.3 * k) }; headYaw = 0.1 * Math.sin(t * 1.3); break; }
    case 'idle': { const b = Math.sin(t * 1.9) * 0.5 + 0.5; pelY = sw - 0.012 * k + b * 0.004 * k; lean = 0.02 * Math.sin(t * 0.9); armT = { L: V(0.04, ik.t.forearm_L.y + 0.04, -0.3 * k), R: V(0.04, ik.t.forearm_L.y + 0.04, 0.3 * k) }; break; }
    case 'squat': { const d = (p.depth ?? 0.62) * ease(clamp01(w)); pelY = sw - d * ik.len.legU * 1.6 * 0.5; pelX = -0.07 * k * d; lean = 0.55 * d; st = stance(ch, ik, { dx: 0.1, wide: 1.4 }); armT = { L: V(0.28 * k, pelY - 0.05, -0.15 * k), R: V(0.28 * k, pelY - 0.05, 0.15 * k) }; break; }
    case 'hide': { const d = ease(clamp01(w)); pelY = sw - 0.42 * k * d; pelX = -0.05 * k; lean = 0.45 * d; headPitch = 0.3; st = stance(ch, ik, { dx: 0.12, wide: 1.5 }); armT = { L: V(0.25 * k, pelY, -0.17 * k), R: V(0.25 * k, pelY, 0.17 * k) }; break; }
    case 'sit': { pole = V(0.25, 1, 0); const d = ease(clamp01(w)); pelY = (p.seatH ?? 0.45 * k) * d + sw * (1 - d) + 0.02; pelX = -0.14 * k * d; st = { L: V(0.42 * k * d + 0.04 * k * (1 - d), ik.restAnkle, -0.11 * k), R: V(0.42 * k * d + 0.04 * k * (1 - d), ik.restAnkle, 0.11 * k) }; armT = { L: V(0.18 * k, pelY + 0.13 * k, -0.17 * k), R: V(0.18 * k, pelY + 0.13 * k, 0.17 * k) }; break; }
    case 'peek': { const d = ease(clamp01(w)); roll = 0.38 * d * (p.dir ?? 1); pelX = 0.02 * k; headYaw = 0.35 * d * (p.dir ?? 1); st = stance(ch, ik, { wide: 1.2 }); break; }
    case 'jump': { const T = p.dur ?? 0.7, u = clamp01(t / T), h = (p.height ?? 0.5) * 4 * u * (1 - u); pelY = sw + h - 0.12 * k * Math.sin(Math.min(u, 1 - u) * Math.PI) * (u < 0.15 || u > 0.85 ? 1 : 0.3); const air = u > 0.12 && u < 0.88; st = stance(ch, ik); feetLift = air ? { L: Math.max(0, h) + 0.13 * k, R: Math.max(0, h) + 0.13 * k } : { L: 0, R: 0 }; lean = 0.1; armT = { L: V(0.1 * k, pelY + 0.5 * k, -0.35 * k), R: V(0.1 * k, pelY + 0.5 * k, 0.35 * k) }; break; }
    case 'fall': { const u = clamp01(t / (p.dur ?? 0.8)); pelY = sw - 0.1 * k * u; lean = 0.25 * u; st = stance(ch, ik, { dx: 0.2, wide: 1.8 }); feetLift = { L: 0.03, R: 0.0 }; armT = { L: V(0.1 * k, pelY + 0.55 * k, -0.45 * k), R: V(0.1 * k, pelY + 0.55 * k, 0.45 * k) }; break; }
    case 'reach': case 'lift': case 'carry': case 'push': { lean = name === 'lift' ? 0.3 : name === 'push' ? 0.25 : 0.05; if (name === 'lift') pelY = sw - 0.25 * k; st = stance(ch, ik, { dx: name === 'push' ? -0.12 : 0.04, wide: 1.25 }); if (name === 'push') st.R.x += 0.28 * k; break; }
  }
  // 1. pelvis, then ground under each planted foot (world sample), then lower pelvis until both legs reach (derived from leg length, not an offset)
  const gy = (mx, mz) => { const wp = toW(V(mx, 0, mz)); return ch.ground(wp.x, wp.z); };
  const plant = {}; for (const s of ['L', 'R']) { const q = st[s], wy = gy(q.x, q.z) + ik.restAnkle + feetLift[s]; plant[s] = toM(V(toW(q).x, wy, toW(q).z)); }
  const rootY = ch.pos.y, fl = Math.min(plant.L.y - feetLift.L, plant.R.y - feetLift.R) ; pelY += (name === 'jump' ? 0 : (fl - ik.restAnkle) * 0);   // plant is already in model space (root sits on the ground sample)
  const gAdj = name === 'jump' ? 0 : Math.min(plant.L.y - feetLift.L, plant.R.y - feetLift.R) - ik.restAnkle; ik.setPelvis(pelX, pelY + gAdj);
  for (let it = 0; it < 8; it++) { let over = 0; for (const s of ['L', 'R']) over = Math.max(over, ik.pos['thigh_' + s].distanceTo(plant[s]) - 0.985 * (ik.len.legU + ik.len.legL)); if (over <= 1e-4) break; ik.setPelvis(pelX, ik.tr.y + ik.h.pelvis.y - over * 1.1); }
  const zA = V(0, 0, 1), xA = V(1, 0, 0), yA = V(0, 1, 0); for (const [n, f] of [['spine', 0.45], ['chest', 0.55]]) { ik.rot(n, zA, -lean * f * w); ik.rot(n, xA, roll * f); }
  if (headYaw) ik.rot('head', yA, -headYaw); if (headPitch) ik.rot('head', zA, -headPitch);
  // 2. legs
  for (const s of ['L', 'R']) { ik.leg(s, plant[s], pole); ik.flatFoot(s); }
  // 3. arms: explicit world hand targets (p.hands) win, else the action's relaxed targets (model space)
  const hands = {}; for (const s of ['L', 'R']) { const T = p.hands && p.hands[s] ? toM(p.hands[s]) : armT[s] || null; if (T) { ik.arm(s, T); hands[s] = { target: toW(T), err: ik.hand(s).distanceTo(T) }; } }
  ik.commit(); const feet = {}; for (const s of ['L', 'R']) feet[s] = toW(plant[s]); return { feet, hands, footErr: { L: ik.foot('L').distanceTo(plant.L), R: ik.foot('R').distanceTo(plant.R) } }; }
