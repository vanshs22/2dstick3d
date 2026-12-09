---
name: rick-stickman-3d
description: Make a 55-66 s vertical story short in the Rick's Clips style - 2D stickman cards (wide-ellipse head, noodle limbs, painted clothes) inside a lit, detailed 3D world, a never-still camera that lands on every spoken noun, dissolves at place/time changes, depth of field, readable in-world props, word captions, narration + music/SFX. Built on our own engine `stickworld/` (three.js + Canvas2D cards + Playwright). Use for "Rick's Clips style", "stickman 3D short", "2D stickman in a 3D world", or a story/explainer short in that look.
---

# Rick's Clips-style stickman short (engine: `stickworld/`)

**Read first, every time:**
- `references/KIT_DIRECTING_AND_BODY.md`: ENGINE A (Remotion kit, `experimental/mromi_style/kit/`) - read before every video: natural-tempo voice, one placement table, measured seats, sit/reach/hold, SEAT/CONTACT/DIRECT gates, shot-director shot list, 1080 render + texture density (no blur), real look (§6: real-size Poly Haven models, assembled buildings, reflective sea, look_check.py). Stick-armed cast only.
- `references/SCENE_BUILD.md`: think, plan, build any scene (street, kitchen, beach, ...): scene light kind, depth layout, dressing minimums, QA frame gates, and why Forma alone is not Blender quality. Read before every new set.
- `references/PLACES.md`: build ANY real place from a spec (archetypes, placement rules, 522 real models with scale checks, time/weather presets, autoCamera). Use this for every new place.
- `references/BACKGROUND.md`: what makes the sets read as 3D (contact shadows, environment light, bevels, painted textures, ink, practical lights) plus the set-building rules and match loop.
- `references/CHARACTER_QA.md`: every way a character can be wrong, and which code prevents or catches it. Includes the test scenes to run after any engine change.
- `references/SCENE_LOGIC.md`: character logic. Hands, objects, gaze, contact, continuity, and the blocking sheet.
- `references/STYLE_BIBLE.md`: the measured look (editing, camera, sizes, DOF, light, devices, sound).
- `references/STORY_FORMULA.md`: the script formula and how to find + fact-check a true story.
- `references/MOTION.md`: takes, camera moves on words, character life, render, dissolves, music/SFX, QA (the film layer).
- `references/SHOT_GRAMMAR.md`: how the camera decides.
- `references/CAMERA_DIRECTOR.md`: `web/camdir.js` auto shot planner + framing gate.
- `references/REF_STYLE_PACKS.md`: style/story/audio rules learned from the reference packs, Blender-to-Forma map.

The other references cover measurement data, sources and the old kit notes.

## START A NEW STORY (kit videos)
0. Write the script, one sentence per line (a leading `|` is a long pause), about 28 to 30 s of voice. Run
   `bash tools/new_video.sh <kitDir> <videoId> <script.txt>`: it makes the voice, aligns every word, writes `audio/` and `words.gen.ts`.
   Then write the six plan files (`story, world, scenes, shots, acting`, optional `cards`), run `tools/plan_lint.mjs`, then
   `node tools/plan_build.mjs . <videoId> --check` until the gates pass, then the review (step 2) and the viewer panel
   (`references/VIEWER_PANEL.md`). Four stories made this way (potato chip, first speeding ticket, frisbee, coffee-pot webcam) are in
   `experimental/mromi_style/kit/src/videos/15_chip` to `18_coffee`; use them as worked examples.

## REALISM RULES (kit videos; the realism plan is built into the tools, read `references/PLACE_RECIPES.md` and `references/LENS.md`)
Every frame is real assets lit by one HDRI, with the stickman cards on top. The lint and gates enforce it; do not look for a way around them.
1. **Assets.** Only models in `kit/assets/catalog.json` (80 CC0 Poly Haven models, each with `nouns` and a real height `h_m`). Run
   `node tools/catalog_coverage.mjs <planDir> --kit <kit>` before writing any plan: it lists every noun and whether a real model covers it.
   A story noun built as a hand-built kit when the catalog has a model fails lint `primitive_noun`. A model not in the catalog fails `licence`.
   `python3 tools/fetch_assets.py` (kit) fetches and verifies them. Honest gaps (no monitor, coffee maker, swing set, door, fridge...) are listed in `PLACE_RECIPES.md`.
2. **Places.** Start every place from a recipe: `node tools/place_scaffold.mjs <office|lab|kitchen|diner|street|park> --id <place> --origin x,z --room w,d,h --merge <world.json> --check`.
   Then rename/add objects the story names. Gate DRESS (hard): at least 6 distinct dressing objects visible per shot, at most 35 % of the frame one flat surface, a foreground object in 40 % of shots.
3. **Story.** `story.json` needs `hook {picture, line}`, `turn {beat}`, `joke {setup, payoff}` (shot names, 4 s apart); `scenes.json` needs `want`, `obstacle`, `change` per scene
   (lint `story_lint.mjs`, run by plan_lint). The hook is in the picture in the first 1.5 s: a moving subject plus a thing that does not fit. First sentence 12 words or fewer.
   At most 40 % of shots may just show the noun being spoken.
4. **Camera.** Physical lens fields on shots: `focal` (18/24/35/50/85/100), `fstop`, `focus`, `pull`, `rig:"handheld"`, `type:"ots"|"insert"` (see `LENS.md`).
   Gates THIRDS, HEADROOM, LEADROOM, MOTIVATED and VARIETY measure the picture (subject size, centre, azimuth), not the plan labels: a changed `angle` alone does not pass them.
   Each scene needs a wide, a two-shot or OTS, a single and an insert.
5. **Rendering here.** Env vars: `GL=swangle` (software; a GPU box sets `angle-egl|egl|vulkan`), `LOOK_TIER=preview` (cheap), `RES=720` (output width; 720 = 720x1280 test size, unset = 1080),
   `CHROME=<chrome-headless-shell>`, `PIPER_MODEL=<voice.onnx>`, `HF_HOME` for whisper. A missing HDRI, texture or model fails the render loudly.
6. **Ship.** `tools/ship.sh <video>`: gates, review, `judged.md`, `viewers.json` (3 entries; human or agent, see `VIEWER_PANEL.md`), draft MP4 measure. A final render needs a recorded draft (`review.py ok --final`).

## THE EYES STEP (kit videos; read before every render)
Gates and lint check numbers. The first tea-bag animatic passed all of them and still showed: a shop the voice named but nobody built,
a white cube for the silk bag, a glowing cylinder for the cup, a crate at the knees beside dangling arms, a clipped "1908" card, black
boxes for buildings and a sunset behind a "night" street. So:
1. Build every place the words name, and every object a noun points at as a real thing (lint `setting`, `bare_prop`). Every object above
   the floor says what it rests on (`on`; gate SUPPORT). Carried things ride on the hands (gate CARRY). Card text fits the card (gate CARD).
   An interior (place `kind` says interior, inside or room) is a room the camera stands in: it needs a floor big enough for every
   shot's camera (gate CAMROOM), and no wall, counter or shelf may stand between the camera and a face on screen (gate SETBLOCK).
   Leave the fourth wall (toward the camera) open; when CAMROOM fails, make the room deeper or the shot tighter, not the walls thinner.
2. Before ANY animatic or final: `tools/review.sh <video>` renders one still per shot plus one per story noun and a labelled sheet
   (`src/videos/<v>/review/sheet.jpg`). Look at every still and fill `review/review.json`: PASS a shot only when every question is yes
   (nouns visible and recognisable; place and time of day match the words; hands on held things, nothing floating; seated reads as
   seated; all text inside the frame; faces readable, nobody cut or hidden). `render.sh` refuses to run until the review is PASS for the
   current plan (a plan change makes it stale).
   BODY shots (someone sits, kneels, carries or holds) also go on `review/body.jpg` at full size; their note must start with
   `body:` and say where the hips are, which way the thighs point and what the hands touch (`review.py ok` refuses otherwise).
   A 270 px thumbnail hid a sitter squatting in front of a chair nobody could see, and the review passed it.
3. A sit reads only side-on: seated people are drawn in profile as the seat faces (gate SEAT fails a camera-facing sit), so turn
   the chair side-on to the camera (`ry` near +-pi/2). Use the built `Chair` and `CafeTable` kits: the Poly Haven chair scaled from
   a 2.27 m mesh drew as a thin dark frame.
4. Direct every second, not only every shot (`references/DIRECTING.md`). `review.sh` also writes `review/DIRECTION.md`: the camera's
   measured moves (push, pull, zoom, crane, track, hold, with seconds, distance and lens) and every person's change of act, face,
   gaze, seat and hands at the second it happens. Read it and fill `direction` in review.json with `read:` and what you checked.
   One decided move per shot, in one direction, lasting 0.45 s or more and landing on its word (gates MOTIVATED, MOVETIME, LANDING).
   Everyone on screen has a gaze and a pose, and a new body key at least every 3 s (lint `direction`). Places have what a real one
   has (lint `realness`: a cafe has seats, tables, a sign, lamps, cups and a window; an interior has a ceiling and a light; a car is a
   model, never a box).
5. Every keyword on screen (`references/DIRECTING.md` section 5): the nouns the voice says are listed in story.json, and each is in
   frame, in the right place and at least 4.5 % of the frame tall as it is said (lint `keywords`, `noun`; gate NOUNVIS). A prop too small
   to read gets an insert, a tighter shot, or a hero size with a `why`. Look at the frame with the noun in it, never at the plan.
   Also look for a frame whose sky or lighting differs from its neighbours (chunk-start flash) and for props black on their lower half.
6. Send the user the review sheet before rendering the animatic.
7. When your eyes see a fault that a gate passed, fix the gate first, with a fixture or check that fails on the faulty plan, then fix the plan.
Engine traps found this way (fixed, keep them fixed): Building facades must be loaded (`worldModels` lists their kits; a missing model
now throws instead of drawing nothing); the night HDRI's town glow reads as a sunset, so night scenes use a plain dark sky; the place
switches on the camera's cut FRAME, not the exact second; a character appears only in the place of their latest blocking key.

## PRODUCTION SYSTEM v3 (read before anything else; supersedes the older stage order where they differ)
The system is a small animation studio, not an image generator. Order: script -> story structure (a physical event that PROVES each beat) ->
visual direction -> **shots.json** (15 fields per shot; `node stickworld/web/shotlint.js films/<f>/shots.json` must print `shot lint OK`) ->
assets -> sets (one DISTINCT set per location) -> character animation -> cinematography -> animatic (`FAST=1`) -> final render -> edit -> sound -> QC.
- Benchmark: `references/REFERENCE_FILM_ANALYSIS.md` (13 distinct reference videos). Diagnosis of our past failures: `references/SYSTEM_AUDIT.md`.
  Full method, rig table, standards: `references/FILM_PRODUCTION_SYSTEM.md`.
- Camera: **never zoom**. Use `web/cinema.js` rigs (dolly, track, orbit, crane, over, pov, static) at a fixed lens; `CAMERA ISSUE` = lens change > 5 %,
  no foreground parallax, dolly < 0.6 m. Measured proof: lens zoom indep. motion 0.015, dolly with foreground 0.20, orbit 0.61, track of a walker 0.43
  (references 0.17-0.45). Measure any clip with `tools/ref_study.py`.
- Characters walk (`web/walker.js`: path, planted feet 0.5 mm/frame, turns to a target), react in staggered groups (`react`), perform with `perform()`.
- Worlds move (`web/activity.js`): water scroll, rocking ships, rising smoke, falling snow/rain, flags, gulls, motes, custom time functions.
- Scenes per set live in `scenes/tudor2_*.js`; copy the pattern (build set + cast + `directed(ctx, {S01: rig...})`, `frame()` = `runDirected` + life + reactions).
- Captions are burned in by `tools/film.py` (on by default); sound events come from `film.json` (`crack scrape gasp laugh murmur wind tick coin drip boom glitter splash whoosh hit waves`) with music gaps before reveals.

## Rules
- Original stories, characters and sets. Use the reference videos only for measurement and side-by-side checks.
- The voice is never edited. The picture is timed to it, and every visual lands 0-3 frames before its word.
- Captions are on by default (the refs have them).
- **No frame is rendered while a character-logic gate fails** (Stage 5).
- Show the user side-by-side stills before any video render.

## Stage 1 - Idea → Stage 2 - Script → Stage 3 - Voice timing
Same as before:
- **Ideas:** 10 ideas, each with title, hook, twist, 3 visual moments, and whether it is true, legend or fiction.
- **Script:** 210-250 words at 3.7 words/s, following `STORY_FORMULA.md`.
- **Voice timing:** `python3 tools/transcribe.py voice.wav work/voice` writes word timings (faster-whisper).

## Stage 4 - Director's pass: the film file (`stickworld/films/<film>.json`)
Write the whole film as data before any code. Use the schema at the top of `stickworld/web/blocking.js`.
1. **cast**: each character's identity, kept constant for the whole film: `outfit` (garment, colour, pattern, details),
   `hair` (`["cap", ...]`, `["bun", ...]`, …), `height`, `mustache`/`glasses`/`beard`.
2. **places**: one per location: `set` (a module in `stickworld/sets/`), `time`, `weather`, `seats`.
3. **shots**: one per camera setup, derived from `SHOT_GRAMMAR.md`. Each shot holds:
   - `words` and `cut`;
   - `props`: each with its `holder` and `hand`, or `at`;
   - `chars`: for EVERY character in the shot:

| field | must say | example |
|---|---|---|
| `at` | where on the ground (m) | `[0.8, 2.3]` |
| `stance` | what the body rests on | `stand`, `sit:bench`, `kneel`, `walk`, `lie` |
| `action` | the verb (ACTIONS key), or a new verb + `task` | `talk`, `plant`, `tieShoe` + task |
| `hands.L` / `hands.R` | the character's OWN left/right hand role | `free`, `gesture`, `wave`, `point`, `hold:<item>`, `write:<item>`, `work`, `touch:<x>` |
| `objects` | task objects and where they rest, when not simply carried | `[{item:'notepad', at:'table'}]` |
| `gaze` | who or what the head looks at | `wife`, `work`, `cam`, `book` |
| `emotion` | the face (EMOTIONS key) | `nervous`, `angry`, `focused` |
| `says` | speaking in this shot | `true` |
| `task` (new verbs only) | `body`, `tool`, `contact`, `effect` | `{body:'kneel, hands at the shoe', tool:'laces', contact:'knee on ground', effect:'loop forms'}` |

Think through every verb with the four questions in `SCENE_LOGIC.md` §1 (body, tool, contact, effect), including verbs
not in any table. Compose new poses from `pose.hands` targets, `pose.lean`, `pose.feet` and hand roles. The reach
solver bends the body to reach anything below the shoulders.

## Stage 5 - Character-logic gates (hard; all must pass)
1. `node stickworld/web/blocking.js stickworld/films/<film>.json` must print `blocking OK`. It checks:
   - roles, props and hands;
   - tools for verbs, and seats;
   - gaze targets and speakers facing listeners;
   - unknown verbs without a task;
   - continuity with the previous shot and look-ahead to the next.
2. Render each shot and read the console. The drawer's geometric validator prints `CARD ISSUES` for:
   - a hand missing its grip;
   - a floating object;
   - a zig-zag arm (elbow under 35°);
   - a hand inside the head;
   - off balance;
   - feet off the ground;
   - a target out of reach.

   Zero issues are allowed.
3. The renderer prints `SHOT ISSUE` for two characters inside each other, a character inside an object, a face cut by the frame edge, or a caption over a face. Zero issues are allowed.
4. Look at the frame, check the visual checklist in `SCENE_LOGIC.md` §8 and the LOOK list in `CHARACTER_QA.md` §H, and fix what they find.
5. Hands in poses use named LANDMARKS (`side, hang, hip, belly, chest, cross, shaft, front, reach, point, present, shoulderUp, lap, overhead, wave, chin, mouth, forehead, ear, cheek`), never pixel guesses, unless the target is on the ground.

## Stage 6 - Sets, world and shots
- A place is built ONCE in `stickworld/sets/<place>.js` from `scenes/props3d.js` (real 3D buildings, cars, signs,
  trees, benches, lamps, fences, brooms, barrels, crates…) and `scenes/lib.js` (painted textures, lanterns, snow,
  grass). Every shot in that place uses the same set, so continuity is automatic.
- Dress the set for the whole film: props needed in later shots (a sign, a hole, a counter) exist in the set and
  change state per shot.
- A shot module (`stickworld/scenes/<shot>.js`) does the following: build the set, `placeCast(resolve(film, i))`, set
  the camera, then `stage(card, sx, headW)` to hit a target framing. Last come DOF, ink, bloom, grade and captions.

- **Shot brief before any camera** (write it as a comment in the shot module): who is in the shot, what they DO, and
  which objects prove it (`mustSee`). "Mom cooks" means the pot, the hob and the spoon in the pot are in frame and
  readable. Then call `autoCamera(cards, { shot, prefer, mustSee, bounds })`. It must print score < 10 and no
  `MUST-SEE … only N % visible`. Subjects more than ~1.5 m apart get TWO shots (one per subject + its kit), not one wide.
- A working character is staged BESIDE the thing they work on, body turned to it, cheated to the camera (a cook at
  the hob's end, not with her back to us in front of it). `allowBack` only when the story wants a back view.
- Realism checklists for kitchens, beaches and any new place: `references/PLACES.md` §1b and §7.
- Prop readability gate: close-up sheet of the place's dressing (`scenes/props_kitchen.js` pattern). Every object must
  be nameable from its silhouette and be in its in-use state (`PLACES.md` §8) before any story frame is rendered.

## Stage 7 - Frames first, compared side by side
- Render: `cd stickworld && node render.mjs <shot> <frames>` (EXP=exposure).
- Compare: `python3 compare.py ref.png ours.png out.jpg` prints luma, contrast, saturation, warmth, DOF index, edge
  density and the hue/sat histogram correlation. Fix the largest gap first.
- Send every comparison sheet to the user. Video rendering starts only after frames pass by the numbers AND by the
  user's eye.

## Stage 8 - Motion, video and sound (after stills pass) - see `references/MOTION.md`
- **One take per place**: a scene module `scenes/<film>_<place>.js` whose camera keys come from clean `autoCamera()`
  poses and land on narration words (`beat(words, 'soup')`). Push-in by default; travel between subjects inside a place
  (pull-back + arc, push-in); never still (holds creep); `ctx.life()` on every visible character; actions switch on words.
- **Stills of every key AND every mid-move** before the full render. Mid-move frames catch floor-staring cameras and
  travel through people.
- Render each take as a frame range (`node render.mjs <scene> 0-198 out/<film>`); neighbouring takes overlap 4-7 frames
  = the dissolve. ~5-15 s/frame on CPU: run takes in parallel in the background.
- `python3 stickworld/tools/film.py stickworld/films/<film>`: dissolves, synth music (stops before the twist) + SFX
  (whoosh on moves, hit on the payoff word, ambience), music -12 dB under the voice, -14 LUFS, QA report.
- Analyse the MP4 with `tools/analyze_ref.py` like a reference and fix the biggest gap. Worked example: `films/soup/`
  (10 s: kitchen take with 3 subjects -> dissolve -> beach reveal).
- No voice? Piper TTS offline (`references/MOTION.md` §2). Find stories with the method in `STORY_FORMULA.md` (true,
  two sources per claim).

## Engine map (`stickworld/`)
| file | what |
|---|---|
| `web/char.js` | character system: skeleton + IK, reach solver, ACTIONS, EMOTIONS, outfits, HAIR, PROPS (hand-held), ITEMS (object-first, grips/tips/points), geometric validator, seeded face asymmetry |
| `web/blocking.js` | director's sheet resolver + blocking/continuity validator (CLI) |
| `web/main.js` | renderer: cards (contact shadow, lantern lights, FX), `placeCast`, `stage`, ink pass, DOF, bloom, grade, captions |
| `scenes/props3d.js`, `scenes/lib.js`, `sets/` | world builders and shared places |
| `scenes/logic.js`, `scenes/cast.js` | test sheets: object tasks and every action (run after any char.js change) |
| `render.mjs`, `compare.py` | frame render (Playwright, swiftshader OK) and side-by-side metrics |

## After changing `web/char.js`
Run both test sheets: `VW=1250 VH=620 node render.mjs logic 0` and `VW=1600 VH=1280 node render.mjs cast 0`. Every
case must print OK except the deliberate `BROKEN` case, which must print its issue. Look at both sheets.

## Optional Forma assets (procedural props)
Parameterised crates, barrels, piers, buildings, doors, furniture, lamps, ropes via `stickworld/forma/` (README there). Optional: with no Forma install everything falls back to the existing props. In a place spec add `forma: 'crate', fp: {...}` next to the normal `prop`. Prefer the scanned ship over the Forma ship. Results and limits: `stickworld/proof/FORMA_HARBOUR.md`.

## Real-world rendering (v4) - read `references/REAL_WORLD.md`
Photo PBR textures + HDRI sky/sun + scanned CC0 models on Forma geometry (`tools/fetch_real.py`, `web/realEnv.js`); fixed grade with contrast; measure the look against the refs with `tools/compare_ref.py` (contrast >= 0.16, highlights >= 0.015, motion >= 0.09) before showing anything. 30 s stories: `scenes/storyI_lunch.js` (time-function actors + 10 moving-camera shots). Known gaps are listed there: one location, no foreground dressing, flat cards.
