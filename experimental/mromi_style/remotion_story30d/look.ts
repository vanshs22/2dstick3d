import type {Tod} from '../../engine/look/look';
// golden light only for the last shot ("thirty years later"); everything else day-lit interiors
export const TOD: [number, Tod][] = [[0, 'day'], [26.1, 'golden']];
export const INTERIOR = {shots: [] as string[], centre: [0, 8] as [number, number], pool: [0, 0, 0] as [number, number, number],
  lamp: [0, 2.3, 0] as [number, number, number], lampPt: [0, 2.25, 0] as [number, number, number], cool: [0, 2.2, 0] as [number, number, number], warm: [0, 2.7, 0] as [number, number, number]};
// night grade for the tower / left-behind / corridor shots (old-clock frames; 30 fps)
export const MOOD = (f: number) => { const t = f / 30; return t >= 13.8 && t < 21.4 ? 1 : t >= 21.4 && t < 26.1 ? 0.45 : 0; };
// per-scene light kinds (engine/look/scene.ts); the audio script reads the same scenes.json for the room-tone bed
// @ts-ignore json import
import scenesJson from './scenes.json';
export const SCENES = scenesJson as [number, string][];
