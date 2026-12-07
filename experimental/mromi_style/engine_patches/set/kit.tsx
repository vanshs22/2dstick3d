// ENGINE set/kit: shared set-building helpers. Real photo PBR (CC0 Poly Haven) with per-material detail strength, box-projected UVs on Forma meshes,
// glossy car paint and glass, dressing primitives, seeded InstancedMesh scatter, and frame-driven animated water. Learned from the rick-clips-shorts skill.
// Needs public/pbr (python3 experimental/mromi_style/fetch_pbr.py <kit>/public/pbr). Every frame is a pure function of the frame number.
import React, {useMemo} from 'react';
import {staticFile, delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
export type V3 = [number, number, number];
export const S = 0.6;   // Forma assumes a 1.75 m person; the rig is about 1.0 m, so every prop is scaled by this
export type FM = {p: number[]; n: number[]; i: number[]; c: string; em: string | null};
const FDREG: Record<string, FM[]> = {};
export const registerForma = (fd: Record<string, FM[]>) => Object.assign(FDREG, fd);
// ---- real photo PBR (CC0, Poly Haven): colour + normal + roughness maps, loaded once from public/pbr
export const PBR_NAMES = ['road', 'walk', 'brick', 'plaster', 'wood', 'sand', 'cab'];
export const IMGS: Record<string, HTMLImageElement> = {};
export const PBR_READY: Promise<void> = Promise.all(PBR_NAMES.flatMap((n) => ['Diffuse', 'nor_gl', 'Rough', 'AO'].map((m) => new Promise<void>((res) => { const im = new Image(); im.onload = () => { IMGS[n + '_' + m] = im; res(); }; im.onerror = () => res(); im.src = staticFile(`pbr/${n}_${m}.jpg`); })))).then(() => undefined);
export const PBR_HOLD = delayRender('pbr textures'); PBR_READY.then(() => setTimeout(() => continueRender(PBR_HOLD), 1500));
export const STR: Record<string, number> = {plaster: 0.25, wood: 0.35, cab: 0.3, walk: 0.5, road: 0.5, sand: 0.6, brick: 0.7};   // detail strength per material (rick-clips-shorts: flat painted surfaces stay quiet)
export const FLAT: Record<string, HTMLCanvasElement> = {};
export const flatImg = (n: string) => { if (FLAT[n]) return FLAT[n]; const im = IMGS[n + '_Diffuse'], c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d')!; g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, c.width, c.height), a = d.data, k = STR[n] ?? 1; const m = [0, 0, 0]; for (let i = 0; i < a.length; i += 4) { m[0] += a[i]; m[1] += a[i + 1]; m[2] += a[i + 2]; } const N = a.length / 4; for (let i = 0; i < a.length; i += 4) for (let q = 0; q < 3; q++) a[i + q] = m[q] / N + (a[i + q] - m[q] / N) * k; g.putImageData(d, 0, 0); return (FLAT[n] = c); };
export const pbrTex = (k: string, rep: [number, number], srgb: boolean) => { const t = new THREE.Texture(k.endsWith('_Diffuse') ? flatImg(k.slice(0, -8)) : IMGS[k]); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
export const pbrMat = (n: string, rep: [number, number], color = '#ffffff', rough = 1) => { const m = new THREE.MeshStandardMaterial({color, map: pbrTex(n + '_Diffuse', rep, true), normalMap: pbrTex(n + '_nor_gl', rep, false), roughnessMap: pbrTex(n + '_Rough', rep, false), aoMap: pbrTex(n + '_AO', rep, false), aoMapIntensity: 1, roughness: rough, metalness: 0}); m.aoMap!.channel = 0; m.normalScale.setScalar(STR[n] ?? 1); m.aoMapIntensity = 0.5 + 0.5 * (STR[n] ?? 1); if (n === 'wood') m.envMapIntensity = 0.25; return m; };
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
export const Scatter = ({p, w, d, n, size, cols, kind = 'pebble', seed = 1}: {p: V3; w: number; d: number; n: number; size: number; cols: string[]; kind?: 'pebble' | 'blade'; seed?: number}) => {
  const ref = React.useRef<THREE.InstancedMesh>(null);
  useMemo(() => { /* positions set in layout effect below */ }, []);
  React.useLayoutEffect(() => { const m = ref.current!; let q = seed * 9301 + 49297; const r = () => { q = (q * 16807) % 2147483647; return q / 2147483647; }; const o = new THREE.Object3D(), c = new THREE.Color();
    for (let i = 0; i < n; i++) { const sz = size * (0.5 + r()); o.position.set((r() - 0.5) * w, kind === 'blade' ? sz * 0.5 : sz * 0.35, (r() - 0.5) * d); o.rotation.set(kind === 'blade' ? (r() - 0.5) * 0.5 : r() * 3, r() * 6.28, kind === 'blade' ? (r() - 0.5) * 0.5 : r() * 3); o.scale.set(sz, kind === 'blade' ? sz * 14 : sz * (0.5 + r() * 0.5), sz); o.updateMatrix(); m.setMatrixAt(i, o.matrix); c.set(cols[Math.floor(r() * cols.length)]).offsetHSL(0, 0, (r() - 0.5) * 0.08); m.setColorAt(i, c); }
    m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; }, []);
  return <instancedMesh ref={ref} args={[undefined, undefined, n]} position={p} castShadow receiveShadow>{kind === 'blade' ? <coneGeometry args={[0.016, 0.05, 4]} /> : <icosahedronGeometry args={[1, 0]} />}<meshStandardMaterial roughness={0.8} /></instancedMesh>;
};
// animated water: two tileable procedural normal maps drifting in opposite directions, driven by the frame number (deterministic)
export const waterNormal = (seed: number) => { const N = 256, h = new Float32Array(N * N), W = [[3, 2, 1.0], [5, 7, 0.6], [11, 4, 0.35], [2, 9, 0.5], [13, 12, 0.2], [7, 3, 0.45]];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; for (const [a, b, k] of W) v += k * Math.sin(2 * Math.PI * (a * x / N + b * y / N) + seed * (a + b)); h[y * N + x] = v; }
  const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d')!, im = g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N], dy = h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x], l = Math.hypot(dx * 0.8, dy * 0.8, 1), i = (y * N + x) * 4; im.data[i] = (-dx * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 1] = (-dy * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 12); t.anisotropy = 8; return t; };
export const Water = ({x, f}: {x: number; f: number}) => {
  const [a, b] = useMemo(() => [waterNormal(0.3), waterNormal(1.7)], []);
  a.offset.set(f * 0.0041, f * 0.0017); b.offset.set(-f * 0.0029, f * 0.0036);
  const wash = 0.5 + 0.5 * Math.sin(f * 0.07), wash2 = 0.5 + 0.5 * Math.sin(f * 0.07 + 2.1);
  return (<group>
    <mesh position={[x, -0.05, -8]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[260, 60]} /><meshPhysicalMaterial color="#1d5870" roughness={0.1} metalness={0} clearcoat={1} envMapIntensity={1.6} normalMap={a} normalScale={new THREE.Vector2(0.5, 0.5)} /></mesh>
    <mesh position={[x, -0.04, -8]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[260, 60]} /><meshPhysicalMaterial color="#2a7088" transparent opacity={0.45} roughness={0.1} metalness={0} envMapIntensity={1.6} normalMap={b} normalScale={new THREE.Vector2(0.5, 0.5)} /></mesh>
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
export const loadModels = (names: string[]): Promise<void> => { const h = delayRender('models', {timeoutInMilliseconds: 300000}), L = new GLTFLoader(); return Promise.all(names.map((n) => new Promise<void>((res) => L.load(staticFile(`models/${n}/${n}.gltf`), (g) => { GLB[n] = g.scene; res(); }, undefined, () => res())))).then(() => { setTimeout(() => continueRender(h), 1000); }); };
// h = height in rig metres (real object height x 0.6); sits on y=0, centred on x/z
export const Mdl: React.FC<{src: string; p: V3; h: number; ry?: number; tint?: string}> = ({src, p, h, ry = 0, tint}) => {
  const g = useMemo(() => { const o = GLB[src]; if (!o) return null; const c = o.clone(true), bb = new THREE.Box3().setFromObject(c), sz = bb.getSize(new THREE.Vector3()), k = h / sz.y, w = new THREE.Group();
    c.traverse((m) => { const q = m as THREE.Mesh; if (q.isMesh) { q.castShadow = q.receiveShadow = true; const ms = (Array.isArray(q.material) ? q.material : [q.material]) as THREE.MeshStandardMaterial[]; for (const mm of ms) { mm.envMapIntensity = 0.9; if (tint) mm.color = new THREE.Color(tint); } } });
    c.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); w.add(c); w.scale.setScalar(k); return w; }, [src, h]);
  return g ? <primitive object={g} position={p} rotation={[0, ry, 0]} /> : null;
};
