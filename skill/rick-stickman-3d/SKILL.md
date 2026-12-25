---
name: rick-stickman-3d
description: Make a 30 s vertical story short in the Rick's Clips style with the Remotion + three.js kit (`experimental/mromi_style/kit`) - real CC0 models lit by one HDRI, 2D stickman cards on top, a camera that lands on every spoken noun, about 100 words of narration (3.5 words/s, like the references), word captions. Use for "Rick's Clips style", "stickman 3D short", "2D stickman in a 3D world", or a story/explainer short in that look. The older `stickworld/` engine is not for kit videos: references/LEGACY_STICKWORLD.md.
---

## Default route for a new film (three.js pictures, no Blender render)

Read one page, `skill/rick-stickman-blender/references/START_HERE.md`, fill in one form, `skill/rick-stickman-blender/film_spec/<id>/form.py`, then:

`bash skill/rick-stickman-3d/film3d/film.sh skill/rick-stickman-blender/film_spec/<id>/form.py <work dir>`

Nothing else has to be read to make a film. The other guides are for changing the skill itself. What it may name: `bash skill/rick-stickman-3d/film3d/film.sh --list`.

The run refuses scripts with a missing part and films that shake, look down on people, cut too fast or tell nothing new for nine seconds. Show the person a moving 30 pictures a second preview and get a yes before drawing on a rented card.
On a new machine the first run installs what is missing (`film3d/setup.sh`).
One run: staging and directing (`studio/auto_direct.py`), story check, cast, models, realism gate, baked light, one picture per shot, voice, sound, final checks. It stops at the stage that fails and says why.
Open every picture. Fix the builder and never the scene, run again. Then `studio/sheets.py` makes the contact sheet and all plans. No video render before the contact sheet is approved. Renderer details: `skill/rick-stickman-blender/skills/remotion-threejs/SKILL.md`.

From checked pictures to the film: `python3 skill/rick-stickman-3d/film3d/gpu.py <work dir>/x drawn.mp4` draws it on a rented card (about 5 minutes and 0.09 USD for 30 s; it costs money, so only with the owner's yes, and it destroys the machine itself). Then `python3 skill/rick-stickman-blender/studio/final_check.py <film dir> x <out dir> --voice-model ... --earshot ... --film drawn.mp4` adds voice, sound and words and gives `film.mp4`. Look at every shot at six pictures a second before showing it.

## Studio films (stickman in a built 3D world): the order of work

Phases, in order. One failed line fails its phase: nothing after it is built. **No video is rendered before the owner approves the whole storyboard.**

1. **Facts, script, voice.** `FACTS.md` (`| F1 | true, anecdote, disputed or invented | what | source |`), `story.json` (archetype, beats tied by BUT / THEREFORE, the fact ids of each), `studio/story_gate.py <film> [words.json]`. Speak `lines.txt` (`board/voice.py ... 1.2 .14`); the word times are the clock.
2. **Art bible.** `art_bible.json`: look, worlds, a `color_script` row per line, one `why` sentence per shot, caption `emphasis` words.
3. **Stage.** `shoot.py <dir> <words.json>`: every cut .06 s before the word it shows, the camera chosen per shot, `cine.fit()` for distance. Then `studio.py cast <dir> <dir>/cast <dir> --motion`, `scenes/export_shots.py`, `film3d/logic.py` to 0 faults, `bake.py`, stills.
4. **Storyboard.** Stills into `<dir>/st`, first and last frames of moving shots into `st_a`, `st_b` (`render.mjs --stills ... --at .04` / `.96`), then `studio/storyboard.py build <dir> <spec dir>`: `board/storyboard.png`, `.md`, `.html`.
5. **Five critics**, each a fresh agent that sees none of the others and no check results (`references/VIEWER_PANEL.md`). Each writes `board/jury/<name>.json`. `studio/storyboard.py verdict <dir>`: every one must give 8 or more; a high score elsewhere does not make up for a low one. Revise and ask again.
6. **The owner.** `studio/storyboard.py serve <dir>`: step through, leave notes per shot, Approve. That writes the lock; `render.mjs --video` refuses a storyboarded film without it, or after any change.
7. **Video**, on a graphics card only after a yes: `shake.py`, `gate.py`, `studio/audio_qa.py`, 8-frame strips of each action, `tests/run_all.sh`.

Defaults for every studio film:
- **Camera:** every shot declares a `beat_intent`; it alone sets lens, path and easing (`../rick-stickman-blender/studio/cine.py`). One direction per shot, no hand-held drift.

| beat_intent | lens | camera | choose it when |
|---|---|---|---|
| `ESTABLISH` | 28 | slow pull-out, sharp | a new place or time |
| `PARADOX_HOOK` | 28, low | one push-in | the contradiction opens |
| `DOLLY_IN` / `DOLLY_OUT` | 35 | walks in or out (`move` = share) | a real change of shot size: focus, or how small he is |
| `CRANE_DOWN` / `CRANE_UP` | 30 | comes down onto it, or leaves it (`move` = metres) | into a small world, or loss |
| `PAN_REVEAL` | 35 | stands and looks on to `to` | cause, then effect, in one breath |
| `WHIP_IN` | 35 | snaps from `to` in .3 s | a jump in time |
| `ARC_ORBIT` | 40 | goes round (`move` = degrees) | a thing is being made much of |
| `RACK_FOCUS` | 50 | sharp on `to`, then the aim | a clue, then the face |
| `DOLLY_ZOOM` | 35 | the room stretches | the ground gives way; once a film |
| `ACTION_TRACK` | 35 | sideways at the walker's pace (`travel`) | somebody goes somewhere |
| `TWO_SHOT` / `OVER_SHOULDER` | 35 / 40 | creeping | two people: share the frame before any single (`ots` = whose shoulder) |
| `KULESHOV_REACTION` | 50, eye level | creeping | a face that does nothing after a big thing |
| `AERIAL_DIAGRAM`, `EXPLAINER_DIAGRAM` | 28 / 24 | from above | where things are |
| `CROSS_SECTION_CLIP` | 35 | slides across a `clip` plane, cut faces filled | inside a solid; for a whole house build it open (`cutaway` set) |
| `MICRO_DIVE`, `SUSPENSE_PAYOFF`, `COMEDY_PUNCH`, `FMB_MEDIUM_STORY`, `EMOTIONAL_STAKES` | | as named | |

`tilt` overrides the height angle (over a dish wall: 25°). Frame grown figures (1.9 m) at 40 to 65 % of the picture's height; heads of 60 % only for an earned reaction. Never three shots of one size in a row.

**Acting:** a `moves` row may set `hands`, `pos`, `expr`, and `hd` (head tilt), `lean`, `sq` (squash), `look`, `turn`; ease `toon` winds up, overshoots and settles; ease `snap` draws on every frame. Everybody breathes and shifts weight unless `alive=False`. `head3q=True` turns a side-on head toward the camera. A mouth moves only inside `quote()`.

**Look:** `tone='neutral'` keeps painted colours; world ink is on (`look={'ink': 0}` off); no film grain is needed for a painted look.

- **Poses:** nobody stands in furniture. In a bed use `pose_mode: "lying_in_bed"` (only the head on the pillow and two hands; `pos` = top of the pillow, `dir` 1 = body to the right). On a chair `pose_mode: "seated"`. List beds and chairs in the shot's `furniture`.
- **Two things in two hands:** `held` and `held2`, one per hand.
- **Animation:** figures on twos. A move that should feel alive uses ease `toon` (dip, 10 % past, settle) in a `moves` row.
- **Checks (`film3d/logic.py`):** head size and caption zone, no repeated angle or set-up, the 180 degree line, something in front and behind, no objects from the wrong era, a camera that never turns back, no travel reversed across a cut, no limb at the side edge, nobody standing in a bed or chair, the hero not hidden by furniture (`peek_gag` allows it), the shot's `hero_prop` big enough, no `near*` prop within 2 m of the lens.
- **Sound:** a music row may name `hook_mystery`, `reveal_wonder`, `micro_creepy`, `chaos_comedy` or `silence_drop`; a sound that starts below fraction 0 leads its picture by that much.

# KIT-VIDEO QUICKSTART (the only pipeline for kit videos; follow it start to finish)
Two tool folders exist and the text always names the one it means: `$SK/tools` (plan tools: new_video.sh, catalog_coverage.mjs, place_scaffold.mjs,
plan_lint.mjs, plan_build.mjs, story_lint.mjs) and `$K/tools` (gate.sh, cams.sh, stills.sh, review.sh, render.sh, ship.sh). Run everything from the repo root.

**Read these 7 in `$SK/references/`, in this order:** `DIRECTION_CHECKLIST.md` (every decision for every frame, and which check owns it), `DIRECTING.md` (what is decided every second; the gates), `PLAN_FILES.md` (the five plan files and every lint rule),
`PLACE_RECIPES.md` (start every place from a recipe; room sizes live there), `LENS.md` (focal, ots, insert), `SCENE_BUILD.md` (think, plan, light a place), `VIEWER_PANEL.md` (the review panel).
Look up only when a gate names it: `CAMERA_DIRECTION.md` (intents, moves, LANDING, MOTIVATED, LENGTH), `KIT_DIRECTING_AND_BODY.md` sections 2 to 5 (sit, reach, carry, sharpness).

```
cd /projects/sandbox/2dstick3d                                   # repo root
export PATH=/root/.cache/toolchain/venv/bin:/root/.cache/toolchain/bin:$PATH HF_HOME=/root/.cache/hf PIPER_MODEL=/root/.cache/toolchain/voices/en_US-ryan-high.onnx
export RES=720 LOOK_TIER=preview      # 720x1280 test render, cheap look. On a GPU box also GL=angle-egl (or egl|vulkan); the default GL=swangle is software
export SK=skill/rick-stickman-3d K=experimental/mromi_style/kit V=23_name   # V = the new video's folder name under $K/src/videos
```
If every still crashes with `Cannot read properties of undefined (reading 'length')` in N8AOPostPass, `LOOK_TIER=preview` is the cause (all four test authors hit it): `unset LOOK_TIER`.

1. **Write `script.txt`** (any path). One sentence per line; a line starting with `|` gets a 0.45 s beat pause before it (normal gap 0.2 s). **28 to 30 s of voice is about 100 words**
   (the voice speaks about 3.5 words/s at piper length-scale 0.86, like the references' 3.5-3.9; pauses 0.2 s, a `|` beat 0.45 s, none 0.5 s or longer). Not 210-250 words, not 55-66 s: that is the old engine.
   **Spell numbers as words** ("nineteen forty five"): `new_video.sh` refuses digits and lint `script` fails them, because a numeral cannot be timed. A true story with a TURN
   (the line that reverses the first expectation) and one joke. First sentence 12 words or fewer, no year and no capitalised name in its first 3 words (lint `hook`, `story_lint.mjs`).
2. **Voice and word times** (about 15 s): `bash $SK/tools/new_video.sh $K $V script.txt`. To use a recorded voice (yours, ElevenLabs, any TTS) instead of piper: `VOICE_FILE=<mp3|wav> bash $SK/tools/new_video.sh $K $V script.txt` (the script must be what is said; `voice_from_file.py` matches it to the recording and never edits it). Story types, three hooks and voice rules: `references/STORY_FORMULA.md` (Master skill additions; lint `voice`). What we took from the user's Master skill and what we did not: `references/MASTER_SKILL_COMPARE.md`. It copies the script to `$K/src/videos/$V/script.txt` and writes `audio/` (voice.wav, words.json,
   sentences.json, **words.txt**), `words.gen.ts` and an empty `plan/`. Check its last lines: `matched n / n`, the words that had to be interpolated, `ends X s`, and the WARNING when the voice is
   outside 27 to 31 s (edit the script, run again). Word times are held to the sentence starts (the first word of every sentence is within 0.15 s of it). **Open `audio/words.txt`**: it lists
   every word with its time and the exact ref (`the#3`) to put in `start`, `land`, `cut_word` and acting keys. A bare word means its first use; a number means seconds.
2b. **Write `plan/beats.json` now** (`node $SK/tools/plan_beats.mjs --init $K/src/videos/$V` writes the skeleton): one beat per sentence with `show`, `subjects`, `action`, `face`, `camera`, `link {kind, why}`.
   This is the storyboard; the other plan files are made to satisfy it, and lint rule `beats` fails when they do not (`DIRECTION_CHECKLIST.md` section 1).
3. **Catalog first.** Write `$K/src/videos/$V/plan/story.json` with `nouns` (every concrete thing the voice names: `{"word": "cannon", "object": "cannon"}`) and a stub
   `plan/world.json` = `{"places": {}}`, then `node $SK/tools/catalog_coverage.mjs $K/src/videos/$V --kit $K`. Each noun prints the catalog model(s) that cover it or `NO ASSET`.
   A noun with NO ASSET: change the script line, or build it from a kit prop (Teacup, Plate, Tin, Pot, Cam, Sign..., never a bare Bx/Cyl/Pl) and record a waiver in `story.json` `waivers` with a real `why`.
   The catalog is `$K/assets/catalog.json`; a model outside it fails lint `licence`.
   Missing prop (egg, fridge, jar, coin, ...)? Build it in-house with Sculta (an external GPL-3.0 tool: `npx sculta-3d`, never copy its code): write `$K/assets/src/<id>.sculta` (Z-up, real metres, `mat()` PBR factors; see the 17 examples there), run `python3 $K/tools/build_sculta.py <id>`, commit the script and `assets/models/<id>.glb`. The catalog gets a `src: "sculta"` entry; `tools/fetch_assets.py` copies the GLB to `public/models`. Then use it like any model, with `hero` when it is a hand/table prop.
4. **Places from recipes:** `node $SK/tools/place_scaffold.mjs <office|lab|kitchen|diner|street|park> --id <place> --origin 0,0 --kit $K --merge $K/src/videos/$V/plan/world.json --check`
   (once per place; give a second place another `--origin`). Room sizes, gaps and what a recipe guarantees: `PLACE_RECIPES.md`. Then rename and add the objects the story names.
5. **Write the plan files** in `$K/src/videos/$V/plan/` in this order, shapes in `PLAN_FILES.md`: `story.json` (+ `hook`, `turn`, `joke`, `waivers`), `world.json`, `scenes.json` (each scene `want`,
   `obstacle`, `change`), `acting.json`, `shots.json`. Numbers the gates enforce: **every shot is 1.2 to 8.0 s** (gate LENGTH); **3.3-3.9 words/s** (PACE); a story of 25 s or more has **one travelling take of 5 s+** (LONGTAKE); in a single or two-shot MS / MW the **head is 0.15-0.25 of the frame width** (HEADFILL); a hand/table prop an insert shows is **0.8-1.2 head heights** (PROPSCALE: `hero` in world.json). Each scene names `setPieces` (3 objects) and a `sign`; the default join is a dissolve (`story.joins`). Like the references: 8 to 14 shots in 30 s, at least one travelling take of 5 s or more that moves through two or three framings with chained eased camera keys, most joins `transition:"dissolve4"` (113 of 154 reference joins are short dissolves), a cut only for a shock or a hard reveal; the first shot is EWS, WS or FS;
   `land` is at least 3 frames before the next cut; a `faces` key at least every 1.0 s and a body key (pose, gaze, blocking, contact) at least every 3.0 s for everyone on screen;
   a scene of 4 or more shots needs a wide, a two-shot or OTS, a single and an insert (hard VARIETY; a scene of 2 or 3 shots only gets the warning COVER); every cut falls on a word or an acting key (MOTIVATED).
6. **Lint:** `node $SK/tools/plan_lint.mjs $K/src/videos/$V` (default `--kit` is `$K`; it also runs `story_lint.mjs`). Fix until `PLAN LINT: PASS`. Besides the content rules it fails what would make
   step 7 throw: `start_cut` (a shot's `start` before its cut), `cut_order` (a word ref that hit an earlier use: add `#n`), `ref` (word, `cut_word`, `pull.at_word` not in the script),
   `place_ref` (a gaze, blocking or contact target that is not in the place on screen at that time), `script` (digits).
7. **Build and gates:** `node $SK/tools/plan_build.mjs $K $V --check` (args: kit folder, then video id). It writes the generated code files (never edit them), runs plan_lint, the type check and all gates,
   and prints `PLAN BUILD: PASS` or the failing gates (about 30 s a run). Expect 8 to 20 rounds. `bash $K/tools/gate.sh $V` lists every failing group; `bash $K/tools/cams.sh $V` prints each shot's
   camera (position, lens, distance); `GATE_WARN=1` lists warnings. Fix the staging or the coverage, not the labels (gate.sh prints GAMING when only `angle`/`amount` changed).
7b. **Read the film before drawing it:** `node $SK/tools/plan_beats.mjs $K/src/videos/$V` writes `review/BEATS.md` (every sentence with its shots, who stands where, pose, face, gaze, what is near the subject,
   the lexicon words and the size change at each cut, plus quiet stretches). Fix what it shows. The direction lint rules are `cut`, `emotion`, `placement`, `depth`, `beats` (`PLAN_FILES.md`); their negative tests:
   `bash $SK/tools/direction_test.sh $K/src/videos/<a passing video>`.
8. **Look while gates still fail:** `NOGATE=1 bash $K/tools/review.sh $V` renders stills and the sheet although hard gates fail (look mode; `review.py ok` will not accept it). Gates measure boxes, not pixels:
   a black frame, a hidden noun or a floating prop passes them. Look before spending more rounds on numbers.
9. **Review (the eyes step, below):** `bash $K/tools/review.sh $V` once gates pass. Run it in the foreground (a background job dies when the call ends; 10 to 30 min at RES=720). Open
   `$K/src/videos/$V/review/sheet.jpg`, `DIRECTION.md`, `QA.md`; fill `review/review.json`.
10. **Panel and ship:** `references/VIEWER_PANEL.md`, then `bash $K/tools/ship.sh $V`; the final render is `bash $K/tools/render.sh $V out.mp4` and refuses until the review is PASS for the current plan.

**First plan, in one line each:** voice (2) -> `story.json` nouns + stub world -> catalog_coverage (3) -> recipe scaffold (4) -> scenes, acting, shots (5) -> plan_lint (6) -> plan_build --check (7) -> look (8) -> review (9).

**State of the examples (read before copying anything):**

PASSING EXAMPLE: none yet

`15_chip`, `16_ticket`, `17_frisbee`, `18_coffee` (`$K/src/videos/`) FAIL the current gates (hard fails today: 112, 224, 82 and 29; THIRDS, HEADROOM, LEADROOM, DRESS) and three of them fail plan_lint: use them only for the shape of the files.
`19_dishwasher`, `20_millends`, `21_microwave`, `22_noon_cannon` are round 1 test stories, also failing (gates met by waivers or by objects that ruin the picture, most review shots FAIL):
do not copy their gate waivers. Their friction logs are `SKILL_ISSUES.md` in each folder.
The old engine (`stickworld/`, Stage 1-8, PRODUCTION SYSTEM v3, Forma, `films/*.json`) is in `references/LEGACY_STICKWORLD.md`; none of it applies here.

## REALISM RULES (kit videos; the lint and the gates enforce them, do not look for a way around them)
Every frame is real assets lit by one HDRI, with the stickman cards on top.
1. **Assets.** Only models in `$K/assets/catalog.json` (each has `nouns` and a real height `h_m`). A story noun built as a hand-built kit when the catalog has a model fails lint `primitive_noun`;
   a model outside the catalog fails `licence`. `python3 $K/tools/fetch_assets.py` fetches and verifies the files. Forma is not part of the kit: no story noun may be a Forma object unless the catalog has it.
   Honest gaps (no door, fridge, swing set...) are in `PLACE_RECIPES.md`.
2. **Places** start from a recipe (step 4). Gate DRESS is hard: distinct dressing objects per shot, the largest share of the frame one flat surface covers, and foreground objects in some shots; the numbers are the
   constants at the top of `$K/src/engine/check/check_dress.ts` and the gate message prints them. A foreground object must not block a face (SETBLOCK): see `bash $K/tools/cams.sh $V` for where cameras stand.
3. **Story.** `story.json` needs `hook {picture, line}`, `turn {beat}`, `joke {setup, payoff}` (shot names, cuts at least 4 s apart); each scene `want`, `obstacle`, `change` (lint `story_lint.mjs`).
   The hook is in the picture in the first 1.5 s: a moving subject plus a thing that does not fit. At most 40 % of shots may just show the noun being spoken.
4. **Camera.** Physical lens fields on shots: `focal` (18/24/35/50/85/100), `fstop` (default 8: the references keep deep focus in 139 of 164 shots; open up only on a close-up), `focus`, `pull`, `type:"ots"|"insert"` (`LENS.md`). Do not use `rig:"handheld"`: the references never shake. The camera is almost never still (8 % rest): forward travel, eased in and out. THIRDS, HEADROOM, LEADROOM, MOTIVATED and VARIETY measure the
   picture, not the plan labels. THIRDS, HEADROOM and LEADROOM only look at shots whose `sub` is exactly one person; a deliberately centred single sets `symmetry: true` (it silences THIRDS only).
5. **Rendering.** `GL` (`swangle` software default; `angle-egl|egl|vulkan` on a GPU box), `LOOK_TIER=preview|final`, `RES=720` (output width; unset = 1080), `CHROME=<chrome-headless-shell>`:
   read in `$K/tools/env.sh`. A missing HDRI, texture or model fails the render loudly.
6. **Ship.** `$K/tools/ship.sh $V`: gates, review, `judged.md`, `viewers.json` (3 entries, `VIEWER_PANEL.md`), draft MP4 measure.
7. **Cast and acting.** Give every speaking character an `era`, `outfit` and `body` in acting.json (`CHARACTERS.md`; story.json then needs `year`). Visemes are generated by `$SK/tools/visemes.py` (run by `new_video.sh`); a `talk` act moves the mouth with the voice (`ANIMATION.md`). Two-handed lifts use a `both` contact on a catalog model with a `probe.grip`, sitting uses `sit_desk | sit_lean_back | sit_side` (`BODY_IK.md`).
8. **Light and look.** The final tier lights exteriors from the HDRI sun and interiors from a window rect light plus a baked probe, with a per-scene LUT, HDR bloom and optional motion blur (`MB=1`); a place needs a `window` Bx to get window light (`LIGHT_RIG.md`).

## THE EYES STEP (kit videos; read before every render)
Gates check numbers; the first tea-bag animatic passed all of them and still showed a shop nobody built, a white cube for the silk bag, a crate at the knees and a sunset behind a "night" street. So:
1. Build every place the words name, and every object a noun points at, as a real thing (lint `setting`, `bare_prop`). Every object above the floor says what it rests on (`on`; gate SUPPORT). Carried things ride
   on the hands (CARRY). Card text fits the card (CARD). An interior is a room the camera stands in: a floor big enough for every camera (CAMROOM) and nothing between the camera and a face (SETBLOCK);
   leave the fourth wall open, and when CAMROOM fails make the room deeper (see `PLACE_RECIPES.md`) or the shot tighter.
2. Before any animatic or final: `bash $K/tools/review.sh $V` renders one still per shot and per story noun and a labelled sheet. Look at every still and fill `review/review.json`: PASS a shot only when
   every question is yes (nouns visible and recognisable; place and time of day match the words; hands on held things, nothing floating; seated reads as seated; all text in frame; faces readable, nobody
   cut or hidden). BODY shots (sit, kneel, carry, hold) go on `review/body.jpg` at full size; their note starts with `body:` and says where the hips are, which way the thighs point and what the hands touch.
3. A sit reads only side-on (gate SEAT): turn the chair side-on to the camera (`ry` near +-pi/2). Use the built `Chair` and `CafeTable` kits.
4. Direct every second (`DIRECTING.md`). `review.sh` writes `review/DIRECTION.md`: read it and fill `direction` in review.json with `read:` and what you checked. One decided move per shot, 0.45 s or more,
   landing on its word (MOTIVATED, MOVETIME, LANDING). Everyone on screen has a gaze and a pose (lint `direction`). Places have what a real one has (lint `realness`).
5. Every keyword on screen (`DIRECTING.md` section 5): nouns are listed in `story.json`, in frame, in the right place, at least 4.5 % of the frame tall as said (lint `keywords`, `noun`; gate NOUNVIS).
   A held or table prop is drawn at hero size, about one head tall (the references: median 0.94 head heights over 16 props): set `"hero": 1.0` on its model (the longest side becomes one head) and a `why`; doors, vehicles and animals stay life-size. Frame singles and two-shots so a head is 0.15 to 0.25 of the frame width. Look at the frame with the noun in it, never at the plan.
6. Send the user the review sheet before rendering the animatic.
7. When your eyes see a fault a gate passed, fix the gate first (a fixture that fails on the faulty plan), then the plan.
Engine traps found this way (keep them fixed): Building facades must be loaded (`worldModels`); the night HDRI's glow reads as a sunset, so night scenes use a plain dark sky; the place switches on the
camera's cut FRAME, not the second; a character appears only in the place of their latest blocking key.

## Rules
- Original stories, characters and sets. The voice is never edited: the picture is timed to it, and every visual lands 0-3 frames before its word.
- Captions are on. Show the user the review sheet before any video render.

## Added 2026-12-16 (Drive master skill, camera grammar, finishing pass)
- **Recorded voice:** `VOICE_FILE=take.mp3` with `tools/new_video.sh` aligns a real voice to the script (`tools/voice_from_file.py`). Story lint rule `voice`: filler and call-to-action phrases, sentences over 26 words, a closer of 15 words or more.
- **Camera grammar:** soft gate HOLD (noun still on screen 0.3 s after its word), shot fields `roll` (Dutch tilt, at most 12 degrees, tension/shock/awe only) and `shift` (frame heights, -0.3..0.3), calm idle (no jitter, no restless sway: `film3d/shake.py` refuses trembling), first-frame guard in `render.sh`. Details in `references/CAMERA_DIRECTION.md`.
- **Sound bed:** sparse music box, music 14 % of the voice RMS, SFX 22 %, room tone 0.06 (`tools/kit_sound.py`).
- **Finishing pass:** `kit/tools/render.sh` ends with a light drift (brightness +-3 %, periods 3.1 s and 1.7 s) and a mild unsharp. `FINISH=0` skips it. The Remotion-side CSS filter did not reach the GPU render, so the pass is in ffmpeg. Delivery from the box is crf 18 (it was 30 and flattened the picture).
- **Checker on the toaster (30 s):** gpu14 21 of 24, gpu18 19, gpu19 19, gpu19 with the finishing pass 22 of 24 (misses: shots per minute 21.8 against 10.7-21.6; camera moving 100 % against 92-100 %).
- **Master skill look rules not adopted** (no bloom, no grade, no DOF): the A/B test showed saturation falling to 0.23-0.37, below the references' 0.41-0.55, and sharpness unchanged. See `references/MASTER_SKILL_COMPARE.md`.
- Blender version of the pipeline: `skill/rick-stickman-blender`.

## Added 2026-12-18 (shared film spec with Blender, explicit camera, GLB catalogue, determinism, QA)
- **One spec, two renderers.** The film spec (`film/<id>/*.json`, schema in `skill/rick-stickman-blender/film_spec/SCHEMA.md`) holds the cameras. `python3 skill/rick-stickman-blender/tools/spec_to_kit.py film/<id> <video dir>/takes_spec.ts` writes kit takes with explicit `eye`/`aim` (kit = x, z, −y; vertical fov = 2·atan(12.45/lens)). `Setup.eye/aim` (engine/camera/takes_api.ts, camera.ts `framing`) bypasses the subject solver, so the kit no longer chooses the distance itself. Use `SPEC_TAKES` for any A/B against Blender; keep `TAKES` (intent: subject + size + angle) for kit-native films.
- **GLB catalogue.** `skill/rick-stickman-blender/scenes/export_catalogue.py --out assets` exports every `assets_lib.CATALOGUE` kind (flat materials, z-fight offset, `check_export`) and merges them into `assets/manifest.json`. Load with the kit's GLB loader; GLBs carry no lights, so emissive parts (lamps, windows) need a light in the scene file, not in the asset. The Blender procedural variation does not survive glTF; colours match on average only.
- **Determinism.** Same inputs, same frame: no `Math.random` without a seed, no `Date`, animation as key tracks (`engine/core/tracks.ts` `trackAt`, same JSON and maths as Blender's `tools/animation_lib.py`).
- **QA before render.** `python3 skill/rick-stickman-blender/tools/storyboard_schema.py film/<id>` (every narration line has a visual event), `tools/film_spec_check.py film/<id>`; stills with `npx remotion still … --timeout=180000`; compare with `skill/rick-stickman-blender/scenes/ref_side.py … --split` (fair vs style-only pairs, with the causing component named).
- Typecheck a video with its own tsconfig: `cd kit/src/videos/<id> && npx tsc -p tsconfig.json` (the root tsconfig cannot resolve `@story/*`).
