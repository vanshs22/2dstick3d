// M1: volumetric rigged characters lineup. Walk cycles with stance-foot root motion on a ground plane.
import { loadGlb, Char3D } from '../web/char3d.js';
import { realSky } from '../web/realEnv.js';
export const LOOK = { fixed: { exposure: 0.7, sat: 1.0 } };
const CAST = [['milo_19064c6130', 1.5], ['zara_a3daf6af3b', 0.75], ['baker_c673aaf967', 0], ['tiny_10c7520350', -0.75]];
export async function build(ctx) {
  const { THREE, scene } = ctx; await realSky(ctx); window.__PASSES.inkPass.uniforms.strength.value = 0;
  const g = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshStandardMaterial({ color: '#7a8f5a', roughness: 1 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  ctx.chars = []; for (const [k, z] of CAST) { const c = new Char3D(await loadGlb(`/assets/char3d/${k}.glb`), { name: k }); c.bakeMotion('walk'); c.place(0, z, 0); scene.add(c.root); ctx.chars.push(c); }
}
export function frame(ctx, f) {
  const t = f / 30; ctx.chars.forEach((c, i) => { c.play('walk'); const d = c.advance('walk', t * (1 + i * 0.0)); c.place(-1.2 + d, c.pos.z, 0); c.setTime(t); });
  ctx.applyCam(ctx.camera, { pos: [0.2, 1.3, 7.5], look: [0.2, 0.9, 0.4], fov: 42, roll: 0 }); ctx.dof.focus.value = 5; ctx.dof.range.value = 6; ctx.dof.maxR.value = 0.5;
}
