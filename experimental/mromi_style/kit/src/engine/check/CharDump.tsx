// Blender export: logs every character card (part key + world matrix) per frame and each part texture once, as console lines the
// tools/chardump.sh script collects. Only active with --props='{"chardump":true}'. Plain observer: it changes nothing in the scene.
import {useLayoutEffect} from 'react';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import {getInputProps} from 'remotion';
import {partCache} from '../chars/charparts';
import {secCache} from '../chars/secondary';
const SENT = new Set<string>();
const vis = (o: THREE.Object3D) => { for (let q: THREE.Object3D | null = o; q; q = q.parent) if (!q.visible) return false; return true; };
export const CharDump: React.FC<{f: number}> = ({f}) => {
  const {scene} = useThree();
  useLayoutEffect(() => {
    if (!(getInputProps() as any).chardump) return;
    scene.updateMatrixWorld(true);
    const rows: any[] = [];
    scene.traverse((o) => {
      const pk = (o as any).userData?.pk; if (!pk || !vis(o)) return;
      rows.push([o.uuid.slice(0, 8), pk, Array.from(o.matrixWorld.elements, (v) => Math.round(v * 1e5) / 1e5)]);
      const base = pk.replace('#far', '');
      if (!SENT.has(base)) { const t = partCache.get(base) ?? secCache.get(base); if (t) { SENT.add(base); const c = (t.tex as any).image as HTMLCanvasElement; console.log('CHT ' + JSON.stringify([base, t.w, t.h, c.toDataURL('image/png')])); } }
    });
    console.log('CHD ' + JSON.stringify([f, rows]));
  });
  return null;
};
