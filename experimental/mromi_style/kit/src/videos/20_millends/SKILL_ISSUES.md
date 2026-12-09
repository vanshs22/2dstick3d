# SKILL_ISSUES: test of skill/rick-stickman-3d by authoring `20_millends` (Mill Ends Park)

Author: an AI that read only `skill/rick-stickman-3d` and the four worked examples (plus engine source when a gate message was not enough, which is itself issue 9).
Every entry: what I tried, what happened, what the skill said, what I wished it said. Ordered roughly in the order I hit them. Severity: **B** blocked/lost many cycles, **M** wasted time, **m** minor.

Work log in numbers: voice + plan in about 1 h; then **18 `plan_build --check` cycles** to get `GATES: PASS` (440 hard fails on the first build, 1 on the 17th). During those 18 cycles I could not look at a single frame (issue 6).

---

## 1. (B) The skill is several skills glued together, and nothing says which one is current
- Tried: read `SKILL.md` top to bottom and "followed it".
- Happened: it has (a) the kit pipeline (START A NEW STORY, REALISM RULES, EYES STEP), (b) "PRODUCTION SYSTEM v3" for a different engine (`stickworld/`, `films/*.json`, `shotlint.js`, `render.mjs`, `film.py`), (c) "Stage 1 - 8" with 210-250 word scripts and 58-66 s, (d) "Engine map (stickworld)", (e) "Real-world rendering (v4)". The header says "Make a 55-66 s vertical story short", the brief and the plan schema say 30 s. Section v3 says "supersedes the older stage order where they differ". It never says it does not apply to kit videos.
- Same trap in the references: `SCENE_BUILD.md` §4 says "Generate geometry with Forma (`node forma/cli.mjs gen ...`)" and "street: ... 2 or more cars", which contradicts the catalog-only rule (REALISM RULES 1). `KIT_DIRECTING_AND_BODY.md` §1 says to write `place.ts`, `solids.ts` by hand; the plan pipeline generates them. `PLAN_FILES.md` says "five plan files", `SKILL.md` says "six (cards optional)".
- Wished: one page "Kit video, start to finish" with exact commands and cwd, and every other section marked `ENGINE B, do not use for kit videos`. Delete or fence the dead pipelines.

## 2. (M) Commands have no working directory, and `tools/` means two different folders
- `SKILL.md`: "`bash tools/new_video.sh <kitDir> <videoId> <script.txt>`", "`node tools/plan_build.mjs . <videoId> --check`", "`tools/plan_lint.mjs`", "`bash tools/gate.sh`", "`tools/review.sh`". `new_video.sh`, `plan_lint.mjs`, `plan_build.mjs`, `place_scaffold.mjs`, `catalog_coverage.mjs` are in `skill/rick-stickman-3d/tools/`; `gate.sh`, `review.sh`, `stills.sh`, `render.sh`, `review.py` are in `kit/tools/`. The text uses the same `tools/` prefix for both.
- `plan_lint.mjs` without `--kit` falls back to `/tmp/rk/animated-shorts-kit/code` and exits 2 (`no .../ph_dims.ts (pass --kit <kitDir>)`). `PLAN_FILES.md` documents that default as normal. `story_lint.mjs`, `catalog_coverage.mjs` need different flags (`--kit` required for coverage, not accepted by story_lint).
- `new_video.sh` takes the script path but wants the video dir to be creatable; it does not copy `script.txt` into the video dir, so the deliverable `script.txt` is the author's job.
- Wished: a table "command / run from / what it needs" and a single wrapper (`kit/tools/new.sh`) that sets `--kit`.

## 3. (M) Script length: 28-30 s vs 55-66 s vs 30/45/60
- `SKILL.md` header 55-66 s; STORY_FORMULA "210-250 words, 58-66 s"; step 0 "about 28 to 30 s"; `story.schema` `length` "Seconds. 30, 45 or 60 for a story." The voice for my 84 words ended at 29.06 s. Nothing checks that voice length matches `story.length`, so a 24 s voice with `length: 30` would pass lint.
- Wished: one number, and a lint `length` rule that compares the last word end to `story.length`.

## 4. (B) The four worked examples fail the current gates
- I ran `gates.ts` on them: `17_frisbee`: 16 DRESS, 5 THIRDS, 3 HEADROOM, 1 LEADROOM. `16_ticket`: 17 DRESS, 13 LEADROOM, 8 THIRDS, 3 HEADROOM, 1 DIRECT. They use none of the newer shot fields (`focal`, `type`, `symmetry`, `fg`), and their `acting.json` faces are the same 4-6 expressions cycled every 0.8 s for 30 s regardless of the story (this is what satisfies `face_gap` and I copied the idea).
- SKILL.md: "Four stories made this way ... use them as worked examples." They are good for file shape only; no example shows how a plan passes DRESS (6 objects, 35 % family, foreground in 40 % of shots), THIRDS or CARRY.
- Wished: rebuild one example so it passes, or say "these predate the realism gates".

## 5. (B) Gates cannot be tuned without pictures, and pictures are refused until gates pass
- `stills.sh` and `review.sh` run `gate.sh` first and exit on any hard fail. The first build had 440 hard fails; every DRESS / FGBLOCK / NOUNVIS / SETBLOCK fix was decided from numbers. SKILL says the opposite ("Look at the frame with the noun in it, never at the plan", "When your eyes see a fault that a gate passed, fix the gate first").
- Consequence: I satisfied DRESS by adding patches of four ground materials (meadow, sand, plaster, brick) so no family exceeds 35 %. That is a metric fix; whether the place now looks like a real median I only learn after the gates pass (STORYBOARD.md has what I then saw: it did not look like a real median).
- Wished: `stills.sh --even-if-gates-fail` (clearly marked "not a review"), or a cheap wireframe/box preview.

## 6. (M) Gate output is hard to act on
- Take names do not match shot names: shot `s1` reports as `s10`, `s11`, `s11~`; shot `s14` as `s140`, `s141`, `s141~`; shot `s10` is `s100`... `s10` (the first chunk of shot s1) and shot `s10` are different things. Not documented. The only location is a frame range.
- Messages say what failed but not why: `CARRY ... 0.15 m from youngman's hands`, `NOUNVIS sapling ... outside the frame` (the camera was 7 units behind the object because I had set the object's `p` to z 0, see 11), `FGBLOCK youngman covers 100 % of the frame` (the camera was inside a tuft I had placed), `DRESS "55 % of the frame is brick: dress the wall (shelves, window, door, pictures)"` (an outdoor ground; the advice is for interiors).
- To diagnose I read engine source (`check_dress.ts`, `check_framing.ts`, `check_set.ts`, `plan.ts`) and wrote three throwaway scripts (`work/sb2/cams.ts`, `fg.ts`, `fgsearch.ts`) that print each shot's camera and the DRESS foreground coverage. That is outside "the skill alone is enough".
- Wished: `tools/explain.sh <video> <take>` printing camera position/lens, the objects each gate looked at and the numbers.

## 7. (M) DRESS foreground rule cannot be met by tele inserts; I met it by brute force
- Rule: an object within 0.9 kit units of the camera covering 3 % of the frame in 40 % of shots. Tele inserts (100 mm / 85 mm) put the camera 5-7 units from the subject; any object near the lens covers the whole frame (`fg = 1.000` for my soldier insert). Wide shots share one camera corridor with the inserts, so an object placed for one shot blocks another.
- I wrote `fgsearch.ts`: for every candidate (x,z) it ray-tests all 14 shots x 3 samples and prints positions where one trash can/hydrant/lamp covers 3-40 % in the target shot and under 8-22 % in all others. That found 5 positions. A human would not do this and a real set does not need a hydrant 0.6 u in front of each camera.
- The test is on the loose boxes (a model box is a cube of its height), not on pixels.
- Wished: say that the foreground rule is about wide/medium lenses and exempt `insert` shots; give the author the camera corridor.

## 8. (M) Recipe `street` conflicts with the SETBLOCK/OCCL gates
- `place_scaffold.mjs street` puts `facade_near/far` at x = -7/+7 with a model box that is a cube from the 17-29 m height (8x10x8 and 14x17x14 units, centred on the facade). The far box covers x 0..14, z 8..22: the whole right half of the street. Every person standing at x > 0 was reported "face is behind median_facade_far" (SETBLOCK, 20+ hits on the first build). Also `lamp_2` (z 20), `car_1` (z 22), `barrier_1` (z 24) sit where the cameras stand (CAMIN, SETBLOCK).
- I moved the facades to z = -3 behind the cast and deleted lamp_2/car/barrier/trash. `PLACE_RECIPES.md` says the recipes "pass"; it only tests `--check` shape, not gates.
- Wished: recipes that pass the gates for a default two-person shot.

## 9. (M) Lint `keywords` forced renames; `bare_prop` collides with "honest gaps"
- `keywords`: the spoken word "post" (lamp post) matched my sign-post id, "toy" matched `toy_soldier`. I renamed ids (`pole`, `soldier`) instead of adding nouns because "toy" is an adjective. That is the lint working against its purpose.
- `bare_prop` for nouns with no catalog asset (fence, toy soldier, bazooka). `SKILL.md` REALISM RULES: "a noun with no real asset blocks the story" (PLACE_RECIPES quoting the plan: "nothing silently falls back to a box"); `PLAN_FILES.md` lint 10: "Waive with {rule: bare_prop, key, why}". I waived three (`median_fence_s`, `median_soldier`, `median_bazooka`) with a plain reason (no catalog asset, hand-built Cyl/Bx at hero size). I could not tell if the intended answer was to change the story. `catalog_coverage.mjs` prints `NO ASSET` for 4 of 10 nouns (Guinness, fence, soldier, bazooka) and exits 0.
- Also lint `setting` flagged "room" in "no picnic room" (meaning space). I waived it with the reason `'room' means space`; it is the case the skill describes, but I would rather have re-recorded the line (20 s). A hint "rephrase the script" in the lint message would help.
- Wished: a decision table for "story noun with no asset": rewrite the line / waive / build a kit prop.

## 10. (M) Objects that appear and carried objects: undocumented limits
- The story needs a tree that is gone, then replaced, then "lying beside it". Models and `Cyl` take only `ry`: no tilt, so nothing can lie on its side. I changed the picture to "standing beside it".
- To make something appear at second T there is only `path` (hide it far away until T). `Tin`/`Plate`/`Ticket` have `vis`, models do not. A `path` object cannot be carried (path wins over `moved`), so each carried thing needs two objects. A path object's `ry` follows its heading, so an object that "arrives" from z = +60 is turned 180 degrees (this made my first camera frame the back of the model).
- `PLAN_FILES.md` says "the camera boxes and NOUNVIS use the real position". In the engine the camera box uses the static `p`, NOUNVIS/SETBLOCK/DRESS treat a path-hidden object as present at that `p` at all times (the parked fence panel hid the sign in NOUNVIS before it existed). I lost three cycles because I left `p` at z 0.
- Wished: `appear`/`vanish` times on any object; document that `p` must be the resting position.

## 11. (M) CARRY gate only works for a standing carrier
- Hook idea: a thief runs away with the tree. With `hand: both` the CARRY gate failed at 0.14-0.18 m for every walk/run/carry pose; it passed only with constant blocking (all four examples carry while standing still: `15_chip` plate, `16_ticket` ticket, `17_frisbee` disc). The skill documents the carry gait (0.149 u/s) but not that moving carriers fail the gate.
- Result: my hook is "a man standing guiltily beside the ring holding a tree" and he walks away only after the tree is set down.

## 12. (m) THIRDS/HEADROOM/LEADROOM only check shots with exactly one person and nothing else
- `check_framing.ts`: `single = s.sub.length === 1 && !s.sub[0].includes(':')`. Adding `+prop:x` to a person's `sub` exempts the shot. SKILL says "hard in single CU, MCU and MS shots". There is no field to move a single subject off the centre; the only documented answer is `symmetry: true`, which exempts THIRDS only. I used person+prop subjects where that is honest (Fagan and his ring) and one centred symmetric single (the Briton, to camera).
- Wished: say so, and add `offset` for singles.

## 13. (m) Cast is a name list with no description
- `acting.who` is one of 12 names (`goldman`, `preacher`, `rancher`...). Nothing says what they look like or which suit a period. I chose by guess and learned the look only from the first still (see STORYBOARD.md).

## 14. (m) `new_video.sh` output
- Prints `matched 76 / 84` with no explanation. Word times are rough: the first word starts at 0.00 s although the voice starts at 0.35 s; "So" is 24.28-25.38 s (1.1 s long, the real onset is about 25.2 s); "a" is 0.04 s. `hook` lint, `LANDING`, `MOTIVATED` all use these times.

## 15. (m) `review.py` writes `src/_review.ts` into the shared kit
- Two authors running `review.sh` at once collide: `FileNotFoundError: .../kit/src/_review.ts` (my first call died with a Python traceback when another run deleted the temp file). Use a per-video temp name.

## 16. (m) LENGTH rule is stated three ways
- `CAMERA_DIRECTION.md`: LENGTH 1.2-3.0 s (aim 1.5-2.5); `DIRECTING.md` §7: "shots last 1-5 s ... held longer than 3 s fails LENGTH"; `KIT_DIRECTING_AND_BODY.md`: 1-5 s. I kept every shot at 1.4-2.9 s and never learned which is true; the gate printed 94 warnings (EDGE, SHOTLEN, MOVING, SCREENDIR...) and none says what to do with them.

## 17. (B) GATES: PASS and the pictures are still mostly unusable (the main finding)
- After 18 cycles: `GATES: PASS hard=0`, `plan_lint PASS`, `plan_build --check PASS`. The first look at the stills (`review/sheet.jpg`, `review/stills/`) showed **12 of 14 shots FAIL the skill's own review questions**:
  - `s10` renders **completely black** (9 KB PNG, only the caption). No gate saw it.
  - `s5`: a trash can covers 85 % of the frame. It is the foreground object I added for the DRESS rule; the gate counts it as a pass.
  - `s1` (the hook): the stolen tree is a few twigs on his shirt, and the shot is a CU of his face, not the FS in the plan.
  - `s4`: the flowers the narrator names are not in anyone's hands; `s8`, `s9`, `s12`, `s13`: the sapling, the fence and the soldier are hidden in grass blades or blurred away, although NOUNVIS passed for all of them.
  - the "two-foot circle" reads as a 2.4 x 1.9 unit raised flower bed (my four ground patches with a brown side), the hook's picture contradiction is not in the frame.
  - background buildings are floating facade panels with sky between them (the trap `KIT_DIRECTING_AND_BODY.md` §6 warns about: "modular_urban_apartments_facade placed whole read as loose window panels"). The `street` recipe in PLACE_RECIPES does exactly that, and DRESS counts those panels as dressing.
- So the numeric gates (NOUNVIS, DRESS, CROP, OCCL, FGBLOCK, SETBLOCK) measure loose boxes, not pixels. NOUNVIS ("4.5 % of the frame tall, not behind a kit box") cannot see grass (a `Scatter` is not a kit box), a lens-blurred noun, or a hero object hidden by a model's cube box (models are ignored by design: "a model's box is loose"). The skill's rule 7 ("when your eyes see a fault that a gate passed, fix the gate first") is the right rule; it does not tell the author that this will happen on most shots.
- Wished: a gate that renders (or at least z-buffers) each noun shot and counts visible pixels of the noun; a black-frame check on the review stills; run the review images BEFORE the numeric gates.

## 18. (B) `LOOK_TIER=preview` (cheap look) crashes the renderer; and a review takes 26 minutes
- With `LOOK_TIER=preview` (SKILL.md REALISM RULES 5: "`LOOK_TIER=preview` (cheap)"), `tools/env.sh` adds `--props={"exp":"preview"}` and every still dies with `TypeError Cannot read properties of undefined (reading 'length')` at `three.module.js:12939` via `N8AOPostPass.render`. `review.sh` swallows that: it printed `ls: cannot access build/20_millends.review/*.png: No such file or directory` and then `review: 25 stills -> .../sheet.jpg` as if it had worked (the sheet had no pictures). I checked with the same bundle: no `--props` renders, `--props={"exp":"preview"}` crashes, also on another author's bundle (19_dishwasher) that had rendered fine at 15:22.
- I re-ran `review.sh` with `LOOK_TIER` unset: 25 stills in 25 min 52 s wall (user 3 min; machine was shared). Each `stills.sh` call rebundles (3-10 min), so a fix-and-look cycle is 30 min; 18 gate cycles took the same time as 1 look.
- Also: a `nohup ... &` review was killed when my tool call ended (the shell is sandboxed per call); not the skill's fault, but "run in background and poll" does not work here.
- Wished: `review.sh` must fail loudly when no PNG was written; fix or remove `preview`; reuse the bundle (`build/<video>`) across calls.

## 19. (m) DIRECTION.md attributes held objects to the wrong people
- `review/DIRECTION.md` at 0.00 s lists "goldman: ... hands carrying median_sapling_stolen", "rancher: ... hands carrying median_sapling_stolen", "preacher: ... hands carrying ..." and from 3.5 s everybody "carrying median_flowers_bunch". Only the thief (then Fagan) holds them. The skill tells the author to read this sheet and check "the hands touch what the words say"; with this bug the check is meaningless.

## 20. (m) What the worked-example look is and what the brief asks are different
- The brief asks for "the place dressed with real objects" and "does it look like a real place". The only look reference shipped with the examples is the 17_frisbee sheet (flat lawn, sign, a tree). Nothing in the skill shows what a passing outdoor street looks like. `PLACE_RECIPES.md` has no picture of any recipe.
