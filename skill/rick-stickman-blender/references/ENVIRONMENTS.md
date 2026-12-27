# Layered environments and templates

`tools/scene_templates.py`: `build(spec)` then `shoot(spec, ctx, out_dir)`. A template is a workflow with expected layers, never a story. Ten templates: exterior, interior, roadside, village, forest, railway, industrial, vehicle_interior, vehicle_exterior, character_interaction. `film_spec/validation/make_specs.py` writes six working specs (copy one).

## Places for films
`tools/env_builders.py` (`ENVS`). Blender builds the set, three.js draws it. `desert` and `drop_tower` are fully procedural (no downloads). Preview: `<bpy python> scenes/env_preview.py <kind> <out prefix>` writes a low and a high still.

## Scene design spec (before any modelling)
`design`: purpose, mood, layers (one line per layer). Then `theme` (a lighting rig), `seed`, `assets` (kind, at, yaw, opts, subject, clear), `veg`, `cover`, `ridge_opts`, `characters`, `subjects` (boxes the cameras must frame), `shots`.

## Layers (`LAYERS`, counted in `ctx.layers` and reported)
geography (ridges, horizon) → terrain (ground, road, floor) → main structures → supporting structures → vegetation (density zones: scatter with `zones`, 3 prototype variants per kind, ground `cover` tufts) → foreground → midground → background → atmosphere (haze, mist pass) → lighting (rig).
Camera-aware placement: `Ctx.avoid` keeps camera corridors and subject discs clear; nothing is added in front of a subject unless it frames it.

## Asset method (`tools/assets_lib.py`, `CATALOGUE`)
Silhouette first (one read at thumbnail size), then topology (bevel every hard edge, `bevel=0.02` on boxes), components as separate material regions (`materials_lib.region_set`), origin on the ground at the footprint centre, real metres (`CATALOGUE` nominal size, `assets_lib.check` compares), LOD by `scatter(lod=…)`. Not a primitive stack: trees are 4 species with variants, houses have trim, glass, roof, base. `check()` returns size, min_z, regions, problems. Export gate: `scenes/export_catalogue.py` (z-fight fix, flat materials, `check_export`).

## Vegetation
Forests: do not use the old scatter-of-trees recipe below. Use `tools/forest_lib.py` (`docs/FOREST_GENERATION_SKILL.md`): leaf-polygon foliage on a branch skeleton, 7 species, 4 LODs, zoned layout, real forest floor. The old recipe still fits small street trees.

`scatter(kinds, area, n, avoid, seed, zones, ground_z, scale, lod)`: density zones thin toward the camera corridors, size varies per instance, three prototype meshes per kind (linked duplicates, cheap), ground cover (`tuft`, 9 blades, one mesh).

## Known traps
- A ground plane at z=0 under a road top at z=0 renders black (z-fight over 140 m). Ground default is `z=-0.012`; roadbeds sit 6 mm above their neighbour.
- Building a ground twice (generic branch + template branch) fights itself. One ground per scene.
- AgX crushes dark albedo: asphalt `#74757a`, not `#3a3b3e`.
