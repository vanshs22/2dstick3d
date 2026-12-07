---
name: rick-clips-shorts
description: Rick Clips Shorts skill. Make toon-shaded 3D cartoon story Shorts (9:16) in the style studied from Ricks Clips (flat cut-out characters in crisp, colorful 3D sets, a calm gliding camera, life inside every shot, word-synced captions, motion blur), and calm 16:9 cartoon films, with Remotion + React Three Fiber. Covers the WORDS (idea filter, beat sheet, hook, title, description, a script checker) and the PICTURE (a ready starter project with sets, characters, moods, ink, camera rig, IK, captions, a word-anchored planner, motion blur), the voice (the member's own recording or their own TTS key, never sped up), free local word timing, a -14 LUFS upload file and QA tools (cuts, activity, look, flicker, pacing). Use it when the member asks for a Rick Clips style Short, a 3D cartoon story Short, a story Short script, title or idea, or to fix a 3D cartoon render that flickers or changes between runs.
---

# Rick Clips Shorts: toon-shaded 3D story Shorts in Remotion

This skill turns a story idea into a finished vertical Short: a true trick hidden in a story, told by one narrator,
shown by flat cartoon characters acting in a crisp 3D set, with captions on the words and motion blur. It also covers
calm 16:9 cartoon films. Every rule here came from a render that was rejected without it.

## 0. Paths (work these out first, every session)
- `SKILL_DIR` = the folder this file is in (normally `~/.claude/skills/rick-clips-shorts`).
- `PY` = the skill's private Python: `SKILL_DIR/.venv/Scripts/python.exe` (Windows) or `SKILL_DIR/.venv/bin/python`
  (Mac/Linux). All scripts run with it. If it is missing, the install is not finished: run INSTALL.md (ask first).
- `WORKSPACE` = the member's Shorts folder, written in `SKILL_DIR/workspace.txt` by the install. If that file is
  missing, ask the member where their Shorts folder should be (offer `~/RickClipsShorts`).
- `STUDIO` = `WORKSPACE/studio`: the Remotion project (a copy of `templates/` with `node_modules`). Run every `npx` and
  `plan_src.py` command from inside `STUDIO`.
- Per Short `<slug>` (lowercase letters, digits and `-`): inputs and outputs in `STUDIO/shorts/<slug>/` (`script.txt`,
  `story.json`, `vo/`, `renders/`, `PLAN.md`); code in `STUDIO/src/shorts/<slug>/` (`Story.tsx`, `Set.tsx`,
  `plan.gen.ts`). Finals go to the folder the member chose (ask once; offer `WORKSPACE/finals`).
- `WORKSPACE/stories-log.md`: one line per Short made or offered (date, title, the trick). Check it before offering
  ideas, so no story is offered or made twice; add to it when a Short is finished.
- Quote every path in commands: member folders often contain spaces.

## 1. The workflow for a new Short (stop at each STOP and wait for the member)
1. **Idea.** If the member gave no topic, ask (see section 2). Score ideas with the filter in
   `references/story-shorts.md` section 9; offer 3 that score 5-6, each one line, with the true mechanism named. Check
   `stories-log.md` and that the idea is not a Ricks Clips topic. Fact-check the mechanism (a reliable source; give the
   member the link). **STOP**: the member picks one.
2. **Script.** Write it with the beat sheet (`references/story-shorts.md` sections 3-4): hook line ≤ 15 words with the
   doer and the crazy action, "You see,", a mocker's quoted line, escalation with time ticks, the trick in one
   everyday picture, a visual payoff as the last line. Length = target seconds × the narrator's pace (3.0 words/s
   until measured). Save `shorts/<slug>/script.txt` (narration only) and run
   `PY SKILL_DIR/scripts/story_check.py shorts/<slug>/script.txt --secs 45 --title "..."`. Fix every FAIL. Show the
   script, the title (description = the title, word for word) and the sources. **STOP**: no voice until the member
   OKs the exact script.
3. **Voice.** Ask: record it yourself, or a TTS service with your own key (references/audio-and-voice.md). Never speed
   a voice up or down. Then:
   `PY SKILL_DIR/scripts/prep_voice.py "<their file>" shorts/<slug>/vo/voice.wav` and
   `PY SKILL_DIR/scripts/align_words.py shorts/<slug>/vo/voice.wav --script shorts/<slug>/script.txt --out shorts/<slug>/vo/timings.json`.
   Under 80% matched = the recording and the script differ: ask which is right.
4. **Plan.** Write `shorts/<slug>/story.json` (shots of 2-5 s anchored on words, beats, the accent word, one painted tag
   per ~15 s; the example is `SKILL_DIR/examples/school-bus/story.json`) and a short `PLAN.md` (per shot: the set, who
   acts, what changes on which word, SFX cues). Run
   `PY plan/plan_src.py shorts/<slug>/story.json shorts/<slug>/vo/timings.json src/shorts/<slug>/plan.gen.ts`.
   Read every anchor it resolved, fix the WARN lines. Show the shot list. **STOP**.
5. **Build + look-dev.** Copy `src/story/StoryDemo.tsx` and `BusStop.tsx` into `src/shorts/<slug>/` as `Story.tsx`
   and `Set.tsx`, change the plan import to `./plan.gen` and the other relative imports one level deeper
   (`../rc/` → `../../rc/`, `../demo/` → `../../demo/`), build the member's set and cast (sections 3-12 below),
   register `<Slug>` and `<Slug>Sub` in `src/Root.tsx` (copy the `Story` / `StorySub` lines). `npx tsc --noEmit` must
   pass. Render one still per shot at half size (section 6) and look at them: framing, faces at 30-45%, nothing
   cropped, tags readable. Run `look_metrics.py` on full-size stills. Show a contact sheet. **STOP**.
6. **Draft.** Render `<Slug>Sub` at `--scale=0.5` through `gpu_lock.py`, then
   `PY SKILL_DIR/scripts/finish.py --sub <sub.mp4> --voice shorts/<slug>/vo/voice.wav [--music ...] [--sfx ...] --out shorts/<slug>/renders/draft1.mp4`.
   QA (section 6) and the review checklist (`references/review-checklist.md`). Show the draft path and what you checked.
   **STOP** for notes; fix them; show stills of the fixes before re-rendering a whole draft.
7. **Final** when the member says so: render `<Slug>Sub` at full size, `finish.py` into the member's finals folder as
   ONE file named after the title. Give the member, in chat: the file path, the title, the description (= the title),
   and the sources. Add the Short to `stories-log.md`.

## 2. When something is missing or unclear: ask first
Ask ONE plain question with 2-3 options, then wait. Never guess, never fail silently.
- **No topic:** "What should the Short be about? (a) give me a topic, (b) I suggest 3 true-story ideas, (c) a topic
  area you like (sea, money, Japan, old armies...)."
- **No script / a script that fails story_check:** "(a) I write one from your topic, (b) you paste yours and I check
  it, (c) I fix the failing parts of yours and show you the changes."
- **No voice file:** "(a) record it yourself (phone is fine) and tell me the file, (b) a TTS service with your own key
  (which one?), (c) render a silent draft first, voice later."
- **TTS key needed but not set:** "Please set your key as an environment variable yourself (I won't see or print it)
  and tell me its name. Or (b) record it yourself instead." Before any paid call: say what it costs and wait for OK.
- **No music given:** "(a) a track you hold a license for (give me the file), (b) no music." Never download music.
- **SFX:** "(a) your own effect files, (b) simple synthesized pops and clicks, (c) none."
- **The voice file is missing, silent or unreadable** (prep_voice/align report it): "The file X can't be used because
  Y. (a) give me another file, (b) record again."
- **Recording and script differ** (align < 80%): "Which is right: (a) the recording (I update the script), (b) the
  script (re-record that part)?"
- **A tool is missing** (node, python, ffmpeg, the `.venv`, `node_modules`): "X is missing. (a) I install it now
  (INSTALL.md step N), (b) you install it yourself, (c) stop here." Confirm before installing anything.
- **A check fails** (tsc, plan_src anchor, story_check FAIL, QA targets missed): say which check, the cause in one
  line, and "(a) I fix it, (b) keep it as it is (why it matters)".
- **A render fails** (timeout, out of memory, WebGL error, white or dark frames): "(a) I retry at concurrency 1 / half
  size / in chunks, (b) you close other heavy apps first, then I retry."
- **Output folder unknown:** "Where should the final file go? (a) `WORKSPACE/finals`, (b) another folder (tell me)."
- **Not enough disk space** (< 5 GB free): say how much is free and ask what to clear; never delete on your own.
- **The request is outside this skill** (a talking-head edit, real footage, a long documentary, a 2D-only animation,
  a different channel's exact characters): say so in one line and ask: "(a) do the closest thing this skill can (say
  what), (b) skip it."
- **Always confirm** before installing software, before deleting or overwriting any file (including an existing
  Short's folder or a final), and before using any paid service. Never print, echo or store a key.

## 3. Start from the starter (`templates/`, installed as `STUDIO`)
The starter is a Remotion 4 project with the whole look wired. Look at it before building anything:
- `Story` / `StorySub`: the example Short (`examples/school-bus`): clean look, FlatChar cast, a set with buses that
  change color on words, glides between 6 shots, beats on words, a painted tag, captions, motion blur.
- `Demo`, `DemoHero`, `DemoWide`, `Demo-<mood>` (day, dusk, night, cold, lamp, golden), `DemoCast` (the 3D character
  family), `DemoMove` / `DemoMoveSub` (a beat-rig move with motion blur): the painted-toon look.
- Build on it; don't rebuild what is there: the post chain (ink, grade, bloom, DOF), toon and painted materials, moods
  and per-character cast lights, the shadow PCF patch; the beat camera rig (`aim`, `poseAt`, shot presets in
  `core/shots.ts`) and `cameraAt` (glides between plan shots, `core/plan.ts`); IK (`solveArm`, `handWorld`,
  `holdInFront`) for 3D characters, `flatHandWorld` for FlatChar; captions; a thick-liquid material; `Flame`, `Smoke`,
  `Label` tags; the 3D character system (`src/rc/char/`, one family + 3 examples) and `FlatChar` (`src/rc/flat/`).
- `templates/README.md` lists every file.
- For a target look the member likes, they may give 5-10 frames from videos for private analysis only: measure light,
  color and pacing, never copy characters, designs, sets or other distinctive elements, keep the frames outside the
  project, never ship or publish them.

## 4. Two grammars: pick the right one
**Story Shorts (vertical), the Ricks Clips grammar** (references/activity-ricks.md section 0):
- **Change the SHOT about every 4 s** (0.2-0.3 transitions/s, 0 hard cuts, median hold ≥ 2 s, ≤ 2-3 transitions in the
  first 6 s). Plan 10-14 shots of 2-5 s per 45 s, joined by slow glides (`cameraAt`, ~0.9 s).
- **The life is inside the shot:** every phrase is shown by acting, props and effects changing on its word, plus small
  camera beats (PUSH, PUNCH, ORBIT, DOLLY, CRANE) that start ~6 frames before their word. The camera never fully
  stops (a slow drift). The key object is on screen in the first 2 s.
- Pace: fastest in the first 40%, ~25% calmer for the payoff; the explanation gets the calmest holds.

**Long form (16:9), a calm film:** the Shorts cadence on a long film reads as cheap and tiring.
- Hold each framing ~3-6 s (inserts ≥ 2 s), cut with classic coverage (master → medium → close, reverses, keep the
  180° line). No orbits, swings, whips, hand-held drift, or inserts that cut away and straight back.
- A few slow eased pushes (about 1 framing in 3, 0.06-0.14 of the distance). No burned-in captions (ship an SRT).
  Held frames are perfectly still (drift 0). Use `View width={1920} height={1080}` and a 1920×1080 composition.
(references/camera-and-editing.md has the rig numbers, transitions and vertical framing.)

## 5. Plan first, never type a time
- Every shot, beat, tag and effect is anchored to `[turn, "word", occurrence]` of the voice-over in `story.json`;
  `plan_src.py` turns it into `plan.gen.ts`. Inside a Story component use `wordTime(WORDS, "word", n)` for acting and
  effects. To move something, edit the anchor and re-run. Common words (the, and, so, you) hit the wrong occurrence:
  read the resolved list every run.
- Light follows the acts: a mood per act (change mood only across a glide, or blend inside a held shot).
- Sound-off tags in the plan (section 7). Work in gates: plan → STOP → look-dev stills → STOP → draft → STOP.

## 6. Render and QA (recipe in references/render-and-qa.md)
- Every render through the GPU lock, one at a time, from `STUDIO`:
  `PY SKILL_DIR/scripts/gpu_lock.py -- npx remotion render src/index.ts <Slug>Sub shorts/<slug>/renders/sub.mp4 --gl=angle --timeout=240000 --concurrency=2 --scale=0.5`
  (stills: `npx remotion still src/index.ts <Slug> out.jpg --frame=N --scale=0.5 --gl=angle --timeout=240000`).
  Props, if any, go in a file (`--props=file.json`). Concurrency 2 on most PCs; 1 if it runs out of memory.
- **Motion blur on every Short:** the Sub composition renders 4 sub-frames per frame across a 180° shutter;
  `finish.py --sub` averages them. Captions are keyed to the output frame, so they stay sharp.
- QA on every draft and final (paths as arguments, output JSON first):
  `PY SKILL_DIR/scripts/flicker.py draft.mp4` (exit 3 = a broken render tab),
  `PY SKILL_DIR/scripts/cuts.py cuts.json draft.mp4`, `PY SKILL_DIR/scripts/activity.py act.json draft.mp4`,
  `PY SKILL_DIR/scripts/look_metrics.py look.json still1.jpg ...`, `PY SKILL_DIR/scripts/analyze_pacing.py draft.mp4`,
  the blank-frame scan on the Sub render, a 2 fps contact sheet read beside the script and again muted, and
  `finish.py`'s loudness line (−14 LUFS, ≤ −1 dBTP).

## 7. Shorts specifics (references/shorts.md)
- **Captions:** 1-2 words per chunk in the script's case, quote marks stripped, swapped on word onsets (2 frames
  early), centered at **70% height**, Poppins ExtraBold ≥ 90 px at 1080 wide, heavy dark outline, all white (an accent
  color optional, one word per sentence at most). Hidden after the last word.
- **Sound-off readability:** viewers scroll muted. Put the story in the picture with 1-3 word tags painted on the key
  objects (a year, a price, a label), bold, large, high contrast, unlit, about one per 15 s.
- **Vertical framing:** faces at 30-45% height so the captions never cover them; nothing important at the frame edges.
- The picture ends ~0.7-1.0 s after the last word. The voice starts on frame 0.

## 8. Look: the clean look for story Shorts (references/look-ricks.md)
- `STYLE.clean = true` in the Story component, `<View mood={cleanMood(id)} blur={0}>`: no set ink, rich colors, neutral
  grade, sharpen 1.0, bloom only on glows. Flat cut-out characters (`FlatChar`): big white round heads, thick marker
  ink, bold simple faces, stick limbs, dot hands, flat saturated bodies with a gloss streak, unlit, casting shadows.
  The member's own designs only.
- One bold two-color scheme per set (cool vs warm, warm share 35-60%), ≥ 12 props per framing, three depth layers,
  hero-prop close-ups, cartoon effects over the 3D, weak practicals (`Flame glow≈0.2`).
- Targets (`look_metrics.py` on full-size stills): mean L* 48-56, sharpness ≥ 450, edges 2.5-4%, warm 35-60%.
- The painted-toon look (Demo, Character3D, ink on everything) suits calm films: references/look-and-ink.md,
  characters.md, sets-and-materials.md.

## 9. Physical plausibility (check every framing)
- Hands and arms vs tables and props; doors vs heads; bodies vs walls and chairs; walks go through open doorways.
- Props at real scale, held IN the hand (IK for 3D characters, `flatHandWorld` + 0.08 m toward the lens for FlatChar).
- A floating panel is anchored to something; never alone in the air.
- Named actions are shown and readable: if the voice says someone lifts, opens or climbs something, show it.
- The camera is never inside geometry (check the whole glide, not only its ends), never beyond a set edge, never
  showing sky inside an interior.

## 10. Flicker: the causes and the rule behind each fix (references/flicker-and-determinism.md)
1. **Every frame must be a pure function of the frame number:** no `Math.random`, `Date`, `performance.now`, no
   one-time-initialized state, no caches keyed by `Object3D.id`. Use the seeded `h1` hash.
2. **One render on the GPU at a time** (`gpu_lock.py`); concurrency ≤ 2-4.
3. Camera drift makes screen-space ink crawl on fine detail: long-form holds are still; Shorts use motion blur.
4. Dotted ink, z-fighting (offset coplanar faces ≥ 1 cm; bars only touch, never overlap), shadow crawl, unbounded
   caches (quantize animated colors), strobing (cycles ≤ ~2 Hz, big moves ≥ ~0.85 s).
Hunt the next one with `flicker.py`, then crop the region over 3 frames.

## 11. Audio (references/audio-and-voice.md)
- The member's own recording or their own TTS key; **never change a voice's speed**; only trim the head and tail.
- Music: the member's licensed file or none; `finish.py` puts it 16 LU under the voice, ducked, faded.
- SFX on exact words, 6-8 per 20 s, heard but never loud (+0.5 to +2.5 dB over the voice at the cue), no whooshes in
  the first ~10 s.
- One upload file: two-pass loudnorm −14 LUFS, −1 dBTP (`finish.py`).

## 12. Story Shorts: words, title, description (references/story-shorts.md)
- **A true trick, law or piece of physics inside a story.** Pure explainers and made-up worlds flopped.
- Beat sheet: hook ≤ 15 words → "You see," + setup → a mocker's quoted taunt → escalation ×3 with time ticks → "You
  see," + the trick in one everyday picture → a visual payoff as the last line (the mocker loses; no moral).
- Under 45 s works: 2 escalation steps, "You see," right after the hook.
- **Title:** 3-7 words, "The [Object] That [Did Something Huge]" or "Why [Group] [Did an Odd Thing]", never the answer,
  no emoji or hashtags. **Description = the title, word for word.**
- **Thumbnail:** Shorts show a frame of the video, so every frame must show a character in a clear world with the key
  object.

## 13. Density and review before showing a draft (references/activity-ricks.md, review-checklist.md)
- Rotate bold angles across shots (worm's-eye, top-down, face-in-lens, POV, through objects); every character does a
  verb; emotions on the body; 2-5 extras in most shots; an effects layer; something always moving.
- QA targets: `cuts.py` transitions/s 0.2-0.3, place changes/s ≤ 0.2, median hold ≥ 2 s; `activity.py` busy ≥ 7.5,
  action ≥ 10.5.
- Before showing any draft: read a 2 fps contact sheet phrase by phrase beside the script, then muted; check the payoff
  shot at full size; run the QA scripts; fix everything on the checklist first.

## 14. Working habits
- Typecheck (`npx tsc --noEmit`) before every render; one syntax error breaks the bundle.
- Shared sets change only additively. Confirm a defect still exists before fixing it.
- Sub-agents burn the member's usage fast: default to none. Look at contact sheets, not many single frames.
- Nothing from the member's computer or identity in anything published (paths, user names, emails); no real brands or
  logos on props (references/production.md).
- Remotion is free for individuals and companies of up to 3 people; bigger companies need a Remotion company license
  (remotion.dev/license). Fonts: Poppins, SIL OFL 1.1.
