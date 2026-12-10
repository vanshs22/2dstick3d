// BAKED LIGHT PROBE for interiors (REALISM_PLAN 1.12): the room is rendered once into a 64 px cube from a FIXED pose (the place's centre, never the
// camera), projected to 9 spherical-harmonic coefficients, and added to the scene as a LightProbe: the diffuse bounce light that a shadowed wall or the
// floor under a desk picks up. One probe per (place, scene kind); the cache lives for the page, so a render chunk that starts mid-story bakes the same
// probe as one that starts at frame 0. Characters and fx are hidden while baking (they move with the frame); carried objects and animated extras are not.
import * as THREE from 'three';
import {LightProbeGenerator} from 'three/examples/jsm/lights/LightProbeGenerator.js';
import {LOOK_RIG} from './look';

const CACHE = new Map<string, THREE.LightProbe>();
export const probeOf = (key: string | null) => (key ? CACHE.get(key) : undefined);

/** fixed bake pose of a place: mean x/z of its solid objects (walls, furniture) + origin, LOOK_RIG.probe.y high */
export function probePose(origin: [number, number], objects: {kind: string; p: [number, number, number]}[]): THREE.Vector3 {
  const o = objects.filter((q) => q.kind !== 'ground'), n = Math.max(1, o.length);
  return new THREE.Vector3(origin[0] + o.reduce((a, q) => a + q.p[0], 0) / n, LOOK_RIG.probe.y, origin[1] + o.reduce((a, q) => a + q.p[2], 0) / n);
}

/** render the lit scene into a cube at `pos` and cache the probe under `key`. `hide` = objects switched off during the six renders. */
export async function bakeProbe(key: string, gl: THREE.WebGLRenderer, scene: THREE.Scene, pos: THREE.Vector3, hide: THREE.Object3D[]): Promise<THREE.LightProbe> {
  let last: unknown; 
  for (const type of [THREE.HalfFloatType, THREE.FloatType, THREE.UnsignedByteType]) {   // the first readable HDR type (software GL may refuse half float reads)
    const rt = new THREE.WebGLCubeRenderTarget(LOOK_RIG.probe.size, {type, generateMipmaps: false}), cc = new THREE.CubeCamera(0.05, 200, rt);
    cc.position.copy(pos); scene.updateMatrixWorld(true);
    const vis = hide.map((o) => o.visible); hide.forEach((o) => { o.visible = false; });
    try { cc.update(gl, scene); } finally { hide.forEach((o, i) => { o.visible = vis[i]; }); }
    try {
      const p = await LightProbeGenerator.fromCubeRenderTarget(gl, rt); p.intensity = LOOK_RIG.probe.intensity;
      CACHE.set(key, p); return p;
    } catch (e) { last = e; } finally { rt.dispose(); }
  }
  throw new Error(`probe bake failed for ${key}: ${last}`);
}
