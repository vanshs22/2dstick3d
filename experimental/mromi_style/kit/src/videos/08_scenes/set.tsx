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
import {S, V3, registerForma, PBR_READY, Pl, Bx, Cy, Ball, Bush, Scatter, Water, FG, Glow, Tex, cv, signT} from '../../engine/set/kit';
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};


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
  {/* dressing: hydrant, bench, bins, planters, bollards, newspaper box, street sign, awnings, foreground planter */}
  <Cy p={[x - 6.4, 0.2, 8.0]} r={0.09} h={0.4} c="#d8362a" /><Ball p={[x - 6.4, 0.42, 8.0]} r={0.1} c="#d8362a" /><Cy p={[x - 6.4, 0.3, 8.0]} r={0.13} h={0.05} c="#b02a20" />
  <Bx p={[x + 4.6, 0.28, 8.1]} s={[1.1, 0.06, 0.34]} c="#b07a4a" /><Bx p={[x + 4.6, 0.46, 7.95]} s={[1.1, 0.34, 0.05]} c="#b07a4a" /><Bx p={[x + 4.15, 0.14, 8.1]} s={[0.05, 0.28, 0.3]} c="#2a2f3a" /><Bx p={[x + 5.05, 0.14, 8.1]} s={[0.05, 0.28, 0.3]} c="#2a2f3a" />
  <Cy p={[x - 1.0, 0.3, 8.2]} r={0.2} h={0.6} c="#2f6f78" /><Cy p={[x - 1.0, 0.62, 8.2]} r={0.22} h={0.05} c="#245a62" />
  <Cy p={[x + 8.0, 0.3, 8.2]} r={0.2} h={0.6} c="#2f6f78" />
  <Bx p={[x - 4.4, 0.22, 7.6]} s={[0.9, 0.44, 0.4]} c="#a85a38" /><Bush p={[x - 4.4, 0.4, 7.6]} r={0.3} />
  <Bx p={[x + 11.2, 0.22, 7.6]} s={[0.9, 0.44, 0.4]} c="#a85a38" /><Bush p={[x + 11.2, 0.4, 7.6]} r={0.3} c="#4a8a3a" />
  {[-9, -7.8, -3.4, -2.4, 7.2, 8.4, 12.8, 13.8].map((a, i) => <Cy key={i} p={[x + a, 0.22, 8.55]} r={0.05} h={0.44} c={i % 2 ? '#e8c43a' : '#2a2f3a'} />)}
  <Bx p={[x + 0.6, 0.35, 7.3]} s={[0.34, 0.7, 0.3]} c="#2f78c8" /><Bx p={[x + 0.6, 0.62, 7.14]} s={[0.26, 0.2, 0.02]} c="#f4f0e0" />
  <Cy p={[x + 10.0, 0.9, 8.5]} r={0.025} h={1.8} c="#2a2f3a" /><Bx p={[x + 10.0, 1.75, 8.5]} s={[0.7, 0.2, 0.03]} c="#1c7a4a" /><Bx p={[x + 10.0, 1.52, 8.5]} s={[0.5, 0.2, 0.03]} c="#f4f0e0" />
  {[[-9.5, '#b8452f'], [-2.0, '#2f7a5a'], [6.5, '#35508c'], [14.5, '#c08a2a']].map(([a, c], i) => <group key={'aw' + i}><Bx p={[x + (a as number), 2.15, 5.15]} s={[3.0, 0.08, 1.0]} c={c as string} /><Bx p={[x + (a as number), 2.05, 5.62]} s={[3.0, 0.2, 0.04]} c="#f4f0e0" /></group>)}
  <Scatter p={[x, 0, 8.9]} w={60} d={0.5} n={900} size={0.018} cols={['#8a8680', '#6e6a66', '#a39e96']} seed={3} />
  <Scatter p={[x, 0, 17.6]} w={30} d={1.6} n={600} size={0.016} cols={['#9a958e', '#7a766f']} seed={5} />
  <Scatter p={[x - 3.6, 0, 8.6]} w={0.9} d={0.9} n={500} size={0.014} cols={['#3f7f3a', '#58963f', '#2e6a34']} kind="blade" seed={7} />
  <Bx p={[x - 1.6, 0.22, 17.7]} s={[0.9, 0.44, 0.4]} c="#a85a38" /><Bush p={[x - 1.6, 0.4, 17.7]} r={0.3} c="#58963f" />
  <Glow p={[x + 2.2, 2.4, 9]} c="#fff0d0" i={14} d={9} />
</group>);
const Kitchen = ({x}: {x: number}) => (<group>
  <Pl p={[x, 0, 7]} rx={-Math.PI / 2} s={[9, 8]} pbr={['wood', 0.9, '#d6cabc']} />
  <Pl p={[x, 1.2, 3.2]} s={[9, 2.4]} pbr={['plaster', 1.2, '#8fc4d4']} />
  <Pl p={[x - 4.5, 1.2, 7.2]} ry={Math.PI / 2} s={[8, 2.4]} pbr={['plaster', 1.2, '#8fc4d4']} /><Pl p={[x + 4.5, 1.2, 7.2]} ry={-Math.PI / 2} s={[8, 2.4]} pbr={['plaster', 1.2, '#8fc4d4']} />
  <mesh position={[x, 2.4, 7.2]} rotation={[Math.PI / 2, 0, 0]}><planeGeometry args={[9, 8]} /><meshStandardMaterial color="#f4efe4" roughness={0.95} /></mesh>
  <Bx p={[x - 2.6, 0.32, 3.7]} s={[3.6, 0.64, 0.7]} c="#c4803f" pbr={['cab', 0.7]} /><Bx p={[x - 2.6, 0.67, 3.7]} s={[3.7, 0.06, 0.78]} c="#d8d4cc" pbr={['walk', 0.5]} /><Bx p={[x - 2.6, 1.7, 3.5]} s={[3.6, 0.7, 0.4]} c="#c4803f" pbr={['cab', 0.7]} />
  <Bx p={[x - 2.6, 1.15, 3.28]} s={[3.6, 0.5, 0.02]} c="#fbf6ea" />
  <FG src="window__44797720" p={[x + 1.2, 0.9, 3.25]} w={1.5} /><FG src="furniture__a3bae922" p={[x + 0.4, 0, 6.0]} w={1.4} pbr={['wood', 0.3]} /><FG src="furniture__715ff7d6" p={[x - 0.5, 0, 6.6]} h={0.62} ry={0.4} /><FG src="furniture__715ff7d6" p={[x + 1.3, 0, 6.7]} h={0.62} ry={-0.5} />
  <FG src="furniture__11a4f76e" p={[x + 3.3, 0, 4.0]} h={1.5} /><FG src="door__506cc180" p={[x + 4.4, 0, 5.4]} h={1.9} ry={-Math.PI / 2} />
  <Bx p={[x + 0.4, 0.75, 6.0]} s={[0.4, 0.04, 0.4]} c="#e8d8b0" /><Bx p={[x + 0.4, 0.82, 6.0]} s={[0.12, 0.12, 0.12]} c="#d84a3a" />
  <Bx p={[x + 0.4, 2.0, 6.0]} s={[0.04, 0.8, 0.04]} c="#2a2a2a" /><Bx p={[x + 0.4, 1.55, 6.0]} s={[0.5, 0.22, 0.5]} c="#f6e8c0" e={0.9} />
  {/* dressing: kettle, board, jars, plates, fruit bowl, clock, pictures, curtains, rug, plant, hanging pans, shelf items */}
  <Cy p={[x - 3.8, 0.78, 3.7]} r={0.12} h={0.2} c="#c8c4bc" /><Ball p={[x - 3.8, 0.9, 3.7]} r={0.1} c="#c8c4bc" sq={0.7} /><Bx p={[x - 3.58, 0.8, 3.7]} s={[0.1, 0.03, 0.03]} c="#2a2f3a" />
  <Bx p={[x - 2.9, 0.71, 3.75]} s={[0.5, 0.03, 0.3]} c="#d6a86a" /><Ball p={[x - 2.9, 0.75, 3.75]} r={0.05} c="#d8362a" />
  {[0, 1, 2].map((i) => <Cy key={i} p={[x - 2.1 + i * 0.16, 0.8, 3.55]} r={0.06} h={0.25 + i * 0.04} c={['#e8d8b0', '#9ac0a0', '#d8a050'][i]} />)}
  {[0, 1, 2, 3].map((i) => <Cy key={'pl' + i} p={[x - 1.4, 0.7 + i * 0.025, 3.75]} r={0.13} h={0.02} c="#f4f0e4" />)}
  <Cy p={[x - 0.9, 0.73, 3.8]} r={0.17} h={0.1} c="#2f6f78" r2={0.12} /><Ball p={[x - 0.95, 0.8, 3.8]} r={0.06} c="#e8a02a" /><Ball p={[x - 0.86, 0.8, 3.82]} r={0.06} c="#d8362a" /><Ball p={[x - 0.9, 0.83, 3.76]} r={0.06} c="#7ac04a" />
  <Cy p={[x - 3.3, 1.9, 3.28]} r={0.16} h={0.03} c="#f4f0e4" rx={Math.PI / 2} /><Cy p={[x - 3.3, 1.9, 3.27]} r={0.18} h={0.02} c="#2a2f3a" rx={Math.PI / 2} />
  <Bx p={[x - 0.2, 1.7, 3.27]} s={[0.4, 0.5, 0.03]} c="#d8362a" /><Bx p={[x + 0.5, 1.6, 3.27]} s={[0.3, 0.4, 0.03]} c="#e8c43a" />
  <Bx p={[x + 0.45, 1.25, 3.3]} s={[0.12, 1.1, 0.06]} c="#2f6f78" /><Bx p={[x + 1.95, 1.25, 3.3]} s={[0.12, 1.1, 0.06]} c="#2f6f78" />
  <Bx p={[x - 0.2, 0.012, 5.3]} s={[2.6, 0.02, 1.7]} c="#c04a38" /><Bx p={[x - 0.2, 0.024, 5.3]} s={[2.2, 0.01, 1.3]} c="#e8d8b0" />
  <Cy p={[x + 3.9, 0.17, 3.7]} r={0.17} h={0.34} c="#a85a38" r2={0.13} /><Bush p={[x + 3.9, 0.35, 3.7]} r={0.28} c="#3f9a4a" />
  {[0, 1, 2].map((i) => <group key={'pan' + i}><Cy p={[x - 3.2 + i * 0.3, 1.95, 3.35]} r={0.1} h={0.02} c="#3a3f4a" rx={Math.PI / 2} /><Bx p={[x - 3.2 + i * 0.3, 2.15, 3.36]} s={[0.02, 0.3, 0.02]} c="#3a3f4a" /></group>)}
  <Glow p={[x + 0.4, 1.9, 6.0]} c="#ffd9a0" i={4} d={8} />
</group>);

const Beach = ({x, f}: {x: number; f: number}) => (<group>
    <Pl p={[x, 0.0, 12]} rx={-Math.PI / 2} s={[60, 26]} pbr={['sand', 1.6]} />
  <Water x={x} f={f} />
    <FG src="pier__dbef14ed" p={[x + 6, 0, 3.0]} ry={Math.PI / 2} w={2.4} /><FG src="boat__4654713d" p={[x - 5, 0, 7.5]} ry={0.7} w={2.0} />
  <FG src="tree__6a1f3b9c" p={[x - 8.5, 0, 6.0]} h={3.4} tint="#46783a" /><FG src="tree__6a1f3b9c" p={[x + 10, 0, 8.2]} h={3.0} tint="#55803f" />
    {/* dressing: umbrella, towel, ball, crates, barrel, rocks, buoy, sandcastle, rope, shells + pebbles */}
  <Cy p={[x + 3.4, 0.9, 9.4]} r={0.015} h={1.8} c="#e8e4dc" /><mesh position={[x + 3.4, 1.75, 9.4]} castShadow><coneGeometry args={[1.0, 0.45, 12]} /><meshStandardMaterial color="#d8362a" roughness={0.6} /></mesh><mesh position={[x + 3.4, 1.76, 9.4]} rotation={[0, 0.26, 0]}><coneGeometry args={[1.01, 0.44, 12, 1, true, 0, 1.05]} /><meshStandardMaterial color="#f4f0e4" roughness={0.6} side={THREE.DoubleSide} /></mesh>
  <Bx p={[x + 3.6, 0.01, 10.2]} s={[1.3, 0.02, 0.7]} c="#2f78c8" /><Bx p={[x + 3.6, 0.021, 10.2]} s={[1.3, 0.01, 0.12]} c="#f4f0e4" /><Bx p={[x + 3.6, 0.021, 10.0]} s={[1.3, 0.01, 0.12]} c="#e8c43a" />
  <Ball p={[x - 1.8, 0.1, 10.6]} r={0.1} c="#e8c43a" />
  <Bx p={[x - 7.0, 0.2, 5.4]} s={[0.4, 0.4, 0.4]} c="#a85a38" /><Bx p={[x - 6.5, 0.2, 5.6]} s={[0.4, 0.4, 0.4]} c="#b87848" /><Bx p={[x - 6.8, 0.6, 5.5]} s={[0.36, 0.36, 0.36]} c="#a85a38" ry={0.4} /><Cy p={[x - 6.0, 0.28, 5.0]} r={0.2} h={0.56} c="#6a4a2e" />
  {[[8.6, 6.6, 0.5], [9.4, 6.9, 0.35], [-9.5, 8.2, 0.4], [-3.0, 4.2, 0.3]].map(([a, z, k], i) => <mesh key={'rk' + i} position={[x + (a as number), (k as number) * 0.35, z as number]} scale={[1, 0.65, 0.8]} castShadow receiveShadow><dodecahedronGeometry args={[k as number, 0]} /><meshStandardMaterial color={['#7a766f', '#6a665f', '#8a867e', '#7a766f'][i]} roughness={0.9} /></mesh>)}
  <Cy p={[x - 4.0, 0.15, 3.5]} r={0.18} h={0.3} c="#d8362a" /><Cy p={[x - 4.0, 0.3, 3.5]} r={0.19} h={0.08} c="#f4f0e4" />
  <Cy p={[x + 1.6, 0.06, 11.4]} r={0.3} h={0.12} c="#d6b87a" r2={0.24} /><Cy p={[x + 1.6, 0.17, 11.4]} r={0.2} h={0.1} c="#d6b87a" r2={0.15} /><Cy p={[x + 1.6, 0.28, 11.4]} r={0.12} h={0.12} c="#d6b87a" r2={0.08} />
  <Scatter p={[x, 0, 9]} w={22} d={14} n={2400} size={0.03} cols={['#d8c8a8', '#b8a888', '#e8dcc0', '#c0a888', '#f0e4d0']} seed={11} />
  <Scatter p={[x, 0, 14]} w={22} d={4} n={900} size={0.045} cols={['#e8a090', '#f0d8c0', '#c8c0b0']} seed={13} />
  <Glow p={[x + 3, 3, 8]} c="#ffb878" i={22} d={14} />
</group>);
export const SetBefore: React.FC<P> = ({f, st}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { PBR_READY.then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null; return (<group><Street x={X0[0]} /><Kitchen x={X0[1]} /><Beach x={X0[2]} f={f} /></group>); };
export const SetAfter: React.FC<P> = () => null;
