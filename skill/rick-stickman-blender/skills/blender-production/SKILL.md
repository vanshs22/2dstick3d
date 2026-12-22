---
name: blender-production
description: Render stills or frames with Blender in a reproducible way on this machine. Use for final-look images.
---

# Blender production

Blender builds the scene from the specification. No hand-made .blend files.

Code: `tools/sbl.py`, `tools/bcompat.py`, `scenes/validate_scenes.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Use bpy 4.2. Version differences live in `tools/bcompat.py`.
2. Look at 270x480 with 8 samples first, then raise the size.
3. Run one Blender job at a time.
4. Rented GPUs need explicit approval, and are destroyed right after use.

## Example

Input:

```
$BPY scenes/validate_scenes.py --specs ../../film/otis_1854/scene_specs --only lobby --out out
```

Output: stills and a `scene.json` with contacts and measurements.

## Known failures and the fix

- Fireflies on glass: use the dark glossy pane for windows seen from outside.
- A version is only supported when a test ran on it: see `docs/STUDIO_STATUS.md`.

## Quality standard

- Same input gives the same picture.

## Test

```
$BPY tests/test_render_bpy.py
```
