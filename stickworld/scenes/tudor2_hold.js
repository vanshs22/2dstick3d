// S06 (8.2-10.5 s) packing sawdust between the blocks, S07 (10.5-12.0 s) crane up to show the whole hold.
import { buildPlace } from '../sets/place.js';
import * as P3 from './props3d.js';
import { mk, directed, runDirected, look } from './tudor2_lib.js';
export const LOOK = { frame: 260, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'shiphold', time: 'day', room: { w: 6.2, d: 7.4, h: 5.0, floor: { kind: 'planks', base: '#6a4a2a' }, wall: { kind: 'planks', base: '#8a5a32' } },
    extra: [{ prop: 'iceStack', against: 'left', at: [5.4], opts: { cols: 1, rows: 3, layers: 4 } }, { prop: 'iceStack', against: 'left', at: [3.2], opts: { cols: 1, rows: 3, layers: 4 } }, { prop: 'iceStack', against: 'right', at: [5.4], opts: { cols: 1, rows: 3, layers: 4 } }, { prop: 'iceStack', against: 'right', at: [3.2], opts: { cols: 1, rows: 3, layers: 3 } }, { prop: 'sawdustPile', at: [-1.4, 2.0], opts: { r: 0.9, h: 0.6 } }] }); ctx.P = P;
  const lamp = new THREE.PointLight('#ffc070', 22, 12, 1.5); lamp.position.set(0, 3.6, 4.2); scene.add(lamp); ctx.activity.custom((t) => { lamp.intensity = 22 + Math.sin(t * 7) * 2 + Math.sin(t * 3.1) * 1.5; });
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.8, 1.6, 5, 16, 1, true), new THREE.MeshBasicMaterial({ color: '#ffe8b0', transparent: true, opacity: 0.12, side: 2, depthWrite: false })); shaft.position.set(0.6, 2.6, 4.0); shaft.userData.noInk = true; scene.add(shaft);   // light shaft from the hatch
  ctx.activity.motes([-2, 2, 0.3, 4.5, 2, 6], { n: 120, size: 0.035, color: 0xffe6b0 });
  ctx.cast = { tudor: mk(ctx, 'tudor', 0.2, 2.6, Math.PI * 1.1, { action: 'dig', emotion: 'focused', hands: { R: 'hold:shovel' } }, 1.0), w1: mk(ctx, 'w1', -1.1, 3.6, Math.PI * 0.9, { action: 'dig', hands: { R: 'hold:shovel' } }), w2: mk(ctx, 'w2', 1.5, 3.4, Math.PI * 1.3, { hands: { L: 'rest:hip' } }) };
  const fg = [P.placed.sawdustPile]; await directed(ctx, {
    S06: { rig: 'dolly', from: [1.4, 1.6, -0.6], to: [0.7, 1.15, 1.2], look: [-0.2, 0.7, 3.0], fov: 50, move: { at: 0.1, dur: 1.7 }, fg, autoFg: [{ make: (T) => P3.sawdustPile(T, { r: 0.45, h: 0.3 }), q: 0.1, along: 1.2, lateral: 0.4 }, { make: (T) => P3.barrel(T), q: 0.5, along: 1.1, lateral: -0.45 }] },
    S07: { rig: 'crane', from: [0.0, 1.3, 0.2], to: [0.0, 4.1, -1.6], look: [0, 1.0, 4.5], look1: [0, 1.6, 5.4], fov: 55, move: { at: 0.05, dur: 1.3 }, autoFg: [{ make: (T) => P3.crate(T), q: 0.1, along: 1.5, lateral: 0.5 }, { make: (T) => P3.barrel(T), q: 0.3, along: 2.0, lateral: -0.7 }], fg: P.placed.all.filter(e => e.id === 'iceStack' || e.o.userData.model === 'iceStack').map(e => e.o) } });
  ctx.mustSee([]); look(ctx, { sat: 1.1 }); return P;
}
export function frame(ctx, f) { const t = f / ctx.fps; runDirected(ctx, t); Object.values(ctx.cast).forEach((c, i) => ctx.life(c, t, i + 1)); ctx.cast.tudor.userData.spec.t = t * 0.9; ctx.cast.w1.userData.spec.t = t * 0.9 + 0.5; }
