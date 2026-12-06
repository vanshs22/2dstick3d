// MATCH E/F: the two Blender skills (gigabyte-blender, history-bean-shorts) with Forma instead of Blender: Forma builds the furniture/windows/lamps,
// BoneDry-rigged 3D kids (gb) or flat bean cards (history-bean) act inside; three.js renders. Same 5 reference shots as rows B/Stick3D/Remotion.
import * as THREE from 'three';
import { GBActor, makeBean, drawBean } from './skillchars.js';
import { formaPutter } from './forma_sets.js';
import { toonWorld } from '../web/toonworld.js';
import { M, box, lights, tex, keep } from './match_lib.js';
const brick = () => tex(512, 512, (g, w) => { g.fillStyle = '#58b58a'; g.fillRect(0, 0, w, w); g.strokeStyle = '#3a8f68'; g.lineWidth = 3; for (let y = 0; y < 8; y++) { g.beginPath(); g.moveTo(0, y * 64); g.lineTo(w, y * 64); g.stroke(); for (let x = (y % 2) * 32; x < w; x += 64) { g.beginPath(); g.moveTo(x, y * 64); g.lineTo(x, y * 64 + 64); g.stroke(); } } });
export const SHOTS = [
  { w: 'like', pos: [-3.4, 1.4, 6.5], look: [-7.0, 1.1, 2.6], fov: 55, a: { c1: [-8.2, 2.0, 1.0, 'stand', 'smug', 0.75], c2: [-6.2, 3.4, 0.6, 'stand', 'neutral'] } },
  { w: 'your coworkers', pos: [5.4, 1.4, 8], look: [0.5, 0.9, 0.5], fov: 68, a: { c3: [-1.2, 0.0, 0.3, 'stand', 'neutral'], c1: [1.2, -0.2, -0.2, 'stand', 'happy'], c2: [3.6, 2.8, 0.6, 'stand', 'neutral'] } },
  { w: 'Then', pos: [0.2, 1.25, 5.4], look: [0.2, 1.1, 2.4], fov: 54, a: { c1: [-0.45, 2.4, 0.1, 'stand', 'happy'], c2: [0.5, 2.4, -0.1, 'stand', 'happy'] } },
  { w: 'someone', pos: [4.6, 1.4, 10.4], look: [4.6, 1.4, 5.6], fov: 44, a: { boss: [4.6, 5.6, 0.0, 'stand', 'happy'] } },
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
    if (gb) { ctx.c3 = {}; const D = { c1: { shirt: '#ff8a1f', hair: 'short', hairColor: '#4a2a14', height: 0.9 }, c2: { shirt: '#3d6bff', hair: 'long', hairColor: '#2a1a10', height: 0.9, skin: '#d9a066' }, c3: { shirt: '#e0457b', hair: 'ponytail', hairColor: '#7a3b22', height: 0.86, skin: '#ffd9b8' }, boss: { shirt: '#22305a', pants: '#14182e', sleeves: 'long', hair: 'short', hairColor: '#e8e8ee', glasses: true, height: 1.0 } };
      for (const [n, o] of Object.entries(D)) { const a = new GBActor(o); ctx.scene.add(a.root); ctx.c3[n] = a; } }
    else { toonWorld(ctx, { sat: 1.1, ink: 0.0025, skip: (m) => m.userData.keep }); ctx.cast = {};
      const D = { c1: { body: '#e8a020', hair: '#5B3A29', style: 'flat', capcol: '#2a8f86' }, c2: { body: '#4aa0e8', hair: '#2a1a10', style: 'bun' }, c3: { body: '#c04a6a', hair: '#7a3b22', style: 'curly' }, boss: { body: '#16224a', hair: '#cfcfd8', style: 'bald', stache: true, w: 0.22 } };
      for (const [n, o] of Object.entries(D)) { const m = makeBean(o); ctx.scene.add(m); ctx.cast[n] = m; } }
    ctx.dof.range.value = 1.6; ctx.dof.maxR.value = 2.2; ctx.caption(''); window.__PASSES.inkPass.uniforms.strength.value = gb ? 0.25 : 0.7; return null; };
  const frame = (ctx, f) => { const k = Math.min(SHOTS.length - 1, Math.floor(f / 10)), S = SHOTS[k];
    const EMO = { happy: ['happy', 'smile'], smug: ['smug', 'flat'], neutral: ['dot', 'flat'] };
    if (gb) for (const [n, ch] of Object.entries(ctx.c3)) { const a = S.a[n]; ch.root.visible = !!a; if (!a) continue; ch.root.position.set(a[0], a[5] || 0, a[1]); ch.root.rotation.y = Math.atan2(S.pos[0] - a[0], S.pos[2] - a[1]); ch.pose(a[6] || (a[4] === 'happy' ? 'laugh1' : 'idle')); ch.setFace(a[4] === 'happy' ? 'happy' : a[4] === 'smug' ? 'smirk' : 'smile'); }
    else for (const [n, m] of Object.entries(ctx.cast)) { const a = S.a[n]; m.visible = !!a; if (!a) continue; const sc = n === 'boss' ? 1.15 : 1.05; m.scale.setScalar(sc); m.position.set(a[0], 0.875 * sc + (a[5] || 0), a[1]); m.rotation.y = Math.atan2(S.pos[0] - a[0], S.pos[2] - a[1]); const e = EMO[a[4]] || EMO.neutral; drawBean(m, { kind: e[0], mouth: e[1], ra: a[6] === 'wave' ? [0.42, 1.15] : a[6] === 'talk' ? [0.33, 0.85] : null, look: 0 }); }
    ctx.applyCam(ctx.camera, { pos: S.pos, look: S.look, fov: S.fov, roll: 0 }); ctx.dof.focus.value = Math.hypot(...S.pos.map((v, i) => v - S.look[i])); ctx.caption(S.w); };
  return { build, frame };
}
