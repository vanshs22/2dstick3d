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
import {S, V3, registerForma, PBR_READY, Pl, Bx, Cy, Ball, Bush, Scatter, Rain, Water, Flame, Books, FG, Glow, Tex, cv, signT, Mdl, loadModels, setWind} from '../../engine/set/kit';
const MODELS_READY = loadModels(['island_tree_01','island_tree_02','pine_sapling_small','shrub_01','grass_medium_01','rock_moss_set_01','tree_stump_01']);
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};



// cove in the rain: swaying trees (vertex wind), rolling sea (drifting normals + shore wash), rain streaks; all driven by the frame number
const Cove = ({x, f}: {x: number; f: number}) => { setWind(f); return (<group>
  <Pl p={[x, 0.0, 12]} rx={-Math.PI / 2} s={[60, 26]} pbr={['sand', 1.6]} />
  <Water x={x} f={f} />
  {[[-8.5, 5.0, 0, 3.4], [10, 7.5, 1, 3.2], [-12, 8.2, 2, 2.4], [-3.5, 3.5, 1, 3.0], [5.5, 4.0, 0, 3.6], [14, 5.5, 2, 2.2]].map(([a, z, k, hh], i) => <Mdl key={'t' + i} src={['island_tree_01', 'island_tree_02', 'pine_sapling_small'][k as number]} p={[x + (a as number), 0, z as number]} h={hh as number} ry={i * 1.7} wind={0.035} />)}
  {[[-6, 6.5], [-1.5, 5.2], [3, 6.8], [8, 6.0], [12, 8.5], [-10, 7.4], [0.5, 4.4]].map(([a, z], i) => <Mdl key={'s' + i} src="shrub_01" p={[x + (a as number), 0, z as number]} h={0.55} ry={i} wind={0.06} />)}
  {Array.from({length: 14}, (_, i) => <Mdl key={'g' + i} src="grass_medium_01" p={[x - 12 + ((i * 7) % 14) * 1.7, 0, 4.5 + ((i * 5) % 7) * 0.7]} h={0.4} ry={i} wind={0.09} />)}
  <Mdl src="rock_moss_set_01" p={[x + 7.5, 0, 6.2]} h={0.9} /><Mdl src="rock_moss_set_01" p={[x - 4.5, 0, 4.2]} h={0.6} ry={2} /><Mdl src="tree_stump_01" p={[x + 2.2, 0, 6.5]} h={0.3} />
  <Scatter p={[x, 0, 9]} w={22} d={14} n={2400} size={0.03} cols={['#d8c8a8', '#b8a888', '#e8dcc0', '#c0a888', '#f0e4d0']} seed={11} />
  <Rain p={[x, 0, 8]} w={40} d={30} h={8} n={900} f={f} />
</group>); };
export const SetBefore: React.FC<P> = ({f, st}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; return (<group><Cove x={X0[0]} f={f} /></group>); };
export const SetAfter: React.FC<P> = () => null;
