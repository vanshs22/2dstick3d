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
// ---- v2: closed rooms (floor + ceiling + 3 walls + skirting), real facade, door with sign, desk props that animate with the story ----
const ph = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const ceilT = cv(256, 256, (g) => { g.fillStyle = '#f1f4fa'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#9fabc6'; g.lineWidth = 7; g.strokeRect(0, 0, 256, 256); g.fillStyle = '#d3dae8'; for (let i = 0; i < 40; i++) g.fillRect(ph(i) * 240 + 8, ph(i + 90) * 240 + 8, 4, 4); });
const carpetT = cv(256, 256, (g) => { g.fillStyle = '#7088d0'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#5a6fb6'; g.lineWidth = 6; g.strokeRect(0, 0, 256, 256); g.fillStyle = '#7d94d8'; g.fillRect(8, 8, 118, 118); g.fillRect(132, 132, 116, 116); });
const floorGrey = cv(256, 256, (g) => { g.fillStyle = '#aab6d6'; g.fillRect(0, 0, 256, 256); g.strokeStyle = '#8393bd'; g.lineWidth = 6; g.strokeRect(0, 0, 256, 256); });
const paintBlue = cv(64, 256, (g) => { g.fillStyle = '#5a73b8'; g.fillRect(0, 0, 64, 256); g.fillStyle = '#3a4c88'; g.fillRect(0, 226, 64, 30); g.fillStyle = '#8aa0d4'; g.fillRect(0, 0, 64, 10); });
const paintPale = cv(64, 256, (g) => { g.fillStyle = '#dfe7f6'; g.fillRect(0, 0, 64, 256); g.fillStyle = '#9db3de'; g.fillRect(0, 226, 64, 30); });
const clockT = cv(128, 128, (g) => { g.fillStyle = '#f7f3e6'; g.beginPath(); g.arc(64, 64, 58, 0, 7); g.fill(); g.strokeStyle = INK; g.lineWidth = 9; g.stroke(); g.lineWidth = 6; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; g.beginPath(); g.moveTo(64 + Math.sin(a) * 46, 64 - Math.cos(a) * 46); g.lineTo(64 + Math.sin(a) * 52, 64 - Math.cos(a) * 52); g.stroke(); } g.lineWidth = 8; g.beginPath(); g.moveTo(64, 64); g.lineTo(64, 28); g.stroke(); g.beginPath(); g.moveTo(64, 64); g.lineTo(92, 74); g.stroke(); });
const webT = cv(128, 128, (g) => { g.strokeStyle = 'rgba(255,255,255,0.85)'; g.lineWidth = 2; for (let i = 1; i < 7; i++) { g.beginPath(); g.moveTo(0, 0); g.lineTo(i * 20, 128); g.stroke(); g.beginPath(); g.moveTo(0, 0); g.lineTo(128, i * 20); g.stroke(); } for (let r = 20; r < 130; r += 22) { g.beginPath(); g.arc(0, 0, r, 0, Math.PI / 2); g.stroke(); } });
const facadeT = cv(512, 1024, (g) => { g.fillStyle = '#25226a'; g.fillRect(0, 0, 512, 1024); for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) { const lit = ph(x * 7 + y * 13) > 0.62; g.fillStyle = lit ? '#ffcf70' : '#15153f'; g.fillRect(x * 64 + 10, y * 64 + 10, 44, 44); g.strokeStyle = '#0d0d2e'; g.lineWidth = 4; g.strokeRect(x * 64 + 10, y * 64 + 10, 44, 44); } });
const towerT = cv(256, 1024, (g) => { g.fillStyle = '#3c2fa0'; g.fillRect(0, 0, 256, 1024); for (let y = 0; y < 32; y++) for (let x = 0; x < 6; x++) { g.fillStyle = ph(x * 5 + y * 3) > 0.25 ? '#ffe9a8' : '#ffc060'; g.fillRect(x * 42 + 6, y * 32 + 6, 30, 22); } });
const friendsT = cv(256, 192, (g) => { const gr = g.createLinearGradient(0, 0, 0, 192); gr.addColorStop(0, '#ffeab0'); gr.addColorStop(1, '#ffb45a'); g.fillStyle = gr; g.fillRect(0, 0, 256, 192);
  g.strokeStyle = INK; g.lineWidth = 7; g.fillStyle = '#f6f2ea'; [[60, 120, '#e8452c'], [130, 124, '#2d9a5a'], [198, 118, '#3a6ad8']].forEach(([x, y, c]) => { g.beginPath(); g.ellipse(x as number, (y as number) - 30, 17, 19, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = c as string; g.fillRect((x as number) - 14, y as number - 12, 28, 52); g.strokeRect((x as number) - 14, y as number - 12, 28, 52); g.fillStyle = '#f6f2ea'; });
  g.fillStyle = '#c8803a'; g.fillRect(24, 140, 40, 34); g.fillRect(196, 144, 36, 30); g.strokeRect(24, 140, 40, 34); g.strokeRect(196, 144, 36, 30); g.strokeStyle = INK; g.lineWidth = 12; g.strokeRect(0, 0, 256, 192); });
const shaftT = cv(32, 128, (g) => { const gr = g.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, 'rgba(255,240,200,0.55)'); gr.addColorStop(1, 'rgba(255,240,200,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 128); const gx = g.createLinearGradient(0, 0, 32, 0); gx.addColorStop(0, 'rgba(0,0,0,1)'); gx.addColorStop(0.5, 'rgba(0,0,0,0)'); gx.addColorStop(1, 'rgba(0,0,0,1)'); g.globalCompositeOperation = 'destination-out'; g.fillStyle = gx; g.fillRect(0, 0, 32, 128); });
const Shaft = ({p, s, c = '#fff0c8', o = 0.6, ry = 0}: {p: V3; s: [number, number]; c?: string; o?: number; ry?: number}) => <mesh position={p} rotation={[2.2, ry, 0]} renderOrder={5}><planeGeometry args={s} /><meshBasicMaterial map={shaftT} color={c} transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} side={THREE.DoubleSide} toneMapped={false} /></mesh>;
const rep = (t: THREE.Texture, r: [number, number]) => { const c = t.clone(); c.wrapS = c.wrapT = THREE.RepeatWrapping; c.repeat.set(...r); c.needsUpdate = true; return c; };
const smooth = (t: number) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
const Pl = ({p, s, ry = 0, rx = 0, map, c, e = 0, basic = false}: {p: V3; s: [number, number]; ry?: number; rx?: number; map?: THREE.Texture; c?: string; e?: number; basic?: boolean}) =>
  <mesh position={p} rotation={[rx, ry, 0]} receiveShadow>{<planeGeometry args={s} />}{basic ? <meshBasicMaterial map={map} color={c || '#fff'} toneMapped={false} /> : <meshStandardMaterial map={map} color={c || '#fff'} roughness={0.9} emissive={c || '#fff'} emissiveIntensity={e} />}</mesh>;
/** closed room: floor, ceiling, back/left/right/front walls facing inward + skirting (all single-sided planes, so any camera inside sees them) */
const Room = ({x, z0, z1, w, h, floor, back, left, right, ceil = ceilT, skirt = '#16224f', front}: {x: number; z0: number; z1: number; w: number; h: number; floor: THREE.Texture; back: THREE.Texture; left: THREE.Texture; right: THREE.Texture; ceil?: THREE.Texture; skirt?: string; front?: THREE.Texture}) => {
  const d = z1 - z0, zc = (z0 + z1) / 2, fl = useMemo(() => rep(floor, [w / 1.6, d / 1.6]), []), ce = useMemo(() => rep(ceil, [w / 1.2, d / 1.2]), []);
  const wb = useMemo(() => rep(back, [w / 4, 1]), []), wl = useMemo(() => rep(left, [d / 4, 1]), []), wr = useMemo(() => rep(right, [d / 4, 1]), []);
  return (<group>
    <Pl p={[x, -0.01, zc]} rx={-Math.PI / 2} s={[w, d]} map={fl} /><Pl p={[x, h, zc]} rx={Math.PI / 2} s={[w, d]} map={ce} e={0.25} />
    <Pl p={[x, h / 2, z0]} s={[w, h]} map={wb} /><Pl p={[x - w / 2, h / 2, zc]} ry={Math.PI / 2} s={[d, h]} map={wl} /><Pl p={[x + w / 2, h / 2, zc]} ry={-Math.PI / 2} s={[d, h]} map={wr} />
    {front && <Pl p={[x, h / 2, z1]} ry={Math.PI} s={[w, h]} map={front} />}
    <Bx p={[x, 0.09, z0 + 0.06]} s={[w, 0.18, 0.1]} c={skirt} /><Bx p={[x - w / 2 + 0.06, 0.09, zc]} s={[0.1, 0.18, d]} c={skirt} /><Bx p={[x + w / 2 - 0.06, 0.09, zc]} s={[0.1, 0.18, d]} c={skirt} />
  </group>);
};
/** desk in its own frame (local +z = the user's side, long axis x); ry turns it in the room. a = animated props. */
const DeskG = ({x, z, ry = 0, c = '#e6eaf2', fr = '#5a6a92', mon = 1, key_ = true, phone = 1, tray = true, plant = false, mug = true, tape = false, lamp = false, monOn = true, dust = 0}:
  {x: number; z: number; ry?: number; c?: string; fr?: string; mon?: number; key_?: boolean; phone?: number; tray?: boolean; plant?: boolean; mug?: boolean; tape?: boolean; lamp?: boolean; monOn?: boolean; dust?: number}) => (
  <group position={[x, 0, z]} rotation={[0, ry, 0]}>
    <Bx p={[0, 0.74, 0]} s={[2.2, 0.06, 0.9]} c={c} /><Bx p={[0, 0.36, -0.42]} s={[2.2, 0.7, 0.05]} c={fr} /><Bx p={[0.85, 0.36, 0]} s={[0.45, 0.7, 0.8]} c={fr} /><Bx p={[-1.05, 0.36, 0]} s={[0.06, 0.7, 0.8]} c={fr} />
    {[0.2, 0.42, 0.62].map((y, i) => <Bx key={i} p={[0.85, y, 0.41]} s={[0.4, 0.17, 0.02]} c="#6d7b99" />)}
    {tape && [[-0.2, 0.0, 1.0, 0.04], [-0.2, 0.0, 0.04, 0.5]].map(([a, b, ww, dd], i) => <Bx key={i} p={[(a as number), 0.775, (b as number)]} s={[ww as number, 0.01, dd as number]} c="#f6c52a" e={0.5} />)}
    {tape && <group><Bx p={[-0.7, 0.775, 0.0]} s={[0.04, 0.01, 0.5]} c="#f6c52a" e={0.5} /><Bx p={[0.3, 0.775, 0.0]} s={[0.04, 0.01, 0.5]} c="#f6c52a" e={0.5} /><Bx p={[-0.2, 0.775, 0.25]} s={[1.0, 0.01, 0.04]} c="#f6c52a" e={0.5} /><Bx p={[-0.2, 0.775, -0.25]} s={[1.0, 0.01, 0.04]} c="#f6c52a" e={0.5} /></group>}
    {mon > 0.01 && <group position={[-0.2, 0.77 + (1 - mon) * 0.5, -0.1]} scale={mon}><Bx p={[0, 0.2, 0]} s={[0.62, 0.42, 0.05]} c="#d9d4c2" /><Bx p={[0, 0.2, 0.03]} s={[0.54, 0.34, 0.02]} c={monOn ? '#26469a' : '#222'} e={monOn ? 0.45 : 0} /><Bx p={[0, 0.02, 0]} s={[0.2, 0.04, 0.16]} c="#c9c4b2" />{key_ && <Bx p={[0, 0.015, 0.34]} s={[0.5, 0.03, 0.16]} c="#d9d4c2" />}</group>}
    {phone > 0.01 && <group position={[0.55, 0.8 + (1 - phone) * 0.6, 0.12]} scale={phone}><Bx p={[0, 0.03, 0]} s={[0.26, 0.07, 0.2]} c="#2a2a3a" /><Bx p={[0, 0.09, 0]} s={[0.28, 0.04, 0.07]} c="#3b3b52" /></group>}
    {tray && <group><Bx p={[-0.85, 0.81, 0.2]} s={[0.36, 0.05, 0.28]} c="#3a4a6a" /><Bx p={[-0.85, 0.85, 0.2]} s={[0.3, 0.015, 0.22]} c="#eef1f7" /></group>}
    {mug && <mesh position={[0.2, 0.83, 0.28]}><cylinderGeometry args={[0.05, 0.05, 0.1, 10]} /><meshStandardMaterial color="#e8c050" /></mesh>}
    {plant && <group><mesh position={[0.75, 0.92, -0.2]}><cylinderGeometry args={[0.06, 0.08, 0.3, 10]} /><meshStandardMaterial color="#3aa84c" /></mesh><Bx p={[0.75, 0.8, -0.2]} s={[0.2, 0.1, 0.2]} c="#c8543a" /></group>}
    {lamp && <group><Bx p={[-0.95, 0.78, -0.2]} s={[0.16, 0.03, 0.16]} c="#2a2a3a" /><Bx p={[-0.95, 1.0, -0.2]} s={[0.03, 0.42, 0.03]} c="#2a2a3a" /><Bx p={[-0.88, 1.2, -0.12]} s={[0.22, 0.08, 0.16]} c="#ffd25a" e={0.9} /></group>}
    {dust > 0 && <Bx p={[0, 0.775, 0.05]} s={[2.1, 0.008, 0.85]} c="#c9c3b6" e={0} />}
  </group>);
const Chair = ({x, z, ry = 0, s = 0.72}: {x: number; z: number; ry?: number; s?: number}) => <FG src="furniture__7342530f" p={[x, 0, z]} h={1.05 * s} ry={ry} />;
const Ceil = ({x, z, w = 0.9, d = 2.0, h = 3.78}: {x: number; z: number; w?: number; d?: number; h?: number}) => <Bx p={[x, h, z]} s={[w, 0.04, d]} c="#fffbe8" e={1.2} />;
const OFF = X0[0], ROOM = X0[1], COR = X0[2], FAC = X0[3];
/** the office (day or after-hours) and the Career Development Room share one layout so shot 12 can repeat shot 1's framing */
const Office = ({x, f, mode}: {x: number; f: number; mode: 'work' | 'night' | 'room' | 'old'}) => {
  const sh = shotAt(f), lf = sh.lf, work = mode === 'work', room = mode === 'room' || mode === 'old';
  const slide = sh.name === 's2' ? smooth((lf - 22) / 36) : 0;          // "move your desk": his desk is pushed away
  const deskAx = x + 1.3 + slide * 4.2 * (sh.name === 's2' ? 1 : 0), taped = sh.name === 's3' || sh.name === 's4';
  const monB = sh.name === 's3' ? 1 - smooth((lf - 52) / 14) : sh.name === 's4' ? 0 : 1, monA = room ? 0 : (sh.name === 's2' && lf > 40 ? 1 : 1);
  const phoneB = sh.name === 's4' ? 1 - smooth((lf - 34) / 10) : sh.name === 's3' ? 1 : 1;
  return (<group>
    <Room x={x} z0={3} z1={21} w={18} h={3.8} floor={room ? floorGrey : carpetT} back={paintBlue} left={room ? paintPale : brick} right={room ? paintPale : paintPale} />
    {/* back wall: shoji window with the tower (shot 1 hook) */}
    <Bx p={[x - 3.2, 2.05, 3.1]} s={[3.9, 2.2, 0.14]} c="#4a3322" /><Tex p={[x - 3.2, 2.05, 3.19]} s={[3.6, 1.9]} t={shoji} /><Tex p={[x - 3.2, 2.05, 3.03]} s={[3.6, 1.9]} t={sh.name === 's12' ? skyDusk : skyDay} />
    {mode !== 'night' && <Shaft p={[x - 3.2, 1.25, 4.8]} s={[3.2, 4.4]} o={mode === 'old' ? 1.6 : 1.3} c={mode === 'old' ? '#ffc890' : '#fff0c8'} />}
    <mesh position={[x - 2.1, 1.55, 3.05]}><coneGeometry args={[0.3, 1.5, 4]} /><meshBasicMaterial color="#e8452c" /></mesh>
    <Tex p={[x + 3.8, 2.2, 3.1]} s={[0.9, 1.35]} t={posterT} /><Tex p={[x + 1.0, 3.05, 3.1]} s={[0.7, 0.7]} t={clockT} />
    {/* ceiling lights + hatch give the low-angle shots their second plane */}
    {[[-5, 6], [0, 6], [5, 6], [-5, 12], [0, 12], [5, 12], [-5, 18], [0, 18], [5, 18]].map(([a, b], i) => <Ceil key={i} x={x + (a as number)} z={b as number} />)}
    <Bx p={[x + 3.2, 3.77, 9]} s={[0.9, 0.02, 0.9]} c="#0d1c5c" />
    {/* his desk + chair (chair faces the lens; desk stands beside him, never in front of him) */}
    <Chair x={x} z={8.25} />
    <DeskG x={deskAx} z={8.6} ry={-Math.PI / 2} c="#e6eaf2" fr="#5a6a92" mon={room ? 0 : monA} phone={1} tray plant={work} tape={room} lamp={work} monOn={mode !== 'night'} dust={mode === 'old' ? 1 : 0} />
    {work && <FG src="lamp__0bed6bf6" p={[x + 4.6, 0, 4.2]} h={2.4} />}
    {/* coworkers' pods along the back wall; empty and dark after the move */}
    {!room && [-7, -3.6, 5.6, 8].map((a, i) => <group key={i}><DeskG x={x + a} z={4.6} ry={0} c="#d3dbee" fr="#7584ac" mon={1} phone={1} tray={i % 2 === 0} plant={i === 1} monOn={mode === 'work'} /><Chair x={x + a} z={5.6} ry={Math.PI} s={0.95} /></group>)}
    {/* taped desk B (shots 3-4): the reference's cluttered desk, taped outline, plant, mug */}
    {!room && <group><DeskG x={x - 3.2} z={9.0} ry={0} c="#c9d3e6" fr="#8f9db8" mon={monB} phone={phoneB} tray plant mug tape={taped} /></group>}
    {!room && <FG src="furniture__11a4f76e" p={[x - 7.4, 0, 8]} h={2.0} />}
    {!room && <FG src="furniture__745ba2b0" p={[x + 7.6, 0, 9]} h={1.1} ry={-1.5} />}
    {room && <group><Pl p={[x + 8.95, 1.6, 12]} ry={-Math.PI / 2} s={[1.2, 2.2]} c="#7b8fb8" /><Bx p={[x + 8.9, 1.2, 12]} s={[0.1, 2.5, 1.4]} c="#4a3322" /></group>}
    {mode === 'old' && <Pl p={[x - 8.2, 3.4, 3.2]} ry={0.78} s={[1.6, 1.6]} map={webT} basic />}
    <Glow p={[x, 3.0, 8.6]} c={mode === 'night' ? '#9ab4ff' : '#ffe8b8'} i={mode === 'night' ? 12 : 26} d={14} />
    {mode === 'night' && <Glow p={[x + 1.3, 1.3, 8.4]} c="#ffd25a" i={10} d={6} />}
  </group>);
};
const Corridor = ({x, f, st}: {x: number; f: number; st: Stage}) => {
  const sh = shotAt(f), cl = sh.name === 's9', open = sh.name === 's5';
  const wl = useMemo(() => rep(paintPale, [3, 1]), []), wn = useMemo(() => rep(floorGrey, [4, 12]), []), ce = useMemo(() => rep(ceilT, [4, 12]), []);
  return (<group>
    <Pl p={[x, -0.01, 12]} rx={-Math.PI / 2} s={[8, 24]} map={wn} /><Pl p={[x, 3.4, 12]} rx={Math.PI / 2} s={[8, 24]} map={ce} e={0.2} />
    <Pl p={[x - 4, 1.7, 12]} ry={Math.PI / 2} s={[24, 3.4]} map={wl} /><Pl p={[x + 4, 1.7, 12]} ry={-Math.PI / 2} s={[24, 3.4]} map={wl} />
    {/* end wall with a doorway; the lit room behind it */}
    <Pl p={[x - 2.7, 1.7, 3]} s={[2.6, 3.4]} map={paintBlue} /><Pl p={[x + 2.7, 1.7, 3]} s={[2.6, 3.4]} map={paintBlue} /><Pl p={[x, 2.95, 3]} s={[2.8, 0.9]} map={paintBlue} />
    <Bx p={[x - 1.45, 1.25, 3]} s={[0.14, 2.5, 0.3]} c="#e9eef8" /><Bx p={[x + 1.45, 1.25, 3]} s={[0.14, 2.5, 0.3]} c="#e9eef8" /><Bx p={[x, 2.55, 3]} s={[3.0, 0.14, 0.3]} c="#e9eef8" />
    <Pl p={[x, 1.7, 0.2]} s={[3.2, 3.4]} c="#ffc878" e={1.0} /><Bx p={[x, 0.1, 1.6]} s={[2.8, 0.2, 3.4]} c="#f0d8a8" />
    {!open && <group><Bx p={[x, 1.25, 3.18]} s={[2.8, 2.5, 0.08]} c="#d9e2f4" /><Tex p={[x, 1.55, 3.25]} s={[1.9, 0.95]} t={sign} /><Bx p={[x + 1.05, 1.0, 3.26]} s={[0.1, 0.1, 0.1]} c="#e8c050" /></group>}
    {open && st.people[0] && <Bx p={[st.people[0].p[0], 0.62, st.people[0].p[2] + 0.3]} s={[0.5, 0.36, 0.36]} c="#d8352a" />}
    {open && st.people[0] && <Bx p={[st.people[0].p[0], 0.62, st.people[0].p[2] + 0.485]} s={[0.09, 0.37, 0.03]} c="#e8b43a" />}
    {open && <group position={[x - 1.4, 0, 3.4]} rotation={[0, 1.15, 0]}><Bx p={[1.4, 1.25, 0]} s={[2.8, 2.5, 0.08]} c="#d9e2f4" /><Tex p={[1.4, 1.2, 0.05]} s={[0.9, 0.5]} t={posterT} /></group>}
    <Shaft p={[x, 1.2, 5.0]} s={[2.6, 4.0]} c="#ffd890" o={1.4} />
    {[5, 10, 15, 20].map((z, i) => <Ceil key={i} x={x} z={z} w={1.4} d={1.4} h={3.38} />)}
    <Bx p={[x - 3.95, 0.09, 12]} s={[0.1, 0.18, 24]} c="#16224f" /><Bx p={[x + 3.95, 0.09, 12]} s={[0.1, 0.18, 24]} c="#16224f" />
    {[6.5, 11.5].map((z, i) => <FG key={i} src="window__44797720" p={[x + 3.9, 1.0, z]} w={1.6} ry={-Math.PI / 2} />)}
    {/* small table for the box (shots 5-6) */}
    <DeskG x={x + 2.2} z={9.0} ry={0} c="#e6c58a" fr="#a8743a" mon={0} phone={0} tray={false} mug={false} />
    {(() => { const o = smooth((f - (SH_S6 + 14)) / 16), rise = smooth((f - (SH_S6 + 22)) / 22); return sh.name === 's6' ? <group position={[x + 2.2, 0.77, 9.0]}>
      <Bx p={[0, 0.14, 0]} s={[0.6, 0.28, 0.42]} c="#d8352a" /><Bx p={[0, 0.14, 0.215]} s={[0.1, 0.28, 0.02]} c="#e8b43a" />
      <group position={[0, 0.28, -0.21]} rotation={[-o * 2.1, 0, 0]}><Bx p={[0, 0.02, 0.21]} s={[0.62, 0.04, 0.44]} c="#e84a3a" /><Bx p={[0, 0.045, 0.21]} s={[0.1, 0.01, 0.44]} c="#e8b43a" /></group>
      <group position={[0, 0.3 + rise * 0.6, 0]} rotation={[0, rise * 9, 0]} scale={rise > 0 ? 1 : 0.001}><mesh><torusGeometry args={[0.09, 0.025, 8, 16]} /><meshStandardMaterial color="#ffd23a" emissive="#ffb000" emissiveIntensity={1.4} /></mesh><Bx p={[0, -0.18, 0]} s={[0.04, 0.3, 0.04]} c="#ffd23a" e={1.2} /><Bx p={[0.05, -0.28, 0]} s={[0.1, 0.04, 0.04]} c="#ffd23a" e={1.2} /></group>
      <pointLight position={[0, 0.6, 0.2]} intensity={rise * 14} distance={4} color="#ffd070" /></group> : <group>
      <Bx p={[x + 2.2, 0.91, 9.0]} s={[0.6, 0.28, 0.42]} c="#d8352a" /><Bx p={[x + 2.2, 1.06, 9.0]} s={[0.62, 0.04, 0.44]} c="#e84a3a" /></group>; })()}
    <Glow p={[x, 3.0, 9]} c={cl ? '#9ab4ff' : '#ffe8c0'} i={cl ? 12 : 24} d={14} />
  </group>);
};
const SH_S6 = SHOT_START.s6;
const Facade = ({x}: {x: number}) => {
  const fa = useMemo(() => rep(facadeT, [2.6, 2.6]), []), tw = useMemo(() => rep(towerT, [1, 1]), []);
  return (<group>
    <Tex p={[x, 20, -60]} s={[260, 130]} t={skyDusk} />
    <Pl p={[x, -0.02, 20]} rx={-Math.PI / 2} s={[80, 70]} c="#1b1f48" />
    <Pl p={[x, 18, 0]} s={[22, 42]} map={fa} basic />
    <Bx p={[x - 11.2, 18, 0.2]} s={[0.5, 42, 0.8]} c="#1a1850" /><Bx p={[x + 11.2, 18, 0.2]} s={[0.5, 42, 0.8]} c="#1a1850" />
    {[0, 6, 12, 18, 24, 30, 36].map((y, i) => <Bx key={i} p={[x, y + 0.4, 0.15]} s={[22, 0.3, 0.7]} c="#2a2870" />)}
    <Bx p={[x, 14, 0.05]} s={[5.3, 3.8, 0.2]} c="#14143e" /><Tex p={[x, 14, 0.2]} s={[4.9, 3.5]} t={friendsT} />
    <Pl p={[x - 14, 28, -6]} s={[7, 64]} map={tw} basic /><Bx p={[x - 14, 62, -6]} s={[7.4, 1.2, 0.4]} c="#ffe9a8" e={1.0} /><Bx p={[x - 14, 66, -6]} s={[0.4, 8, 0.4]} c="#ffe9a8" e={1.0} />
    {[[-26, -12, 0.9], [20, -16, 1.1], [30, -6, 0.8], [-34, -4, 1.0]].map(([a, b, s], i) => <FG key={i} src="building__20e758de" p={[x + (a as number), 0, b as number]} h={42 * (s as number)} tint={['#3a2f8a', '#4a3a92', '#5a4a9c', '#6c5aa4'][i]} />)}
    <Glow p={[x, 8, 12]} c="#b5c4ff" i={30} d={40} />
  </group>);
};
export const SetBefore: React.FC<P> = ({f, st}) => (<group>
  <Office x={OFF} f={f} mode={shotAt(f).name === 's8' ? 'night' : 'work'} />
  <Office x={ROOM} f={f} mode={shotAt(f).name === 's12' ? 'old' : 'room'} />
  <Corridor x={COR} f={f} st={st} />
  <Facade x={FAC} />
</group>);
export const SetAfter: React.FC<P> = () => null;
