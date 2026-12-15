// ENGINE set/sky: the sky dome and the landscape ring (REFERENCE QUALITY: "the background is not fully planned").
// Before: scene.background was an HDRI, a finite 36x30 meadow ended in a hard line in front of it and nothing stood at the horizon,
// so the world visibly stopped. Now an outdoor scene kind carries `dome` colours; Video.tsx draws <SkyDome> around the camera
// (zenith -> mid -> haze at the horizon, soft clouds that drift with the frame) and the haze colour IS the scene fog colour, so the far
// ground, the hills and the sky meet without a seam. The HDRI stays the light source (environment + sun direction), only its picture is not shown.
// Everything is a pure function of the frame (render chunks run in separate processes).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import {pbrMat, type V3} from './kit';

export type DomeCols = {top: string; mid: string; hor: string; cloud?: number; cloudCol?: string};

const VERT = /* glsl */`varying vec3 vDir; void main() { vDir = normalize(position); vec4 p = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * p; }`;
const FRAG = /* glsl */`
uniform vec3 cTop, cMid, cHor, cCloud; uniform float uCloud, uT;
varying vec3 vDir;
float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }
void main() {
  vec3 d = normalize(vDir); float el = d.y;
  vec3 col = mix(cHor, cMid, smoothstep(0.0, 0.22, el)); col = mix(col, cTop, smoothstep(0.12, 0.85, el));
  if (el < 0.0) col = cHor;
  // clouds: the sky as a plane overhead, so they flatten toward the horizon; they drift slowly with the frame
  vec2 uv = d.xz / (max(el, 0.0) + 0.16) * 0.55 + vec2(uT * 0.006, uT * 0.002);
  float n = fbm(uv * 1.15), n2 = fbm(uv * 1.15 + vec2(0.08, 0.06));
  float c = smoothstep(0.50, 0.74, n) * smoothstep(0.015, 0.16, el) * uCloud;
  float lit = clamp((n - n2) * 9.0 + 0.55, 0.0, 1.0);                  // sun-side tops bright, undersides a little blue-grey
  vec3 cc = mix(cCloud * vec3(0.82, 0.88, 1.0), cCloud, lit);
  col = mix(col, cc, c);
  gl_FragColor = vec4(col, 1.0);
}`;
const _geo = new THREE.SphereGeometry(1, 48, 24);
/** the sky around the camera: radius 400 < camera far 450, never fogged, drawn first, follows the camera so it has no parallax */
export const SkyDome: React.FC<{dome: DomeCols; pos: THREE.Vector3; t: number}> = ({dome, pos, t}) => {
  const m = useMemo(() => new THREE.ShaderMaterial({vertexShader: VERT, fragmentShader: FRAG, side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, toneMapped: false,
    uniforms: {cTop: {value: new THREE.Color()}, cMid: {value: new THREE.Color()}, cHor: {value: new THREE.Color()}, cCloud: {value: new THREE.Color()}, uCloud: {value: 1}, uT: {value: 0}}}), []);
  (m.uniforms.cTop.value as THREE.Color).set(dome.top); (m.uniforms.cMid.value as THREE.Color).set(dome.mid); (m.uniforms.cHor.value as THREE.Color).set(dome.hor);
  (m.uniforms.cCloud.value as THREE.Color).set(dome.cloudCol ?? '#ffffff'); m.uniforms.uCloud.value = dome.cloud ?? 1; m.uniforms.uT.value = t;
  return <mesh geometry={_geo} material={m} position={pos} scale={400} renderOrder={-100} frustumCulled={false} />;
};

// ---------- the landscape: flat near the set, then rolling hills; a belt of trees between ----------
const hash = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const noise1 = (x: number) => { const i = Math.floor(x), f = x - i, s = f * f * (3 - 2 * f); return hash(i) * (1 - s) + hash(i + 1) * s; };
const noise2 = (x: number, y: number) => { const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy), h = (a: number, b: number) => hash(a * 57.3 + b * 131.9);
  return (h(ix, iy) * (1 - sx) + h(ix + 1, iy) * sx) * (1 - sy) + (h(ix, iy + 1) * (1 - sx) + h(ix + 1, iy + 1) * sx) * sy; };
const sstep = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
/** terrain height (kit units) at offset (x, z) from the land centre: 0 inside `flat`, hills rising to `hill` by `far` */
export const landH = (x: number, z: number, flat: number, far: number, hill: number, seed: number) => {
  const r = Math.hypot(x, z), a = Math.atan2(z, x), ridge = 0.45 + 0.55 * noise1(a * 2.2 + seed) * 0.6 + 0.4 * noise1(a * 5.1 + seed * 3.3);
  return sstep(flat, far, r) * hill * (0.35 + 0.65 * ridge) * (0.7 + 0.3 * noise2(x / 55 + seed, z / 55)) + 0.5 * noise2(x / 18, z / 18) * sstep(flat, flat * 2.2, r);
};

/** LAND: a big ground (default 1400 x 1400) under the set, its own meadow texture continuing the near ground, hills from `flat` out, plus a
 *  belt of low-poly trees `trees` strong between `treeIn` and `treeOut` and on the lower hills. p = centre of the flat part. Draws no solid. */
export const Land: React.FC<{p: V3; size?: number; flat?: number; far?: number; hill?: number; pbr?: [string, number]; tint?: string; seed?: number;
  trees?: number; treeIn?: number; treeOut?: number; leaf?: string[]}> = ({p, size = 1400, flat = 48, far = 340, hill = 34, pbr = ['meadow', 16], tint = '#ffffff', seed = 3,
  trees = 380, treeIn = 52, treeOut = 190, leaf = ['#55802a', '#648f32', '#4b742a', '#729a3a', '#5a8636', '#7c9c3a']}) => {
  const geo = useMemo(() => { const N = 200, g = new THREE.PlaneGeometry(size, size, N, N); g.rotateX(-Math.PI / 2); const P = g.attributes.position;
    for (let i = 0; i < P.count; i++) P.setY(i, landH(P.getX(i), P.getZ(i), flat, far, hill, seed)); g.computeVertexNormals();
    const uv = g.attributes.uv, k = size / pbr[1]; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * k, uv.getY(i) * k);
    // LAWN COLOUR: big soft patches (lighter dry grass, darker lush grass) and a darker, bluer green toward the hills, so the far field is not one flat colour
    const col = new Float32Array(P.count * 3), a = new THREE.Color('#7fa65a'), b = new THREE.Color('#b4bd68'), c = new THREE.Color('#4f7f4a'), t = new THREE.Color();
    for (let i = 0; i < P.count; i++) { const x = P.getX(i), z = P.getZ(i), r = Math.hypot(x, z), n = noise2(x / 38 + seed, z / 38) * 0.65 + noise2(x / 9, z / 9) * 0.35;
      t.copy(a).lerp(b, Math.min(1, Math.max(0, (n - 0.35) * 1.8))).lerp(c, sstep(60, 240, r) * 0.7 + P.getY(i) / (hill * 2.4)); col[i * 3] = t.r; col[i * 3 + 1] = t.g; col[i * 3 + 2] = t.b; }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3)); return g; }, [size, flat, far, hill, seed]);
  const mat = useMemo(() => { const m = pbrMat(pbr[0], [1, 1], tint); m.normalScale.setScalar(0.6); m.vertexColors = true; return m; }, []);
  const tree = useMemo(() => { const parts: THREE.BufferGeometry[] = [], col = (g: THREE.BufferGeometry, c: string) => { const k = new THREE.Color(c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = k.r; a[i * 3 + 1] = k.g; a[i * 3 + 2] = k.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
    const trunk = new THREE.CylinderGeometry(0.16, 0.26, 2.2, 6); trunk.translate(0, 1.1, 0); parts.push(col(trunk, '#5a4030'));
    for (const [x, y, z, r, s] of [[0, 3.1, 0, 1.55, 1.15], [0.6, 4.1, 0.2, 1.15, 1], [-0.5, 4.8, -0.2, 0.85, 1]] as number[][]) { const b = new THREE.IcosahedronGeometry(r, 1); b.scale(1, s, 1); b.translate(x, y, z); parts.push(col(b, '#ffffff')); }
    return mergeGeometries(parts.map((g) => g.toNonIndexed()))!; }, []);
  const pine = useMemo(() => { const parts: THREE.BufferGeometry[] = [], col = (g: THREE.BufferGeometry, c: string) => { const k = new THREE.Color(c), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = k.r; a[i * 3 + 1] = k.g; a[i * 3 + 2] = k.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
    const trunk = new THREE.CylinderGeometry(0.12, 0.2, 1.6, 6); trunk.translate(0, 0.8, 0); parts.push(col(trunk, '#5a4030'));
    for (const [y, r, h] of [[1.5, 1.25, 2.3], [2.7, 0.95, 2.0], [3.8, 0.62, 1.7]] as number[][]) { const c = new THREE.ConeGeometry(r, h, 7); c.translate(0, y + h / 2, 0); parts.push(col(c, '#ffffff')); }
    return mergeGeometries(parts.map((g) => g.toNonIndexed()))!; }, []);
  const refP = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const m = refP.current!, o = new THREE.Object3D(), c = new THREE.Color(); let placed = 0; const want = Math.round(trees * 0.45);
    for (let i = 0; i < want * 4 && placed < want; i++) { const a = hash(i * 7.7 + seed * 2) * 6.2832, r = treeIn + 8 + (treeOut - treeIn) * Math.pow(hash(i * 3.9 + seed), 0.7), x = Math.cos(a) * r, z = Math.sin(a) * r;
      if (hash(i * 15.9 + seed) > 0.25 + 0.6 * sstep(treeIn, treeIn * 2, r)) continue;
      const k = (0.55 + 0.7 * hash(i * 11.1 + seed)) * (1 + 0.45 * sstep(80, 190, r)), y = landH(x, z, flat, far, hill, seed);
      o.position.set(x, y - 0.1, z); o.rotation.set(0, hash(i * 17.3) * 6.28, 0); o.scale.set(k, k * (0.9 + 0.5 * hash(i * 19.7)), k); o.updateMatrix(); m.setMatrixAt(placed, o.matrix);
      c.set(['#3d6a30', '#35602f', '#46763a', '#3f6e34'][Math.floor(hash(i * 23.1 + seed) * 4)]).offsetHSL(0, 0, (hash(i * 29.3) - 0.5) * 0.06); m.setColorAt(placed, c); placed++; }
    m.count = placed; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }, []);
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const m = ref.current!, o = new THREE.Object3D(), c = new THREE.Color(); let placed = 0;
    for (let i = 0; i < trees * 4 && placed < trees; i++) { const a = hash(i * 3.7 + seed) * 6.2832, r = treeIn + (treeOut - treeIn) * Math.pow(hash(i * 5.3 + seed), 0.8), x = Math.cos(a) * r, z = Math.sin(a) * r;
      if (hash(i * 11.9 + seed) > 0.35 + 0.65 * sstep(treeIn, treeIn * 1.8, r) * (1 - 0.5 * sstep(treeOut * 0.8, treeOut, r))) continue;   // sparse near the set, clumped
      const k = (0.5 + 0.6 * hash(i * 13.1 + seed)) * (1 + 0.35 * sstep(80, 190, r)), y = landH(x, z, flat, far, hill, seed);
      o.position.set(x, y - 0.1, z); o.rotation.set(0, hash(i * 17.3) * 6.28, 0); o.scale.set(k, k * (0.9 + 0.5 * hash(i * 19.7)), k); o.updateMatrix(); m.setMatrixAt(placed, o.matrix);
      c.set(leaf[Math.floor(hash(i * 23.1 + seed) * leaf.length)]).offsetHSL(0, 0, (hash(i * 29.3) - 0.5) * 0.08); m.setColorAt(placed, c); placed++; }
    m.count = placed; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }, []);
  return (<group position={p}>
    <mesh geometry={geo} material={mat} receiveShadow />
    <instancedMesh ref={ref} args={[tree, undefined, trees]} frustumCulled={false}><meshStandardMaterial vertexColors roughness={0.95} /></instancedMesh>
    <instancedMesh ref={refP} args={[pine, undefined, Math.round(trees * 0.45)]} frustumCulled={false}><meshStandardMaterial vertexColors roughness={0.95} /></instancedMesh>
  </group>);
};
