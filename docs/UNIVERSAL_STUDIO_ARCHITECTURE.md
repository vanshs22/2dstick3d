# Universal studio architecture

Plan-first. A story goes through fixed stages; each stage writes JSON that the next reads, and a gate can stop the run.

```
story text -> story_intel (claims, beats) -> period_db / research (era, facts + status) -> visual_bible -> asset_plan (REUSE / ADAPT / CREATE) -> router (skill per beat)
 -> shot_director (intent templates) + direction.py (13 fields per sentence) -> film_spec.compile_shots (camera_grammar.place + fit_in_bounds)
 -> scene_specs/*.json -> scenes/validate_scenes.py (Blender, skill/rick-stickman-blender/tools/scene_templates.py) -> image_qa / qa_run -> storyboard_sheet (contact sheet)
```
Code: `skill/rick-stickman-blender/studio/` (engine), `skill/rick-stickman-blender/tools/` (Blender builders: scene_templates, period_assets, industrial_lib, forest_lib, lighting_rigs, materials_lib, camera_grammar, kit_cast).
CLI: `python3 skill/rick-stickman-blender/studio/studio.py build|check|route|cast|sheet`.

Key contracts
- Era window per asset kind (`period_db.ERA_KINDS`); an anachronism fails the era gate (no Model T in 1905).
- Scene spec: template, theme (lighting rig), subjects (boxes), assets, shots with an explicit camera, per-shot `chars`, optional `shell` (factory hall), `bounds` (where a camera may stand), `surroundings`.
- Camera: `camera_grammar.place` solves framing from the subject box; `fit_in_bounds` keeps enclosed shots inside the room; `scene_templates.clear_view` moves a camera that sits inside geometry or is occluded.
- Characters are the kit's cards (Remotion CastDump -> `chardump_pack` -> `kit_cast.Cast.place`). Only the poses/views requested at dump time exist: re-run `studio.py cast` after any camera or staging change. A missing view prints `CAST_FALLBACK` instead of silently swapping.
- Blender is the asset source; Remotion/three.js consumes via `tools/spec_to_kit.py` (not re-tested in this round, see UNIVERSAL_STUDIO_VALIDATION_REPORT).
