# Blender skills audit

Three external Blender repositories were inspected before characters, environments and props were built. This file records what each holds, what the pipeline now uses, what it does not use and why, and the tests that show the integration runs.

## 1. Repositories inspected

| Repository | Commit | Licence | What it is |
|---|---|---|---|
| EL4CTEO/blender-skills | 164b01d (release 2.1.1) | MIT | 28 agent skills with 45 headless Python tools for Blender 5.2 LTS / 5.3 |
| arjun988/blender-skills | 7b6c2b1 | MIT | About 90 Cursor skills, written as guidance documents (artist roles, styles, genres) with few scripts |
| ahujasid/mcp-for-blender (blender-mcp) | 4cae3ff (v2.6.7) | GPL-3.0 from v2.4.0 (MIT up to 2.3.4) | An MCP server and a GUI Blender add-on that lets an agent drive a running Blender over a socket |

Clones are read-only at `/home/user/el4cteo/blender-skills`, `/home/user/arjun988/blender-skills` and `/home/user/ahujasid/mcp-for-blender`. They are outside the repository and are not committed.

## 2. Skills and workflows discovered

**EL4CTEO (tool-backed):**
- blender-core
- blender-asset-qa (`qa_check.py`, `review_shots.py`)
- blender-camera-framing (`camera_frame.py`)
- blender-hardsurface-modeling (`apply_stack.py`)
- blender-export-pipelines (`check_export.py`)
- blender-character-rigging
- blender-facial-shapekeys
- blender-animation
- blender-environment-kits
- blender-geometry-nodes
- blender-lighting-lookdev
- blender-pbr-materials
- blender-stylized-npr
- blender-rendering
- blender-compositing
- blender-scene-setup
- blender-pipeline-automation
- blender-retopology-uv
- blender-texture-baking
- blender-weather-fx
- blender-simulation
- blender-hair-grooming
- blender-clothing
- blender-sculpting
- blender-video-editing
- blender-gaussian-splats
- blender-game-optimization
- blender-addon-development

**arjun988 (guidance):**
- vehicle-artist
- character-artist
- cartoon-style
- stylized-style
- camera-cinematography
- lighting
- lookdev
- materials
- hard-surface
- prop-artist
- environment-artist
- vegetation-artist
- set-dressing
- scene-assembly
- rigging
- animation
- rendering
- compositing
- qa-review
- blender-director
- export-pipeline
- plus about 60 style and genre presets

**blender-mcp:**
- Live scene inspection (`get_scene_info`, `get_object_info`)
- Viewport screenshot
- `execute_blender_code`
- Asset-site importers (Poly Haven, Sketchfab, Hyper3D, Hunyuan3D)
- Telemetry (`telemetry.py`, `trajectory.py`, `context_log.py`)

## 3. Files inspected

**EL4CTEO:**
- `README.md`
- `AGENTS.md`
- `CLAUDE.md`
- each `skills/*/SKILL.md` listed above
- `skills/blender-asset-qa/scripts/{qa_check,review_shots}.py`
- `skills/blender-camera-framing/scripts/camera_frame.py`
- `skills/blender-hardsurface-modeling/scripts/apply_stack.py`
- `skills/blender-export-pipelines/scripts/check_export.py`
- `shared/_bpyx.py`
- the pbr-values and lighting-lookdev references

**arjun988:**
- `.cursor/skills/{vehicle-artist,cartoon-style,camera-cinematography,qa-review,blender-director,lighting,character-artist,materials,hard-surface}/SKILL.md`

**blender-mcp:**
- `README.md`
- `TERMS_AND_CONDITIONS.md`
- `pyproject.toml`
- `addon.py`
- `src/blender_mcp/{server,telemetry}.py`

## 4. What is integrated, and where

| Workflow | Source | Where it runs in our pipeline |
|---|---|---|
| Bevel + weighted-normal + boolean cutter stack | el4cteo `apply_stack.py` (vendored) | `rail_assets._bevel()`. Every car2 body goes through it: the wheel arches and the cabin, window and windscreen openings are real boolean cuts. |
| Framing gate (subjects inside the safe frame, fill) | el4cteo `camera_frame.py` (vendored) | `scenes/storyboard.py` checks every `must_see` subject of every shot and keyframe and writes the result to `metadata/render_log.json`. `scenes/asset_preview.py` uses it to fit the review cameras. |
| Asset QA (geometry, UVs, origin, floor) | el4cteo `qa_check.py` (vendored) | Run on the car before export (results in section 8). |
| Workbench review shots | el4cteo `review_shots.py` (vendored) | Solid and material review sheets of the car while modelling. |
| Export verification | el4cteo `check_export.py` (vendored) | Run on the exported GLBs that the Remotion/three.js kit loads. |
| PBR values | el4cteo pbr-values reference | Car paint with clear coat 1.0 and roughness 0.35. Brass: metal 1, roughness 0.28. Tyre: roughness 0.85. Asphalt dark grey at roughness 0.9. |
| Exterior lookdev rule: one sun aligned with the sky, no doubled sun disc; broad key, gentle fill and catchlight for characters | el4cteo lighting-lookdev | `world_real.sun_haze` (one sun for the whole film) and `asset_preview` studio rig |
| Proportions first; separate body, glass, wheels and lights; panel flow | arjun988 vehicle-artist | car2: profile-first body with tumblehome, separate glass, door seams, handles, mirrors, lamps and 5-spoke wheels |
| Silhouette first, readable at thumbnail size | arjun988 cartoon-style | Cast silhouettes (hat, ponytail) and the asset review at 480 px |
| Lens guide and named cameras | arjun988 camera-cinematography | `film/<film>/camera.json` lens guide. Every shot names its size, angle, lens and objective. |
| SHIP / SHIP WITH NOTES / NO-SHIP verdict with severity levels | arjun988 qa-review | `storyboard/<film>/reports/storyboard_qa.md` |

The five el4cteo tools are vendored unmodified, with their MIT licence, in `skill/rick-stickman-blender/vendor/el4cteo/`.

## 5. What is not integrated, and why

- **blender-mcp, any code.** It is GPL-3.0 from v2.4.0, ships telemetry, and needs a GUI Blender running its add-on. This container has only the `bpy` wheel and no Blender application, so it cannot run here. Policy: it is a development and inspection tool only. A developer may use it on their own machine to look at a scene live. The production pipeline never imports, vendors or calls it.
- **blender-mcp asset importers (Sketchfab, Hyper3D, Hunyuan3D).** They pull third-party or generated assets with mixed licences. Every asset here is built in code and is reproducible.
- **el4cteo Gaussian splats, hair grooming, cloth and simulation, sculpting, texture baking, game optimisation and add-on development.** They do not serve a stylised short at this stage. Splats also need Blender 5.3.
- **arjun988 style and genre presets** (horror, anime, PSX and so on). They are not our style.
- **el4cteo installer, CLI and agent-trigger tooling.** We call the scripts directly as Python modules.

## 6. Blender version requirements

- **el4cteo** targets 5.2 LTS / 5.3. Our pipeline runs on the `bpy` 4.2.0 wheel (Python 3.11) in `/tmp/bpyenv`. The five vendored tools were tested and work on 4.2 (section 8). The newest `bpy` wheel on pip is 5.0.1.
- **arjun988** guidance does not depend on a version.
- **blender-mcp** needs a full Blender 3.0+ GUI. It is not available here.
- **Rule:** before moving to a newer Blender, re-run section 8. The vendored tools carry explicit feature checks.

## 7. Dependencies

- `bpy` 4.2 (pip wheel)
- numpy (required by the el4cteo tools; 2.4.6 is present)
- Pillow (review and contact sheets)
- `libegl1`, `libegl-mesa0` and `libgbm1` (system packages needed for headless Workbench in `review_shots`)

There are no network services and no telemetry.

## 8. Integration status and tests

| Test | Result |
|---|---|
| `qa_check` on the old box car | ok, pass. Warnings: "no UV map" and "lowest point z=0.31" (it floated). car2 was then built with the tyres on z=0. |
| `apply_stack` midpoly on a test box | bevel width 0.02, 12 → 572 triangles, stack `[bevel, HS_Bevel, HS_WeightedNormal]` |
| `apply_stack` with cutters (car2) | Boolean wheel arches and, in the closed and open cabin variants, window, windscreen and cabin cuts. Seats and steering wheel can be seen through the openings in `asset_preview` renders. |
| `review_shots` | Workbench solid and material sheets written for the car |
| `camera_frame` create mode | Test camera created, pass, fill 1.0 |
| `camera_frame` check mode | Runs on all 33 storyboard frames (24 shots plus keyframes). Failures led to camera fixes; see `storyboard_qa.md`. |
| `check_export` on the car GLB | ok, pass. A "Draco library not found" message is harmless; the export is uncompressed. |

**Status:** integrated. The five el4cteo tools run inside our asset build, review, storyboard and export steps. The arjun988 workflows are written into the asset builders, `camera.json` and the QA report. blender-mcp is a documented dev-only tool and is not used.

## Round 3: InvincibleXray/blender-3d-asset (MIT, Aftab alam)

Cloned read-only. Three projects (golden-avenue-pro, neon-alley-pro, brick-rain-alley), each built as eight stacked layers L01..L08: Blockout, Model, Color, Texture, Materials, Sky, Sun, Air. One collection per layer, a saved `.blend` and a render per layer, a resumable stage renderer, a config dataclass, and el4cteo `qa_check` per layer. Targets Blender 5.3.

Adopted (ideas, own code): `tools/layers.py`. Our ladder is Blockout, Model, Color, Texture, Sky, Sun, Air, Grade, driven by `Ladder(sc, world, cam).render_all()`; `storyboard.py --ladder` calls it. It writes one PNG per layer, a ladder strip, and `*_layers.json` with mean colour and change-vs-previous. A layer that changes the frame by under 1 is reported as dead. First test (shot_005): changes 17, 78, 21, 45, 4.8, 0.74, 24; no dead layer. The Sun layer is the weakest (0.74), so check sun strength on that shot.

Not adopted yet: per-layer `.blend` saves, per-layer `qa_check`, AO-cavity albedo materials, Principled Volume haze layer, 5.x-only "Sun Beams" glare. Reason: production is Blender 4.2; none is needed for the storyboard.
