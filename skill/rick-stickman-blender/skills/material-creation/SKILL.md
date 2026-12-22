---
name: material-creation
description: Give surfaces grain, wear and the right shine with free image textures tinted to the palette. Use when a surface looks like plastic or flat colour.
---

# Material creation

`materials_lib.get(kind, colour)` combines a CC0 texture, bump, roughness and a tint, and falls back to procedural detail when the file is missing.

Code: `tools/materials_lib.py`, `tools/cc0.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Choose the kind by what the thing is made of, and the colour from the film palette.
2. Set `tsize` to the real tile size in metres.
3. Name the `region`, so parts of one object can be told apart in checks.
4. For a new kind add a texture with `cc0.py add texture <id>`; its licence is stored in the manifest.
5. Look at a swatch in the light of the scene, not on grey only.

## Example

Input:

```
ml.get('cobble', '#8a8074', region='road', tsize=1.4)
```

Output: a tinted, bumped material in object space.

## Known failures and the fix

- Wood too orange: lower the saturation of the tint, not the light.
- Texture stretched on long parts: box projection needs applied scale.

## Quality standard

- Ground is never one flat colour.
- Licence recorded for every image.

## Test

```
$BPY tests/test_render_bpy.py
```
