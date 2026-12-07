# Plan: plan-first cinematic shorts (kit engine)

Approved plan page: https://claude.ai/artifact/PF4RsV93pcmSoXEpmvnxpz (version 2). This file is the implementation plan.
Spec: the approved page. Where this file and the page differ, the page wins.

## Global constraints

- KIT working copy: `/tmp/rk/animated-shorts-kit/code` (not a git repo). Edit there. After a task, run
  `bash /home/user/2dstick3d/experimental/mromi_style/kit_sync.sh` to copy the kit into the repo at
  `experimental/mromi_style/kit/`, then commit in `/home/user/2dstick3d` on branch `claude/peaceful-maxwell-y030s6`.
- Commit messages end with two lines:
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_01FGKfNFn8WV9DJ338H3wa9i`. Never commit `graphify-out/`. Do not push.
- Skill: `/home/user/2dstick3d/skill/rick-stickman-3d/` (SKILL.md, references/, tools/). Skill tools that touch the kit take the kit dir as argument.
- Type check a video: `cd /tmp/rk/animated-shorts-kit/code && npx tsc --noEmit -p src/videos/<id>/tsconfig.json`.
- Gates: `npx tsx --tsconfig src/videos/<id>/tsconfig.json src/engine/check/gates.ts` (exit 0 = pass).
- Stills: `remotion still src/index.ts Preview out/x.png --frame=N` (Preview = 540x960; the video id is chosen by the
  story alias in the video's tsconfig). At most 3 renders at once (memory). Never `pkill`/`killall`; kill only pids you started.
- No `rm` with globs. Delete only files you created, by exact path.
- The voice is never sped up or edited. The picture is timed to the voice.
- Cast: stick-armed looks only (`woman`, `goldman`, and other stick-armed looks in `engine/chars/charparts.ts`). Never `man`.
- Never use the old "Lemon Cart" demo as a reference.
- Every claim about how a frame looks needs a rendered still that the maker has viewed.
- Every task's gate includes: (a) a NEGATIVE test that fails on the old mistake the task prevents, and (b) a short section in the skill
  (`skill/rick-stickman-3d/references/<TOPIC>.md`, created or appended) saying what the task added and how to use it.
- Subagents do not push. The orchestrator syncs, commits and pushes after each accepted task.
- GSAP is a kit dependency (Task 2 takes its easing curves from `gsap` ease functions; Task 8 uses timelines).
- Words timing: `WORDS_REAL: [word, start_s, end_s][]` in each video's `timeline.ts`.

## Task 1: CPU render speed

Goal: `12_lookbook` renders much faster per frame at 1080x1920 on this CPU with no visible change. "Fast" = wall time of a 30 s video.
- Measure with `remotion render` (not `still`, which is mostly cold start): time `--frames=15-44` and `--frames=15-15` at 1080; per-frame cost =
  (t30 - t1) / 29, startup = t1 - per-frame. Record `nproc` and free memory. Report the projected wall time of a 900-frame video.
- Profile where time goes. Test, one at a time, each with timing: Remotion `--gl` options (`swangle`, `angle`, `swiftshader`, `vulkan` if present);
  shadow map size; Water reflection texture size (1024 now); grass instance count (260k); postprocessing passes (count them);
  texture sizes; `--concurrency` for a 30-frame `render` (with memory watched: stop above 85 %).
- Keep only changes whose still differs from the baseline by mean absolute pixel difference < 1.5 (0-255) AND that a viewer cannot see in a
  side-by-side; a change with any visible loss is a flag on a `FAST=1` animatic mode, not the default.
- Deliver `tools/render_bench.sh <id> <frame>` in the kit (prints seconds per frame), the faster defaults, and `RENDER_SPEED.md` in the kit root with the table of
  measurements (option, s/frame, pixel difference).
- Gate: the bench prints a time; the table shows the baseline and the final; the final 1080 still for frames 15 and 195 viewed side by side with the baseline.

## Task 2: camera direction engine (intent to move)

Goal: shots are written as story intents; the engine turns each into a camera take. No fixed per-shot numbers in story code.
- New `src/engine/camera/direct.ts` exporting `direct(shots: Shot[], words: [string, number, number][]): Take[]` and the `Shot` type:
  `{name, intent, sub, from: Size, to?: Size, angle: 'low'|'eye'|'high'|'ots'|'top', side?: number /*az deg*/, lens?: 'wide'|'normal'|'long'|'macro',
  move: Move2, start: string|number /*word ("lantern#2" = 2nd occurrence) or seconds*/, land: string|number, hold?: number,
  curve?: 'io'|'out'|'in'|'snap'|'lin', amount?: number, fg?: string, why: string}`.
- `Move2` = `push | pull | swing | track | crane_up | crane_down | tilt_up | zoom | macro_slide | drift | whip`.
- `INTENTS` table (exported) maps each intent to its default move, angle, lens and timing:
  establish -> crane_down (high, wide, 2-3 s); tension -> push (eye, normal); reveal -> pull (eye, normal, rising 0.3 m); relation -> swing (3/4, normal,
  15-35 deg, never > 40); follow -> track (side, wide, low); awe -> crane_up (low, wide); shock -> zoom (snap, 4-8 frames); detail -> macro_slide (macro);
  calm -> drift (eye, normal, slow constant); transition -> whip (6-10 frames).
- Angles: low el -8..-2, eye 2..6, high 14..30, top 60..80. Lens fov: wide 52-60, normal 36-42, long 22-28, macro 18-24 with close subject.
- Map to the existing `Setup` fields (`push`, `arc`, `crane`, `fov1`, `ease`, `move`, `dur`, `settle`) in `camera/takes_api.ts`; add a field only when no existing one
  can express the move (likely `tilt` for tilt_up and `'snap'` ease). A whip uses the existing WHIPS.
- Each move starts at its `start` word time and reaches its end framing at its `land` word time; then `hold` seconds of near-still or drift.
- Amount scales with the shot's emotion energy if given (`amount` 0-1); default 0.5.
- Self-check `src/engine/camera/direct.test.ts` (run with tsx): every intent produces a 2+ key take; land time = the word's start time within 1 frame;
  swing > 40 deg throws; an unknown word throws with the word in the message.
- Gate: `npx tsx src/engine/camera/direct.test.ts` prints PASS; `12_lookbook/takes.ts` rewritten with `direct()` type checks and its gates pass.

## Task 3: camera gates (replace the fixed DIRECT rules)

In `src/engine/check/check_direction.ts`:
- Remove the "held beat required" rule and the 1-5 s rule; shots are 1.5-2.5 s (hard outside 1.2-3.0 s, warn outside 1.5-2.5 s).
- MOTIVE (hard): every take has a non-empty `why` and an intent from `INTENTS`.
- VARIETY (hard): no move type 3 times in a row; no two shots with identical (move, from, to, angle, amount).
- LANDING (hard): measured from `camAt`, the move's speed falls below 20 % of its peak within 3 frames of its land word (for `snap`: reaches 95 % of its end framing by then).
- INTENSITY (warn): camera speed per shot rises with the beat's emotion energy (Spearman rank correlation >= 0.3 over the film when `acting.json` gives energies).
- STILL (hard): a shot whose camera travels < 3 % and turns < 2 deg lasts <= 1 s unless intent is calm/shock.
- Reference-level checks over the whole film (warn): camera moving 85-100 % of frames; median shot 1.4-2.5 s.
- Gate: a fixture story with a violation per rule fails with that rule's name; `12_lookbook` passes.

## Task 4: plan files and lint

Each video gets `plan/` with five files. Schemas live in `skill/rick-stickman-3d/references/PLAN_FILES.md` with an example each.
- `story.json` (existing `kit_story_lint.mjs` format), `world.json`, `scenes.json`, `acting.json`, `shots.json` (Task 2 `Shot` list + `transition: 'cut'|'dissolve4'|'whip'` and `cut_word`).
- `world.json`: `{places: {<id>: {origin:[x,z], kind, objects: [{id, model|kit|prim, p:[x,y,z], ry, h?, tint?, text?}], landmark: id}}}`. `h` omitted = real size from `ph_dims.ts`.
- `scenes.json`: per scene `{id, place, time, weather, why, layers: {fg, action, landmark}, key_dir, warm, cool, life: [], hero_prop}`.
- `acting.json`: per character per beat `{beat, who, emotion, energy 0-1, faces: [[word|s, expr]], gaze: [[word|s, target]], pose: [[word|s, act]], contacts: [{hand, object, from, to}]}`.
- New `skill/rick-stickman-3d/tools/plan_lint.mjs <videoDir>`: fails on missing fields; unknown model, intent, act, expr; a scene without all 3 layers; a face change gap > 1.0 s while a face is on screen;
  a seat contact on an object whose seat height is outside 0.40-0.50 m; a noun from `story.json` `nouns` with no shot framing it within 3 frames of the word; a shot without `why`.
- Gate: lint passes on an example plan and fails, naming the rule, on one broken copy per rule.

## Task 5: world bible to set (continuity and scale)

- `src/engine/set/world.tsx`: `<World plan={world} />` renders every object of `world.json` with the existing `Mdl`, `Building`, `SeaReal`, `pbrMat` helpers. Story `set.tsx` = `<World>` plus only animated extras.
- SCALE gate (hard): each model's measured bbox height within +-10 % of `PH_H[src]*RS` unless `h` is given with a `why`.
- CONTINUITY is structural: objects come only from world.json and nothing in set code reads the shot or the camera. Lint (in plan_lint) fails if `set.tsx` imports `shotAt`/camera.
- Gate: lookbook rebuilt on world.json renders the same 4 places; SCALE passes; plan_lint passes.

## Task 6: lookbook look fixes

On the world.json lookbook: remove the tan band on the camp horizon; desert ground matches a sandy grey-beige (Lab b* 8-18, not orange); sea gets visible waves
(distortion, wave normal scale) and foam at the shore; street shows 3+ different building facades in the wide and storefront life (signs with lettering, awnings, a parked car).
- Gate: `tools/look_check.py` passes all 4 pairs; stills of every place viewed and compared to the reference sheets; luma 115-135, sat 0.34-0.46.

## Task 7: pose library and motion

In `src/engine/chars/rig.tsx` add acts: `run`, `kneel`, `crouch`, `carry` (two hands, object held), `lean` (on a wall/rail), `sit_chair` (side and 3/4 view, thighs horizontal, knees bent 90 deg, feet flat),
`sit_ground`, `step_up`. Every act has anticipation (3-6 frames opposite move) and follow-through (overshoot settling in 6-10 frames). `sit` on anything outside 0.40-0.50 m is refused by SEAT.
- Pose sheet video `13_poses`: every act, front/side/3/4, in one place; contact sheet every 5th frame.
- Gate: SEAT/CONTACT pass; the pose sheet viewed; no foot slide > 2 cm per frame while planted.

## Task 8: motion graphics, captions, transitions (GSAP)

- Add `@remotion/gsap` (`npx remotion add @remotion/gsap`) and `gsap` (`npm i --save-exact gsap`) to the kit; use its `useGsapTimeline()` (paused timeline seeked to the current frame). Remotion rule: every frame is a pure function of `useCurrentFrame()`.
- Look up GitHub motion-graphics components for Remotion (e.g. remotion-dev templates, remotion-animated) and reuse what fits; record what was used in the kit README.
- Graphic cards: full-frame `Card` (calendar "MONTH 6", document, map, number counter) with GSAP entry and exit.
- Captions: chunker = 1-2 words per caption; a function word (a, the, of, to, in, on, and, his, her ...) rides with the next word; lowercase; ~70 % of frame height.
- Transitions: 4-frame dissolves at place/time changes; whip from Task 2.
- Gate: a test strip shows a card, captions and a dissolve; chunker self-test passes.

## Task 9: scaffold from plan files

Extend `skill/rick-stickman-3d/tools/kit_scaffold.mjs` (or a new `plan_build.mjs`) to generate `timeline.ts`, `stage.ts`, `takes.ts` (via `direct()`), `set.tsx` (via `<World>`), `scenes.json`, `look.ts` from `plan/`.
- Gate: generated code type checks and gates pass with no hand edit on the proof story.

## Task 10: proof story (M3)

Write a 30 s true story that needs: walk, run, sit on a chair, carry, two places, a night scene, a graphic card, a macro insert. Plan all five files. Voice via the existing TTS path in the skill.
- Gate: story lint and plan_lint pass; the shot list is shown to the user before any render.

## Task 11: animatic and final (M4, M5)

540 animatic, then 1080 final with sound at -14 LUFS; contact sheets; side by side with the reference sheets; `measure.py` numbers vs references.

## Task 12: skill consolidation

Also fold in the relevant rules of the official Remotion skills (https://github.com/remotion-dev/skills, remotion-best-practices) and CloudAI-X/threejs-skills (MIT: threejs-animation, -lighting, -performance, -postprocessing) where they apply to the kit; cite them.

Rewrite `SKILL.md` as one ordered recipe on the kit engine: plan files -> lint -> build -> gates -> stills -> animatic -> final. Move old references to `references/archive/`
(not referenced by SKILL.md). New references: PLAN_FILES.md, CAMERA_DIRECTION.md (the intent table), WORLD_BIBLE.md, PERFORMANCE.md, LOOK.md, RENDER.md.
- Gate: a fresh subagent given only SKILL.md and a one-paragraph story produces valid plan files.
