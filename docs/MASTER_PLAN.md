# Master upgrade: status and plan

Direction (user): the 2D card characters are a **style reference only**. Movement must be real human motion from BoneDry. Environment stays real-world (photo PBR, HDRI, scans). The user compares 3D-ness against reference videos.

## Done and tested
- `char3d/gen.mjs`: parametric character spec -> Forma parts -> BoneDry skeleton + geodesic skinning + walk and run clips. About 1.2 s per character, cached by spec hash. `char3d/cast.mjs` builds Milo, Zara, Baker, Tiny.
- `web/char3d.js`: loads the skinned glb in three.js. World convention: Y-up, metres, heading h gives forward (cos h, 0, sin h). Stance-foot root motion (distance baked from the planted foot, so no foot slide).
- `web/pose.js` + `web/actions.js`: explicit FK/IK on the BoneDry skeleton. BoneDry exports a FLAT node tree, so hierarchy is rebuilt from the bone table. Foot IK plants on sampled ground (flat and sloped). Actions: idle, squat, sit, reach, lift, carry, push, hide, peek, jump, fall, wave, point, shrug, crossed, hold, talk.
- `web/face.js`: 3D eyes, brows, nose, mouth on the head bone. Expressions: neutral, happy, sad, fear, surprise, confusion, anger, nervous, excited, embarrassed.
- `tools/qc_char.mjs`: node QC. Result: 0 hard failures on 4 characters x (walk, run, 17 actions) x (flat, slope). Checks: sole float, body below ground, foot slide, IK reach error.
- `scenes/storyJ_3d.js`: storyboard of "The Lost Lunch" on the real-world street with 3D characters.

## Known problems (not fixed)
- Pointing (panel 4) does not aim at the bus. Needs aim-at-target.
- Hands are mitten blobs, no fingers. Hand grip on the lunch box is position-only (box follows hand tip).
- Reach arm can pass through the face (elbow pole needs tuning).
- Panel 8: kids hidden behind the baker (layout inherited from G).
- Zara coat is rigid-ish. Skin-collapse lint appeared on the earlier longer coat.
- Run clip has flight phase, so float QC is relaxed to 0.12 m for run.
- Jolteon not benchmarked. Hullyeah not in the pipeline. Remotion not used in this repo (ffmpeg assembles).
- Camera/story/audio systems from the master spec: not started beyond what v2 already had.

## Next (in order)
1. Aim-at-target gestures, finger-ish hands, object grip with both hands (measured contact error).
2. Replace cards in storyH/storyI with char3d; render a 5 s walking test next to the ref for 3D-ness comparison.
3. Environment kit: continuous road mesh, presets, foreground dressing.
4. Story -> action planner with continuity; audio from foot contacts.
5. Scenes A (school street), B (forest), C (night stealth).
