# Stickworld engine v2: root causes, architecture, results, limits

Honest status first: QC passes on all three films, but a QC pass is not approval. Contact sheets still show weaknesses (listed under "Known failures"). Nothing here is claimed as finished cinema.

## 1. Root-cause analysis (ranked)

| # | Root cause | Symptom it produced | Fix |
|---|------------|---------------------|-----|
| 1 | Scenes hardcoded the deck height (0.41) while the measured pier top is 0.91; the pier prop's `userData.top` was wrong | every character sunk 0.5 m into the deck / floated | `web/world.js`: surfaces are scanned from the real meshes. Root y comes only from `World.height()` |
| 2 | Pose `bob` and crouch moved the card (and so the soles) | hovering / sinking when idle or hiding | root = sole of the feet; bob and drop lower the hips inside the drawing only |
| 3 | Shots were solved against t=0 positions, not where the actors will be | cameras aimed at hull / empty water, subjects missing | `world.at(t)` time-aware world; track shots solve start and end |
| 4 | Crate "following the hands" was a scripted curve | box not at the hands, hide spots only valid for one instant | shared timeline: objects with carrier/drag bindings, grips attached after redraw using real hand anchors; `hideSpot` samples the guard's eye over the whole beat |
| 5 | Travel time overlapped neighbouring beats | peek hijacked by the lift walk, teleport-like jumps | synthetic pre-walk events: travel time is story time (~1.4 m/s) |
| 6 | Stale `walk` actions when stationary | walking in place | idle walk/carryWalk become `stand` when not moving |
| 7 | Camera clearance only tested props, not terrain or foreground movable props | camera under dunes/rocks, giant crate in the lens | `makeClear` terrain check (surface under the lens), movable props count as foreground bodies, no unchecked last-resort frames |
| 8 | **`makeWorld` never set `refY`** (found late in this pass): `W.height()` default compared against `undefined` and returned 0 | actors at y=0 in the deck scene during some frames; guard sunk 50 cm in QC | `refY: o.refY ?? 1.5` |
| 9 | QC itself had bugs | false yaw jumps (look-calibration frame drawn first with `ctx.time` overwritten), clip-name mismatches, hidden-behind-cover counted as "empty" | `main.js` restores `ctx.time`, `qcreport` dedupes frames, has an equivalence map, counts in-frame characters |

## 2. Architecture (what changed)

- `web/world.js` (new): one spatial truth. Surfaces (measured), obstacles (boxes, cover/blocks), water predicate, `height`, `place`, `snap`, grid A* `route` (binary heap, string pulled), `coverSpot`, `occluded`, `footContact`.
- `scenes/film_lib.js` v2: narration -> events -> micro-beats -> plan -> solved cameras -> per-actor motion segments. Shared timeline: `actorAt`, `objAt`, `w.at(t)`.
- `web/director.js`: action-centred shots (headFrac per kind), track shots, fallback chain (reaction -> action -> insert), clearance rules, drops a shot that cannot be framed instead of shipping a bad one.
- `web/semantics.js`: frames for speak/point/push/put/signal/follow, dialogue expansion, long-walk splitting. Deterministic rules only (no LLM hook yet).
- `web/clips.js`: carryWalk, putDown, dragWalk, pushWalk, signal, listen.
- `web/qcx.js` + `tools/qcrun.sh` + `tools/qcreport.mjs`: measured per-frame state (feet vs surface, hands, grips, head size, occlusion, hidden-from-threat, camera in obstacle) and the report.
- `tools/audio.py` + `assets/sfx/`: SFX derived from the measured QCX actions (steps while walking, thud on lift/put-down, gasp on startle), mixed with ambience. Sources: Openverse/freesound (`assets/sfx/CREDITS.md`).
- `tools/mkfilm.sh`: HQ render (720x1280, 4 chunks) + audio mux.

## 3. QC results (measured, final code)

| Film | Frames sampled | Verdict |
|------|---------------|---------|
| D stealth pier (31.1 s) | 156 | PASSED (0 failing checks) |
| E dialogue, counting house (19.3 s) | 99 | PASSED |
| F object drag, beach (13.4 s) | 69 | PASSED (1 warn: one 137 deg yaw step at f42) |

Checks: foot hover/sunk > 4 cm, grip error > 0.18 m, head > 42 % of frame, frozen pose >= 1.5 s, empty / object-only camera, yaw jump without cut, story clip vs plan.

## 4. Known failures (visible on the sheets, not caught by QC)

- D: wide track shots in the carry section keep the pair small with ~55 % empty sky/black; two shots frame a flat ship hull; the last shot is small.
- F: the crate fills the foreground in the pull shots; kid1's head is large in two reaction/OTS shots; last 3 s are a static hold; the rope is a thin stick.
- Hand contact is image-space (2D billboards): grips are within ~0.2 m of the hands, not real IK. Lifting is a pose plus attached prop, not a physical lift.
- Event parsing is rule-based. The LLM hook and the intent/cause/consequence schema from the directive are NOT implemented.
- Not built: art-direction presets and set dressing helper, location transitions, rendered-frame visual QC (glare, empty-sky %, beat-rate), audio sync QC (only event-derived SFX), voice/dialogue audio.
- Audio on E reuses the harbour ambience (wrong for an interior) and F uses it too (acceptable on a beach).

## 5. How to run

```
tools/qcrun.sh filmD_stealth 933 6 d_qc      # measured QC, exit code = verdict
bash /tmp/seq.sh filmD_stealth d9 933 9      # (local helper) FAST contact sheet
tools/mkfilm.sh filmD_stealth 933 d 31.1     # HQ video with SFX
```
