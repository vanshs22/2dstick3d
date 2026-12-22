---
name: object-modelling
description: Build or import an object that reads as the real thing from every side, then approve it from pictures. Use for any new prop, machine, vehicle or building.
---

# Object modelling

An object is approved from a five-view sheet, never from its name.

Code: `tools/asset_review.py`, `tools/cc0.py`, `tools/mech_assets.py`, `tools/assets_lib.py`. Run commands from `skill/rick-stickman-blender`. `BPY` is a Python with Blender's `bpy` 4.2.

## Procedure

1. Collect pictures. Write down how it is built and what moves.
2. Search first: `cc0.py` for free models, then `assets_lib.CATALOGUE`.
3. Block the silhouette, then the main structure, then the joints between parts, then small parts and wear.
4. Give working machines a state (`rope`, `open`, `p`) so the story can change them.
5. Register the kind with real dimensions and an era window.
6. Render the review sheet, look at all five views, then write the verdict.
7. Place it in a real scene and look again.

## Example

Input:

```
$BPY tools/asset_review.py render out "hoist:p=4.78;rope=cut"
python3 tools/asset_review.py sheet out
```

Output: `review.jpg` with front, side, rear, three-quarter and close views beside a 1.7 m figure.

## Known failures and the fix

- Black parts lose all shape: lift dark metals to mid grey.
- Overlapping boxes with the same face flicker or go black: keep parts 5 mm apart.
- Curves made from boxes look like brick: use one continuous mesh.

## Quality standard

- At least three materials, bevelled edges, real size within 10 %.
- Recognised without a label.

## Test

```
$BPY tools/asset_review.py render /tmp/review leaf_spring
```
