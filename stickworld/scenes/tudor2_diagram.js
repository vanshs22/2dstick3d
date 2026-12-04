// S05 (6.0-8.2 s) THEIR PREDICTION: ice melts, water floods the hold, the hull sinks.  S11 (17.4-21.2 s) THE REASON: heat arrows stop at the sawdust, the ice core stays.
// A stylised cutaway in 3D (labels are in-world sprites). State is a pure function of film time.
import { directed, runDirected, look } from './tudor2_lib.js';
import { hullSection, heatArrow, labelSprite } from './props_harbour.js';
/* graphic diagram: intentionally outside the live-action look gate */
const clamp = (x) => Math.max(0, Math.min(1, x));
export async function build(ctx) {
  const { THREE, scene } = ctx;
  scene.background = new THREE.Color('#0f1d3c'); scene.fog = new THREE.Fog('#0f1d3c', 12, 40);
  scene.add(new THREE.HemisphereLight('#bcd4ff', '#2a3050', 1.6)); const key = new THREE.DirectionalLight('#fff0e0', 2.4); key.position.set(3, 6, 6); scene.add(key);
  const grid = new THREE.GridHelper(40, 40, '#2a4a7a', '#1a2c52'); grid.position.y = -0.01; grid.userData.noInk = true; scene.add(grid);
  const hull = hullSection(THREE, { ice: true, sawdust: 0 }), hull2 = hullSection(THREE, { ice: true, sawdust: 0.28 }); hull.position.set(0, 0, 0); hull2.position.set(0, 0, 0); scene.add(hull, hull2);
  const water = new THREE.Mesh(new THREE.BoxGeometry(3.1, 1, 0.4), new THREE.MeshStandardMaterial({ color: '#2a8ad8', transparent: true, opacity: 0.75, roughness: 0.1 })); water.position.set(0, 0.25, 0.02); water.userData.noInk = true; scene.add(water);
  const line = new THREE.Mesh(new THREE.BoxGeometry(8, 0.05, 0.05), new THREE.MeshBasicMaterial({ color: '#ffffff' })); line.position.set(0, 1.5, 0.4); scene.add(line);   // the waterline of the sea around the ship
  const sea = new THREE.Mesh(new THREE.BoxGeometry(14, 3.4, 0.2), new THREE.MeshStandardMaterial({ color: '#1c6ac8', transparent: true, opacity: 0.32 })); sea.position.set(0, -0.2, 0.42); sea.userData.noInk = true; scene.add(sea);
  const arrows = [...Array(14)].map((_, i) => { const a = heatArrow(THREE); a.userData.i = i; scene.add(a); return a; });
  const lab = (txt, x, y, o) => { const s = labelSprite(THREE, txt, o); s.position.set(x, y, 1.0); scene.add(s); return s; };
  const L = { pred: lab('THEIR PREDICTION', 0, 3.4, { color: '#ffd84a', size: 0.4 }), ice: lab('ICE', 0, 0.9, { color: '#9fe0ff' }), saw: lab('SAWDUST', 1.3, 3.1, { color: '#ffd89a' }), heat: lab('HEAT', -1.5, 3.6, { color: '#ff8a4a' }), cold: lab('STAYS COLD', 0, 3.4, { color: '#9fe0ff', size: 0.4 }) };
  ctx.activity.custom((t) => {
    const pred = t < 12, p = clamp((t - 6.0) / 2.2);
    hull.visible = pred; hull2.visible = !pred; water.visible = pred; L.pred.visible = pred; L.ice.visible = !pred; L.saw.visible = !pred; L.heat.visible = !pred; L.cold.visible = !pred && t > 19.2;
    hull.userData.blocks.forEach((b, i) => { b.scale.setScalar(1 - 0.55 * clamp(p * 1.3 - i * 0.012)); b.position.y = 0.3 + (i < 4 ? 0 : i < 8 ? 0.54 : 1.08) * (1 - 0.3 * p) + 0.05; });
    water.scale.y = 0.05 + 1.9 * p; water.position.y = 0.2 + 0.5 * water.scale.y;
    hull.position.y = -0.9 * p * p; hull.rotation.z = 0.12 * Math.sin(p * 3) * p; water.position.y -= 0.9 * p * p;   // the hull sags and lists
    for (const b of hull.userData.blocks) b.material.emissiveIntensity = 0.35;
    // S11: arrows fly from the sun toward the hull and stop at the sawdust wall (scale to zero on arrival)
    arrows.forEach((a, i) => { a.visible = !pred; const side = i % 2 ? 1 : -1, k = ((t - 17.6) * 0.55 + i * 0.37) % 1, from = [side * (2.6 + (i % 3) * 0.2), 3.6 - (i % 4) * 0.15, 0.3], to = [side * 2.15, 0.5 + (i % 5) * 0.42, 0.3];
      a.position.set(from[0] + (to[0] - from[0]) * k, from[1] + (to[1] - from[1]) * k, 0.3); a.rotation.z = Math.atan2(to[0] - from[0], -(to[1] - from[1])) * -1 + Math.PI; a.scale.setScalar(0.95 * (1 - clamp((k - 0.8) / 0.2)) + 0.02); });
    hull2.userData.blocks.forEach((b, i) => { b.material.emissiveIntensity = 0.35 + 0.15 * Math.sin(t * 2 + i); });
  });
  await directed(ctx, {
    S05: { rig: 'dolly', from: [0, 1.9, 10.5], to: [0, 1.5, 7.6], look: [0, 1.2, 0], fov: 45, move: { at: 0.1, dur: 2.0 }, fg: [sea] },
    S11: { rig: 'dolly', from: [-1.4, 2.4, 11.0], to: [1.0, 2.0, 8.2], look: [0, 1.7, 0], look1: [1.1, 1.5, 0], fov: 45, move: { at: 0.2, dur: 3.2 }, fg: [sea] } });
  ctx.mustSee([]); look(ctx, { bloom: 0.5 }); return null;
}
export function frame(ctx, f) { runDirected(ctx, f / ctx.fps); }
