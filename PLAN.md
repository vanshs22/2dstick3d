# Production plan: a fool-proof "Rick's Clips" engine + skill

Goal: an AI given only a story idea produces a 45-65 s short whose story, staging, camera, light, colour, sharpness and
sound match the reference channel, with **zero** character, object, scene or camera logic errors, and catches its own
mistakes with measured gates before anyone sees a frame.

## 0. Why the current output fails (diagnosed, not guessed)
| user complaint | root cause in our code | class of fix |
|---|---|---|
| frames blurry, utensils mushy | rendered 720x1280 then upscaled to 1080x1920; DOF blur (maxR 2.5) on top; utensils tiny in frame | render pipeline |
| pot overlaps the pan | `on` placement clamps each item into the stove top on its own (pan moved 20 cm into the pot); no object-object collision test | placement solver |
| camera illogical | camera keys hand-picked: a 0.7 s whip through the kitchen, 9-17° roll, mid-move frames stare at the floor/fridge; only KEY frames were checked | camera planner + per-frame gate |
| washed out / too bright | no look-match step; kitchen saturation 42 vs reference 123, brightness 129 vs 111 | measured grade loop |
| story weak | 10 s of lines, no hook → laugh → payoff → reason arc, shots not derived from beats | story compiler |
| scene logic slips (dress to the floor, lid on a stirred pot, run facing the wall…) | rules live in docs; code does not enforce them | every rule becomes a gate |

Principle for everything below: **the AI writes DATA (story, beats, shot intents); the engine turns data into frames and
refuses to render anything that fails a measured gate.** No hand-written camera numbers, no hand-placed props.

## 1. Architecture (one pipeline, five stages, each with hard gates)
```
idea → STORY (beats) → SHOT LIST (intents) → SETS (solved) → CAMERA (planned paths) → FRAMES → LOOK MATCH → SOUND → QA
         gate S          gate P               gate W         gate C                  gate F   gate L       gate A   gate Q
```
A film is one JSON file `films/<name>/film.json` that the AI fills. Scene modules are generated, not hand-written.

## 2. Stage S: story (the reference formula, enforced)
- Input: topic. Output: `story.json` with beats `hook, setup, laugh, doubters-right, clue, payoff, reason, button`.
- Use the true-story finder (STORY_FORMULA.md): 10 candidates → filter (one picture, a real laugh, visible payoff,
  simple reason, documented, fresh, safe) → fact table with 2 sources per claim.
- Script rules checked by code (`tools/story_lint.py`): hook is sentence 1 and a statement; 3.3-3.8 words/s; every
  sentence literally drawable; numbers picturable; the hero never explains; last line ≤ 12 words; no outro.
- **Gate S:** lint passes; fact table complete; every sentence mapped to a beat.

## 3. Stage P: shot list as INTENTS, not coordinates
For each sentence the AI writes intent, not numbers:
`{ say: "Mom cooked one extra pot of soup", place: "kitchen", subject: "pot", action: "mom stirs pot", shot: "insert", move: "push-in", lands_on: "soup", mood: "warm" }`
- Shot vocabulary (from the measured grammar): establishing wide, MS, MCU, insert (hero object), reaction CU,
  over-shoulder, POV, reveal. Moves: push-in (default), pull-back reveal, follow action, arc, crane, rack focus, whip
  (only to hide a staging change). One take per place 3-6 s, dissolves only at place/time changes, ≤ 1 hard cut.
- Rhythm rules checked by code: never the same size twice in a row; insert on the key object at least once per place;
  a reaction after every reveal; light changes with the beat (warm setup → cooler pivot → golden payoff).
- **Gate P:** every line covered; rhythm rules pass; every `subject` and `action` exists in the cast/prop library.

## 4. Stage W: sets that are logically solved
- **Placement solver** (replaces one-by-one placement): items on a surface are packed together (2D rectangle packing
  on the support top with margins); no two footprints overlap; items stay inside the top; kept clear zones (hob
  burners, sink, window, chair seats, walkways ≥ 0.8 m). Hob rule: one vessel per burner, centred on it.
- **Object-object collision gate:** mesh bounding volumes of every pair tested; any interpenetration = error.
- **State logic:** objects in use are in their use state (lid off while stirring, food on the board being cut, pan
  on a burner only if cooked in). Encoded as `use` states per prop.
- **Prop quality bar:** every prop that can be the subject of an insert is built at insert quality (silhouette
  readable at 30 % of frame height, bevels, two-tone material, wear); a prop sheet renders each one and a check
  compares edge density / silhouette area against a minimum. Weak props are rebuilt or replaced by a scan.
- **Gate W:** 0 collisions, 0 floating, 0 overhangs, 0 blocked clear zones, all props pass the prop sheet.

## 5. Stage C: camera planned, not hand-keyed
- **Planner:** for each shot intent, generate candidate start/end poses (from the shot type + subject + action
  side + 180° line), score each by: faces visible and three-quarter, subject size matches the shot type, must-see
  visible, foreground object for depth, no camera inside/near geometry, horizon level. Pick the best.
- **Path search:** the camera travels along a collision-free path (sampled clearance ≥ 0.4 m from geometry), the
  look-at moves along the SUBJECTS (never through empty floor), level `up` (roll 0 unless intent says drama 3-5°).
- **Timing:** the move ends on the `lands_on` word; ease with velocity peak at 40 %; 0.6-1.3 s moves; holds creep.
- **180° rule + screen direction** kept across a place; eyelines match between shot and reverse.
- **Gate C (every frame, not keys):** sample every 3rd frame of the path and check faces in frame, subject visible
  ≥ 70 %, no near-lens blocker, no camera in geometry, roll ≤ 5°, angular speed ≤ reference p90. Fail = re-plan.

## 6. Stage F: frames at reference quality
- Render native 1080x1920 (no upscale); 2x supersampled ink pass or FXAA; DOF only beyond the subject's depth band
  and never on the subject or the hero object; sharpness gate = Laplacian variance of the subject box ≥ reference p25.
- Characters: enforce body rule (garments end at knee), face shading that follows the key light, line weight heavy
  bottom-right, wedge brows, idle life + blinks, actions on words, hands on real targets (existing CARD ISSUES gate).
- **Gate F:** 0 CARD ISSUES, 0 SHOT ISSUES, sharpness pass on every sampled frame.

## 7. Stage L: look match (measured, automatic)
- Per place, render 5 stills, measure brightness, saturation, contrast, shadow area, warmth; compare to the reference
  targets (lum ~111, sat ~123, shadow area ~23 %, strong but not burnt highlights) and to the beat's mood.
- Auto-adjust exposure, grade saturation/contrast, sun intensity, material saturation in a closed loop until each
  number is within ±10 % of target. Interiors get richer wall/floor/cabinet palettes (dominant + accent colour).
- **Gate L:** all numbers inside the band, per place and per mood.

## 8. Stage A + Q: sound and final QA
- Voice untouched (user recording or TTS), music bed with stop before the twist, SFX on the actual events (stir,
  pot clink, whoosh on real moves, hit on payoff, ambience per place). Levels as now.
- **Gate Q:** run `analyze_ref.py` on our MP4; shots, moving %, push/pull mix, roll, DOF, lum, sat inside the
  reference ranges; duration = voice + tail; -14 LUFS; no frozen/black frames. Mistake list with timestamps
  (`analysis/mistakes_round_N.md`) and fixes until clean.

## 9. Implementation order (each step demoed with stills before the next)
1. **Frame quality:** native 1080x1920, DOF band rule, sharpness gate. Re-render kitchen stills.
2. **Placement solver + collision gate + use states** (fixes pot/pan, lid, clutter overlap). Kitchen + beach re-solved.
3. **Look-match loop** (saturation/brightness/shadow) for kitchen and beach to reference numbers.
4. **Camera planner + per-frame gate** (shot types, paths, 180° rule, roll, landing on words).
5. **Film compiler:** `film.json` (story + shot intents) → generated scene modules → frames. Delete hand-written ones.
6. **Story tools:** story_lint, beat mapping, fact table template.
7. **Prop quality pass:** insert-quality kitchenware, prop-sheet gate.
8. **Character body rule + face light** (dress length, light-following face shade).
9. **One full 45-60 s true story** through the whole pipeline; measure against the refs; fix the biggest gap; repeat.
10. Skill rewrite around the pipeline: the AI fills `film.json`, runs one command, reads gate reports, fixes data.

## 10. Definition of done
A fresh AI session, given only a topic, produces a 45-60 s MP4 through the pipeline with all gates green, and a
side-by-side with three reference shorts shows matching story beats, shot rhythm, camera behaviour, sharpness,
saturation and brightness within the measured bands. No logic error found by the user in a full watch-through.
