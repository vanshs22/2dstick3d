// 5 new reference scenes. Characters: animated-shorts-kit rig. Backgrounds: Forma-generated GLBs (desk/chair/door/window/lamp/buildings) with
// history-bean-shorts look: flat painted colour, thick inked hull outline, warm key + cool fill, haze.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
import {X0, shotAt} from './stage';
import {FD} from './formaData';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
type V3 = [number, number, number];
const INK = '#14162c';
const Bx = ({p, s, c, e = 0, ry = 0}: {p: V3; s: V3; c: string; e?: number; ry?: number}) => <mesh position={p} rotation={[0, ry, 0]} castShadow receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={0.85} emissive={c} emissiveIntensity={e} /></mesh>;
const cv = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep?: [number, number]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d')!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
const Tex = ({p, s, t, ry = 0, rx = 0, em = 1}: {p: V3; s: [number, number]; t: THREE.Texture; ry?: number; rx?: number; em?: number}) => <mesh position={p} rotation={[rx, ry, 0]}><planeGeometry args={s} /><meshBasicMaterial map={t} toneMapped={false} color={new THREE.Color(em, em, em)} /></mesh>;
const brick = cv(512, 512, (g) => { g.fillStyle = '#5fc58a'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#2f9a66'; g.lineWidth = 4; for (let y = 0; y < 8; y++) { g.beginPath(); g.moveTo(0, y * 64); g.lineTo(512, y * 64); g.stroke(); for (let x = (y % 2) * 32; x < 512; x += 64) { g.beginPath(); g.moveTo(x, y * 64); g.lineTo(x, y * 64 + 64); g.stroke(); } } }, [5, 1]);
const tiles = cv(256, 256, (g) => { g.fillStyle = '#9fb0d4'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#7f92bc'; g.lineWidth = 3; g.strokeRect(0, 0, 256, 256); }, [12, 12]);
const shoji = cv(512, 256, (g) => { g.fillStyle = '#f6ecd2'; g.fillRect(0, 0, 512, 256); g.strokeStyle = '#4a3322'; g.lineWidth = 8; for (let x = 0; x <= 512; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 256); g.stroke(); } for (let y = 0; y <= 256; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke(); } });
const skyDusk = cv(8, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#1b1850'); gr.addColorStop(0.55, '#6a3f9a'); gr.addColorStop(1, '#ff9a5a'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });
const skyDay = cv(8, 256, (g) => { const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, '#6fb2ff'); gr.addColorStop(1, '#ffe3b0'); g.fillStyle = gr; g.fillRect(0, 0, 8, 256); });
const sign = cv(512, 256, (g) => { g.fillStyle = '#f5f1e4'; g.fillRect(0, 0, 512, 256); g.fillStyle = '#1f9a5a'; g.fillRect(0, 0, 512, 70); g.fillStyle = '#fff'; g.font = 'bold 40px sans-serif'; g.fillText('DEVELOPMENT', 40, 52); g.fillStyle = '#d83a2a'; g.font = 'bold 74px sans-serif'; g.fillText('ROOM', 130, 160); g.strokeStyle = INK; g.lineWidth = 10; g.strokeRect(0, 0, 512, 256); g.fillStyle = '#1f9a5a'; g.font = 'bold 30px sans-serif'; g.fillText('→ キャリア開発室', 60, 225); });
const roomGlow = cv(256, 320, (g) => { const gr = g.createLinearGradient(0, 0, 0, 320); gr.addColorStop(0, '#ffe6a8'); gr.addColorStop(1, '#ffb25a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 320); g.fillStyle = '#7a6a8a'; g.fillRect(40, 220, 180, 20); g.fillRect(50, 240, 12, 80); g.fillRect(200, 240, 12, 80); g.strokeStyle = INK; g.lineWidth = 9; g.fillStyle = '#4a7fd8'; g.beginPath(); g.ellipse(128, 120, 44, 46, 0, 0, 7); g.fillStyle = '#fff3d8'; g.fill(); g.stroke(); g.fillStyle = '#4a7fd8'; g.fillRect(96, 168, 64, 60); g.strokeRect(96, 168, 64, 60); g.fillStyle = INK; g.fillRect(108, 112, 8, 12); g.fillRect(140, 112, 8, 12); });
const posterT = cv(128, 192, (g) => { g.fillStyle = '#f7f3e6'; g.fillRect(0, 0, 128, 192); g.fillStyle = '#e03a2e'; g.beginPath(); g.arc(64, 70, 36, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(0, 0, 128, 192); });
// Forma mesh data (pre-extracted from the generated GLBs) -> normalised (base on y=0, centred x/z, scaled to height/width) + painted look + inked hull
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
// plain office desk with a closed front panel (reference desks): top + modesty panel + side drawer block
const Desk = ({x, z, c = '#e6eaf2', f = '#5a6a92', stuff = false}: {x: number; z: number; c?: string; f?: string; stuff?: boolean}) => (<group>
  <Bx p={[x, 0.74, z]} s={[2.2, 0.06, 0.9]} c={c} /><Bx p={[x, 0.36, z + 0.42]} s={[2.2, 0.7, 0.05]} c={f} /><Bx p={[x + 0.85, 0.36, z]} s={[0.45, 0.7, 0.8]} c={f} /><Bx p={[x - 1.05, 0.36, z]} s={[0.06, 0.7, 0.8]} c={f} />
  {stuff && <group><Bx p={[x - 0.5, 0.97, z - 0.1]} s={[0.5, 0.4, 0.4]} c="#d9d4c2" /><Bx p={[x - 0.5, 1.0, z + 0.1]} s={[0.4, 0.3, 0.02]} c="#26346a" e={0.3} /><Bx p={[x + 0.5, 0.82, z + 0.05]} s={[0.3, 0.1, 0.22]} c="#2a2a3a" /><Bx p={[x + 0.5, 0.88, z - 0.2]} s={[0.12, 0.08, 0.1]} c="#2a2a3a" /></group>}
</group>);
const Floor = ({x, c, z = 8, tex}: {x: number; c?: string; z?: number; tex?: boolean}) => <mesh position={[x, -0.01, z]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} />{tex ? <meshStandardMaterial map={tiles} roughness={0.9} /> : <meshStandardMaterial color={c} roughness={0.9} />}</mesh>;
const Glow = ({p, c = '#ffe0a0', i = 22, d = 10}: {p: V3; c?: string; i?: number; d?: number}) => <pointLight position={p} intensity={i} distance={d} decay={1.4} color={c} />;
export const SetBefore: React.FC<P> = ({f}) => {
  const [a, b, c, d, e, g6] = X0;
  return (<group>
    {/* S1 Japan: shoji window, tower, desk, blue ceiling */}
    <Floor x={a} tex />
    <Bx p={[a, 1.9, 6.4]} s={[14, 3.8, 0.2]} c="#2c52d2" />
    <Bx p={[a, 3.85, 8]} s={[14, 0.2, 10]} c="#2a46c0" />
    <Bx p={[a, 1.8, 6.52]} s={[3.5, 2.0, 0.14]} c="#4a3322" />
    <Tex p={[a, 1.8, 6.61]} s={[3.2, 1.7]} t={shoji} />
    <Tex p={[a, 1.8, 6.3]} s={[3.2, 1.7]} t={skyDay} />
    <mesh position={[a + 1.1, 1.2, 6.3]}><coneGeometry args={[0.22, 1.7, 4]} /><meshBasicMaterial color="#e8452c" /></mesh>
    <Bx p={[a, 0.55, 6.52]} s={[14, 1.1, 0.12]} c="#1c3794" />
    <Tex p={[a - 3.4, 1.9, 6.5]} s={[0.9, 1.35]} t={posterT} />
    <Bx p={[a - 0.4, 3.82, 8]} s={[1.2, 0.02, 1.2]} c="#0d1c5c" />
    <mesh position={[a + 1.15, 1.45, 6.34]}><coneGeometry args={[0.28, 1.3, 4]} /><meshBasicMaterial color="#e8452c" /></mesh><mesh position={[a + 1.15, 1.9, 6.33]}><coneGeometry args={[0.14, 0.6, 4]} /><meshBasicMaterial color="#fff2e0" /></mesh>
    <Desk x={a} z={9.55} stuff={shotAt(f).name !== "s7"} />
    <FG src="furniture__7342530f" p={[a, 0, 8.55]} h={1.05} />
    <FG src="lamp__0bed6bf6" p={[a + 3.6, 0, 7.4]} h={2.4} />
    <Glow p={[a, 2.4, 8.6]} c="#ffe8b8" i={26} />
    {/* S2 taped desk, green brick, light patch */}
    <Floor x={b} tex />
    <mesh position={[b, 1.9, 6.4]} receiveShadow><planeGeometry args={[14, 3.8]} /><meshStandardMaterial map={brick} roughness={0.9} /></mesh>
    <Bx p={[b - 2.7, 2.1, 6.45]} s={[2.4, 1.5, 0.04]} c="#ffd23a" e={0.9} />
    <Desk x={b - 0.4} z={7.8} c="#c9d3e6" f="#8f9db8" />
    {[[-0.75, 0.15, 1.2, 0.05], [-0.75, 0.15, 0.05, 0.55], [0.1, -0.3, 1.1, 0.05], [0.0, 0.0, 0.05, 0.6], [0.5, 0.0, 0.05, 0.5]].map(([x, z, w, dd], i) => <Bx key={i} p={[b - 0.4 + x, 0.775, 7.8 + z]} s={[w as number, 0.012, dd as number]} c="#f6c52a" e={0.6} />)}
    <mesh position={[b - 1.1, 0.95, 7.65]}><cylinderGeometry args={[0.07, 0.09, 0.3, 10]} /><meshStandardMaterial color="#3aa84c" /></mesh><Bx p={[b - 1.1, 0.8, 7.65]} s={[0.2, 0.06, 0.2]} c="#c8543a" />
    <Bx p={[b + 0.45, 0.86, 7.7]} s={[0.4, 0.16, 0.3]} c="#3a4a6a" /><Bx p={[b + 0.45, 1.0, 7.7]} s={[0.45, 0.14, 0.34]} c="#e6ecf6" />
    {[0.2, 0.42, 0.62].map((y, i) => <Bx key={"d" + i} p={[b + 0.45, y, 8.22]} s={[0.4, 0.17, 0.02]} c="#6d7b99" />)}
    <FG src="furniture__7342530f" p={[b + 1.9, 0, 7.4]} h={1.0} ry={-2.4} />
    <FG src="furniture__11a4f76e" p={[b + 3.2, 0, 6.8]} h={2.0} />
    <Glow p={[b - 1, 2.5, 8.8]} c="#fff0c0" i={22} />
    {/* S3 doorway, red box */}
    <Floor x={c} tex />
    <mesh position={[c - 5.4, 1.9, 8.6]} receiveShadow><planeGeometry args={[9, 3.8]} /><meshStandardMaterial map={brick} roughness={0.9} /></mesh>
    <Bx p={[c + 4.6, 1.9, 8.6]} s={[9, 3.8, 0.2]} c="#b8c6e0" />
    <Bx p={[c, 3.3, 8.6]} s={[1.9, 1.0, 0.22]} c="#b8c6e0" />
    <Bx p={[c - 0.95, 1.2, 8.6]} s={[0.12, 2.4, 0.26]} c="#e9eef8" /><Bx p={[c + 0.95, 1.2, 8.6]} s={[0.12, 2.4, 0.26]} c="#e9eef8" /><Bx p={[c, 2.45, 8.6]} s={[2.0, 0.12, 0.26]} c="#e9eef8" />
    <Bx p={[c, 1.2, 8.0]} s={[1.8, 2.4, 0.06]} c="#e4ecf8" e={0.4} />
    <FG src="door__506cc180" p={[c + 1.55, 0, 8.7]} h={2.4} ry={-1.1} tint="#9bb8ea" />
    <Bx p={[c - 0.9, 0.9, 8.2]} s={[0.1, 0.1, 0.1]} c="#e8c050" />
    <Bx p={[c, 0.52, 9.85]} s={[0.4, 0.26, 0.26]} c="#c8352a" /><Bx p={[c, 0.52, 9.99]} s={[0.09, 0.26, 0.02]} c="#e8b43a" />
    <Glow p={[c, 2.6, 10.6]} c="#ffe8c0" i={24} />
    {/* S4 night city through the window */}
    <Floor x={d} c="#1b2250" />
    <Tex p={[d, 10, -40]} s={[160, 70]} t={skyDusk} />
    {[[-14, -14, 0.9], [-6, -22, 1.1], [3, -18, 0.8], [12, -26, 1.2], [20, -16, 0.9], [-22, -28, 1.0], [-1, -9, 0.7], [8, -12, 0.85], [-10, -8, 0.75], [16, -9, 0.8]].map(([x, z, s], i) => <FG key={i} src="building__20e758de" p={[d + (x as number), 0, z as number]} h={26 * (s as number)} tint={['#3a2f8a', '#4a3a92', '#5a4a9c', '#6c5aa4', '#7d6aac', '#8f7bb4'][Math.min(5, Math.floor((-(z as number) - 8) / 4))]} />)}
    <Bx p={[d, 1.9, 6.9]} s={[0.18, 3.8, 0.2]} c="#14183a" /><Bx p={[d - 3.2, 1.9, 6.9]} s={[0.18, 3.8, 0.2]} c="#14183a" /><Bx p={[d + 3.2, 1.9, 6.9]} s={[0.18, 3.8, 0.2]} c="#14183a" />
    <Bx p={[d, 3.7, 6.9]} s={[8, 0.3, 0.2]} c="#14183a" /><Bx p={[d, 0.3, 6.9]} s={[8, 0.6, 0.2]} c="#14183a" />
    <Bx p={[d + 2.2, 2.2, -4]} s={[1.3, 0.9, 0.1]} c="#ffb04a" e={1.2} /><Bx p={[d + 2.2, 2.2, -3.9]} s={[0.06, 0.9, 0.12]} c="#6a4020" />
    <Glow p={[d, 2.5, 9.2]} c="#9ab4ff" i={14} />
    {/* S5 sign on the door, lit room behind the glass */}
    <Floor x={e} c="#2a46c0" />
    <Bx p={[e, 1.9, 7.6]} s={[14, 3.8, 0.2]} c="#2d58d8" />
    <Bx p={[e - 0.2, 1.25, 7.74]} s={[1.5, 2.5, 0.1]} c="#2547b8" />
    <Tex p={[e - 0.2, 1.75, 7.8]} s={[0.95, 1.15]} t={roomGlow} />
    <Bx p={[e - 1.1, 1.3, 7.7]} s={[0.12, 2.7, 0.2]} c="#183a9a" /><Bx p={[e + 0.7, 1.3, 7.7]} s={[0.12, 2.7, 0.2]} c="#183a9a" /><Bx p={[e - 0.2, 2.65, 7.7]} s={[1.9, 0.12, 0.2]} c="#183a9a" />
    <Bx p={[e + 0.45, 1.05, 7.86]} s={[0.22, 0.06, 0.08]} c="#d8dde8" />
    <Tex p={[e - 0.2, 0.75, 7.82]} s={[1.2, 0.6]} t={sign} />
    <FG src="lamp__0bed6bf6" p={[e - 3.0, 0, 7.0]} h={2.4} />
    <Glow p={[e - 0.2, 2.2, 8.6]} c="#ffd890" i={26} />
    {/* S6 empty career-development room */}
    <Floor x={g6} c="#6f7fa8" />
    <Bx p={[g6, 1.9, 6.4]} s={[14, 3.8, 0.2]} c="#7d9ccf" /><Bx p={[g6 - 6, 1.9, 8]} s={[0.2, 3.8, 10]} c="#6f8fc4" /><Bx p={[g6 + 6, 1.9, 8]} s={[0.2, 3.8, 10]} c="#6f8fc4" /><Bx p={[g6, 3.85, 8]} s={[14, 0.2, 10]} c="#9fb0d4" />
    <FG src="window__44797720" p={[g6 + 2.4, 1.0, 6.45]} w={1.8} />
    <Desk x={g6} z={9.55} c="#cfd8ea" />
    <FG src="furniture__7342530f" p={[g6, 0, 8.55]} h={1.05} />
    <FG src="furniture__11a4f76e" p={[g6 - 3.6, 0, 6.9]} h={2.0} />
    <Tex p={[g6 - 2.0, 2.0, 6.52]} s={[0.9, 1.1]} t={posterT} />
    <Glow p={[g6, 2.6, 9.4]} c="#cfe0ff" i={16} />
  </group>);
};
export const SetAfter: React.FC<P> = () => null;
