// STORYBOARD J: same story as G ("The Lost Lunch", real-world street), but characters are BoneDry-rigged volumetric 3D (walk/run clips + IK-planted feet and hands). One panel = 10 frames.
import { build as buildG, PANELS as PG } from './storyG_street.js';
import { Char3D, loadGlb } from '../web/char3d.js';
import { ACTIONS } from '../web/actions.js';
export const LOOK = { fixed: { exposure: 0.62, sat: 1.0 } };
export const PANELS = PG;
const EXPR = { happy: 'happy', talk: 'happy', laugh: 'excited', shocked: 'surprise', neutral: 'neutral', worried: 'nervous', angry: 'anger', excited: 'excited' };
export async function build(ctx) {
  const P = await buildG(ctx); window.__PASSES.inkPass.uniforms.strength.value = +(new URLSearchParams(location.search).get('ink') ?? 0.8);   // ref look: ink lines on the whole world for (const c of Object.values(ctx.cast)) c.visible = false;   // cards off; kept only as a layout reference
  const cast = await (await fetch('/assets/char3d/cast.json')).json(); ctx.c3 = {};
  for (const [n, key] of [['milo', 'milo'], ['zara', 'zara'], ['baker', 'baker']]) { const c0 = cast[key], ch = new Char3D(await loadGlb(c0.glb), { ground: (x, z) => ctx.W.height(x, z), name: n }); await ch.addClips(c0.glb.replace('.glb', '_run.glb')); ch.initIK(c0.spec, c0.bones); ch.addFace(c0.spec); ch.toon(); ch.spec = c0.spec; ch.bakeMotion('walk'); ch.bakeMotion('run'); ctx.scene.add(ch.root); ctx.c3[n] = ch; }
  const lb = new ctx.THREE.Mesh(new ctx.THREE.BoxGeometry(0.26, 0.16, 0.16), new ctx.THREE.MeshStandardMaterial({ color: '#c8402a', roughness: 0.5 })); lb.castShadow = true; ctx.scene.add(lb); ctx.lunch = lb; return P;
}
export function frame(ctx, f) {
  const k = Math.min(PANELS.length - 1, Math.floor(f / 10)), P = PANELS[k], c = P.cam, t = f / 30, sub = f % 10;
  ctx.lunch.visible = false;
  if (ctx.hideChars) { for (const ch of Object.values(ctx.c3)) ch.root.visible = false; ctx.W.snap(); ctx.applyCam(ctx.camera, { pos: c.pos, look: c.look, fov: c.fov, roll: 0 }); ctx.dof.focus.value = 5; return; }
  for (const [n, ch] of Object.entries(ctx.c3)) { const a = P.a[n]; ch.root.visible = !!a; if (!a) continue;
    const [x, z, yaw, act, emo] = a, heading = Math.PI / 2 - yaw; ch.place(x, z, heading);
    const run = k === 4 && n !== 'baker'; let action = act; if (act === 'walk') action = run ? 'run' : 'walk'; else if (act === 'stand') action = 'idle';
    if (action === 'walk' || action === 'run') { ch.grounding = true; ch.play(action); ch.setTime(0.12 * (k + 1) + sub * 0.04 + n.length * 0.07); }
    else { const hands = null; ch.doPose(ACTIONS.includes(action) ? action : 'idle', { t, w: 1, hands }); if (action === 'hold') { const hp = ch.root.localToWorld(ch.ik.hand('R')); ctx.lunch.visible = true; ctx.lunch.position.copy(hp).add({ x: 0, y: -0.02, z: 0 }); ctx.lunch.rotation.y = -heading; } }
    ch.face.setTarget(EXPR[emo] || 'neutral'); ch.face.cur = { ...ch.face.target }; ch.face.apply(); }
  ctx.W.snap(); ctx.applyCam(ctx.camera, { pos: c.pos, look: c.look, fov: c.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]);
}
