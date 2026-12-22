---
name: rick-stickman-blender
description: Art-directed production workflow for stylised 3D cartoon shorts in Blender (bpy 4.2 / 5.0): scene design spec first, layered environments from 10 scene-independent templates, 18-material library, 12 lighting rigs, camera grammar with composition checks, storyboard schema with a visual event per narration line, deterministic animation, a QA gate system with visual pass, and a shared film spec + GLB catalogue that the Remotion/three.js kit reads. Use for any new story, not only wrong_way.
---

# rick-stickman-blender: plan first, build in layers, gate every stage

The kit's own cast cards are the characters (`tools/kit_cast.py`, `film_spec/wrong_way_cast`); everything else is built by these tools. Every instruction below names a tool that exists and runs.

## Default route for a new film (three.js pictures, no Blender render)

`BPY=<python with bpy 4.2> GEO=<python with embreex, scipy> bash skill/rick-stickman-3d/film3d/film.sh <make_story.py> <work dir>`

One run: story and cameras, cast, models, realism gate, baked light, one picture per shot, then voice, sound and final checks. It stops at the stage that fails.
Write only the film module (`skill/rick-stickman-blender/film_spec/otis_1854/make_story.py` is the example). Look at every picture, fix the builder and never the scene, run again.
Then `studio/sheets.py` makes the contact sheet, cast, object and place sheets and all plans. Details: `skill/rick-stickman-blender/skills/remotion-threejs/SKILL.md`. No video render before the contact sheet is approved.

## 0. One-line workflow
spec -> `tools/storyboard_schema.py` -> `scenes/validate_scenes.py` (build + shoot + QA) -> read the sheet -> fix at the tool level -> `tools/spec_to_kit.py` + `scenes/export_catalogue.py` for the kit -> `scenes/ref_side.py --split`.

## 1. Scene design spec (before modelling)
Copy a spec from `film_spec/validation/make_specs.py` (10 working examples: railway, kitchen, roadside, forest, village, vehicle + 4 smoke tests). Fields and the shot schema: `film_spec/SCHEMA.md`. Write `design.purpose / mood / layers` first; if you cannot, the scene is not designed.

## 2. Build in layers (`references/ENVIRONMENTS.md`)
`scene_templates.build(spec)`: geography -> terrain -> main structures -> supporting structures -> vegetation (density zones, species with their own silhouettes) -> foreground fan (camera-aware cover) -> midground -> background (tree belt + ridges) -> atmosphere -> lighting. Templates: exterior, interior, roadside, village, forest, railway, industrial, vehicle_interior, vehicle_exterior, character_interaction.
**Forests and natural environments:** use `tools/forest_lib.py` (set `spec['forest']`, template `forest`). Never stack icospheres on poles. Method, species, LOD, layout and the visual gates: `docs/FOREST_GENERATION_SKILL.md`. Examples: `film_spec/forest/make_forests.py`; render with `scenes/validate_scenes.py --specs film_spec/forest`.
Assets: `tools/assets_lib.py` (`CATALOGUE`, `build`, `check`, `scatter`). Method and traps: `references/ENVIRONMENTS.md`. No primitive stacks: trees are branching skeletons with lit-top / shaded-belly foliage, the truck has cab profile, grille, mudguards and dual wheels, the road has crowned lanes, tyre wear, patches, cracks and gravel shoulders.

## 3. Materials (`references/MATERIALS.md`)
`tools/materials_lib.py`: 18 kinds, per-material controls (`get(kind, colour, region, style, cavity, **over)`), multi-region assets (`region_set`), three styles (clean / soft / painted), `bake_flat` for GLB, `swatch_sheet`, `scenes/material_eval.py` (cavity shading on/off, measured).

## 4. Light and colour (`references/LIGHTING.md`)
`tools/lighting_rigs.py` (12 rigs, key relative to camera) and `tools/grade_diagnosis.py` (which stage makes it too saturated / warm).

## 5. Cameras (`references/CAMERA.md`)
`tools/camera_grammar.py`: shot types with a purpose, `place` solves distance, `check` finds crop / occlusion / face size.

## 6. Story, storyboard, animation (`references/STORY_ANIM.md`)
`tools/storyboard_schema.py` (visual event per narration line), `tools/animation_lib.py` (deterministic tracks, contact checks; same maths as `kit/src/engine/core/tracks.ts`).

## 7. QA (`references/QA.md`)
`tools/qa_gates.py`: environment, asset, character, camera, light, image, glb; every finding says why and how to fix. `scenes/sheet.py` makes labelled sheets. Look at the frames: numbers alone never pass a shot.

## 8. Kit hand-off
`tools/spec_to_kit.py film/<id> <kit video>/takes_spec.ts` (explicit camera eye/aim), `scenes/export_catalogue.py --out assets` (GLB + manifest). `docs/PRODUCTION_PIPELINE.md` is the full pipeline.

## Environment
`/tmp/bpyenv/bin/python` style venv: `pip install bpy==4.2.0` (python 3.11), or `bpy==5.0.1` (python 3.11; the tools run on both, `tools/bcompat.py` covers the compositor mix). Blender 5.3.1: not installed, untested (see `docs/STATUS.md`). No GPU is needed for validation (EEVEE-Next on CPU, 12-16 samples).

## Files
`tools/`: sbl, rail_assets, hero_assets, assets_lib, materials_lib, lighting_rigs, grade_diagnosis, camera_grammar, qa_gates, scene_templates, storyboard_schema, animation_lib, spec_to_kit, film_spec_check, kit_cast, bcompat. `scenes/`: validate_scenes, asset_sheet, material_eval, sheet, export_catalogue, export_assets, ref_side, storyboard, plus the film scripts. `film_spec/`: SCHEMA.md, validation/, wrong_way_cast. `references/`: CAMERA, ENVIRONMENTS, LIGHTING, MATERIALS, QA, STORY_ANIM, LAYERS, NEW_REFERENCES.

## Legacy: the 25_toaster clip (scenes/toaster_clip.py)
## Rules (what made the first frames wrong)
1. Light the subject from the camera side: the sun direction vector must have a negative Y (toward the camera); a back-lit scene reads as a silhouette. Sun strength 2.5-3 with AgX; 4+ clips the cream tiles to white.
2. Textures on big planes need object coordinates (TexCoord > Object into the brick or noise vector). With the default Generated coordinates a 14 m plane gets one tile.
3. Mix nodes: `ShaderNodeMix` with `data_type='RGBA'` has float sockets first; connect by index (`inputs[6]`, `inputs[7]`, `outputs[2]`), never by the names 'A' and 'B'.
4. Ink: Solidify + flipped normals gave a black head in Cycles. Build the shell with bmesh (vertices pushed out along their normals, faces reversed) and a material that is black on the far side only (Geometry > Backfacing: 0 emission, 1 transparent).
5. A wind field object needs `bpy.ops.object.effector_add(type='WIND')`; creating an empty and setting `.field` gives None.
6. The wireframe modifier needs faces: make the glasses ring with `cap_ends=True`, then `use_replace=True`.
7. Camera framing at 9:16: keep the man in the middle third and at least a quarter of the frame height. Aim the target at the man's x, not at the prop he stands near (s4 was cropped at the left until the target moved from x 3.6 to 3.05). Put tall props (plants, crates) outside the line from the camera to the man.
8. Two shots on the same table need different camera paths (height, side, travel of 1+ m), or the frames read as duplicates.
9. Grade in `tools/mux.sh` (MUX_EQ): selective green down, brightness -0.07, contrast 1.14, saturation 1.05. It lifts the checker count by one but does not fix the palette: the green hue share was 55 % against 0-23 % in the references. The fix is in the scene: olive grass, teal tree crowns, desaturated.
10. Part boundaries: render ranges on separate boxes and concat. A box can stop early (part h stopped at frame 95 of 100, part g never started): count frames with `ffprobe -count_frames` before assembling and re-render the missing range.

## GPU rounds (lessons)
- A background job dies when its tool call returns. Launch with `setsid nohup ... & disown`, then collect with `VAST_API_KEY=... bash experimental/mromi_style/tools/vast_collect.sh <instanceId> <round> --wait` in the foreground. The collector destroys only the id it is given.
- Never destroy an instance you did not create. List the account read-only first: other sessions' instances appear in the same list.
- Push before launching: the box downloads the branch as a tarball.
- Cost seen: about 0.04 to 0.06 USD per 90-frame Blender part (RTX 3060/3070, 720x1280, 40 samples, no motion blur), about 0.1 USD for a 30 s kit render.

## Results (toaster, 2026-12-16)
Final B: `experimental/mromi_style/final/final_B_blender_toaster_12s.mp4` (12 s, checker 14 of 23). See `references/NEW_REFERENCES.md` and `/STATUS.md`.
