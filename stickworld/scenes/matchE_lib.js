// MATCH E/F: the two Blender skills (gigabyte-blender, history-bean-shorts) with Forma instead of Blender: Forma builds the furniture/windows/lamps,
// BoneDry-rigged 3D kids (gb) or flat bean cards (history-bean) act inside; three.js renders. Same 5 reference shots as rows B/Stick3D/Remotion.
import * as THREE from 'three';
import { HAIR } from '../web/char.js';
import { Char3D, loadGlb } from '../web/char3d.js';
import { EXPR } from '../web/face.js';
import { formaPutter } from './forma_sets.js';
import { toonWorld } from '../web/toonworld.js';
import { M, box, lights, tex, keep } from './match_lib.js';
const brick = () => tex(512, 512, (g, w) => { g.fillStyle = '#58b58a'; g.fillRect(0, 0, w, w); g.strokeStyle = '#3a8f68'; g.lineWidth = 3; for (let y = 0; y < 8; y++) { g.beginPath(); g.moveTo(0, y * 64); g.lineTo(w, y * 64); g.stroke(); for (let x = (y % 2) * 32; x < w; x += 64) { g.beginPath(); g.moveTo(x, y * 64); g.lineTo(x, y * 64 + 64); g.stroke(); } } });
const BEAN = (c, pants = '#2a2a3a') => ({ outfit: { garment: 'tee', color: c, pants }, hair: HAIR.short('#ffffff'), hairColor: '#ffffff', seed: c });
export const SHOTS = [
  { w: 'like', pos: [-3.4, 1.4, 6.5], look: [-7.0, 1.1, 2.6], fov: 55, a: { c1: [-7.4, 2.4, 1.0, 'stand', 'smug', 0.75], c2: [-6.2, 3.4, 0.6, 'stand', 'neutral'] } },
  { w: 'your coworkers', pos: [5.4, 1.4, 8], look: [0.5, 0.9, 0.5], fov: 68, a: { c3: [-1.2, 0.0, 0.3, 'stand', 'neutral'], c1: [1.2, -0.2, -0.2, 'stand', 'happy'], c2: [3.6, 2.8, 0.6, 'stand', 'neutral'] } },
  { w: 'Then', pos: [0.2, 1.15, 3.45], look: [0.2, 1.1, 2.4], fov: 54, a: { c1: [-0.45, 2.4, 0.1, 'stand', 'happy'], c2: [0.5, 2.4, -0.1, 'stand', 'happy'] } },
  { w: 'someone', pos: [4.6, 1.3, 8.8], look: [4.6, 1.3, 5.6], fov: 44, a: { boss: [4.6, 5.6, 0.0, 'stand', 'happy'] } },
  { w: 'walks', pos: [-3.5, 1.5, 6.0], look: [-1.2, 1.1, 0.6], fov: 60, a: { c1: [-1.2, 0.1, 0.4, 'stand', 'happy'], c2: [0.0, 0.0, -0.3, 'stand', 'neutral'] } },
];
export function story(style) {
  const gb = style === 'gb'; let put;
  const build = async (ctx) => {
    lights(ctx, gb ? { bg: 0xf0c8a0, sky: 0xffe0c0, ground: 0x5a4a80, hemi: 1.0, sun: 0xffb060, sunI: 3.0, pos: [-12, 4.5, 8] } : { bg: 0xe8e0d0, sky: 0xfff4e0, ground: 0x8a7a60, hemi: 1.4, sun: 0xffe8b8, sunI: 2.2, pos: [6, 10, 8] });
    ctx.W = { height: () => 0, snap() {} }; put = formaPutter(ctx, ctx.W, 'dayClean');
    box(ctx, 30, 0.2, 30, 0, -0.1, 0, gb ? 0x2a4cc8 : 0x3a5ac0);
    { const w = box(ctx, 0.3, 3.2, 30, -9, 1.6, 0, 0, { mat: keep(brick()), ud: { keep: 1 } }); w.receiveShadow = false; }
    box(ctx, 30, 3.2, 0.3, 0, 1.6, -9, 0xdfe8f6); box(ctx, 0.3, 3.2, 30, 12, 1.6, 0, 0xe6ecf6);
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { const x = -2 + c * 2.4, z = -2 + r * 3; await put('furniture', { kind: 'table', w: 1.8, d: 0.9, h: 0.76, seed: 6 }, x, z, { y: 0 }); await put('furniture', { kind: 'chair', w: 0.5, d: 0.5, h: 0.9, seed: 6 }, x, z + 0.9, { y: 0, yaw: Math.PI }); box(ctx, 0.5, 0.36, 0.05, x, 1.0, z - 0.15, 0x26346a); }
    await put('furniture', { kind: 'table', w: 1.8, d: 0.9, h: 0.76, seed: 6 }, -7.4, 2.4, { y: 0, yaw: Math.PI / 2 }); await put('furniture', { kind: 'shelf', w: 1.3, d: 0.4, h: 2, seed: 6 }, 0, -8.7, { y: 0 });
    await put('window', { w: 1.2, h: 1.5 }, 2.5, -8.8, { y: 1.0 }); await put('lamp', { h: 2.6 }, 6.0, 5.8, { y: 0, lights: true });
    ctx.cast = {};
    if (gb) { const cast = await (await fetch('/assets/char3d/cast.json')).json(); ctx.c3 = {};
      for (const [n, key] of [['c1', 'milo'], ['c2', 'baker'], ['c3', 'zara'], ['boss', 'boss']]) { const c0 = cast[key]; if (!c0) continue; const ch = new Char3D(await loadGlb(c0.glb), { ground: () => 0, name: n }); ch.initIK(c0.spec, c0.bones); ch.addFace(c0.spec); ch.toon(); ch.spec = c0.spec; ctx.scene.add(ch.root); ctx.c3[n] = ch; } }
    else { toonWorld(ctx, { sat: 1.1, ink: 0.0025, skip: (m) => m.userData.keep }); const mk = (s, sc) => ctx.card(Object.assign({ action: 'stand', yaw: 0, emotion: 'neutral' }, s), 0, 0, { scale: sc });
      ctx.cast = { c1: mk(BEAN('#e8a020'), 0.85), c2: mk(BEAN('#4aa0e8'), 0.85), c3: mk(BEAN('#c04a6a'), 0.8), boss: mk(BEAN('#16224a', '#16224a'), 1.0) }; }
    ctx.dof.range.value = 1.6; ctx.dof.maxR.value = 2.2; ctx.caption(''); window.__PASSES.inkPass.uniforms.strength.value = gb ? 0.25 : 0.7; return null; };
  const frame = (ctx, f) => { const k = Math.min(SHOTS.length - 1, Math.floor(f / 10)), S = SHOTS[k];
    if (gb) for (const [n, ch] of Object.entries(ctx.c3)) { const a = S.a[n]; ch.root.visible = !!a; if (!a) continue; ch.place(a[0], a[1], Math.atan2(S.pos[2] - a[1], S.pos[0] - a[0]) * 0 + (Math.PI / 2 - a[2])); ch.doPose('idle', { t: 0, w: 1 }); ch.face.setTarget(EXPR[a[4] === 'happy' ? 'happy' : 'neutral'] || 'neutral'); ch.face.cur = { ...ch.face.target }; ch.face.apply(); if (a[5]) ch.root.position.y += a[5]; }
    else for (const [n, card] of Object.entries(ctx.cast)) { const a = S.a[n], sp = card.userData.spec; if (card.userData.y0 === undefined) card.userData.y0 = card.position.y; if (!a) { card.position.set(900, -50, 900); continue; } card.position.set(a[0], card.userData.y0 + (a[5] ?? 0), a[1]); sp.yaw = a[2]; sp.action = a[3]; sp.emotion = a[4]; sp.blend = undefined; ctx.life(card, 0.5 + k, k); }
    ctx.applyCam(ctx.camera, { pos: S.pos, look: S.look, fov: S.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(...S.pos.map((v, i) => v - S.look[i])); ctx.caption(S.w); };
  return { build, frame };
}
