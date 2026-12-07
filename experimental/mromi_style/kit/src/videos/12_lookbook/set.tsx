// Lookbook (REAL look): four places built only from real CC0 assets at their REAL size - Poly Haven models (tools/ph_dims.py
// heights), Poly Haven photo textures, the day HDRI, an assembled facade-kit building, a reflective sea. One place is mounted
// at a time at the origin (the shadow camera covers x +-40, z 2..16 around the subject).
import React, {useState, useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {Tod} from '../../engine/look/look';
import {type Stage, placeAt} from './stage';
import {FD} from './formaData';
import {registerForma, PBR_READY, Pl, Bx, Scatter, Mdl, loadModels, setWind, FootGrass, Building, SeaReal} from '../../engine/set/kit';
import {cardScreenSlide} from '../../engine/chars/rig';
const MODELS_READY = loadModels(['island_tree_01', 'island_tree_02', 'island_tree_03', 'tree_stump_01', 'stone_fire_pit', 'wooden_crate_02', 'Lantern_01', 'rock_moss_set_01', 'shrub_01', 'fern_02', 'grass_medium_01',
  'quiver_tree_01', 'quiver_tree_02', 'namaqualand_cliff_02', 'namaqualand_boulder_03', 'namaqualand_boulder_04', 'namaqualand_rocks_01', 'othonna_cerarioides', 'wild_rooibos_bush', 'searsia_lucida', 'flower_gazania',
  'modular_wooden_pier', 'coastal_cliff_01', 'coast_land_rocks_02', 'wooden_barrels_01', 'wooden_crate_01', 'wooden_lantern_01', 'ship_pinnace', 'cannon_01',
  'modular_urban_apartments_facade', 'modular_factory_facade', 'street_lamp_01', 'utility_box_02', 'modular_street_seating', 'fire_hydrant', 'metal_trash_can', 'covered_car', 'water_manhole_cover']);
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
type M = [string, number, number, number?, number?];   // model, x, z, yaw, y (height = real size)
const put = (ms: M[], sh = 0.5, wind = 0) => ms.map(([s, x, z, ry, y], i) => <Mdl key={s + i} src={s} p={[x, y ?? 0, z]} ry={ry ?? i * 1.7} shade={sh} wind={wind} />);
const GRASS = ['#4e7a36', '#5f8a3c', '#3f6a30', '#6f9444', '#55803a'], DRY = ['#a89060', '#94804e', '#b8a06a', '#857244'];
const ring = (n: number, x0: number, x1: number, z0: number, dz: number, src: string[], seed = 1): M[] =>
  Array.from({length: n}, (_, i) => [src[(i * 7 + seed) % src.length], x0 + (x1 - x0) * (i + 0.5 * ((i * 13 + seed) % 3) / 3) / n, z0 - ((i * 5 + seed) % 4) * dz, i * 2.3 + seed]);

/** camp in a grove: forest-floor ground, grass, island trees at their real 3.4-5 m, a cold fire, two stumps, a crate and lantern */
const Camp = () => (<group>
  <Pl p={[0, -0.01, 0]} rx={-Math.PI / 2} s={[2000, 2000]} pbr={['meadow', 1.2]} />
  <Pl p={[0.2, -0.005, 8.1]} rx={-Math.PI / 2} s={[4.2, 3.2]} pbr={['forest', 1.2]} />
  <Scatter p={[0, 0, 9]} w={26} d={22} n={260000} size={0.09} cols={GRASS} kind="grass" seed={21} />
  {put(ring(16, -14, 14, 4.5, 1.2, ['grass_medium_01'], 2).concat(ring(10, -12, 12, 11.5, 0.8, ['grass_medium_01'], 5)), 0.3, 0.05)}
  {put([['stone_fire_pit', 0.4, 7.9], ['tree_stump_01', -0.9, 8.6, 0.3], ['tree_stump_01', 3.4, 7.6, 2], ['wooden_crate_02', -1.6, 8.3, 0.1], ['rock_moss_set_01', -5, 5.5, 0.4], ['rock_moss_set_01', 6, 4, 2.2]], 0.5)}
  <Mdl src="Lantern_01" p={[-1.45, 0.28, 8.3]} />
  {put([['island_tree_01', -3.5, 4.5, 0.3], ['island_tree_02', 2.5, 3.5, 2.1], ['island_tree_03', 6.5, 5.5, 1], ['island_tree_01', -8, 2, 4], ...ring(16, -20, 20, 1, 2.2, ['island_tree_01', 'island_tree_02', 'island_tree_03']), ...ring(22, -36, 36, -6, 2.5, ['island_tree_01', 'island_tree_02', 'island_tree_03'], 3), ...ring(30, -60, 60, -16, 3, ['island_tree_01', 'island_tree_02'], 5)], 0.8, 0.02)}
  {put([['shrub_01', -2.6, 6.6], ['shrub_01', 4.6, 6.2], ['fern_02', 1.2, 6.4], ['fern_02', -4.2, 7.4], ['shrub_01', 8, 7]], 0.5, 0.06)}
</group>);
/** Karoo: dry rocky ground, quiver trees at their real 1.5-2.7 m, granite boulders, a granite kopje behind, succulents and daisies */
const Desert = () => (<group>
  <Pl p={[0, -0.01, 0]} rx={-Math.PI / 2} s={[2000, 2000]} pbr={['karoo', 1.6, '#cbbcae']} />
  <Scatter p={[0, 0, 9]} w={26} d={20} n={9000} size={0.06} cols={DRY} kind="grass" seed={31} />
  {put([['namaqualand_cliff_02', -4, -6, 0.3], ['namaqualand_cliff_02', 14, -14, 2.4], ['namaqualand_cliff_02', -26, -22, 1.2]], 0.6)}
  {put([['quiver_tree_01', -3, 5.5], ['quiver_tree_02', 4.6, 4.8], ['quiver_tree_01', 7.5, 2], ['quiver_tree_02', -7, 3], ['quiver_tree_01', 1, 0.5]], 0.6)}
  {put([['namaqualand_boulder_04', -5.5, 7, 0.4], ['namaqualand_boulder_03', 6.2, 6.6], ['namaqualand_boulder_04', 10, 4, 2], ['namaqualand_rocks_01', 0.2, 6.4, 0.2], ['namaqualand_rocks_01', -2.6, 9.6, 1.4]], 0.5)}
  {put([['othonna_cerarioides', 3.6, 7.2], ['wild_rooibos_bush', -1.8, 7], ['searsia_lucida', -8, 5.5], ['wild_rooibos_bush', 5.2, 9.2, 2], ['othonna_cerarioides', -4, 9.8, 1]], 0.5, 0.04)}
  {put([['flower_gazania', 0.6, 9.9], ['flower_gazania', 3.6, 10.2, 1], ['flower_gazania', -1.4, 8.6, 2]], 0.3)}
</group>);
/** harbour: a sand beach, a timber pier on piles into a reflecting sea, a pinnace at anchor, a headland, barrels and a crate */
const Harbour = ({f}: {f: number}) => (<group>
  <Pl p={[0, 0, 14]} rx={-Math.PI / 2} s={[300, 28]} pbr={['beach', 2]} />
  <Pl p={[0, 0.002, 1.2]} rx={-Math.PI / 2} s={[300, 2.4]} pbr={['beach', 2, '#8c7e68']} />
  <SeaReal z0={0.05} f={f} />
  {put([['modular_wooden_pier', -4.5, -6, 0, -1.25], ['ship_pinnace', 12, -42, Math.PI / 2.4, -1], ['coastal_cliff_01', -45, -30, 0.6, -1], ['coast_land_rocks_02', 9, 1.2, 0.4, -0.2], ['coast_land_rocks_02', -12, 0.8, 2.6, -0.2]], 0.5)}
  {put([['wooden_barrels_01', -2.4, 7.2, 0.3], ['wooden_crate_01', 4.4, 7.6, 0.2], ['cannon_01', 6.4, 6, -0.6]], 0.5)}
  <Mdl src="wooden_lantern_01" p={[4.4, 0.21, 7.6]} />
</group>);
/** street: two assembled buildings and a factory on a pavement with a real kerb, lamps, hydrant, bin, bench; a car on the road */
const Street = () => (<group>
  <Pl p={[0, -0.09, 0]} rx={-Math.PI / 2} s={[2000, 2000]} pbr={['road', 3]} />
  <Pl p={[0, 0, 6.5]} rx={-Math.PI / 2} s={[80, 8]} pbr={['curb', 1.5]} />
  <Bx p={[0, -0.045, 10.5]} s={[80, 0.09, 0.16]} c="#b8b2a8" />
  {[...Array(8)].map((_, i) => <Pl key={i} p={[-24 + i * 7, -0.085, 16]} rx={-Math.PI / 2} s={[3, 0.09]} c="#e8e4d8" />)}
  <Building kit="modular_urban_apartments_facade" p={[0, 0, 2.5]} floors={4} ground={['door_centered_large', 'window_centered_large', 'window_centered_double', 'door_centered_small', 'window_centered_large']} upper={['window_centered_large', 'window_centered_double', 'window_centered_small']} />
  <Building kit="modular_factory_facade" p={[8.1, 0, 2.5]} floors={3} ground={['door_garage_door', 'door_recessed_large', 'window_centered_medium']} upper={['window_tall_large', 'window_tall_small']} />
  <Building kit="modular_urban_apartments_facade" p={[-8.1, 0, 2.5]} floors={5} ground={['window_centered_large', 'door_centered_large', 'window_centered_large', 'window_centered_double']} upper={['window_centered_small', 'window_centered_large']} />
  <Building kit="modular_factory_facade" p={[-15.3, 0, 2.5]} floors={4} ground={['window_centered_double', 'door_garage_door', 'window_centered_large']} upper={['window_centered_large', 'window_centered_medium']} />
  <Building kit="modular_urban_apartments_facade" p={[15.3, 0, 2.5]} floors={4} ground={['door_centered_small', 'window_centered_large', 'window_centered_large', 'door_centered_large']} upper={['window_centered_double', 'window_centered_large']} />
  {put([['street_lamp_01', -2.2, 10, 0], ['street_lamp_01', 7.2, 10, 0], ['fire_hydrant', 4.6, 9.9, 0], ['metal_trash_can', -3.8, 9.6, 0], ['utility_box_02', 8.6, 3.4, 0], ['modular_street_seating', 3.6, 3.6, 0]], 0.5)}
  {put([['covered_car', -5.6, 13.2, Math.PI / 2, -0.09], ['water_manhole_cover', 2, 14, 0, -0.085]], 0.5)}
</group>);
export const SetBefore: React.FC<P> = ({f, st, cam}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null;
  setWind(f); const k = placeAt(f);
  return (<group>
    {k === 0 && <Camp />}{k === 1 && <Desert />}{k === 2 && <Harbour f={f} />}{k === 3 && <Street />}
    {k === 0 && <FootGrass people={st.people} cam={cam} slide={(i) => cardScreenSlide(st.people[i], cam)} cols={GRASS} />}
  </group>); };
export const SetAfter: React.FC<P> = () => null;
