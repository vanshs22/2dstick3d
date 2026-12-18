# Reusable skills audit (Phase A of the skill rebuild)

Scope: every skill, tool, builder, QA tool and doc in the repo, plus four external repos. The question for each: **does it help an unrelated story (kitchen, forest, village, car interior), or only the railway film?** `wrong_way` is the validation project; this audit lists what had to change in the reusable layer. Status column: **retain** (keep as is), **rewrite** (replaced in this round), **extend** (kept, new parts added). The new tools are listed in section 3.

Evidence used: reading the code and docs, the round 1-4 renders, and the six validation scenes in `output/skill_validation/` (labelled sheets, QA reports in `<scene>/qa/`). Where a score is quoted it is measured, not estimated.

## 1. Skills, tools and docs

| # | Item | Teaches | Implements | Works | Poor | Missing | Verdict | Tool improvement | Tested by |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `skill/rick-stickman-blender/SKILL.md` (48 lines) | Run order of the toaster clip: sky, grass, stick, GPU rounds | Pointers to `sbl.py`, `toaster_clip.py`, vast scripts | GPU round lessons, nine hard rules (sun direction, object coordinates, mix-node sockets) | A story-specific manual. No design spec, no asset method, no material or light library, no QA | Everything in Parts 2-8 | **rewrite** (now an art-directed workflow, see `SKILL.md`) | `scene_templates`, `qa_gates`, `materials_lib`, `lighting_rigs`, `camera_grammar`, `assets_lib` | six validation scenes |
| 2 | `skill/rick-stickman-3d/SKILL.md` + ~40 references | Kit directing: shot grammar, camera direction, light rig, places, motion, QA | Text; the kit code does the work | CAMERA_DIRECTION, SHOT_GRAMMAR, LIGHT_RIG, CHARACTER_QA are accurate for the kit | Camera solver hides distance and position: a spec cannot say where the camera is. Place recipes exist for a few places only | An explicit camera path, one shared film spec with Blender | **extend** (explicit `eye/aim` on `Setup`; `spec_to_kit.py`) | `engine/camera/camera.ts` explicit branch; `tools/spec_to_kit.py` | A/B renders in `output/ab/` |
| 3 | Kit (`experimental/mromi_style/kit`) | Remotion + three.js shorts | Camera v3 solver, `castLook`, `Mdl`/`Raw` GLB loaders, props, takes | Deterministic frames, cast cards, takes, handheld, gates | Solver picks distance itself; plain meadow in `27_wrongway`; GLB lights are not exported; `.gltf` 404 noise before `.glb` | Explicit camera, shared asset catalogue, emissive handling for exported assets | **extend** | see section 4 | `remotion still` of the same spec camera |
| 4 | `tools/sbl.py` (492 lines) | n/a (library) | Sky+sun, grass GN, trees, specks, glTF import, text, ink hull, Stick IK, camera+DOF, compositor | Compositor, cameras, glTF import, sky | `principled()` only: no per-material controls. Lollipop trees only | Material library, rigs | **retain** + `materials_lib` on top | none | every scene |
| 5 | `tools/world_v2.py` (404 lines) | Five-stage outdoor build (model, colour, light, depth, grade) | Terrain, tree/clump/flower prototypes, GN scatter, hills, ground/leaf/blade materials, themes, depth, grade | Stage order; theme table; GN density | One tree family (autumn); railway-tuned palette; sun settings fixed per theme; no interiors | Generic assets, lighting rigs, templates | **retain** for terrain/GN; palette and light moved to `lighting_rigs`/`materials_lib` | `scene_templates` uses its stages | wrong_way stage renders |
| 6 | `tools/world_real.py` (171 lines) | Older real-world builder | Terrain, tree_proto, grass scatter | Still imported by old scenes | Superseded by `world_v2` | n/a | **retain** (legacy) | none | not re-tested |
| 7 | `tools/layers.py` + `scenes/layer_qa.py` | 8-layer ladder (blockout, model, colour, texture, sky, sun, air, grade) | `Ladder`: change-vs-previous metrics, dead-layer detection, expected-low rules | Found the sun/sky ratio problem; strips are readable | Only run by `storyboard.py`; verdicts need hand rules per shot type | Generic hook for template scenes | **extend**: `scene_templates.shoot` writes the ladder-ready layer counts; ladder is used for wrong_way | `layer_qa.py` | round 4 report |
| 8 | `scenes/storyboard.py`, `film_from_spec.py`, `storyboard_meta.py` | Spec to shots to frames and metadata | Per-shot camera, fill light, debug props, ladder | Reproducible 24-shot board, metadata JSON | Camera comes from `build_spec.py` numbers typed by hand; no camera grammar, no QA gate | A purpose per camera, composition gate | **extend**: `camera_grammar` + `qa_gates` are callable from it | `storyboard.py --qa` (Part 11) | wrong_way |
| 9 | `scenes/ref_side.py`, `ref_db.py` | Reference vs ours metrics | Sat, value, warm, detail, sky, palette, horizon, balance, subject size | Honest per-pair numbers; human note column | Score is one mean; does not say which component caused a low value; mixed fair and style-only pairs | Component attribution, fair/style split | **extend** (Part 11 report) | `ref_side.py --split` | 24 pairs |
| 10 | `tools/kit_cast.py`, `chardump_pack.py`, `scenes/cards_blender.py` | Kit characters as cards in Blender | Pose list, dump pack, `Cast.place`, billboards | Same character design in both renderers; 32 poses cover walk/sit/talk/point | Poses limited to the dumped set; cards are always camera-facing; no hand/foot contact | Contact checks, pose catalogue by action | **retain**; contact rule added to the animation workflow | `qa_gates.character` | kitchen, forest, village, vehicle |
| 11 | `tools/rail_assets.py`, `hero_assets.py` | Railway and car assets (Tier-1) | loco, carriage, car3 with interior, crossing, signs | Detailed, validated visually, GLB export | Only railway/car; z-fight pairs inside `car3` (78 found by `qa_gates`) | General buildings, trees, furniture | **retain**; z-fight fixed by `qa_gates.fix_zfight` at build time | `assets_lib.car` wraps car3 | `qa_gates` on the car |
| 12 | `tools/character_rig.py`, `Stick` in `sbl.py` | Procedural stickman with IK | Analytic 2-bone IK, keyed per frame | Deterministic, grounded feet | Not the project style; kit cards are the cast | n/a | **retain** (unused for casts) | none | toaster clip |
| 13 | `tools/export_hero.py`, `scenes/export_assets.py` | GLB export with validation | el4cteo `qa_check`, GLB, re-import | Round-trip works on 4.2/5.0.1 | z-fight warnings on all 4 assets; flat export loses procedural wear | Flat material twin, fix pass | **extend**: `materials_lib.bake_flat`, `qa_gates.fix_zfight`, `qa_gates.glb` | see section 3 | asset sheet |
| 14 | `vendor/el4cteo` (`qa_check`, `camera_frame`, `check_export`, `review_shots`, `apply_stack`) | Mesh QA, framing, export checks | Z-fight and floating checks per mesh, subject framing | Per-asset QA works | Per-mesh only; no scene-level, image or camera gates | Scene gates, reports with fixes | **retain**; `qa_gates` adds the missing levels | n/a | el4cteo tests |
| 15 | `tools/film_spec_check.py`, `film/*/build_spec.py` | Film spec checks | Keys per shot, ref field | Catches missing fields | No purpose, no narration-event check | Schema, narration event | **extend**: `film_spec/SCHEMA.md` + `storyboard_schema.py` | `film_spec_check.py` | wrong_way spec |
| 16 | `docs/` (20+ files) | Pipeline, QA rounds, bibles | Plans and reports | Round reports are honest | Many files overlap; some say "should" without a tool | Single entry point | **rewrite**: `PRODUCTION_PIPELINE.md` points only to working tools | n/a | link check |

## 2. External repositories

| Repo | Licence | What it teaches | Reused | Not reused |
|---|---|---|---|---|
| EL4CTEO/blender-skills | MIT | QA tools (`qa_check`, `camera_frame`, `check_export`), asset workflows for 5.2/5.3 | Vendored five tools, run inside asset builds. Cavity-aware shading idea (see Materials) | Its game-asset profile rules (triangle budgets) |
| arjun988/blender-skills | MIT | ~90 guidance documents: artist roles, cartoon style, camera, QA verdict | Silhouette-first, proportions-first, lens guide, SHIP / NO-SHIP verdict wording | Style and genre presets (horror, anime, PSX) |
| ahujasid/mcp-for-blender | GPL-3.0 from 2.4.0, has telemetry | Agent-drives-Blender over a socket | Nothing. Read for workflow ideas only (scene inspection before edit). Not used at runtime | Copy of any code (GPL), the add-on (needs a GUI) |
| InvincibleXray/blender-3d-asset | MIT | 8-layer ladder (blockout to grade) | Ladder (`layers.py`), attribution kept | Its asset art |

## 3. New reusable tools (this round)

| Tool | Part | What it does |
|---|---|---|
| `tools/materials_lib.py` | 3 | 18 material kinds, region sets, clean/soft/painted styles, cavity shading, `bake_flat` for GLB, swatch sheet |
| `tools/assets_lib.py` | 2 | 30+ assets: house, shop, warehouse, 4 tree silhouettes, bush, flowers, tuft, furniture, kitchen units, street props, truck, car, road; `check()`, `scatter()` |
| `tools/lighting_rigs.py` | 4 | 12 named rigs with key/fill/rim/ambient/softness/exposure/haze/grade; camera-relative key; `grade_toward(ref)` |
| `tools/camera_grammar.py` | 5 | 12 shot types, `place()` (corner-fit, screen position), `move()`, `check()`, `variety()` |
| `tools/qa_gates.py` | 7 | Gates by stage: environment, asset, character, camera, light, image, GLB; `fix_zfight`; report with why and fix |
| `tools/scene_templates.py` | 8 | 10 templates, one spec JSON schema, camera-aware placement, shoot + QA per shot |
| `film_spec/validation/*.json` | 8, 10 | Six scene design specs (also the input of `spec_to_kit.py`) |
| `scenes/validate_scenes.py`, `asset_sheet.py`, `sheet.py` | 10 | Build + shoot, asset catalogue sheet, labelled sheets |

## 4. Blender and three.js version requirements

| Version | Status | Notes |
|---|---|---|
| 4.2.0 (bpy wheel, Python 3.11) | production, all tools tested | `ShaderNodeMix`, `TexSky` Nishita, Principled `Coat Weight`/`Specular IOR Level` exist |
| 4.3 | not installed; no API in the new tools is known to change | wheel not available here, untested |
| 5.0.1 | `compat_check.py` passes; new tools run (see validation report) | compositor goes through `bcompat`; sky type enum changed (handled) |
| 5.3.1 | **untested**: no wheel on PyPI (newest 5.0.1), no binary in the container | EL4CTEO targets 5.2/5.3. Rule stays: re-run `compat_check.py` and `validate_scenes.py` before switching |
| three.js (kit) | r1xx from the kit's `package.json` | Emissive: GLBs carry material emission only; lights must be added in `set.tsx` (see `spec_to_kit.py`) |

## 5. What the audit changed in the plan

1. The reusable layer had **no** material, light, camera or QA library: each film typed numbers by hand. All four now exist and are used by every validation scene.
2. QA that only checks a script passes is not enough. `qa_gates` reads the rendered frame (clipping, flatness, empty blocks, face brightness) and the geometry (floating, buried, coplanar, occluded) and says what to change.
3. The kit camera could not express a camera. `Setup.eye/aim` makes the film spec the single source for both renderers.
4. The railway-only asset set was the strongest hidden bias. The library now has buildings, trees, furniture and street props that are used by four scenes with no railway content.
