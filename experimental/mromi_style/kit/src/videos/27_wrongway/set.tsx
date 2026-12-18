// A/B scene for the wrong_way film: the SAME GLBs (skill assets/catalogue.json: storycar, carriage2, loco, crossing) placed with the SAME film coordinates as the Blender storyboard.
// Film frame (Blender, Z up) -> kit (three, Y up):  kit = (x, z, -y);  a Blender yaw about Z is the same angle about Y.
import React, {useState, useEffect} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import {registerForma, PBR_READY, Pl, Bx, Scatter, Mdl, loadModels, GLB} from '../../engine/set/kit';
import type {Stage} from './stage';
const MODELS_READY = loadModels(['storycar', 'carriage2', 'loco', 'crossing', 'island_tree_01', 'island_tree_02', 'island_tree_03', 'shrub_01', 'grass_medium_01']);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const GRASS = ['#3f7a2a', '#5f9a32', '#8a9a34', '#4a8a30'];
/** a catalogue GLB at its film placement: no re-centring, 1 unit = 1 m, origin = the asset origin used in Blender */
const Raw: React.FC<{src: string; p: [number, number, number]; ry?: number}> = ({src, p, ry = 0}) => {
  const g = React.useMemo(() => { const o = GLB[src]; if (!o) throw new Error(`model ${src} not loaded`); const c = o.clone(true); c.traverse((m) => { const q = m as THREE.Mesh; if (q.isMesh) { q.castShadow = q.receiveShadow = true; } }); return c; }, [src]);
  return <primitive object={g} position={p} rotation={[0, ry, 0]} />;
};
const TREES: [number, number, string, number][] = [[-12, -9, 'island_tree_01', 0.3], [-7, -12, 'island_tree_02', 1.1], [12, -10, 'island_tree_03', 2], [18, -7, 'island_tree_01', 4], [-24, 14, 'island_tree_02', 3], [20, 12, 'island_tree_03', 1], [-3, 16, 'island_tree_01', 5], [7, 18, 'island_tree_02', 2], [-16, 8, 'island_tree_03', 0.7], [26, -3, 'island_tree_02', 1.6]];
export const SetBefore: React.FC<P> = () => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; return (<>
  <Pl p={[0, -0.01, 0]} rx={-Math.PI / 2} s={[2000, 2000]} pbr={['meadow', 1.2, '#7aa84a']} />
  <Bx p={[0, 0.03, 0]} s={[400, 0.1, 1.9]} c="#8a8478" />
  {Array.from({length: 600}, (_, i) => <Bx key={i} p={[-180 + i * 0.6, 0.1, 0]} s={[0.17, 0.05, 1.5]} c="#3a2a1e" />)}
  {[-0.7175, 0.7175].map((z) => <Bx key={z} p={[0, 0.17, z]} s={[400, 0.09, 0.05]} c="#6c6560" />)}
  <Bx p={[0, 0.195, 0]} s={[7.0, 0.4, 60]} c="#3a3a3e" />
  <Raw src="crossing" p={[0, 0, 0]} />
  <Raw src="storycar" p={[0, 0.395, -0.2]} ry={Math.PI / 2} />
  <Raw src="loco" p={[-120, 0.38, 0]} />
  <Raw src="carriage2" p={[-136, 0.38, 0]} />
  <Raw src="carriage2" p={[-149.4, 0.38, 0]} />
  <Scatter p={[0, 0, 0]} w={60} d={60} n={60000} size={0.09} cols={GRASS} kind="grass" seed={41} />
  {TREES.map(([x, z, k, ry], i) => <Mdl key={i} src={k} p={[x, 0, z]} ry={ry} shade={0.8} wind={0.02} />)}
</>); };
export const SetAfter: React.FC<P> = () => null;
