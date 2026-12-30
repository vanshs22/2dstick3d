---
name: rick-stickman-blender
description: Art-directed production workflow for stylised 3D cartoon shorts in Blender (bpy 4.2 / 5.0): scene design spec first, layered environments from 10 scene-independent templates, 18-material library, 12 lighting rigs, camera grammar with composition checks, storyboard schema with a visual event per narration line, deterministic animation, a QA gate system with visual pass, and a shared film spec + GLB catalogue that the Remotion/three.js kit reads. Upgraded with structured script+AI director layer (beat tags mapped to camera), drawn characters with shaded volume and thick outlines in deep lit 3D rooms, a story-driven camera with whip moves and motion blur, voice/sound/captions pipeline (TTS + forced alignment + bold outlined captions), and full end-to-end workflow. Use for any new story, not only wrong_way.
---

# rick-stickman-blender: plan first, build in layers, gate every stage

**Read `references/STYLE.md` first:** the look, characters, camera, captions, light, example shots, the never-list and the workflow.

**Renderer (owner, 2026-12-27):** three.js draws the film. Blender is used only to create props and realistic 3D background sets, never to render the film. Improve characters on the three.js side.

**What the code does today:**
- Captions are Poppins ExtraBold, white with black outline; the voice is never sped up or slowed (a line that does not fit is a fault); every form row gets one beat tag (`tag=` overrides); `studio/tale.py` writes `storyboard.json` and `storyboard.html` beside `story.py` before anything is built, with estimated times.
- New Blender sets: places `desert` (dunes, looped pipeline, gauge) and `drop_tower` (lattice tower, net, parking lot); look at one with `scenes/env_preview.py <kind> <out>`.
- 25 face expressions in the kit (`engine/chars/charparts.ts` `EXPR`), including dizzy (spiral eyes), fear, gritted, scream, laugh and pain.
- Not built: tags do not yet choose the camera (the storyboard shows planned against wanted); new secondary FX. High angles stay limited to 17 degrees while people are flat cards.

The kit's own cast cards are the characters (`tools/kit_cast.py`, `film_spec/wrong_way_cast`); everything else is built by these tools. Every instruction below names a tool that exists and runs.

## Default route for a new film (three.js pictures, no Blender render)

Read one page, `skill/rick-stickman-blender/references/START_HERE.md`, fill in one form, `skill/rick-stickman-blender/film_spec/<id>/form.py`, then:

`bash skill/rick-stickman-3d/film3d/film.sh skill/rick-stickman-blender/film_spec/<id>/form.py <work dir>`

Nothing else has to be read to make a film. The other guides are for changing the skill itself. What it may name: `bash skill/rick-stickman-3d/film3d/film.sh --list`.

The run refuses scripts with a missing part and films that shake, look down on people, cut too fast or tell nothing new for nine seconds. Show the person a moving 30 pictures a second preview and get a yes before drawing on a rented card.
On a new machine the first run installs what is missing (`film3d/setup.sh`).
One run: staging and directing (`studio/auto_direct.py`), story check, cast, models, realism gate, baked light, one picture per shot, voice, sound, final checks. It stops at the stage that fails and says why.
Open every picture. Fix the builder and never the scene, run again. Then `studio/sheets.py` makes the contact sheet and all plans. No video render before the contact sheet is approved. Renderer details: `skill/rick-stickman-blender/skills/remotion-threejs/SKILL.md`.

From checked pictures to the film: `python3 skill/rick-stickman-3d/film3d/gpu.py <work dir>/x drawn.mp4` draws it on a rented card (about 5 minutes and 0.09 USD for 30 s; it costs money, so only with the owner's yes, and it destroys the machine itself). Then `python3 skill/rick-stickman-blender/studio/final_check.py <film dir> x <out dir> --voice-model ... --earshot ... --film drawn.mp4` adds voice, sound and words and gives `film.mp4`. Look at every shot at six pictures a second before showing it.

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
`skill/rick-stickman-3d/film3d/setup.sh` installs everything on a new machine and `film.sh` calls it when it is missing. The tools run on `bpy` 4.2, 5.0 and 5.3 (`tools/bcompat.py`); 4.2 is the default. No GPU is needed.

## Added since the first version
- **Physics:** Jolt moves whatever falls, breaks or flies: `references/PHYSICS.md`.
- **Shot cards:** what each beat tag lets the camera do: `references/SHOT_CARDS.md`.
- **Takes:** a film may be a few long camera moves (`take(...)` in `film_spec/dirty_dish/shoot.py`).

## Files
`tools/`: sbl, rail_assets, hero_assets, assets_lib, materials_lib, lighting_rigs, grade_diagnosis, camera_grammar, qa_gates, scene_templates, storyboard_schema, animation_lib, spec_to_kit, film_spec_check, kit_cast, bcompat. `scenes/`: validate_scenes, asset_sheet, material_eval, sheet, export_catalogue, export_assets, ref_side, storyboard, plus the film scripts. `film_spec/`: SCHEMA.md, validation/, wrong_way_cast. `references/`: CAMERA, ENVIRONMENTS, LIGHTING, MATERIALS, QA, STORY_ANIM, LAYERS, NEW_REFERENCES, WRITE_A_FILM (start here), LEGACY_TOASTER.

Notes of the first Blender-rendered clip and the GPU rounds: `references/LEGACY_TOASTER.md`.
