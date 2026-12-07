// Office set from R3F primitives (reference: green brick wall + clock, blue carpet, white desks with red fronts, window wall).
import React from 'react';
import * as THREE from 'three';
import type {Tod} from '../../engine/look/look';
import type {Stage} from './stage';
export const AUDIO: {voice: string | null; bed: string | null} = {voice: null, bed: null};
export const useSetData = () => null as any;
type P = {d: any; f: number; st: Stage; cam: THREE.Vector3; vel: (THREE.Vector3 | null)[]; tod: Tod};
const Bx = ({p, s, c}: {p: [number, number, number]; s: [number, number, number]; c: string}) => <mesh position={p} castShadow receiveShadow><boxGeometry args={s} /><meshStandardMaterial color={c} roughness={0.9} /></mesh>;
const brick = (() => { const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d')!; g.fillStyle = '#55c28e'; g.fillRect(0, 0, 512, 512); g.strokeStyle = '#2f8f64'; g.lineWidth = 4;
  for (let y = 0; y < 8; y++) { g.beginPath(); g.moveTo(0, y * 64); g.lineTo(512, y * 64); g.stroke(); for (let x = (y % 2) * 32; x < 512; x += 64) { g.beginPath(); g.moveTo(x, y * 64); g.lineTo(x, y * 64 + 64); g.stroke(); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 1); t.colorSpace = THREE.SRGBColorSpace; return t; })();
export const SetBefore: React.FC<P> = () => {
  const Z = 8; const desks: JSX.Element[] = [];
  for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) { const x = -2 + c * 2.4, z = Z - 1 - r * 3; desks.push(<group key={r + '_' + c}><Bx p={[x, 0.78, z]} s={[1.8, 0.07, 0.9]} c="#e6eaf2" /><Bx p={[x, 0.37, z + 0.42]} s={[1.8, 0.74, 0.06]} c="#d83a2a" /><Bx p={[x, 1.0, z - 0.15]} s={[0.5, 0.36, 0.05]} c="#26346a" /></group>); }
  return (<group>
    <Bx p={[0, -0.1, Z]} s={[30, 0.2, 30]} c="#2347d8" />
    <mesh position={[-9, 1.55, Z]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[30, 3.1]} /><meshStandardMaterial map={brick} roughness={0.9} /></mesh>
    <Bx p={[0, 1.55, Z - 10]} s={[30, 3.1, 0.2]} c="#6a9ae0" /><Bx p={[0, 1.55, Z + 24]} s={[30, 3.1, 0.2]} c="#e8eef8" />
    <mesh position={[-8.85, 2.3, Z + 1.2]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.3, 0.3, 0.05, 28]} /><meshStandardMaterial color="#f4f0e8" /></mesh>
    {desks}
    <Bx p={[-7.4, 0.78, Z + 2.4]} s={[1.8, 0.07, 0.9]} c="#cfd6e4" /><Bx p={[-7.4, 0.37, Z + 2.82]} s={[1.8, 0.74, 0.06]} c="#aab4cc" />
    <pointLight position={[4.6, 2.6, Z + 5.4]} intensity={20} distance={9} decay={1.4} color="#ffe0a0" />
  </group>);
};
export const SetAfter: React.FC<P> = () => null;
