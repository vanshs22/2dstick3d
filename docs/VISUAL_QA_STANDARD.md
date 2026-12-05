# Visual QA standard

## What is automated (web/qc.js, `QC=1`)
Per frame, from the card's real opaque pixels and the camera projection: character bbox, head circle and head size as % of frame height, head cropped by frame, characters overlapping >35 % of the smaller box, face behind a solid mesh (ray test), subject filling the frame, eyeline vectors, rule-of-thirds guides. Issues are printed (`QC <frame> ...`) and drawn on the page screenshot.
Existing lints: `CAMERA ISSUE` (lens drift, missing parallax, short dolly), `SHOT ISSUE` (object within 1 m of the lens filling the frame, face cut, card cutting through geometry), card lint (arm zig-zag, hand inside head), motion gate (POP/SLIDE/FROZEN).
## What is NOT automated (judged by looking)
Composition quality, emotional readability, story clarity, pacing, whether a move is motivated, material look (ice, wood), transitions. No numeric "cinematic score" is produced: none would be honest.
## Review workflow
1. FAST animatic sweep with `QC=1` every 4-6 frames -> contact sheet (`/tmp/sheet.py` pattern: frames in a grid) 2. read the sheet at full size, record defects 3. fix 4. final-quality render in 3 parallel ranges 5. contact sheet + mp4 (`ffmpeg -framerate 30 -i ...`) 6. write per-shot verdicts.
Known blind spots: the overlap metric counts empty bbox corners; "face behind mesh" fires on glass-like ice/transparent props; the QC cannot see ghosting or transparency (found only by eye).


## Added: animation QC (`node tools/animlint.mjs <scene> <a-b:step>`)
Per-frame character state (no screenshots): root sliding while not walking (uses the card base position, the engine slides cards toward the lens to keep reaching hands in front), frozen active actions > 1.2 s, abrupt pose jumps, yaw flips, all visible characters doing the same active action. Blind spots: it cannot see broken elbows, hands through objects, or whether a pose looks right; those still need eyes on dense frames. Lint at step 6 is coarse.
Process used: FAST sequence -> contact sheet of every 3rd frame -> look -> fix -> HQ render -> sheet of every 12th frame -> look.
