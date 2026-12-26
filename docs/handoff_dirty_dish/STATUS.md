# Dirty Dish: handoff (branch `claude/director-films`)

Work stopped on request. Read this, then `PROMPT_FINAL_BUILD.md` (the current target) and `PLAN_APPROVED.md` (the earlier approved plan).

## Rules from the owner
- No full video render and no GPU until the owner approves the storyboard.
- `PROMPT_FINAL_BUILD.md` asks for Kaggle GPU (`kaggle_run.mjs`) after approval. An earlier session used Vast.ai; if Vast is used, destroy the instance right after the video and confirm 0 running.
- Push only to `claude/director-films`. No pull request, no force push.
- Five critics (story, camera, look, acting, blind viewer) must each score 8 or more on the final pictures. Never report a score that was not given.

## Done
| What | Where |
|---|---|
| Cycles light picture baked per interior room, read by the renderer | `rick-stickman-blender/tools/bake_sets.py`, `scenes/export_shots.py`, `rick-stickman-3d/film3d/bake.py`, `film.js` |
| Fleming's lab rebuilt (Poly Haven + shaped pieces), enamel pendant lamp, lighter grout, richer colour | `tools/lab_1928.py`, `tools/env_builders.py` |
| Taller cast (switch `tall` in the film's cast), 3/4 head, grip hand with fingers in front of the held thing | `experimental/mromi_style/kit/src/engine/chars/charparts.ts`, `rig.tsx`, `tools/kit_cast.py`, `tools/props_held.py` |
| No shutter motion blur (no striped copies); background blur set by framing | `film3d/film.js` |
| Held dish upright, smoother jelly, sculpted mould colony | `tools/dishes.py`, `film_spec/dirty_dish/shoot.py` |

Last code commit: `e7a3e70`. `tests/run_all.sh` passed at `d7760a3`; it has **not** been run on `e7a3e70`.

## Images (`images/`)
- `lab_wide_latest.png`, `lab_dish_latest.png`: 1080x1920 stills at current code.
- `push_into_dish_latest.png`: five moments of the push into the dish.
- `test_clip_d7760a3.mp4`, `compare_icepop_train_lab_d7760a3.png`: older look (before the new lamp, blur fix and mould).

## Remaining (in order)
1. **Rig** (`PROMPT_FINAL_BUILD.md` Part 1.3), tall cast only:
   - Legs: about 3.2 heads now, target 3.5 with legs seen under the coat. Idea: `T=S=0.33`, `HEAD=0.84`, `BOT=0.03`, coat `hem` times 0.3, `LEG_DROP=-0.07`.
   - Curved arms and knees: add a bow to `limbTex` (quadratic curve, three steps by elbow angle).
   - Faces: brighter head card when the film is tall (`card()` in `film.js`; the place needs a `tall` flag from `export_shots.py`).
   - Breathing and weight shift in `kit_cast.motion_list`; 5 to 8 degree lean to the prop with `lean` moves in the shot.
   - Foot lock (walk speed is `STEP` in `studio/motion.py`), 1-frame smear on fast tosses.
   - Poses: writing at desk, carrying a pan with two hands, giving medicine.
   - Look at the 3/4 head in a still (never checked).
2. **Checks:** in `logic.py` let a push into a held thing pass the limb-at-edge rule; add "at least 12 different props per room".
3. **Six rooms**, none rebuilt yet (old box versions are in `tools/sets_1928.py`): inside the dish, two-floor cutaway, dusty shelf and desk, Oxford wartime lab, hospital ward, factory. Build each like `tools/lab_1928.py`.
4. Script 210 to 225 words (draft in `PLAN_APPROVED.md`, check against `film_spec/dirty_dish/FACTS.md`), voice, recorded CC0 effects with `LICENCES.md`, captions 66 to 72 px.
5. Stage the flowing takes; build `storyboard.png`, `crops.png`, `storyboard.md`, `storyboard.html`.
6. Run `tests/run_all.sh`, `logic.py`, `gate.py`, `shake.py`, `audio_qa.py` to 0 faults.
7. Five critics, fix, re-score. Then stop for approval.
8. Update the skill guides and rebuild the skill zip.

## Known faults
- `logic.py` flags `border a limb of doctor is at the edge of the picture` on the push into the dish.
- `gate.py` and `shake.py` not run on the new lab.
- Ice Pop was not re-rendered to prove older films look the same. The blur change in `film.js` affects every film3d film; the lightmap affects every interior that is exported again.
- Only the dish grip was checked, not every held prop.

## Resume
```bash
git fetch origin claude/director-films && git checkout claude/director-films
bash skill/rick-stickman-3d/film3d/setup.sh        # installs tools and fetches the Poly Haven files
. ~/.cache/film3d/env.sh; export NODE_PATH=$(npm root -g)
cd skill/rick-stickman-blender
W=/tmp/dd7; mkdir -p $W
python3 film_spec/dirty_dish/shoot.py $W ../../docs/handoff_dirty_dish/scripts/words.json
python3 studio/studio.py cast $W $W/cast $W --motion
```
`docs/handoff_dirty_dish/scripts/` holds the scratch scripts (edit their fixed paths first): `proof.py` + `proof.sh` build the push-into-dish test, `lab.sh` renders single shots, `build7.sh` builds the whole film. `words.json` holds the voice timings; the voice audio is made again with `skill/rick-stickman-3d/board/voice.py`.

Timing on 4 CPU cores: light bake about 65 s per room, one 540x960 video frame about 7 s.

## Gotchas
- A copied `scene_specs/*.json` keeps the old `cast_dir` and characters; rewrite both.
- Do not change a shot's id without changing it in the room spec, or nothing exports.
- Card turning (`face()` in `film.js`) moves a held thing when the camera comes close; aim end keys at the turned position.
- Bake only large parts into the light picture; thin parts and leaves go black.

## Skill zip
`skill/rick-stickman-blender-skill.zip` (made with `skill/rick-stickman-blender/tools/pack_skill.sh`).
