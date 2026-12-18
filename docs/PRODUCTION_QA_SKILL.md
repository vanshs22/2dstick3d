# Production QA skill
Two layers, both required.
1. Numeric: `studio/image_qa.py` + `studio/qa_run.py` (exposure, empty space, haze, flatness, repetition, depth cue, subject size/crop). Known limits: false positives on inserts and high shots (subject box vs lens), cannot judge realism.
2. Human: every frame viewed; record in the validation report. Checklist: negative space, subject size, framing, proportions, hero parts, flat materials, haze, exposure, shadows, repeated geometry/foliage, floating objects, ground contact, character/environment mismatch, history, camera collisions, depth, missing story events, duration.
Regression tests: `skill/rick-stickman-blender/tests/test_studio.py`.
