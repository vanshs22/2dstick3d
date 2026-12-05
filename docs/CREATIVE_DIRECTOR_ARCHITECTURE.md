# Creative director architecture (what exists, how to use it, what is missing)

Existing modules are reused, not rewritten. Each entry: input -> output, constraints.

| module | file | in -> out | status |
|---|---|---|---|
| Composition / camera director | `web/cinema.js` rigs + `choreo.js` presets + `composeCam` | rig spec `{rig, from, to, look, look1, fov, move}` or a subject+framing preset -> `t -> {pos, look, fov}` | works; raw rigs used for A/B; **look1** (interpolated look-at) is the key control for subject-to-subject moves |
| Shot planner | `scenes/tudor2_lib.js directed()` + `ctx.shots` | list of shots with t0/t1 -> lint (`CAMERA ISSUE`) + runtime switcher | works; no automatic planning from narration |
| Character choreography | `char.js ACTIONS`, `motion.js perform(track,t)` | track `[ {t, action, emotion, dur} ]` -> action blend, emoMix, overlap | works: anticipation, overshoot, follow-through; arm IK folds on a few actions (see audit #7) |
| Crowd director | `web/crowd.js directCrowd` (unused in final B: hand-staggered tracks gave better timing) | members + kind -> delayed reactions | works, needs richer gestures |
| Eyeline director | `main.js` `spec.lookAt` (array / fn(t) / card name) | target -> body yaw + pupil gaze, `lookCheat` blends toward lens so faces stay readable | works |
| Object continuity | `props_harbour.liftRig` | derrick + hook + load -> tackle, sling, strapping, haul line to crew, pendulum with lag | works for hoisted loads; one rig, not general |
| Lighting director | `web/lightrig.js` (coldDawn, goldenHarbour, lanternHold, tropicalNoon, countingHouse, interiorSoft) | name + subject -> lights/shafts | works; sunrise/night/ice rigs not added this round |
| Visual concept director | `STORY_ENGINE.md` (method) | narration line -> 7 questions -> sequence | **method only, no code** |
| Transition director | `film.py` xfade | | not exercised |
| Render QA | `web/qc.js` + `render.mjs QC=1` | frame -> per-character pixel bbox, head circle, crop/overlap/obstruction, eyelines, thirds overlay | new, see VISUAL_QA_STANDARD.md |
| Animation lint | card lint in `char.js` (zig-zag, hand-in-head), `motionGate` (POP/SLIDE/FROZEN) | | works |

## Using it for a new sequence
1. place cast with `mk(...)` in *screen terms* (remember +x is screen-left when the camera looks along +z); 2. give each person a `perform` track with staggered times and a `lookAt` that retargets; 3. write shots as dolly/crane rigs; when the camera starts where the last shot ended, the cut is a bridge; 4. run `QC=1 FAST=1 node render.mjs <scene> 0-N:6 out/x`, read the overlay sheet, fix, then render final quality.


## Added: web/director.js (narration -> film)
| function | job |
|---|---|
| `parseBeats(text, world)` | sentences -> `{kind, actors, object, emotion, dur}` via lexicon (`LEX`), groups and aliases from the world |
| `planShots(beats, opts)` | progression per kind (`STAGES`), first shot always establishes, neighbours never repeat size/bearing, reactions rotate through the cast |
| `resolveShots(plan, world)` | camera from subject + cause: scored search, `makeClear` (rays, clearance, body-in-front), fallback chain, dropped shots hold the previous one |
| `buildTracks(plan, roles)` | per-actor key tracks for `motion.perform`: staggered onsets, different peak actions per rank, instigator first |
| `crewCycle` | phase-offset pulling cycles |
A scene only supplies its WORLD (`head`, `centre`, `size`, `clamp`, `clear`, cast, props). Test A2 (harbour hoist), B2 (merchants) and C (Calcutta) use the same director with different worlds.
