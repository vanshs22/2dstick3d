// Lookbook (REAL look): four places from the world bible plan/world.json (engine/set/world.tsx), built only from real CC0 assets at their REAL size - Poly Haven models (tools/ph_dims.py
// heights), Poly Haven photo textures, the day HDRI, an assembled facade-kit building, a reflective sea. One place is mounted
// at a time at the origin (the shadow camera covers x +-40, z 2..16 around the subject).
import React, {useState, useEffect} from 'react';
import * as THREE from 'three';
import {useThree} from '@react-three/fiber';
import type {Tod} from '../../engine/look/look';
import {type Stage, placeAt} from './stage';
import {FD} from './formaData';
import {registerForma, PBR_READY, loadModels, setWind, FootGrass} from '../../engine/set/kit';
import {World, worldModels, type WorldPlan} from '../../engine/set/world';
// @ts-ignore json import
import WORLD from './plan/world.json';
import {cardScreenSlide} from '../../engine/chars/rig';
const W = WORLD as unknown as WorldPlan;
const MODELS_READY = loadModels(worldModels(W));
registerForma(FD);
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const GRASS = ['#4e7a36', '#5f8a3c', '#3f6a30', '#6f9444', '#55803a'];
const PLACES = ['camp', 'desert', 'harbour', 'street'];   // placeAt(f) order
export const SetBefore: React.FC<P> = ({f, st, cam}) => { const [ok, setOk] = useState(false); const {advance} = useThree(); useEffect(() => { Promise.all([PBR_READY, MODELS_READY]).then(() => { setOk(true); setTimeout(() => advance(performance.now() / 1000, true), 300); }); }, []); if (!ok) return null;
  setWind(f); const k = placeAt(f);
  return (<group>
    <World plan={W} place={PLACES[k]} f={f} />
    {k === 0 && <FootGrass people={st.people} cam={cam} slide={(i) => cardScreenSlide(st.people[i], cam)} cols={GRASS} />}
  </group>); };
export const SetAfter: React.FC<P> = () => null;
