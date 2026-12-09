# SKILL_ISSUES: 22_noon_cannon (author test of skill/rick-stickman-3d)

Format per item: what I tried / what happened / what the skill said / what I wished it said. Ordered roughly by cost to me.
Final state: `tools/gate.sh` GATES: PASS (hard=0, 24 warnings), `plan_lint` PASS, `plan_build --check` PASS. It took about 14 gate-fix
cycles, not 8, and most of them were not about the picture (see 1, 2, 5, 6).

## A. Blocking or very expensive

1. **No worked example passes the current gates, so there is nothing to calibrate against.**
   Tried: `plan_lint` and `gates.ts` on 15_chip..18_coffee ("use them as worked examples").
   Happened: 18_coffee fails plan_lint (primitive_noun, hook, turn). All four fail gates: 15_chip DRESS x16 THIRDS x8 LEADROOM x3 HEADROOM x2 DIRECT;
   16_ticket DRESS x17 LEADROOM x13 THIRDS x8; 17_frisbee DRESS x16 THIRDS x5; 18_coffee DRESS x15 DIRECT x3.
   Skill said: "four stories made this way ... use them as worked examples".
   Wished: one example that passes today (or a note which gates the examples predate), so a new author can copy a passing `shots.json`/`world.json` shape.

2. **You cannot look at a frame while any hard gate fails, and fixing the gates blind is the hardest part.**
   `stills.sh` and `review.sh` refuse until `gate.sh` is 0. I had 250+ failures (SETBLOCK, FGBLOCK, DRESS) and could not see one picture.
   One failure was clearly a false positive: FGBLOCK s4 "grandma covers 100 % of the frame" while her head projects to NDC x = 126 (far off-axis) in a 14 degree lens.
   I could only find that by writing a scratch tsx that imports `camAt`/`stage` from the engine (`/projects/sandbox/work/sb4/proj.ts`, `camdump.ts`).
   Wished: `stills.sh --diagnose` (renders despite gate failures, stamps the image "GATES FAIL"), and a tool that prints camera x,y,z + look point per shot
   (DIRECTION.md prints only distance and height, never the position or azimuth, so you cannot reason about where a prop must go).

3. **DRESS "foreground object in 40 % of shots" fights SETBLOCK, and nothing tells you how to satisfy both.**
   Skill: "a foreground object in 40 % of shots" (an object within 0.9 kit units of the camera covering 3 % of the frame).
   What happened: a lamp post beside one shot's camera sat on the line of another shot and blocked a face (up to 33 SETBLOCK groups). I tried 4 designs
   (lamp posts both sides, lateral offsets 0.09/0.55, flipping sides). What worked: one potted plant (0.81 u tall, lower than the face ray) placed
   0.75 u in front of each of 6 wide-lens shots, dumped from my own camera script; a 100 mm insert can never have one (its frame is 8 degrees wide).
   I also had to change shot 7's intent from `awe` (crane_up from y = 0.55) to `tension` only because its first frames hit a pot.
   Wished: a rule of thumb in the skill ("use a 0.6-0.9 u object below eye height, wide lens, not on the axis"), or a gate message that names which shot's
   camera would be near which object.

4. **`new_video.sh` / `plan_lint` / `plan_build` command lines are inconsistent and the cwd is never stated.**
   SKILL.md: `bash tools/new_video.sh <kitDir> <videoId> <script.txt>` and `node tools/plan_build.mjs . <videoId> --check`.
   PLAN_FILES.md: `node tools/plan_build.mjs <kitDir> <videoId> --check` and `plan_lint.mjs <planDir> [--kit <kitDir>]` with default kit `/tmp/rk/animated-shorts-kit/code`
   (does not exist: lint fails opaque unless `--kit` is passed). There are two `tools/` dirs (skill/.../tools and kit/tools) and the text does not say which one.
   The task text gave `node tools/plan_build.mjs ... --check` and I guessed it ran from skill/rick-stickman-3d.
   Wished: one "commands" block with absolute-looking paths, `K=kit; S=skill`, and plan_lint defaulting to the experimental kit.

5. **`plan_lint` PASS does not mean `plan_build` will run: several mistakes crash the build with a stack trace.**
   (a) shot `start` earlier than its `cut_word` (`direct: shot s13: start 21.26 s is before its cut 21.30 s`);
   (b) a word ref that silently resolves to an earlier word: `start:"It#2"` meant "by it" at 16.66, not "It just" (`start 16.66 s is before its cut 24.70`);
   `noon,` resolved to the first "noon" (2.5 s) not the one I meant (10.82 s);
   (c) a character key at the cut time but a gaze target in the other place: `plan: youngman gaze "n_cannon" is neither a person nor an object of garden` (uncaught Error).
   Wished: lint rules `start >= cut`, a `words` listing tool (`node tools/words.mjs <video>` prints index, word, start so `#n` is not guesswork),
   and an error that names the acting row and key time.

## B. Contradictions and missing pieces in the text

6. **SKILL.md mixes three generations.** Header says 55-66 s and 210-250 words; "START A NEW STORY" says 28-30 s; PLAN_FILES says `length` must be 30/45/60;
   KIT_DIRECTING_AND_BODY section 1 describes the old pipeline (`place.ts`, `SHOTLIST.md`, `make_voice.py story.json`); the long "PRODUCTION SYSTEM v3", "Stage 1-8"
   and `stickworld/` sections are for a different engine. It took a full read to learn that only "START A NEW STORY", REALISM RULES and EYES STEP apply.
   Wished: mark the old engine sections "legacy, ignore for kit videos" or move them to a separate file. ~30 words per 10 s is the real number (86 words = 29.9 s with 4 beat pauses).

7. **"Read first" list omits the files you actually need**: PLAN_FILES.md (the schema), LENS.md, CAMERA_DIRECTION.md (what `start`/`land`/`curve`/`amount` mean), PLACE_RECIPES.md.
   SKILL.md says "six plan files"; PLAN_FILES.md says five. PLAN_FILES' shot fields list omits `focal fstop focus pull rig type side curve symmetry hold` (LENS.md covers some);
   `hold` and `symmetry` are never explained.

8. **Gate numbers differ from the text.** KIT_DIRECTING: shot length 1-5 s. Gate: LENGTH hard 1.2-3.0 s (1.20 failed as 1.1999; SHOTLEN warns below 1.5).
   The hook lint (first 3 words: no 4-digit year, no capitalised name) is only in `story_lint.mjs`'s header, not in SKILL.md: my first line "In Paris, a cannon..." is rejected by it ("Paris" is word 2).
   `joke.setup`/`payoff` are shot names: renaming/splitting shots (I did 4 times) silently breaks them. The 4 s minimum is only in the lint comment.

9. **Camera rules found only by trial.**
   - The 0.23 s "opening settle" after every cut is a camera move; MOTIVATED needs a word, pose or gaze key within 3 frames of the cut. So every cut must be on a word or key.
   - LANDING failed with the default curve (still 20-50 % of peak speed 3 frames after the land word) on s1, s2, s6 and s18; `curve:"lin"` fixed all four. CAMERA_DIRECTION says the default curve peaks at 42 %.
   - An OTS cannot pass THIRDS/LEADROOM in most framings: eyes land at 0.50-0.57 (needs 0.27-0.39 or 0.61-0.73). Only `from:"WS", focal:85, side:-1` passed;
     CU/MCU at 85 mm crop the face; `side` seems to be used only for its sign (20 and 0 gave identical numbers).
   - A `land` word may not be within 3 frames of the next cut, a swing needs 0.45 s: each was found only when the build threw or the gate failed.
   - First shot must be EWS/WS/FS but NOUNVIS wants the first noun at 4.5 % of frame height: the cannon was 3.9 % at FS 35 mm, so I scaled the model up (`h:0.5` with a `why`).

10. **Word times are inaccurate at pauses.** `align_words.py` printed "matched 83 / 86". "Thieves" is listed at 25.74 s but the sentence line says that sentence starts at 26.57 s;
    "Carved" 19.48 vs 20.05; "boom" and "sun" are fine. The plan asks visuals to land 0-3 frames before the word, which is impossible when the word time is 0.8 s early.
    `sentences.json` has the right sentence starts but the plan cannot reference them. Wished: re-align or expose sentence starts as word refs.

11. **A character who has not entered yet: undocumented.** I wanted the watchmaker absent from the hook (nobody near the cannon). The only way: give him no acting row before the cut
    (first key at the cut frame). A key at 27.43 for a shot cut at 27.43 works; 27.4 or 27.5 gives `MISS ... not in staging` or a crash because keys are resolved in the place on screen at the key time.
    Not in PLAN_FILES.

12. **Second place = copy every object by hand.** `place_scaffold` writes one place per call. For "the same garden today" I scripted a deep copy with a prefix and
    removed per-shot objects. Wished: `place_scaffold --clone <place> --id <new> --origin`.

## C. Asset and world gaps (the story needed them)

13. **No way to show the story's key event.** The cannon fires by itself. There is no smoke, flash, or muzzle FX kit (I looked at `props.tsx` and `world.tsx`; `Dust` is slow motes).
    The hook shows only a startled grandmother (a pose `bounce`). The picture cannot prove the hook.
14. **Weather is ignored.** `scenes.weather` is documented as a string; only `time` (day/golden/workshop/indoor) changes light. A "cloudy day" beat has no light state.
15. **No magnifying glass, pocket watch or small bronze cannon.** The catalog `cannon_01` is a 2.3 m field gun (hx 0.62, hz 1.15 m); I scaled it to `h:0.5` with a `why`
    (breaks "real size always"). Glass and watch are `Tin` discs (a hand-built stand-in, with `why`). A `Tin` has a flat box in `boxOf`, so a vertical lens is measured as a flat disc.
16. **The `park` recipe is South Africa:** quiver trees and `namaqualand_boulder`s. For a Paris garden I replaced them and added three `Building` facades, a paved plaza and two paths.
    No deciduous tree, no gravel, no hedge, no fountain, no arcade. The skill does not say that recipes are region-specific.
17. **`catalog_coverage` is circular.** "Run before writing any plan" but it needs story.json nouns and world.json objects, which are the plan.
    Noun -> object is also guessed (a `Tin` lens reports "NO ASSET" with no hint what to do).

## D. Smaller friction

18. `gate.sh` prints `tail -25` of the gates, so most of 250 failures are hidden (SETBLOCK sorts last). I ran `gates.ts` directly to see them all.
19. `acting.json` needs a `faces` entry at most every 1.0 s per visible character: for 3 characters I wrote a generator. Fine, but the skill should offer one.
20. `contacts` with `both` reaches with the right hand only (stated in PLAN_FILES) so a two-handed carry reads as one hand; `acting.pose` lists acts "being added".
21. `story.json` has no field for sources; two sources per claim are in STORYBOARD.md only.
22. A scene with a single person (garden_now) can never have a two-shot; VARIETY warns, and the 1.2 s shot minimum means 2 shots for the last 2.5 s of voice.
23. I read engine source (`world.tsx`, `props.tsx`, `check_dress.ts`, `gates.ts`, `look.ts`) to learn what kits exist, what DRESS samples and what `weather` does.
    The brief limited me to the skill. The skill lacks a "kits you can use" list with arguments (PLAN_FILES has most), a DRESS algorithm summary, and a camera-position tool.

## E. Eyes step: what the gates passed and the pictures contradicted

24. **`LOOK_TIER=preview` crashes every still on this box.** With the env the brief gave (`LOOK_TIER=preview`, so `--props {"exp":"preview"}`) all 24 stills died:
    `TypeError: Cannot read properties of undefined (reading 'length')` at `three.module.js:12939 texture.mipmaps.length`, called from `N8AOPostPass.render` (`setRenderTarget`).
    The same frame renders with no `--props` (final tier, 720 px). I re-ran `review.sh` with `LOOK_TIER` unset (12 min). The skill says `LOOK_TIER=preview (cheap)`; it should say it is broken with the installed three/postprocessing, or fix it.
    (Also: a render started with `nohup ... &` or `setsid` died when the tool call ended; `review.sh` must run in the foreground, 8-12 min under load 30. The bundle step alone takes about 8 min and is redone on every call.)

25. **The hero object is drawn in the wrong place and every gate passes.** `cannon_01` is a rigged glTF (`ctrl_*`/`def_*` bones, root rotated -90 deg about x). `Mdl` places it by `Box3.setFromObject`; it draws as a barrel
    stuck out of the facade, about 5 units behind and 1 m above the plinth it is declared on (world.json p = [-1.2, 0.6, 8]; `pathAt` gives exactly that; the plinth, lens and sign sit correctly).
    The copy in the second place (`n_cannon`, no path) is not drawn on its plinth either. NOUNVIS, SUPPORT (I had to use `on:"air"` for the path) and DRESS use the declared box, so all passed.
    13 of 18 stills fail the eyes step for this and the next point. Wished: a catalog check that renders each model alone at its p (or `model_probe` comparing the drawn bbox to p), and the catalog listing which models are rigged.

26. **Gates satisfied by objects that then ruin the picture.** To pass the 40 % foreground gate I put 6 identical clay pots in front of the cameras: they cover the lower third of s5/s12/s16 and the motto sign in s13 (the noun `hours` is not readable; NOUNVIS passes because it tests the sign's own box, not what is in front of it).
    SETBLOCK only tests rays to faces. Wished: NOUNVIS should also ray-test the noun object, and DRESS should count distinct models, not clones of one pot.

27. **The pocket watch is invisible.** `Tin` r=0.15 with `vis [[14.6,17.6]]` held by a `both` contact (right hand only): in s10 her hand is empty. CARRY passed. Needs a one-line visible check, or the skill should say `vis` objects are not drawn on a carry.

28. **OTS is not an OTS.** `type:"ots"` + `fg:"grandma"` produced a wide two-shot of two full-length figures, because the only combination that passed THIRDS/LEADROOM/CROP was `from:"WS"` at 85 mm. The brief asked for an over-the-shoulder; the skill documents it (LENS.md) but not that it fails at normal sizes.

29. **Time of day and weather.** "Noon" and "cloudy" cannot be told apart (`golden` is the only second light; it read as dim brown). The cloud turn of my story, its whole point, has no picture.

30. **review.json cannot be PASS here** (13 FAIL) and `review.py ok` also wants `review/PANEL.md` ("run tools/panel_prep.py, fill panel with read: ..."), which SKILL.md mentions only as "viewer panel (VIEWER_PANEL.md)". I left it unrun and said so in `panel`.

## F. What worked well (keep)
- plan_lint messages are specific and name the rule; `catalog_coverage` output is clear; gate messages name shot, frame and numbers.
- `new_video.sh` gave voice + aligned words in 13 s; `plan_build` produced all code files with no hand code.
- The hook/turn/joke lint forced a better script (12-word first line, joke 4 s apart).
- `review.sh` + labelled sheet: it was the only thing that showed the cannon bug, the hidden sign and the missing watch.
