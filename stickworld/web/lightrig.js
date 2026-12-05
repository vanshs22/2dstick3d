// LIGHT RIGS: per-scene lighting moods on top of the time/weather preset (sun + hemisphere): rim light, coloured fill, practicals, light shafts, fog and exposure.
// rig(ctx, 'coldDawn' | 'lanternHold' | 'tropicalNoon' | 'goldenHarbour' | 'countingHouse' | 'interiorSoft', { subject: [x,y,z] })
import * as THREE from 'three';
export function shaft(ctx, from, to, { radius = 0.9, color = '#ffe8b0', opacity = 0.16, n = 7 } = {}) {   // many nested cones => a soft edge (one hard cone cuts a visible line across faces)   // volumetric-style shaft: nested additive cones from `from` to `to`
  const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to), len = a.distanceTo(b), g = new THREE.Group();
  for (let i = 0; i < n; i++) { const m = new THREE.Mesh(new THREE.CylinderGeometry(radius * (0.2 + 0.1 * i), radius * (1 + 0.35 * i), len, 20, 1, true), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: opacity / (1 + i * 0.9) * 0.6, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending, fog: false })); g.add(m); }
  g.position.copy(a).lerp(b, 0.5); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); g.userData.noInk = true; g.traverse(o => { o.userData.noInk = true; }); ctx.scene.add(g); return g; }
const R = {
  coldDawn: { fogC: '#d8a8c8', fogN: 30, fogF: 220, exp: 1.0, rim: ['#9ad0ff', 1.4, [-6, 4, 8]], fill: ['#7aa0e8', 0.55, [6, 3, -4]], grade: { sat: 1.18 }, bloom: [0.45, 0.9] },
  goldenHarbour: { fogC: '#f0b890', fogN: 25, fogF: 200, exp: 1.0, rim: ['#ffd8a0', 1.8, [-5, 3, 9]], fill: ['#6a8ad8', 0.5, [6, 2, -3]], grade: { sat: 1.2 }, bloom: [0.5, 0.85] },
  lanternHold: { fogC: '#2b438a', fogN: 8, fogF: 60, exp: 1.15, rim: ['#ffb060', 1.2, [-3, 2.5, 5]], fill: ['#2a3a78', 0.35, [3, 2, -2]], grade: { sat: 1.1 }, bloom: [0.7, 0.8], practicals: [['#ffb25a', 26, [0, 3.2, 3.8], 12]] },
  tropicalNoon: { fogC: '#bfe0ff', fogN: 40, fogF: 260, exp: 0.82, rim: ['#fff4d8', 1.0, [-4, 6, 6]], fill: ['#2a6ad8', 0.7, [4, 1, -2]], bounce: ['#ffe0a0', 0.5], grade: { sat: 1.22 }, bloom: [0.35, 1.0] },
  countingHouse: { fogC: '#3a2418', fogN: 8, fogF: 30, exp: 1.1, rim: ['#a8c8ff', 0.9, [2, 2.5, 6]], fill: ['#ffb870', 0.5, [-2, 1.5, 3]], grade: { sat: 1.1 }, bloom: [0.4, 1.0], practicals: [['#ffc477', 10, [-0.4, 2.4, 2.2], 8]] },
  interiorSoft: { fogC: '#d8c8b0', fogN: 10, fogF: 50, exp: 1.0, rim: ['#ffffff', 0.5, [0, 3, 6]], fill: ['#ffd8b0', 0.4, [2, 2, 2]], grade: { sat: 1.1 }, bloom: [0.3, 1.1] },
};
export function lightRig(ctx, name, { subject = [0, 1.3, 4] } = {}) {
  const r = R[name]; if (!r) throw new Error('unknown light rig ' + name); const { scene, renderer } = ctx;
  if (scene.fog) { scene.fog.color.set(r.fogC); scene.fog.near = r.fogN; scene.fog.far = r.fogF; } renderer.toneMappingExposure *= 1;
  const mk = (c, i, p, shadow) => { const l = new THREE.DirectionalLight(c, i); l.position.set(subject[0] + p[0], subject[1] + p[1], subject[2] + p[2]); l.target.position.set(...subject); scene.add(l, l.target); return l; };
  if (r.rim) mk(r.rim[0], r.rim[1], r.rim[2]);   // rim light from behind-above: separates the cards from the background
  if (r.fill) mk(r.fill[0], r.fill[1], r.fill[2]);   // coloured fill from the shadow side
  if (r.bounce) scene.add(new THREE.HemisphereLight(r.bounce[0], '#c8a060', r.bounce[1]));
  for (const [c, i, p, d] of r.practicals || []) { const l = new THREE.PointLight(c, i, d, 1.6); l.position.set(...p); scene.add(l); ctx.activity && ctx.activity.custom((t) => { l.intensity = i * (1 + Math.sin(t * 9) * 0.04 + Math.sin(t * 3.7) * 0.04); }); }
  if (r.grade) ctx.grade.sat.value *= r.grade.sat / 1.1; if (r.bloom) { ctx.bloom.strength = r.bloom[0]; ctx.bloom.threshold = r.bloom[1]; }
  return r;
}
export const rigNames = Object.keys(R);
