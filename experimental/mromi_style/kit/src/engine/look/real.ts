// REAL LOOK switch, fixed for the whole video: true when the story's first scene kind sets real (see SceneKind.real).
// Read at module load by the kit (texture build) and the renderer (post chain), so it can never change between shots.
import {SCENE_KINDS} from './scene';
import * as SLOOK from '@story/look';
const S0 = ((SLOOK as any).SCENES as [number, string][] | undefined)?.[0]?.[1];
export const REAL = !!(S0 && SCENE_KINDS[S0]?.real);
