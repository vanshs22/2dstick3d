// 5 new reference scenes. Characters: animated-shorts-kit rig. Backgrounds: Forma-generated GLBs (desk/chair/door/window/lamp/buildings) with
// history-bean-shorts look: flat painted colour, thick inked hull outline, warm key + cool fill, haze.
import React, {useMemo, useState, useEffect} from 'react';
import {staticFile, delayRender, continueRender} from 'remotion';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
import {X0, shotAt} from './stage';
import {SHOT_START} from './timeline';
import {FD} from './formaData';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
type V3 = [number, number, number];

// ---- real photo PBR (CC0, Poly Haven): colour + normal + roughness maps, loaded once from public/pbr
const PBR_NAMES = ['road', 'walk', 'brick', 'plaster', 'wood', 'sand', 'cab'];
const IMGS: Record<string, HTMLImageElement> = {};
const PBR_READY: Promise<void> = Promise.all(PBR_NAMES.flatMap((n) => ['Diffuse', 'nor_gl', 'Rough', 'AO'].map((m) => new Promise<void>((res) => { const im = new Image(); im.onload = () => { IMGS[n + '_' + m] = im; res(); }; im.onerror = () => res(); im.src = staticFile(`pbr/${n}_${m}.jpg`); })))).then(() => undefined);
const PBR_HOLD = delayRender('pbr textures'); PBR_READY.then(() => setTimeout(() => continueRender(PBR_HOLD), 1500));
const pbrTex = (k: string, rep: [number, number], srgb: boolean) => { const t = new THREE.Texture(IMGS[k]); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
const pbrMat = (n: string, rep: [number, number], color = '#ffffff') => { const m = new THREE.MeshStandardMaterial({color, map: pbrTex(n + '_Diffuse', rep, true), normalMap: pbrTex(n + '_nor_gl', rep, false), roughnessMap: pbrTex(n + '_Rough', rep, false), aoMap: pbrTex(n + '_AO', rep, false), aoMapIntensity: 1, roughness: 1, metalness: 0}); m.aoMap!.channel = 0; if (n === 'wood') m.envMapIntensity = 0.25; return m; };
const INK = '#14162c';
const Bx = ({p, s, c, e = 0, ry = 0, pbr}: {p: V3; s: V3; c: string; e?: number; ry?: number; pbr?: [string, number]}) => { const m = useMemo(() => pbr ? pbrMat(pbr[0], [Math.max(s[0], s[2]) / pbr[1], s[1] / pbr[1]], c) : null, []); return <mesh position={p} rotation={[0, ry, 0]} castShadow receiveShadow><boxGeometry args={s} />{m ? <primitive object={m} attach="material" /> : <meshStandardMaterial color={c} roughness={0.85} emissive={c} emissiveIntensity={e} />}</mesh>; };
const cv = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const Tex = ({p, s, t, ry = 0, rx = 0, em = 1}: {p: V3; s: [number, number]; t: THREE.Texture; ry?: number; rx?: number; em?: number}) => <mesh position={p} rotation={[rx, ry, 0]}><planeGeometry args={s} /><meshBasicMaterial map={t} toneMapped={false} color={new THREE.Color(em, em, em)} /></mesh>;
const FG: React.FC<{src: string; p: V3; h?: number; w?: number; ry?: number; tint?: string; pbr?: [string, number]; stretch?: [number, number, number]}> = ({src, p, h, w, ry = 0, tint, pbr, stretch = [1, 1, 1]}) => {
  const m = useMemo(() => {
    const ms = FD[src], inner = new THREE.Group(), g = new THREE.Group();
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
const Glow = ({p, c = '#ffe0a0', i = 22, d = 10}: {p: V3; c?: string; i?: number; d?: number}) => <pointLight position={p} intensity={i} distance={d} decay={1.4} color={c} />;
const Pl = ({p, s, ry = 0, rx = 0, map, c, e = 0, basic = false, pbr}: {p: V3; s: [number, number]; ry?: number; rx?: number; map?: THREE.Texture; c?: string; e?: number; basic?: boolean; pbr?: [string, number, string?]}) => {
  const m = useMemo(() => pbr ? pbrMat(pbr[0], [s[0] / pbr[1], s[1] / pbr[1]], pbr[2]) : null, []);
  return <mesh position={p} rotation={[rx, ry, 0]} receiveShadow><planeGeometry args={s} />{m ? <primitive object={m} attach="material" /> : basic ? <meshBasicMaterial map={map} color={c || '#fff'} toneMapped={false} /> : <meshStandardMaterial map={map} color={c || '#fff'} roughness={0.9} emissive={c || '#fff'} emissiveIntensity={e} />}</mesh>;
};
const speck = (base: string, a: string, b: string, n: number, rep: [number, number], size = 512) => cv(size, size, (g) => { g.fillStyle = base; g.fillRect(0, 0, size, size); let s = 7; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? a : b; g.globalAlpha = 0.12 + r() * 0.25; const w = 2 + r() * 6; g.fillRect(r() * size, r() * size, w, w * (0.6 + r())); } g.globalAlpha = 1; }, rep);
const asphalt = speck('#4a4e5c', '#3a3d4a', '#6a6e7c', 5200, [20, 10], 256);
const walk = cv(256, 256, (g) => { g.fillStyle = '#8f8a98'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#6f6a78'; g.lineWidth = 4; g.strokeRect(0, 0, 256, 256); g.globalAlpha = 0.3; for (let i = 0; i < 300; i++) { g.fillStyle = i % 2 ? '#8e8a96' : '#a8a4b0'; g.fillRect((i * 97) % 256, (i * 57) % 256, 3, 3); } g.globalAlpha = 1; }, [14, 4]);
const wood = cv(512, 256, (g) => { g.fillStyle = '#c9925a'; g.fillRect(0, 0, 512, 256); for (let y = 0; y < 256; y += 32) { g.fillStyle = y % 64 ? '#b8814c' : '#d8a068'; g.fillRect(0, y, 512, 30); g.strokeStyle = '#7a4e2a'; g.lineWidth = 3; g.strokeRect(0, y, 512, 32); for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(((k * 83 + y * 3) % 512), y); g.lineTo(((k * 83 + y * 3) % 512), y + 32); g.stroke(); } } }, [5, 10]);
const wall = speck('#e6dcc4', '#d6c8a8', '#f4ecd8', 900, [3, 2], 256);
const sand = speck('#e4d4ae', '#c8b488', '#f4ead0', 5200, [50, 20], 256);
const sea = cv(8, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#1c6a9a'); gr.addColorStop(1, '#58c0d8'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });
const skyBeach = cv(8, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#5a8ee0'); gr.addColorStop(0.6, '#f4a878'); gr.addColorStop(1, '#ffe0a8'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });
const skyNoon = cv(8, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#4f94f0'); gr.addColorStop(1, '#cfe6ff'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });
const signT = (t: string) => cv(256, 40, (g) => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, 256, 40); g.fillStyle = '#fff'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.fillText(t, 128, 31); });
const S = 0.6;   // Forma assumes a 1.75 m person; the rig is about 1.0 m, so every prop is scaled by this
const Street = ({x}: {x: number}) => (<group>
    <Pl p={[x, -0.02, 6]} rx={-Math.PI / 2} s={[120, 60]} pbr={['road', 2.2]} />
  <Pl p={[x, 0.0, 7.4]} rx={-Math.PI / 2} s={[120, 2.8]} pbr={['walk', 0.9]} />
  <Bx p={[x, 0.07, 8.8]} s={[120, 0.14, 0.3]} c="#d8d4dc" />
  <Pl p={[x, 0.0, 17.0]} rx={-Math.PI / 2} s={[120, 3.2]} pbr={['walk', 0.9]} />
  {Array.from({length: 24}, (_, i) => <Bx key={i} p={[x - 40 + i * 3.6, 0.01, 12.8]} s={[1.8, 0.02, 0.14]} c="#f4efe0" />)}
  {[['building__5c03f2c9', -9.5, '#e6d6bc', 'plaster'], ['building__11b13bef', -2.0, '#e8c8b4', 'brick'], ['building__d91d553b', 6.5, '#d8b8a8', 'brick'], ['building__5c03f2c9', 14.5, '#c4ccd4', 'plaster']].map(([k, a, t, m], i) => <FG key={i} src={k as string} p={[x + (a as number), 0, 1.8]} w={7.5 * S * 1.9} tint={t as string} pbr={[m as string, m === 'brick' ? 0.35 : 0.5]} />)}
  {[[-9.5, 'BAKERY', '#b8452f'], [-2.0, 'CAFE', '#2f7a5a'], [6.5, 'BOOKS', '#35508c'], [14.5, 'MARKET', '#c08a2a']].map(([a, t, c], i) => <group key={'sg' + i}><Bx p={[x + (a as number), 3.0, 5.45]} s={[3.2, 0.55, 0.12]} c={c as string} /><Bx p={[x + (a as number), 2.4, 5.5]} s={[2.6, 0.12, 0.7]} c={c as string} /><Tex p={[x + (a as number), 3.0, 5.52]} s={[2.6, 0.4]} t={signT(t as string)} /></group>)}
  <FG src="car__c546306e" p={[x + 1.2, 0, 10.2]} ry={Math.PI / 2} h={0.95} /><FG src="car__37dc140a" p={[x - 3.4, 0, 11.4]} ry={-Math.PI / 2} h={0.95} />
  <FG src="lamp__5f1893e9" p={[x + 2.2, 0, 8.2]} h={2.4} /><FG src="busstop__713b331a" p={[x - 8.5, 0, 8.4]} w={2.4} />
  <FG src="tree__6a1f3b9c" p={[x - 3.6, 0, 8.6]} h={3.2} tint="#55803f" /><FG src="tree__6a1f3b9c" p={[x + 9.0, 0, 8.6]} h={3.6} tint="#4a7a3c" />
  <Glow p={[x + 2.2, 2.4, 9]} c="#fff0d0" i={14} d={9} />
</group>);
const Kitchen = ({x}: {x: number}) => (<group>
  <Pl p={[x, 0, 7]} rx={-Math.PI / 2} s={[9, 8]} pbr={['wood', 0.9, '#d6cabc']} />
  <Pl p={[x, 1.2, 3.2]} s={[9, 2.4]} pbr={['plaster', 1.2, '#f4f0e6']} />
  <Pl p={[x - 4.5, 1.2, 7.2]} ry={Math.PI / 2} s={[8, 2.4]} pbr={['plaster', 1.2, '#f4f0e6']} /><Pl p={[x + 4.5, 1.2, 7.2]} ry={-Math.PI / 2} s={[8, 2.4]} pbr={['plaster', 1.2, '#f4f0e6']} />
  <mesh position={[x, 2.4, 7.2]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[9, 8]} /><meshStandardMaterial color="#f4efe4" roughness={0.95} /></mesh>
  <Bx p={[x - 2.6, 0.32, 3.7]} s={[3.6, 0.64, 0.7]} c="#7fa896" pbr={['cab', 0.7]} /><Bx p={[x - 2.6, 0.67, 3.7]} s={[3.7, 0.06, 0.78]} c="#d8d4cc" pbr={['walk', 0.5]} /><Bx p={[x - 2.6, 1.7, 3.5]} s={[3.6, 0.7, 0.4]} c="#7fa896" pbr={['cab', 0.7]} />
  <Bx p={[x - 2.6, 1.15, 3.28]} s={[3.6, 0.5, 0.02]} c="#fbf6ea" />
  <FG src="window__44797720" p={[x + 1.2, 0.9, 3.25]} w={1.5} /><FG src="furniture__a3bae922" p={[x + 0.4, 0, 6.0]} w={1.4} pbr={['wood', 0.3]} /><FG src="furniture__715ff7d6" p={[x - 0.5, 0, 6.6]} h={0.62} ry={0.4} /><FG src="furniture__715ff7d6" p={[x + 1.3, 0, 6.7]} h={0.62} ry={-0.5} />
  <FG src="furniture__11a4f76e" p={[x + 3.3, 0, 4.0]} h={1.5} /><FG src="door__506cc180" p={[x + 4.4, 0, 5.4]} h={1.9} ry={-Math.PI / 2} />
  <Bx p={[x + 0.4, 0.75, 6.0]} s={[0.4, 0.04, 0.4]} c="#e8d8b0" /><Bx p={[x + 0.4, 0.82, 6.0]} s={[0.12, 0.12, 0.12]} c="#d84a3a" />
  <Bx p={[x + 0.4, 2.0, 6.0]} s={[0.04, 0.8, 0.04]} c="#2a2a2a" /><Bx p={[x + 0.4, 1.55, 6.0]} s={[0.5, 0.22, 0.5]} c="#f6e8c0" e={0.9} />
  <Glow p={[x + 0.4, 1.9, 6.0]} c="#ffd9a0" i={4} d={8} />
</group>);

// animated water: two tileable procedural normal maps drifting in opposite directions, driven by the frame number (deterministic)
const waterNormal = (seed: number) => { const N = 256, h = new Float32Array(N * N), W = [[3, 2, 1.0], [5, 7, 0.6], [11, 4, 0.35], [2, 9, 0.5], [13, 12, 0.2], [7, 3, 0.45]];
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; for (const [a, b, k] of W) v += k * Math.sin(2 * Math.PI * (a * x / N + b * y / N) + seed * (a + b)); h[y * N + x] = v; }
  const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d')!, im = g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const dx = h[y * N + (x + 1) % N] - h[y * N + (x + N - 1) % N], dy = h[((y + 1) % N) * N + x] - h[((y + N - 1) % N) * N + x], l = Math.hypot(dx * 0.8, dy * 0.8, 1), i = (y * N + x) * 4; im.data[i] = (-dx * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 1] = (-dy * 0.8 / l * 0.5 + 0.5) * 255; im.data[i + 2] = (1 / l * 0.5 + 0.5) * 255; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(36, 12); t.anisotropy = 8; return t; };
const Water = ({x, f}: {x: number; f: number}) => {
  const [a, b] = useMemo(() => [waterNormal(0.3), waterNormal(1.7)], []);
  a.offset.set(f * 0.0041, f * 0.0017); b.offset.set(-f * 0.0029, f * 0.0036);
  const wash = 0.5 + 0.5 * Math.sin(f * 0.07), wash2 = 0.5 + 0.5 * Math.sin(f * 0.07 + 2.1);
  return (<group>
    <mesh position={[x, -0.05, -8]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[260, 60]} /><meshPhysicalMaterial color="#1d5870" roughness={0.1} metalness={0} clearcoat={1} envMapIntensity={1.6} normalMap={a} normalScale={new THREE.Vector2(0.5, 0.5)} /></mesh>
    <mesh position={[x, -0.04, -8]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[260, 60]} /><meshPhysicalMaterial color="#2a7088" transparent opacity={0.45} roughness={0.1} metalness={0} envMapIntensity={1.6} normalMap={b} normalScale={new THREE.Vector2(0.5, 0.5)} /></mesh>
    {[[wash, 0], [wash2, 0.35]].map(([w, o], i) => <mesh key={i} position={[x, 0.015 + i * 0.002, 1.1 - (w as number) * 0.7 - (o as number) * 0.2]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[120, 0.12 + (w as number) * 0.25]} /><meshBasicMaterial color="#f4f8f8" transparent opacity={0.25 + (1 - (w as number)) * 0.5} toneMapped={false} depthWrite={false} /></mesh>)}
  </group>);
};
const Beach = ({x, f}: {x: number; f: number}) => (<group>
    <Pl p={[x, 0.0, 12]} rx={-Math.PI / 2} s={[60, 26]} pbr={['sand', 1.6]} />
  <Water x={x} f={f} />
    <FG src="pier__dbef14ed" p={[x + 6, 0, 3.0]} ry={Math.PI / 2} w={2.4} /><FG src="boat__4654713d" p={[x - 5, 0, 7.5]} ry={0.7} w={2.0} />
  <FG src="tree__6a1f3b9c" p={[x - 8.5, 0, 6.0]} h={3.4} tint="#46783a" /><FG src="tree__6a1f3b9c" p={[x + 10, 0, 8.2]} h={3.0} tint="#55803f" />
    <Glow p={[x + 3, 3, 8]} c="#ffb878" i={22} d={14} />
</group>);
export const SetBefore: React.FC<P> = ({f, st}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { PBR_READY.then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; return (<group><Street x={X0[0]} /><Kitchen x={X0[1]} /><Beach x={X0[2]} f={f} /></group>); };
export const SetAfter: React.FC<P> = () => null;
