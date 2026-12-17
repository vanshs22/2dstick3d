# Storyboard pipeline

The pipeline turns a story into a reviewable, full-frame 3D storyboard before any animation is made. Every stage writes files, and the next stage reads only those files.

```
topic + facts ──► film/<id>/build_spec.py ──► film/<id>/*.json  (story, narration, characters, locations, props, scenes, shots, camera, lighting, render_config)
                                                   │  tools/film_spec_check.py  (schema + timing + continuity; exit 1 on error)
                                                   ▼
             scenes/storyboard.py  ── builds the location once, then per shot/keyframe:
                  state (train, barrier, lamps, car/debris, smoke, zones) → cast pose (IK, expression, face target) → camera
                  → gates: el4cteo camera_frame (subject in frame), head occlusion ray, facing lint → Cycles still 720x1280
                                                   ▼
             storyboard/<id>/frames/shot_###.png, keyframes/shot_###_<key>.png, metadata/render_log.json
                                                   ▼
             scenes/contact_sheet.py → contact_sheets/full_film.jpg + scene_<id>.jpg
             scenes/storyboard_meta.py → story/narration.md, story/narrative_beats.json, metadata/{shot_list,storyboard,timing,camera_plan,asset_manifest}.json
                                                   ▼
             human QA of every frame → reports/storyboard_qa.md → fix the spec or the assets → re-render only failed shots (--only)
```

## Commands (local CPU, no GPU)

```bash
source /tmp/bpyenv/bin/activate
cd film/stalled_crossing && python3 build_spec.py && python3 ../../skill/rick-stickman-blender/tools/film_spec_check.py .
cd ../../skill/rick-stickman-blender/scenes
python3 storyboard.py --film ../../../film/stalled_crossing --out ../../../storyboard/wrong_way --dry                      # gates only, ~50 s
python3 storyboard.py --film ../../../film/stalled_crossing --out /tmp/sb_lo --res 270x480 --samples 8                     # look pass, ~3 min
python3 storyboard.py --film ../../../film/stalled_crossing --out ../../../storyboard/wrong_way                            # final stills, ~45 min
python3 storyboard.py ... --only shot_004,shot_015                                                                          # re-render fixed shots
python3 contact_sheet.py --film ../../../film/stalled_crossing --sb ../../../storyboard/wrong_way
python3 storyboard_meta.py --film ../../../film/stalled_crossing --sb ../../../storyboard/wrong_way
```

## Spec conventions that prevent known failures

- **Actors are placed by a `face` point; yaw is derived.** A hand-typed yaw sign error once turned the runners away from the train.
- **`seat` and `cab` place actors relative to the car or locomotive matrix,** so a moved vehicle carries its crew.
- **State is data:** `train_x`, `barrier` (up, down or 0..1), `lamps`, `car` (stalled or debris), `steam`, `bonnet_smoke`, `zones`. A keyframe overrides only what changes.
- **`must_see` lists subjects that must read in the frame.** A face or sign must be at least 85 % inside the frame and not occluded (glass is skipped). Vehicles and props need only 30 %.
- **The dry run gives framing failures in under a minute,** with no render.
