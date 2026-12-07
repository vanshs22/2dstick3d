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
import {S, V3, registerForma, PBR_READY, Pl, Bx, Cy, Ball, Bush, Scatter, Rain, Flame, Books, FG, Glow, Tex, cv, signT, Mdl, loadModels} from '../../engine/set/kit';
const MODELS_READY = loadModels(['island_tree_01','island_tree_02','pine_sapling_small','stone_fire_pit','tree_stump_01','shrub_01','rock_moss_set_01','grass_medium_01','fire_hydrant','street_lamp_01','painted_wooden_bench','metal_trash_can','planter_box_01','modular_chainlink_fence','trashbag','wooden_bookshelf_worn','WoodenChair_01','vintage_oil_lamp','potted_plant_01','Rockingchair_01']);
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};



// ---- 1. night street in the rain: wet road, neon, lit windows, lamps, puddles, rain
const Night = ({x, f}: {x: number; f: number}) => (<group>
  <Pl p={[x, -0.02, 6]} rx={-Math.PI / 2} s={[120, 60]} pbr={['road', 2.2, '#9aa0b0', 0.28]} />
  <Pl p={[x, 0.0, 7.4]} rx={-Math.PI / 2} s={[120, 2.8]} pbr={['walk', 0.9, '#a0a4b0', 0.4]} />
  <Bx p={[x, 0.07, 8.8]} s={[120, 0.14, 0.3]} c="#8a8e9a" />
  <Pl p={[x, 0.0, 17.0]} rx={-Math.PI / 2} s={[120, 3.2]} pbr={['walk', 0.9, '#a0a4b0', 0.4]} />
  {Array.from({length: 24}, (_, i) => <Bx key={i} p={[x - 40 + i * 3.6, 0.01, 12.8]} s={[1.8, 0.02, 0.14]} c="#d8d4c0" />)}
  {[['building__55999c03', -9.5, '#c9a890', 'brick'], ['building__f9adcc30', -1.5, '#b8a8c8', 'plaster'], ['building__55999c03', 7.5, '#d0a090', 'brick'], ['building__f9adcc30', 15.5, '#a0b0c8', 'plaster']].map(([k, a, t, m], i) => <FG key={i} src={k as string} p={[x + (a as number), 0, 1.8]} w={7.5 * S * 1.9} tint={t as string} pbr={[m as string, m === 'brick' ? 0.35 : 0.5]} />)}
  {[[-9.5, 'RAMEN', '#ff3a8c'], [-1.5, 'BAR', '#2affd8'], [7.5, 'HOTEL', '#ffb02a'], [15.5, 'PIZZA', '#ff5a3a']].map(([a, t, c], i) => <group key={'n' + i}><Bx p={[x + (a as number), 3.0, 5.45]} s={[3.0, 0.6, 0.1]} c="#14161e" /><Bx p={[x + (a as number), 3.0, 5.52]} s={[2.7, 0.4, 0.02]} c={c as string} e={1.6} /><Tex p={[x + (a as number), 3.0, 5.54]} s={[2.4, 0.34]} t={signT(t as string)} em={0.2} /><Glow p={[x + (a as number), 2.6, 6.4]} c={c as string} i={6} d={6} /></group>)}
  <FG src="car__c546306e" p={[x + 1.2, 0, 10.2]} ry={Math.PI / 2} h={0.95} /><Mdl src="street_lamp_01" p={[x + 2.2, 0, 8.2]} h={2.4} /><Mdl src="street_lamp_01" p={[x - 6.2, 0, 8.2]} h={2.4} ry={3.14} /><Mdl src="fire_hydrant" p={[x - 2.4, 0, 8.3]} h={0.5} /><Mdl src="painted_wooden_bench" p={[x + 4.6, 0, 8.7]} h={0.55} ry={3.14} /><Mdl src="metal_trash_can" p={[x - 3.8, 0, 8.7]} h={0.6} /><Mdl src="trashbag" p={[x - 3.1, 0, 8.7]} h={0.3} /><Mdl src="planter_box_01" p={[x + 6.4, 0, 8.7]} h={0.3} />
  <Glow p={[x + 2.2, 2.4, 9]} c="#ffd9a0" i={12} d={9} /><Glow p={[x - 6.2, 2.4, 9]} c="#ffd9a0" i={12} d={9} />
  <FG src="busstop__713b331a" p={[x - 11.5, 0, 8.4]} w={2.4} />
  {[[x - 2, 11.2, 1.4, 0.5], [x + 4.5, 10.0, 1.8, 0.6], [x - 5.5, 12.0, 1.1, 0.4]].map(([a, z, w, d], i) => <mesh key={'pd' + i} position={[a as number, 0.012, z as number]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[1, 24]} /><meshPhysicalMaterial color="#202838" roughness={0.04} metalness={0.2} clearcoat={1} envMapIntensity={1.8} /></mesh>)}
  <Cy p={[x - 4.4, 0.3, 8.2]} r={0.2} h={0.6} c="#2f4a58" /><Cy p={[x + 9.0, 0.3, 8.2]} r={0.2} h={0.6} c="#2f4a58" /><Bx p={[x + 4.8, 0.28, 8.1]} s={[1.1, 0.06, 0.34]} c="#7a5a3a" /><Bx p={[x + 4.8, 0.46, 7.95]} s={[1.1, 0.34, 0.05]} c="#7a5a3a" />
  {[-8, -7, -3, -2, 9, 10].map((a, i) => <Cy key={'b' + i} p={[x + a, 0.22, 8.55]} r={0.05} h={0.44} c="#2a2f3a" />)}
  <Scatter p={[x, 0, 8.9]} w={60} d={0.5} n={1200} size={0.012} cols={['#5a5e68', '#484c56', '#707480']} seed={3} />
  <Rain p={[x, 0, 11]} w={22} d={16} h={9} f={f} n={900} />
</group>);

// ---- 2. forest campsite at dusk: dense grass blades, pines, tent, fire ring, logs
const Camp = ({x, f}: {x: number; f: number}) => (<group>
  <Pl p={[x, -0.01, 8]} rx={-Math.PI / 2} s={[70, 40]} c="#34502c" />
  <Scatter p={[x, 0, 9]} w={26} d={18} n={26000} size={0.02} cols={['#3f7a34', '#58963f', '#2e6a34', '#6aa84a', '#4a8a3a']} kind="blade" seed={21} />
  <Scatter p={[x, 0, 9]} w={20} d={12} n={1200} size={0.03} cols={['#6a665f', '#7a766f', '#5a564f']} seed={23} />
  {[[-12, 0, 0, 8], [-8, -2, 1, 10], [-4, -1, 0, 8.5], [1, -3, 1, 11], [6, -1, 0, 8], [10, -2, 1, 10], [14, 0, 0, 8.5], [-15, 2, 1, 9.5], [17, 1, 0, 9], [-6.5, 5.5, 1, 6.5]].map(([a, z, k, h], i) => <Mdl key={i} src={['island_tree_01', 'island_tree_02', 'pine_sapling_small'][i % 3]} p={[x + (a as number), 0, 3 + (z as number)]} h={h as number} ry={i * 1.3} />)}
  <Mdl src="stone_fire_pit" p={[x + 1.2, 0, 8.2]} h={0.24} /><Mdl src="tree_stump_01" p={[x - 0.7, 0, 9.3]} h={0.3} /><Mdl src="tree_stump_01" p={[x + 3.0, 0, 9.0]} h={0.28} ry={2} /><Mdl src="rock_moss_set_01" p={[x - 6, 0, 6]} h={0.8} /><Mdl src="rock_moss_set_01" p={[x + 7, 0, 5]} h={0.6} ry={2} />{[[-3, 6], [5, 6.5], [-8, 7.5], [8, 8]].map(([a, z], j) => <Mdl key={'sb' + j} src="shrub_01" p={[x + a, 0, z]} h={0.5} ry={j} />)}
  {[[-30, 1.2, 4, 7], [-14, 1.6, 6, 9], [4, 1.4, 5, 8], [24, 1.8, 7, 10]].map(([a, k, sx, sz], i) => <mesh key={'h' + i} position={[x + (a as number), 0, -8]} scale={[sx as number * 3, (k as number) * 3, 4]}><sphereGeometry args={[1, 18, 10]} /><meshStandardMaterial color={['#2a3a4a', '#303f52', '#26364a', '#2c3c50'][i]} roughness={1} /></mesh>)}
  {/* fire ring, logs, tent, seats, pack, lantern */}
  <Cy p={[x + 1.2, 0.07, 8.2]} r={0.05} h={0.6} c="#4a2e1a" rz={1.2} /><Cy p={[x + 1.2, 0.09, 8.2]} r={0.05} h={0.6} c="#5a3a22" rz={-0.5} />
  <Flame p={[x + 1.2, 0.1, 8.2]} f={f} s={1.1} />
    <group position={[x - 4.2, 0, 6.2]} rotation={[0, 0.5, 0]}><mesh position={[0, 0.55, 0.38]} rotation={[0.62, 0, 0]} castShadow><boxGeometry args={[1.5, 1.2, 0.04]} /><meshStandardMaterial color="#d86a2a" roughness={0.85} /></mesh><mesh position={[0, 0.55, -0.38]} rotation={[-0.62, 0, 0]} castShadow><boxGeometry args={[1.5, 1.2, 0.04]} /><meshStandardMaterial color="#e8873a" roughness={0.85} /></mesh><mesh position={[0, 0.5, -0.62]}><boxGeometry args={[1.5, 1.0, 0.04]} /><meshStandardMaterial color="#b8561f" roughness={0.9} /></mesh></group>
  <Bx p={[x + 3.4, 0.25, 7.2]} s={[0.4, 0.5, 0.25]} c="#2f6f78" /><Cy p={[x + 3.4, 0.5, 7.2]} r={0.17} h={0.16} c="#245a62" rx={Math.PI / 2} />
  <Cy p={[x - 1.3, 0.15, 7.6]} r={0.07} h={0.3} c="#2a2f3a" /><Cy p={[x - 1.3, 0.34, 7.6]} r={0.05} h={0.08} c="#ffd98a" e={1.2} /><Glow p={[x - 1.3, 0.4, 7.6]} c="#ffd9a0" i={2} d={4} />
  <FG src="crate__05d70199" p={[x - 2.2, 0, 9.8]} h={0.45} /><FG src="barrel__0857c873" p={[x + 4.4, 0, 8.4]} h={0.7} />
</group>);

// ---- 3. library: shelves full of books, reading table and lamp, globe, ladder, rug, window light
const Library = ({x}: {x: number}) => (<group>
  <Pl p={[x, 0, 7]} rx={-Math.PI / 2} s={[10, 8]} pbr={['wood', 0.9, '#cfc4b4']} />
  <Pl p={[x, 1.3, 3.2]} s={[10, 2.6]} pbr={['plaster', 1.2, '#5d7fa6']} />
  <Pl p={[x - 5, 1.3, 7.2]} ry={Math.PI / 2} s={[8, 2.6]} pbr={['plaster', 1.2, '#5d7fa6']} /><Pl p={[x + 5, 1.3, 7.2]} ry={-Math.PI / 2} s={[8, 2.6]} pbr={['plaster', 1.2, '#5d7fa6']} />
  <mesh position={[x, 2.6, 7.2]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[10, 8]} /><meshStandardMaterial color="#e8e0d0" roughness={0.95} /></mesh>
  {[-4.2, -3.2, -2.2, -1.2, -0.2, 0.8, 1.8].map((a, i) => <group key={'sh' + i}><Mdl src="wooden_bookshelf_worn" p={[x + a, 0, 3.5]} h={1.24} />{[0.2, 0.47, 0.74, 1.01].map((y, j) => <Books key={j} p={[x + a, y, 3.5]} w={0.7} n={14 + ((i + j) % 3) * 2} />)}</group>)}
  <FG src="window__44797720" p={[x + 3.6, 0.9, 3.25]} w={1.5} /><Glow p={[x + 3.6, 1.6, 4.6]} c="#cfe0ff" i={5} d={7} />
  <FG src="furniture__b2ba5d8d" p={[x - 0.4, 0, 6.6]} w={2.0} /><Mdl src="WoodenChair_01" p={[x - 1.3, 0, 7.4]} h={0.55} ry={0.3} /><Mdl src="Rockingchair_01" p={[x + 0.9, 0, 7.5]} h={0.6} ry={-0.6} /><Mdl src="potted_plant_01" p={[x - 4.2, 0, 3.9]} h={0.75} />
  <Cy p={[x - 0.9, 0.76, 6.6]} r={0.015} h={0.5} c="#c8a050" /><Cy p={[x - 0.9, 1.05, 6.6]} r={0.17} h={0.16} c="#2f8a58" r2={0.08} e={0.9} /><Glow p={[x - 0.9, 1.0, 6.6]} c="#ffe0a0" i={4} d={6} />
  {[0, 1, 2, 3].map((i) => <Bx key={'bk' + i} p={[x + 0.3 + (i % 2) * 0.02, 0.77 + i * 0.05, 6.6]} s={[0.3, 0.05, 0.22]} c={['#b8452f', '#2f5a8c', '#d8a83a', '#3f7f5a'][i]} ry={i * 0.2} />)}
  <Cy p={[x + 3.9, 0.55, 5.6]} r={0.02} h={1.1} c="#6a4a2e" /><Ball p={[x + 3.9, 1.25, 5.6]} r={0.28} c="#3a78b8" /><Cy p={[x + 3.9, 1.27, 5.6]} r={0.29} h={0.01} c="#d8c890" rx={0.4} />
  <group position={[x + 1.9, 0, 3.3]} rotation={[0, 0, 0.18]}><Bx p={[0, 1.2, 0]} s={[0.05, 2.4, 0.04]} c="#8a6a42" /><Bx p={[0.5, 1.2, 0]} s={[0.05, 2.4, 0.04]} c="#8a6a42" />{[0.5, 1.0, 1.5, 2.0].map((y, i) => <Bx key={i} p={[0.25, y, 0]} s={[0.5, 0.04, 0.1]} c="#8a6a42" />)}</group>
  <Bx p={[x - 0.4, 0.012, 5.6]} s={[3.6, 0.02, 2.4]} c="#a83a38" /><Bx p={[x - 0.4, 0.024, 5.6]} s={[3.2, 0.01, 2.0]} c="#e0cc98" /><Bx p={[x - 0.4, 0.036, 5.6]} s={[2.8, 0.01, 1.6]} c="#a83a38" />
  <Cy p={[x - 4.2, 0.17, 3.8]} r={0.17} h={0.34} c="#a85a38" r2={0.13} /><Bush p={[x - 4.2, 0.35, 3.8]} r={0.28} c="#3f9a4a" />
  <Cy p={[x - 2.4, 2.0, 3.3]} r={0.2} h={0.03} c="#f4f0e4" rx={Math.PI / 2} /><Cy p={[x - 2.4, 2.0, 3.29]} r={0.23} h={0.02} c="#2a2f3a" rx={Math.PI / 2} />
  <Bx p={[x + 0.2, 2.35, 7.0]} s={[0.04, 0.5, 0.04]} c="#2a2a2a" /><Bx p={[x + 0.2, 2.05, 7.0]} s={[0.6, 0.18, 0.4]} c="#f6e8c0" e={0.8} /><Glow p={[x + 0.2, 1.95, 7.0]} c="#ffd9a0" i={3} d={7} />
</group>);
export const SetBefore: React.FC<P> = ({f, st}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; return (<group><Night x={X0[0]} f={f} /><Camp x={X0[1]} f={f} /><Library x={X0[2]} /></group>); };
export const SetAfter: React.FC<P> = () => null;
