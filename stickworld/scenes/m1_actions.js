// M1: action sheet. frame f -> action ACTIONS[f] on a 3/4 view, plus walk/run frames at the end.
import { loadGlb, Char3D } from '../web/char3d.js';
import { ACTIONS } from '../web/actions.js';
import { realSky } from '../web/realEnv.js';
export const LOOK = { fixed: { exposure: 0.7, sat: 1.0 } };
export async function build(ctx) {
  const { THREE, scene } = ctx; await realSky(ctx); window.__PASSES.inkPass.uniforms.strength.value = 0;
  const g = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshStandardMaterial({ color: '#7a8f5a', roughness: 1 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g);
  const cast = await (await fetch('/assets/char3d/cast.json')).json(), c0 = cast.milo; const c = ctx.ch = new Char3D(await loadGlb(c0.glb), { ground: () => 0 }); c.initIK(c0.spec, c0.bones); c.addFace(c0.spec); scene.add(c.root); ctx.spec = c0.spec;
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.45, 0.5), new THREE.MeshStandardMaterial({ color: '#8a6a4a' })); box.position.set(-0.55, 0.225, 0); box.castShadow = box.receiveShadow = true; scene.add(box); ctx.box = box;
}
export function frame(ctx, f) {
  const c = ctx.ch, a = ACTIONS[f % ACTIONS.length]; c.place(0, 0, 0.45); ctx.box.visible = a === 'sit';
  const hands = a === 'reach' ? { R: new ctx.THREE.Vector3(0.65, 1.55, 0.2) } : a === 'carry' || a === 'lift' ? { L: new ctx.THREE.Vector3(0.3, 0.95, -0.2), R: new ctx.THREE.Vector3(0.3, 0.95, 0.2) } : undefined;
  c.doPose(a, { t: a === 'jump' ? 0.35 : a === 'fall' ? 0.5 : 1, w: 1, seatH: 0.45, hands, dir: 1 }); c.face.setTarget(a === 'fall' ? 'fear' : a === 'reach' ? 'excited' : 'neutral'); c.face.cur = { ...c.face.target }; c.face.apply();
  ctx.applyCam(ctx.camera, { pos: [3.6, 1.2, 4.4], look: [0, 0.8, 0], fov: 32, roll: 0 }); ctx.dof.range.value = 8; ctx.dof.maxR.value = 0.2; ctx.caption(a);
}
