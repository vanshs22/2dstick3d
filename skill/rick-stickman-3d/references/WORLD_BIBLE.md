# World bible: the set comes from world.json

> `K` = `experimental/mromi_style/kit`, `SK` = `skill/rick-stickman-3d`; `K/tools` and `SK/tools` are different folders.

Every place of a story is written once, in `plan/world.json` (fields: PLAN_FILES.md, "world.json"). The video's set draws it
with `<World>` (`src/engine/set/world.tsx` in the kit). The same object is in the same place from every angle and in every shot,
because nothing in the set reads the shot or the camera.

## Use

```tsx
// set.tsx
// @ts-ignore json import
import WORLD from './plan/world.json';
import {World, worldModels, type WorldPlan} from '../../engine/set/world';
const W = WORLD as unknown as WorldPlan;
const MODELS_READY = loadModels(worldModels(W));   // every model the plan uses
// in SetBefore: <World plan={W} place="camp" f={f} />  (omit place to draw every place at its origin)
```

The story's `set.tsx` is `<World>` plus only its animated extras (foot grass, flames, rain, moving water). A static prop never
goes in set code: add it to world.json.

## Real size (SCALE)

- A model with no `h` is drawn at its real height: `PH_H[model] * RS`. `PH_H` is measured from each model's mesh by
  `K/tools/ph_dims.py` (Poly Haven glTFs are in metres). The Poly Haven API dimensions were wrong for some assets: grass_medium_01
  said 1.18 m for a 0.34 m mesh, flower_gazania 0.40 m for 0.17 m.
- `h` is in real metres. More than 10 % off the real size needs a `why`.
- `plan_lint.mjs --kit <kit>` fails `scale` when a used model's `PH_H` no longer matches its mesh, or its files are incomplete.
  Re-run `python3 K/tools/ph_dims.py` in the kit after adding models.

## Continuity

`plan_lint.mjs` fails `continuity` when the video's `set.tsx` imports the camera, the takes or the timeline, or names `shotAt`,
`camAt`, `SHOT_REAL`, `SHOT_START` or `TAKES`. Something that must change during the story (a lamp lit, a door opened) is an
animated extra driven by the frame `f` and the acting plan, never by which shot is on screen.

Example: `src/videos/12_lookbook/plan/world.json` (four places, 172 objects) and its `set.tsx`.
