// MATCH A: Stick3D pack "heist" preview (night museum, clock, checker hall, lasers, two thieves). Panels at frames k*10.
import * as THREE from 'three';
import { HAIR } from '../web/char.js';
import { match, M, box, cyl, tex, keep, lights } from './match_lib.js';
const clockTex = () => tex(512, 512, (g, w) => { g.fillStyle = '#f4ecd6'; g.fillRect(0, 0, w, w); g.strokeStyle = '#2a2018'; g.lineWidth = 6; g.beginPath(); g.arc(256, 256, 236, 0, 7); g.stroke(); g.fillStyle = '#2a2018'; g.font = 'bold 44px serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
  ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach((r, i) => { const a = i * Math.PI / 6; g.fillText(r, 256 + Math.sin(a) * 190, 256 - Math.cos(a) * 190); });
  g.lineWidth = 14; g.beginPath(); g.moveTo(256, 256); g.lineTo(256, 90); g.stroke(); g.strokeStyle = '#c02030'; g.lineWidth = 6; g.beginPath(); g.moveTo(256, 256); g.lineTo(330, 120); g.stroke(); });
const winTex = () => tex(256, 512, (g, w, h) => { g.fillStyle = '#10163a'; g.fillRect(0, 0, w, h); for (let y = 8; y < h; y += 14) for (let x = 6; x < w; x += 12) { g.fillStyle = Math.random() < 0.45 ? ['#f8d060', '#f0a040', '#60b0f0'][Math.floor(Math.random() * 3)] : '#1c2450'; g.fillRect(x, y, 7, 8); } });
const thief = { outfit: { garment: 'tee', color: '#1c1c26', pants: '#14141c' }, hair: HAIR.cap('#101018', '#101018'), hairColor: '#101018', seed: 'sam' };
const amara = { outfit: { garment: 'coat', hem: 'hip', color: '#c8283a', pants: '#2a2a40' }, hair: HAIR.bun('#3a2218'), hairColor: '#3a2218', seed: 'amara' };
async function setup(ctx) {
  lights(ctx, { bg: 0x0c1440, hemi: 0.9, sunI: 1.4, sun: 0xaac0ff, pos: [10, 20, 10] });
  // night city: ground, museum, tower clock, skyline
  box(ctx, 140, 0.4, 140, 0, -0.2, 0, 0x1c2c80);
  box(ctx, 10, 5, 6, 30, 2.5, 6, 0xe6d8a4); box(ctx, 11, 0.8, 7, 30, 5.4, 6, 0xd8c890); for (let i = 0; i < 5; i++) cyl(ctx, 0.35, 5, 26 + i * 2, 2.5, 9.2, 0xf2ead0);
  box(ctx, 1.6, 0.9, 0.2, 30, 5.4, 9.6, 0xbba870);
  box(ctx, 2.2, 3.4, 2.2, 36, 7, 4, 0xe6d8a4); cyl(ctx, 0.95, 0.35, 36, 7.4, 5.2, 0, { mat: keep(clockTex()), rx: Math.PI / 2, ud: { keep: 1 } });
  for (let i = 0; i < 18; i++) { const w = 5 + Math.random() * 4, h = 14 + Math.random() * 26; const t = winTex(); t.repeat.set(w / 5, h / 20); box(ctx, w, h, 5, -40 + i * 8, h / 2, -28 - (i % 3) * 6, 0, { mat: keep(t), ud: { keep: 1 } }); }
  // roof (thieves): floor blocks + switch panel
  box(ctx, 14, 0.3, 10, 0, -0.1, 0, 0x2a3a9c); box(ctx, 1.2, 1.6, 0.5, 4.5, 0.8, -3, 0x2a2a34); cyl(ctx, 0.08, 0.5, 4.5, 1.1, -2.7, 0xe0a030); box(ctx, 3, 1.2, 1.6, -4, 0.6, -2.5, 0x6a728c);
  // hall (x=-60): checker floor, red carpet, columns, pedestal + golden clock, lasers
  const ck = tex(512, 512, (g, w) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { g.fillStyle = (i + j) % 2 ? '#101018' : '#ece8e0'; g.fillRect(i * 64, j * 64, 64, 64); } }); ck.repeat.set(2, 4);
  const hx = -60; box(ctx, 8, 0.2, 18, hx, -0.1, 4, 0, { mat: keep(ck), ud: { keep: 1 } }); box(ctx, 2.2, 0.22, 18, hx, 0, 4, 0xa81830); box(ctx, 8, 6, 0.4, hx, 3, 13.2, 0xd2c08c); box(ctx, 0.4, 6, 18, hx - 4, 3, 4, 0xc9b884); box(ctx, 0.4, 6, 18, hx + 4, 3, 4, 0xc9b884);
  for (let i = 0; i < 4; i++) for (const s of [-3, 3]) cyl(ctx, 0.3, 6, hx + s, 3, i * 4 - 1, 0xd8d8e0);
  box(ctx, 0.9, 0.9, 0.9, hx, 0.45, 9, 0xe6e6ee); cyl(ctx, 0.35, 0.18, hx, 1.2, 9, 0xe8b830); cyl(ctx, 0.3, 0.05, hx, 1.2, 8.85, 0, { mat: keep(clockTex()), rx: Math.PI / 2, ud: { keep: 1 } });
  const L = new THREE.MeshBasicMaterial({ color: 0xff2040 }); for (let i = 0; i < 9; i++) { const l = new THREE.Mesh(new THREE.BoxGeometry(7.4, 0.04, 0.04), L); l.position.set(hx, 0.3 + i * 0.3, 2.5 + (i % 2) * 0.4); l.rotation.z = (i - 4) * 0.05; ctx.scene.add(l); }
  const lamp = new THREE.PointLight(0xffd890, 25, 20); lamp.position.set(hx, 5, 6); ctx.scene.add(lamp);
  ctx.W = { height: () => 0, snap() {} }; ctx.cast = { sam: ctx.card(Object.assign({ action: 'stand', yaw: 0 }, thief), 0, 0, { scale: 0.9 }), amara: ctx.card(Object.assign({ action: 'stand', yaw: 0 }, amara), 0, 0, { scale: 0.95 }) };
}
export const S = match({ setup, look: { ink: 1.0 }, shots: [
  { cap: 'A1 Clock close-up, tilt in. Theirs: huge clock face, red second hand, "Midnight".', w: 'Midnight', pos: [36, 7.4, 9.5], look: [36, 7.4, 5.2], fov: 40 },
  { cap: 'A2 Museum facade at night, low wide, city skyline behind. Theirs: columns, sign, tower clock.', w: 'Grand Museum', pos: [26, 1.6, 30], look: [30, 3.4, 6], fov: 52 },
  { cap: 'A3 Hall: checker floor, red carpet, golden clock on pedestal, chandelier light.', w: 'The Golden Chronometer', pos: [-60, 1.1, -1.5], look: [-60, 1.0, 9], fov: 60 },
  { cap: 'A4 Rooftop: two thieves, switch panel, lit skyline. Theirs: Sam and Amara plan.', w: 'Two thieves', pos: [-1.5, 1.1, 5.2], look: [0.5, 1.1, -1], fov: 52, a: { sam: [-0.7, -0.8, 0.2, 'stand', 'focused'], amara: [1.1, -1.2, -0.2, 'point', 'happy'] } },
  { cap: 'A5 Lasers: Sam crouches before the red beams. Theirs: "Sixty lasers guard the floor".', w: 'Sixty lasers', pos: [-60.4, 1.0, -3.6], look: [-60, 1.0, 3], fov: 62, a: { sam: [-60, 0.2, 3.14, 'stand', 'worried'] } },
] });
export const PANELS = S.PANELS, build = S.build, frame = S.frame;
