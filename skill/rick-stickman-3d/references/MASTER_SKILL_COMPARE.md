# Master animated shorts (Drive skill + Quick Start guide) against this skill

Source: `vendor/master-animated-shorts/SKILL.md` (26 KB) and `Master-Animated-Shorts_Guide.pdf` (3 pages: install the zip into Claude's Code tab, give it an ElevenLabs voice or your own recording, then name a topic;
the stages are story, voice, animation with Remotion + three.js, render). The guide has no rules beyond that; the rules are in the SKILL.md. It is the same author's look study of the same reference channel, written for a different renderer
(painted 2D character sprites in procedural 3D sets, 1080x1920, 60 s). Ours is the kit (CC0 models + HDRI + stickman cards, 30 s).

## Taken (done in this commit)
| From the Master skill | Where it is now |
|---|---|
| A recorded voice (own recording, ElevenLabs, any TTS) instead of a flat free TTS | `VOICE_FILE=<mp3\|wav> bash $SK/tools/new_video.sh ...` runs `tools/voice_from_file.py`: whisper over the whole file, the script words matched in order, each sentence starts at its speech onset, voice trimmed to a 0.35 s lead. Test: the toaster voice delayed 1.8 s and re-encoded as mp3 gives every sentence start within 0.01 s of the piper truth. Everything after (align_words, plan files, gates) is unchanged |
| Script voice rules (section 4) | lint `voice` in `story_lint.mjs`: no "did you know / in this video / dive in / fascinating / subscribe / like and / comment below / link in", no sentence over 26 words, a closer under 15 words. Fixtures `bad_voice`, `bad_voice.closer` |
| Three hooks, pick the shortest that still makes a stranger ask "wait, why?"; one strangely specific detail (number, material, body part); no technical term; line 2 re-grounds ("You see,") | `STORY_FORMULA.md`, "Master skill additions" |
| Story types: Ridiculed Genius, Inside the System, Weird Recipe, with beat timings | `STORY_FORMULA.md` (scaled to 30 s) |
| Imagined scenarios ("what if") are allowed when framed as imagined and the invented parts are listed | already `story.json` `true` / `invented`; `STORY_FORMULA.md` now says to frame the script "What if / Imagine" |
| Final checklist: compare sampled frames with what is said at that moment; measure the audio; say what could not be verified | `VIEWER_PANEL.md` and `ship.sh` already do this; the plain-language report must list the unverified items |

## Already here (no change)
Never-still camera, new picture every 2-4 s (gates PACE, LENGTH, MOTIVATED), every spoken noun visible when said (NOUNVIS), loudness -14 LUFS / -1.5 dBTP in `render.sh`, captions white with a black edge at about 70 % height,
faces swap on single frames, overshoot about 12 % and group reactions (`ANIMATION.md`), hero marker per story, original stories only, each render saved as its own `rounds/gpuNN`.

## Not taken, and why
| Master rule | Why not |
|---|---|
| "No global bloom, no colour grade, no vignette, no depth of field" | Tested on this kit with `exp=nobloom+nograde+nolens` (toaster frames 400 and 600, 720p): sharpness (Laplacian variance) is identical (1568 to 1661, 668 to 668), but mean saturation falls from 0.60 to 0.37 and from 0.41 to 0.23, and the interior median luma rises from 81 to 111. The references measure 0.41-0.55 saturation and an interior median of 80-95, so our grade is what puts the kit inside that range. The low sharpness in the checker (349 against 527-2499) is not caused by bloom, grade or DOF; look at video compression and motion blur next |
| Characters: head 35-46 % of height, lilac side shadow, #160C0E outline, leaf mouth, 2x painted sprites | Different character renderer. Our cards follow `STYLE_BIBLE.md` and the measured `RICK_MEASURED.md`. The lilac side shadow and the bottom-heavy outline are worth an A/B on the card shader later |
| 60 s, 215 words per minute, 40 to 65 s story types | Kit videos are 30 s, about 100 words. Timings are halved in `STORY_FORMULA.md` |
| ElevenLabs tags in the script, a connector in the Claude desktop app | Not available in this sandbox. `VOICE_FILE` takes the finished audio instead |
| Camera transition list (fly-through, foreground wipe, shape-match dissolve, screen dive) | Only dissolve4 and cut exist in the engine. A foreground wipe (a head or pole crossing the lens) is the cheapest to add: not done |

## Open, from this comparison
1. Turn position 50-70 % of the story and "something goes the wrong way at 25-50 %": no machine check yet (needs a typed beat time in `story.json`).
2. A time cue ("Then", "That winter", "One night") opening the turn sentence: not linted.
3. Hold the key proof until its word has ended plus 0.3 s: LANDING checks the arrival, not the hold. Add as a gate if the panel keeps naming shots that leave too early.
