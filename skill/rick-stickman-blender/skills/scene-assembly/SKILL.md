---
name: scene-assembly
description: Compile story, cast, places, machines and cameras into one checked specification and render its stills. Use to go from script to storyboard.
---

# Scene assembly

One specification in `film/<id>` feeds both engines.

Code: `studio/studio.py`, `studio/film_spec.py`, `tools/scene_templates.py`, `studio/sheets.py`, `studio/package.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Write the film module: story, staging, cameras. No geometry in it.
2. `studio.py build`, then `check`. Fix errors before rendering.
3. `studio.py cast` to draw the poses.
4. Draw the stills with `../rick-stickman-3d/film3d/film.sh`.
5. `studio/sheets.py package` for the contact sheet and every plan. Stop there until it is approved.

## Example

Input:

```
python3 studio/studio.py build film_spec/otis_1854/make_story.py
```

Output: 16 JSON files, scene specs per location, one still per shot.

## Known failures and the fix

- A machine must change between shots: use `assets` on the shot, not on the location.
- Blender crashes on exit after all images are written: check the files, not only the exit code.

## Quality standard

- No scene-specific fix inside a film module.
- Zero errors in `check`.

## Test

```
python3 studio/studio.py check ../../film/otis_1854
```
