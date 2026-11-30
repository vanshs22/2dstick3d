---
name: rick-stickman-3d
description: Make a 55-66 s vertical story short in the Rick's Clips style - flat 2D stickman cards (white ball head, stick limbs, costume torso) inside a lit, detailed 3D world, with a never-still camera that lands on every spoken noun, dissolves at place/time changes, heavy depth of field, readable in-world props, word captions, narration plus music/SFX. Idea → script → voice timing → shot plan → Remotion + three.js build → checks → render → mix. Use for "Rick's Clips style", "stickman 3D short", "2D stickman in 3D world", or a story/explainer short in that look.
---

# Rick's Clips-style stickman short

Everything here is measured, not guessed: 7 Rick's Clips shorts frame by frame (141 shots) and 20 transcripts.
Kit A's eye-checked camera study and the earlier 4-render pack lessons are folded in.
Read before planning:
- `references/STYLE_BIBLE.md`: the look and every number (editing, camera, sizes, DOF, light, devices, sound).
- `references/STORY_FORMULA.md`: the script formula from 20 scripts.
- `references/SHOT_GRAMMAR.md`: how the camera decides (sentence → setup → keys → moves), with budget and lint rules.
- `references/BUILD_GUIDE.md`: engine files, characters, world, light, camera code, captions, render.
- `references/SOURCES.md`: where every kit, skill and reference came from, and what was taken from each.
- `templates/shot_templates.json`: the 7 films as shot lists for shot-for-shot pacing.

## Rules
- Original stories, characters and sets. Use the references for measurement only. Never ship their frames or audio, and
  never name the channel in the video.
- Facts that are presented as true get checked with a web search. Legends are framed as legend.
- The voice is never edited. The picture is timed to it. Every visual lands 0-3 frames before its word.
- Captions are ON by default (the refs have them). The user can switch them off.
- Keep the user informed with a task list. Show a stills contact sheet before any long render.

## Stage 1 - Idea (skip if the user brings a script or voice)
Offer 10 ideas: a title (Rick's form: "Why X …", "The X That …", "How One X …"), the hook line (formula shape 1-3), the
twist in one line, the 3 big visual moments, and whether it is true, legend or fiction. Mix history, science, psychology,
loopholes and what-ifs. The best ideas have one hero object with a physical cause and effect.

## Stage 2 - Script
Write 210-250 words (3.7 words/s, about 60 s) using `STORY_FORMULA.md`:
hook → "You see," present-tense setting → mockery quote → escalation in threes with exact numbers → turn → mechanism →
"just as" physical payoff on the last words.
Gate: `node tools/kit_story_lint.mjs script.txt story.json`.
Give the user the script, its word count, a one-paragraph visual plan and recording tips. Recording tips: one steady male
narrator at 1.05-1.1x, no music, natural sentence pauses ≤ 0.4 s. ElevenLabs works, or any TTS with word timings.

## Stage 3 - Voice timing
`python3 tools/transcribe.py voice.wav work/voice` gives `work/voice.words.json` (`[[word,start,end],…]`) through
faster-whisper. Check it against the script text and fix misheard words by hand. Total frames = round(duration × 30) + 3-15.

## Stage 4 - Shot plan (`work/PLAN.md` + `beats.json`) - the director's pass
1. Run the sentence → setup algorithm in `SHOT_GRAMMAR.md` §2. For each sentence write the hero noun(s), place, time of day,
   number prop, setup type (§3), keys with the word they land on, size, angle and move (§4).
2. Pick the closest film in `templates/shot_templates.json` and match its rhythm: setup count, where the dissolves fall,
   push/pull pattern, light changes.
3. Check the budget (§6): 15-22 setups, ≥ 3 hero-prop inserts, ≥ 2 readable-text props, 1 cutaway, 1 crowd wide, 1 POV,
   2-4 light changes, faces visible in about half the frames, big faces ≤ 5 %.
4. Write `beats.json` (format in `tools/kit_scaffold.mjs` header; example `examples/first-meters/`).

## Stage 5 - Build
1. `bash tools/setup.sh ~/shorts/<slug>`. This downloads engine A v2 from the public Drive folder, runs npm install,
   applies `kit_patch_look.mjs` (cloth/face shading, IK hands, kick act) and runs the gates.
2. `node tools/kit_scaffold.mjs <proj> beats.json --script script.txt --words work/voice.words.json --voice voice.wav --plan work/PLAN.md`
   writes `src/videos/<id>/{timeline,stage,takes,solids,look,set}`, runs the lint and engine checks
   (`tools/engine_checks/`) and writes PLAN.md.
3. Build what the kit lacks, in this order (`BUILD_GUIDE.md` §3): new set from CC0 glTF + painted textures; hero prop with
   its states; readable text props; FX cards (sweat, Zzz, steam, sparkles); particles; light presets per beat; dissolves
   between setups; captions.
4. Character tweaks go in `charparts.ts` (LOOKS/SHAPES). Render a cast sheet before using a new design.

## Stage 6 - Check (no render while a hard gate fails)
- `npm run gates` must show logic 0 and framing 0. Scenery counts as an occluder (≥ 80 % of the subject visible).
- Stills at each key and every dissolve midpoint go on contact sheets with `src/engine/tools/sheet.py`. Look at them for:
  camera inside geometry, a tree or post over the subject, mirrored text, a prop under the caption zone, empty floors,
  flat light, or a face without a scene tint.
- Render a 5 s test clip, then measure it with `python3 tools/analyze_ref.py out/test.mp4 out/m` and
  `python3 tools/qa_head_ratio.py out/test.mp4`. Compare with `references/measured/RICK_MEASURED.md`: moving ≥ 90 %, push
  about 60 %, median shot 2-3.5 s, DOF index median about 0.2, no-head frames about 50 %.

## Stage 7 - Render
Lite tier for previews, Full for the final. Use a GPU (the user's machine via `render.command`, or Kaggle T4 via
`tools/kaggle_run.mjs`). The cloud CPU renders stills only (swangle, several seconds per frame).
`npx remotion render src/index.ts <Comp> out/video.mp4 --codec h264 --crf 17`.

## Stage 8 - Sound and finish
1. Lock the picture timing first.
2. Write `cues.json`: SFX on events (whoosh on whips, ring, crash, coin, sting), plus `musicStop` just before the twist line.
3. Run `python3 tools/kit_sound.py voice.wav cues.json mix.wav`. Music lands at 50 % of the voice gated RMS (-6 dB), SFX
   at ≤ 50 % with peaks ≤ 0.7× the voice, and one gain plus a limiter goes on the whole mix.
4. Mux: `ffmpeg -i out/video.mp4 -i mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k final.mp4`. Normalise to -14 LUFS.
5. Run final QA: `analyze_ref.py` and `qa_head_ratio.py` on `final.mp4`, plus a check for black, frozen (≥ 12 f still)
   and pop frames. Deliver it with a shot summary.

## Known gaps (fix before claiming "exact")
- World detail: the refs use dense stylised-photoreal or toon-ink sets. Kit A ships 2 sets, so new places need glTF
  assets and set dressing.
- Dissolves need two overlapping renders per boundary (Remotion Sequences).
- Characters are flat cards with 2-bone arms. There is no run cycle yet.
- Every new set needs a scenery-occlusion check in the gates.
