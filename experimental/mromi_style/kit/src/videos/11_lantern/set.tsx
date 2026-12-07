// "The Lantern" set: forest camp at dusk, rendered from place.ts (the same table the gates read).
import React, {useState, useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
import {lanternHeld, lanternLit} from './stage';
import {FD} from './formaData';
import {registerForma, PBR_READY, Pl, Bx, Cy, Scatter, FG, Glow, Mdl, loadModels, setWind, FootGrass} from '../../engine/set/kit';
import {charPts} from '../../engine/camera/camera';
import {getInputProps} from 'remotion';
import {cardScreenSlide, slidePoint, setLocalLights} from '../../engine/chars/rig';
import {ITEMS, X, TREES, LANTERN_REST, LANTERN_H} from './place';
export const MODELS_READY = loadModels(['island_tree_01', 'island_tree_02', 'tree_small_02', 'pine_sapling_small', 'shrub_01', 'rock_moss_set_01', 'tree_stump_01', 'stone_fire_pit', 'wooden_crate_02', 'Lantern_01']);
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
  setLocalLights(lit > 0 ? [{p: [q.x, q.y + 0.1, q.z], c: '#ffb860', i: 0.42 * lit * fl, r: 2.6}] : []);   // the lamp lights the cards too
  return (<group>
    <Mdl src="Lantern_01" p={[q.x, q.y, q.z]} h={LANTERN_H} />
    {lit > 0 && <mesh position={[q.x, q.y + 0.085, q.z]} scale={lit}><sphereGeometry args={[0.035, 12, 8]} /><meshBasicMaterial color={new THREE.Color('#ffd27a').multiplyScalar(4)} toneMapped={false} /></mesh>}
    {lit > 0 && <pointLight position={[q.x, q.y + 0.1, q.z]} intensity={22 * lit * fl} distance={8} decay={1.3} color="#ffb85a" castShadow={false} />}
  </group>);
};
/** far forest wall behind the camp: three staggered rows, varied model and height so the rows do not read as one stamped tree */
const FAR: [number, number, number, number][] = Array.from({length: 36}, (_, i) => [X - 22 + (i % 12) * 3.7 + Math.floor(i / 12) * 1.2, -6 - Math.floor(i / 12) * 4.5 - (i % 3) * 0.7, i % 7 === 3 ? 2 : (i * 5) % 2, i % 7 === 3 ? 5 + (i % 3) : 8 + ((i * 7) % 6)]);
/** one shade pool per tree crown (grass darkens under it) */
const POOLS: [number, number, number][] = [...TREES.filter((t) => t[2] < 2).map(([a, z, , h]) => [X + a, 3 + z, h * 0.42] as [number, number, number]), ...FAR.map(([fx, fz, , fh]) => [fx, fz, fh * 0.42] as [number, number, number])];
/** grass density multiplier (A/B render cost with --props='{"grass":0.4}') */
const GK = (() => { try { const v = (getInputProps() as any)?.grass; return v === undefined ? 1 : +v; } catch { return 1; } })();
const I = (k: string, extra: Partial<{wind: number}> = {}) => { const v = ITEMS[k]; return <Mdl key={k} src={v.src} p={v.p} h={v.h} ry={v.ry ?? 0} wind={extra.wind ?? 0} shade={0.5} />; };
export const Camp = ({f}: {f: number}) => { setWind(f); const x = X; return (<group>
  {/* ground reaches the haze: a 70 m plane showed its edge as a hard horizon line */}
  <Pl p={[x, -0.01, 8]} rx={-Math.PI / 2} s={[600, 600]} c="#46682f" />
  {/* grass carpet: dense near the action, sparse further out; feet, stumps and tree bases stand IN it */}
  <Scatter p={[x - 0.5, 0, 10]} w={14} d={16} n={Math.round(160000 * GK)} size={0.12} cols={['#4e7a36', '#5f8a3c', '#3f6a30', '#6f9444', '#55803a']} kind="grass" seed={21} shade={POOLS} />
  <Scatter p={[x, 0, 12]} w={40} d={30} n={Math.round(110000 * GK)} size={0.15} cols={['#4e7a36', '#5f8a3c', '#3f6a30', '#6f9444', '#55803a']} kind="grass" seed={22} shade={POOLS} />
  <Scatter p={[x, 0, 9]} w={16} d={10} n={220} size={0.03} cols={['#6a665f', '#7a766f', '#5a564f']} seed={23} />
  {TREES.map(([a, z, k, h], i) => <Mdl key={'t' + i} src={['island_tree_01', 'island_tree_02', 'pine_sapling_small'][k]} p={[x + a, k < 2 ? -0.2 : 0, 3 + z]} h={h} ry={i * 1.3} wind={0.03} shade={0.85} />   /* island trees: sink the pale root plate */)}
  {Object.keys(ITEMS).map((k) => I(k))}
  {[[-3, 6], [5, 6.5], [-8, 7.5], [8, 8]].map(([a, z], j) => <Mdl key={'sb' + j} src="shrub_01" p={[x + a, 0, z]} h={0.5} ry={j} wind={0.06} />)}
  {/* far forest wall behind the camp (az 0 = camera at +z looking -z). A 9:16 frame is narrow: at 20 m it spans only ~10 m, so one
      sparse row leaves an open horizon gap. Three staggered rows, 2.5 m apart in x, close it. */}
  {FAR.map(([fx, fz, k, fh], i) => <Mdl key={'ft' + i} src={['island_tree_01', 'island_tree_02', 'tree_small_02'][k]} p={[fx, -0.2, fz]} h={fh} shade={0.85} ry={i * 2.1} wind={0.02} />)}
  {/* forest edge: undergrowth between the lawn and the trunks, so the tree line grows out of the ground instead of standing on a lawn */}
  {FAR.filter((_, i) => i < 12).map(([fx, fz], j) => <Mdl key={'ue' + j} src={j % 3 === 2 ? 'pine_sapling_small' : 'shrub_01'} p={[fx + 1.6, 0, fz + 2.2]} h={j % 3 === 2 ? 2.2 : 0.8 + (j % 2) * 0.4} ry={j * 1.7} wind={0.06} shade={0.6} />)}
  {/* cold fire: charred logs, no flame */}
  <Cy p={[ITEMS.fire.p[0], 0.07, ITEMS.fire.p[2]]} r={0.05} h={0.6} c="#2a1e16" rz={1.2} /><Cy p={[ITEMS.fire.p[0], 0.09, ITEMS.fire.p[2]]} r={0.05} h={0.6} c="#30221a" rz={-0.5} />
  <FG src="barrel__0857c873" p={[x + 4.4, 0, 8.4]} h={0.7} />
</group>); };
export const SetBefore: React.FC<P> = ({f, st, cam, vel}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null;
  return (<group><Camp f={f} /><Lantern f={f} st={st} cam={cam} vel={vel} /><FootGrass people={st.people} cam={cam} slide={(i) => cardScreenSlide(st.people[i], cam)} cols={['#4e7a36', '#5f8a3c', '#3f6a30', '#6f9444', '#55803a']} /></group>); };
export const SetAfter: React.FC<P> = () => null;
