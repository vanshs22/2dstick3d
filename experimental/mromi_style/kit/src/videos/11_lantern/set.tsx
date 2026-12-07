// "The Lantern" set: forest camp at dusk, rendered from place.ts (the same table the gates read).
import React, {useState, useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
import {lanternHeld, lanternLit} from './stage';
import {FD} from './formaData';
import {registerForma, PBR_READY, Pl, Bx, Cy, Scatter, FG, Glow, Mdl, loadModels, setWind} from '../../engine/set/kit';
import {charPts} from '../../engine/camera/camera';
import {cardScreenSlide, slidePoint} from '../../engine/chars/rig';
import {ITEMS, X, TREES, LANTERN_REST, LANTERN_H} from './place';
const MODELS_READY = loadModels(['island_tree_01', 'island_tree_02', 'pine_sapling_small', 'shrub_01', 'rock_moss_set_01', 'tree_stump_01', 'stone_fire_pit', 'wooden_crate_02', 'Lantern_01']);
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};

/** the lantern: on the crate, then exactly at Mira's left hand (same charPts the REACH IK and the CONTACT gate use) */
export const lanternPos = (f: number, st: Stage, cam: THREE.Vector3, vel: (THREE.Vector3 | null)[]): THREE.Vector3 => {
  if (!lanternHeld(f)) return new THREE.Vector3(...LANTERN_REST);
  const i = st.people.findIndex((p) => p.who === 'woman'), h = slidePoint(charPts(st.people[i], f, cam, vel[i]).handL, cam, cardScreenSlide(st.people[i], cam));   // same slide as the seated card
  const toCam = cam.clone().sub(h).setY(0).normalize().multiplyScalar(0.06);           // just in front of the card plane
  return h.clone().add(toCam).add(new THREE.Vector3(0, -(LANTERN_H - 0.02), 0));
};
const Lantern = ({f, st, cam, vel}: {f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]}) => {
  const q = lanternPos(f, st, cam, vel), lit = lanternLit(f / 30), fl = 0.92 + 0.08 * Math.sin(f * 0.8) * Math.sin(f * 0.31 + 1);
  return (<group>
    <Mdl src="Lantern_01" p={[q.x, q.y, q.z]} h={LANTERN_H} />
    {lit > 0 && <mesh position={[q.x, q.y + 0.085, q.z]} scale={lit}><sphereGeometry args={[0.035, 12, 8]} /><meshBasicMaterial color={new THREE.Color('#ffd27a').multiplyScalar(4)} toneMapped={false} /></mesh>}
    {lit > 0 && <pointLight position={[q.x, q.y + 0.1, q.z]} intensity={22 * lit * fl} distance={8} decay={1.3} color="#ffb85a" castShadow={false} />}
  </group>);
};
const I = (k: string, extra: Partial<{wind: number}> = {}) => { const v = ITEMS[k]; return <Mdl key={k} src={v.src} p={v.p} h={v.h} ry={v.ry ?? 0} wind={extra.wind ?? 0} />; };
const Camp = ({f}: {f: number}) => { setWind(f); const x = X; return (<group>
  <Pl p={[x, -0.01, 8]} rx={-Math.PI / 2} s={[70, 40]} c="#34502c" />
  <Scatter p={[x, 0, 9]} w={26} d={18} n={26000} size={0.02} cols={['#3f7a34', '#58963f', '#2e6a34', '#6aa84a', '#4a8a3a']} kind="blade" seed={21} />
  <Scatter p={[x, 0, 9]} w={20} d={12} n={1200} size={0.03} cols={['#6a665f', '#7a766f', '#5a564f']} seed={23} />
  {TREES.map(([a, z, k, h], i) => <Mdl key={'t' + i} src={['island_tree_01', 'island_tree_02', 'pine_sapling_small'][k]} p={[x + a, 0, 3 + z]} h={h} ry={i * 1.3} wind={0.03} />)}
  {Object.keys(ITEMS).map((k) => I(k))}
  {[[-3, 6], [5, 6.5], [-8, 7.5], [8, 8]].map(([a, z], j) => <Mdl key={'sb' + j} src="shrub_01" p={[x + a, 0, z]} h={0.5} ry={j} wind={0.06} />)}
  {/* far forest wall instead of flat hill domes: a second ring of trees, hazed by fog */}
  {Array.from({length: 16}, (_, i) => <Mdl key={'ft' + i} src={['island_tree_01', 'island_tree_02'][i % 2]} p={[x - 30 + i * 4 + (i % 3), 0, -1 - (i % 4) * 1.5]} h={9 + (i % 5)} ry={i * 2.1} wind={0.02} />)}
  {/* cold fire: charred logs, no flame */}
  <Cy p={[ITEMS.fire.p[0], 0.07, ITEMS.fire.p[2]]} r={0.05} h={0.6} c="#2a1e16" rz={1.2} /><Cy p={[ITEMS.fire.p[0], 0.09, ITEMS.fire.p[2]]} r={0.05} h={0.6} c="#30221a" rz={-0.5} />
  <FG src="barrel__0857c873" p={[x + 4.4, 0, 8.4]} h={0.7} />
</group>); };
export const SetBefore: React.FC<P> = ({f, st, cam, vel}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null;
  return (<group><Camp f={f} /><Lantern f={f} st={st} cam={cam} vel={vel} /></group>); };
export const SetAfter: React.FC<P> = () => null;
