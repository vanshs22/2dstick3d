---
name: remotion-threejs
description: Run the same specification in the Remotion and three.js kit with exported GLB assets. Use for the browser engine.
---

# Remotion threejs

Camera numbers are converted, not re-invented: x, z, minus y, and lens to vertical field of view.

Code: `tools/spec_to_kit.py`, `scenes/export_assets.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Export assets with `scenes/export_assets.py`.
2. Convert the cameras with `spec_to_kit.py`.
3. Render one still per shot and compare it with the Blender still.
4. Keep characters as kit cards in both engines.

## Example

Input:

```
python3 tools/spec_to_kit.py ../../film/otis_1854 out/takes_spec.ts --shots shot_001
```

Output: a `takes_spec.ts` the kit imports.

## Known failures and the fix

- A camera end is lost: the converter reads `camera_end`.
- Materials look flat: image textures must be baked into the GLB.

## Quality standard

- Subject position differs by less than 3 % of the frame.

## Test

```
python3 tests/test_engines.py
```
