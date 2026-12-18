# Status (wrong_way / stalled crossing)

| Part | State |
|---|---|
| Audit, compat 4.2/5.0 | done, docs in `docs/` |
| Foundation fixes + tests | done |
| Hero assets (car with interior and seats, coaches, loco rods, crossing, volume steam) | done, GLB catalogue in `skill/rick-stickman-blender/assets/catalogue.json` |
| Environment, themes, 8-layer ladder | done; AO-cavity, Air volume, per-layer .blend not done |
| film_spec JSONs, 24 shots | done in `film/stalled_crossing` |
| Labelled storyboard | `output/storyboard/full_storyboard.jpg`, `frames/shot_###.png`, 270x480, 8 samples |
| Remotion vs Blender A/B | done for 3 shots, cameras and world differ: `output/ab/` |
| REF vs OURS sheet + upgraded `ref_side` | done: `output/comparisons/reference_vs_ours.jpg`; mean metric match 39 %, ours too saturated/warm |

Known weak shots in the storyboard: 004 (wheel insert, dark), 006 (lamps flat pink), 011 (cream band above heads: sky seen through the side-window tops; add a header rail), 009-011 interior must-see gates still fail on visibility.

Round 4 details: `docs/PRODUCTION_QA_ROUND_4.md`. Pipeline: `docs/PRODUCTION_PIPELINE.md`. Not production-ready: shots 004, 011, 021 weak, grade off the references, Remotion scene incomplete.

## Forest rebuild
`tools/forest_lib.py` replaces the old cone/blob forest. 4 validation forests + attached scene in `output/forest_validation/`. See `docs/FOREST_QA_REPORT.md` (honest weaknesses listed) and `docs/FOREST_GENERATION_SKILL.md`.

## Universal studio (paused, low credits)
See `docs/STUDIO_CHECKLIST.md` for done / outstanding. Model T 1913 contact sheet: `output/model_t_1913/story_contact_sheet.jpg` (rebuild pending). GPU render NOT approved.
