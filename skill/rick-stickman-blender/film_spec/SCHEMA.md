# Film spec: one source of truth for Blender and the Remotion / three.js kit

A film is a directory `film/<id>/` of JSON files. Both renderers read the same numbers; nothing is "read off" a picture by hand.

| file | holds | checked by |
|---|---|---|
| `story.json` | title, logline, facts (each with a source URL), structure | `tools/film_spec_check.py` |
| `shots.json` | the shot list (below) | `film_spec_check.py`, `tools/storyboard_schema.py` |
| `characters.json`, `locations.json`, `props.json`, `scenes.json` | cast, places, props (catalogue kinds from `tools/assets_lib.CATALOGUE`), scene groups | `film_spec_check.py` |
| `camera.json`, `lighting.json` | per-shot overrides, lighting rig name (`tools/lighting_rigs.RIGS`) | `film_spec_check.py` |
| `narration.json`, `subtitles.json`, `audio.json`, `animation.json`, `render_config.json` | text, timing, sound, frame-based animation tracks, output | `film_spec_check.py` |

## One shot (`shots.json` → `shots[]`)

| field | meaning | rule |
|---|---|---|
| `id`, `start`, `duration`, `scene`, `location` | identity and timing (seconds, contiguous) | ids `shot_001…`, no gaps |
| `purpose` | why this shot exists (what the viewer learns or feels) | one sentence; legacy: `visual_objective` |
| `subject`, `characters`, `state` | who/what the shot is about; per-character `act`, `expr`, `pos`+`face` or `seat`; object states | actors need a face target or a seat |
| `action` | what characters/objects do (contact, reach, sit, walk) | checked by `tools/animation_lib.contact_report` |
| `environment` | location id + layers that must be visible | template layers: `scene_templates.LAYERS` |
| `camera` | `loc`, `tgt` (Blender metres), `lens` mm on a 24.9 mm vertical sensor, `fstop`; `size` (`camera_grammar.SHOTS`) | `camera_grammar.check`, `qa_gates.camera` |
| `emotion`, `composition` | mood; where things sit in the frame | |
| `transition`, `sfx` | cut / dissolve / whip; sound events | |
| `narration`, `narration_relation`, `visual_event` | the spoken line; `illustrates / contrasts / precedes / follows / none`; **what the viewer SEES that carries the line (≥ 4 words)** | `storyboard_schema.py`: a line with no visual event is an error |
| `ref` | reference frame id for the REF/OURS comparison | `scenes/ref_side.py` |

## Blender ↔ kit

`tools/spec_to_kit.py film/<id> <kit video dir>/takes_spec.ts` writes the kit takes with explicit `eye/aim` (kit = x, z, −y; vertical fov = 2·atan(12.45/lens)). The kit's own framing solver is bypassed, so the distance comes from the spec and the A/B is camera-for-camera.
Assets: `scenes/export_assets.py --catalogue` exports `tools/assets_lib.CATALOGUE` kinds as GLBs (materials flattened by `materials_lib.bake_flat`, coplanar faces offset by `qa_gates.fix_zfight`) and writes `assets/manifest.json`. The kit loads the same GLBs.
