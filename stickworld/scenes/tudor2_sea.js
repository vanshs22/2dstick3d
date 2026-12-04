// S04 (4.9-6.0 s) the ship alone on a noon ocean; a low orbit with spray in the foreground.
import { buildPlace } from '../sets/place.js';
import { directed, runDirected, look } from './tudor2_lib.js';
export const LOOK = { frame: 150, lum: 111, sat: 123 };
export async function build(ctx) {
  const { THREE, scene } = ctx;
  const P = await buildPlace(ctx, { archetype: 'sea', time: 'noon', weather: 'clear' }); ctx.P = P;
  const ship = P.placed.ship_pinnace; ctx.activity.gulls([0, 0, 9], { n: 5, radius: 9, height: 8, scale: 0.7 });
  const sun = new THREE.Mesh(new THREE.CircleGeometry(40, 32), new THREE.MeshBasicMaterial({ color: new THREE.Color('#fff6d8').multiplyScalar(2.5), fog: false })); sun.position.set(30, 600, 100); sun.lookAt(0, 0, 0); sun.userData.noInk = true; scene.add(sun);   // the noon sun, almost overhead
  const spray = new THREE.Group(); for (let i = 0; i < 14; i++) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.05 + (i % 3) * 0.02, 6, 5), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.8 })); m.userData.noInk = true; spray.add(m); } scene.add(spray);
  ctx.activity.custom((t) => spray.children.forEach((m, i) => { const ph = (t * 0.9 + i / 14) % 1; m.position.set(-1.2 + (i % 5) * 0.6 + Math.sin(i) * 0.2, 0.1 + Math.sin(ph * Math.PI) * 0.9, 3.3 + ph * 1.2); m.material.opacity = 0.8 * (1 - ph); }));
  await directed(ctx, { S04: { rig: 'orbit', center: [0, 2.2, 9], radius: 8.5, height: 1.5, a0: 215, a1: 300, fov: 50, move: { at: 0, dur: 1.0 }, fg: [ship] } });
  ctx.mustSee([]); look(ctx, { sat: 1.15 }); return P;
}
export function frame(ctx, f) { runDirected(ctx, f / ctx.fps); }
