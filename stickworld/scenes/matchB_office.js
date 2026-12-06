// MATCH B: competitor-reference.mp4 (office: green brick wall + clock, blue carpet open plan, white desks with red fronts, evening boss under lamp).
import * as THREE from 'three';
import { HAIR } from '../web/char.js';
import { match, M, box, cyl, tex, keep, lights } from './match_lib.js';
const brick = () => tex(512, 512, (g, w) => { g.fillStyle = '#58c08a'; g.fillRect(0, 0, w, w); g.strokeStyle = '#2f8f64'; g.lineWidth = 3; for (let y = 0; y < 8; y++) { g.beginPath(); g.moveTo(0, y * 64); g.lineTo(w, y * 64); g.stroke(); for (let x = (y % 2) * 32; x < w; x += 64) { g.beginPath(); g.moveTo(x, y * 64); g.lineTo(x, y * 64 + 64); g.stroke(); } } });
const clock = () => tex(256, 256, (g, w) => { g.fillStyle = '#f4f0e8'; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.fill(); g.strokeStyle = '#c02a3a'; g.lineWidth = 14; g.stroke(); g.strokeStyle = '#222'; g.lineWidth = 8; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 50); g.moveTo(128, 128); g.lineTo(180, 150); g.stroke(); });
const guys = { a: { outfit: { garment: 'shirt', color: '#2a9a8a', pants: '#2a2a3a' }, hair: HAIR.short('#6a4020'), hairColor: '#6a4020', seed: 'a' },
  b: { outfit: { garment: 'shirt', color: '#4aa0e8', pants: '#2a2a3a' }, hair: HAIR.short('#1a1a20'), hairColor: '#1a1a20', seed: 'b' },
  c: { outfit: { garment: 'shirt', color: '#8a4ad0', pants: '#2a2a3a' }, hair: HAIR.short('#1a1a20'), hairColor: '#1a1a20', seed: 'c' },
  boss: { outfit: { garment: 'suit', color: '#16224a', pants: '#16224a', tie: '#d02030' }, hair: HAIR.short('#9a9aa0'), hairColor: '#9a9aa0', seed: 'boss' } };
async function setup(ctx) {
  lights(ctx, { bg: 0xdfe8f8, sky: 0xffffff, ground: 0x6a80c0, hemi: 1.6, sunI: 1.2, pos: [4, 9, 6] });
  box(ctx, 30, 0.2, 30, 0, -0.1, 0, 0x1f3fe0); { const c = box(ctx, 30, 0.2, 30, 0, 3.1, 0, 0xf2f4f8); c.castShadow = c.receiveShadow = false; }
  { const w = box(ctx, 0.3, 3.2, 30, -9, 1.6, 0, 0, { mat: keep(brick()), ud: { keep: 1 } }); w.receiveShadow = false; } box(ctx, 30, 3.2, 0.3, 0, 1.6, 10, 0xe8eef8);
  box(ctx, 30, 2.2, 0.2, 0, 1.6, -10, 0x6a9ae0); cyl(ctx, 0.35, 0.06, -8.8, 2.4, 1, 0, { mat: keep(clock()), rx: 0, ud: { keep: 1 } }).rotation.z = Math.PI / 2;
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { const x = -2 + c * 2.4, z = -2 + r * 3; box(ctx, 1.8, 0.08, 0.9, x, 0.75, z, 0xe8ecf4); box(ctx, 1.8, 0.75, 0.06, x, 0.38, z + 0.4, 0xd83a2a); box(ctx, 0.5, 0.35, 0.05, x, 1.0, z - 0.15, 0x2a3a6a); cyl(ctx, 0.22, 0.5, x, 0.35, z + 0.9, 0x4a4a58); }
  box(ctx, 1.8, 0.08, 0.9, -7.5, 0.75, 2.4, 0xe8ecf4); box(ctx, 1.8, 0.75, 0.06, -7.5, 0.38, 2.8, 0xb8c0d0); cyl(ctx, 0.14, 1.0, -8.1, 1.2, 0.9, 0xb8c0d0);
  const lamp = new THREE.PointLight(0xfff0c0, 18, 14); lamp.position.set(5, 2.6, 4); ctx.scene.add(lamp);
  ctx.W = { height: () => 0, snap() {} };
  ctx.cast = Object.fromEntries(Object.entries(guys).map(([k, s]) => [k, ctx.card(Object.assign({ action: 'stand', yaw: 0 }, s), 0, 0, { scale: k === 'boss' ? 1.0 : 0.85 })]));
}
export const S = match({ setup, look: { ink: 1.0, sat: 1.2 }, shots: [
  { cap: 'B1 Green brick wall, wall clock, a coworker on the desk, another stands by (ref "like").', w: 'like', pos: [-3.4, 1.4, 6.5], look: [-7.2, 1.2, 1.6], fov: 55, a: { a: [-7.4, 2.2, 0.9, 'stand', 'smug', 0.75], b: [-6.2, 3.4, 0.2, 'stand', 'neutral'] } },
  { cap: 'B2 Open-plan wide, blue carpet, white desks with red fronts, wide lens down the aisle (ref "your coworkers").', w: 'your coworkers', pos: [5.4, 1.4, 8], look: [0.5, 0.9, 0.5], fov: 68, a: { a: [-1.2, 0.0, 0.3, 'stand', 'neutral'], b: [1.2, -0.2, -0.2, 'stand', 'happy'], c: [3.6, 2.8, 0.6, 'stand', 'neutral'], boss: [-3.5, 4.2, 0.4, 'stand', 'neutral'] } },
  { cap: 'B3 Two coworkers close, grinning (ref "Then").', w: 'Then', pos: [0.2, 1.1, 3.3], look: [0.2, 1.05, 1.9], fov: 46, a: { a: [-0.5, 1.95, 0.1, 'stand', 'happy'], b: [0.55, 1.95, -0.1, 'stand', 'happy'] } },
  { cap: 'B4 Boss in dark suit and red tie under a warm lamp (ref "someone").', w: 'someone', pos: [4.6, 1.3, 8.8], look: [4.6, 1.3, 5.6], fov: 44, a: { boss: [4.6, 5.6, 0.0, 'stand', 'happy'] } },
  { cap: 'B5 Wide: two coworkers by the divider (ref t=5).', w: 'walks', pos: [-3.5, 1.5, 6.0], look: [-1.2, 1.1, 0.6], fov: 60, a: { a: [-1.2, 0.1, 0.4, 'stand', 'happy'], b: [0.0, 0.0, -0.3, 'stand', 'neutral'] } },
] });
export const PANELS = S.PANELS, build = S.build, frame = S.frame;
