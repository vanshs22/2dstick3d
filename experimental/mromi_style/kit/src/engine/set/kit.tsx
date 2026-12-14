// ENGINE set/kit: shared set-building helpers. Real photo PBR (CC0 Poly Haven) with per-material detail strength, box-projected UVs on Forma meshes,
// glossy car paint and glass, dressing primitives, seeded InstancedMesh scatter, and frame-driven animated water. Learned from the rick-clips-shorts skill.
// Needs public/pbr (python3 experimental/mromi_style/fetch_pbr.py <kit>/public/pbr). Every frame is a pure function of the frame number.
import React, {useMemo} from 'react';
import {staticFile, delayRender, continueRender, cancelRender} from 'remotion';
import * as THREE from 'three';
import {NOINK} from '../look/ink';
import {REAL} from '../look/real';
import {XV, LOOK_STYLE} from '../look/look';
import {PH_H} from './ph_dims';
export type V3 = [number, number, number];
export const S = 0.6;   // Forma assumes a 1.75 m person; the rig is about 1.0 m, so every prop is scaled by this
export type FM = {p: number[]; n: number[]; i: number[]; c: string; em: string | null};
const FDREG: Record<string, FM[]> = {};
export const registerForma = (fd: Record<string, FM[]>) => Object.assign(FDREG, fd);
// ---- real photo PBR (CC0, Poly Haven): colour + normal + roughness maps, loaded once from public/pbr
export const PBR_NAMES = ['road', 'walk', 'brick', 'plaster', 'wood', 'sand', 'cab', 'forest', 'karoo', 'beach', 'planks', 'curb', 'meadow'];
export const IMGS: Record<string, HTMLImageElement> = {};
export const PBR_READY: Promise<void> = typeof Image === 'undefined' ? Promise.resolve() /* node (gates, tools): no textures */ : Promise.all(PBR_NAMES.flatMap((n) => ['Diffuse', 'nor_gl', 'Rough', 'AO'].map((m) => new Promise<void>((res) => { const im = new Image(); im.onload = () => { IMGS[n + '_' + m] = im; res(); }; im.onerror = () => cancelRender(new Error(`missing texture public/pbr/${n}_${m}.jpg (run fetch_pbr.py)`)); im.src = staticFile(`pbr/${n}_${m}.jpg`); })))).then(() => undefined);
export const PBR_HOLD = delayRender('pbr textures'); PBR_READY.then(() => setTimeout(() => continueRender(PBR_HOLD), 1500));
export const STR: Record<string, number> = {plaster: 0.25, wood: 0.35, cab: 0.3, walk: 0.5, road: 0.5, sand: 0.6, brick: 0.7};   // detail strength per material (rick-clips-shorts: flat painted surfaces stay quiet)
export const FLAT: Record<string, HTMLCanvasElement> = {};
export const flatImg = (n: string) => { if (FLAT[n]) return FLAT[n]; const im = IMGS[n + '_Diffuse'], c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d')!; g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height), a = d.data, k = STR[n] ?? 1; const m = [0, 0, 0]; for (let i = 0; i < a.length; i += 4) { m[0] += a[i]; m[1] += a[i + 1]; m[2] += a[i + 2]; } const N = a.length / 4; for (let i = 0; i < a.length; i += 4) for (let q = 0; q < 3; q++) a[i + q] = m[q] / N + (a[i + q] - m[q] / N) * k; g.putImageData(d, 0, 0); return (FLAT[n] = c); };
export const pbrTex = (k: string, rep: [number, number], srgb: boolean) => { const t = new THREE.Texture(k.endsWith('_Diffuse') && !REAL ? flatImg(k.slice(0, -8)) : IMGS[k]);   /* REAL: the photo texture as shot */ t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
export const pbrMat = (n: string, rep: [number, number], color = '#ffffff', rough = 1) => { const m = new THREE.MeshStandardMaterial({color, map: pbrTex(n + '_Diffuse', rep, true), normalMap: pbrTex(n + '_nor_gl', rep, false), roughnessMap: pbrTex(n + '_Rough', rep, false), aoMap: pbrTex(n + '_AO', rep, false), aoMapIntensity: 1, roughness: rough, metalness: 0}); m.aoMap!.channel = 0; m.normalScale.setScalar(STR[n] ?? 1); m.aoMapIntensity = 0.5 + 0.5 * (STR[n] ?? 1); if (n === 'wood') m.envMapIntensity = 0.25; if (n === 'sand' || n === 'road' || n === 'walk') m.envMapIntensity = 0.3;   // ground is matte: full sky reflection at grazing angles made a pale band that floats far objects
  return m; };
export const INK = '#14162c';
export const Bx = ({p, s, c, e = 0, ry = 0, pbr}: {p: V3; s: V3; c: string; e?: number; ry?: number; pbr?: [string, number]}) => { const m = useMemo(() => pbr ? pbrMat(pbr[0], [Math.max(s[0], s[2]) / pbr[1], s[1] / pbr[1]], c) : null, []); return <mesh position={p} rotation={[0, ry, 0]} castShadow receiveShadow><boxGeometry args={s} />{m ? <primitive object={m} attach="material" /> : <meshStandardMaterial color={c} roughness={0.85} emissive={c} emissiveIntensity={e} />}</mesh>; };
export const cv = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
export const Tex = ({p, s, t, ry = 0, rx = 0, em = 1}: {p: V3; s: [number, number]; t: THREE.Texture; ry?: number; rx?: number; em?: number}) => <mesh position={p} rotation={[rx, ry, 0]}><planeGeometry args={s} /><meshBasicMaterial map={t} toneMapped={false} color={new THREE.Color(em, em, em)} /></mesh>;
export const FG: React.FC<{src: string; p: V3; h?: number; w?: number; ry?: number; tint?: string; pbr?: [string, number]; stretch?: [number, number, number]}> = ({src, p, h, w, ry = 0, tint, pbr, stretch = [1, 1, 1]}) => {
  const m = useMemo(() => {
    const ms = FDREG[src], inner = new THREE.Group(), g = new THREE.Group();
    const lum = (c: string) => { const q = new THREE.Color(c); return 0.3 * q.r + 0.59 * q.g + 0.11 * q.b; };
    for (const [di, d] of ms.entries()) { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(d.p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(d.n, 3)); geo.setIndex(d.i);
      const col = new THREE.Color(tint || d.c), hsl = {h: 0, s: 0, l: 0}; col.getHSL(hsl); col.setHSL(hsl.h, Math.min(1, hsl.s * 1.35), hsl.l);
      const ext = [0, 1, 2].map((a) => { let lo = 1e9, hi = -1e9; for (let q = a; q < d.p.length; q += 3) { lo = Math.min(lo, d.p[q]); hi = Math.max(hi, d.p[q]); } return hi - lo; }); const thin = Math.min(...ext) < 0.2 && Math.max(...ext) > 2;   // glass panes stay plain
      const usePbr = !!pbr && !thin; if (usePbr) { const uv: number[] = [], t = pbr![1]; for (let q = 0; q < d.p.length; q += 3) { const nx = Math.abs(d.n[q]), ny = Math.abs(d.n[q + 1]), nz = Math.abs(d.n[q + 2]); const X = d.p[q], Y = d.p[q + 1], Z = d.p[q + 2]; if (ny > nx && ny > nz) uv.push(X / t, Z / t); else if (nx > nz) uv.push(Z / t, Y / t); else uv.push(X / t, Y / t); } geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); }
      const car = src.startsWith('car'), paint = car && lum(d.c) > 0.05;
      const mat: THREE.Material | null = thin && pbr ? new THREE.MeshPhysicalMaterial({color: '#1c2a38', metalness: 0.9, roughness: 0.04, envMapIntensity: 1.4}) : car ? new THREE.MeshPhysicalMaterial({color: paint ? (tint || d.c) : '#0c0d10', metalness: paint ? 0.55 : 0.3, roughness: paint ? 0.22 : 0.18, clearcoat: paint ? 1 : 0, clearcoatRoughness: 0.08, envMapIntensity: 1.3}) : null;
      const mesh = new THREE.Mesh(geo, mat ? mat : usePbr ? pbrMat(pbr![0], [1, 1], tint || '#ffffff') : new THREE.MeshStandardMaterial({color: col, roughness: 0.9, metalness: 0, emissive: d.em ? new THREE.Color(d.em) : undefined, emissiveIntensity: 1})); mesh.castShadow = mesh.receiveShadow = true; mesh.userData.hullSrc = 1; inner.add(mesh); }
    if (pbr) inner.userData.noHull = 1;
    const bb = new THREE.Box3().setFromObject(inner), sz = bb.getSize(new THREE.Vector3()), k = h ? h / sz.y : w ? w / sz.x : 1;
    for (const mesh of [...inner.children] as THREE.Mesh[]) { if (pbr) break; const hm = new THREE.MeshBasicMaterial({color: INK, side: THREE.BackSide}); hm.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position + normal * ${(0.035 / k).toFixed(4)};`); }; inner.add(new THREE.Mesh(mesh.geometry, hm)); }
    inner.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); g.add(inner); g.scale.set(k * stretch[0], k * stretch[1], k * stretch[2]); return g; }, [src, h, w]);
  return <group position={p} rotation={[0, ry, 0]}><primitive object={m} /></group>;
};
export const Glow = ({p, c = '#ffe0a0', i = 22, d = 10}: {p: V3; c?: string; i?: number; d?: number}) => <pointLight position={p} intensity={i} distance={d} decay={1.4} color={c} />;
export const Pl = ({p, s, ry = 0, rx = 0, map, c, e = 0, basic = false, pbr}: {p: V3; s: [number, number]; ry?: number; rx?: number; map?: THREE.Texture; c?: string; e?: number; basic?: boolean; pbr?: [string, number, string?, number?]}) => {
  const m = useMemo(() => pbr ? pbrMat(pbr[0], [s[0] / pbr[1], s[1] / pbr[1]], pbr[2], pbr[3]) : null, []);
  return <mesh position={p} rotation={[rx, ry, 0]} receiveShadow><planeGeometry args={s} />{m ? <primitive object={m} attach="material" /> : basic ? <meshBasicMaterial map={map} color={c || '#fff'} toneMapped={false} /> : <meshStandardMaterial map={map} color={c || '#fff'} roughness={0.9} emissive={c || '#fff'} emissiveIntensity={e} />}</mesh>;
};
export const signT = (t: string) => cv(256, 40, (g) => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 256, 40); g.fillStyle = '#fff'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.fillText(t, 128, 31); });
const _S = 0.6;   // Forma assumes a 1.75 m person; the rig is about 1.0 m, so every prop is scaled by this
// dressing helpers: cylinder, sphere, bush clump, and a seeded InstancedMesh scatter (pebbles, shells, grass blades)
export const Cy = ({p, r, h, c, r2, rx = 0, rz = 0, e = 0}: {p: V3; r: number; h: number; c: string; r2?: number; rx?: number; rz?: number; e?: number}) => <mesh position={p} rotation={[rx, 0, rz]} castShadow receiveShadow><cylinderGeometry args={[r2 ?? r, r, h, 16]} /><meshStandardMaterial color={c} roughness={0.55} emissive={c} emissiveIntensity={e} /></mesh>;
export const Ball = ({p, r, c, sq = 1}: {p: V3; r: number; c: string; sq?: number}) => <mesh position={p} scale={[1, sq, 1]} castShadow receiveShadow><sphereGeometry args={[r, 20, 14]} /><meshStandardMaterial color={c} roughness={0.5} /></mesh>;
export const Bush = ({p, r = 0.4, c = '#3f7f3a'}: {p: V3; r?: number; c?: string}) => <group position={p}>{[[0, 0, 0, 1], [0.55, -0.1, 0.1, 0.7], [-0.5, -0.1, 0.15, 0.75], [0.1, 0.35, -0.1, 0.65]].map(([a, b, d, k], i) => <Ball key={i} p={[(a as number) * r, (b as number) * r + r * 0.7, (d as number) * r]} r={r * (k as number)} c={c} />)}</group>;
/** kind 'grass': a ground CARPET of real-size blades, size = blade height in m (0.08-0.16). Use it on every grass ground: a bare
 *  textured plane under flat cards is what makes them look pasted on. 'blade' is the old micro-blade (1-2 cm, near invisible). */
const grassGeo = new THREE.ConeGeometry(0.5, 1, 3); grassGeo.translate(0, 0.5, 0);
/** shade (grass only): [x, z, r][] world-space shade pools, e.g. one per tree crown. Grass under a crown is darker, so the tree
 *  stands in its own shadow instead of on an evenly lit lawn. */
export const Scatter = ({p, w, d, n, size, cols, kind = 'pebble', seed = 1, shade}: {p: V3; w: number; d: number; n: number; size: number; cols: string[]; kind?: 'pebble' | 'blade' | 'grass'; seed?: number; shade?: [number, number, number][]}) => {
  const ref = React.useRef<THREE.InstancedMesh>(null);
  useMemo(() => { /* positions set in layout effect below */ }, []);
  React.useLayoutEffect(() => { const m = ref.current!; let q = seed * 9301 + 49297; const r = () => { q = (q * 16807) % 2147483647; return q / 2147483647; }; const o = new THREE.Object3D(), c = new THREE.Color();
    if (kind === 'grass') { m.layers.set(NOINK); /* inked blades read as black hairs */ for (let i = 0; i < n; i++) { const h = size * (0.45 + r() * 0.9); o.position.set((r() - 0.5) * w, 0, (r() - 0.5) * d); o.rotation.set((r() - 0.5) * 0.7, r() * 6.28, (r() - 0.5) * 0.7); o.scale.set(0.012 + r() * 0.008, h, 0.012); o.updateMatrix(); m.setMatrixAt(i, o.matrix); c.set(cols[Math.floor(r() * cols.length)]).offsetHSL(0, 0, (r() - 0.5) * 0.1);
        if (shade) { let k = 1; for (const [sx, sz, sr] of shade) { const dd = Math.hypot(p[0] + o.position.x - sx, p[2] + o.position.z - sz) / sr; k = Math.min(k, 0.4 + 0.6 * Math.min(1, Math.max(0, (dd - 0.25) / 0.75))); } c.multiplyScalar(k); }
        m.setColorAt(i, c); }
      m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; return; }
    for (let i = 0; i < n; i++) { const sz = size * (0.5 + r()); o.position.set((r() - 0.5) * w, kind === 'blade' ? sz * 0.5 : sz * 0.35, (r() - 0.5) * d); o.rotation.set(kind === 'blade' ? (r() - 0.5) * 0.5 : r() * 3, r() * 6.28, kind === 'blade' ? (r() - 0.5) * 0.5 : r() * 3); o.scale.set(sz, kind === 'blade' ? sz * 14 : sz * (0.5 + r() * 0.5), sz); o.updateMatrix(); m.setMatrixAt(i, o.matrix); c.set(cols[Math.floor(r() * cols.length)]).offsetHSL(0, 0, (r() - 0.5) * 0.08); m.setColorAt(i, c); }
    m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }, []);
  if (kind === 'grass') return <instancedMesh ref={ref} args={[grassGeo, undefined, n]} position={p} receiveShadow><meshStandardMaterial roughness={0.9} /></instancedMesh>;
  return <instancedMesh ref={ref} args={[undefined, undefined, n]} position={p} castShadow receiveShadow>{kind === 'blade' ? <coneGeometry args={[0.016, 0.05, 4]} /> : <icosahedronGeometry args={[1, 0]} />}<meshStandardMaterial roughness={0.8} /></instancedMesh>;
};
// animated water: two tileable procedural normal maps drifting in opposite directions, driven by the frame number (deterministic)
export const waterNormal = (seed: number) => { const N = 256, h = new Float32Array(N * N), W = [[3, 2, 1.0], [5, 7, 0.6], [11, 4, 0.35], [2, 9, 0.5], [13, 12, 0.2], [7, 3, 0.45]];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; for (const [a, b, k] of W) v += k * Math.sin(2 * Math.PI * (a * x / N + b * y / N) + seed * (a + b)); h[y * N + x] = v; }
  const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d')!, im = g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N], dy = h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x], l = Math.hypot(dx * 0.8, dy * 0.8, 1), i = (y * N + x) * 4; im.data[i] = (-dx * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 1] = (-dy * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 12); t.anisotropy = 8; return t; };
// sea: subdivided plane with 4 Gerstner waves (vertex height + analytic normals), depth colour gradient shallow->deep, crest foam, fresnel sky reflection from the HDRI,
// horizon haze, plus a drifting detail normal map. Driven by the frame number only.
const seaMat = (nrm: THREE.Texture) => { const m = new THREE.MeshPhysicalMaterial({color: '#2a7a90', roughness: 0.16, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.25, envMapIntensity: 1.5, normalMap: nrm, normalScale: new THREE.Vector2(0.35, 0.35)});
  m.onBeforeCompile = (sh) => { sh.uniforms.uWT = WIND_T;
    sh.vertexShader = `uniform float uWT; varying float vWy; varying float vWz;
      const vec4 WA = vec4(0.07, 0.045, 0.03, 0.02), WK = vec4(0.9, 1.7, 2.9, 4.6), WS = vec4(1.1, 1.5, 1.9, 2.4);
      const vec2 D0 = vec2(0.2, -1.), D1 = vec2(-0.5, -0.85), D2 = vec2(0.8, -0.6), D3 = vec2(-0.9, -0.4);\n` + sh.vertexShader
      .replace('#include <beginnormal_vertex>', `float wy = 0., wdx = 0., wdz = 0.;
        for (int i = 0; i < 4; i++) { vec2 d = i == 0 ? D0 : i == 1 ? D1 : i == 2 ? D2 : D3; float k = WK[i], a = WA[i], ph = k * dot(d, position.xz) + uWT * WS[i]; wy += a * sin(ph); wdx += a * k * d.x * cos(ph); wdz += a * k * d.y * cos(ph); }
        float aw = smoothstep(9., -2., position.z); wy *= aw; wdx *= aw; wdz *= aw;
        vec3 objectNormal = normalize(vec3(-wdx, 1., -wdz)); vWy = wy; vWz = position.z - 8.;
        #ifdef USE_TANGENT
        vec3 objectTangent = vec3(tangent.xyz);
        #endif`)
      .replace('#include <begin_vertex>', 'vec3 transformed = vec3(position.x, position.y + wy, position.z);');
    sh.fragmentShader = 'varying float vWy; varying float vWz;\n' + sh.fragmentShader
      .replace('#include <color_fragment>', `#include <color_fragment>
        float dep = smoothstep(2.0, -26.0, vWz); diffuseColor.rgb = mix(vec3(0.17, 0.46, 0.48), vec3(0.025, 0.13, 0.24), pow(dep, 0.6));
        float crest = smoothstep(0.06, 0.11, vWy); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.92, 0.97, 0.97), crest * 0.5);`)
      .replace('#include <opaque_fragment>', `float hz = smoothstep(40., 150., length(vViewPosition)); outgoingLight = mix(outgoingLight, vec3(0.62, 0.74, 0.86), hz * 0.7);
        #include <opaque_fragment>`); };
  return m; };
export const Water = ({x, f}: {x: number; f: number}) => {
  const [a, mat, geo] = useMemo(() => { const n = waterNormal(0.3), g = new THREE.PlaneGeometry(260, 120, 360, 180); g.rotateX(-Math.PI / 2); return [n, seaMat(n), g] as const; }, []);
  setWind(f); a.offset.set(f * 0.0041, f * 0.0017);
  const wash = 0.5 + 0.5 * Math.sin(f * 0.07), wash2 = 0.5 + 0.5 * Math.sin(f * 0.07 + 2.1);
  return (<group>
    <mesh position={[x, -0.12, -8]} geometry={geo} material={mat} />
    {[[wash, 0], [wash2, 0.35]].map(([w, o], i) => <mesh key={i} position={[x, 0.015 + i * 0.002, 1.1 - (w as number) * 0.7 - (o as number) * 0.2]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[120, 0.12 + (w as number) * 0.25]} /><meshBasicMaterial color="#f4f8f8" transparent opacity={0.25 + (1 - (w as number)) * 0.5} toneMapped={false} depthWrite={false} /></mesh>)}
  </group>);
};

// rain: instanced thin streaks falling with the frame number (deterministic), wrapped inside a box
export const Rain = ({p, w, d, h, n = 700, f, speed = 0.55}: {p: V3; w: number; d: number; h: number; n?: number; f: number; speed?: number}) => {
  const ref = React.useRef<THREE.InstancedMesh>(null);
  const seeds = useMemo(() => { let q = 4242; const r = () => { q = (q * 16807) % 2147483647; return q / 2147483647; }; return Array.from({length: n}, () => [r(), r(), r(), 0.6 + r() * 0.8]); }, [n]);
  React.useLayoutEffect(() => { const m = ref.current!, o = new THREE.Object3D(); seeds.forEach(([a, b, c, k], i) => { const y = h - (((b + f * speed * k * 0.03) % 1) * h); o.position.set((a - 0.5) * w, y, (c - 0.5) * d); o.rotation.set(0, 0, 0.12); o.scale.set(1, k, 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix); }); m.instanceMatrix.needsUpdate = true; });
  return <instancedMesh ref={ref} args={[undefined, undefined, n]} position={p}><boxGeometry args={[0.008, 0.28, 0.008]} /><meshBasicMaterial color="#b8d0f0" transparent opacity={0.55} toneMapped={false} depthWrite={false} /></instancedMesh>;
};
// campfire flame: stacked emissive cones that flicker with the frame number, plus a warm point light
export const Flame = ({p, f, s = 1}: {p: V3; f: number; s?: number}) => {
  const fl = 0.85 + 0.15 * Math.sin(f * 0.9) * Math.sin(f * 0.37 + 1);
  return (<group position={p} scale={s}>
    {[['#ff7a1a', 0.16, 0.5], ['#ffb02a', 0.11, 0.38], ['#fff0a0', 0.06, 0.24]].map(([c, r, h], i) => <mesh key={i} position={[0, (h as number) / 2 * fl, 0]} scale={[1 + 0.08 * Math.sin(f * 0.7 + i), fl, 1]}><coneGeometry args={[r as number, h as number, 10]} /><meshBasicMaterial color={c as string} toneMapped={false} /></mesh>)}
    <pointLight position={[0, 0.5, 0]} intensity={9 * fl} distance={7} decay={1.5} color="#ff9a4a" />
  </group>);
};
// a shelf of books: one InstancedMesh, per-instance colour and height, spines facing +z
export const Books = ({p, w, n, seed = 1}: {p: V3; w: number; n: number; seed?: number}) => {
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const m = ref.current!, o = new THREE.Object3D(), c = new THREE.Color(); let q = seed * 7919 + 13; const r = () => { q = (q * 16807) % 2147483647; return q / 2147483647; }; const cols = ['#b8452f', '#2f5a8c', '#3f7f5a', '#d8a83a', '#6a3f7a', '#e8e0d0', '#c0622a']; let x = -w / 2;
    for (let i = 0; i < n; i++) { const t = 0.03 + r() * 0.04, h = 0.2 + r() * 0.14; x += t / 2; o.position.set(x, h / 2, 0); o.rotation.set(0, 0, (r() - 0.5) * (r() < 0.1 ? 0.5 : 0.03)); o.scale.set(t, h, 0.2); o.updateMatrix(); m.setMatrixAt(i, o.matrix); c.set(cols[Math.floor(r() * cols.length)]).offsetHSL(0, 0, (r() - 0.5) * 0.06); m.setColorAt(i, c); x += t / 2 + 0.002; }
    m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }, []);
  return <instancedMesh ref={ref} args={[undefined, undefined, n]} position={p} castShadow><boxGeometry args={[1, 1, 1]} /><meshStandardMaterial roughness={0.6} /></instancedMesh>;
};

// ---- real CC0 models (Poly Haven glTF, fetched by experimental/mromi_style/fetch_models.py into public/models)
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
export const GLB: Record<string, THREE.Object3D> = {};
export const loadModels = (names: string[]): Promise<void> => { const h = delayRender('models', {timeoutInMilliseconds: 300000}), L = new GLTFLoader(); return Promise.all(names.map((n) => new Promise<void>((res) => L.load(staticFile(`models/${n}/${n}.gltf`), (g) => { GLB[n] = g.scene; res(); }, undefined, () => L.load(staticFile(`models/${n}/${n}.glb`), (g) => { GLB[n] = g.scene; res(); }, undefined, () => cancelRender(new Error(`missing model public/models/${n}/${n}.gltf or ${n}.glb (run tools/fetch_assets.py)`))))))).then(() => { setTimeout(() => continueRender(h), 1000); }); };
// h = height in rig metres (real object height x 0.6); sits on y=0, centred on x/z
// wind: vertex sway grows with height^2 (trunk still, crown moves), gusts by position, fast leaf flutter; driven by WIND_T (set per frame by setWind) so every frame is deterministic
export const WIND_T = {value: 0};
export const setWind = (f: number) => { WIND_T.value = f / 30; };
/** BLEND - BAKED OCCLUSION (shade 0..1): a model lit only by sun + sky reads evenly bright top to bottom and looks pasted on.
 *  Real trees are dark at the trunk base (ground occlusion), darker inside the crown than at its rim, and brightest on top.
 *  Computed per vertex from the height above the base (uBase) and the distance from the trunk axis (uR = crown radius). */
const windify = (mm: THREE.Material, ht: number, amp: number, leaf: number, shade = 0, base = new THREE.Vector3(), rad = 1) => {
  const m = mm.clone() as THREE.MeshStandardMaterial;
  m.onBeforeCompile = (sh) => { sh.uniforms.uWT = WIND_T; sh.uniforms.uHt = {value: ht}; sh.uniforms.uAmp = {value: amp}; sh.uniforms.uLeaf = {value: leaf};
    sh.uniforms.uShade = {value: shade}; sh.uniforms.uBase = {value: base}; sh.uniforms.uRad = {value: rad};
    sh.fragmentShader = 'varying float vOcc;\n' + sh.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb *= vOcc;');
    sh.vertexShader = 'uniform float uWT,uHt,uAmp,uLeaf,uShade,uRad; uniform vec3 uBase; varying float vOcc;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      { vec3 wq = (modelMatrix * vec4(transformed, 1.)).xyz; float hf = clamp((wq.y - uBase.y) / uHt, 0., 1.), rf = clamp(length(wq.xz - uBase.xz) / uRad, 0., 1.);
        float o = mix(1. - 0.6 * uShade, 1., smoothstep(0., 0.28, hf));                                   // ground occlusion at the base
        o *= mix(1., mix(1. - 0.5 * uShade, 1., rf * rf), smoothstep(0.3, 0.55, hf));                     // crown interior darker than its rim
        o *= mix(1. - 0.22 * uShade, 1., smoothstep(0.55, 1., hf));                                       // top of the crown brightest
        vOcc = o; }
      vec3 wp0 = (modelMatrix * vec4(transformed, 1.)).xyz; float hh = clamp((wp0.y - modelMatrix[3].y) / uHt, 0., 1.); hh *= hh;
      float ph = modelMatrix[3].x * 0.35 + modelMatrix[3].z * 0.21; float gust = 0.55 + 0.45 * sin(uWT * 0.7 + ph);
      vec3 dW = vec3(1., 0., 0.35) * (0.5 + 0.5 * sin(uWT * 1.9 + ph + wp0.y * 0.6) + 0.6 * gust) * uAmp * uHt * hh + vec3(0.6, 0.3, 0.6) * sin(uWT * 9. + wp0.x * 5. + wp0.y * 7.) * 0.012 * uHt * hh * uLeaf;
      transformed += inverse(mat3(modelMatrix)) * dW;`); };
  m.customProgramCacheKey = () => 'wind' + (shade > 0 ? 'o' : ''); return m; };
/** STYLISE ON IMPORT (REFERENCE_QUALITY_PLAN phase D/E): the references are saturated and graphic, real models come in photographic. Every model's albedo
 *  (texture x colour) is pulled away from its grey by LOOK_STYLE.sat before lighting. Real look only; X('nostyle') switches it off. Models share one program per
 *  cache key, so this costs nothing per instance. */
const stylise = (mm: THREE.Material) => {
  if (!REAL || !LOOK_STYLE.sat || LOOK_STYLE.sat === 1) return mm;
  const prev = mm.onBeforeCompile, key = mm.customProgramCacheKey?.bind(mm);
  mm.onBeforeCompile = (sh, r) => { prev?.call(mm, sh, r); sh.fragmentShader = sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
      { float ly = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722)); diffuseColor.rgb = clamp(mix(vec3(ly), diffuseColor.rgb, ${LOOK_STYLE.sat.toFixed(3)}), 0., 1.); }`); };
  mm.customProgramCacheKey = () => (key ? key() : '') + 'sty' + LOOK_STYLE.sat; return mm; };
/** shade: baked occlusion strength (0 = off). Use ~0.8 on trees, ~0.5 on rocks, stumps and crates (dark where they meet the ground). */
/** world units per real metre (= S, the Forma prop scale: rig ~1.0 for a 1.75 m person) */
export const RS = S;
/** h omitted = the model's REAL size (Poly Haven dimensions, tools/ph_dims.py) - never stretch a pebble into a mountain */
export const Mdl: React.FC<{src: string; p: V3; h?: number; ry?: number; tint?: string; wind?: number; leaf?: number; shade?: number}> = ({src, p, h: h0, ry = 0, tint, wind = 0, leaf = 1, shade = 0}) => {
  const h = h0 ?? (PH_H[src] ?? 1) * RS;
  const g = useMemo(() => { const o = GLB[src]; if (!o) throw new Error(`model ${src} is not loaded (missing from loadModels, or no public/models/${src}): it would silently vanish`); const c = o.clone(true), bb = new THREE.Box3().setFromObject(c), sz = bb.getSize(new THREE.Vector3()), k = h / sz.y, w = new THREE.Group();
    c.traverse((m) => { const q = m as THREE.Mesh; if (q.isMesh) { q.castShadow = q.receiveShadow = true; const ms = (Array.isArray(q.material) ? q.material : [q.material]) as THREE.MeshStandardMaterial[]; const nm = ms.map((mm) => { const w = wind || shade ? windify(mm, h, wind, leaf, shade, new THREE.Vector3(...p), Math.max(sz.x, sz.z) * k / 2) as THREE.MeshStandardMaterial : mm; w.envMapIntensity = 0.9; if (tint) w.color = new THREE.Color(tint); return stylise(w); }); q.material = Array.isArray(q.material) ? nm : nm[0]; } });
    c.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); w.add(c); w.scale.setScalar(k); return w; }, [src, h, shade, p[0], p[1], p[2]]);
  return g ? <primitive object={g} position={p} rotation={[0, ry, 0]} /> : null;
};

/** BLEND - FEET IN THE GROUND: a tuft of grass blades around each standing/seated character, the camera-side half in front of the
 *  card so it covers the shoes. A card standing ON grass with clean shoes reads as pasted on; feet half hidden in blades read as
 *  standing IN it. Deterministic (seeded by the character), sways with the wind (WIND_T). Use on any grass / weed / sand-grass ground.
 *  people: the stage's people; cam: camera position (blades go toward it); slide: per-person card slide (rig.cardScreenSlide). */
const footBlade = new THREE.ConeGeometry(0.006, 1, 3); footBlade.translate(0, 0.5, 0);
const FootTuft = ({at, toCam, seed0, n, h, cols}: {at: THREE.Vector3; toCam: number; seed0: number; n: number; h: number; cols: string[]}) => {
  const ref = React.useRef<THREE.InstancedMesh>(null);
  React.useLayoutEffect(() => { const m = ref.current!; m.layers.set(NOINK); let seed = seed0; const r = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const o = new THREE.Object3D(), c = new THREE.Color();
    for (let j = 0; j < n; j++) { const a = toCam + (r() - 0.5) * Math.PI * 1.5, d = 0.04 + r() * 0.2, hh = h * (0.55 + r() * 0.8), ph = r() * 6.28;
      const sw = 0.12 * Math.sin(WIND_T.value * 2.3 + ph) + (r() - 0.5) * 0.5;
      o.position.set(Math.sin(a) * d, 0, Math.cos(a) * d); o.rotation.set(sw * 0.6, r() * 6.28, sw); o.scale.set(1, hh, 1); o.updateMatrix(); m.setMatrixAt(j, o.matrix); m.setColorAt(j, c.set(cols[j % cols.length])); }
    m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; });
  return <instancedMesh ref={ref} args={[footBlade, footMat, n]} position={[at.x, 0, at.z]} receiveShadow />;
};
const footMat = new THREE.MeshStandardMaterial({roughness: 0.85});
const FOOT_COLS = ['#3f7a34', '#58963f', '#2e6a34', '#6aa84a', '#4a8a3a'];
export const FootGrass = ({people, cam, slide, n = 70, h = 0.13, cols = FOOT_COLS}: {people: {p: V3; who: string; bg?: boolean}[]; cam: THREE.Vector3; slide?: (i: number) => number; n?: number; h?: number; cols?: string[]}) =>
  (<group>{people.map((q, i) => { if (q.bg) return null;   // one instanced tuft per person (was ~70 meshes each)
    const s = slide ? slide(i) : 1, base = new THREE.Vector3(...q.p), at = s === 1 ? base : cam.clone().add(base.clone().sub(cam).multiplyScalar(s)).setY(0);
    return <FootTuft key={i} at={at} toCam={Math.atan2(cam.x - at.x, cam.z - at.z)} seed0={q.who.length * 97 + 13} n={n} h={h} cols={cols} />;
  })}</group>);

/** REAL BUILDING from a Poly Haven modular facade kit (modular_urban_apartments_facade / modular_factory_facade).
 *  Those glTFs are a KIT: every module laid out side by side. Placed as one model they read as loose window panels with sky
 *  between them ("building not building"). This assembles a closed block: front + both side walls, every bay = wall module +
 *  its window/door object + plinth, a cornice over the ground floor, a crown on the roof line, piers on the corners, and a
 *  dark core box so no gap or glass ever shows sky. Module grid: bays 3 m wide (garage 6/9 m), storeys 3 m, facing +z.
 *  ground / upper: module suffixes per bay (e.g. 'door_centered_large', 'window_centered_double'); sides: bays per side wall. */
const modNode = (kit: string, name: string) => { const o = GLB[kit]?.getObjectByName(name + '_01'); return o ? o.clone(true) : null; };
const modW = (o: THREE.Object3D) => { o.position.set(0, 0, 0); o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o); return Math.round(-b.min.x / 3) * 3 || 3; };
export const Building = ({kit, p, ry = 0, ground, upper, floors, sides = 2, core = '#2a2622', lit = 0}: {kit: string; p: V3; ry?: number; ground: string[]; upper: string[]; floors: number; sides?: number; core?: string; lit?: number}) => {
  const g = useMemo(() => {
    if (!GLB[kit]) throw new Error(`Building kit ${kit} is not loaded: it would draw a bare black box`);
    const root = new THREE.Group();
    const wall = (rot: number, ox: number, oz: number, bays: {g: string; u: string}[]) => {
      const side = new THREE.Group(); side.rotation.y = rot; side.position.set(ox, 0, oz); let x = 0;
      for (const b of bays) {
        const put = (n: string, y: number) => { const o = modNode(kit, n); if (!o) return 0; const w = modW(o); o.position.set(x + w, y, 0); o.rotation.set(0, 0, 0); side.add(o); return w; };
        const w = put('wall_' + b.g, 0) || 3; put(b.g, 0); if (!put('dado_' + b.g, 0)) put('dado_standard_standard', 0);
        for (let j = 1; j < floors; j++) { put('wall_' + b.u, j * 3); put(b.u, j * 3); }
        for (let k = 0; k < w; k += 3) { const c = modNode(kit, 'cornice_standard_standard') || modNode(kit, 'cornice01_standard_standard'); if (c) { c.position.set(x + k + 3, 3, 0); side.add(c); }
          const t = modNode(kit, 'crown_standard_standard'); if (t) { t.position.set(x + k + 3, floors * 3, 0); side.add(t); } }
        x += w;
      }
      return {side, len: x};
    };
    const F = ground.map((gm, i) => ({g: gm, u: upper[i % upper.length]}));
    const front = wall(0, 0, 0, F); root.add(front.side);
    const S2 = Array.from({length: sides}, (_, i) => ({g: 'standard_standard', u: upper[i % upper.length]}));
    const left = wall(-Math.PI / 2, 0, -sides * 3, S2), right = wall(Math.PI / 2, front.len, 0, S2); root.add(left.side, right.side);
    for (const cx of [0, front.len]) for (let j = 0; j < floors; j++) { const pr = modNode(kit, 'wall_pier_standard'); if (pr) { pr.position.set(cx, j * 3, 0.02); root.add(pr); } }
    const box = new THREE.Mesh(new THREE.BoxGeometry(front.len - 0.1, floors * 3 + 0.4, sides * 3 - 0.1), new THREE.MeshStandardMaterial({color: core, roughness: 1}));
    box.position.set(front.len / 2, floors * 1.5 + 0.2, -sides * 1.5); root.add(box);
    root.traverse((m) => { const q = m as THREE.Mesh; if (q.isMesh) { q.castShadow = q.receiveShadow = true; } });
    // lit (0-1): that share of the window panes glow warm (night). Picked by a hash of the pane's position, so it never flickers.
    if (lit > 0) { root.updateMatrixWorld(true); let i = 0; root.traverse((m) => { const q = m as THREE.Mesh; if (!q.isMesh) return;
      const mat = q.material as THREE.MeshStandardMaterial; if (!/glass/.test(mat.name ?? '')) return;
      const wp = q.getWorldPosition(new THREE.Vector3()), h = Math.abs(Math.sin(wp.x * 12.9898 + wp.y * 78.233 + (i++) * 0.1) * 43758.5453) % 1;
      if (h < lit) { const g = mat.clone(); g.emissive = new THREE.Color(h < lit * 0.3 ? '#ffd9a0' : '#ffb35e'); g.emissiveIntensity = 1.6; q.material = g; } }); }
    const w = new THREE.Group(); root.position.x = -front.len / 2; w.add(root); w.scale.setScalar(RS); return w;
  }, [kit, floors, sides, ground.join(), upper.join(), lit]);
  return <primitive object={g} position={p} rotation={[0, ry, 0]} />;
};

/** REAL SEA: three's reflective Water (planar sky + scene reflection, sun glint, moving normals). Replaces the clearcoat sea for
 *  REAL scenes: a clearcoat plane reads as cyan plastic. Shallow band: a sand-tinted transparent strip over the beach edge. */
import {Water as ThreeWater} from 'three/examples/jsm/objects/Water.js';
export const SeaReal = ({z0 = 0, f, sun = new THREE.Vector3(0.4, 0.8, 0.3), color = '#0b3f57'}: {z0?: number; f: number; sun?: THREE.Vector3; color?: string}) => {
  const w = useMemo(() => { const n = waterNormal(0.3); const o = new ThreeWater(new THREE.PlaneGeometry(400, 300), {textureWidth: XV('wtex', 1024), textureHeight: XV('wtex', 1024), waterNormals: n,
    sunDirection: sun.clone().normalize(), sunColor: 0xfff4e0, waterColor: new THREE.Color(color).getHex(), distortionScale: 3.7, alpha: 1, fog: true});
    o.rotation.x = -Math.PI / 2; o.position.set(0, -0.05, z0 - 150); (o.material as THREE.ShaderMaterial).uniforms.size.value = 1.2; return o; }, []);
  (w.material as THREE.ShaderMaterial).uniforms.time.value = f / 30 * 0.6;
  return <primitive object={w} />;
};
