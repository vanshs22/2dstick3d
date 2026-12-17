# Shared film specification (phase 2)

Decision: do not invent a second spec. The kit's `plan/*.json` files are already the one creative source for the Remotion/three.js
renderer, and they carry what the blueprint asks for. This file maps them to the blueprint's names and says what the Blender
renderer must read from them. Checked against `kit/src/videos/25_toaster/plan/` on 2026-12-17.

| Blueprint file | Kit file | Holds (real field names) |
|---|---|---|
| story.json | `plan/story.json` | kind, length, true, invented, nouns, hook, turn, joke, joins, roles, waivers |
| narration.json, subtitles.json | `script.txt`, `words.gen.ts`, `audio/` | words with onset times from the recorded or synthesised voice |
| locations.json | `plan/world.json` `places{}` | per place: kind, landmark, objects[] (id, kind, pbr, p, s, rep, layer, tint) |
| scenes.json | `plan/scenes.json` | id, place, time, weather, layers{fg,action,landmark}, key_dir, warm, cool, hero_prop, want |
| characters.json | `story.roles` + `plan/acting.json` | roles; per beat who, emotion, energy, faces[[t,face]], gaze, pose, blocking, contacts |
| animation.json | `plan/acting.json` | pose and face keyframes, blocking, contacts (grip, carry) |
| shots.json, camera.json | `plan/shots.json` | name, scene, intent, sub, from, to, move, curve, start, land, cut_word, focal, fstop, why, transition, side |
| beats | `plan/beats.json` | show, subjects, action, face, camera, link, sentence |
| lighting.json | `scenes.json` warm/cool/key_dir + `look.ts` | key direction and colours; look presets live in `look.ts` |
| render_config.json | env of `tools/render.sh` | LOOK_TIER, GL, RES, MB, FRAMES |

Validate with `node skill/rick-stickman-3d/tools/plan_build.mjs <kit> <video> --check` and `bash kit/tools/gate.sh <video>`.

## What each renderer reads
- three.js: everything above, through `plan_build`, which generates `set.tsx`, `look.ts`, `solids.ts`, `takes.ts`, `timeline.ts`.
- Blender: today `skill/rick-stickman-blender/scenes/toaster_clip.py` is a hand-written copy of one story. It does not read the plan files.
  Same words and shot order, but camera values, blocking and props are typed in again. This is the main gap of phase 5.

## Phase 5 minimum: make Blender read the spec
1. `tools/spec_export.mjs <video>` writes `film_spec/<video>.json`: shots (camera pose resolved to xyz, lens, start, end), props with
   world positions, character blocking per beat, word onsets. It uses the kit's own camera code, so both renderers get identical cameras.
2. `toaster_clip.py` reads that JSON for cameras and blocking, and keeps only the Blender look (materials, sky, outline) itself.
3. Same JSON drives both A/B renders. Differences in look are then the renderer's, not the staging's.

## Not in the spec yet
Narration to mouth shapes (visemes), a character registry with permanent proportions, effects events (sparks, steam), sound events.
Face and pose names exist per beat; viseme timing is not generated.
