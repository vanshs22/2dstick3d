// Blender cast export: renders one character pose per frame (props.cast = [{who, act, expr, view, dir, sit, t, cast:{era,outfit,body}}]) at the origin,
// camera on +z, and logs the cards through CharDump. tools/chardump_pack.py packs the log; the Blender skill places the card groups per shot.
//   VIDEO=25_toaster npx remotion render src/index.ts CastDump out.mp4 --frames=0-N --props=cast.json --log=verbose
import {AbsoluteFill, getInputProps, useCurrentFrame} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Character} from '../chars/rig';
import {castLook} from '../chars/charparts';
import {CharDump} from './CharDump';
export const CastDump: React.FC = () => {
  const f = useCurrentFrame(), P = getInputProps() as any, list = P.cast ?? [], e = list[Math.min(f, list.length - 1)];
  if (!e) return null;
  castLook(e.who, e.cast ?? null);
  const cam = new THREE.Vector3(0, 1.1, 6);
  const c: any = {who: e.who, p: [0, 0, 0], act: e.act ?? 'idle', expr: e.expr ?? 'neutral', view: e.view ?? 'front', dir: e.dir ?? 1, lf: e.lf ?? 20, gaze: 'cam'};
  for (const k of ['from', 'k', 'seed', 'pace', 'talk', 'talkW', 'hd', 'lean', 'sq', 'blink', 'head3q']) if (e[k] !== undefined) c[k] = e[k];   // a frame of a moving track (studio/motion.py)
  if (e.sit !== undefined) c.sit = {y: e.sit, k: 1};
  if (e.reach) c.reach = e.reach;     // {p, hand, grip}: one hand on a point of the card plane (kit_cast.reach_of)
  if (e.reach2) c.reach2 = e.reach2;   // {pA, pB, grip}: both hands
  return (
    <AbsoluteFill style={{backgroundColor: '#888'}}>
      <ThreeCanvas width={540} height={960} camera={{fov: 38, near: 0.05, far: 100, position: [cam.x, cam.y, cam.z]}}>
        <ambientLight intensity={1.2} />
        <Character c={c} f={e.f ?? Math.round((e.t ?? 0) * 30)} cam={cam} />
        <CharDump f={f} />
      </ThreeCanvas>
    </AbsoluteFill>);
};
