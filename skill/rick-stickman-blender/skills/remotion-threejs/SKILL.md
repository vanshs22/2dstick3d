---
name: remotion-threejs
description: Render a film specification with the three.js renderer film3d (stills or video) from models exported by bpy. This is the default picture engine; no Blender render is needed.
---

# Remotion threejs

bpy builds the models and writes GLB files. `film3d` lights and draws them. Remotion only draws the people.

Code: `../rick-stickman-3d/film3d/` (`film.sh`, `gate.py`, `bake.py`, `relief.py`, `film.js`, `render.mjs`), `scenes/export_shots.py`, `studio/sheets.py`, `tools/spec_to_kit.py` (older kit route), `scenes/export_assets.py`. Run commands from `skill/rick-stickman-blender`. `film3d/setup.sh` makes the Pythons it needs on the first run.

## Procedure

1. Write the film without coordinates (`references/WRITE_A_FILM.md`) and run `film.sh`. It stages the people, chooses the cameras, builds the story, draws the cast, exports the models, runs the realism gate, bakes the light and draws one still per shot.
2. The stage that fails stops the run and is named. Fix the builder it points to, then run again.
3. Open every still at full size. Write each fault with the builder that made it.
4. Fix builders, exporter or renderer. A film module holds only the story, who does what, and the size of each shot.
5. After approval: `node render.mjs <export> --video`.

What makes the picture look real, and where it lives:

- Bounced light and soft contact shadow: `bake.py` traces rays per vertex and splits large faces first.
- Sun with a soft edge, lens blur and edge smoothing: `film.js` draws N samples per still and averages them.
- Glass that mirrors the room: `film.js` photographs the set from between the eye and the subject.
- Clothes with folds, thickness and rim light: `relief.py` makes a height field from each drawn figure.
- A light meter per shot opens a dark picture up to 2.4 times. A place with `light='night'` is left dark: `film.js`, `meter`.
- Air between near and far, wear on metal, leaves that let light through: `film.js`.
- Wood grain along each board, and no two boards the same: `export_shots.py`, `box_uv`.

## Example

Input:

```
bash ../rick-stickman-3d/film3d/film.sh film_spec/mould_1928/story.py /tmp/mould
```

Output: `/tmp/mould/x/st/shot_001.png` and so on, `/tmp/mould/x/realism.json`.

## Known failures and the fix

- Glass looks like grey card: give the material the glass kind, not a see-through colour. The gate reports it.
- Changed lamps or rays have no effect: `bake.py` reuses newer `.lit.glb` files. Delete them in the export folder.
- Shot with a low score in the `directed` lines: give another size, spot or angle. Never type a camera position.
- Ghost edges in blurred parts: raise `--n`. 24 is enough for a still.
- The cast dump hangs: `studio.py cast` starts a silent part again after 75 seconds.

## Quality standard

- The gate reports no FAIL.
- Every still was opened, and no fault that a viewer would name is left.

## Test

```
python3 tests/test_film3d.py
```
