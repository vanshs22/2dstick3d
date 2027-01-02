# Plan v3: reference-level shorts on any topic (2027-01-02)

Built on `refs/deep/REFERENCE_STUDY.md` (13 reference shorts, every frame measured, every 0.5 s looked at) and on the
Dirty Dish handoff (`docs/handoff_dirty_dish/`). Branch `claude/director-films`. No GPU and no video render until the
owner approves the storyboard.

## 0. Corrections to the earlier plans
| earlier plan said | the references show | new rule |
|---|---|---|
| About 11 flowing takes for 60 s, at most 3 hard cuts (`PLAN_APPROVED.md` section 4) | 20 shots in a median 62 s (9-33), median shot 2.6 s; dissolves 0.25 s | 16-22 shots for 60 s, one long take of 6-10 s, dissolves 0.08-0.4 s by purpose |
| Photo-real world | lit 3D that ranges from painterly to game-render; never a photo, always deep and coloured | keep the Cycles-lit PBR world, push colour and depth; the people stay flat ink |
| Director's treatment with same or new angles (handoff open question) | angles change all the time: top-down, cutaway, low, aerial, POV, insert | new angles. Decided |
| Peach shaded heads | cream-white head, shadow wedge tinted by the scene light | cream-white head |

## 1. Gaps and fixes, biggest first
Every fix names the file and the check that proves it.

| # | gap (measured or seen) | cause in our code | fix | check |
|---|---|---|---|---|
| 1 | Every shot at eye height facing a wall; no top-down, cutaway, low, aerial, POV | `studio/auto_direct.py` sizes map to eye-level framings | add `TOP` (straight down), `CUTAWAY` (side section through ground or wall), `AERIAL` (high, far, tilted down); an angle-variety rule: no 3 shots in a row at the same height, at least 3 kinds of angle per film | new lint in `story_gate.py`; a test that fails a film of eye-level shots |
| 2 | One room for about 60 % of the film; no sky or horizon | the story form lets a film sit in one place | a place or time-of-day change every 8-15 s; at least one exterior with sky for a film over 40 s | lint `places` in `story_gate.py` |
| 3 | No scale contrast | head size is fixed by shot size only | at least one EWS with a person under 8 % of frame height and one CU with the head over 35 % of width | lint `scale` |
| 4 | Soft picture (sharpness 409 against 527-2499) | `render.mjs` and `gpu.py` default to 540x960, upscaled 2x in `join.py` | render at 1080x1920 (or 720x1280 minimum, the references' own size); DOF only beyond the subject | `ricks-clips-check` sharpness in range |
| 5 | New pictures per second 13 against 18.7-25.5 | camera median 14 % width/s against 27 % | camera speed table in `studio/camera_path.py` raised to a median of about 25 %/s; slow creeps only on the calm hold | checker in range |
| 6 | Light flat inside a shot (luma IQR 2.2 against 6.1-13.5) | one static light per shot | a `light_arc` per shot: the camera passes from a dark to a lit area, practicals flicker, a shaft or a passing shadow crosses | checker in range |
| 7 | Too warm, too few blues (R-B 48.7 against median 14.8; blues 13 % against 33 %) | warm interiors everywhere | a colour arc across the film: at least one cool scene (night, dusk, rain), practical warm lights inside cool scenes | checker warm/cool and blue share in range |
| 8 | Fine detail 7.4 % against median 12 % | bare walls and floors fill the frame | density gate: at least 12 distinct props per camera stop, bare surfaces at most 35 % (handoff item) | `film3d/gate.py` new checks, each fails on the old lab |
| 9 | Peach heads, no tinted shadow | `charparts.ts` skin colour, `film.js` FORM shading | cream-white (#f4efe6) head, shadow wedge tinted from the scene key (blue at night), warm rim in sun | a still per light rig; `test_render_bpy.py` FACE values |
| 10 | Few readable signs or labels carry the plot | no text prop | `sign` and `label` things that take a short text, drawn in the world | lint: at least 2 story words written in the world |
| 11 | No calm hold before the payoff; end does not return | the form does not ask for it | a `calm` row of 5-8 s before `answer`; `loop_end` required | lint |
| 12 | Loudness -13.6 LUFS | mix target | -14.0 LUFS, true peak at most -1.5 dBTP in `studio/sound_mix.py` | `audio_qa.py` |

Handoff items kept: taller cast with legs under the coat, curved limbs, foot lock, grip poses, `logic.py` limb-at-edge
exemption for a push into a held thing, critics at 8 or more.

## 2. Environment (done 2027-01-02)
The sandbox has no root and `/tmp` does not persist between calls. Everything lives in `/projects/sandbox/.toolchain`
(`env.sh`): static ffmpeg 7, Blender `bpy` 4.2 with its X libraries unpacked from Amazon Linux RPMs, the setup venvs,
playwright. `tests/run_all.sh` passes after two portability fixes (cast folders written on another machine;
ffmpeg 7 needs a known frame rate before `tpad` and after `concat`).

## 3. New film: the storyboard for the owner
Topic: **Venice stands on a buried forest** (millions of wooden piles that never rot because the mud has no oxygen).
It was proposed in `STATUS.md` item 4. It exercises every fix: a lagoon exterior with sky, dusk and night,
a cutaway under the canal (like grave_bell's section under the grave), aerial over the city, top-down on a pile
being driven, scale from one pile to a million, text props ("1,106,657" on a ledger).
Script: 210-230 words, about 60 s, facts checked in two sources each, written to `film_spec/venice/FACTS.md`.

Deliverable (the stop point): `out/venice/storyboard.png` (start and end picture of every shot with its caption),
`crops.png` (full-size details), `storyboard.md` (shot bible), the script, the checker numbers, and the critics'
scores. Then wait for "approved".

## 3b. Going past the references (after the Venice video is approved)
The references win on three things we do not have yet. Each is a build item, in this order:
1. **The cutaway as a set.** grave_bell's section under the grave has coloured soil bands, pebbles, worms and a lit edge. Our `venice.pile_section` is boxes of one texture: add strata, stones, a bright cut edge and water with a surface line.
2. **Change you can see inside a take.** The references change light and weather inside one shot (day to dusk, snow starting). Add a `light_arc` per shot to `film.js` (sun angle and colour keyed over the shot), and drive `stone_hut` sink and `pile_section` water from the same keys so they animate in the video, not only between stills.
3. **Crowds and scale.** cart_army and gambling_window show hundreds of tiny people. Add an instanced crowd of cast cards (one card, many copies, a few poses) for wides.
Then measure the finished video with `ricks-clips-check` and put the numbers beside the 13 references.

## Status 2027-01-02
- Venice storyboard: `docs/venice_board/` (storyboard.jpg, storyboard.md, storyboard.html). 20 shots, 60.1 s, 218 words at 3.65 words/s, 7 places under 5 kinds of light, realism gate 0 fails.
- Not done: `logic.py` lists 13 faults on shots 1-11 (limbs at the frame edge, no foreground in 3 shots, one camera that turns back); shots 12-20 not run yet (about 100 s a shot). The five critics have not scored it.
- Seen faults: the hut does not visibly sink in the stills (shot 3), the ropes in shot 8 do not reach the hands, the cut (shots 9, 12, 16, 17) is one brown wall of trunks, shot 20 is too dark.
- The video render is locked by `studio/storyboard.py` until the owner presses Approve on the board.

## 4. Order of work
1. Commit the study, the fixes and this plan. (now)
2. Fact research and script (cheap research agent, then me).
3. Engine changes 1-3, 9-11 (staging, lints, head colour, signs): needed by the storyboard.
4. Venice places: lagoon exterior, canal street, pile cutaway, workshop or builder's yard; reuse `env_builders.py`, Poly Haven models and textures.
5. Stage the shots, render storyboard stills at 1080x1920, run all checks (`run_all.sh`, `logic.py`, `gate.py`, `shake.py`, `audio_qa.py`).
6. Five critics on the final stills, fix, re-score.
7. Stop for approval. Engine changes 4-7 and 12 apply to the video render after approval; stills already use the 1080 size.
