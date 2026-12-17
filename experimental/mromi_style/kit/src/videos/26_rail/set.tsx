// TEMPLATE set: pick kits (engine/kits/*) + story props. Rendered before (SetBefore) and after (SetAfter) the characters.
import React, {useState, useEffect} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {registerForma, PBR_READY, Pl, Bx, Scatter, Mdl, loadModels, setWind} from '../../engine/set/kit';
import type {Stage} from './stage';
const MODELS_READY = loadModels(['rail_loco', 'rail_carriage', 'rail_car', 'island_tree_01', 'island_tree_02', 'island_tree_03', 'shrub_01', 'grass_medium_01']);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const GRASS = ['#3f7a2a', '#5f9a32', '#8a9a34', '#4a8a30'];
const TREES: [number, number, string, number][] = [[-12, -3, 'island_tree_01', 0.3], [-7, -5, 'island_tree_02', 1.1], [9, -4, 'island_tree_03', 2], [14, -2, 'island_tree_01', 4], [-20, -9, 'island_tree_02', 3], [20, -10, 'island_tree_03', 1], [-3, -12, 'island_tree_01', 5], [6, -14, 'island_tree_02', 2.5], [26, -6, 'island_tree_01', 0.9], [-26, -6, 'island_tree_03', 1.4]];
export const SetBefore: React.FC<P> = () => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; setWind(0); return (<>
  <Pl p={[0, -0.01, 0]} rx={-Math.PI / 2} s={[2000, 2000]} pbr={['meadow', 1.2, '#7aa84a']} />
  <Bx p={[0, 0.03, 3]} s={[200, 0.1, 1.9]} c="#8a8478" />
  {Array.from({length: 160}, (_, i) => <Bx key={i} p={[-50 + i * 0.6, 0.1, 3]} s={[0.17, 0.05, 1.5]} c="#3a2a1e" />)}
  {[-0.43, 0.43].map((z) => <Bx key={z} p={[0, 0.17, 3 + z]} s={[200, 0.09, 0.05]} c="#6c6560" />)}
  <Bx p={[0, 0.004, 3]} s={[3.8, 0.03, 40]} c="#3a3a3e" />
  <Mdl src="rail_loco" p={[3.4, 0.1, 3]} h={3.2} shade={0.2} />
  <Mdl src="rail_carriage" p={[-5.6, 0.1, 3]} h={2.2} shade={0.2} />
  <Mdl src="rail_carriage" p={[-12.8, 0.1, 3]} h={2.2} shade={0.2} />
  <Mdl src="rail_car" p={[-0.5, 0, 9.5]} h={1.0} ry={Math.PI / 2} shade={0.2} />
  <Scatter p={[0, 0, 7]} w={40} d={18} n={60000} size={0.09} cols={GRASS} kind="grass" seed={41} />
  {TREES.map(([x, z, k, ry], i) => <Mdl key={i} src={k} p={[x, 0, z]} ry={ry} shade={0.8} wind={0.02} />)}
</>); };
export const SetAfter: React.FC<P> = () => null;
