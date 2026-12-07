// 5 new reference scenes. Characters: animated-shorts-kit rig. Backgrounds: Forma-generated GLBs (desk/chair/door/window/lamp/buildings) with
// history-bean-shorts look: flat painted colour, thick inked hull outline, warm key + cool fill, haze.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
import {X0, shotAt} from './stage';
import {SHOT_START} from './timeline';
import {FD} from './formaData';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
type V3 = [number, number, number];
const INK = '#14162c';
const Bx = ({p, s, c, e = 0, ry = 0}: {p: V3; s: V3; c: string; e?: number; ry?: number}) => <mesh position={p} rotation={[0, ry, 0]} castShadow receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={0.85} emissive={c} emissiveIntensity={e} /></mesh>;
const cv = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const Tex = ({p, s, t, ry = 0, rx = 0, em = 1}: {p: V3; s: [number, number]; t: THREE.Texture; ry?: number; rx?: number; em?: number}) => <mesh position={p} rotation={[rx, ry, 0]}><planeGeometry args={s} /><meshBasicMaterial map={t} toneMapped={false} color={new THREE.Color(em, em, em)} /></mesh>;
const FG: React.FC<{src: string; p: V3; h?: number; w?: number; ry?: number; tint?: string; stretch?: [number, number, number]}> = ({src, p, h, w, ry = 0, tint, stretch = [1, 1, 1]}) => {
  const m = useMemo(() => {
    const ms = FD[src], inner = new THREE.Group(), g = new THREE.Group();
    for (const d of ms) { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(d.p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(d.n, 3)); geo.setIndex(d.i);
      const col = new THREE.Color(tint || d.c), hsl = {h: 0, s: 0, l: 0}; col.getHSL(hsl); col.setHSL(hsl.h, Math.min(1, hsl.s * 1.35), hsl.l);
      const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color: col, roughness: 0.9, metalness: 0, emissive: d.em ? new THREE.Color(d.em) : undefined, emissiveIntensity: 1})); mesh.castShadow = mesh.receiveShadow = true; mesh.userData.hullSrc = 1; inner.add(mesh); }
    const bb = new THREE.Box3().setFromObject(inner), sz = bb.getSize(new THREE.Vector3()), k = h ? h / sz.y : w ? w / sz.x : 1;
    for (const mesh of [...inner.children] as THREE.Mesh[]) { const hm = new THREE.MeshBasicMaterial({color: INK, side: THREE.BackSide}); hm.onBeforeCompile = (sh) => { sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position + normal * ${(0.035 / k).toFixed(4)};`); }; inner.add(new THREE.Mesh(mesh.geometry, hm)); }
    inner.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2); g.add(inner); g.scale.set(k * stretch[0], k * stretch[1], k * stretch[2]); return g; }, [src, h, w]);
  return <group position={p} rotation={[0, ry, 0]}><primitive object={m} /></group>;
};
const Glow = ({p, c = '#ffe0a0', i = 22, d = 10}: {p: V3; c?: string; i?: number; d?: number}) => <pointLight position={p} intensity={i} distance={d} decay={1.4} color={c} />;
const Pl = ({p, s, ry = 0, rx = 0, map, c, e = 0, basic = false}: {p: V3; s: [number, number]; ry?: number; rx?: number; map?: THREE.Texture; c?: string; e?: number; basic?: boolean}) =>
  <mesh position={p} rotation={[rx, ry, 0]} receiveShadow>{<planeGeometry args={s} />}{basic ? <meshBasicMaterial map={map} color={c || '#fff'} toneMapped={false} /> : <meshStandardMaterial map={map} color={c || '#fff'} roughness={0.9} emissive={c || '#fff'} emissiveIntensity={e} />}</mesh>;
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
  <Tex p={[x, 14, -40]} s={[240, 90]} t={skyNoon} />
  <Pl p={[x, -0.02, 6]} rx={-Math.PI / 2} s={[120, 60]} map={asphalt} />
  <Pl p={[x, 0.0, 7.4]} rx={-Math.PI / 2} s={[120, 2.8]} map={walk} />
  <Bx p={[x, 0.07, 8.8]} s={[120, 0.14, 0.3]} c="#d8d4dc" />
  <Pl p={[x, 0.0, 17.0]} rx={-Math.PI / 2} s={[120, 3.2]} map={walk} />
  {Array.from({length: 24}, (_, i) => <Bx key={i} p={[x - 40 + i * 3.6, 0.01, 12.8]} s={[1.8, 0.02, 0.14]} c="#f4efe0" />)}
  {[['building__5c03f2c9', -9.5, '#cfae94'], ['building__11b13bef', -2.0, '#d8cbaa'], ['building__d91d553b', 6.5, '#b8948c'], ['building__5c03f2c9', 14.5, '#a4b6c8']].map(([k, a, t], i) => <FG key={i} src={k as string} p={[x + (a as number), 0, 1.8]} h={FD[k as string] ? undefined : 8} w={7.5 * S * 1.9} tint={t as string} />)}
  {[[-9.5, 'BAKERY', '#b8452f'], [-2.0, 'CAFE', '#2f7a5a'], [6.5, 'BOOKS', '#35508c'], [14.5, 'MARKET', '#c08a2a']].map(([a, t, c], i) => <group key={'sg' + i}><Bx p={[x + (a as number), 3.0, 5.45]} s={[3.2, 0.55, 0.12]} c={c as string} /><Bx p={[x + (a as number), 2.4, 5.5]} s={[2.6, 0.12, 0.7]} c={c as string} /><Tex p={[x + (a as number), 3.0, 5.52]} s={[2.6, 0.4]} t={signT(t as string)} /></group>)}
  <FG src="car__c546306e" p={[x + 1.2, 0, 10.2]} ry={Math.PI / 2} h={0.95} /><FG src="car__37dc140a" p={[x - 3.4, 0, 11.4]} ry={-Math.PI / 2} h={0.95} />
  <FG src="lamp__5f1893e9" p={[x + 2.2, 0, 8.2]} h={2.4} /><FG src="busstop__713b331a" p={[x - 8.5, 0, 8.4]} w={2.4} />
  <FG src="tree__6a1f3b9c" p={[x - 3.6, 0, 8.6]} h={3.2} tint="#4aa860" /><FG src="tree__6a1f3b9c" p={[x + 9.0, 0, 8.6]} h={3.6} tint="#5ab868" />
  <Glow p={[x + 2.2, 2.4, 9]} c="#fff0d0" i={14} d={9} />
</group>);
const Kitchen = ({x}: {x: number}) => (<group>
  <Pl p={[x, 0, 7]} rx={-Math.PI / 2} s={[9, 8]} map={wood} />
  <Pl p={[x, 1.2, 3.2]} s={[9, 2.4]} map={wall} />
  <Pl p={[x - 4.5, 1.2, 7.2]} ry={Math.PI / 2} s={[8, 2.4]} map={wall} /><Pl p={[x + 4.5, 1.2, 7.2]} ry={-Math.PI / 2} s={[8, 2.4]} map={wall} />
  <mesh position={[x, 2.4, 7.2]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[9, 8]} /><meshStandardMaterial color="#f4efe4" roughness={0.95} /></mesh>
  <Bx p={[x - 2.6, 0.32, 3.7]} s={[3.6, 0.64, 0.7]} c="#5fa88a" /><Bx p={[x - 2.6, 0.67, 3.7]} s={[3.7, 0.06, 0.78]} c="#f1ece0" /><Bx p={[x - 2.6, 1.7, 3.5]} s={[3.6, 0.7, 0.4]} c="#5fa88a" />
  <Bx p={[x - 2.6, 1.15, 3.28]} s={[3.6, 0.5, 0.02]} c="#fbf6ea" />
  <FG src="window__44797720" p={[x + 1.2, 0.9, 3.25]} w={1.5} /><FG src="furniture__a3bae922" p={[x + 0.4, 0, 6.0]} w={1.4} /><FG src="furniture__715ff7d6" p={[x - 0.5, 0, 6.6]} h={0.62} ry={0.4} /><FG src="furniture__715ff7d6" p={[x + 1.3, 0, 6.7]} h={0.62} ry={-0.5} />
  <FG src="furniture__11a4f76e" p={[x + 3.3, 0, 4.0]} h={1.5} /><FG src="door__506cc180" p={[x + 4.4, 0, 5.4]} h={1.9} ry={-Math.PI / 2} />
  <Bx p={[x + 0.4, 0.75, 6.0]} s={[0.4, 0.04, 0.4]} c="#e8d8b0" /><Bx p={[x + 0.4, 0.82, 6.0]} s={[0.12, 0.12, 0.12]} c="#d84a3a" />
  <Bx p={[x + 0.4, 2.0, 6.0]} s={[0.04, 0.8, 0.04]} c="#2a2a2a" /><Bx p={[x + 0.4, 1.55, 6.0]} s={[0.5, 0.22, 0.5]} c="#f6e8c0" e={0.9} />
  <Glow p={[x + 0.4, 1.9, 6.0]} c="#ffd9a0" i={4} d={8} />
</group>);
const Beach = ({x}: {x: number}) => (<group>
  <Tex p={[x, 14, -30]} s={[260, 90]} t={skyBeach} />
  <Pl p={[x, 0.0, 12]} rx={-Math.PI / 2} s={[60, 26]} map={sand} />
  <Pl p={[x, -0.05, -8]} rx={-Math.PI / 2} s={[260, 60]} map={sea} basic />
  <Bx p={[x, 0.02, 1.3]} s={[160, 0.05, 0.5]} c="#fff6e8" e={0.1} />
  <FG src="pier__dbef14ed" p={[x + 6, 0, 3.0]} ry={Math.PI / 2} w={2.4} /><FG src="boat__4654713d" p={[x - 5, 0, 7.5]} ry={0.7} w={2.0} />
  <FG src="tree__6a1f3b9c" p={[x - 8.5, 0, 6.0]} h={3.4} tint="#3f9a58" /><FG src="tree__6a1f3b9c" p={[x + 10, 0, 8.2]} h={3.0} tint="#4aa860" />
  <FG src="cloud__9cf6bec9" p={[x - 6, 12, -18]} w={20} tint="#ffe8d0" /><FG src="cloud__9cf6bec9" p={[x + 12, 15, -22]} w={24} tint="#ffd8c0" />
  <Glow p={[x + 3, 3, 8]} c="#ffb878" i={22} d={14} />
</group>);
export const SetBefore: React.FC<P> = ({f, st}) => (<group><Street x={X0[0]} /><Kitchen x={X0[1]} /><Beach x={X0[2]} /></group>);
export const SetAfter: React.FC<P> = () => null;
